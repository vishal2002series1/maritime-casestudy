"""System Status Page — US-31, US-33."""
import sys
from pathlib import Path
sys.path.insert(0, str(Path(__file__).parent.parent.parent))

import streamlit as st
import pandas as pd

from backend.services import api_gateway

st.set_page_config(page_title="System Status — FDSS", page_icon="📡", layout="wide")


@st.cache_resource
def initialize_data():
    return api_gateway.initialize_store()


store = initialize_data()

st.title("📡 System Status & Data Freshness")
st.caption("Connectivity status per source system (US-33). "
           "All data is static/synthetic (C-EN-01) — status reflects last ingested data.")

status = api_gateway.get_system_status(store)

# Overall status
all_connected = all(s["status"] == "CONNECTED" for s in status.values())
if all_connected:
    st.success("● All source systems: data available")
else:
    missing = [k for k, s in status.items() if s["status"] != "CONNECTED"]
    st.warning(f"⚠️ {len(missing)} source(s) with no data: {', '.join(missing)}")

st.markdown("---")

# Table
rows = []
for system, info in sorted(status.items()):
    status_icon = "🟢" if info["status"] == "CONNECTED" else "🔴"
    rows.append({
        "Status": status_icon,
        "Source System": system,
        "Last Data Received": info["last_data_received"] or "No data",
        "Record Count": info["record_count"],
        "Connection": info["status"],
    })

df = pd.DataFrame(rows)
st.dataframe(df, use_container_width=True, hide_index=True)

st.markdown("---")
st.subheader("ℹ️ Notes")
st.markdown("""
- **Data is static and synthetic** (constraint C-EN-01). No live connection exists.
- In a production deployment, this panel would show real-time connectivity status per source.
- **Degraded mode (US-31):** If source connectivity were lost, the application would continue
  serving cached data with a visible staleness banner.
- **Decision recording in degraded mode (US-32):** Decision records would queue locally and
  sync on reconnection. Queued records would show a "pending sync" badge.
""")

# Ontology graph status
st.subheader("🧭 Ontology Graph")
if store.ontology_db_path:
    st.success(f"Ontology database ready: {store.ontology_db_path}")
    st.caption(f"Node types: {', '.join(store.ontology_stats.get('node_types', []))}")
    st.caption(f"Edge types: {', '.join(store.ontology_stats.get('edge_types', []))}")
    st.caption(f"Nodes: {store.ontology_stats.get('node_count', 0)} · Edges: {store.ontology_stats.get('edge_count', 0)}")
else:
    st.warning("Ontology database not available")
    if getattr(store, "ontology_error", None):
        st.caption(f"Ontology error: {store.ontology_error}")

# Data summary
st.subheader("📊 Data Summary")
total_records = sum(s["record_count"] for s in status.values())
st.metric("Total Evidence Records", f"{total_records:,}")

col1, col2 = st.columns(2)
with col1:
    st.markdown("**High-Volume Sources:**")
    sorted_by_count = sorted(status.items(), key=lambda x: x[1]["record_count"], reverse=True)
    for sys_name, info in sorted_by_count[:5]:
        st.caption(f"- {sys_name}: {info['record_count']:,} records")
with col2:
    st.markdown("**Low-Volume Sources:**")
    for sys_name, info in sorted_by_count[-5:]:
        st.caption(f"- {sys_name}: {info['record_count']:,} records")
