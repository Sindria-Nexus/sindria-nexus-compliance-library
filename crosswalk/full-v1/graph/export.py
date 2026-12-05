"""JSON and GraphML export / loading for the crosswalk knowledge graph.

JSON format (node-link): ``{"nodes": [...], "edges": [...], "meta": {...}}``.
GraphML: well-formed XML, all attributes string-typed (every attribute
value is stored JSON-encoded so the round-trip is exact: a string stays a
string, a number stays a number, a list stays a list).

Both exporters sort nodes by id and edges by id before writing, so output
is deterministic for a given graph dict.
"""

import json
import sys
import xml.etree.ElementTree as ET
from pathlib import Path

if __package__ in (None, ""):
    sys.path.insert(0, str(Path(__file__).resolve().parent.parent))

GRAPHML_NS = "http://graphml.graphdrawing.org/xmlns"
ET.register_namespace("", GRAPHML_NS)

# Cap on a graph JSON read (L-5, Pass 6 security review). The shipped
# graph is ~1 MB; 50 MB is a generous bound for any legitimate graph.
MAX_GRAPH_JSON_BYTES = 50 * 1024 * 1024


def _sorted_graph(graph):
    nodes = sorted(graph["nodes"], key=lambda n: n["id"])
    edges = sorted(graph["edges"], key=lambda e: e["id"])
    return {"nodes": nodes, "edges": edges, "meta": graph.get("meta", {})}


def export_json(graph, path):
    """Write the graph dict to *path* as node-link JSON (deterministic)."""
    path = Path(path)
    data = _sorted_graph(graph)
    text = json.dumps(data, indent=2, sort_keys=True, ensure_ascii=False) + "\n"
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(text, encoding="utf-8")
    return path


def load_json(path):
    """Read a node-link JSON file back into a graph dict."""
    path = Path(path)
    # L-5 (Pass 6 security review): a tampered or accidentally huge
    # local file must fail loudly instead of exhausting memory. The
    # shipped graph is ~1 MB; 50 MB is a generous bound.
    if path.stat().st_size > MAX_GRAPH_JSON_BYTES:
        raise ValueError(
            f"{path}: exceeds the {MAX_GRAPH_JSON_BYTES}-byte graph JSON "
            f"size cap; refusing to load it")
    with open(path, encoding="utf-8") as fh:
        data = json.load(fh)
    if not isinstance(data, dict) or "nodes" not in data or "edges" not in data:
        raise ValueError(f"{path}: not a node-link graph JSON "
                         "(needs 'nodes' and 'edges')")
    data.setdefault("meta", {})
    return data


# --------------------------------------------------------------- GraphML
def _attr_names(items, skip):
    names = set()
    for item in items:
        for key in item:
            if key not in skip:
                names.add(key)
    return sorted(names)


def export_graphml(graph, path):
    """Write the graph dict to *path* as GraphML (directed, string attrs)."""
    path = Path(path)
    data = _sorted_graph(graph)
    root = ET.Element(f"{{{GRAPHML_NS}}}graphml")
    node_keys = _attr_names(data["nodes"], {"id"})
    edge_keys = _attr_names(data["edges"], {"id", "source", "target"})
    for name in node_keys:
        key = ET.SubElement(root, f"{{{GRAPHML_NS}}}key")
        key.set("id", f"n_{name}")
        key.set("for", "node")
        key.set("attr.name", name)
        key.set("attr.type", "string")
    for name in edge_keys:
        key = ET.SubElement(root, f"{{{GRAPHML_NS}}}key")
        key.set("id", f"e_{name}")
        key.set("for", "edge")
        key.set("attr.name", name)
        key.set("attr.type", "string")
    graph_el = ET.SubElement(root, f"{{{GRAPHML_NS}}}graph")
    graph_el.set("id", "sindria-crosswalk")
    graph_el.set("edgedefault", "directed")
    for node in data["nodes"]:
        node_el = ET.SubElement(graph_el, f"{{{GRAPHML_NS}}}node")
        node_el.set("id", node["id"])
        for name in node_keys:
            if name in node:
                data_el = ET.SubElement(node_el, f"{{{GRAPHML_NS}}}data")
                data_el.set("key", f"n_{name}")
                data_el.text = json.dumps(node[name], ensure_ascii=False)
    for edge in data["edges"]:
        edge_el = ET.SubElement(graph_el, f"{{{GRAPHML_NS}}}edge")
        edge_el.set("id", edge["id"])
        edge_el.set("source", edge["source"])
        edge_el.set("target", edge["target"])
        for name in edge_keys:
            if name in edge:
                data_el = ET.SubElement(edge_el, f"{{{GRAPHML_NS}}}data")
                data_el.set("key", f"e_{name}")
                data_el.text = json.dumps(edge[name], ensure_ascii=False)
    tree = ET.ElementTree(root)
    ET.indent(tree, space="  ")
    path.parent.mkdir(parents=True, exist_ok=True)
    tree.write(path, encoding="utf-8", xml_declaration=True)
    return path


def load_graphml(path):
    """Read a GraphML file written by export_graphml back into a graph dict."""
    path = Path(path)
    # D4 (Pass 7 security review): same size cap as load_json (L-5).
    # The shipped GraphML is ~1 MB; 50 MB is a generous bound.
    if path.stat().st_size > MAX_GRAPH_JSON_BYTES:
        raise ValueError(
            f"{path}: exceeds the {MAX_GRAPH_JSON_BYTES}-byte graph "
            f"GraphML size cap; refusing to load it")
    tree = ET.parse(path)
    root = tree.getroot()
    ns = {"g": GRAPHML_NS}
    key_names = {}
    for key_el in root.findall("g:key", ns):
        key_names[key_el.get("id")] = key_el.get("attr.name")
    graph_el = root.find("g:graph", ns)
    if graph_el is None:
        raise ValueError(f"{path}: no <graph> element in GraphML")
    nodes = []
    for node_el in graph_el.findall("g:node", ns):
        node = {"id": node_el.get("id")}
        for data_el in node_el.findall("g:data", ns):
            name = key_names.get(data_el.get("key"))
            if name is not None:
                node[name] = json.loads(data_el.text) if data_el.text is not None else None
        nodes.append(node)
    edges = []
    for edge_el in graph_el.findall("g:edge", ns):
        edge = {"id": edge_el.get("id"),
                "source": edge_el.get("source"),
                "target": edge_el.get("target")}
        for data_el in edge_el.findall("g:data", ns):
            name = key_names.get(data_el.get("key"))
            if name is not None:
                edge[name] = json.loads(data_el.text) if data_el.text is not None else None
        edges.append(edge)
    return {"nodes": nodes, "edges": edges, "meta": {}}
