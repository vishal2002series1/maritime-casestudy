"""Fleet service — queries for fleet overview, vessel detail, decisions."""
from __future__ import annotations

import json
from datetime import datetime
from typing import Optional

from backend.config import DB_PATH, SEVERITY_SCORES, DOMAIN_WEIGHTS
from backend.database import get_connection


def get_fleet_overview(domain_filter: Optional[str] = None) -> list[dict]:
    """Get all vessels ranked by attention score with exposure summary."""
    conn = get_connection(DB_PATH)
    cur = conn.cursor()

    vessels = cur.execute("""
        SELECT v.vessel_id, v.vessel_name, v.vessel_type, v.imo_number, v.flag_state,
               v.operating_status
        FROM vessels v ORDER BY v.vessel_name
    """).fetchall()

    result = []
    for v in vessels:
        vid = v["vessel_id"]

        # Get exposures
        exposures = cur.execute("""
            SELECT rule_id, rule_name, severity, domain, domain_signals,
                   evidence_summaries, decision_window_minutes, is_safety_category, authority_roles
            FROM exposures WHERE vessel_id = ?
        """, (vid,)).fetchall()

        # Apply domain filter
        if domain_filter:
            domain_map = {
                "marine": ["COMMERCIAL", "DATA_INTEGRITY"],
                "technical": ["TECHNICAL"],
                "crew": ["CREW"],
                "cargo": ["CARGO"],
                "environmental": ["ENVIRONMENTAL"],
                "cyber": ["CYBER"],
                "safety": ["SAFETY"],
            }
            allowed_domains = domain_map.get(domain_filter.lower(), [])
            # Safety always visible regardless of filter
            filtered = [e for e in exposures if dict(e)["domain"] in allowed_domains or dict(e)["is_safety_category"]]
        else:
            filtered = exposures

        # Calculate attention score
        score = 0.0
        for e in filtered:
            sev = SEVERITY_SCORES.get(dict(e)["severity"], 0)
            domain = dict(e)["domain"]
            weight = DOMAIN_WEIGHTS.get(domain, 0.7)
            score += sev * weight

        # Count by severity
        severity_counts = {}
        for e in filtered:
            s = dict(e)["severity"]
            severity_counts[s] = severity_counts.get(s, 0) + 1

        # Decision window (minimum across all exposures)
        windows = [dict(e)["decision_window_minutes"] for e in filtered
                    if dict(e)["decision_window_minutes"] is not None]
        min_window = min(windows) if windows else None

        # Get active voyage info
        active_voyage = cur.execute("""
            SELECT voyage_id, origin_port, destination_port, latest_eta, voyage_status
            FROM voyages WHERE vessel_id = ? AND voyage_status = 'ACTIVE' LIMIT 1
        """, (vid,)).fetchone()

        # Get latest position
        latest_pos = cur.execute("""
            SELECT latitude, longitude, speed_over_ground_kn, event_time_utc
            FROM ais_positions WHERE canonical_vessel_id = ?
            ORDER BY event_time_utc DESC LIMIT 1
        """, (vid,)).fetchone()

        result.append({
            "vessel_id": vid,
            "vessel_name": v["vessel_name"],
            "vessel_type": v["vessel_type"],
            "imo_number": v["imo_number"],
            "flag_state": v["flag_state"],
            "attention_score": round(score, 1),
            "exposure_count": len(filtered),
            "severity_counts": severity_counts,
            "decision_window_minutes": min_window,
            "active_voyage": dict(active_voyage) if active_voyage else None,
            "latest_position": dict(latest_pos) if latest_pos else None,
            "exposures": [dict(e) for e in filtered],
        })

    # Sort by attention score descending
    result.sort(key=lambda x: x["attention_score"], reverse=True)
    conn.close()
    return result


def get_vessel_detail(vessel_id: str) -> dict:
    """Get comprehensive vessel detail with all domain evidence."""
    conn = get_connection(DB_PATH)
    cur = conn.cursor()

    vessel = cur.execute("SELECT * FROM vessels WHERE vessel_id = ?", (vessel_id,)).fetchone()
    if not vessel:
        return {}

    data = {"vessel": dict(vessel)}

    # Voyages
    data["voyages"] = [dict(r) for r in cur.execute(
        "SELECT * FROM voyages WHERE vessel_id = ? ORDER BY planned_departure_utc", (vessel_id,)).fetchall()]

    # Port calls
    voyage_ids = [v["voyage_id"] for v in data["voyages"]]
    if voyage_ids:
        placeholders = ",".join("?" * len(voyage_ids))
        data["port_calls"] = [dict(r) for r in cur.execute(
            f"SELECT * FROM port_calls WHERE voyage_id IN ({placeholders}) ORDER BY eta_reported",
            voyage_ids).fetchall()]
    else:
        data["port_calls"] = []

    # AIS positions (last 50)
    data["ais_positions"] = [dict(r) for r in cur.execute(
        "SELECT * FROM ais_positions WHERE canonical_vessel_id = ? ORDER BY event_time_utc DESC LIMIT 50",
        (vessel_id,)).fetchall()]

    # Noon reports
    data["noon_reports"] = [dict(r) for r in cur.execute(
        "SELECT * FROM noon_reports WHERE canonical_vessel_id = ? ORDER BY reported_at DESC",
        (vessel_id,)).fetchall()]

    # Engine telemetry (last 200)
    data["engine_telemetry"] = [dict(r) for r in cur.execute(
        "SELECT * FROM engine_telemetry WHERE canonical_vessel_id = ? ORDER BY event_time_utc DESC LIMIT 200",
        (vessel_id,)).fetchall()]

    # Maintenance work orders
    data["work_orders"] = [dict(r) for r in cur.execute(
        "SELECT * FROM maintenance_work_orders WHERE canonical_vessel_id = ? ORDER BY priority, due_date",
        (vessel_id,)).fetchall()]

    # Spare parts
    data["spare_parts"] = [dict(r) for r in cur.execute(
        "SELECT * FROM spare_parts_inventory WHERE canonical_vessel_id = ?", (vessel_id,)).fetchall()]

    # Crew assignments (no personal data — rank and ref only)
    data["crew"] = [dict(r) for r in cur.execute(
        "SELECT crew_ref, rank, join_date, planned_signoff_date, relief_status, "
        "certificate_valid_to, qualification_profile FROM crew_assignments "
        "WHERE canonical_vessel_id = ?", (vessel_id,)).fetchall()]

    # Hours of rest
    data["hours_of_rest"] = [dict(r) for r in cur.execute(
        "SELECT rest_record_id, crew_ref, record_date, rest_hours_24h, rest_hours_7d, "
        "watch_pattern, record_submitted_at FROM hours_of_rest "
        "WHERE canonical_vessel_id = ? ORDER BY record_date DESC",
        (vessel_id,)).fetchall()]

    # Bunker deliveries
    data["bunker_deliveries"] = [dict(r) for r in cur.execute(
        "SELECT * FROM bunker_deliveries WHERE canonical_vessel_id = ?", (vessel_id,)).fetchall()]

    # Bunker inventory
    data["bunker_inventory"] = [dict(r) for r in cur.execute(
        "SELECT * FROM bunker_inventory WHERE canonical_vessel_id = ? ORDER BY snapshot_time DESC",
        (vessel_id,)).fetchall()]

    # Fuel lab results
    data["fuel_lab_results"] = [dict(r) for r in cur.execute(
        "SELECT * FROM fuel_lab_results WHERE canonical_vessel_id = ?", (vessel_id,)).fetchall()]

    # Certificates
    data["certificates"] = [dict(r) for r in cur.execute(
        "SELECT * FROM certificates WHERE canonical_vessel_id = ? ORDER BY valid_to",
        (vessel_id,)).fetchall()]

    # Cargo manifest
    data["cargo"] = [dict(r) for r in cur.execute(
        "SELECT * FROM cargo_manifest WHERE canonical_vessel_id = ?", (vessel_id,)).fetchall()]

    # Reefer status
    data["reefer_status"] = [dict(r) for r in cur.execute(
        "SELECT * FROM reefer_container_status WHERE canonical_vessel_id = ? ORDER BY event_time_utc DESC",
        (vessel_id,)).fetchall()]

    # Dangerous goods
    data["dangerous_goods"] = [dict(r) for r in cur.execute(
        "SELECT * FROM dangerous_goods_declarations WHERE canonical_vessel_id = ?", (vessel_id,)).fetchall()]

    # Ballast water
    data["ballast_water"] = [dict(r) for r in cur.execute(
        "SELECT * FROM ballast_water_operations WHERE canonical_vessel_id = ? ORDER BY operation_time",
        (vessel_id,)).fetchall()]

    # Emissions
    data["emissions"] = [dict(r) for r in cur.execute(
        "SELECT * FROM emissions_daily WHERE canonical_vessel_id = ? ORDER BY record_date",
        (vessel_id,)).fetchall()]

    # Charter obligations
    data["charter_obligations"] = [dict(r) for r in cur.execute(
        "SELECT * FROM charterparty_obligations WHERE canonical_vessel_id = ?", (vessel_id,)).fetchall()]

    # Weather forecasts
    data["weather"] = [dict(r) for r in cur.execute(
        "SELECT * FROM weather_route_forecasts WHERE canonical_vessel_id = ? ORDER BY forecast_valid_time",
        (vessel_id,)).fetchall()]

    # Incidents
    data["incidents"] = [dict(r) for r in cur.execute(
        "SELECT * FROM incident_near_miss WHERE canonical_vessel_id = ? ORDER BY event_date DESC",
        (vessel_id,)).fetchall()]

    # Cyber events
    data["cyber_events"] = [dict(r) for r in cur.execute(
        "SELECT * FROM cyber_security_events WHERE canonical_vessel_id = ? ORDER BY event_time",
        (vessel_id,)).fetchall()]

    # Fleet messages
    data["messages"] = [dict(r) for r in cur.execute(
        "SELECT * FROM fleet_messages WHERE canonical_vessel_id = ? ORDER BY message_time DESC",
        (vessel_id,)).fetchall()]

    # Vendor service events
    data["vendor_events"] = [dict(r) for r in cur.execute(
        "SELECT * FROM vendor_service_events WHERE canonical_vessel_id = ?", (vessel_id,)).fetchall()]

    # Port notices (for ports in this vessel's port calls)
    port_codes = list(set(pc["port_code"] for pc in data["port_calls"]))
    if port_codes:
        placeholders = ",".join("?" * len(port_codes))
        data["port_notices"] = [dict(r) for r in cur.execute(
            f"SELECT * FROM port_notices WHERE port_code IN ({placeholders}) ORDER BY port_code, revision",
            port_codes).fetchall()]
    else:
        data["port_notices"] = []

    # Exposures
    data["exposures"] = [dict(r) for r in cur.execute(
        "SELECT * FROM exposures WHERE vessel_id = ? ORDER BY severity DESC", (vessel_id,)).fetchall()]

    # Decisions
    data["decisions"] = [dict(r) for r in cur.execute(
        "SELECT * FROM decisions WHERE vessel_id = ? ORDER BY created_at DESC", (vessel_id,)).fetchall()]

    conn.close()
    return data


def get_safety_feed() -> list[dict]:
    """DPA safety event feed — all safety-category exposures + open incidents fleet-wide."""
    conn = get_connection(DB_PATH)
    cur = conn.cursor()

    safety_exposures = cur.execute("""
        SELECT e.*, v.vessel_name, v.vessel_type
        FROM exposures e
        JOIN vessels v ON e.vessel_id = v.vessel_id
        WHERE e.is_safety_category = 1
        ORDER BY
            CASE e.severity WHEN 'CRITICAL' THEN 0 WHEN 'HIGH' THEN 1 WHEN 'MEDIUM' THEN 2 ELSE 3 END,
            e.vessel_id
    """).fetchall()

    # Check if any safety events have been deferred
    deferred = cur.execute("""
        SELECT d.*, v.vessel_name FROM decisions d
        JOIN vessels v ON d.vessel_id = v.vessel_id
        WHERE d.decision_type = 'DEFER'
        AND d.condition_ref IN (SELECT exposure_id FROM exposures WHERE is_safety_category = 1)
    """).fetchall()

    conn.close()
    return {
        "safety_exposures": [dict(r) for r in safety_exposures],
        "deferred_safety": [dict(r) for r in deferred],
    }


def record_decision(vessel_id: str, condition_ref: str, decision_text: str,
                     decision_type: str, evidence_ids: list, authority_role: str,
                     operator_id: str, operator_role: str,
                     deferral_reason: str = None, deferral_expires: str = None) -> str:
    """Record an immutable decision. Returns decision_id."""
    import uuid
    decision_id = str(uuid.uuid4())
    created_at = datetime.utcnow().isoformat() + "Z"

    conn = get_connection(DB_PATH)
    conn.execute("""INSERT INTO decisions VALUES (?,?,?,?,?,?,?,?,?,?,?,?,?)""",
                 (decision_id, vessel_id, condition_ref, decision_text, decision_type,
                  json.dumps(evidence_ids), authority_role, operator_id, operator_role,
                  created_at, deferral_reason, deferral_expires, 1))
    conn.commit()
    conn.close()
    return decision_id


def get_decision_log(vessel_id: Optional[str] = None) -> list[dict]:
    """Get decision audit trail, optionally filtered by vessel."""
    conn = get_connection(DB_PATH)
    if vessel_id:
        rows = conn.execute(
            "SELECT d.*, v.vessel_name FROM decisions d "
            "JOIN vessels v ON d.vessel_id = v.vessel_id "
            "WHERE d.vessel_id = ? ORDER BY d.created_at DESC", (vessel_id,)).fetchall()
    else:
        rows = conn.execute(
            "SELECT d.*, v.vessel_name FROM decisions d "
            "JOIN vessels v ON d.vessel_id = v.vessel_id "
            "ORDER BY d.created_at DESC").fetchall()
    conn.close()
    return [dict(r) for r in rows]


def get_system_status() -> dict:
    """Get data freshness and connectivity status per source system."""
    conn = get_connection(DB_PATH)
    cur = conn.cursor()

    status = {}
    queries = {
        "AIS_EXT": "SELECT MAX(event_time_utc) as latest, COUNT(*) as count FROM ais_positions",
        "VESSEL_NR": "SELECT MAX(reported_at) as latest, COUNT(*) as count FROM noon_reports",
        "ENG_HIST": "SELECT MAX(event_time_utc) as latest, COUNT(*) as count FROM engine_telemetry",
        "PMS": "SELECT MAX(last_updated) as latest, COUNT(*) as count FROM maintenance_work_orders",
        "CREW": "SELECT MAX(join_date) as latest, COUNT(*) as count FROM crew_assignments",
        "REST": "SELECT MAX(record_submitted_at) as latest, COUNT(*) as count FROM hours_of_rest",
        "BUNKER": "SELECT MAX(snapshot_time) as latest, COUNT(*) as count FROM bunker_inventory",
        "LAB": "SELECT MAX(result_issued_at) as latest, COUNT(*) as count FROM fuel_lab_results",
        "CERT": "SELECT MAX(last_verified_at) as latest, COUNT(*) as count FROM certificates",
        "CARGO": "SELECT MAX(manifest_updated_at) as latest, COUNT(*) as count FROM cargo_manifest",
        "REEFER": "SELECT MAX(event_time_utc) as latest, COUNT(*) as count FROM reefer_container_status",
        "DG": "SELECT MAX(declaration_received_at) as latest, COUNT(*) as count FROM dangerous_goods_declarations",
        "BWM": "SELECT MAX(record_received_at) as latest, COUNT(*) as count FROM ballast_water_operations",
        "ENV": "SELECT MAX(submitted_at) as latest, COUNT(*) as count FROM emissions_daily",
        "CHARTER": "SELECT MAX(last_updated) as latest, COUNT(*) as count FROM charterparty_obligations",
        "WEATHER": "SELECT MAX(forecast_issued_at) as latest, COUNT(*) as count FROM weather_route_forecasts",
        "INCIDENT": "SELECT MAX(reported_at) as latest, COUNT(*) as count FROM incident_near_miss",
        "CYBER": "SELECT MAX(received_at) as latest, COUNT(*) as count FROM cyber_security_events",
        "AGENT_MSG": "SELECT MAX(received_at) as latest, COUNT(*) as count FROM fleet_messages",
    }

    for system, query in queries.items():
        row = cur.execute(query).fetchone()
        status[system] = {
            "source_system": system,
            "last_data_received": row["latest"] if row else None,
            "record_count": row["count"] if row else 0,
            "status": "CONNECTED" if row and row["latest"] else "NO_DATA",
        }

    conn.close()
    return status
