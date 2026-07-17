"""Ontology graph database builder using GraphiPy."""
from __future__ import annotations

from pathlib import Path
from typing import Tuple

from graphipy.graph.graph_base import BaseNode, BaseEdge
from graphipy.graph.graph_dict import DictGraph


class OntologyNode(BaseNode):
    def __init__(self, _id: str, label: str, **attrs):
        super().__init__(_id, label, label)
        for key, value in attrs.items():
            setattr(self, key, value)


class OntologyEdge(BaseEdge):
    def __init__(self, source: str, target: str, label: str, **attrs):
        super().__init__(source, target, label)
        for key, value in attrs.items():
            setattr(self, key, value)


def _nodes_to_rows(graph: DictGraph) -> list[dict]:
    rows = []
    for label, nodes in graph.get_nodes().items():
        for node in nodes.values():
            row = {"Label": label}
            row.update(vars(node))
            rows.append(row)
    return rows


def _edges_to_rows(graph: DictGraph) -> list[dict]:
    rows = []
    for label, edges in graph.get_edges().items():
        for edge in edges.values():
            row = {"Label": label}
            row.update(vars(edge))
            rows.append(row)
    return rows


def build_ontology_graph(store) -> Tuple[DictGraph, Path, dict, list[dict], list[dict]]:
    graph = DictGraph()
    db_root = Path(__file__).resolve().parents[2] / "ontology-db"
    graph.path = str(db_root)
    db_root.mkdir(parents=True, exist_ok=True)

    # Nodes
    for _, v in store.vessels.iterrows():
        graph.create_node(OntologyNode(
            str(v["vessel_id"]), "Vessel",
            vessel_name=v.get("vessel_name"),
            vessel_type=v.get("vessel_type"),
            imo_number=v.get("imo_number"),
        ))

    for _, voy in store.voyages.iterrows():
        graph.create_node(OntologyNode(
            str(voy["voyage_id"]), "Voyage",
            vessel_id=voy.get("canonical_vessel_id") or voy.get("vessel_id"),
            origin_port=voy.get("origin_port"),
            destination_port=voy.get("destination_port"),
        ))

    if not store.port_calls.empty:
        for _, pc in store.port_calls.iterrows():
            graph.create_node(OntologyNode(
                str(pc["port_call_id"]), "PortCall",
                voyage_id=pc.get("voyage_id"),
                port_code=pc.get("port_code"),
                eta_reported=pc.get("eta_reported"),
            ))

    if not store.ports.empty:
        for _, p in store.ports.iterrows():
            graph.create_node(OntologyNode(
                str(p["port_code"]), "Port",
                port_name=p.get("port_name"),
                country=p.get("country"),
            ))

    # Edges
    for _, voy in store.voyages.iterrows():
        vid = voy.get("canonical_vessel_id") or voy.get("vessel_id")
        if vid:
            graph.create_edge(OntologyEdge(str(vid), str(voy["voyage_id"]), "HAS_VOYAGE"))

    if not store.port_calls.empty:
        for _, pc in store.port_calls.iterrows():
            graph.create_edge(OntologyEdge(str(pc.get("voyage_id")), str(pc["port_call_id"]), "HAS_PORT_CALL"))
            if pc.get("port_code"):
                graph.create_edge(OntologyEdge(str(pc["port_call_id"]), str(pc["port_code"]), "CALLS_PORT"))

    if not store.exposures.empty:
        for _, exp in store.exposures.iterrows():
            exp_id = str(exp["exposure_id"])
            graph.create_node(OntologyNode(exp_id, "Exposure",
                                           rule_id=exp.get("rule_id"),
                                           severity=exp.get("severity"),
                                           domain=exp.get("domain")))
            graph.create_edge(OntologyEdge(exp_id, str(exp["vessel_id"]), "EXPOSURE_OF"))

    # Export graph to CSV database
    export_path = Path(graph.export_all_csv("fdss_ontology"))

    nodes = _nodes_to_rows(graph)
    edges = _edges_to_rows(graph)
    stats = {
        "node_types": list(graph.get_nodes().keys()),
        "edge_types": list(graph.get_edges().keys()),
        "node_count": len(nodes),
        "edge_count": len(edges),
    }
    return graph, export_path, stats, nodes, edges
