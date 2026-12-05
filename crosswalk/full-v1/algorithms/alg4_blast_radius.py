"""Algorithm 4 — Regulatory Change Blast Radius.

Problem
-------
A source, provision, effective date, or interpretation changes. What
exactly has to be re-checked? This module answers with a declared
node-counting convention (the Pass 5 audit's 62/34 blast-radius figures
were unreproducible precisely because no convention was stated), a
CONFIRMED vs POSSIBLE split, hop distances, and the downstream analytic
results that depend on the affected nodes.

Node-counting convention (stated in every output)
-------------------------------------------------
* A "node" is one node id in the knowledge graph (``graph/graph.json``
  shape). Counts count DISTINCT node ids; a node reached by several
  paths counts once.
* The changed node itself is hop 0 and is EXCLUDED from all affected
  counts. "Affected" = every other node in the reach set.
* Hop = shortest-path distance in the undirected full graph (all edge
  types) as returned by ``graph.propagate``. CONFIRMED impacts are hop
  1 (direct edges); POSSIBLE impacts are hop >= 2, always reported
  with their hop distance.
* Two traversals are reported separately and never mixed:
  (a) FULL-GRAPH propagate: all edge types, undirected, unlimited
  depth — the conservative re-check set. Its count is a node count.
  (b) MAPPING-SUBGRAPH impact: ``graph.impact`` with edge types
  SATISFIES_PART + EVALUATED_NO_MAPPING only, max_depth 2 — the
  tight blast radius. Its counts are reported per node type
  (requirements, ISO items) and per hop.
* Mapping edges are counted as EDGES only when the output says
  "mapping edges"; node counts never include edges. Evidence
  artifacts, obligations, frameworks, sources and dates are nodes
  and are counted in the full-graph node count.
* Downstream analytic results are listed by name when any node they
  consume is in the reach set; a downstream result is CONFIRMED
  affected only when the changed node itself is one of its direct
  inputs, otherwise POSSIBLE.

Mathematical formulation
------------------------
Blast radius = the reachable set from the changed node(s) by BFS over
the graph (Bohner & Arnold change-impact analysis; blast radius as
transitive closure / reachable set). ``graph.propagate`` performs the
BFS; this module classifies and reports its output. Complexity is
O(V + E) for the BFS plus O(V) classification.

Change kinds
------------
* ``source`` — a source document changed (node: a ``source`` or
  ``source_version`` node).
* ``provision`` — a requirement's text changed (node: a ``requirement``
  node).
* ``effective_date`` — a date moved (node: an ``effective_date`` node).
* ``interpretation`` — how a duty is read changed (node: a
  ``requirement`` node; its paired ``obligation`` node
  ``obl-<Req_ID>`` is added as a co-changed node, because the
  interpretation lives on the duty, and the obligation node is where
  the duty content sits).

Any node id may be passed with any kind, but the kind must be one of
the four; the module reports the node's actual type so a mismatch
(e.g. kind ``source`` on a requirement node) is visible, not hidden.

Inputs: changed node id + change kind; the built graph dict.
Outputs: CONFIRMED (hop 1) and POSSIBLE (hop >= 2, with hop distance)
impacts by node type; the mapping-subgraph impact; affected mapping
edges; affected evidence artifacts, policies (obligation nodes),
frameworks; and the downstream RI analytic results affected, named.

Explicit assumptions
--------------------
* Reachability is an upper bound on what a reviewer must consider, not
  a claim that every reached node actually changes. A shared framework
  node links almost everything at some hop, so the full-graph set is
  deliberately broad.
* The mapping-subgraph impact (depth 2) is the tight, actionable
  radius; the full-graph propagate set is the conservative re-check
  set. Both are reported; neither is presented as "the" blast radius.
* Downstream-dependency mapping (which RI output consumes which node
  types) is hand-encoded from REGULATORY_INTELLIGENCE.md §§1-10. It
  is a documentation of the scripts' inputs, not a computed fact.

Known limitations
-----------------
* No canonical source registry exists: several Source_URLs point at
  the same document, so a "source" change may under- or over-reach
  (REGULATORY_INTELLIGENCE.md, Blast-Radius, designed).
* ``Effective_Date`` means different things per framework; a date
  change's legal meaning depends on the framework, which this module
  states but cannot resolve.
* The graph has no SUPERSEDES edges (no supersession recorded), so a
  change that replaces a provision cannot be traced as a supersession
  chain — it appears as a changed node only.
* Hop distance is structural (shortest path), not a measure of how
  likely or how large the downstream effect is.

Complexity analysis
-------------------
``graph.propagate`` BFS: O(V + E). Classification and per-type
breakdowns: O(V). ``graph.impact`` (depth 2, mapping edges): O(V + E)
in the worst case, O(degree^2) in practice. Overall O(V + E).

Honesty classification: (c) adaptation of an established algorithm.
Software-engineering change-impact analysis (Bohner & Arnold) and
blast radius as a reachable set, ported to the requirement-control
graph (research notes §1, algorithm 4). The contribution here is the
declared counting convention and the CONFIRMED/POSSIBLE split, which
is exactly what the audit's figures lacked.
"""

from collections import Counter, defaultdict

from graph import impact as graph_impact
from graph import propagate as graph_propagate

from . import common

ALGORITHM_ID = "4"
ALGORITHM_SLUG = "blast-radius"
ALGORITHM_NAME = "Regulatory Change Blast Radius"
CLASSIFICATION = ("(c) adaptation of an established algorithm — "
                  "change-impact analysis (Bohner & Arnold); blast "
                  "radius as the reachable set over the dependency graph")

CHANGE_KINDS = ("source", "provision", "effective_date", "interpretation")

NODE_COUNTING_CONVENTION = (
    "NODE-COUNTING CONVENTION (read before quoting any number below): "
    "a 'node' is one node id in the knowledge graph; counts count DISTINCT "
    "node ids, each reached node counted once however many paths reach it. "
    "The changed node itself is hop 0 and is EXCLUDED from all affected "
    "counts. Hop = shortest-path distance in the undirected full graph "
    "(all edge types) via graph.propagate. CONFIRMED = hop 1 (direct "
    "edges). POSSIBLE = hop >= 2, always with the hop distance stated. "
    "Two traversals are reported separately and never mixed: (a) FULL-GRAPH "
    "propagate (all edge types, undirected, unlimited depth) — the "
    "conservative re-check set, counted in nodes; (b) MAPPING-SUBGRAPH "
    "impact (graph.impact, SATISFIES_PART + EVALUATED_NO_MAPPING only, "
    "max_depth 2) — the tight radius, counted per node type and hop. "
    "Mapping edges are counted as edges only where the output says "
    "'mapping edges'; node counts never include edges."
)

# Downstream analytic results (REGULATORY_INTELLIGENCE.md §§1-10) keyed
# by the graph node types / edge kinds they consume. A result is listed
# as affected when any node of a consumed type is in the reach set.
DOWNSTREAM_DEPENDENCIES = {
    "Control Leverage (greedy marginal set cover)": {
        "node_types": {"requirement", "iso_item"},
        "edge_types": {"SATISFIES_PART"},
        "basis": "RI §1: Partial mappings per control",
    },
    "Regulatory Convergence Index (Jaccard)": {
        "node_types": {"requirement", "iso_item"},
        "edge_types": {"SATISFIES_PART", "EVALUATED_NO_MAPPING"},
        "basis": "RI §2: ISO-item sets per framework, all mappings",
    },
    "Compliance Compression Ratio": {
        "node_types": {"requirement", "iso_item"},
        "edge_types": {"SATISFIES_PART"},
        "basis": "RI §3: Partial-covered requirements per control",
    },
    "Evidence Burden Index": {
        "node_types": {"requirement", "iso_item", "evidence_artifact"},
        "edge_types": {"SATISFIES_PART"},
        "basis": "RI §4: Partial mappings + Evidence_Examples volume",
    },
    "Exposure Momentum": {
        "node_types": {"requirement", "effective_date"},
        "edge_types": {"APPLIES_FROM"},
        "basis": "RI §5: Effective_Date buckets",
    },
    "Evidence Decay": {
        "node_types": {"requirement", "source", "source_version"},
        "edge_types": {"SUPPORTS", "DEPENDS_ON"},
        "basis": "RI §6: Snapshot_Date / Last_Reviewed per framework",
    },
    "Source Authority Score": {
        "node_types": {"requirement", "source"},
        "edge_types": {"SATISFIES_PART", "EVALUATED_NO_MAPPING"},
        "basis": "RI §7: Source_Type per mapping (weakest link)",
    },
    "Early-Warning list (REWS)": {
        "node_types": {"requirement", "enforcement_event", "effective_date"},
        "edge_types": {"REQUIRES_REVIEW", "AFFECTED_BY"},
        "basis": "RI §8: watch items, triggers, blast radii",
    },
    "Change-Impact Propagation (impact)": {
        "node_types": {"requirement", "iso_item"},
        "edge_types": {"SATISFIES_PART", "EVALUATED_NO_MAPPING"},
        "basis": "RI §9: requirement -> controls -> requirements",
    },
    "Dependency Concentration": {
        "node_types": {"requirement", "iso_item"},
        "edge_types": {"SATISFIES_PART", "EVALUATED_NO_MAPPING"},
        "basis": "RI §10: Partial counts per control; fan-out per requirement",
    },
    "Link-liveness monitoring (check_links.py)": {
        "node_types": {"source"},
        "edge_types": set(),
        "basis": "Pass 5 check_links.py: load-bearing Source_URLs",
    },
}

# How many ids to list inline per group before truncating (totals always shown).
_LIST_CAP = 25


def _capped(sorted_ids):
    return {"ids": sorted_ids[:_LIST_CAP],
            "total": len(sorted_ids),
            "truncated": len(sorted_ids) > _LIST_CAP}


def _by_type_and_hop(reached, index):
    """{node_type: {hop: [ids]}} for reached nodes (excluding hop 0)."""
    out = defaultdict(lambda: defaultdict(list))
    for nid, hop in reached.items():
        if hop == 0:
            continue
        out[index[nid]["type"]][hop].append(nid)
    return {t: {str(h): sorted(v) for h, v in sorted(hops.items())}
            for t, hops in sorted(out.items())}


def run(graph=None, pkg_root=None, node_id=None, change_kind=None):
    """Run Regulatory Change Blast Radius.

    ``node_id`` is required; ``change_kind`` must be one of
    ("source", "provision", "effective_date", "interpretation").
    Raises ValueError on an unknown node or an invalid change kind.
    """
    if node_id is None:
        raise ValueError("node_id is required (e.g. 'CA-SB53-22757-12', "
                         "'iso-9.1', 'source-<hash>', 'date-2027-01-01')")
    if change_kind not in CHANGE_KINDS:
        raise ValueError(f"change_kind must be one of {CHANGE_KINDS}, "
                         f"got {change_kind!r}")
    graph = graph if graph is not None else common.load_graph(pkg_root)
    index = common.node_index(graph)
    changed = common.require_node(graph, node_id)

    changed_ids = [node_id]
    co_changed_note = None
    if change_kind == "interpretation" and changed["type"] == "requirement":
        obl_id = f"obl-{node_id}"
        if obl_id in index:
            changed_ids.append(obl_id)
            co_changed_note = (
                f"Interpretation changes live on the duty, so the paired "
                f"obligation node {obl_id} is treated as co-changed "
                f"(hop 0).")
    if change_kind == "interpretation" and changed["type"] == "obligation":
        req_id = changed.get("requirement")
        if req_id and req_id in index:
            changed_ids.append(req_id)
            co_changed_note = (
                f"Interpretation changes live on the duty, so the paired "
                f"requirement node {req_id} is treated as co-changed "
                f"(hop 0).")

    reached = graph_propagate(graph, changed_ids)
    confirmed = sorted(n for n, h in reached.items() if h == 1)
    possible = {n: h for n, h in reached.items() if h >= 2}

    # Edge types connecting each confirmed node to a changed node.
    changed_set = set(changed_ids)
    confirmed_edges = defaultdict(set)
    for e in graph.get("edges", []):
        if e["source"] in changed_set and e["target"] in set(confirmed):
            confirmed_edges[e["target"]].add(e["type"])
        elif e["target"] in changed_set and e["source"] in set(confirmed):
            confirmed_edges[e["source"]].add(e["type"])

    # Mapping-subgraph impact (tight radius), when the changed node is a
    # requirement or an ISO item; otherwise not applicable.
    mapping_impact = None
    if changed["type"] in ("requirement", "iso_item"):
        try:
            mapping_impact = graph_impact(graph, node_id)
        except ValueError:
            mapping_impact = None

    # Affected mapping edges: any mapping edge touching a reached node.
    reached_set = set(reached) - set(changed_ids)
    affected_mapping_edges = [
        {"edge": e["id"], "control": e["source"], "requirement": e["target"],
         "strength": e.get("match_strength")}
        for e in common.mapping_edges(graph)
        if e["source"] in reached_set or e["target"] in reached_set
        or e["source"] in changed_set or e["target"] in changed_set
    ]
    # Direct (CONFIRMED) mapping edges: touch a changed node.
    confirmed_mapping_edges = [m for m in affected_mapping_edges
                               if m["control"] in changed_set
                               or m["requirement"] in changed_set]

    by_type = Counter(index[n]["type"] for n in reached_set)
    by_type_hop = _by_type_and_hop(reached, index)

    # Downstream analytic results.
    reached_types = {index[n]["type"] for n in reached_set}
    reached_edge_types = {e["type"] for e in graph.get("edges", [])
                          if e["source"] in reached_set
                          or e["target"] in reached_set}
    changed_types = {index[n]["type"] for n in changed_ids}
    downstream = []
    for name, spec in sorted(DOWNSTREAM_DEPENDENCIES.items()):
        types_hit = reached_types & spec["node_types"]
        edges_hit = reached_edge_types & spec["edge_types"]
        if not types_hit and not edges_hit:
            continue
        direct = bool(changed_types & spec["node_types"])
        downstream.append({
            "analytic": name,
            "status": "CONFIRMED" if direct else "POSSIBLE",
            "basis": spec["basis"],
            "via_node_types": sorted(types_hit),
            "via_edge_types": sorted(edges_hit),
            "note": ("CONFIRMED: the changed node itself is a direct "
                     "input to this analytic."
                     if direct else
                     "POSSIBLE: reached only via multi-hop nodes; "
                     "recompute and diff before quoting."),
        })

    return {
        "algorithm": ALGORITHM_SLUG,
        "name": ALGORITHM_NAME,
        "classification": CLASSIFICATION,
        "data": common.counts_summary(graph),
        "node_counting_convention": NODE_COUNTING_CONVENTION,
        "change": {
            "node_id": node_id,
            "node_type": changed["type"],
            "node_label": changed.get("label", ""),
            "change_kind": change_kind,
            "changed_nodes": changed_ids,
            "co_changed_note": co_changed_note,
            "kind_node_mismatch_note": (
                f"Change kind is {change_kind!r} but the node is a "
                f"{changed['type']!r} node — the traversal is by graph "
                f"structure, not by kind; interpret accordingly."
                if ((change_kind == "source"
                     and changed["type"] not in ("source", "source_version"))
                    or (change_kind == "provision"
                        and changed["type"] != "requirement")
                    or (change_kind == "effective_date"
                        and changed["type"] != "effective_date"))
                else None),
        },
        "full_graph_propagate": {
            "method": ("graph.propagate: BFS, all edge types, undirected, "
                       "unlimited depth"),
            "total_affected_nodes": len(reached_set),
            "confirmed_hop_1_nodes": len(confirmed),
            "possible_hop_2_plus_nodes": len(possible),
            "max_hop": max(reached.values()) if reached else 0,
            "affected_by_node_type": dict(sorted(by_type.items())),
            "affected_by_type_and_hop": by_type_hop,
        },
        "confirmed_impacts": {
            "count": len(confirmed),
            "nodes": [{"node": n, "type": index[n]["type"],
                       "via_edge_types": sorted(confirmed_edges.get(n, ()))}
                      for n in confirmed],
            "mapping_edges_touching_changed_node": {
                "count": len(confirmed_mapping_edges),
                "edges": confirmed_mapping_edges[:_LIST_CAP],
            },
            "note": "CONFIRMED = direct graph neighbours (hop 1).",
        },
        "possible_impacts": {
            "count": len(possible),
            "hop_distribution": dict(sorted(
                Counter(possible.values()).items())),
            "by_type": {t: _capped([n for n, h in sorted(possible.items())
                                    if index[n]["type"] == t])
                        for t in sorted({index[n]["type"]
                                         for n in possible})},
            "note": ("POSSIBLE = multi-hop reach (hop >= 2). Each node is "
                     "listed with its hop distance; a node may need "
                     "re-checking, it has not necessarily changed."),
        },
        "mapping_subgraph_impact": mapping_impact,
        "affected_mapping_edges": {
            "count": len(affected_mapping_edges),
            "note": ("Mapping edges touching any reached node (changed, "
                     "CONFIRMED or POSSIBLE). This is an edge count, not "
                     "a node count — see the convention above."),
            "edges": affected_mapping_edges[:_LIST_CAP],
            "truncated": len(affected_mapping_edges) > _LIST_CAP,
        },
        "affected_frameworks": sorted(
            ({index[n].get("framework") for n in reached_set
              if index[n].get("framework")}
             | {fw for n in reached_set
                for fw in (index[n].get("frameworks") or [])})),
        "downstream_analytic_results_affected": downstream,
    }
