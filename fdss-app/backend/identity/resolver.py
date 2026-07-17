"""Vessel identity resolution — Anti-Corruption Layer.

Maps MMSI, IMO, call_sign, vessel_name to canonical vessel_id.
Preserves original source identifiers on every resolved record.
"""
from __future__ import annotations

import csv
from pathlib import Path
from typing import Dict, Optional


class VesselResolver:
    """Resolves variant vessel identifiers to canonical vessel_id."""

    def __init__(self):
        self._by_id: Dict[str, str] = {}
        self._by_imo: Dict[str, str] = {}
        self._by_mmsi: Dict[str, str] = {}
        self._by_callsign: Dict[str, str] = {}
        self._by_name: Dict[str, str] = {}
        self._vessels: Dict[str, dict] = {}

    def load_from_csv(self, vessels_csv: Path):
        with open(vessels_csv, "r", encoding="utf-8") as f:
            reader = csv.DictReader(f)
            for row in reader:
                vid = row["vessel_id"].strip()
                self._vessels[vid] = row
                self._by_id[vid.lower()] = vid
                if row.get("imo_number"):
                    self._by_imo[row["imo_number"].strip().lower()] = vid
                if row.get("mmsi"):
                    self._by_mmsi[row["mmsi"].strip().lower()] = vid
                if row.get("call_sign"):
                    self._by_callsign[row["call_sign"].strip().lower()] = vid
                if row.get("vessel_name"):
                    self._by_name[row["vessel_name"].strip().lower()] = vid

    def resolve(self, raw_ref: Optional[str]) -> Optional[str]:
        """Resolve any vessel reference to canonical vessel_id. Returns None if unresolvable."""
        if not raw_ref:
            return None
        ref = raw_ref.strip().lower()

        # Direct vessel_id match
        if ref in self._by_id:
            return self._by_id[ref]
        # IMO
        if ref in self._by_imo:
            return self._by_imo[ref]
        # MMSI
        if ref in self._by_mmsi:
            return self._by_mmsi[ref]
        # Call sign
        if ref in self._by_callsign:
            return self._by_callsign[ref]
        # Vessel name (exact)
        if ref in self._by_name:
            return self._by_name[ref]
        # Prefix match for equipment refs like "VSL-001-ME-CYL1"
        for vid_lower, vid in self._by_id.items():
            if ref.startswith(vid_lower):
                return vid
        return None

    def get_vessel_info(self, vessel_id: str) -> Optional[dict]:
        return self._vessels.get(vessel_id)

    def all_vessel_ids(self) -> list:
        return list(self._vessels.keys())


class VoyageResolver:
    """Resolves commercial voyage numbers and variant refs to canonical voyage_id."""

    def __init__(self):
        self._by_id: Dict[str, str] = {}
        self._by_commercial: Dict[str, str] = {}

    def load_from_rows(self, rows: list):
        for row in rows:
            vid = row["voyage_id"].strip()
            self._by_id[vid.lower()] = vid
            if row.get("commercial_voyage_number"):
                self._by_commercial[row["commercial_voyage_number"].strip().lower()] = vid

    def resolve(self, raw_ref: Optional[str]) -> Optional[str]:
        if not raw_ref:
            return None
        ref = raw_ref.strip().lower()
        if ref in self._by_id:
            return self._by_id[ref]
        if ref in self._by_commercial:
            return self._by_commercial[ref]
        return None
