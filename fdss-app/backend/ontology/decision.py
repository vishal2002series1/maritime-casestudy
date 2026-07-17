"""Ontology: Decision recording — append-only, immutable."""
from __future__ import annotations

from enum import Enum
from typing import Optional, List

from pydantic import BaseModel, Field
from datetime import datetime
import uuid


class DecisionType(str, Enum):
    PROCEED = "PROCEED"
    DEFER = "DEFER"
    ESCALATE = "ESCALATE"
    REJECT = "REJECT"


class DecisionRecord(BaseModel):
    decision_id: str = Field(default_factory=lambda: str(uuid.uuid4()))
    vessel_id: str
    condition_ref: str
    decision_text: str
    decision_type: DecisionType
    evidence_ids: List[str] = []
    authority_role: str
    operator_id: str
    operator_role: str
    created_at: str = Field(default_factory=lambda: datetime.utcnow().isoformat() + "Z")
    deferral_reason: Optional[str] = None
    deferral_expires: Optional[str] = None
    synced: bool = True


class CompoundExposure(BaseModel):
    exposure_id: str = Field(default_factory=lambda: str(uuid.uuid4()))
    vessel_id: str
    rule_id: str
    rule_name: str
    severity: str  # CRITICAL, HIGH, MEDIUM, LOW
    domain: str
    domain_signals: List[str] = []
    evidence_ids: List[str] = []
    evidence_summaries: List[str] = []
    decision_window_minutes: Optional[int] = None
    decision_window_label: Optional[str] = None
    is_safety_category: bool = False
    authority_roles: List[str] = []
    computed_at: str = Field(default_factory=lambda: datetime.utcnow().isoformat() + "Z")


class AttentionIndicator(BaseModel):
    vessel_id: str
    vessel_name: str
    vessel_type: str
    score: float
    exposures: List[CompoundExposure] = []
    stale_domains: List[str] = []
    data_limited: bool = False
    decision_window_minutes: Optional[int] = None
