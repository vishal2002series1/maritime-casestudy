"""In-memory data store — loads CSVs/JSONL directly into pandas DataFrames.

No SQLite ingestion. Identity resolution adds a canonical_vessel_id column
to each DataFrame. Original source identifiers are preserved.
SQLite is used ONLY for the mutable decisions table.
"""
from __future__ import annotations

import csv
import json
import logging
from pathlib import Path
from typing import Optional

import pandas as pd

from backend.config import DATA_DIR, REFERENCE_DIR
from backend.identity.resolver import VesselResolver, VoyageResolver

logger = logging.getLogger(__name__)


class DataStore:
    """Holds all fleet data as pandas DataFrames with identity resolution applied."""

    def __init__(self):
        self.vessels: pd.DataFrame = pd.DataFrame()
        self.voyages: pd.DataFrame = pd.DataFrame()
        self.port_calls: pd.DataFrame = pd.DataFrame()
        self.ports: pd.DataFrame = pd.DataFrame()
        self.ais_positions: pd.DataFrame = pd.DataFrame()
        self.noon_reports: pd.DataFrame = pd.DataFrame()
        self.engine_telemetry: pd.DataFrame = pd.DataFrame()
        self.maintenance_work_orders: pd.DataFrame = pd.DataFrame()
        self.spare_parts_inventory: pd.DataFrame = pd.DataFrame()
        self.crew_assignments: pd.DataFrame = pd.DataFrame()
        self.hours_of_rest: pd.DataFrame = pd.DataFrame()
        self.bunker_deliveries: pd.DataFrame = pd.DataFrame()
        self.bunker_inventory: pd.DataFrame = pd.DataFrame()
        self.fuel_lab_results: pd.DataFrame = pd.DataFrame()
        self.certificates: pd.DataFrame = pd.DataFrame()
        self.cargo_manifest: pd.DataFrame = pd.DataFrame()
        self.reefer_container_status: pd.DataFrame = pd.DataFrame()
        self.dangerous_goods_declarations: pd.DataFrame = pd.DataFrame()
        self.ballast_water_operations: pd.DataFrame = pd.DataFrame()
        self.emissions_daily: pd.DataFrame = pd.DataFrame()
        self.charterparty_obligations: pd.DataFrame = pd.DataFrame()
        self.weather_route_forecasts: pd.DataFrame = pd.DataFrame()
        self.incident_near_miss: pd.DataFrame = pd.DataFrame()
        self.cyber_security_events: pd.DataFrame = pd.DataFrame()
        self.fleet_messages: pd.DataFrame = pd.DataFrame()
        self.port_notices: pd.DataFrame = pd.DataFrame()
        self.vendor_service_events: pd.DataFrame = pd.DataFrame()

        self.vessel_resolver: Optional[VesselResolver] = None
        self.voyage_resolver: Optional[VoyageResolver] = None

        # Computed
        self.exposures: pd.DataFrame = pd.DataFrame()

        # Ontology graph
        self.ontology_graph = None
        self.ontology_db_path: Optional[Path] = None
        self.ontology_stats: dict = {}
        self.ontology_nodes: list[dict] = []
        self.ontology_edges: list[dict] = []
        self.ontology_error: Optional[str] = None

    def _resolve_vessel(self, df: pd.DataFrame, ref_col: str) -> pd.DataFrame:
        """Add canonical_vessel_id column by resolving the given reference column."""
        if df.empty or ref_col not in df.columns:
            df["canonical_vessel_id"] = None
            return df
        df["canonical_vessel_id"] = df[ref_col].apply(
            lambda x: self.vessel_resolver.resolve(str(x)) if (self.vessel_resolver and pd.notna(x)) else None
        )
        return df


def _read_jsonl(path: Path) -> list[dict]:
    items = []
    with open(path, "r", encoding="utf-8") as f:
        for line in f:
            line = line.strip()
            if line:
                items.append(json.loads(line))
    return items


def load_all_data(data_dir: Path = DATA_DIR, ref_dir: Path = REFERENCE_DIR) -> DataStore:
    """Load all CSV/JSONL files into an in-memory DataStore with identity resolution."""
    store = DataStore()

    # --- Build identity resolvers ---
    store.vessel_resolver = VesselResolver()
    store.vessel_resolver.load_from_csv(data_dir / "vessels.csv")

    # 1. Vessels (canonical master)
    store.vessels = pd.read_csv(data_dir / "vessels.csv")
    logger.info("Loaded %d vessels", len(store.vessels))

    # 2. Voyages
    store.voyages = pd.read_csv(data_dir / "voyages.csv")
    store.voyage_resolver = VoyageResolver()
    store.voyage_resolver.load_from_rows(store.voyages.to_dict("records"))
    store.voyages = store._resolve_vessel(store.voyages,
        "vessel_id" if "vessel_id" in store.voyages.columns else "vessel_name_reported")
    logger.info("Loaded %d voyages", len(store.voyages))

    # 3. Port Calls
    store.port_calls = pd.read_csv(data_dir / "port_calls.csv")
    store.port_calls = store._resolve_vessel(store.port_calls, "vessel_id")
    logger.info("Loaded %d port_calls", len(store.port_calls))

    # 4. Ports (reference)
    ports_path = ref_dir / "ports.csv"
    if ports_path.exists():
        store.ports = pd.read_csv(ports_path)
        logger.info("Loaded %d ports", len(store.ports))

    # 5. AIS Positions
    store.ais_positions = pd.read_csv(data_dir / "ais_positions.csv")
    store.ais_positions = store._resolve_vessel(store.ais_positions, "source_vessel_ref")
    logger.info("Loaded %d ais_positions", len(store.ais_positions))

    # 6. Noon Reports
    store.noon_reports = pd.read_csv(data_dir / "noon_reports.csv")
    store.noon_reports = store._resolve_vessel(store.noon_reports, "vessel_reference")
    logger.info("Loaded %d noon_reports", len(store.noon_reports))

    # 7. Engine Telemetry
    store.engine_telemetry = pd.read_csv(data_dir / "engine_telemetry.csv")
    store.engine_telemetry = store._resolve_vessel(store.engine_telemetry, "equipment_vessel_ref")
    logger.info("Loaded %d engine_telemetry", len(store.engine_telemetry))

    # 8. Maintenance Work Orders
    store.maintenance_work_orders = pd.read_csv(data_dir / "maintenance_work_orders.csv")
    store.maintenance_work_orders = store._resolve_vessel(store.maintenance_work_orders, "vessel_ref")
    logger.info("Loaded %d maintenance_work_orders", len(store.maintenance_work_orders))

    # 9. Spare Parts
    store.spare_parts_inventory = pd.read_csv(data_dir / "spare_parts_inventory.csv")
    store.spare_parts_inventory = store._resolve_vessel(store.spare_parts_inventory, "vessel_ref")
    logger.info("Loaded %d spare_parts_inventory", len(store.spare_parts_inventory))

    # 10. Crew Assignments
    store.crew_assignments = pd.read_csv(data_dir / "crew_assignments.csv")
    store.crew_assignments = store._resolve_vessel(store.crew_assignments, "vessel_ref")
    logger.info("Loaded %d crew_assignments", len(store.crew_assignments))

    # 11. Hours of Rest
    store.hours_of_rest = pd.read_csv(data_dir / "hours_of_rest.csv")
    store.hours_of_rest = store._resolve_vessel(store.hours_of_rest, "vessel_reference")
    logger.info("Loaded %d hours_of_rest", len(store.hours_of_rest))

    # 12. Bunker Deliveries
    store.bunker_deliveries = pd.read_csv(data_dir / "bunker_deliveries.csv")
    store.bunker_deliveries = store._resolve_vessel(store.bunker_deliveries, "vessel_ref")
    logger.info("Loaded %d bunker_deliveries", len(store.bunker_deliveries))

    # 13. Bunker Inventory
    store.bunker_inventory = pd.read_csv(data_dir / "bunker_inventory.csv")
    store.bunker_inventory = store._resolve_vessel(store.bunker_inventory, "vessel_ref")
    logger.info("Loaded %d bunker_inventory", len(store.bunker_inventory))

    # 14. Fuel Lab Results
    store.fuel_lab_results = pd.read_csv(data_dir / "fuel_lab_results.csv")
    store.fuel_lab_results = store._resolve_vessel(store.fuel_lab_results, "vessel_reference")
    logger.info("Loaded %d fuel_lab_results", len(store.fuel_lab_results))

    # 15. Certificates
    store.certificates = pd.read_csv(data_dir / "certificates.csv")
    store.certificates = store._resolve_vessel(store.certificates, "vessel_ref")
    logger.info("Loaded %d certificates", len(store.certificates))

    # 16. Cargo Manifest
    store.cargo_manifest = pd.read_csv(data_dir / "cargo_manifest.csv")
    store.cargo_manifest = store._resolve_vessel(store.cargo_manifest, "vessel_ref")
    logger.info("Loaded %d cargo_manifest", len(store.cargo_manifest))

    # 17. Reefer Container Status
    store.reefer_container_status = pd.read_csv(data_dir / "reefer_container_status.csv")
    store.reefer_container_status = store._resolve_vessel(store.reefer_container_status, "vessel_reference")
    logger.info("Loaded %d reefer_container_status", len(store.reefer_container_status))

    # 18. Dangerous Goods
    store.dangerous_goods_declarations = pd.read_csv(data_dir / "dangerous_goods_declarations.csv")
    store.dangerous_goods_declarations = store._resolve_vessel(store.dangerous_goods_declarations, "vessel_ref")
    logger.info("Loaded %d dangerous_goods", len(store.dangerous_goods_declarations))

    # 19. Ballast Water
    store.ballast_water_operations = pd.read_csv(data_dir / "ballast_water_operations.csv")
    store.ballast_water_operations = store._resolve_vessel(store.ballast_water_operations, "vessel_ref")
    logger.info("Loaded %d ballast_water_ops", len(store.ballast_water_operations))

    # 20. Emissions
    store.emissions_daily = pd.read_csv(data_dir / "emissions_daily.csv")
    store.emissions_daily = store._resolve_vessel(store.emissions_daily, "vessel_ref")
    logger.info("Loaded %d emissions_daily", len(store.emissions_daily))

    # 21. Charter Obligations
    store.charterparty_obligations = pd.read_csv(data_dir / "charterparty_obligations.csv")
    store.charterparty_obligations = store._resolve_vessel(store.charterparty_obligations, "vessel_reference")
    logger.info("Loaded %d charterparty_obligations", len(store.charterparty_obligations))

    # 22. Weather Forecasts
    store.weather_route_forecasts = pd.read_csv(data_dir / "weather_route_forecasts.csv")
    store.weather_route_forecasts = store._resolve_vessel(store.weather_route_forecasts, "vessel_ref")
    logger.info("Loaded %d weather_route_forecasts", len(store.weather_route_forecasts))

    # 23. Incidents
    store.incident_near_miss = pd.read_csv(data_dir / "incident_near_miss.csv")
    store.incident_near_miss = store._resolve_vessel(store.incident_near_miss, "vessel_ref")
    logger.info("Loaded %d incidents", len(store.incident_near_miss))

    # 24. Cyber Security Events (JSONL)
    cyber_rows = _read_jsonl(data_dir / "cyber_security_events.jsonl")
    store.cyber_security_events = pd.DataFrame(cyber_rows)
    store.cyber_security_events = store._resolve_vessel(store.cyber_security_events, "vessel_reference")
    logger.info("Loaded %d cyber_security_events", len(store.cyber_security_events))

    # 25. Fleet Messages (JSONL)
    msg_rows = _read_jsonl(data_dir / "fleet_messages.jsonl")
    store.fleet_messages = pd.DataFrame(msg_rows)
    store.fleet_messages = store._resolve_vessel(store.fleet_messages, "vessel_reference")
    logger.info("Loaded %d fleet_messages", len(store.fleet_messages))

    # 26. Port Notices (JSONL)
    pn_rows = _read_jsonl(data_dir / "port_notices.jsonl")
    store.port_notices = pd.DataFrame(pn_rows)
    logger.info("Loaded %d port_notices", len(store.port_notices))

    # 27. Vendor Service Events
    store.vendor_service_events = pd.read_csv(data_dir / "vendor_service_events.csv")
    store.vendor_service_events = store._resolve_vessel(store.vendor_service_events, "vessel_ref")
    logger.info("Loaded %d vendor_service_events", len(store.vendor_service_events))

    logger.info("All data loaded into memory (%d DataFrames)", 27)

    return store
