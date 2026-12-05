"""Graph engine: validation, traversal, impact, propagation, cycles,
orphans, and provenance lookup for the crosswalk knowledge graph.

All functions operate on the plain graph dict
``{"nodes": [...], "edges": [...], "meta": {...}}`` produced by
``graph.build.build_graph`` and readable/writable by ``graph.export``.
No network access; standard library only.

Traversal semantics
-------------------
* The graph is directed, but ``impact`` / ``propagate`` traverse edges in
  EITHER direction by default: every edge in this graph denotes a
  dependency or provenance link, so a neighbour in either direction may
  need re-checking when a node changes. Pass ``directed=True`` to follow
  edge direction only.
* ``impact`` defaults to the mapping subgraph (SATISFIES_PART +
  EVALUATED_NO_MAPPING), which reproduces the REGULATORY_INTELLIGENCE.md
  section 9 traversal: requirement -> its ISO items -> requirements
  sharing those items. Pass ``edge_types=None`` for the full graph.
* ``propagate`` defaults to all edge types (the conservative re-check
  set) and returns a flat ``{node_id: hop}`` mapping.
* ``dependency_analysis`` follows edge direction over the dependency
  edge types only (``schema.DEPENDENCY_EDGE_TYPES``): upstream is what a
  node depends on, downstream is what depends on it.
* ``detect_conflicts`` re-runs the Phase 1 Gap/Strength Contradiction
  Detector (``algorithms/contradiction.py``, read-only) over the
  graph's assessment nodes. Its findings are REVIEW ITEMS, not
  confirmed conflicts: no CONFLICTS_WITH edge is ever minted here.
"""

import argparse
import hashlib
import importlib.util
import json
import sys
from collections import Counter, defaultdict, deque
from pathlib import Path

if __package__ in (None, ""):
    sys.path.insert(0, str(Path(__file__).resolve().parent.parent))

from graph import schema
from graph.export import load_graphml, load_json


# ------------------------------------------------------------------- load
def load_graph(path):
    """Load a graph from JSON (.json) or GraphML (.graphml) by suffix."""
    path = Path(path)
    if path.suffix == ".graphml":
        return load_graphml(path)
    if path.suffix == ".json":
        return load_json(path)
    raise ValueError(f"{path}: unknown graph suffix (want .json or .graphml)")


# ---------------------------------------------------------------- helpers
def node_index(graph):
    """{node_id: node dict} for a graph dict."""
    return {n["id"]: n for n in graph["nodes"]}


def adjacency(graph, edge_types=None, directed=False):
    """{node_id: set(neighbour ids)}.

    ``edge_types`` restricts to those edge types (None = all).
    ``directed=False`` (default) adds the reverse of every edge, so
    traversal follows dependency links in either direction.
    """
    adj = defaultdict(set)
    for node in graph["nodes"]:
        adj[node["id"]]  # ensure every node has an entry, even isolated
    for edge in graph["edges"]:
        if edge_types is not None and edge["type"] not in edge_types:
            continue
        adj[edge["source"]].add(edge["target"])
        if not directed:
            adj[edge["target"]].add(edge["source"])
    return dict(adj)


def neighbors(graph, node_id, edge_types=None, directed=False):
    """Direct neighbours of *node_id* (sorted list)."""
    if node_id not in node_index(graph):
        raise ValueError(f"unknown node: {node_id!r}")
    return sorted(adjacency(graph, edge_types=edge_types, directed=directed)[node_id])


def bfs(graph, start_ids, max_depth=None, edge_types=None, directed=False):
    """Breadth-first traversal from *start_ids*.

    Returns ``{node_id: hop}`` (start nodes at hop 0). ``max_depth=None``
    means unlimited. The visited set is the cycle guard: each node is
    expanded at most once, so cycles cannot loop forever.
    """
    index = node_index(graph)
    for start in start_ids:
        if start not in index:
            raise ValueError(f"unknown node: {start!r}")
    adj = adjacency(graph, edge_types=edge_types, directed=directed)
    depth = {s: 0 for s in start_ids}
    queue = deque(start_ids)
    while queue:
        node = queue.popleft()
        hop = depth[node]
        if max_depth is not None and hop >= max_depth:
            continue
        for nxt in sorted(adj.get(node, ())):
            if nxt not in depth:
                depth[nxt] = hop + 1
                queue.append(nxt)
    return depth


# --------------------------------------------------------------- validate
def validate(graph):
    """Validate a graph dict. Returns a list of error strings (empty = valid).

    Checks: unknown node/edge types, dangling edge references, duplicate
    nodes, duplicate edges (same source/type/target), self-loops, missing
    required attributes, missing provenance on any node/edge, missing
    evidence on any edge, and disallowed (source type, edge type, target
    type) triples.
    """
    errors = []
    nodes = graph.get("nodes")
    edges = graph.get("edges")
    if not isinstance(nodes, list):
        return ["graph['nodes'] is missing or not a list"]
    if not isinstance(edges, list):
        return ["graph['edges'] is missing or not a list"]

    index = {}
    for node in nodes:
        nid = node.get("id")
        if not nid:
            errors.append("node with missing/empty 'id'")
            continue
        if nid in index:
            errors.append(f"duplicate node id: {nid!r}")
            continue
        index[nid] = node
        ntype = node.get("type")
        if ntype not in schema.NODE_TYPES:
            errors.append(f"node {nid!r}: unknown type {ntype!r}")
            continue
        for attr in ("label",) + schema.REQUIRED_NODE_ATTRS.get(ntype, ()):
            if attr not in node or node[attr] in (None, ""):
                errors.append(f"node {nid!r} ({ntype}): missing required attribute {attr!r}")
        prov = node.get("provenance")
        if not isinstance(prov, dict) or not prov.get("source_file") or not prov.get("ref"):
            errors.append(f"node {nid!r}: missing/incomplete provenance "
                          "(needs source_file + ref)")

    seen_edges = set()
    for edge in edges:
        eid = edge.get("id")
        src, dst = edge.get("source"), edge.get("target")
        etype = edge.get("type")
        if not eid:
            errors.append(f"edge {src!r} -> {dst!r}: missing 'id'")
        elif eid in seen_edges:
            errors.append(f"duplicate edge id: {eid!r}")
        else:
            seen_edges.add(eid)
        if etype not in schema.EDGE_TYPES:
            errors.append(f"edge {eid!r}: unknown type {etype!r}")
        if src not in index:
            errors.append(f"edge {eid!r}: dangling source {src!r}")
        if dst not in index:
            errors.append(f"edge {eid!r}: dangling target {dst!r}")
        if src is not None and src == dst:
            errors.append(f"edge {eid!r}: self-loop on {src!r}")
        if src in index and dst in index and etype in schema.EDGE_TYPES:
            triple = (index[src]["type"], etype, index[dst]["type"])
            if triple not in schema.ALLOWED_EDGES:
                errors.append(f"edge {eid!r}: disallowed triple {triple}")
        for attr in schema.REQUIRED_EDGE_ATTRS:
            if attr not in edge or edge[attr] in (None, ""):
                errors.append(f"edge {eid!r}: missing required attribute {attr!r}")
        prov = edge.get("provenance")
        if not isinstance(prov, dict) or not prov.get("source_file") or not prov.get("ref"):
            errors.append(f"edge {eid!r}: missing/incomplete provenance "
                          "(needs source_file + ref)")
    # Duplicate edges: same (source, type, target) twice.
    triples = Counter((e.get("source"), e.get("type"), e.get("target")) for e in edges)
    for triple, count in sorted(triples.items()):
        if count > 1:
            errors.append(f"duplicate edge: {triple} appears {count} times")
    return errors


# ------------------------------------------------------------------ impact
def impact(graph, node_id, max_depth=2, edge_types=schema.DEFAULT_IMPACT_EDGE_TYPES,
           directed=False):
    """Multi-hop impact analysis for *node_id*.

    Returns affected nodes grouped by type and hop::

        {"node": ..., "max_depth": ..., "edge_types": [...],
         "by_hop": {"0": {"requirement": [id]}, "1": {...}, ...},
         "by_type": {"requirement": n, ...},
         "total_affected": n}   # excluding the node itself

    Default ``edge_types`` is the mapping subgraph (SATISFIES_PART +
    EVALUATED_NO_MAPPING), reproducing the REGULATORY_INTELLIGENCE.md
    section 9 traversal. Pass ``edge_types=None`` for the full graph.
    """
    if node_id not in node_index(graph):
        raise ValueError(f"unknown node: {node_id!r}")
    if max_depth is not None and max_depth < 0:
        raise ValueError("max_depth must be >= 0")
    depth = bfs(graph, [node_id], max_depth=max_depth,
                edge_types=edge_types, directed=directed)
    index = node_index(graph)
    by_hop = {}
    by_type = Counter()
    for nid, hop in sorted(depth.items()):
        if nid != node_id:
            by_type[index[nid]["type"]] += 1
        by_hop.setdefault(str(hop), {}).setdefault(index[nid]["type"], []).append(nid)
    for hop in by_hop:
        for ntype in by_hop[hop]:
            by_hop[hop][ntype] = sorted(by_hop[hop][ntype])
    return {
        "node": node_id,
        "max_depth": max_depth,
        "edge_types": list(edge_types) if edge_types is not None else None,
        "by_hop": by_hop,
        "by_type": dict(sorted(by_type.items())),
        "total_affected": len(depth) - 1,
    }


def propagate(graph, changed_node_ids, max_depth=None, edge_types=None,
              directed=False):
    """Change propagation: the re-check set for *changed_node_ids*.

    Returns ``{node_id: hop}`` (changed nodes at hop 0). Defaults to all
    edge types, undirected, unlimited depth: a conservative
    over-approximation — every node linked to a changed node, at any
    distance, may need re-checking. The hop is the shortest-path distance.
    """
    return bfs(graph, list(changed_node_ids), max_depth=max_depth,
               edge_types=edge_types, directed=directed)


# ------------------------------------------------------------------- cycles
def detect_cycles(graph, edge_types=None):
    """Find all directed cycles (as node-id lists), following edge direction.

    DFS enumeration with canonical rotation (each cycle rotated so its
    smallest node id comes first) and deduplication. The reported list is
    capped at 500 cycles to bound pathological inputs; the cap is reported
    in the return value. The built crosswalk graph is a DAG, so it returns
    no cycles; the function exists for synthetic checks and future data.

    The DFS is iterative (explicit stack), not recursive: a hostile
    graph with a path longer than the interpreter recursion limit used
    to crash this function with RecursionError (L-1, Pass 6 security
    review). The enumeration order and the returned cycle set are
    identical to the former recursive implementation.
    """
    adj = defaultdict(set)
    for edge in graph["edges"]:
        if edge_types is not None and edge["type"] not in edge_types:
            continue
        adj[edge["source"]].add(edge["target"])
    cycles = set()
    cap = 500

    for start in sorted(adj):
        # Explicit-stack DFS from *start*. Each frame is
        # (node, iterator over its sorted successors). Descending pushes
        # a frame; exhausting a frame pops it and removes the node from
        # the current path — exactly the recursive call/return discipline.
        path = [start]
        on_path = {start}
        stack = [(start, iter(sorted(adj.get(start, ()))))]
        while stack:
            if len(cycles) >= cap:
                break
            node, neighbours = stack[-1]
            descended = False
            for nxt in neighbours:
                if nxt == start and len(path) >= 1:
                    cyc = tuple(path)
                    # canonical rotation: smallest node id first
                    k = min(range(len(cyc)), key=lambda i: cyc[i])
                    cycles.add(cyc[k:] + cyc[:k])
                elif nxt not in on_path and nxt > start:
                    # only descend to nodes > start: each cycle is found
                    # once, from its smallest member
                    on_path.add(nxt)
                    path.append(nxt)
                    stack.append((nxt, iter(sorted(adj.get(nxt, ())))))
                    descended = True
                    break
            if not descended:
                stack.pop()
                if path and path[-1] == node:
                    path.pop()
                    on_path.discard(node)
        if len(cycles) >= cap:
            break
    return {"cycles": [list(c) for c in sorted(cycles)],
            "count": len(cycles), "capped": len(cycles) >= cap}


# ------------------------------------------------------------------ orphans
def find_orphans(graph):
    """Orphan detection.

    Returns ``{"orphans": [...], "by_design": [...],
    "unexpected_mapping_orphans": [...]}`` where:

    * ``orphans`` — nodes with no edges at all (degree 0). Any entry here
      is an error in the built graph.
    * ``by_design`` — requirements with no SATISFIES_PART /
      EVALUATED_NO_MAPPING edge that are in schema.BY_DESIGN_ORPHANS
      (the six intentionally unmapped California requirements). Flagged,
      never errors.
    * ``unexpected_mapping_orphans`` — requirements with no mapping edge
      that are NOT in the by-design set. Any entry here is an error.
    """
    adj = adjacency(graph)
    orphans = sorted(nid for nid, nbrs in adj.items() if not nbrs)
    mapping_types = {"SATISFIES_PART", "EVALUATED_NO_MAPPING"}
    mapped_reqs = set()
    for edge in graph["edges"]:
        if edge["type"] in mapping_types:
            mapped_reqs.add(edge["target"])
    index = node_index(graph)
    by_design = []
    unexpected = []
    for nid, node in sorted(index.items()):
        if node["type"] == "requirement" and nid not in mapped_reqs:
            if nid in schema.BY_DESIGN_ORPHANS:
                by_design.append(nid)
            else:
                unexpected.append(nid)
    return {"orphans": orphans, "by_design": by_design,
            "unexpected_mapping_orphans": unexpected}


# -------------------------------------------------------------- provenance
def lookup_provenance(graph, entity_id):
    """Provenance lookup for a node or edge id.

    Returns ``{"kind": "node"|"edge", "id": ..., "provenance": {...},
    "evidence": ...}`` (evidence only for edges), or None if unknown.
    """
    index = node_index(graph)
    if entity_id in index:
        node = index[entity_id]
        return {"kind": "node", "id": entity_id,
                "type": node["type"], "label": node.get("label"),
                "provenance": node.get("provenance")}
    for edge in graph["edges"]:
        if edge["id"] == entity_id:
            return {"kind": "edge", "id": entity_id, "type": edge["type"],
                    "source": edge["source"], "target": edge["target"],
                    "provenance": edge.get("provenance"),
                    "evidence": edge.get("evidence")}
    return None


def _load_contradiction_detector():
    """Load algorithms/contradiction.py read-only, by file path.

    Same reason as graph.build._load_contradiction_detector: importing
    it as ``algorithms.contradiction`` would execute the ``algorithms``
    package ``__init__``, which imports modules that themselves import
    ``graph``. The detector module is stdlib-only, so loading the
    single file is equivalent and side-effect free.
    """
    path = (Path(__file__).resolve().parent.parent / "algorithms"
            / "contradiction.py")
    if not path.is_file():
        raise RuntimeError(f"contradiction detector missing: {path}")
    spec = importlib.util.spec_from_file_location(
        "graph_contradiction_detector", path)
    module = importlib.util.module_from_spec(spec)
    try:
        spec.loader.exec_module(module)
    except Exception as exc:  # noqa: BLE001 - surface as a plain error
        raise RuntimeError(f"contradiction detector failed to load: {exc}")
    return module


def detect_conflicts(graph):
    """Conflict detection: re-run the Phase 1 Gap/Strength Contradiction
    Detector over the graph's assessment nodes.

    The detector is read-only (imported by file path, never modified)
    and runs over the mapping-row fields the assessment nodes carry
    (Gap, Rationale, Evidence_Examples, Match_Strength, Source_Type,
    Source_URL), so the check is reproducible from the graph alone —
    no CSV access. Returns::

        {"findings": [detector finding dicts, each plus "assessment"
                      (assessment node id) and "finding_node"
                      (finding node id)],
         "count": n, "by_kind": {kind: n}}

    Findings are REVIEW ITEMS, not errors and not legal conclusions:
    a finding never proves a mapping wrong. No CONFLICTS_WITH edge is
    minted here (or anywhere in the build): a lexical flag is not a
    confirmed conflict, and the schema reserves CONFLICTS_WITH for
    confirmed findings only.
    """
    detector = _load_contradiction_detector()
    rows = []
    for node in graph["nodes"]:
        if node["type"] != "assessment":
            continue
        rows.append({
            "Req_ID": node["requirement"],
            "Control_ID": node["control_id"],
            "Match_Strength": node["match_strength"],
            "Gap": node["gap"],
            "Rationale": node["rationale"],
            "Evidence_Examples": node["evidence_examples"],
            "Source_URL": node["source_url"],
            "Source_Type": node["source_type"],
        })
    findings = detector.detect_contradictions(rows)
    for finding in findings:
        finding["assessment"] = (
            "assess-" + hashlib.sha256(
                (finding["control_id"] + "|" + finding["req_id"]).encode(
                    "utf-8")).hexdigest()[:12])
        finding["finding_node"] = (
            "finding-" + hashlib.sha256(
                (finding["row_id"] + "|" + finding["kind"]).encode(
                    "utf-8")).hexdigest()[:12])
    by_kind = dict(sorted(Counter(f["kind"] for f in findings).items()))
    return {"findings": findings, "count": len(findings), "by_kind": by_kind}


# ------------------------------------------------------- dependency analysis
def dependency_analysis(graph, node_id, direction="upstream", max_depth=None):
    """Dependency analysis for *node_id* over the dependency edge types
    (``schema.DEPENDENCY_EDGE_TYPES``: DEPENDS_ON, DERIVED_FROM,
    ASSESSMENT_OF).

    ``direction="upstream"`` follows edges forward: what *node_id*
    depends on (its sources, its framework, the assessments that
    evaluate it, ...). ``direction="downstream"`` follows edges
    backward: what depends on *node_id*. Returns::

        {"node": ..., "direction": ..., "max_depth": ...,
         "edge_types": [...], "by_hop": {"0": {"type": [id]}, ...},
         "by_type": {type: n}, "total": n}   # excluding the node itself

    Raises ValueError on an unknown node or an unknown direction.
    """
    if direction not in ("upstream", "downstream"):
        raise ValueError(f"direction must be 'upstream' or 'downstream', "
                         f"got {direction!r}")
    index = node_index(graph)
    if node_id not in index:
        raise ValueError(f"unknown node: {node_id!r}")
    adj = defaultdict(set)
    for node in graph["nodes"]:
        adj[node["id"]]
    for edge in graph["edges"]:
        if edge["type"] not in schema.DEPENDENCY_EDGE_TYPES:
            continue
        if direction == "upstream":
            adj[edge["source"]].add(edge["target"])
        else:
            adj[edge["target"]].add(edge["source"])
    depth = {node_id: 0}
    queue = deque([node_id])
    while queue:
        node = queue.popleft()
        hop = depth[node]
        if max_depth is not None and hop >= max_depth:
            continue
        for nxt in sorted(adj.get(node, ())):
            if nxt not in depth:
                depth[nxt] = hop + 1
                queue.append(nxt)
    by_hop = {}
    by_type = Counter()
    for nid, hop in sorted(depth.items()):
        if nid != node_id:
            by_type[index[nid]["type"]] += 1
        by_hop.setdefault(str(hop), {}).setdefault(
            index[nid]["type"], []).append(nid)
    for hop in by_hop:
        for ntype in by_hop[hop]:
            by_hop[hop][ntype] = sorted(by_hop[hop][ntype])
    return {
        "node": node_id,
        "direction": direction,
        "max_depth": max_depth,
        "edge_types": list(schema.DEPENDENCY_EDGE_TYPES),
        "by_hop": by_hop,
        "by_type": dict(sorted(by_type.items())),
        "total": len(depth) - 1,
    }


def subrequirements(graph, requirement_id):
    """Subrequirements of a requirement: the NIST subcategory nodes it
    groups (via DERIVED_FROM edges), sorted by node id.

    The graph's subrequirement representation is the ``nist_subcategory``
    node type: a NIST requirement groups one or more AI RMF Core
    subcategories, and each is a node. For non-NIST requirements the
    list is empty (no finer split exists in the source data — no
    subrequirement nodes are invented). Raises ValueError on an unknown
    node id or a node that is not a requirement.
    """
    index = node_index(graph)
    node = index.get(requirement_id)
    if node is None:
        raise ValueError(f"unknown node: {requirement_id!r}")
    if node["type"] != "requirement":
        raise ValueError(f"node {requirement_id!r} is a {node['type']}, "
                         "not a requirement")
    out = []
    for edge in graph["edges"]:
        if (edge["type"] == "DERIVED_FROM" and edge["source"] == requirement_id
                and index[edge["target"]]["type"] == "nist_subcategory"):
            out.append(edge["target"])
    return sorted(out)


# --------------------------------------------------------- provenance chain
def provenance_chain(graph, node_id, max_depth=None):
    """Provenance chain: walk upstream from *node_id* over the
    provenance edge types (``schema.PROVENANCE_EDGE_TYPES``:
    DERIVED_FROM, DEPENDS_ON, SUPPORTS, ASSESSMENT_OF) to the sources
    the node's content rests on.

    Returns ``{"node": ..., "chain": [{"id", "type", "hop",
    "provenance"}, ...] sorted by (hop, id), "sources_reached": [...]}``
    where ``sources_reached`` is the sorted list of ``source`` node ids
    in the chain. Raises ValueError on an unknown node id.
    """
    index = node_index(graph)
    if node_id not in index:
        raise ValueError(f"unknown node: {node_id!r}")
    adj = defaultdict(set)
    for edge in graph["edges"]:
        if edge["type"] in schema.PROVENANCE_EDGE_TYPES:
            adj[edge["source"]].add(edge["target"])
    depth = {node_id: 0}
    queue = deque([node_id])
    while queue:
        node = queue.popleft()
        hop = depth[node]
        if max_depth is not None and hop >= max_depth:
            continue
        for nxt in sorted(adj.get(node, ())):
            if nxt not in depth:
                depth[nxt] = hop + 1
                queue.append(nxt)
    chain = [{"id": nid, "type": index[nid]["type"], "hop": hop,
              "provenance": index[nid].get("provenance")}
             for nid, hop in sorted(depth.items(), key=lambda kv: (kv[1], kv[0]))]
    sources = sorted(nid for nid, hop in depth.items()
                     if index[nid]["type"] == "source")
    return {"node": node_id, "chain": chain, "sources_reached": sources}


def provenance_summary(graph):
    """Provenance coverage: per-source_file node/edge counts, plus how
    many nodes/edges carry missing or incomplete provenance (0 in a
    valid built graph). Returns::

        {"nodes_by_source_file": {file: n}, "edges_by_source_file": {file: n},
         "nodes_missing_provenance": n, "edges_missing_provenance": n}
    """
    nodes_by_file = Counter()
    edges_by_file = Counter()
    nodes_missing = 0
    edges_missing = 0
    for node in graph["nodes"]:
        prov = node.get("provenance")
        if isinstance(prov, dict) and prov.get("source_file") and prov.get("ref"):
            nodes_by_file[prov["source_file"]] += 1
        else:
            nodes_missing += 1
    for edge in graph["edges"]:
        prov = edge.get("provenance")
        if isinstance(prov, dict) and prov.get("source_file") and prov.get("ref"):
            edges_by_file[prov["source_file"]] += 1
        else:
            edges_missing += 1
    return {
        "nodes_by_source_file": dict(sorted(nodes_by_file.items())),
        "edges_by_source_file": dict(sorted(edges_by_file.items())),
        "nodes_missing_provenance": nodes_missing,
        "edges_missing_provenance": edges_missing,
    }


# -------------------------------------------------------------- uncertainty
def uncertainty_summary(graph):
    """Uncertainty picture of the graph, from mapping-edge confidence
    and detector findings.

    Returns::

        {"mapping_edges_by_confidence": {"High": n, "Medium": n},
         "assessments_by_confidence": {"High": n, "Medium": n},
         "requirements_all_high": [...], "requirements_all_medium": [...],
         "requirements_mixed": [...], "requirements_unmapped": [...],
         "findings_by_kind": {kind: n}, "medium_share": float}

    Confidence is a diligence marker (High = source-reading diligence,
    not mapping correctness); see the root README. The requirement
    lists partition all 101 requirements: mapped ones by the confidence
    of their mapping edges, unmapped ones are the six by-design
    orphans. ``medium_share`` is the fraction of mapping edges at
    Medium confidence.
    """
    mapping_types = ("SATISFIES_PART", "EVALUATED_NO_MAPPING")
    edge_conf = Counter()
    req_conf = defaultdict(set)
    for edge in graph["edges"]:
        if edge["type"] in mapping_types:
            edge_conf[edge.get("confidence")] += 1
            req_conf[edge["target"]].add(edge.get("confidence"))
    assess_conf = Counter()
    for node in graph["nodes"]:
        if node["type"] == "assessment":
            assess_conf[node.get("confidence")] += 1
    index = node_index(graph)
    all_high, all_medium, mixed, unmapped = [], [], [], []
    for nid, node in sorted(index.items()):
        if node["type"] != "requirement":
            continue
        confs = req_conf.get(nid, set())
        if not confs:
            unmapped.append(nid)
        elif confs == {"High"}:
            all_high.append(nid)
        elif confs == {"Medium"}:
            all_medium.append(nid)
        else:
            mixed.append(nid)
    findings_by_kind = Counter()
    for node in graph["nodes"]:
        if node["type"] == "finding":
            findings_by_kind[node["kind"]] += 1
    total = sum(edge_conf.values())
    return {
        "mapping_edges_by_confidence": dict(sorted(edge_conf.items())),
        "assessments_by_confidence": dict(sorted(assess_conf.items())),
        "requirements_all_high": all_high,
        "requirements_all_medium": all_medium,
        "requirements_mixed": mixed,
        "requirements_unmapped": unmapped,
        "findings_by_kind": dict(sorted(findings_by_kind.items())),
        "medium_share": (edge_conf.get("Medium", 0) / total) if total else 0.0,
    }


def impact_with_uncertainty(graph, node_id, max_depth=2,
                            edge_types=schema.DEFAULT_IMPACT_EDGE_TYPES,
                            directed=False):
    """``impact()`` plus an uncertainty annotation.

    Returns the impact() dict with an added ``"uncertainty"`` key::

        {"hop1_medium": [iso_item ids whose mapping edge to the node is
                          Medium confidence],
         "hop1_high": [...],
         "hop2_requirements_all_medium": [hop-2 requirements whose
             mapping edges are all Medium],
         "hop2_requirements_any_medium": [hop-2 requirements with at
             least one Medium mapping edge]}

    Hop-1 lists are empty when the node has no mapping edges (e.g. a
    by-design unmapped requirement). Confidence here is the mapping
    edge's confidence, i.e. the diligence marker on the verdict — not
    a re-rating of correctness.
    """
    rep = impact(graph, node_id, max_depth=max_depth, edge_types=edge_types,
                 directed=directed)
    mapping_types = ("SATISFIES_PART", "EVALUATED_NO_MAPPING")
    edge_conf = {}
    req_confs = defaultdict(set)
    for edge in graph["edges"]:
        if edge["type"] in mapping_types:
            edge_conf[(edge["source"], edge["target"])] = edge.get("confidence")
            req_confs[edge["target"]].add(edge.get("confidence"))
    hop1 = rep.get("by_hop", {}).get("1", {}).get("iso_item", [])
    hop1_medium = sorted(i for i in hop1
                         if edge_conf.get((i, node_id)) == "Medium")
    hop1_high = sorted(i for i in hop1
                       if edge_conf.get((i, node_id)) == "High")
    hop2 = rep.get("by_hop", {}).get("2", {}).get("requirement", [])
    hop2_all_medium = sorted(r for r in hop2
                             if req_confs.get(r) == {"Medium"})
    hop2_any_medium = sorted(r for r in hop2
                             if "Medium" in req_confs.get(r, set()))
    rep["uncertainty"] = {
        "hop1_medium": hop1_medium,
        "hop1_high": hop1_high,
        "hop2_requirements_all_medium": hop2_all_medium,
        "hop2_requirements_any_medium": hop2_any_medium,
    }
    return rep


# --------------------------------------------------------- integrity check
def check_integrity(graph):
    """Full graph integrity check (schema v2).

    Runs every structural check the build runs, plus the v2
    cross-checks, and returns a structured report (never raises on a
    bad graph — the report IS the result)::

        {"ok": bool, "schema_version": "2",
         "checks": {
           "validation_errors": [...],
           "cycles": {"count": n, "capped": bool},
           "orphans": {...}, "provenance": {...},
           "counts": {"nodes": n, "edges": n, "nodes_ok": bool,
                      "edges_ok": bool, "nodes_by_type_ok": bool,
                      "edges_by_type_ok": bool},
           "assessments": {"count": n, "expected": n,
                           "each_has_two_assessment_of": bool,
                           "mapping_edge_match": bool},
           "findings": {"count": n, "expected": n,
                        "detector_recomputed": n | None,
                        "detector_match": bool | None,
                        "detector_error": str | None,
                        "each_has_one_has_finding": bool},
           "change_events": {"count": n, "expected": n,
                            "all_have_trigger_date": bool,
                            "affects_edges": n, "affects_expected": n},
           "responsible_parties": {"count": n, "expected": n,
                                   "requirements_covered": n,
                                   "each_requirement_has_one_applies_to": bool}}}

    ``ok`` is True only when every check passes. A graph that fails
    ``validate()`` still gets the remaining checks run (each reports
    what it found), so one defect does not hide the others.
    """
    index = node_index(graph)
    checks = {}

    errors = validate(graph)
    checks["validation_errors"] = errors
    cycles = detect_cycles(graph)
    checks["cycles"] = {"count": cycles["count"], "capped": cycles["capped"]}
    checks["orphans"] = find_orphans(graph)
    checks["provenance"] = provenance_summary(graph)

    counts = graph.get("meta", {}).get("counts", {})
    exp2 = schema.EXPECTED_V2
    # Recompute counts from the graph itself (meta could be stale).
    real_nodes = Counter(n["type"] for n in graph["nodes"])
    real_edges = Counter(e["type"] for e in graph["edges"])
    checks["counts"] = {
        "nodes": len(graph["nodes"]),
        "edges": len(graph["edges"]),
        "nodes_ok": len(graph["nodes"]) == exp2["nodes_total"],
        "edges_ok": len(graph["edges"]) == exp2["edges_total"],
        "nodes_by_type_ok": all(
            real_nodes.get(t, 0) == want
            for t, want in (("assessment", exp2["assessments"]),
                            ("responsible_party",
                             exp2["responsible_parties"]),
                            ("change_event", exp2["change_events"]),
                            ("finding", exp2["findings"]))),
        "edges_by_type_ok": all(
            real_edges.get(t, 0) == want
            for t, want in exp2["edges_by_type_v2"].items()),
    }

    assess_of = Counter()
    applies_to = Counter()
    has_finding_in = Counter()
    mapping_edges = 0
    for edge in graph["edges"]:
        if edge["type"] == "ASSESSMENT_OF":
            assess_of[edge["source"]] += 1
        elif edge["type"] == "APPLIES_TO":
            applies_to[edge["source"]] += 1
        elif edge["type"] == "HAS_FINDING":
            has_finding_in[edge["target"]] += 1
        elif edge["type"] in ("SATISFIES_PART", "EVALUATED_NO_MAPPING"):
            mapping_edges += 1
    assessments = [n for n in graph["nodes"] if n["type"] == "assessment"]
    checks["assessments"] = {
        "count": len(assessments),
        "expected": exp2["assessments"],
        "each_has_two_assessment_of": all(
            assess_of.get(n["id"], 0) == 2 for n in assessments),
        "mapping_edge_match": mapping_edges == len(assessments),
    }

    findings = [n for n in graph["nodes"] if n["type"] == "finding"]
    try:
        recomputed = detect_conflicts(graph)["count"]
        detector_match = recomputed == len(findings)
        detector_error = None
    except (RuntimeError, ValueError) as exc:
        recomputed = None
        detector_match = None
        detector_error = str(exc)
    checks["findings"] = {
        "count": len(findings),
        "expected": exp2["findings"],
        "detector_recomputed": recomputed,
        "detector_match": detector_match,
        "detector_error": detector_error,
        "each_has_one_has_finding": all(
            has_finding_in.get(n["id"], 0) == 1 for n in findings),
    }

    change_events = [n for n in graph["nodes"] if n["type"] == "change_event"]
    affects = sum(1 for e in graph["edges"] if e["type"] == "AFFECTS")
    checks["change_events"] = {
        "count": len(change_events),
        "expected": exp2["change_events"],
        "all_have_trigger_date": all(
            n.get("trigger_date") for n in change_events),
        "affects_edges": affects,
        "affects_expected": exp2["edges_by_type_v2"]["AFFECTS"],
    }

    parties = [n for n in graph["nodes"] if n["type"] == "responsible_party"]
    requirements = [n for n in graph["nodes"] if n["type"] == "requirement"]
    checks["responsible_parties"] = {
        "count": len(parties),
        "expected": exp2["responsible_parties"],
        "requirements_covered": len(applies_to),
        "each_requirement_has_one_applies_to": all(
            applies_to.get(n["id"], 0) == 1 for n in requirements),
    }

    ok = (
        not errors
        and cycles["count"] == 0
        and not checks["orphans"]["orphans"]
        and not checks["orphans"]["unexpected_mapping_orphans"]
        and checks["provenance"]["nodes_missing_provenance"] == 0
        and checks["provenance"]["edges_missing_provenance"] == 0
        and checks["counts"]["nodes_ok"]
        and checks["counts"]["edges_ok"]
        and checks["counts"]["nodes_by_type_ok"]
        and checks["counts"]["edges_by_type_ok"]
        and checks["assessments"]["count"] == exp2["assessments"]
        and checks["assessments"]["each_has_two_assessment_of"]
        and checks["assessments"]["mapping_edge_match"]
        and checks["findings"]["count"] == exp2["findings"]
        and checks["findings"]["detector_match"] is True
        and checks["findings"]["each_has_one_has_finding"]
        and checks["change_events"]["count"] == exp2["change_events"]
        and checks["change_events"]["all_have_trigger_date"]
        and checks["change_events"]["affects_edges"]
        == exp2["edges_by_type_v2"]["AFFECTS"]
        and checks["responsible_parties"]["count"]
        == exp2["responsible_parties"]
        and checks["responsible_parties"]["each_requirement_has_one_applies_to"]
    )
    return {"ok": ok, "schema_version": schema.SCHEMA_VERSION,
            "checks": checks}


# --------------------------------------------------------------------- CLI
def _default_graph_path():
    pkg = Path(__file__).resolve().parent.parent
    return pkg / "graph" / "graph.json"


def main(argv=None):
    parser = argparse.ArgumentParser(
        description="Query the Sindria Nexus crosswalk knowledge graph.")
    parser.add_argument("--graph", default=str(_default_graph_path()),
                        help="graph file (.json or .graphml)")
    parser.add_argument("--impact", metavar="NODE_ID",
                        help="print the impact report for NODE_ID")
    parser.add_argument("--max-depth", type=int, default=2,
                        help="max hops for --impact (default 2)")
    parser.add_argument("--all-edges", action="store_true",
                        help="--impact over all edge types, not just mappings")
    parser.add_argument("--propagate", metavar="NODE_IDS",
                        help="comma-separated changed node ids; print re-check set")
    parser.add_argument("--validate", action="store_true",
                        help="validate the graph and report errors")
    parser.add_argument("--cycles", action="store_true",
                        help="detect circular dependencies")
    parser.add_argument("--orphans", action="store_true",
                        help="detect orphan nodes")
    parser.add_argument("--provenance", metavar="ENTITY_ID",
                        help="look up provenance for a node or edge id")
    parser.add_argument("--integrity", action="store_true",
                        help="run the full schema-v2 integrity check")
    parser.add_argument("--conflicts", action="store_true",
                        help="re-run the contradiction detector over assessments")
    parser.add_argument("--dependencies", metavar="NODE_ID",
                        help="dependency analysis for NODE_ID")
    parser.add_argument("--direction", choices=("upstream", "downstream"),
                        default="upstream",
                        help="direction for --dependencies (default upstream)")
    parser.add_argument("--uncertainty", action="store_true",
                        help="print the uncertainty summary")
    parser.add_argument("--impact-uncertainty", metavar="NODE_ID",
                        help="impact report with uncertainty annotation")
    parser.add_argument("--provenance-chain", metavar="NODE_ID",
                        help="walk upstream provenance links from NODE_ID")
    parser.add_argument("--subrequirements", metavar="NODE_ID",
                        help="list the NIST subcategories a requirement groups")
    parser.add_argument("--json", action="store_true",
                        help="print machine-readable JSON instead of text")
    args = parser.parse_args(argv)

    try:
        graph = load_graph(args.graph)
    except (OSError, ValueError) as exc:
        print(f"error: cannot load graph: {exc}", file=sys.stderr)
        return 2

    result = {}
    if args.impact:
        try:
            result["impact"] = impact(
                graph, args.impact, max_depth=args.max_depth,
                edge_types=None if args.all_edges else schema.DEFAULT_IMPACT_EDGE_TYPES)
        except ValueError as exc:
            print(f"error: {exc}", file=sys.stderr)
            return 2
    if args.propagate:
        try:
            result["propagate"] = propagate(
                graph, [s.strip() for s in args.propagate.split(",") if s.strip()])
        except ValueError as exc:
            print(f"error: {exc}", file=sys.stderr)
            return 2
    if args.validate:
        result["validation_errors"] = validate(graph)
    if args.cycles:
        result["cycles"] = detect_cycles(graph)
    if args.orphans:
        result["orphans"] = find_orphans(graph)
    if args.provenance:
        result["provenance"] = lookup_provenance(graph, args.provenance)
    if args.integrity:
        result["integrity"] = check_integrity(graph)
    if args.conflicts:
        try:
            result["conflicts"] = detect_conflicts(graph)
        except RuntimeError as exc:
            print(f"error: {exc}", file=sys.stderr)
            return 2
    if args.uncertainty:
        result["uncertainty"] = uncertainty_summary(graph)
    if args.dependencies:
        try:
            # Dependencies default to unlimited depth; --max-depth applies
            # to --impact / --impact-uncertainty only.
            result["dependencies"] = dependency_analysis(
                graph, args.dependencies, direction=args.direction)
        except ValueError as exc:
            print(f"error: {exc}", file=sys.stderr)
            return 2
    if args.impact_uncertainty:
        try:
            result["impact_with_uncertainty"] = impact_with_uncertainty(
                graph, args.impact_uncertainty, max_depth=args.max_depth,
                edge_types=None if args.all_edges else schema.DEFAULT_IMPACT_EDGE_TYPES)
        except ValueError as exc:
            print(f"error: {exc}", file=sys.stderr)
            return 2
    if args.provenance_chain:
        try:
            result["provenance_chain"] = provenance_chain(
                graph, args.provenance_chain)
        except ValueError as exc:
            print(f"error: {exc}", file=sys.stderr)
            return 2
    if args.subrequirements:
        try:
            result["subrequirements"] = subrequirements(
                graph, args.subrequirements)
        except ValueError as exc:
            print(f"error: {exc}", file=sys.stderr)
            return 2
    if not result:
        parser.print_help()
        return 2

    if args.json:
        print(json.dumps(result, indent=2, sort_keys=True, ensure_ascii=False))
        return 0

    if "impact" in result:
        rep = result["impact"]
        print(f"Impact report for {rep['node']} "
              f"(max_depth={rep['max_depth']}, "
              f"edge_types={rep['edge_types'] or 'all'})")
        for hop in sorted(rep["by_hop"], key=int):
            print(f"  hop {hop}:")
            for ntype in sorted(rep["by_hop"][hop]):
                ids = rep["by_hop"][hop][ntype]
                print(f"    {ntype} ({len(ids)}): {', '.join(ids)}")
        print(f"  by type: {rep['by_type']}")
        print(f"  total affected (excluding self): {rep['total_affected']}")
    if "propagate" in result:
        prop = result["propagate"]
        print(f"Propagation re-check set ({len(prop)} nodes):")
        for nid in sorted(prop, key=lambda n: (prop[n], n)):
            print(f"  hop {prop[nid]}: {nid}")
    if "validation_errors" in result:
        errs = result["validation_errors"]
        print(f"Validation: {'OK (0 errors)' if not errs else f'{len(errs)} error(s)'}")
        for err in errs:
            print(f"  - {err}")
    if "cycles" in result:
        cyc = result["cycles"]
        print(f"Cycles: {cyc['count']}" + (" (capped)" if cyc["capped"] else ""))
        for c in cyc["cycles"]:
            print("  - " + " -> ".join(c) + f" -> {c[0]}")
    if "orphans" in result:
        orph = result["orphans"]
        print(f"Orphans (degree 0): {orph['orphans'] or 'none'}")
        print(f"By-design mapping orphans: {orph['by_design']}")
        print(f"Unexpected mapping orphans: {orph['unexpected_mapping_orphans'] or 'none'}")
    if "provenance" in result:
        print(json.dumps(result["provenance"], indent=2, sort_keys=True))
    if "integrity" in result:
        integ = result["integrity"]
        print(f"Integrity: {'OK' if integ['ok'] else 'FAIL'} "
              f"(schema v{integ['schema_version']})")
        for name, check in integ["checks"].items():
            print(f"  {name}: {json.dumps(check, sort_keys=True)[:400]}")
    if "conflicts" in result:
        conf = result["conflicts"]
        print(f"Contradiction-detector findings: {conf['count']}")
        print(f"  by kind: {conf['by_kind']}")
        for f in conf["findings"]:
            print(f"  - {f['row_id']} [{f['kind']}] -> {f['finding_node']}")
    if "uncertainty" in result:
        unc = result["uncertainty"]
        print(f"Mapping edges by confidence: {unc['mapping_edges_by_confidence']}")
        print(f"Assessments by confidence: {unc['assessments_by_confidence']}")
        print(f"Requirements all-High: {len(unc['requirements_all_high'])}, "
              f"all-Medium: {len(unc['requirements_all_medium'])}, "
              f"mixed: {len(unc['requirements_mixed'])}, "
              f"unmapped: {len(unc['requirements_unmapped'])}")
        print(f"Findings by kind: {unc['findings_by_kind']}")
        print(f"Medium share of mapping edges: {unc['medium_share']:.3f}")
    if "dependencies" in result:
        dep = result["dependencies"]
        print(f"Dependency analysis for {dep['node']} ({dep['direction']})")
        for hop in sorted(dep["by_hop"], key=int):
            print(f"  hop {hop}:")
            for ntype in sorted(dep["by_hop"][hop]):
                ids = dep["by_hop"][hop][ntype]
                print(f"    {ntype} ({len(ids)}): {', '.join(ids)}")
        print(f"  by type: {dep['by_type']}")
        print(f"  total (excluding self): {dep['total']}")
    if "impact_with_uncertainty" in result:
        rep = result["impact_with_uncertainty"]
        unc = rep["uncertainty"]
        print(f"Impact report for {rep['node']} (max_depth={rep['max_depth']})")
        print(f"  total affected (excluding self): {rep['total_affected']}")
        print(f"  hop-1 Medium-confidence edges: {len(unc['hop1_medium'])} "
              f"{unc['hop1_medium']}")
        print(f"  hop-1 High-confidence edges: {len(unc['hop1_high'])}")
        print(f"  hop-2 requirements all-Medium: {len(unc['hop2_requirements_all_medium'])} "
              f"{unc['hop2_requirements_all_medium']}")
        print(f"  hop-2 requirements any-Medium: {len(unc['hop2_requirements_any_medium'])}")
    if "provenance_chain" in result:
        chain = result["provenance_chain"]
        print(f"Provenance chain for {chain['node']} ({len(chain['chain'])} nodes)")
        for entry in chain["chain"]:
            prov = entry["provenance"] or {}
            print(f"  hop {entry['hop']}: {entry['id']} ({entry['type']}) "
                  f"<- {prov.get('source_file', '?')}:{prov.get('ref', '?')}")
        print(f"  sources reached: {chain['sources_reached']}")
    if "subrequirements" in result:
        subs = result["subrequirements"]
        print(f"Subrequirements ({len(subs)}): {', '.join(subs) or 'none'}")
    return 0


if __name__ == "__main__":
    sys.exit(main())
