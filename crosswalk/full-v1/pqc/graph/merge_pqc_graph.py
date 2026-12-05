#!/usr/bin/env python3
"""Merge the PQC graph fragment into the Pass 7 base graph (Pass 7.1).

Run from the package root::

    python3 pqc/graph/merge_pqc_graph.py [--out pqc/graph/combined_graph.json]

Loads ``graph/graph.json`` (base, schema v2, 1,588 nodes / 2,841 edges)
plus the PQC fragment (``pqc/graph/pqc_nodes.json`` +
``pqc/graph/pqc_edges.json``) and writes a COMBINED graph to a NEW
file. It NEVER writes ``graph/graph.json`` or ``graph/graph.graphml``:
the base graph is read-only input. Deterministic: nodes and edges are
sorted by id, so the same inputs always produce a byte-identical
output (no timestamps are written into the combined graph). The
combined graph's ``meta["counts"]`` describes the COMBINED graph
(base + fragment); the base counts are preserved separately in
``meta["pqc_fragment"]["base_counts"]``.

Preservation guarantee (checked by this script, not assumed): every
base node and every base edge appears in the combined graph with its
full attribute set unchanged. The script fails loudly on:

* an id collision between a PQC node/edge id and a base id;
* a duplicate id inside the fragment;
* a fragment edge whose source or target is not in the combined node set;
* a fragment edge whose type is neither a schema-v2 edge type nor a
  listed PROPOSED edge type (see pqc/graph/GRAPH_INTEGRATION.md);
* a fragment node whose type is not one of the proposed PQC types.

PQC node/edge types are PROPOSALS for a future schema v3, not schema
v2: the combined graph's ``meta`` records that explicitly
(``meta["pqc_fragment"]``), and the base ``meta`` is otherwise copied
unchanged. The combined graph is therefore NOT a schema-v2 graph; it
is a base-v2 graph plus a clearly-labelled proposal fragment. Any
consumer that validates against schema v2 must filter to the base
nodes/edges (fragment algorithm ids are the inventory's ``ALG-*``
ids, shared with ``pqc/algorithm_inventory/``; fragment standard /
category ids start with ``pqc-`` and edge ids with ``pqce``).

Standard library only, no network, deterministic.
"""

import argparse
import json
import sys
from collections import Counter
from pathlib import Path

PKG_ROOT = Path(__file__).resolve().parent.parent.parent
BASE_GRAPH = PKG_ROOT / "graph" / "graph.json"
FRAGMENT_NODES = Path(__file__).resolve().parent / "pqc_nodes.json"
FRAGMENT_EDGES = Path(__file__).resolve().parent / "pqc_edges.json"
DEFAULT_OUT = Path(__file__).resolve().parent / "combined_graph.json"

# Proposed PQC node types (GRAPH_INTEGRATION.md §2). Not schema v2.
PROPOSED_NODE_TYPES = ("pqc_algorithm", "pqc_standard", "pqc_category")

# Proposed PQC edge types (GRAPH_INTEGRATION.md §3). Not schema v2.
# A fragment edge may also use a schema-v2 edge type, but the current
# fragment uses only proposed types (it has no edges to base nodes).
PROPOSED_EDGE_TYPES = ("STANDARDIZES", "APPROVES", "EXCLUDES", "REPLACES",
                       "BACKUP_FOR", "IN_CATEGORY", "DEPRECATES", "SELECTS")

# Schema-v2 edge types (graph/schema.py EDGE_TYPES, copied so this
# script stays loadable without importing the graph package).
SCHEMA_V2_EDGE_TYPES = (
    "SATISFIES_PART", "EVALUATED_NO_MAPPING", "SUPPORTS", "DEPENDS_ON",
    "DERIVED_FROM", "SUPERSEDES", "CONFLICTS_WITH", "APPLIES_FROM",
    "EVIDENCED_BY", "REQUIRES_REVIEW", "AFFECTED_BY", "ASSESSMENT_OF",
    "APPLIES_TO", "AFFECTS", "HAS_FINDING",
)

MAX_JSON_BYTES = 50 * 1024 * 1024  # same bound class as graph/export.py


class MergeError(Exception):
    """Raised when the fragment cannot be merged cleanly."""


def _load_json(path, what):
    path = Path(path)
    if path.stat().st_size > MAX_JSON_BYTES:
        raise MergeError(f"{path}: exceeds the {MAX_JSON_BYTES}-byte cap")
    try:
        return json.loads(path.read_text(encoding="utf-8"))
    except json.JSONDecodeError as exc:
        raise MergeError(f"{path}: invalid JSON ({exc})") from exc


def load_fragment():
    """Load and structurally validate the PQC fragment."""
    nodes_doc = _load_json(FRAGMENT_NODES, "fragment nodes")
    edges_doc = _load_json(FRAGMENT_EDGES, "fragment edges")
    nodes = nodes_doc.get("nodes")
    edges = edges_doc.get("edges")
    if not isinstance(nodes, list) or not nodes:
        raise MergeError("fragment nodes: missing or empty 'nodes' list")
    if not isinstance(edges, list) or not edges:
        raise MergeError("fragment edges: missing or empty 'edges' list")

    seen = set()
    for node in nodes:
        if not isinstance(node, dict):
            raise MergeError(f"fragment node is not an object: {node!r}")
        nid = node.get("id")
        if not nid or nid in seen:
            raise MergeError(f"fragment node id missing or duplicated: {nid!r}")
        seen.add(nid)
        if node.get("type") not in PROPOSED_NODE_TYPES:
            raise MergeError(
                f"fragment node {nid}: type {node.get('type')!r} is not a "
                f"proposed PQC node type {PROPOSED_NODE_TYPES}")
        for key in ("label", "provenance"):
            if key not in node:
                raise MergeError(f"fragment node {nid}: missing {key!r}")
        prov = node["provenance"]
        if not isinstance(prov, dict) or "source_file" not in prov \
                or "ref" not in prov:
            raise MergeError(
                f"fragment node {nid}: provenance needs source_file + ref")

    edge_ids = set()
    for edge in edges:
        if not isinstance(edge, dict):
            raise MergeError(f"fragment edge is not an object: {edge!r}")
        eid = edge.get("id")
        if not eid or eid in edge_ids:
            raise MergeError(f"fragment edge id missing or duplicated: {eid!r}")
        edge_ids.add(eid)
        etype = edge.get("type")
        if etype not in PROPOSED_EDGE_TYPES and etype not in SCHEMA_V2_EDGE_TYPES:
            raise MergeError(
                f"fragment edge {eid}: type {etype!r} is neither a schema-v2 "
                "edge type nor a proposed PQC edge type")
        for key in ("source", "target", "provenance", "evidence"):
            if key not in edge:
                raise MergeError(f"fragment edge {eid}: missing {key!r}")
        if edge["source"] not in seen or edge["target"] not in seen:
            raise MergeError(
                f"fragment edge {eid}: endpoint not in the fragment node set "
                f"({edge['source']!r} -> {edge['target']!r})")
    return nodes, edges


def merge(base_path=None, out_path=None):
    """Merge base + fragment; write the combined graph; return its dict.

    Raises MergeError on any collision or structural problem. The base
    graph file is only ever read, never written.
    """
    base = _load_json(base_path or BASE_GRAPH, "base graph")
    base_nodes = base.get("nodes", [])
    base_edges = base.get("edges", [])
    frag_nodes, frag_edges = load_fragment()

    base_node_ids = {n["id"] for n in base_nodes}
    base_edge_ids = {e["id"] for e in base_edges}
    for node in frag_nodes:
        if node["id"] in base_node_ids:
            raise MergeError(
                f"fragment node id collides with base graph: {node['id']!r}")
    for edge in frag_edges:
        if edge["id"] in base_edge_ids:
            raise MergeError(
                f"fragment edge id collides with base graph: {edge['id']!r}")

    combined_nodes = sorted(base_nodes + frag_nodes, key=lambda n: n["id"])
    combined_edges = sorted(base_edges + frag_edges, key=lambda e: e["id"])

    # Preservation proof, computed here (not assumed): every base node
    # and edge, with its full attribute set, is present in the merge.
    by_id_nodes = {n["id"]: n for n in combined_nodes}
    by_id_edges = {e["id"]: e for e in combined_edges}
    for node in base_nodes:
        if by_id_nodes.get(node["id"]) != node:
            raise MergeError(
                f"preservation failure: base node {node['id']!r} altered")
    for edge in base_edges:
        if by_id_edges.get(edge["id"]) != edge:
            raise MergeError(
                f"preservation failure: base edge {edge['id']!r} altered")

    meta = dict(base.get("meta", {}))
    meta["pqc_fragment"] = {
        "fragment_version": "7.1.0",
        "nodes_added": len(frag_nodes),
        "edges_added": len(frag_edges),
        "proposed_node_types": list(PROPOSED_NODE_TYPES),
        "proposed_edge_types": list(PROPOSED_EDGE_TYPES),
        "schema_note": ("PQC node/edge types are PROPOSALS for a future "
                        "schema v3 (see pqc/graph/GRAPH_INTEGRATION.md); "
                        "they are NOT schema v2 types. The combined graph "
                        "is a schema-v2 base graph plus a labelled "
                        "proposal fragment."),
        "base_nodes_preserved": len(base_nodes),
        "base_edges_preserved": len(base_edges),
        # The base meta["counts"] is carried over verbatim by the dict()
        # copy above; keep it here so the base totals stay recoverable
        # after meta["counts"] is rewritten to the combined totals below.
        "base_counts": dict(base.get("meta", {}).get("counts", {})),
    }
    counts = {"nodes": len(combined_nodes), "edges": len(combined_edges)}
    # meta["counts"] must describe THIS file's contents (the combined
    # graph), not the base graph it was copied from. (Pass 7.2 Phase 8:
    # the Pass 7.1 build copied base meta verbatim, so the shipped
    # combined graph claimed 1,588 nodes / 2,841 edges while holding
    # 1,612 / 2,885.)
    meta["counts"] = {
        "nodes": len(combined_nodes),
        "edges": len(combined_edges),
        "nodes_by_type": dict(sorted(
            Counter(n["type"] for n in combined_nodes).items())),
        "edges_by_type": dict(sorted(
            Counter(e["type"] for e in combined_edges).items())),
    }
    combined = {"meta": meta, "nodes": combined_nodes, "edges": combined_edges}

    out = Path(out_path) if out_path else DEFAULT_OUT
    if out.resolve() == Path(BASE_GRAPH).resolve():
        raise MergeError("refusing to write over the base graph/graph.json")
    out.write_text(json.dumps(combined, indent=2, sort_keys=True)
                   + "\n", encoding="utf-8")
    return combined, counts, {"nodes": len(base_nodes),
                              "edges": len(base_edges)}


def main(argv=None):
    ap = argparse.ArgumentParser(
        description="Merge the PQC fragment into the base graph (new file).")
    ap.add_argument("--out", default=None,
                    help="output path (default: pqc/graph/combined_graph.json)")
    ap.add_argument("--base", default=None,
                    help="base graph path (default: graph/graph.json)")
    args = ap.parse_args(argv)
    try:
        _, counts, base_counts = merge(base_path=args.base, out_path=args.out)
    except MergeError as exc:
        print(f"MERGE FAILED: {exc}", file=sys.stderr)
        return 1
    out = Path(args.out) if args.out else DEFAULT_OUT
    print(f"merged: base {base_counts['nodes']} nodes / "
          f"{base_counts['edges']} edges + fragment "
          f"{counts['nodes'] - base_counts['nodes']} nodes / "
          f"{counts['edges'] - base_counts['edges']} edges "
          f"-> {counts['nodes']} nodes / {counts['edges']} edges")
    print("preservation: all base nodes/edges present byte-identical "
          "(attribute-for-attribute)")
    print(f"wrote {out}")
    return 0


if __name__ == "__main__":
    sys.exit(main())
