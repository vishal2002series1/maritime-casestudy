"""Ontology: Vessel, Voyage, PortCall, Port entities."""
from __future__ import annotations

from typing import Optional, List

from pydantic import BaseModel


class Vessel(BaseModel):
    vessel_id: str
    vessel_name: str
    imo_number: str
    mmsi: str
    call_sign: str
    vessel_type: str
    deadweight_tonnes: Optional[float] = None
    gross_tonnage: Optional[float] = None
    build_year: Optional[int] = None
    flag_state: Optional[str] = None
    class_society: Optional[str] = None
    main_engine_model: Optional[str] = None
    primary_fuel: Optional[str] = None
    technical_manager: Optional[str] = None
    operating_status: str = "IN_SERVICE"
    aliases: List[str] = []


class Voyage(BaseModel):
    voyage_id: str
    vessel_id: str
    commercial_voyage_number: Optional[str] = None
    vessel_name_reported: Optional[str] = None
    origin_port: Optional[str] = None
    destination_port: Optional[str] = None
    planned_departure_utc: Optional[str] = None
    planned_arrival_utc: Optional[str] = None
    latest_eta: Optional[str] = None
    voyage_status: Optional[str] = None
    charter_type: Optional[str] = None
    cargo_profile: Optional[str] = None


class PortCall(BaseModel):
    port_call_id: str
    voyage_id: str
    vessel_id: Optional[str] = None
    port_code: str
    call_type: Optional[str] = None
    eta_reported: Optional[str] = None
    eta_time_basis: Optional[str] = None
    berth_window_start: Optional[str] = None
    berth_window_end: Optional[str] = None
    requested_draft_m: Optional[float] = None
    service_plan: Optional[str] = None
    agent_reference: Optional[str] = None
    last_updated: Optional[str] = None


class Port(BaseModel):
    port_code: str
    port_name: str
    country: Optional[str] = None
    timezone: Optional[str] = None
    latitude: Optional[float] = None
    longitude: Optional[float] = None
    max_draft_m: Optional[float] = None
    port_profile: Optional[str] = None
    eca_zone: Optional[str] = None
