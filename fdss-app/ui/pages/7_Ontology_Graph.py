"""Ontology Graph Visualization Page."""
import sys
from pathlib import Path
sys.path.insert(0, str(Path(__file__).parent.parent.parent))

import streamlit as st

from backend.services import api_gateway

st.set_page_config(page_title="Ontology Graph — FDSS", page_icon="🧭", layout="wide")


@st.cache_resource
def initialize_data():
    return api_gateway.initialize_store()


store = initialize_data()

st.title("🧭 Ontology Graph")
st.caption("Graph view of ontology nodes and relationships for a selected vessel")

graph = getattr(store, "ontology_graph", None)
if not graph:
    st.warning("Ontology graph is not available")
    if getattr(store, "ontology_error", None):
        st.caption(f"Ontology error: {store.ontology_error}")
    st.stop()

overview = api_gateway.get_fleet_overview(store)
vessel_options = {v["vessel_id"]: f"{v['vessel_name']} ({v['vessel_type']})" for v in overview}
selected_id = st.selectbox("Select Vessel", options=list(vessel_options.keys()),
                           format_func=lambda x: vessel_options[x])

edge_types = sorted(set([e.get("Label") for e in store.ontology_edges if e.get("Label")]))
default_edges = [e for e in edge_types if e in ("has_voyage", "has_port_call", "calls_port", "exposure_of")]
selected_edges = st.multiselect("Edge types", edge_types, default=default_edges or edge_types)

max_nodes = st.slider("Max nodes", min_value=10, max_value=200, value=80, step=10)


def _edges_for_vessel():
    nodes = set([selected_id])
    dot_lines = ["digraph G {", "rankdir=LR;"]
    dot_lines.append(f'"{selected_id}" [shape=box, style=filled, fillcolor=lightgrey];')

    def add_edge(df, source, target, label):
        if source not in nodes and len(nodes) < max_nodes:
            nodes.add(source)
        if target not in nodes and len(nodes) < max_nodes:
            nodes.add(target)
        if source in nodes and target in nodes:
            dot_lines.append(f'"{source}" -> "{target}" [label="{label}"];')

    edges = store.ontology_edges
    for edge_label in selected_edges:
        subset = [e for e in edges if e.get("Label") == edge_label]
        if not subset:
            continue

        if edge_label == "has_voyage":
            for row in subset:
                if row.get("Source") == selected_id:
                    add_edge(None, row.get("Source"), row.get("Target"), "HAS_VOYAGE")

        if edge_label == "has_port_call":
            voyage_ids = [e.get("Target") for e in edges if e.get("Label") == "has_voyage" and e.get("Source") == selected_id]
            for row in subset:
                if row.get("Source") in voyage_ids:
                    add_edge(None, row.get("Source"), row.get("Target"), "HAS_PORT_CALL")

        if edge_label == "calls_port":
            voyage_ids = [e.get("Target") for e in edges if e.get("Label") == "has_voyage" and e.get("Source") == selected_id]
            pc_ids = [e.get("Target") for e in edges if e.get("Label") == "has_port_call" and e.get("Source") in voyage_ids]
            for row in subset:
                if row.get("Source") in pc_ids:
                    add_edge(None, row.get("Source"), row.get("Target"), "CALLS_PORT")

        if edge_label == "exposure_of":
            for row in subset:
                if row.get("Target") == selected_id:
                    add_edge(None, row.get("Source"), row.get("Target"), "EXPOSURE_OF")

    dot_lines.append("}")
    return "\n".join(dot_lines)


dot = _edges_for_vessel()
st.graphviz_chart(dot)

st.caption("Graph includes vessel, related voyages, port calls, ports, and exposures from the ontology DB.")
