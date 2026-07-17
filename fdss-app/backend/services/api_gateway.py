"""API Gateway facade for UI access (prototype)."""
from __future__ import annotations

from backend.data_store import DataStore
from backend.services import data_ingestion_service
from backend.services import evidence_correlation_service
from backend.services import decision_recording_service
from backend.services import audit_service
from backend.services import identity_risk_service


def initialize_store() -> DataStore:
    store = data_ingestion_service.load_data_store()
    evidence_correlation_service.compute_exposures(store)
    try:
        from backend.ontology.graphify_db import build_ontology_graph
        graph, db_path, stats, nodes, edges = build_ontology_graph(store)
        store.ontology_graph = graph
        store.ontology_db_path = db_path
        store.ontology_stats = stats
        store.ontology_nodes = nodes
        store.ontology_edges = edges
        store.ontology_error = None
    except Exception as e:
        store.ontology_graph = None
        store.ontology_error = str(e)
    return store


def get_role_context(role: str) -> dict:
    return identity_risk_service.get_role_context(role)


def get_fleet_overview(store: DataStore, domain_filter: str | None = None) -> list[dict]:
    return audit_service.get_fleet_overview(store, domain_filter=domain_filter)


def get_vessel_detail(store: DataStore, vessel_id: str) -> dict:
    return audit_service.get_vessel_detail(store, vessel_id)


def get_safety_feed(store: DataStore) -> dict:
    return audit_service.get_safety_feed(store)


def get_system_status(store: DataStore) -> dict:
    return audit_service.get_system_status(store)


def record_decision(*args, **kwargs) -> str:
    return decision_recording_service.record_decision(*args, **kwargs)


def get_decision_log(vessel_id: str | None = None) -> list[dict]:
    return decision_recording_service.get_decision_log(vessel_id=vessel_id)
