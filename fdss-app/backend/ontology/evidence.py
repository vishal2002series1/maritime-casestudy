"""Ontology base classes — Provenance and DataQuality on every entity."""
from __future__ import annotations

from datetime import datetime
from enum import Enum
from typing import Optional

from pydantic import BaseModel, Field


class DataQuality(str, Enum):
    OBSERVED = "OBSERVED"
    DERIVED = "DERIVED"
    ESTIMATED = "ESTIMATED"
    CONFLICTED = "CONFLICTED"
    ABSENT = "ABSENT"
    STALE = "STALE"


class Provenance(BaseModel):
    source_system: str
    source_identifier: str
    event_time_utc: Optional[str] = None
    report_time_utc: Optional[str] = None
    receipt_time_utc: Optional[str] = None
    original_vessel_ref: Optional[str] = None
    original_voyage_ref: Optional[str] = None

    def freshness_seconds(self, reference_time: Optional[datetime] = None) -> Optional[float]:
        if not self.receipt_time_utc:
            return None
        ref = reference_time or datetime.utcnow()
        try:
            from dateutil.parser import parse
            received = parse(self.receipt_time_utc)
            if received.tzinfo:
                from dateutil.tz import UTC
                ref = ref.replace(tzinfo=UTC)
            return (ref - received).total_seconds()
        except Exception:
            return None


class EvidenceBase(BaseModel):
    """Base class for all evidence entities. Every domain entity extends this."""
    canonical_vessel_id: Optional[str] = None
    provenance: Provenance
    data_quality: DataQuality = DataQuality.OBSERVED
