"""Fleet Overview Page — US-01 through US-05."""
import sys
from pathlib import Path
sys.path.insert(0, str(Path(__file__).parent.parent.parent))

import streamlit as st
import pandas as pd
import json

from backend.services import api_gateway

st.set_page_config(page_title="Fleet Overview — FDSS", page_icon="🚢", layout="wide")


@st.cache_resource
def initialize_data():
    return api_gateway.initialize_store()


store = initialize_data()

st.title("📊 Fleet Overview")
st.caption("All 22 vessels ranked by operational attention indicator (US-01)")

# Domain Filter (US-03)
col_filter, col_info = st.columns([3, 1])
with col_filter:
    domain_filter = st.selectbox(
        "Domain Filter",
        ["All Domains", "Marine", "Technical", "Crew", "Cargo", "Environmental", "Cyber", "Safety"],
        index=0,
    )

with col_info:
    st.info("⚠️ Safety signals visible regardless of filter (C-SC-01)")

filter_value = None if domain_filter == "All Domains" else domain_filter.lower()
overview = api_gateway.get_fleet_overview(store, domain_filter=filter_value)

# Severity color mapping
def severity_icon(counts):
    if counts.get("CRITICAL", 0) > 0:
        return "🔴"
    elif counts.get("HIGH", 0) > 0:
        return "🟠"
    elif counts.get("MEDIUM", 0) > 0:
        return "🟡"
    elif counts.get("LOW", 0) > 0:
        return "🟢"
    return "⚪"


def format_window(minutes):
    if minutes is None:
        return "—"
    if minutes < 60:
        return f"{minutes}m"
    hours = minutes / 60
    if hours < 24:
        return f"{hours:.0f}h"
    days = hours / 24
    return f"{days:.1f}d"


# Fleet table
st.markdown("---")

for i, v in enumerate(overview):
    severity = severity_icon(v["severity_counts"])
    exposure_summary = " | ".join(
        f"{count} {sev}" for sev, count in sorted(v["severity_counts"].items(),
        key=lambda x: {"CRITICAL": 0, "HIGH": 1, "MEDIUM": 2, "LOW": 3}.get(x[0], 4))
    ) if v["severity_counts"] else "No exposures"

    with st.container():
        cols = st.columns([0.5, 2, 1.5, 1, 1.2, 2, 1])
        with cols[0]:
            st.markdown(f"### {severity}")
        with cols[1]:
            st.markdown(f"**{v['vessel_name']}**")
            st.caption(f"{v['vessel_type']} · IMO {v['imo_number']}")
        with cols[2]:
            if v["active_voyage"]:
                voyage = v["active_voyage"]
                st.caption(f"📍 {voyage.get('origin_port', '?')} → {voyage.get('destination_port', '?')}")
            else:
                st.caption("No active voyage")
        with cols[3]:
            st.metric("Attention", f"{v['attention_score']:.1f}", label_visibility="collapsed")
        with cols[4]:
            window_label = format_window(v["decision_window_minutes"])
            st.metric("Window", window_label, label_visibility="collapsed")
        with cols[5]:
            st.caption(exposure_summary)
        with cols[6]:
            if st.button("Investigate →", key=f"btn_{v['vessel_id']}"):
                st.session_state["selected_vessel_id"] = v["vessel_id"]
                st.switch_page("pages/2_Vessel_Detail.py")

    # Expandable exposure details (US-01 acceptance: clicking shows evidence factors)
    if v["exposures"]:
        with st.expander(f"📋 {len(v['exposures'])} exposure(s) — click to see evidence"):
            for exp in v["exposures"]:
                exp_dict = dict(exp) if not isinstance(exp, dict) else exp
                sev_badge = {"CRITICAL": "🔴", "HIGH": "🟠", "MEDIUM": "🟡", "LOW": "🟢"}.get(
                    exp_dict["severity"], "⚪")
                st.markdown(f"{sev_badge} **{exp_dict['rule_name']}** ({exp_dict['domain']})")

                summaries = json.loads(exp_dict["evidence_summaries"]) if isinstance(
                    exp_dict["evidence_summaries"], str) else exp_dict.get("evidence_summaries", [])
                for s in summaries:
                    st.markdown(f"  - {s}")

                authorities = json.loads(exp_dict["authority_roles"]) if isinstance(
                    exp_dict["authority_roles"], str) else exp_dict.get("authority_roles", [])
                if authorities:
                    st.caption(f"Authority required: {', '.join(authorities)}")

    st.divider()

# Stale evidence warnings (US-05)
stale_vessels = [v for v in overview if any(
    e.get("rule_id") == "EXP-11" or (isinstance(e, dict) and e.get("rule_id") == "EXP-11")
    for e in v["exposures"]
)]
if stale_vessels:
    st.warning(f"⚠️ {len(stale_vessels)} vessel(s) with stale or absent evidence data")
