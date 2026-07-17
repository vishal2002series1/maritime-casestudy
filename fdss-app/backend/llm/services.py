"""LLM service layer — orchestrates Azure OpenAI calls for each capability."""
from __future__ import annotations

import json
import logging
from typing import Optional

import pandas as pd

from backend.llm.client import chat_completion, is_configured
from backend.llm import prompts
from backend.data_store import DataStore

logger = logging.getLogger(__name__)


def _truncate(text: str, max_chars: int = 8000) -> str:
    """Truncate text to fit token budget."""
    return text[:max_chars] if len(text) > max_chars else text


def _vessel_context(store: DataStore, vessel_id: str, max_records: int = 20) -> str:
    """Build a concise evidence context string for a vessel."""
    parts = []
    v = store.vessels[store.vessels["vessel_id"] == vessel_id]
    if not v.empty:
        parts.append(f"VESSEL: {v.iloc[0].to_dict()}")

    # Active voyage
    voyages = store.voyages[(store.voyages["canonical_vessel_id"] == vessel_id) &
                            (store.voyages["voyage_status"] == "ACTIVE")]
    if not voyages.empty:
        parts.append(f"ACTIVE VOYAGE: {voyages.iloc[0].to_dict()}")

    # Exposures
    if not store.exposures.empty:
        exps = store.exposures[store.exposures["vessel_id"] == vessel_id]
        if not exps.empty:
            parts.append(f"EXPOSURES ({len(exps)}):")
            for _, e in exps.iterrows():
                parts.append(f"  - [{e['severity']}] {e['rule_name']}: {e['evidence_summaries']}")

    # Recent noon reports
    noon = store.noon_reports[store.noon_reports["canonical_vessel_id"] == vessel_id].head(max_records)
    if not noon.empty:
        parts.append(f"NOON REPORTS ({len(noon)}):")
        for _, r in noon.head(5).iterrows():
            parts.append(f"  - {r.get('reported_at')}: speed={r.get('average_speed_kn')}kn, "
                        f"fuel={r.get('fuel_consumed_tonnes')}t, wind={r.get('wind_force_beaufort')}")

    # Work orders
    wo = store.maintenance_work_orders[
        (store.maintenance_work_orders["canonical_vessel_id"] == vessel_id) &
        (store.maintenance_work_orders["status"].isin(["OPEN", "IN_PROGRESS"]))
    ]
    if not wo.empty:
        parts.append(f"OPEN WORK ORDERS ({len(wo)}):")
        for _, w in wo.iterrows():
            parts.append(f"  - {w['work_order_id']}: {w['asset']} {w['work_description']} "
                        f"(P{w['priority'][-1] if w.get('priority') else '?'}, due {w.get('due_date')})")

    # Certificates expiring
    certs = store.certificates[store.certificates["canonical_vessel_id"] == vessel_id]
    if not certs.empty:
        parts.append(f"CERTIFICATES ({len(certs)}):")
        for _, c in certs.head(5).iterrows():
            parts.append(f"  - {c['certificate_type']}: valid_to={c.get('valid_to')}, "
                        f"status={c.get('document_status')}")

    # Crew at risk
    crew = store.crew_assignments[
        (store.crew_assignments["canonical_vessel_id"] == vessel_id) &
        (store.crew_assignments["relief_status"] == "TRAVEL_AT_RISK")
    ]
    if not crew.empty:
        parts.append(f"CREW AT RISK ({len(crew)}):")
        for _, c in crew.iterrows():
            parts.append(f"  - {c['rank']} ({c['crew_ref']}): signoff {c.get('planned_signoff_date')}")

    # Bunker deliveries
    bunker = store.bunker_deliveries[store.bunker_deliveries["canonical_vessel_id"] == vessel_id]
    if not bunker.empty:
        parts.append(f"BUNKER DELIVERIES ({len(bunker)}):")
        for _, b in bunker.iterrows():
            parts.append(f"  - {b['delivery_id']}: ordered={b.get('ordered_quantity_tonnes')}t, "
                        f"delivered={b.get('delivered_quantity_tonnes')}t, "
                        f"received={b.get('vessel_received_quantity_tonnes')}t")

    # Incidents
    incidents = store.incident_near_miss[store.incident_near_miss["canonical_vessel_id"] == vessel_id]
    if not incidents.empty:
        parts.append(f"INCIDENTS ({len(incidents)}):")
        for _, i in incidents.iterrows():
            parts.append(f"  - {i['incident_id']}: {i.get('severity_band')} {i.get('category')} "
                        f"— {i.get('summary')} (status: {i.get('corrective_action_status')})")

    # Charter obligations
    charters = store.charterparty_obligations[store.charterparty_obligations["canonical_vessel_id"] == vessel_id]
    if not charters.empty:
        parts.append(f"CHARTER OBLIGATIONS ({len(charters)}):")
        for _, ch in charters.head(5).iterrows():
            parts.append(f"  - {ch['obligation_type']}: {ch.get('required_time_or_value')} "
                        f"(notice: {ch.get('notice_period_hours')}h, consequence: {ch.get('consequence_category')})")

    return _truncate("\n".join(parts))


# --- Capability 1: Fleet Message Interpretation ---

def interpret_messages(messages: list[dict]) -> Optional[str]:
    """Parse unstructured fleet messages/port notices into structured signals."""
    if not is_configured():
        return None

    msg_text = "\n---\n".join(
        f"[{m.get('message_time', '?')}] {m.get('subject', 'No subject')}\n{m.get('body', m.get('message', ''))}"
        for m in messages[:10]
    )

    return chat_completion([
        {"role": "system", "content": prompts.FLEET_MESSAGE_INTERPRETATION},
        {"role": "user", "content": f"Interpret these fleet messages and extract actionable signals:\n\n{_truncate(msg_text)}"},
    ], temperature=0.2)


# --- Capability 2: Evidence Summarization ---

def summarize_vessel_evidence(store: DataStore, vessel_id: str) -> Optional[str]:
    """Generate natural-language summary of vessel's operational state."""
    if not is_configured():
        return None

    context = _vessel_context(store, vessel_id)
    return chat_completion([
        {"role": "system", "content": prompts.EVIDENCE_SUMMARIZATION},
        {"role": "user", "content": f"Summarize the current operational state and exposures for this vessel:\n\n{context}"},
    ], temperature=0.3, max_tokens=800)


# --- Capability 3: Anomaly Narrative ---

def explain_anomaly(store: DataStore, vessel_id: str, anomaly_description: str) -> Optional[str]:
    """Explain why a data pattern or telemetry trend is concerning."""
    if not is_configured():
        return None

    context = _vessel_context(store, vessel_id)
    return chat_completion([
        {"role": "system", "content": prompts.ANOMALY_NARRATIVE},
        {"role": "user", "content": f"Explain this anomaly in operational context:\n\n"
                                    f"ANOMALY: {anomaly_description}\n\n"
                                    f"VESSEL EVIDENCE:\n{context}"},
    ], temperature=0.3, max_tokens=1000)


# --- Capability 4: Decision Recommendation ---

def recommend_options(store: DataStore, vessel_id: str, exposure_summary: str) -> Optional[str]:
    """Suggest bounded decision options for an exposure."""
    if not is_configured():
        return None

    context = _vessel_context(store, vessel_id)
    return chat_completion([
        {"role": "system", "content": prompts.DECISION_RECOMMENDATION},
        {"role": "user", "content": f"Suggest bounded decision options for this exposure:\n\n"
                                    f"EXPOSURE: {exposure_summary}\n\n"
                                    f"VESSEL EVIDENCE:\n{context}"},
    ], temperature=0.4, max_tokens=1200)


# --- Capability 5: Conversational Investigation ---

def investigate(store: DataStore, vessel_id: str, conversation_history: list[dict],
               user_question: str) -> Optional[str]:
    """Answer operator questions about vessel evidence."""
    if not is_configured():
        return None

    context = _vessel_context(store, vessel_id)
    messages = [
        {"role": "system", "content": prompts.CONVERSATIONAL_INVESTIGATION +
         f"\n\nVESSEL EVIDENCE:\n{context}"},
    ]
    # Add conversation history (last 10 turns)
    messages.extend(conversation_history[-10:])
    messages.append({"role": "user", "content": user_question})

    return chat_completion(messages, temperature=0.3, max_tokens=1000)
