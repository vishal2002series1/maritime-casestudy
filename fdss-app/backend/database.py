"""SQLite database setup — immutable evidence store + append-only decision log."""
from __future__ import annotations

import sqlite3
from pathlib import Path
from backend.config import DB_PATH


def get_connection(db_path: Path = DB_PATH) -> sqlite3.Connection:
    conn = sqlite3.connect(str(db_path))
    conn.row_factory = sqlite3.Row
    conn.execute("PRAGMA journal_mode=WAL")
    conn.execute("PRAGMA foreign_keys=ON")
    return conn


def init_db(db_path: Path = DB_PATH):
    conn = get_connection(db_path)
    cur = conn.cursor()

    cur.executescript("""
    -- Canonical vessel registry
    CREATE TABLE IF NOT EXISTS vessels (
        vessel_id TEXT PRIMARY KEY,
        vessel_name TEXT,
        imo_number TEXT,
        mmsi TEXT,
        call_sign TEXT,
        vessel_type TEXT,
        deadweight_tonnes REAL,
        gross_tonnage REAL,
        build_year INTEGER,
        flag_state TEXT,
        class_society TEXT,
        main_engine_model TEXT,
        primary_fuel TEXT,
        technical_manager TEXT,
        operating_status TEXT
    );

    -- Voyages
    CREATE TABLE IF NOT EXISTS voyages (
        voyage_id TEXT PRIMARY KEY,
        vessel_id TEXT,
        commercial_voyage_number TEXT,
        vessel_name_reported TEXT,
        origin_port TEXT,
        destination_port TEXT,
        planned_departure_utc TEXT,
        planned_arrival_utc TEXT,
        latest_eta TEXT,
        voyage_status TEXT,
        charter_type TEXT,
        cargo_profile TEXT,
        source_system TEXT DEFAULT 'VOYAGE',
        FOREIGN KEY (vessel_id) REFERENCES vessels(vessel_id)
    );

    -- Port Calls
    CREATE TABLE IF NOT EXISTS port_calls (
        port_call_id TEXT PRIMARY KEY,
        voyage_id TEXT,
        vessel_id TEXT,
        port_code TEXT,
        call_type TEXT,
        eta_reported TEXT,
        eta_time_basis TEXT,
        berth_window_start TEXT,
        berth_window_end TEXT,
        requested_draft_m REAL,
        service_plan TEXT,
        agent_reference TEXT,
        last_updated TEXT,
        source_system TEXT DEFAULT 'VOYAGE',
        FOREIGN KEY (voyage_id) REFERENCES voyages(voyage_id)
    );

    -- Ports (reference)
    CREATE TABLE IF NOT EXISTS ports (
        port_code TEXT PRIMARY KEY,
        port_name TEXT,
        country TEXT,
        timezone TEXT,
        latitude REAL,
        longitude REAL,
        max_draft_m REAL,
        port_profile TEXT,
        eca_zone TEXT
    );

    -- AIS Positions
    CREATE TABLE IF NOT EXISTS ais_positions (
        ais_event_id TEXT PRIMARY KEY,
        canonical_vessel_id TEXT,
        source_vessel_ref TEXT,
        event_time_utc TEXT,
        received_time_utc TEXT,
        latitude REAL,
        longitude REAL,
        speed_over_ground_kn REAL,
        course_over_ground_deg REAL,
        navigation_status TEXT,
        position_source TEXT,
        source_system TEXT DEFAULT 'AIS_EXT'
    );

    -- Noon Reports
    CREATE TABLE IF NOT EXISTS noon_reports (
        report_id TEXT PRIMARY KEY,
        canonical_vessel_id TEXT,
        vessel_reference TEXT,
        voyage_reference TEXT,
        reported_at TEXT,
        reporting_period_hours REAL,
        distance_run_nm REAL,
        average_speed_kn REAL,
        main_engine_rpm REAL,
        fuel_consumed_tonnes REAL,
        fuel_grade TEXT,
        wind_force_beaufort INTEGER,
        sea_state TEXT,
        slip_percent REAL,
        remarks TEXT,
        source_system TEXT DEFAULT 'VESSEL_NR'
    );

    -- Engine Telemetry
    CREATE TABLE IF NOT EXISTS engine_telemetry (
        telemetry_id TEXT PRIMARY KEY,
        canonical_vessel_id TEXT,
        equipment_vessel_ref TEXT,
        equipment_tag TEXT,
        event_time_utc TEXT,
        received_time_utc TEXT,
        value REAL,
        unit TEXT,
        operating_mode TEXT,
        source_system TEXT DEFAULT 'ENG_HIST'
    );

    -- Maintenance Work Orders
    CREATE TABLE IF NOT EXISTS maintenance_work_orders (
        work_order_id TEXT PRIMARY KEY,
        canonical_vessel_id TEXT,
        vessel_ref TEXT,
        asset TEXT,
        work_description TEXT,
        created_date TEXT,
        due_date TEXT,
        priority TEXT,
        status TEXT,
        required_spare_part TEXT,
        required_service_vendor TEXT,
        last_updated TEXT,
        source_system TEXT DEFAULT 'PMS'
    );

    -- Spare Parts Inventory
    CREATE TABLE IF NOT EXISTS spare_parts_inventory (
        inventory_record_id TEXT PRIMARY KEY,
        canonical_vessel_id TEXT,
        vessel_ref TEXT,
        part_number TEXT,
        quantity_onboard INTEGER,
        minimum_stock INTEGER,
        last_count_date TEXT,
        next_replenishment_port TEXT,
        purchase_order_id TEXT,
        source_system TEXT DEFAULT 'PROCURE'
    );

    -- Crew Assignments
    CREATE TABLE IF NOT EXISTS crew_assignments (
        crew_ref TEXT PRIMARY KEY,
        canonical_vessel_id TEXT,
        vessel_ref TEXT,
        rank TEXT,
        nationality_group TEXT,
        join_date TEXT,
        planned_signoff_date TEXT,
        relief_status TEXT,
        medical_valid_to TEXT,
        certificate_valid_to TEXT,
        qualification_profile TEXT,
        source_system TEXT DEFAULT 'CREW'
    );

    -- Hours of Rest
    CREATE TABLE IF NOT EXISTS hours_of_rest (
        rest_record_id TEXT PRIMARY KEY,
        canonical_vessel_id TEXT,
        crew_ref TEXT,
        vessel_reference TEXT,
        record_date TEXT,
        rest_hours_24h REAL,
        rest_hours_7d REAL,
        watch_pattern TEXT,
        record_submitted_at TEXT,
        source_system TEXT DEFAULT 'REST'
    );

    -- Bunker Deliveries
    CREATE TABLE IF NOT EXISTS bunker_deliveries (
        delivery_id TEXT PRIMARY KEY,
        canonical_vessel_id TEXT,
        vessel_ref TEXT,
        port_code TEXT,
        delivery_time TEXT,
        supplier TEXT,
        fuel_grade TEXT,
        ordered_quantity_tonnes REAL,
        delivered_quantity_tonnes REAL,
        vessel_received_quantity_tonnes REAL,
        sample_id TEXT,
        sulphur_declared_percent REAL,
        document_received_at TEXT,
        source_system TEXT DEFAULT 'BUNKER'
    );

    -- Bunker Inventory
    CREATE TABLE IF NOT EXISTS bunker_inventory (
        inventory_id TEXT PRIMARY KEY,
        canonical_vessel_id TEXT,
        vessel_ref TEXT,
        snapshot_time TEXT,
        tank_id TEXT,
        fuel_grade TEXT,
        rob_tonnes REAL,
        measurement_method TEXT,
        temperature_c REAL,
        density_kg_m3 REAL,
        source_system TEXT DEFAULT 'BUNKER'
    );

    -- Fuel Lab Results
    CREATE TABLE IF NOT EXISTS fuel_lab_results (
        lab_result_id TEXT PRIMARY KEY,
        sample_id TEXT,
        canonical_vessel_id TEXT,
        vessel_reference TEXT,
        test_name TEXT,
        test_value REAL,
        unit TEXT,
        exercise_limit REAL,
        sample_received_at TEXT,
        result_issued_at TEXT,
        laboratory TEXT,
        source_system TEXT DEFAULT 'LAB'
    );

    -- Certificates
    CREATE TABLE IF NOT EXISTS certificates (
        certificate_id TEXT PRIMARY KEY,
        canonical_vessel_id TEXT,
        vessel_ref TEXT,
        certificate_type TEXT,
        issuing_authority TEXT,
        valid_from TEXT,
        valid_to TEXT,
        survey_window_start TEXT,
        survey_window_end TEXT,
        document_status TEXT,
        last_verified_at TEXT,
        source_system TEXT DEFAULT 'CERT'
    );

    -- Cargo Manifest
    CREATE TABLE IF NOT EXISTS cargo_manifest (
        cargo_record_id TEXT PRIMARY KEY,
        canonical_vessel_id TEXT,
        voyage_ref TEXT,
        vessel_ref TEXT,
        cargo_unit_id TEXT,
        cargo_type TEXT,
        load_port TEXT,
        discharge_port TEXT,
        declared_weight_tonnes REAL,
        stow_location TEXT,
        special_handling TEXT,
        manifest_updated_at TEXT,
        source_system TEXT DEFAULT 'CARGO'
    );

    -- Reefer Container Status
    CREATE TABLE IF NOT EXISTS reefer_container_status (
        reefer_event_id TEXT PRIMARY KEY,
        canonical_vessel_id TEXT,
        container_id TEXT,
        vessel_reference TEXT,
        voyage_reference TEXT,
        event_time_utc TEXT,
        setpoint_c REAL,
        supply_temperature_c REAL,
        return_temperature_c REAL,
        power_status TEXT,
        alarm_code TEXT,
        stow_location TEXT,
        source_system TEXT DEFAULT 'REEFER'
    );

    -- Dangerous Goods Declarations
    CREATE TABLE IF NOT EXISTS dangerous_goods_declarations (
        declaration_id TEXT PRIMARY KEY,
        canonical_vessel_id TEXT,
        voyage_reference TEXT,
        vessel_ref TEXT,
        cargo_unit_id TEXT,
        un_number TEXT,
        proper_shipping_name TEXT,
        imdg_class TEXT,
        packing_group TEXT,
        stow_location TEXT,
        declaration_received_at TEXT,
        source_system TEXT DEFAULT 'DG'
    );

    -- Ballast Water Operations
    CREATE TABLE IF NOT EXISTS ballast_water_operations (
        operation_id TEXT PRIMARY KEY,
        canonical_vessel_id TEXT,
        vessel_ref TEXT,
        voyage_reference TEXT,
        operation_time TEXT,
        operation_type TEXT,
        location_latitude REAL,
        location_longitude REAL,
        volume_m3 REAL,
        management_method TEXT,
        system_status TEXT,
        record_status TEXT,
        responsible_officer_ref TEXT,
        record_received_at TEXT,
        source_system TEXT DEFAULT 'BWM'
    );

    -- Emissions Daily
    CREATE TABLE IF NOT EXISTS emissions_daily (
        emission_record_id TEXT PRIMARY KEY,
        canonical_vessel_id TEXT,
        vessel_ref TEXT,
        record_date TEXT,
        voyage_reference TEXT,
        fuel_grade TEXT,
        fuel_consumed_tonnes REAL,
        distance_nm REAL,
        hours_underway REAL,
        hours_waiting_or_at_anchor REAL,
        cargo_work_tonnes REAL,
        reported_co2_tonnes REAL,
        data_source TEXT,
        submitted_at TEXT,
        source_system TEXT DEFAULT 'ENV'
    );

    -- Charter Obligations
    CREATE TABLE IF NOT EXISTS charterparty_obligations (
        obligation_id TEXT PRIMARY KEY,
        canonical_vessel_id TEXT,
        voyage_ref TEXT,
        vessel_reference TEXT,
        charter_type TEXT,
        obligation_type TEXT,
        required_time_or_value TEXT,
        unit TEXT,
        notice_period_hours REAL,
        consequence_category TEXT,
        contract_reference TEXT,
        last_updated TEXT,
        source_system TEXT DEFAULT 'CHARTER'
    );

    -- Weather Route Forecasts
    CREATE TABLE IF NOT EXISTS weather_route_forecasts (
        forecast_id TEXT PRIMARY KEY,
        canonical_vessel_id TEXT,
        vessel_ref TEXT,
        forecast_issued_at TEXT,
        forecast_valid_time TEXT,
        route_segment TEXT,
        latitude REAL,
        longitude REAL,
        wind_speed_kn REAL,
        significant_wave_height_m REAL,
        current_effect_kn REAL,
        recommended_speed_kn REAL,
        provider TEXT,
        source_system TEXT DEFAULT 'WEATHER'
    );

    -- Incident / Near-Miss
    CREATE TABLE IF NOT EXISTS incident_near_miss (
        incident_id TEXT PRIMARY KEY,
        canonical_vessel_id TEXT,
        vessel_ref TEXT,
        event_date TEXT,
        category TEXT,
        severity_band TEXT,
        summary TEXT,
        corrective_action_status TEXT,
        linked_work_order TEXT,
        reported_at TEXT,
        source_system TEXT DEFAULT 'INCIDENT'
    );

    -- Cyber Security Events
    CREATE TABLE IF NOT EXISTS cyber_security_events (
        event_id TEXT PRIMARY KEY,
        canonical_vessel_id TEXT,
        vessel_reference TEXT,
        event_time TEXT,
        received_at TEXT,
        system_zone TEXT,
        event_type TEXT,
        account_or_device TEXT,
        source_address TEXT,
        destination_asset TEXT,
        session_minutes REAL,
        ticket_reference TEXT,
        source_system TEXT DEFAULT 'CYBER'
    );

    -- Fleet Messages
    CREATE TABLE IF NOT EXISTS fleet_messages (
        message_id TEXT PRIMARY KEY,
        canonical_vessel_id TEXT,
        source_system_msg TEXT,
        vessel_reference TEXT,
        voyage_reference TEXT,
        message_time TEXT,
        subject TEXT,
        body TEXT,
        sender_role TEXT,
        received_at TEXT,
        source_system TEXT DEFAULT 'AGENT_MSG'
    );

    -- Port Notices
    CREATE TABLE IF NOT EXISTS port_notices (
        notice_id TEXT PRIMARY KEY,
        port_code TEXT,
        message_time TEXT,
        effective_from TEXT,
        effective_to TEXT,
        subject TEXT,
        message TEXT,
        agent_reference TEXT,
        revision INTEGER,
        source_system TEXT DEFAULT 'AGENT_MSG'
    );

    -- Vendor Service Events
    CREATE TABLE IF NOT EXISTS vendor_service_events (
        service_event_id TEXT PRIMARY KEY,
        canonical_vessel_id TEXT,
        vessel_ref TEXT,
        vendor TEXT,
        service_scope TEXT,
        planned_port TEXT,
        planned_start TEXT,
        planned_end TEXT,
        attendance_mode TEXT,
        purchase_order_id TEXT,
        remote_access_ticket TEXT,
        status TEXT,
        source_system TEXT DEFAULT 'PROCURE'
    );

    -- Decision Records (append-only, immutable)
    CREATE TABLE IF NOT EXISTS decisions (
        decision_id TEXT PRIMARY KEY,
        vessel_id TEXT,
        condition_ref TEXT,
        decision_text TEXT,
        decision_type TEXT CHECK(decision_type IN ('PROCEED','DEFER','ESCALATE','REJECT')),
        evidence_ids TEXT,
        authority_role TEXT,
        operator_id TEXT,
        operator_role TEXT,
        created_at TEXT,
        deferral_reason TEXT,
        deferral_expires TEXT,
        synced INTEGER DEFAULT 1
    );

    -- Computed exposures
    CREATE TABLE IF NOT EXISTS exposures (
        exposure_id TEXT PRIMARY KEY,
        vessel_id TEXT,
        rule_id TEXT,
        rule_name TEXT,
        severity TEXT CHECK(severity IN ('LOW','MEDIUM','HIGH','CRITICAL')),
        domain TEXT,
        domain_signals TEXT,
        evidence_ids TEXT,
        evidence_summaries TEXT,
        decision_window_minutes INTEGER,
        is_safety_category INTEGER DEFAULT 0,
        authority_roles TEXT,
        computed_at TEXT
    );

    -- Create indexes
    CREATE INDEX IF NOT EXISTS idx_voyages_vessel ON voyages(vessel_id);
    CREATE INDEX IF NOT EXISTS idx_port_calls_voyage ON port_calls(voyage_id);
    CREATE INDEX IF NOT EXISTS idx_port_calls_vessel ON port_calls(vessel_id);
    CREATE INDEX IF NOT EXISTS idx_ais_vessel ON ais_positions(canonical_vessel_id);
    CREATE INDEX IF NOT EXISTS idx_noon_vessel ON noon_reports(canonical_vessel_id);
    CREATE INDEX IF NOT EXISTS idx_telemetry_vessel ON engine_telemetry(canonical_vessel_id);
    CREATE INDEX IF NOT EXISTS idx_maint_vessel ON maintenance_work_orders(canonical_vessel_id);
    CREATE INDEX IF NOT EXISTS idx_crew_vessel ON crew_assignments(canonical_vessel_id);
    CREATE INDEX IF NOT EXISTS idx_rest_crew ON hours_of_rest(crew_ref);
    CREATE INDEX IF NOT EXISTS idx_rest_vessel ON hours_of_rest(canonical_vessel_id);
    CREATE INDEX IF NOT EXISTS idx_certs_vessel ON certificates(canonical_vessel_id);
    CREATE INDEX IF NOT EXISTS idx_emissions_vessel ON emissions_daily(canonical_vessel_id);
    CREATE INDEX IF NOT EXISTS idx_incidents_vessel ON incident_near_miss(canonical_vessel_id);
    CREATE INDEX IF NOT EXISTS idx_cyber_vessel ON cyber_security_events(canonical_vessel_id);
    CREATE INDEX IF NOT EXISTS idx_decisions_vessel ON decisions(vessel_id);
    CREATE INDEX IF NOT EXISTS idx_exposures_vessel ON exposures(vessel_id);
    """)

    conn.commit()
    conn.close()
