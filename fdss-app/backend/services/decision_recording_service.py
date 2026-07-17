"""Decision recording service facade for prototype."""
from __future__ import annotations

from backend.services.fleet_service_df import record_decision, get_decision_log

__all__ = ["record_decision", "get_decision_log"]
