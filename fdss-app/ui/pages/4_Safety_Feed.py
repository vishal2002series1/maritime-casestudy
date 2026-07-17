"""DPA Safety Feed Page — US-28, US-29, US-30."""
import sys
from pathlib import Path
sys.path.insert(0, str(Path(__file__).parent.parent.parent))

import streamlit as st
import json

from backend.services import api_gateway
from backend.config import ROLE_ACCESS

st.set_page_config(page_title="Safety Feed — FDSS", page_icon="🛡️", layout="wide")


@st.cache_resource
def initialize_data():
    return api_gateway.initialize_store()


store = initialize_data()

st.title("🛡️ DPA Safety Event Feed")
st.caption("Dedicated safety-relevant events — immune to commercial filter suppression (US-28, C-SC-02)")

role = st.session_state.get("active_role", "FOC_OPERATOR")
allowed = ROLE_ACCESS.get("safety_feed", set())

st.info("This feed is NOT filtered or ranked by commercial impact. "
        "Safety events always surface regardless of commercial priority (C-SC-01).")

feed = api_gateway.get_safety_feed(store)
safety_exposures = feed["safety_exposures"]
deferred = feed["deferred_safety"]

# Safety exposures
st.subheader(f"⚠️ Active Safety Exposures ({len(safety_exposures)})")
for exp in safety_exposures:
    sev_icon = {"CRITICAL": "🔴", "HIGH": "🟠", "MEDIUM": "🟡", "LOW": "🟢"}.get(exp["severity"], "⚪")
    with st.container(border=True):
        cols = st.columns([3, 1, 1])
        with cols[0]:
            st.markdown(f"{sev_icon} **{exp['rule_name']}** — {exp['vessel_name']} ({exp['vessel_type']})")
            summaries = json.loads(exp["evidence_summaries"]) if isinstance(exp["evidence_summaries"], str) else []
            for s in summaries:
                st.markdown(f"  📎 {s}")
        with cols[1]:
            st.caption(f"Domain: {exp['domain']}")
            st.caption(f"Severity: {exp['severity']}")
        with cols[2]:
            authorities = json.loads(exp["authority_roles"]) if isinstance(exp["authority_roles"], str) else []
            st.caption(f"Authority: {', '.join(authorities)}")

            # Check if a decision has been recorded
            evidence_ids = json.loads(exp["evidence_ids"]) if isinstance(exp["evidence_ids"], str) else []
            st.caption(f"Evidence: {len(evidence_ids)} item(s)")

# Suppression audit (US-29)
st.subheader("🔍 Safety Suppression Audit (US-29)")
if deferred:
    st.warning(f"⚠️ {len(deferred)} safety event(s) have been deferred")
    for d in deferred:
        st.markdown(f"- **{d['vessel_name']}**: {d.get('decision_text', '?')} "
                   f"(by {d.get('operator_role', '?')}, at {d.get('created_at', '?')})")
        if d.get("deferral_reason"):
            st.caption(f"  Reason: {d['deferral_reason']} · Expires: {d.get('deferral_expires', '?')}")
else:
    st.success("✅ No safety events have been suppressed or deferred.")

st.markdown("---")
st.caption("The DPA can view all deferrals and dismissals of safety-category events. "
           "The system prevents commercial-domain operators from marking safety events as "
           "commercially acceptable (authority separation enforced — C-SC-02).")
