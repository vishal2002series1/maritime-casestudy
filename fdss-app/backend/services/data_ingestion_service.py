"""Data ingestion service facade for prototype."""
from __future__ import annotations

from backend.data_store import DataStore, load_all_data


def load_data_store() -> DataStore:
    return load_all_data()
