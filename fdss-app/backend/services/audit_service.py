"""Audit and compliance service facade for prototype."""
from __future__ import annotations

from backend.services.fleet_service_df import (
    get_fleet_overview,
    get_vessel_detail,
    get_safety_feed,
    get_system_status,
)

__all__ = [
    "get_fleet_overview",
    "get_vessel_detail",
    "get_safety_feed",
    "get_system_status",
]
