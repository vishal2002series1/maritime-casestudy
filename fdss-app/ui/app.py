"""FDSS Streamlit Application — reads directly from CSV/JSONL.

Run: streamlit run ui/app.py
"""
import sys
from pathlib import Path

# Add project root to path
sys.path.insert(0, str(Path(__file__).parent.parent))

import streamlit as st
import logging

from backend.config import ROLES
from backend.services import api_gateway

logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)

st.set_page_config(
    page_title="FDSS — Fleet Decision Support System",
    page_icon="🚢",
    layout="wide",
    initial_sidebar_state="expanded",
)


@st.cache_resource
def initialize_data():
    """Load CSVs into memory and compute exposures. Cached across reruns."""
    return api_gateway.initialize_store()


# --- Sidebar ---
st.sidebar.title("⚓ FDSS")
st.sidebar.markdown("**Fleet Decision Support System**")
st.sidebar.markdown("*MarisNova Fleet Services*")
st.sidebar.divider()

role_display = {
    "FOC_OPERATOR": "FOC Duty Operator",
    "MARINE_SUPERINTENDENT": "Marine Superintendent",
    "TECHNICAL_SUPERINTENDENT": "Technical Superintendent",
    "DPA": "Designated Person Ashore (DPA)",
    "CREWING_MANAGER": "Crewing Manager",
    "CARGO_CONTROL": "Cargo & Reefer Control",
    "ENVIRONMENTAL_COMPLIANCE": "Environmental Compliance",
    "CHARTERING_COMMERCIAL": "Chartering & Commercial",
    "PROCUREMENT_BUNKER": "Procurement & Bunker",
    "CYBER_ITOT": "Cybersecurity / IT-OT",
    "FLEET_DIRECTOR": "Fleet Operations Director",
}

selected_role = st.sidebar.selectbox(
    "👤 Active Role", options=ROLES,
    format_func=lambda r: role_display.get(r, r), index=0,
)
st.session_state["active_role"] = selected_role
st.session_state["operator_id"] = f"operator_{selected_role.lower()}"

st.sidebar.divider()
st.sidebar.caption("Operating Window: 8–12 June 2026")
st.sidebar.caption("⚠️ Advisory Only — No Operational Control")
st.sidebar.caption("Data loaded directly from CSV/JSONL (no DB ingestion)")

# Initialize
with st.spinner("Loading fleet data from CSV files..."):
    store = initialize_data()

# --- Main Content ---
st.title("🚢 Fleet Decision Support System")
st.markdown("""
Welcome to the **MarisNova FDSS**. This advisory-only application correlates
multi-domain fleet evidence to surface vessels requiring cross-functional human review.

**Navigate using the sidebar pages:**
- **Fleet Overview** — Prioritized vessel list with attention indicators
- **Vessel Detail** — Multi-domain evidence investigation
- **Decision Log** — Audit trail of all recorded decisions
- **Safety Feed** — DPA safety event feed (immune to commercial filtering)
- **System Status** — Data freshness and source connectivity
""")

st.info(
    "**Advisory Only (C-OA-01):** This system informs — humans decide and execute. "
    "No write-back to any operational system is performed."
)

status = api_gateway.get_system_status(store)
if any(s.get("status") != "CONNECTED" for s in status.values()):
    st.warning("Degraded mode: one or more sources report no data. Cached evidence in use.")

overview = api_gateway.get_fleet_overview(store)
col1, col2, col3, col4 = st.columns(4)
with col1:
    st.metric("Total Vessels", len(overview))
with col2:
    critical = sum(1 for v in overview if v["severity_counts"].get("CRITICAL", 0) > 0)
    st.metric("Critical Exposures", critical)
with col3:
    high = sum(1 for v in overview if v["severity_counts"].get("HIGH", 0) > 0)
    st.metric("High Exposures", high)
with col4:
    top = overview[0] if overview else None
    if top:
        st.metric("Top Attention", f"{top['vessel_name']}", f"Score: {top['attention_score']}")
