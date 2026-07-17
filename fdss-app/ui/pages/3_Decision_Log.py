"""Decision Audit Log Page — US-21."""
import sys
from pathlib import Path
sys.path.insert(0, str(Path(__file__).parent.parent.parent))

import streamlit as st
import pandas as pd
import json

from backend.services import api_gateway
from backend.config import ROLE_ACCESS

st.set_page_config(page_title="Decision Log — FDSS", page_icon="📋", layout="wide")


@st.cache_resource
def initialize_data():
    return api_gateway.initialize_store()


store = initialize_data()

st.title("📋 Decision Audit Log")
st.caption("Immutable record of all decisions (US-21). Cannot be edited — amendments create linked records.")

role = st.session_state.get("active_role", "FOC_OPERATOR")
allowed = ROLE_ACCESS.get("decision_audit", set())

# Filter
col1, col2, col3 = st.columns(3)
with col1:
    overview = api_gateway.get_fleet_overview(store)
    vessel_filter = st.selectbox("Filter by Vessel", ["All Vessels"] +
                                  [f"{v['vessel_name']} ({v['vessel_id']})" for v in overview])
with col2:
    type_filter = st.selectbox("Filter by Type", ["All", "PROCEED", "DEFER", "ESCALATE", "REJECT"])
with col3:
    role_filter = st.selectbox("Filter by Authority", ["All", "DPA", "MARINE_SUPERINTENDENT",
                                                         "TECHNICAL_SUPERINTENDENT", "CHARTERING_MANAGER",
                                                         "CREWING_MANAGER"])

# Get decisions
vid = None
if vessel_filter != "All Vessels":
    vid = vessel_filter.split("(")[-1].rstrip(")")

decisions = api_gateway.get_decision_log(vessel_id=vid)

# Apply filters
if type_filter != "All":
    decisions = [d for d in decisions if d.get("decision_type") == type_filter]
if role_filter != "All":
    decisions = [d for d in decisions if d.get("authority_role") == role_filter]

if decisions:
    for d in decisions:
        with st.container(border=True):
            type_icon = {"PROCEED": "✅", "DEFER": "⏸️", "ESCALATE": "🔺", "REJECT": "❌"}.get(
                d.get("decision_type"), "❓")
            st.markdown(f"{type_icon} **{d.get('decision_type')}** — {d.get('vessel_name', d.get('vessel_id'))}")
            st.markdown(f"> {d.get('decision_text', 'No text')}")

            cols = st.columns(4)
            with cols[0]:
                st.caption(f"Authority: **{d.get('authority_role', '?')}**")
            with cols[1]:
                st.caption(f"Operator: {d.get('operator_id', '?')} ({d.get('operator_role', '?')})")
            with cols[2]:
                st.caption(f"Recorded: {d.get('created_at', '?')}")
            with cols[3]:
                evidence = json.loads(d["evidence_ids"]) if isinstance(d.get("evidence_ids"), str) else d.get("evidence_ids", [])
                st.caption(f"Evidence: {', '.join(evidence) if evidence else 'none'}")

            if d.get("deferral_reason"):
                st.warning(f"Deferral reason: {d['deferral_reason']} — expires: {d.get('deferral_expires', '?')}")

            st.caption(f"Decision ID: `{d.get('decision_id', '?')}` — Synced: {'Yes' if d.get('synced') else 'Pending'}")

    st.info(f"Total decisions: {len(decisions)}. Audit log is append-only and immutable (NFR-C1).")
else:
    st.info("No decisions recorded yet. Record decisions from the Vessel Detail page.")
