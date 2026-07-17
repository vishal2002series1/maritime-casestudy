"""Compound Exposure Correlation Engine — operates on pandas DataFrames.

Rule-based, explicit, documented. Each rule names domain signals, evidence,
severity, and required human authority.
"""
from __future__ import annotations

import logging
import uuid
from datetime import datetime, timedelta
from typing import Optional

import pandas as pd
from dateutil.parser import parse as parse_dt

from backend.config import STALENESS_THRESHOLDS, OPERATING_WINDOW_END

logger = logging.getLogger(__name__)

# Reference time for the operating window (naive UTC)
REF_TIME = parse_dt(OPERATING_WINDOW_END).replace(tzinfo=None)


def _parse_safe(dt_str) -> Optional[datetime]:
    """Parse datetime string, always returning a naive UTC datetime."""
    if pd.isna(dt_str) or not dt_str:
        return None
    try:
        dt = parse_dt(str(dt_str))
        if dt.tzinfo is not None:
            from dateutil.tz import UTC
            dt = dt.astimezone(UTC).replace(tzinfo=None)
        return dt
    except (ValueError, TypeError):
        return None


def compute_all_exposures(store) -> pd.DataFrame:
    """Compute compound exposures for every vessel. Returns DataFrame and sets store.exposures."""
    all_exposures = []

    for _, vessel in store.vessels.iterrows():
        vid = vessel["vessel_id"]
        exposures = []

        exposures.extend(_check_cert_expiry(store, vid))
        exposures.extend(_check_bunker_discrepancy(store, vid))
        exposures.extend(_check_crew_at_risk(store, vid))
        exposures.extend(_check_maintenance_port(store, vid))
        exposures.extend(_check_weather_charter(store, vid))
        exposures.extend(_check_telemetry_trend(store, vid))
        exposures.extend(_check_reefer_exception(store, vid))
        exposures.extend(_check_cyber_vendor(store, vid))
        exposures.extend(_check_stale_evidence(store, vid))
        exposures.extend(_check_ballast_gap(store, vid))
        exposures.extend(_check_incident_open(store, vid))

        # EXP-12: Multi-domain compound — 3+ HIGH/CRITICAL on same vessel
        high_crit = [e for e in exposures if e["severity"] in ("HIGH", "CRITICAL")]
        if len(high_crit) >= 3:
            domains = list(set(e["domain"] for e in high_crit))
            exposures.append(_make_exposure(
                vid, "EXP-12", "Multi-Domain Compound Stress", "CRITICAL", "MULTI",
                [e["rule_name"] for e in high_crit], [],
                [f"{len(high_crit)} concurrent HIGH/CRITICAL exposures across {', '.join(domains)}"],
                min((e.get("decision_window_minutes") or 9999) for e in high_crit),
                any(e.get("is_safety_category") for e in high_crit),
                ["FLEET_OPERATIONS_DIRECTOR", "DPA"],
            ))

        all_exposures.extend(exposures)

    if all_exposures:
        store.exposures = pd.DataFrame(all_exposures)
    else:
        store.exposures = pd.DataFrame()

    logger.info("Computed %d exposures for %d vessels", len(all_exposures), len(store.vessels))
    return store.exposures


def _make_exposure(vid, rule_id, rule_name, severity, domain, domain_signals,
                   evidence_ids, evidence_summaries, decision_window_minutes,
                   is_safety_category, authority_roles) -> dict:
    return {
        "exposure_id": str(uuid.uuid4()),
        "vessel_id": vid,
        "rule_id": rule_id,
        "rule_name": rule_name,
        "severity": severity,
        "domain": domain,
        "domain_signals": domain_signals,
        "evidence_ids": evidence_ids,
        "evidence_summaries": evidence_summaries,
        "decision_window_minutes": decision_window_minutes,
        "is_safety_category": is_safety_category,
        "authority_roles": authority_roles,
        "computed_at": datetime.utcnow().isoformat() + "Z",
    }


def _check_cert_expiry(store, vid) -> list:
    """EXP-02: Certificate expires before next port-call entry."""
    results = []
    v_voyages = store.voyages[store.voyages["canonical_vessel_id"] == vid]
    voyage_ids = v_voyages["voyage_id"].tolist()
    if not voyage_ids:
        return results

    pcs = store.port_calls[
        (store.port_calls["voyage_id"].isin(voyage_ids)) &
        (store.port_calls["call_type"].str.contains("ARR", na=False)) &
        (store.port_calls["eta_reported"].notna())
    ].sort_values("eta_reported").head(3)

    certs = store.certificates[
        (store.certificates["canonical_vessel_id"] == vid) &
        (store.certificates["valid_to"].notna())
    ]

    for _, pc in pcs.iterrows():
        eta = _parse_safe(pc["eta_reported"])
        if not eta:
            continue
        for _, cert in certs.iterrows():
            expiry = _parse_safe(cert["valid_to"])
            if not expiry:
                continue
            if expiry < eta:
                days_before = (eta - expiry).days
                window = max(0, int((eta - REF_TIME).total_seconds() / 60))
                results.append(_make_exposure(
                    vid, "EXP-02", "Certificate Expiry Before Port Entry",
                    "CRITICAL" if days_before > 7 else "HIGH", "SAFETY",
                    ["certificate_expiry", "port_call_eta"],
                    [cert["certificate_id"], pc["port_call_id"]],
                    [f"{cert['certificate_type']} expires {cert['valid_to']} — "
                     f"before arrival at {pc['port_code']} (ETA {pc['eta_reported']})"],
                    window, True, ["MARINE_SUPERINTENDENT", "CLASS_SURVEYOR"],
                ))
    return results


def _check_bunker_discrepancy(store, vid) -> list:
    """EXP-04: Bunker quantity mismatch >2% or lab result exceeds limit."""
    results = []
    deliveries = store.bunker_deliveries[store.bunker_deliveries["canonical_vessel_id"] == vid]

    for _, d in deliveries.iterrows():
        delivered = d.get("delivered_quantity_tonnes")
        received = d.get("vessel_received_quantity_tonnes")
        if pd.notna(delivered) and pd.notna(received) and delivered > 0:
            diff_pct = abs(delivered - received) / delivered * 100
            if diff_pct > 2.0:
                results.append(_make_exposure(
                    vid, "EXP-04", "Bunker Quantity Discrepancy", "HIGH", "TECHNICAL",
                    ["bunker_delivery", "quantity_mismatch"], [d["delivery_id"]],
                    [f"Delivery {d['delivery_id']} at {d.get('port_code','?')}: "
                     f"delivered {delivered:.1f}t vs received {received:.1f}t ({diff_pct:.1f}% variance)"],
                    None, False, ["PROCUREMENT_BUNKER_MANAGER"],
                ))

        sample_id = d.get("sample_id")
        if pd.notna(sample_id):
            labs = store.fuel_lab_results[
                (store.fuel_lab_results["sample_id"] == sample_id) &
                (store.fuel_lab_results["test_value"].notna())
            ]
            for _, lab in labs.iterrows():
                if pd.notna(lab.get("exercise_limit")) and lab["test_value"] > lab["exercise_limit"]:
                    results.append(_make_exposure(
                        vid, "EXP-04", "Fuel Lab Result Exceeds Limit", "HIGH", "TECHNICAL",
                        ["fuel_lab_result", "exercise_limit_exceeded"],
                        [lab["lab_result_id"], d["delivery_id"]],
                        [f"{lab['test_name']}: {lab['test_value']} exceeds limit {lab['exercise_limit']} "
                         f"(delivery {d['delivery_id']})"],
                        None, False, ["TECHNICAL_SUPERINTENDENT", "PROCUREMENT_BUNKER_MANAGER"],
                    ))
    return results


def _check_crew_at_risk(store, vid) -> list:
    """EXP-03: Crew relief at risk + rest hours approaching threshold."""
    results = []
    crew = store.crew_assignments[
        (store.crew_assignments["canonical_vessel_id"] == vid) &
        (store.crew_assignments["relief_status"] == "TRAVEL_AT_RISK")
    ]

    for _, c in crew.iterrows():
        rest = store.hours_of_rest[store.hours_of_rest["crew_ref"] == c["crew_ref"]]
        if not rest.empty:
            rest = rest.sort_values("record_date", ascending=False).head(3)
            low_rest = (rest["rest_hours_24h"] < 10.0).any()
        else:
            low_rest = False

        signoff = _parse_safe(c.get("planned_signoff_date"))
        window = max(0, int((signoff - REF_TIME).total_seconds() / 60)) if signoff else None

        results.append(_make_exposure(
            vid, "EXP-03", "Crew Change at Risk",
            "HIGH" if low_rest else "MEDIUM", "CREW",
            ["crew_relief_at_risk"] + (["low_rest_hours"] if low_rest else []),
            [c["crew_ref"]],
            [f"{c['rank']} ({c['crew_ref']}) relief TRAVEL_AT_RISK, "
             f"planned signoff {c.get('planned_signoff_date', '?')}"
             + (" — recent 24h rest below 10h" if low_rest else "")],
            window, low_rest, ["CREWING_MANAGER"] + (["DPA"] if low_rest else []),
        ))
    return results


def _check_maintenance_port(store, vid) -> list:
    """EXP-01: Open P1/P2 work order."""
    results = []
    open_wo = store.maintenance_work_orders[
        (store.maintenance_work_orders["canonical_vessel_id"] == vid) &
        (store.maintenance_work_orders["status"].isin(["OPEN", "IN_PROGRESS"])) &
        (store.maintenance_work_orders["priority"].isin(["P1", "P2"]))
    ]

    for _, wo in open_wo.iterrows():
        due = _parse_safe(wo.get("due_date"))
        window = max(0, int((due - REF_TIME).total_seconds() / 60)) if due else None
        vendor = wo.get("required_service_vendor")
        vendor_note = f" — requires vendor: {vendor}" if pd.notna(vendor) else ""
        results.append(_make_exposure(
            vid, "EXP-01", "Critical Maintenance Open",
            "HIGH" if wo["priority"] == "P1" else "MEDIUM", "TECHNICAL",
            ["open_work_order", f"priority_{wo['priority']}"], [wo["work_order_id"]],
            [f"{wo['asset']}: {wo['work_description']} ({wo['priority']}, due {wo.get('due_date','?')}){vendor_note}"],
            window, wo["priority"] == "P1", ["TECHNICAL_SUPERINTENDENT"],
        ))
    return results


def _check_weather_charter(store, vid) -> list:
    """EXP-05: Weather-revised ETA exceeds charter notice deadline."""
    results = []
    active = store.voyages[
        (store.voyages["canonical_vessel_id"] == vid) &
        (store.voyages["voyage_status"] == "ACTIVE")
    ]

    for _, v in active.iterrows():
        latest_eta = _parse_safe(v.get("latest_eta"))
        planned_eta = _parse_safe(v.get("planned_arrival_utc"))
        if latest_eta and planned_eta:
            delay_hours = (latest_eta - planned_eta).total_seconds() / 3600
            if delay_hours > 6:
                obligations = store.charterparty_obligations[
                    store.charterparty_obligations["voyage_ref"] == v["voyage_id"]
                ]
                for _, ob in obligations.head(1).iterrows():
                    notice_hrs = ob.get("notice_period_hours", 0) or 0
                    results.append(_make_exposure(
                        vid, "EXP-05", "Weather/Delay Impact on Charter", "HIGH", "COMMERCIAL",
                        ["eta_delay", "charter_obligation"],
                        [v["voyage_id"], ob["obligation_id"]],
                        [f"ETA delayed by {delay_hours:.0f}h on voyage {v['voyage_id']}. "
                         f"{ob['obligation_type']}: notice period {notice_hrs}h, "
                         f"consequence: {ob.get('consequence_category','?')}"],
                        int(max(0, notice_hrs * 60)), False,
                        ["CHARTERING_MANAGER", "MARINE_SUPERINTENDENT"],
                    ))
    return results


def _check_telemetry_trend(store, vid) -> list:
    """EXP-06: Engine exhaust temp trending high + open work order."""
    results = []
    tel = store.engine_telemetry[
        (store.engine_telemetry["canonical_vessel_id"] == vid) &
        (store.engine_telemetry["equipment_tag"].str.contains("EXH", na=False))
    ]
    if tel.empty:
        return results

    for tag in tel["equipment_tag"].unique():
        readings = tel[tel["equipment_tag"] == tag].sort_values("event_time_utc", ascending=False).head(5)
        vals = readings["value"].dropna().tolist()
        if vals and max(vals) > 400:
            has_wo = store.maintenance_work_orders[
                (store.maintenance_work_orders["canonical_vessel_id"] == vid) &
                (store.maintenance_work_orders["asset"] == "MAIN_ENGINE") &
                (store.maintenance_work_orders["status"].isin(["OPEN", "IN_PROGRESS"]))
            ]
            if not has_wo.empty:
                wo_id = has_wo.iloc[0]["work_order_id"]
                results.append(_make_exposure(
                    vid, "EXP-06", "Telemetry Trend + Open Maintenance", "MEDIUM", "TECHNICAL",
                    ["exhaust_temperature_trend", "open_work_order"], [wo_id],
                    [f"{tag} trending high (max {max(vals):.0f}°C) with open WO {wo_id}"],
                    None, False, ["TECHNICAL_SUPERINTENDENT"],
                ))
    return results


def _check_reefer_exception(store, vid) -> list:
    """EXP-07: Reefer temperature exceedance."""
    results = []
    reefers = store.reefer_container_status[store.reefer_container_status["canonical_vessel_id"] == vid]
    if reefers.empty:
        return results

    for cid in reefers["container_id"].unique():
        latest = reefers[reefers["container_id"] == cid].sort_values("event_time_utc", ascending=False).head(1)
        if latest.empty:
            continue
        row = latest.iloc[0]
        sp = row.get("setpoint_c")
        rt = row.get("return_temperature_c")
        if pd.notna(sp) and pd.notna(rt):
            deviation = abs(rt - sp)
            if deviation > 3.0:
                results.append(_make_exposure(
                    vid, "EXP-07", "Reefer Temperature Exceedance", "HIGH", "CARGO",
                    ["reefer_temperature", "setpoint_deviation"],
                    [row.get("reefer_event_id", "")],
                    [f"Container {cid}: return temp {rt}°C vs setpoint {sp}°C ({deviation:.1f}°C deviation)"],
                    120, False, ["CARGO_CONTROL"],
                ))
    return results


def _check_cyber_vendor(store, vid) -> list:
    """EXP-08: Cyber alert overlaps with vendor remote session."""
    results = []
    cyber = store.cyber_security_events[
        (store.cyber_security_events["canonical_vessel_id"] == vid) &
        (store.cyber_security_events["event_type"].isin([
            "MALWARE_SCAN_ALERT", "FAILED_LOGIN", "CONFIGURATION_CHANGE", "DATA_SYNC_FAILURE"
        ]))
    ]
    vendor = store.vendor_service_events[
        (store.vendor_service_events["canonical_vessel_id"] == vid) &
        (store.vendor_service_events["attendance_mode"] == "REMOTE")
    ]

    for _, ce in cyber.iterrows():
        ce_time = _parse_safe(ce.get("event_time"))
        if not ce_time:
            continue
        for _, vs in vendor.iterrows():
            vs_start = _parse_safe(vs.get("planned_start"))
            vs_end = _parse_safe(vs.get("planned_end"))
            if vs_start and vs_end:
                if (vs_start - timedelta(hours=2)) <= ce_time <= (vs_end + timedelta(hours=2)):
                    results.append(_make_exposure(
                        vid, "EXP-08", "Cyber Alert + Vendor Remote Session", "HIGH", "CYBER",
                        ["cyber_alert", "vendor_remote_session"],
                        [ce["event_id"], vs["service_event_id"]],
                        [f"{ce['event_type']} on {ce.get('system_zone','?')} at {ce['event_time']} "
                         f"overlaps with {vs['vendor']} remote session ({vs['planned_start']} to {vs['planned_end']})"],
                        None, False, ["CYBER_SECURITY", "TECHNICAL_SUPERINTENDENT"],
                    ))
    return results


def _check_stale_evidence(store, vid) -> list:
    """EXP-11: Stale or absent evidence."""
    results = []

    # AIS
    ais = store.ais_positions[store.ais_positions["canonical_vessel_id"] == vid]
    if ais.empty:
        results.append(_make_exposure(
            vid, "EXP-11", "No AIS Position Data", "MEDIUM", "DATA_INTEGRITY",
            ["absent_ais_position"], [], ["No AIS position data available"],
            None, False, ["FOC_OPERATOR"],
        ))
    else:
        latest = _parse_safe(ais["event_time_utc"].max())
        if latest and (REF_TIME - latest).total_seconds() > STALENESS_THRESHOLDS["ais_position"] * 3600:
            results.append(_make_exposure(
                vid, "EXP-11", "Stale AIS Position Data", "MEDIUM", "DATA_INTEGRITY",
                ["stale_ais_position"], [],
                [f"Last AIS: {ais['event_time_utc'].max()} (>{STALENESS_THRESHOLDS['ais_position']}h threshold)"],
                None, False, ["FOC_OPERATOR"],
            ))

    # Noon reports
    noon = store.noon_reports[store.noon_reports["canonical_vessel_id"] == vid]
    if not noon.empty:
        latest = _parse_safe(noon["reported_at"].max())
        if latest and (REF_TIME - latest).total_seconds() > STALENESS_THRESHOLDS["noon_report"] * 3600:
            results.append(_make_exposure(
                vid, "EXP-11", "Stale Noon Report", "MEDIUM", "DATA_INTEGRITY",
                ["stale_noon_report"], [],
                [f"Last noon report: {noon['reported_at'].max()} (>{STALENESS_THRESHOLDS['noon_report']}h threshold)"],
                None, False, ["FOC_OPERATOR"],
            ))
    return results


def _check_ballast_gap(store, vid) -> list:
    """EXP-10: Ballast water records incomplete for next port entry."""
    results = []
    incomplete = store.ballast_water_operations[
        (store.ballast_water_operations["canonical_vessel_id"] == vid) &
        (store.ballast_water_operations["record_status"] == "PLANNED") &
        (store.ballast_water_operations["operation_type"].isin(["DISCHARGE", "TREATMENT"]))
    ]
    if not incomplete.empty:
        ops = incomplete["operation_type"].tolist()
        results.append(_make_exposure(
            vid, "EXP-10", "Ballast Water Record Gap", "HIGH", "ENVIRONMENTAL",
            ["ballast_record_incomplete"],
            incomplete["operation_id"].tolist(),
            [f"{len(incomplete)} planned ballast operation(s) not yet completed ({', '.join(ops)})"],
            None, True, ["ENVIRONMENTAL_MANAGER", "MARINE_SUPERINTENDENT"],
        ))
    return results


def _check_incident_open(store, vid) -> list:
    """Surface open incidents as safety exposures."""
    results = []
    open_inc = store.incident_near_miss[
        (store.incident_near_miss["canonical_vessel_id"] == vid) &
        (store.incident_near_miss["corrective_action_status"].isin(["OPEN", "IN_PROGRESS"]))
    ]
    for _, inc in open_inc.iterrows():
        sev = "HIGH" if inc.get("severity_band") in ("SIGNIFICANT", "NEAR_MISS") else "MEDIUM"
        results.append(_make_exposure(
            vid, "EXP-INCIDENT", "Open Incident/Near-Miss", sev, "SAFETY",
            ["incident_" + str(inc.get("category", "unknown")).lower()],
            [inc["incident_id"]],
            [f"{inc.get('severity_band','?')} {inc.get('category','?')}: {inc.get('summary','?')} "
             f"(status: {inc['corrective_action_status']}, date: {inc.get('event_date','?')})"],
            None, True, ["DPA", "MARINE_SUPERINTENDENT"],
        ))
    return results
