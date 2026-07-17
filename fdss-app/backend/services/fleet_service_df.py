"""Fleet service — reads from in-memory DataStore, writes decisions to PostgreSQL.

No ingestion step. CSVs are read directly into pandas.
PostgreSQL is used ONLY for the mutable, append-only decisions table.
"""
from __future__ import annotations

import json
import logging
import uuid
from datetime import datetime
from pathlib import Path
from typing import Optional

import pandas as pd
import psycopg2
import psycopg2.extras

from backend.config import SEVERITY_SCORES, DOMAIN_WEIGHTS, PG_HOST, PG_PORT, PG_DB, PG_USER, PG_PASSWORD
from backend.data_store import DataStore

logger = logging.getLogger(__name__)

PENDING_DECISIONS_PATH = Path(__file__).resolve().parent / "pending_decisions.jsonl"

# --- PostgreSQL decisions store ---

def _pg_conn():
    return psycopg2.connect(
        host=PG_HOST, port=PG_PORT, dbname=PG_DB,
        user=PG_USER, password=PG_PASSWORD,
    )


def _ensure_decisions_table():
    conn = _pg_conn()
    cur = conn.cursor()
    cur.execute("""
        CREATE TABLE IF NOT EXISTS decisions (
            decision_id TEXT PRIMARY KEY,
            vessel_id TEXT NOT NULL,
            condition_ref TEXT,
            decision_text TEXT,
            decision_type TEXT CHECK(decision_type IN ('PROCEED','DEFER','ESCALATE','REJECT')),
            evidence_ids JSONB DEFAULT '[]',
            authority_role TEXT,
            operator_id TEXT,
            operator_role TEXT,
            created_at TIMESTAMPTZ DEFAULT NOW(),
            deferral_reason TEXT,
            deferral_expires TIMESTAMPTZ,
            synced BOOLEAN DEFAULT TRUE
        );
    """)
    conn.commit()
    cur.close()
    conn.close()


# Initialize table on import
try:
    _ensure_decisions_table()
except Exception as e:
    logger.warning("Could not connect to PostgreSQL for decisions table: %s", e)


# --- Fleet overview ---

def get_fleet_overview(store: DataStore, domain_filter: Optional[str] = None) -> list[dict]:
    """All vessels ranked by attention score with exposure summary."""
    result = []
    exposures = store.exposures

    for _, v in store.vessels.iterrows():
        vid = v["vessel_id"]

        # Get this vessel's exposures
        if not exposures.empty:
            v_exp = exposures[exposures["vessel_id"] == vid]
        else:
            v_exp = pd.DataFrame()

        # Apply domain filter (safety always visible)
        if domain_filter and not v_exp.empty:
            domain_map = {
                "marine": ["COMMERCIAL", "DATA_INTEGRITY"],
                "technical": ["TECHNICAL"],
                "crew": ["CREW"],
                "cargo": ["CARGO"],
                "environmental": ["ENVIRONMENTAL"],
                "cyber": ["CYBER"],
                "safety": ["SAFETY"],
            }
            allowed = domain_map.get(domain_filter.lower(), [])
            v_exp = v_exp[(v_exp["domain"].isin(allowed)) | (v_exp["is_safety_category"] == True)]

        # Attention score
        score = 0.0
        for _, e in v_exp.iterrows():
            sev = SEVERITY_SCORES.get(e["severity"], 0)
            weight = DOMAIN_WEIGHTS.get(e["domain"], 0.7)
            score += sev * weight

        # Severity counts
        sev_counts = v_exp["severity"].value_counts().to_dict() if not v_exp.empty else {}

        # Decision window
        windows = v_exp["decision_window_minutes"].dropna().tolist() if not v_exp.empty else []
        min_window = int(min(windows)) if windows else None

        # Active voyage
        active = store.voyages[
            (store.voyages["canonical_vessel_id"] == vid) &
            (store.voyages["voyage_status"] == "ACTIVE")
        ]
        active_voyage = active.iloc[0].to_dict() if not active.empty else None

        # Latest AIS position
        ais = store.ais_positions[store.ais_positions["canonical_vessel_id"] == vid]
        if not ais.empty:
            latest_pos = ais.sort_values("event_time_utc", ascending=False).iloc[0][
                ["latitude", "longitude", "speed_over_ground_kn", "event_time_utc"]
            ].to_dict()
        else:
            latest_pos = None

        result.append({
            "vessel_id": vid,
            "vessel_name": v["vessel_name"],
            "vessel_type": v["vessel_type"],
            "imo_number": v.get("imo_number", ""),
            "flag_state": v.get("flag_state", ""),
            "attention_score": round(score, 1),
            "exposure_count": len(v_exp),
            "severity_counts": sev_counts,
            "decision_window_minutes": min_window,
            "active_voyage": active_voyage,
            "latest_position": latest_pos,
            "exposures": v_exp.to_dict("records") if not v_exp.empty else [],
        })

    result.sort(key=lambda x: x["attention_score"], reverse=True)
    return result


# --- Vessel detail ---

def get_vessel_detail(store: DataStore, vessel_id: str) -> dict:
    """Comprehensive vessel detail — all domain evidence from DataFrames."""
    v_row = store.vessels[store.vessels["vessel_id"] == vessel_id]
    if v_row.empty:
        return {}

    data = {"vessel": v_row.iloc[0].to_dict()}
    vid = vessel_id

    # Helper: filter by canonical_vessel_id
    def _fv(df: pd.DataFrame, col: str = "canonical_vessel_id") -> list[dict]:
        if df.empty or col not in df.columns:
            return []
        return df[df[col] == vid].to_dict("records")

    data["voyages"] = _fv(store.voyages)
    voyage_ids = [v["voyage_id"] for v in data["voyages"]]

    # Port calls via voyage_id
    if voyage_ids and not store.port_calls.empty:
        data["port_calls"] = store.port_calls[store.port_calls["voyage_id"].isin(voyage_ids)].to_dict("records")
    else:
        data["port_calls"] = []

    data["ais_positions"] = _fv(store.ais_positions)
    data["noon_reports"] = _fv(store.noon_reports)
    data["engine_telemetry"] = _fv(store.engine_telemetry)
    data["work_orders"] = _fv(store.maintenance_work_orders)
    data["spare_parts"] = _fv(store.spare_parts_inventory)

    # Crew — minimize personal data (SEC-05)
    crew_df = store.crew_assignments[store.crew_assignments["canonical_vessel_id"] == vid]
    if not crew_df.empty:
        keep = ["crew_ref", "rank", "join_date", "planned_signoff_date", "relief_status",
                "certificate_valid_to", "qualification_profile"]
        data["crew"] = crew_df[[c for c in keep if c in crew_df.columns]].to_dict("records")
    else:
        data["crew"] = []

    data["hours_of_rest"] = _fv(store.hours_of_rest)
    data["bunker_deliveries"] = _fv(store.bunker_deliveries)
    data["bunker_inventory"] = _fv(store.bunker_inventory)
    data["fuel_lab_results"] = _fv(store.fuel_lab_results)
    data["certificates"] = _fv(store.certificates)
    data["cargo"] = _fv(store.cargo_manifest)
    data["reefer_status"] = _fv(store.reefer_container_status)
    data["dangerous_goods"] = _fv(store.dangerous_goods_declarations)
    data["ballast_water"] = _fv(store.ballast_water_operations)
    data["emissions"] = _fv(store.emissions_daily)
    data["charter_obligations"] = _fv(store.charterparty_obligations)
    data["weather"] = _fv(store.weather_route_forecasts)
    data["incidents"] = _fv(store.incident_near_miss)
    data["cyber_events"] = _fv(store.cyber_security_events)
    data["messages"] = _fv(store.fleet_messages)
    data["vendor_events"] = _fv(store.vendor_service_events)

    # Port notices for ports in this vessel's port calls
    port_codes = list(set(pc.get("port_code", "") for pc in data["port_calls"]))
    if port_codes and not store.port_notices.empty and "port_code" in store.port_notices.columns:
        data["port_notices"] = store.port_notices[store.port_notices["port_code"].isin(port_codes)].to_dict("records")
    else:
        data["port_notices"] = []

    # Exposures
    if not store.exposures.empty:
        data["exposures"] = store.exposures[store.exposures["vessel_id"] == vid].to_dict("records")
    else:
        data["exposures"] = []

    # Decisions from SQLite
    data["decisions"] = get_decision_log(vessel_id=vid)

    return data


# --- Safety feed ---

def get_safety_feed(store: DataStore) -> dict:
    """DPA safety event feed — all safety-category exposures fleet-wide."""
    if store.exposures.empty:
        return {"safety_exposures": [], "deferred_safety": []}

    safety = store.exposures[store.exposures["is_safety_category"] == True].copy()

    # Merge vessel names
    safety = safety.merge(
        store.vessels[["vessel_id", "vessel_name", "vessel_type"]],
        on="vessel_id", how="left"
    )

    # Sort by severity
    sev_order = {"CRITICAL": 0, "HIGH": 1, "MEDIUM": 2, "LOW": 3}
    safety["_sev_order"] = safety["severity"].map(sev_order)
    safety = safety.sort_values("_sev_order").drop(columns=["_sev_order"])

    # Check deferred safety decisions from PostgreSQL
    deferred = []
    try:
        conn = _pg_conn()
        cur = conn.cursor(cursor_factory=psycopg2.extras.RealDictCursor)
        cur.execute("SELECT * FROM decisions WHERE decision_type = 'DEFER'")
        deferred = cur.fetchall()
        cur.close()
        conn.close()
    except Exception as e:
        logger.warning("Could not fetch deferred decisions: %s", e)

    return {
        "safety_exposures": safety.to_dict("records"),
        "deferred_safety": deferred,
    }


# --- Decision recording ---

def _append_pending_decision(record: dict) -> None:
    PENDING_DECISIONS_PATH.parent.mkdir(parents=True, exist_ok=True)
    with PENDING_DECISIONS_PATH.open("a", encoding="utf-8") as f:
        f.write(json.dumps(record) + "\n")


def _read_pending_decisions() -> list[dict]:
    if not PENDING_DECISIONS_PATH.exists():
        return []
    rows = []
    with PENDING_DECISIONS_PATH.open("r", encoding="utf-8") as f:
        for line in f:
            line = line.strip()
            if not line:
                continue
            try:
                rows.append(json.loads(line))
            except json.JSONDecodeError:
                continue
    return rows


def record_decision(vessel_id: str, condition_ref: str, decision_text: str,
                    decision_type: str, evidence_ids: list, authority_role: str,
                    operator_id: str, operator_role: str,
                    deferral_reason: str = None, deferral_expires: str = None) -> str:
    """Record an immutable decision to PostgreSQL. Falls back to local queue."""
    decision_id = str(uuid.uuid4())
    created_at = datetime.utcnow().isoformat() + "Z"

    try:
        conn = _pg_conn()
        cur = conn.cursor()
        cur.execute("""
            INSERT INTO decisions
                (decision_id, vessel_id, condition_ref, decision_text, decision_type,
                 evidence_ids, authority_role, operator_id, operator_role,
                 created_at, deferral_reason, deferral_expires, synced)
            VALUES (%s, %s, %s, %s, %s, %s, %s, %s, %s, %s, %s, %s, %s)
        """, (decision_id, vessel_id, condition_ref, decision_text, decision_type,
              json.dumps(evidence_ids), authority_role, operator_id, operator_role,
              created_at, deferral_reason, deferral_expires, True))
        conn.commit()
        cur.close()
        conn.close()
        return decision_id
    except Exception as e:
        logger.warning("Decision queued locally due to DB error: %s", e)
        _append_pending_decision({
            "decision_id": decision_id,
            "vessel_id": vessel_id,
            "condition_ref": condition_ref,
            "decision_text": decision_text,
            "decision_type": decision_type,
            "evidence_ids": json.dumps(evidence_ids),
            "authority_role": authority_role,
            "operator_id": operator_id,
            "operator_role": operator_role,
            "created_at": created_at,
            "deferral_reason": deferral_reason,
            "deferral_expires": deferral_expires,
            "synced": False,
        })
        return decision_id


def get_decision_log(vessel_id: Optional[str] = None) -> list[dict]:
    """Decision audit trail from PostgreSQL plus locally queued records."""
    rows = []
    try:
        conn = _pg_conn()
        cur = conn.cursor(cursor_factory=psycopg2.extras.RealDictCursor)
        if vessel_id:
            cur.execute("SELECT * FROM decisions WHERE vessel_id = %s ORDER BY created_at DESC",
                       (vessel_id,))
        else:
            cur.execute("SELECT * FROM decisions ORDER BY created_at DESC")
        rows = cur.fetchall()
        cur.close()
        conn.close()
        for row in rows:
            for key in ("created_at", "deferral_expires"):
                if row.get(key) and hasattr(row[key], "isoformat"):
                    row[key] = row[key].isoformat()
            if row.get("evidence_ids") and isinstance(row["evidence_ids"], list):
                row["evidence_ids"] = json.dumps(row["evidence_ids"])
    except Exception as e:
        logger.warning("Could not fetch decisions: %s", e)

    pending = _read_pending_decisions()
    if vessel_id:
        pending = [p for p in pending if p.get("vessel_id") == vessel_id]
    return pending + rows


# --- System status ---

def get_system_status(store: DataStore) -> dict:
    """Data freshness per source domain."""
    sources = {
        "AIS_EXT": ("ais_positions", "event_time_utc"),
        "VESSEL_NR": ("noon_reports", "reported_at"),
        "ENG_HIST": ("engine_telemetry", "event_time_utc"),
        "PMS": ("maintenance_work_orders", "last_updated"),
        "CREW": ("crew_assignments", "join_date"),
        "REST": ("hours_of_rest", "record_submitted_at"),
        "BUNKER": ("bunker_inventory", "snapshot_time"),
        "LAB": ("fuel_lab_results", "result_issued_at"),
        "CERT": ("certificates", "last_verified_at"),
        "CARGO": ("cargo_manifest", "manifest_updated_at"),
        "REEFER": ("reefer_container_status", "event_time_utc"),
        "DG": ("dangerous_goods_declarations", "declaration_received_at"),
        "BWM": ("ballast_water_operations", "record_received_at"),
        "ENV": ("emissions_daily", "submitted_at"),
        "CHARTER": ("charterparty_obligations", "last_updated"),
        "WEATHER": ("weather_route_forecasts", "forecast_issued_at"),
        "INCIDENT": ("incident_near_miss", "reported_at"),
        "CYBER": ("cyber_security_events", "received_at"),
        "AGENT_MSG": ("fleet_messages", "received_at"),
    }

    status = {}
    for sys_code, (attr, time_col) in sources.items():
        df = getattr(store, attr, pd.DataFrame())
        if df.empty:
            status[sys_code] = {"source_system": sys_code, "last_data_received": None,
                                "record_count": 0, "status": "NO_DATA"}
        else:
            latest = df[time_col].max() if time_col in df.columns else None
            status[sys_code] = {
                "source_system": sys_code,
                "last_data_received": str(latest) if pd.notna(latest) else None,
                "record_count": len(df),
                "status": "CONNECTED" if pd.notna(latest) else "NO_DATA",
            }
    return status
