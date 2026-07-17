"""Evidence correlation service facade for prototype."""
from __future__ import annotations

from backend.correlation.engine_df import compute_all_exposures


def compute_exposures(store) -> None:
    compute_all_exposures(store)
