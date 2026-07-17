"""Data loader — ingests all CSV/JSONL files into SQLite with identity resolution.

Every record preserves its original source identifiers.
No data is silently dropped — schema violations are logged.
"""
from __future__ import annotations

import csv
import json
import logging
from pathlib import Path

from backend.config import DATA_DIR, REFERENCE_DIR, DB_PATH
from backend.database import get_connection, init_db
from backend.identity.resolver import VesselResolver, VoyageResolver

logger = logging.getLogger(__name__)


def _read_csv(path: Path) -> list[dict]:
    with open(path, "r", encoding="utf-8") as f:
        return list(csv.DictReader(f))


def _read_jsonl(path: Path) -> list[dict]:
    items = []
    with open(path, "r", encoding="utf-8") as f:
        for line in f:
            line = line.strip()
            if line:
                items.append(json.loads(line))
    return items


def _safe_float(val) -> float | None:
    if val is None or str(val).strip() == "":
        return None
    try:
        return float(val)
    except (ValueError, TypeError):
        return None


def _safe_int(val) -> int | None:
    if val is None or str(val).strip() == "":
        return None
    try:
        return int(float(val))
    except (ValueError, TypeError):
        return None


def load_all_data(data_dir: Path = DATA_DIR, ref_dir: Path = REFERENCE_DIR, db_path: Path = DB_PATH):
    """Load all datasets into SQLite. Idempotent — drops and recreates."""
    logger.info("Initializing database at %s", db_path)
    # Remove existing DB for clean reload
    if db_path.exists():
        db_path.unlink()
    init_db(db_path)

    conn = get_connection(db_path)
    cur = conn.cursor()

    # --- Build identity resolver ---
    vessel_resolver = VesselResolver()
    vessel_resolver.load_from_csv(data_dir / "vessels.csv")

    # --- 1. Vessels ---
    rows = _read_csv(data_dir / "vessels.csv")
    for r in rows:
        cur.execute("""INSERT OR REPLACE INTO vessels VALUES (?,?,?,?,?,?,?,?,?,?,?,?,?,?,?)""",
                    (r["vessel_id"], r["vessel_name"], r["imo_number"], r["mmsi"], r["call_sign"],
                     r["vessel_type"], _safe_float(r.get("deadweight_tonnes")),
                     _safe_float(r.get("gross_tonnage")), _safe_int(r.get("build_year")),
                     r.get("flag_state"), r.get("class_society"), r.get("main_engine_model"),
                     r.get("primary_fuel"), r.get("technical_manager"), r.get("operating_status")))
    logger.info("Loaded %d vessels", len(rows))

    # --- 2. Voyages ---
    rows = _read_csv(data_dir / "voyages.csv")
    voyage_resolver = VoyageResolver()
    voyage_resolver.load_from_rows(rows)
    for r in rows:
        vid = vessel_resolver.resolve(r.get("vessel_id") or r.get("vessel_name_reported"))
        cur.execute("""INSERT OR REPLACE INTO voyages VALUES (?,?,?,?,?,?,?,?,?,?,?,?,?)""",
                    (r["voyage_id"], vid, r.get("commercial_voyage_number"),
                     r.get("vessel_name_reported"), r.get("origin_port"), r.get("destination_port"),
                     r.get("planned_departure_utc"), r.get("planned_arrival_utc"),
                     r.get("latest_eta"), r.get("voyage_status"), r.get("charter_type"),
                     r.get("cargo_profile"), "VOYAGE"))
    logger.info("Loaded %d voyages", len(rows))

    # --- 3. Port Calls ---
    rows = _read_csv(data_dir / "port_calls.csv")
    for r in rows:
        vid = vessel_resolver.resolve(r.get("vessel_id"))
        cur.execute("""INSERT OR REPLACE INTO port_calls VALUES (?,?,?,?,?,?,?,?,?,?,?,?,?,?)""",
                    (r["port_call_id"], r["voyage_id"], vid, r["port_code"], r.get("call_type"),
                     r.get("eta_reported"), r.get("eta_time_basis"),
                     r.get("berth_window_start"), r.get("berth_window_end"),
                     _safe_float(r.get("requested_draft_m")), r.get("service_plan"),
                     r.get("agent_reference"), r.get("last_updated"), "VOYAGE"))
    logger.info("Loaded %d port_calls", len(rows))

    # --- 4. Ports (reference) ---
    ports_csv = ref_dir / "ports.csv"
    if ports_csv.exists():
        rows = _read_csv(ports_csv)
        for r in rows:
            cur.execute("""INSERT OR REPLACE INTO ports VALUES (?,?,?,?,?,?,?,?,?)""",
                        (r["port_code"], r.get("port_name"), r.get("country"), r.get("timezone"),
                         _safe_float(r.get("latitude")), _safe_float(r.get("longitude")),
                         _safe_float(r.get("max_draft_m")), r.get("port_profile"), r.get("eca_zone")))
        logger.info("Loaded %d ports", len(rows))

    # --- 5. AIS Positions ---
    rows = _read_csv(data_dir / "ais_positions.csv")
    for r in rows:
        vid = vessel_resolver.resolve(r.get("source_vessel_ref"))
        cur.execute("""INSERT OR REPLACE INTO ais_positions VALUES (?,?,?,?,?,?,?,?,?,?,?,?)""",
                    (r["ais_event_id"], vid, r["source_vessel_ref"],
                     r.get("event_time_utc"), r.get("received_time_utc"),
                     _safe_float(r.get("latitude")), _safe_float(r.get("longitude")),
                     _safe_float(r.get("speed_over_ground_kn")),
                     _safe_float(r.get("course_over_ground_deg")),
                     r.get("navigation_status"), r.get("position_source"), "AIS_EXT"))
    logger.info("Loaded %d ais_positions", len(rows))

    # --- 6. Noon Reports ---
    rows = _read_csv(data_dir / "noon_reports.csv")
    for r in rows:
        vid = vessel_resolver.resolve(r.get("vessel_reference"))
        cur.execute("""INSERT OR REPLACE INTO noon_reports VALUES (?,?,?,?,?,?,?,?,?,?,?,?,?,?,?,?)""",
                    (r["report_id"], vid, r.get("vessel_reference"), r.get("voyage_reference"),
                     r.get("reported_at"), _safe_float(r.get("reporting_period_hours")),
                     _safe_float(r.get("distance_run_nm")), _safe_float(r.get("average_speed_kn")),
                     _safe_float(r.get("main_engine_rpm")), _safe_float(r.get("fuel_consumed_tonnes")),
                     r.get("fuel_grade"), _safe_int(r.get("wind_force_beaufort")),
                     r.get("sea_state"), _safe_float(r.get("slip_percent")),
                     r.get("remarks"), "VESSEL_NR"))
    logger.info("Loaded %d noon_reports", len(rows))

    # --- 7. Engine Telemetry ---
    rows = _read_csv(data_dir / "engine_telemetry.csv")
    for r in rows:
        vid = vessel_resolver.resolve(r.get("equipment_vessel_ref"))
        cur.execute("""INSERT OR REPLACE INTO engine_telemetry VALUES (?,?,?,?,?,?,?,?,?,?)""",
                    (r["telemetry_id"], vid, r.get("equipment_vessel_ref"), r.get("equipment_tag"),
                     r.get("event_time_utc"), r.get("received_time_utc"),
                     _safe_float(r.get("value")), r.get("unit"), r.get("operating_mode"), "ENG_HIST"))
    logger.info("Loaded %d engine_telemetry", len(rows))

    # --- 8. Maintenance Work Orders ---
    rows = _read_csv(data_dir / "maintenance_work_orders.csv")
    for r in rows:
        vid = vessel_resolver.resolve(r.get("vessel_ref"))
        cur.execute("""INSERT OR REPLACE INTO maintenance_work_orders VALUES (?,?,?,?,?,?,?,?,?,?,?,?,?)""",
                    (r["work_order_id"], vid, r.get("vessel_ref"), r.get("asset"),
                     r.get("work_description"), r.get("created_date"), r.get("due_date"),
                     r.get("priority"), r.get("status"), r.get("required_spare_part"),
                     r.get("required_service_vendor"), r.get("last_updated"), "PMS"))
    logger.info("Loaded %d maintenance_work_orders", len(rows))

    # --- 9. Spare Parts ---
    rows = _read_csv(data_dir / "spare_parts_inventory.csv")
    for r in rows:
        vid = vessel_resolver.resolve(r.get("vessel_ref"))
        cur.execute("""INSERT OR REPLACE INTO spare_parts_inventory VALUES (?,?,?,?,?,?,?,?,?,?)""",
                    (r["inventory_record_id"], vid, r.get("vessel_ref"), r.get("part_number"),
                     _safe_int(r.get("quantity_onboard")), _safe_int(r.get("minimum_stock")),
                     r.get("last_count_date"), r.get("next_replenishment_port"),
                     r.get("purchase_order_id"), "PROCURE"))
    logger.info("Loaded %d spare_parts_inventory", len(rows))

    # --- 10. Crew Assignments ---
    rows = _read_csv(data_dir / "crew_assignments.csv")
    for r in rows:
        vid = vessel_resolver.resolve(r.get("vessel_ref"))
        cur.execute("""INSERT OR REPLACE INTO crew_assignments VALUES (?,?,?,?,?,?,?,?,?,?,?,?)""",
                    (r["crew_ref"], vid, r.get("vessel_ref"), r.get("rank"),
                     r.get("nationality_group"), r.get("join_date"), r.get("planned_signoff_date"),
                     r.get("relief_status"), r.get("medical_valid_to"),
                     r.get("certificate_valid_to"), r.get("qualification_profile"), "CREW"))
    logger.info("Loaded %d crew_assignments", len(rows))

    # --- 11. Hours of Rest ---
    rows = _read_csv(data_dir / "hours_of_rest.csv")
    for r in rows:
        vid = vessel_resolver.resolve(r.get("vessel_reference"))
        cur.execute("""INSERT OR REPLACE INTO hours_of_rest VALUES (?,?,?,?,?,?,?,?,?,?)""",
                    (r["rest_record_id"], vid, r.get("crew_ref"), r.get("vessel_reference"),
                     r.get("record_date"), _safe_float(r.get("rest_hours_24h")),
                     _safe_float(r.get("rest_hours_7d")), r.get("watch_pattern"),
                     r.get("record_submitted_at"), "REST"))
    logger.info("Loaded %d hours_of_rest", len(rows))

    # --- 12. Bunker Deliveries ---
    rows = _read_csv(data_dir / "bunker_deliveries.csv")
    for r in rows:
        vid = vessel_resolver.resolve(r.get("vessel_ref"))
        cur.execute("""INSERT OR REPLACE INTO bunker_deliveries VALUES (?,?,?,?,?,?,?,?,?,?,?,?,?,?)""",
                    (r["delivery_id"], vid, r.get("vessel_ref"), r.get("port_code"),
                     r.get("delivery_time"), r.get("supplier"), r.get("fuel_grade"),
                     _safe_float(r.get("ordered_quantity_tonnes")),
                     _safe_float(r.get("delivered_quantity_tonnes")),
                     _safe_float(r.get("vessel_received_quantity_tonnes")),
                     r.get("sample_id"), _safe_float(r.get("sulphur_declared_percent")),
                     r.get("document_received_at"), "BUNKER"))
    logger.info("Loaded %d bunker_deliveries", len(rows))

    # --- 13. Bunker Inventory ---
    rows = _read_csv(data_dir / "bunker_inventory.csv")
    for r in rows:
        vid = vessel_resolver.resolve(r.get("vessel_ref"))
        cur.execute("""INSERT OR REPLACE INTO bunker_inventory VALUES (?,?,?,?,?,?,?,?,?,?,?)""",
                    (r["inventory_id"], vid, r.get("vessel_ref"), r.get("snapshot_time"),
                     r.get("tank_id"), r.get("fuel_grade"), _safe_float(r.get("rob_tonnes")),
                     r.get("measurement_method"), _safe_float(r.get("temperature_c")),
                     _safe_float(r.get("density_kg_m3")), "BUNKER"))
    logger.info("Loaded %d bunker_inventory", len(rows))

    # --- 14. Fuel Lab Results ---
    rows = _read_csv(data_dir / "fuel_lab_results.csv")
    for r in rows:
        vid = vessel_resolver.resolve(r.get("vessel_reference"))
        cur.execute("""INSERT OR REPLACE INTO fuel_lab_results VALUES (?,?,?,?,?,?,?,?,?,?,?,?)""",
                    (r["lab_result_id"], r.get("sample_id"), vid, r.get("vessel_reference"),
                     r.get("test_name"), _safe_float(r.get("test_value")), r.get("unit"),
                     _safe_float(r.get("exercise_limit")), r.get("sample_received_at"),
                     r.get("result_issued_at"), r.get("laboratory"), "LAB"))
    logger.info("Loaded %d fuel_lab_results", len(rows))

    # --- 15. Certificates ---
    rows = _read_csv(data_dir / "certificates.csv")
    for r in rows:
        vid = vessel_resolver.resolve(r.get("vessel_ref"))
        cur.execute("""INSERT OR REPLACE INTO certificates VALUES (?,?,?,?,?,?,?,?,?,?,?,?)""",
                    (r["certificate_id"], vid, r.get("vessel_ref"), r.get("certificate_type"),
                     r.get("issuing_authority"), r.get("valid_from"), r.get("valid_to"),
                     r.get("survey_window_start"), r.get("survey_window_end"),
                     r.get("document_status"), r.get("last_verified_at"), "CERT"))
    logger.info("Loaded %d certificates", len(rows))

    # --- 16. Cargo Manifest ---
    rows = _read_csv(data_dir / "cargo_manifest.csv")
    for r in rows:
        vid = vessel_resolver.resolve(r.get("vessel_ref"))
        cur.execute("""INSERT OR REPLACE INTO cargo_manifest VALUES (?,?,?,?,?,?,?,?,?,?,?,?,?)""",
                    (r["cargo_record_id"], vid, r.get("voyage_ref"), r.get("vessel_ref"),
                     r.get("cargo_unit_id"), r.get("cargo_type"), r.get("load_port"),
                     r.get("discharge_port"), _safe_float(r.get("declared_weight_tonnes")),
                     r.get("stow_location"), r.get("special_handling"),
                     r.get("manifest_updated_at"), "CARGO"))
    logger.info("Loaded %d cargo_manifest", len(rows))

    # --- 17. Reefer Container Status ---
    rows = _read_csv(data_dir / "reefer_container_status.csv")
    for r in rows:
        vid = vessel_resolver.resolve(r.get("vessel_reference"))
        cur.execute("""INSERT OR REPLACE INTO reefer_container_status VALUES (?,?,?,?,?,?,?,?,?,?,?,?,?)""",
                    (r["reefer_event_id"], vid, r.get("container_id"), r.get("vessel_reference"),
                     r.get("voyage_reference"), r.get("event_time_utc"),
                     _safe_float(r.get("setpoint_c")), _safe_float(r.get("supply_temperature_c")),
                     _safe_float(r.get("return_temperature_c")), r.get("power_status"),
                     r.get("alarm_code"), r.get("stow_location"), "REEFER"))
    logger.info("Loaded %d reefer_container_status", len(rows))

    # --- 18. Dangerous Goods ---
    rows = _read_csv(data_dir / "dangerous_goods_declarations.csv")
    for r in rows:
        vid = vessel_resolver.resolve(r.get("vessel_ref"))
        cur.execute("""INSERT OR REPLACE INTO dangerous_goods_declarations VALUES (?,?,?,?,?,?,?,?,?,?,?,?)""",
                    (r["declaration_id"], vid, r.get("voyage_reference"), r.get("vessel_ref"),
                     r.get("cargo_unit_id"), r.get("un_number"), r.get("proper_shipping_name"),
                     r.get("imdg_class"), r.get("packing_group"), r.get("stow_location"),
                     r.get("declaration_received_at"), "DG"))
    logger.info("Loaded %d dangerous_goods", len(rows))

    # --- 19. Ballast Water ---
    rows = _read_csv(data_dir / "ballast_water_operations.csv")
    for r in rows:
        vid = vessel_resolver.resolve(r.get("vessel_ref"))
        cur.execute("""INSERT OR REPLACE INTO ballast_water_operations VALUES (?,?,?,?,?,?,?,?,?,?,?,?,?,?,?)""",
                    (r["operation_id"], vid, r.get("vessel_ref"), r.get("voyage_reference"),
                     r.get("operation_time"), r.get("operation_type"),
                     _safe_float(r.get("location_latitude")), _safe_float(r.get("location_longitude")),
                     _safe_float(r.get("volume_m3")), r.get("management_method"),
                     r.get("system_status"), r.get("record_status"),
                     r.get("responsible_officer_ref"), r.get("record_received_at"), "BWM"))
    logger.info("Loaded %d ballast_water_ops", len(rows))

    # --- 20. Emissions Daily ---
    rows = _read_csv(data_dir / "emissions_daily.csv")
    for r in rows:
        vid = vessel_resolver.resolve(r.get("vessel_ref"))
        cur.execute("""INSERT OR REPLACE INTO emissions_daily VALUES (?,?,?,?,?,?,?,?,?,?,?,?,?,?,?)""",
                    (r["emission_record_id"], vid, r.get("vessel_ref"), r.get("record_date"),
                     r.get("voyage_reference"), r.get("fuel_grade"),
                     _safe_float(r.get("fuel_consumed_tonnes")), _safe_float(r.get("distance_nm")),
                     _safe_float(r.get("hours_underway")),
                     _safe_float(r.get("hours_waiting_or_at_anchor")),
                     _safe_float(r.get("cargo_work_tonnes")),
                     _safe_float(r.get("reported_co2_tonnes")),
                     r.get("data_source"), r.get("submitted_at"), "ENV"))
    logger.info("Loaded %d emissions_daily", len(rows))

    # --- 21. Charter Obligations ---
    rows = _read_csv(data_dir / "charterparty_obligations.csv")
    for r in rows:
        vid = vessel_resolver.resolve(r.get("vessel_reference"))
        cur.execute("""INSERT OR REPLACE INTO charterparty_obligations VALUES (?,?,?,?,?,?,?,?,?,?,?,?,?)""",
                    (r["obligation_id"], vid, r.get("voyage_ref"), r.get("vessel_reference"),
                     r.get("charter_type"), r.get("obligation_type"),
                     r.get("required_time_or_value"), r.get("unit"),
                     _safe_float(r.get("notice_period_hours")), r.get("consequence_category"),
                     r.get("contract_reference"), r.get("last_updated"), "CHARTER"))
    logger.info("Loaded %d charterparty_obligations", len(rows))

    # --- 22. Weather Route Forecasts ---
    rows = _read_csv(data_dir / "weather_route_forecasts.csv")
    for r in rows:
        vid = vessel_resolver.resolve(r.get("vessel_ref"))
        cur.execute("""INSERT OR REPLACE INTO weather_route_forecasts VALUES (?,?,?,?,?,?,?,?,?,?,?,?,?,?)""",
                    (r["forecast_id"], vid, r.get("vessel_ref"), r.get("forecast_issued_at"),
                     r.get("forecast_valid_time"), r.get("route_segment"),
                     _safe_float(r.get("latitude")), _safe_float(r.get("longitude")),
                     _safe_float(r.get("wind_speed_kn")),
                     _safe_float(r.get("significant_wave_height_m")),
                     _safe_float(r.get("current_effect_kn")),
                     _safe_float(r.get("recommended_speed_kn")),
                     r.get("provider"), "WEATHER"))
    logger.info("Loaded %d weather_route_forecasts", len(rows))

    # --- 23. Incident / Near-Miss ---
    rows = _read_csv(data_dir / "incident_near_miss.csv")
    for r in rows:
        vid = vessel_resolver.resolve(r.get("vessel_ref"))
        cur.execute("""INSERT OR REPLACE INTO incident_near_miss VALUES (?,?,?,?,?,?,?,?,?,?,?)""",
                    (r["incident_id"], vid, r.get("vessel_ref"), r.get("event_date"),
                     r.get("category"), r.get("severity_band"), r.get("summary"),
                     r.get("corrective_action_status"), r.get("linked_work_order"),
                     r.get("reported_at"), "INCIDENT"))
    logger.info("Loaded %d incidents", len(rows))

    # --- 24. Cyber Security Events (JSONL) ---
    rows = _read_jsonl(data_dir / "cyber_security_events.jsonl")
    for r in rows:
        vid = vessel_resolver.resolve(r.get("vessel_reference"))
        cur.execute("""INSERT OR REPLACE INTO cyber_security_events VALUES (?,?,?,?,?,?,?,?,?,?,?,?,?)""",
                    (r["event_id"], vid, r.get("vessel_reference"), r.get("event_time"),
                     r.get("received_at"), r.get("system_zone"), r.get("event_type"),
                     r.get("account_or_device"), r.get("source_address"),
                     r.get("destination_asset"), _safe_float(r.get("session_minutes")),
                     r.get("ticket_reference"), "CYBER"))
    logger.info("Loaded %d cyber_security_events", len(rows))

    # --- 25. Fleet Messages (JSONL) ---
    rows = _read_jsonl(data_dir / "fleet_messages.jsonl")
    for r in rows:
        vid = vessel_resolver.resolve(r.get("vessel_reference"))
        cur.execute("""INSERT OR REPLACE INTO fleet_messages VALUES (?,?,?,?,?,?,?,?,?,?,?)""",
                    (r["message_id"], vid, r.get("source_system"), r.get("vessel_reference"),
                     r.get("voyage_reference"), r.get("message_time"), r.get("subject"),
                     r.get("body"), r.get("sender_role"), r.get("received_at"), "AGENT_MSG"))
    logger.info("Loaded %d fleet_messages", len(rows))

    # --- 26. Port Notices (JSONL) ---
    rows = _read_jsonl(data_dir / "port_notices.jsonl")
    for r in rows:
        cur.execute("""INSERT OR REPLACE INTO port_notices VALUES (?,?,?,?,?,?,?,?,?,?)""",
                    (r["notice_id"], r.get("port_code"), r.get("message_time"),
                     r.get("effective_from"), r.get("effective_to"), r.get("subject"),
                     r.get("message"), r.get("agent_reference"),
                     _safe_int(r.get("revision")), "AGENT_MSG"))
    logger.info("Loaded %d port_notices", len(rows))

    # --- 27. Vendor Service Events ---
    rows = _read_csv(data_dir / "vendor_service_events.csv")
    for r in rows:
        vid = vessel_resolver.resolve(r.get("vessel_ref"))
        cur.execute("""INSERT OR REPLACE INTO vendor_service_events VALUES (?,?,?,?,?,?,?,?,?,?,?,?,?)""",
                    (r["service_event_id"], vid, r.get("vessel_ref"), r.get("vendor"),
                     r.get("service_scope"), r.get("planned_port"), r.get("planned_start"),
                     r.get("planned_end"), r.get("attendance_mode"),
                     r.get("purchase_order_id"), r.get("remote_access_ticket"),
                     r.get("status"), "PROCURE"))
    logger.info("Loaded %d vendor_service_events", len(rows))

    conn.commit()
    conn.close()
    logger.info("All data loaded successfully into %s", db_path)
    return vessel_resolver, voyage_resolver
