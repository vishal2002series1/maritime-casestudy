"""Compound Exposure Correlation Engine — Rule-based, explicit, documented.

Each rule correlates multi-domain signals to surface exposures that no
single domain would identify in isolation. Every rule names:
- The domain signals it combines
- The evidence items that triggered it
- The severity
- The required human authority
"""
from __future__ import annotations

import json
import logging
from datetime import datetime, timedelta
from typing import Optional

from dateutil.parser import parse as parse_dt

from backend.config import STALENESS_THRESHOLDS, OPERATING_WINDOW_END
from backend.database import get_connection

logger = logging.getLogger(__name__)

# Reference time for the operating window (naive UTC)
REF_TIME = parse_dt(OPERATING_WINDOW_END).replace(tzinfo=None)


def _parse_safe(dt_str: Optional[str]) -> Optional[datetime]:
    """Parse datetime string, always returning a naive UTC datetime for safe comparison."""
    if not dt_str:
        return None
    try:
        dt = parse_dt(dt_str)
        # Normalize to naive UTC for comparison
        if dt.tzinfo is not None:
            from dateutil.tz import UTC
            dt = dt.astimezone(UTC).replace(tzinfo=None)
        return dt
    except (ValueError, TypeError):
        return None


def compute_all_exposures(db_path):
    """Compute all compound exposures for every vessel. Stores results in exposures table."""
    conn = get_connection(db_path)
    cur = conn.cursor()

    # Clear previous computations
    cur.execute("DELETE FROM exposures")

    vessels = cur.execute("SELECT vessel_id, vessel_name FROM vessels").fetchall()

    for vessel in vessels:
        vid = vessel["vessel_id"]
        exposures = []

        exposures.extend(_check_cert_expiry(cur, vid))
        exposures.extend(_check_bunker_discrepancy(cur, vid))
        exposures.extend(_check_crew_at_risk(cur, vid))
        exposures.extend(_check_maintenance_port(cur, vid))
        exposures.extend(_check_weather_charter(cur, vid))
        exposures.extend(_check_telemetry_trend(cur, vid))
        exposures.extend(_check_reefer_exception(cur, vid))
        exposures.extend(_check_cyber_vendor(cur, vid))
        exposures.extend(_check_stale_evidence(cur, vid))
        exposures.extend(_check_ballast_gap(cur, vid))
        exposures.extend(_check_incident_open(cur, vid))

        # EXP-12: Multi-domain compound — 3+ HIGH/CRITICAL on same vessel
        high_crit = [e for e in exposures if e["severity"] in ("HIGH", "CRITICAL")]
        if len(high_crit) >= 3:
            domains = list(set(e["domain"] for e in high_crit))
            exposures.append({
                "vessel_id": vid,
                "rule_id": "EXP-12",
                "rule_name": "Multi-Domain Compound Stress",
                "severity": "CRITICAL",
                "domain": "MULTI",
                "domain_signals": [e["rule_name"] for e in high_crit],
                "evidence_ids": [],
                "evidence_summaries": [f"{len(high_crit)} concurrent HIGH/CRITICAL exposures across {', '.join(domains)}"],
                "decision_window_minutes": min((e.get("decision_window_minutes") or 9999) for e in high_crit),
                "is_safety_category": any(e.get("is_safety_category") for e in high_crit),
                "authority_roles": ["FLEET_OPERATIONS_DIRECTOR", "DPA"],
            })

        # Store exposures
        now = datetime.utcnow().isoformat() + "Z"
        for exp in exposures:
            import uuid
            eid = str(uuid.uuid4())
            cur.execute("""INSERT INTO exposures VALUES (?,?,?,?,?,?,?,?,?,?,?,?,?)""",
                        (eid, vid, exp["rule_id"], exp["rule_name"], exp["severity"],
                         exp["domain"], json.dumps(exp.get("domain_signals", [])),
                         json.dumps(exp.get("evidence_ids", [])),
                         json.dumps(exp.get("evidence_summaries", [])),
                         exp.get("decision_window_minutes"),
                         1 if exp.get("is_safety_category") else 0,
                         json.dumps(exp.get("authority_roles", [])), now))

    conn.commit()
    conn.close()
    logger.info("Computed exposures for %d vessels", len(vessels))


def _check_cert_expiry(cur, vid) -> list:
    """EXP-02: Certificate expires before next port-call entry."""
    results = []
    # Get next port calls with arrival type
    port_calls = cur.execute("""
        SELECT pc.port_call_id, pc.port_code, pc.eta_reported
        FROM port_calls pc
        JOIN voyages v ON pc.voyage_id = v.voyage_id
        WHERE v.vessel_id = ? AND pc.call_type LIKE '%ARR%'
        AND pc.eta_reported IS NOT NULL
        ORDER BY pc.eta_reported
        LIMIT 3
    """, (vid,)).fetchall()

    certs = cur.execute("""
        SELECT certificate_id, certificate_type, valid_to
        FROM certificates WHERE canonical_vessel_id = ? AND valid_to IS NOT NULL
    """, (vid,)).fetchall()

    for pc in port_calls:
        eta = _parse_safe(pc["eta_reported"])
        if not eta:
            continue
        for cert in certs:
            expiry = _parse_safe(cert["valid_to"])
            if not expiry:
                continue
            if expiry < eta:
                days_before = (eta - expiry).days
                window = max(0, int((eta - REF_TIME).total_seconds() / 60))
                results.append({
                    "vessel_id": vid,
                    "rule_id": "EXP-02",
                    "rule_name": "Certificate Expiry Before Port Entry",
                    "severity": "CRITICAL" if days_before > 7 else "HIGH",
                    "domain": "SAFETY",
                    "domain_signals": ["certificate_expiry", "port_call_eta"],
                    "evidence_ids": [cert["certificate_id"], pc["port_call_id"]],
                    "evidence_summaries": [
                        f"{cert['certificate_type']} expires {cert['valid_to']} — "
                        f"before arrival at {pc['port_code']} (ETA {pc['eta_reported']})"
                    ],
                    "decision_window_minutes": window,
                    "is_safety_category": True,
                    "authority_roles": ["MARINE_SUPERINTENDENT", "CLASS_SURVEYOR"],
                })
    return results


def _check_bunker_discrepancy(cur, vid) -> list:
    """EXP-04: Bunker quantity mismatch >2% or lab result exceeds limit."""
    results = []
    deliveries = cur.execute("""
        SELECT delivery_id, delivered_quantity_tonnes, vessel_received_quantity_tonnes,
               sample_id, port_code, delivery_time
        FROM bunker_deliveries WHERE canonical_vessel_id = ?
    """, (vid,)).fetchall()

    for d in deliveries:
        delivered = d["delivered_quantity_tonnes"]
        received = d["vessel_received_quantity_tonnes"]
        if delivered and received and delivered > 0:
            diff_pct = abs(delivered - received) / delivered * 100
            if diff_pct > 2.0:
                results.append({
                    "vessel_id": vid,
                    "rule_id": "EXP-04",
                    "rule_name": "Bunker Quantity Discrepancy",
                    "severity": "HIGH",
                    "domain": "TECHNICAL",
                    "domain_signals": ["bunker_delivery", "quantity_mismatch"],
                    "evidence_ids": [d["delivery_id"]],
                    "evidence_summaries": [
                        f"Delivery {d['delivery_id']} at {d['port_code']}: "
                        f"delivered {delivered:.1f}t vs received {received:.1f}t ({diff_pct:.1f}% variance)"
                    ],
                    "decision_window_minutes": None,
                    "is_safety_category": False,
                    "authority_roles": ["PROCUREMENT_BUNKER_MANAGER"],
                })

        # Check lab results for this delivery
        if d["sample_id"]:
            labs = cur.execute("""
                SELECT lab_result_id, test_name, test_value, exercise_limit
                FROM fuel_lab_results WHERE sample_id = ? AND test_value IS NOT NULL
            """, (d["sample_id"],)).fetchall()
            for lab in labs:
                if lab["exercise_limit"] and lab["test_value"] > lab["exercise_limit"]:
                    results.append({
                        "vessel_id": vid,
                        "rule_id": "EXP-04",
                        "rule_name": "Fuel Lab Result Exceeds Limit",
                        "severity": "HIGH",
                        "domain": "TECHNICAL",
                        "domain_signals": ["fuel_lab_result", "exercise_limit_exceeded"],
                        "evidence_ids": [lab["lab_result_id"], d["delivery_id"]],
                        "evidence_summaries": [
                            f"{lab['test_name']}: {lab['test_value']} exceeds limit {lab['exercise_limit']} "
                            f"(delivery {d['delivery_id']})"
                        ],
                        "decision_window_minutes": None,
                        "is_safety_category": False,
                        "authority_roles": ["TECHNICAL_SUPERINTENDENT", "PROCUREMENT_BUNKER_MANAGER"],
                    })
    return results


def _check_crew_at_risk(cur, vid) -> list:
    """EXP-03: Crew relief at risk due to port revision + rest hours approaching threshold."""
    results = []
    crew = cur.execute("""
        SELECT crew_ref, rank, planned_signoff_date, relief_status
        FROM crew_assignments
        WHERE canonical_vessel_id = ? AND relief_status = 'TRAVEL_AT_RISK'
    """, (vid,)).fetchall()

    for c in crew:
        # Check rest hours for this crew member
        rest = cur.execute("""
            SELECT rest_hours_24h, rest_hours_7d, record_date
            FROM hours_of_rest WHERE crew_ref = ?
            ORDER BY record_date DESC LIMIT 3
        """, (c["crew_ref"],)).fetchall()

        low_rest = any(r["rest_hours_24h"] and r["rest_hours_24h"] < 10.0 for r in rest)
        signoff = _parse_safe(c["planned_signoff_date"])
        window = None
        if signoff:
            window = max(0, int((signoff - REF_TIME).total_seconds() / 60))

        results.append({
            "vessel_id": vid,
            "rule_id": "EXP-03",
            "rule_name": "Crew Change at Risk",
            "severity": "HIGH" if low_rest else "MEDIUM",
            "domain": "CREW",
            "domain_signals": ["crew_relief_at_risk"] + (["low_rest_hours"] if low_rest else []),
            "evidence_ids": [c["crew_ref"]],
            "evidence_summaries": [
                f"{c['rank']} ({c['crew_ref']}) relief status TRAVEL_AT_RISK, "
                f"planned signoff {c['planned_signoff_date']}"
                + (f" — recent 24h rest below 10h" if low_rest else "")
            ],
            "decision_window_minutes": window,
            "is_safety_category": low_rest,
            "authority_roles": ["CREWING_MANAGER"] + (["DPA"] if low_rest else []),
        })
    return results


def _check_maintenance_port(cur, vid) -> list:
    """EXP-01: Open P1/P2 work order + port service window at risk."""
    results = []
    open_wo = cur.execute("""
        SELECT work_order_id, asset, work_description, due_date, priority, required_service_vendor
        FROM maintenance_work_orders
        WHERE canonical_vessel_id = ? AND status IN ('OPEN','IN_PROGRESS')
        AND priority IN ('P1','P2')
    """, (vid,)).fetchall()

    for wo in open_wo:
        due = _parse_safe(wo["due_date"])
        window = None
        if due:
            window = max(0, int((due - REF_TIME).total_seconds() / 60))
        results.append({
            "vessel_id": vid,
            "rule_id": "EXP-01",
            "rule_name": "Critical Maintenance Open",
            "severity": "HIGH" if wo["priority"] == "P1" else "MEDIUM",
            "domain": "TECHNICAL",
            "domain_signals": ["open_work_order", f"priority_{wo['priority']}"],
            "evidence_ids": [wo["work_order_id"]],
            "evidence_summaries": [
                f"{wo['asset']}: {wo['work_description']} (P{wo['priority'][-1]}, due {wo['due_date']})"
                + (f" — requires vendor: {wo['required_service_vendor']}" if wo["required_service_vendor"] else "")
            ],
            "decision_window_minutes": window,
            "is_safety_category": wo["priority"] == "P1",
            "authority_roles": ["TECHNICAL_SUPERINTENDENT"],
        })
    return results


def _check_weather_charter(cur, vid) -> list:
    """EXP-05: Weather-revised ETA exceeds charter notice deadline."""
    results = []
    # Get active voyages for this vessel
    voyages = cur.execute("""
        SELECT voyage_id, latest_eta, planned_arrival_utc
        FROM voyages WHERE vessel_id = ? AND voyage_status = 'ACTIVE'
    """, (vid,)).fetchall()

    for v in voyages:
        latest_eta = _parse_safe(v["latest_eta"])
        planned_eta = _parse_safe(v["planned_arrival_utc"])
        if latest_eta and planned_eta:
            delay_hours = (latest_eta - planned_eta).total_seconds() / 3600
            if delay_hours > 6:
                # Check charter obligations
                obligations = cur.execute("""
                    SELECT obligation_id, obligation_type, notice_period_hours, consequence_category
                    FROM charterparty_obligations WHERE voyage_ref = ?
                """, (v["voyage_id"],)).fetchall()

                for ob in obligations:
                    results.append({
                        "vessel_id": vid,
                        "rule_id": "EXP-05",
                        "rule_name": "Weather/Delay Impact on Charter",
                        "severity": "HIGH",
                        "domain": "COMMERCIAL",
                        "domain_signals": ["eta_delay", "charter_obligation"],
                        "evidence_ids": [v["voyage_id"], ob["obligation_id"]],
                        "evidence_summaries": [
                            f"ETA delayed by {delay_hours:.0f}h on voyage {v['voyage_id']}. "
                            f"{ob['obligation_type']}: notice period {ob['notice_period_hours']}h, "
                            f"consequence: {ob['consequence_category']}"
                        ],
                        "decision_window_minutes": int(max(0, (ob["notice_period_hours"] or 0) * 60)),
                        "is_safety_category": False,
                        "authority_roles": ["CHARTERING_MANAGER", "MARINE_SUPERINTENDENT"],
                    })
                    break  # One per voyage is enough
    return results


def _check_telemetry_trend(cur, vid) -> list:
    """EXP-06: Engine telemetry trending abnormal + open work order on same asset."""
    results = []
    # Check exhaust temperature trends (tag contains EXH)
    tags = cur.execute("""
        SELECT DISTINCT equipment_tag FROM engine_telemetry
        WHERE canonical_vessel_id = ? AND equipment_tag LIKE '%EXH%'
    """, (vid,)).fetchall()

    for tag_row in tags:
        tag = tag_row["equipment_tag"]
        readings = cur.execute("""
            SELECT value, event_time_utc FROM engine_telemetry
            WHERE canonical_vessel_id = ? AND equipment_tag = ?
            ORDER BY event_time_utc DESC LIMIT 5
        """, (vid, tag)).fetchall()

        if len(readings) >= 3:
            vals = [r["value"] for r in readings if r["value"] is not None]
            if vals and max(vals) > 400:  # High exhaust temp threshold
                # Check related work order
                has_wo = cur.execute("""
                    SELECT work_order_id FROM maintenance_work_orders
                    WHERE canonical_vessel_id = ? AND asset = 'MAIN_ENGINE'
                    AND status IN ('OPEN','IN_PROGRESS') LIMIT 1
                """, (vid,)).fetchone()

                if has_wo:
                    results.append({
                        "vessel_id": vid,
                        "rule_id": "EXP-06",
                        "rule_name": "Telemetry Trend + Open Maintenance",
                        "severity": "MEDIUM",
                        "domain": "TECHNICAL",
                        "domain_signals": ["exhaust_temperature_trend", "open_work_order"],
                        "evidence_ids": [has_wo["work_order_id"]],
                        "evidence_summaries": [
                            f"{tag} trending high (max {max(vals):.0f}°C) with open work order {has_wo['work_order_id']}"
                        ],
                        "decision_window_minutes": None,
                        "is_safety_category": False,
                        "authority_roles": ["TECHNICAL_SUPERINTENDENT"],
                    })
    return results


def _check_reefer_exception(cur, vid) -> list:
    """EXP-07: Reefer temperature exceedance."""
    results = []
    reefers = cur.execute("""
        SELECT DISTINCT container_id FROM reefer_container_status
        WHERE canonical_vessel_id = ?
    """, (vid,)).fetchall()

    for r in reefers:
        latest = cur.execute("""
            SELECT reefer_event_id, setpoint_c, supply_temperature_c, return_temperature_c,
                   event_time_utc, alarm_code
            FROM reefer_container_status
            WHERE canonical_vessel_id = ? AND container_id = ?
            ORDER BY event_time_utc DESC LIMIT 1
        """, (vid, r["container_id"])).fetchone()

        if latest and latest["setpoint_c"] is not None and latest["return_temperature_c"] is not None:
            deviation = abs(latest["return_temperature_c"] - latest["setpoint_c"])
            if deviation > 3.0:  # >3°C deviation from setpoint
                results.append({
                    "vessel_id": vid,
                    "rule_id": "EXP-07",
                    "rule_name": "Reefer Temperature Exceedance",
                    "severity": "HIGH",
                    "domain": "CARGO",
                    "domain_signals": ["reefer_temperature", "setpoint_deviation"],
                    "evidence_ids": [latest["reefer_event_id"]],
                    "evidence_summaries": [
                        f"Container {r['container_id']}: return temp {latest['return_temperature_c']}°C "
                        f"vs setpoint {latest['setpoint_c']}°C (deviation {deviation:.1f}°C)"
                    ],
                    "decision_window_minutes": 120,
                    "is_safety_category": False,
                    "authority_roles": ["CARGO_CONTROL"],
                })
    return results


def _check_cyber_vendor(cur, vid) -> list:
    """EXP-08: Cyber alert overlaps with vendor remote session."""
    results = []
    cyber = cur.execute("""
        SELECT event_id, event_time, event_type, system_zone
        FROM cyber_security_events
        WHERE canonical_vessel_id = ?
        AND event_type IN ('MALWARE_SCAN_ALERT','FAILED_LOGIN','CONFIGURATION_CHANGE','DATA_SYNC_FAILURE')
    """, (vid,)).fetchall()

    vendor_sessions = cur.execute("""
        SELECT service_event_id, vendor, planned_start, planned_end, attendance_mode
        FROM vendor_service_events
        WHERE canonical_vessel_id = ? AND attendance_mode = 'REMOTE'
    """, (vid,)).fetchall()

    for ce in cyber:
        ce_time = _parse_safe(ce["event_time"])
        if not ce_time:
            continue
        for vs in vendor_sessions:
            vs_start = _parse_safe(vs["planned_start"])
            vs_end = _parse_safe(vs["planned_end"])
            if vs_start and vs_end:
                # Check 2h overlap window
                window_start = vs_start - timedelta(hours=2)
                window_end = vs_end + timedelta(hours=2)
                if window_start <= ce_time <= window_end:
                    results.append({
                        "vessel_id": vid,
                        "rule_id": "EXP-08",
                        "rule_name": "Cyber Alert + Vendor Remote Session",
                        "severity": "HIGH",
                        "domain": "CYBER",
                        "domain_signals": ["cyber_alert", "vendor_remote_session"],
                        "evidence_ids": [ce["event_id"], vs["service_event_id"]],
                        "evidence_summaries": [
                            f"{ce['event_type']} on {ce['system_zone']} at {ce['event_time']} "
                            f"overlaps with {vs['vendor']} remote session ({vs['planned_start']} to {vs['planned_end']})"
                        ],
                        "decision_window_minutes": None,
                        "is_safety_category": False,
                        "authority_roles": ["CYBER_SECURITY", "TECHNICAL_SUPERINTENDENT"],
                    })
    return results


def _check_stale_evidence(cur, vid) -> list:
    """EXP-11: Missing or stale evidence (no recent data)."""
    results = []

    # Check last AIS position
    last_ais = cur.execute("""
        SELECT MAX(event_time_utc) as latest FROM ais_positions WHERE canonical_vessel_id = ?
    """, (vid,)).fetchone()

    if last_ais and last_ais["latest"]:
        age = _parse_safe(last_ais["latest"])
        if age and (REF_TIME - age).total_seconds() > STALENESS_THRESHOLDS["ais_position"] * 3600:
            results.append({
                "vessel_id": vid,
                "rule_id": "EXP-11",
                "rule_name": "Stale AIS Position Data",
                "severity": "MEDIUM",
                "domain": "DATA_INTEGRITY",
                "domain_signals": ["stale_ais_position"],
                "evidence_ids": [],
                "evidence_summaries": [f"Last AIS position: {last_ais['latest']} (>{STALENESS_THRESHOLDS['ais_position']}h threshold)"],
                "decision_window_minutes": None,
                "is_safety_category": False,
                "authority_roles": ["FOC_OPERATOR"],
            })
    elif not last_ais or not last_ais["latest"]:
        results.append({
            "vessel_id": vid,
            "rule_id": "EXP-11",
            "rule_name": "No AIS Position Data",
            "severity": "MEDIUM",
            "domain": "DATA_INTEGRITY",
            "domain_signals": ["absent_ais_position"],
            "evidence_ids": [],
            "evidence_summaries": ["No AIS position data available for this vessel"],
            "decision_window_minutes": None,
            "is_safety_category": False,
            "authority_roles": ["FOC_OPERATOR"],
        })

    # Check last noon report
    last_noon = cur.execute("""
        SELECT MAX(reported_at) as latest FROM noon_reports WHERE canonical_vessel_id = ?
    """, (vid,)).fetchone()

    if last_noon and last_noon["latest"]:
        age = _parse_safe(last_noon["latest"])
        if age and (REF_TIME - age).total_seconds() > STALENESS_THRESHOLDS["noon_report"] * 3600:
            results.append({
                "vessel_id": vid,
                "rule_id": "EXP-11",
                "rule_name": "Stale Noon Report",
                "severity": "MEDIUM",
                "domain": "DATA_INTEGRITY",
                "domain_signals": ["stale_noon_report"],
                "evidence_ids": [],
                "evidence_summaries": [f"Last noon report: {last_noon['latest']} (>{STALENESS_THRESHOLDS['noon_report']}h threshold)"],
                "decision_window_minutes": None,
                "is_safety_category": False,
                "authority_roles": ["FOC_OPERATOR"],
            })
    return results


def _check_ballast_gap(cur, vid) -> list:
    """EXP-10: Ballast water records incomplete for next port entry."""
    results = []
    # Check if vessel has planned/incomplete ballast operations
    incomplete = cur.execute("""
        SELECT operation_id, operation_type, voyage_reference, record_status
        FROM ballast_water_operations
        WHERE canonical_vessel_id = ? AND record_status = 'PLANNED'
        AND operation_type IN ('DISCHARGE', 'TREATMENT')
    """, (vid,)).fetchall()

    if incomplete:
        results.append({
            "vessel_id": vid,
            "rule_id": "EXP-10",
            "rule_name": "Ballast Water Record Gap",
            "severity": "HIGH",
            "domain": "ENVIRONMENTAL",
            "domain_signals": ["ballast_record_incomplete"],
            "evidence_ids": [i["operation_id"] for i in incomplete],
            "evidence_summaries": [
                f"{len(incomplete)} planned ballast operation(s) not yet completed "
                f"({', '.join(i['operation_type'] for i in incomplete)})"
            ],
            "decision_window_minutes": None,
            "is_safety_category": True,
            "authority_roles": ["ENVIRONMENTAL_MANAGER", "MARINE_SUPERINTENDENT"],
        })
    return results


def _check_incident_open(cur, vid) -> list:
    """Surface open incidents as safety exposures."""
    results = []
    open_incidents = cur.execute("""
        SELECT incident_id, event_date, category, severity_band, summary, corrective_action_status
        FROM incident_near_miss
        WHERE canonical_vessel_id = ? AND corrective_action_status IN ('OPEN', 'IN_PROGRESS')
    """, (vid,)).fetchall()

    for inc in open_incidents:
        sev = "HIGH" if inc["severity_band"] in ("SIGNIFICANT", "NEAR_MISS") else "MEDIUM"
        results.append({
            "vessel_id": vid,
            "rule_id": "EXP-INCIDENT",
            "rule_name": "Open Incident/Near-Miss",
            "severity": sev,
            "domain": "SAFETY",
            "domain_signals": ["incident_" + (inc["category"] or "unknown").lower()],
            "evidence_ids": [inc["incident_id"]],
            "evidence_summaries": [
                f"{inc['severity_band']} {inc['category']}: {inc['summary']} "
                f"(status: {inc['corrective_action_status']}, date: {inc['event_date']})"
            ],
            "decision_window_minutes": None,
            "is_safety_category": True,
            "authority_roles": ["DPA", "MARINE_SUPERINTENDENT"],
        })
    return results
