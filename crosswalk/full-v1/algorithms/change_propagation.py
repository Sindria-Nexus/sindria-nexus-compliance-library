"""Algorithm B — Change Propagation Engine (Pass 7).

Problem
-------
A requirement, source, provision, date or interpretation changes.
Which controls, mappings, assessments, policies and governance
processes does that change reach — and which does it provably not
reach? Algorithm 4 (blast radius) answers a different question: it
counts a conservative re-check set (CONFIRMED hop 1 / POSSIBLE hop
>= 2) over the full graph. It does not classify individual items,
does not distinguish load-bearing edges from administrative ones,
does not say when an item is NOT affected, does not grade the
confidence of each prediction, and says nothing about assessments,
policies or governance processes as categories. This engine does
all of that, for a defined candidate set, one item at a time.

Mathematical / computational foundation
----------------------------------------
Two breadth-first searches over the knowledge graph (Bohner &
Arnold change-impact analysis, as in algorithm 4):

* full-graph BFS over ALL edge types (undirected) — the outer
  reach set, hop = shortest-path distance;
* load-bearing BFS restricted to LOAD_BEARING_EDGE_TYPES —
  edges that carry a compliance dependency (a mapping, a source
  support, a supersession, a conflict, an evidence link, a date
  application). The load-bearing hop is the shortest path that
  uses only such edges.

Each candidate item is then classified by the pair
(full hop, load-bearing hop):

* ``direct`` — load-bearing hop 1: the item is one
  load-bearing edge from a changed node.
* ``indirect`` — load-bearing hop >= 2: reachable only through
  load-bearing edges, at a distance.
* ``potential`` — reached in the full graph but NOT by any
  load-bearing path: the only routes run through administrative
  edges (DERIVED_FROM, REQUIRES_REVIEW, AFFECTED_BY), e.g. via a
  shared framework node. Something *could* be affected through
  the shared structure; nothing in the dependency graph says so.
* ``no-demonstrated-impact`` — the item is in the graph but is
  not reached at all, by any edge type. No propagation path
  exists in the data as built.
* ``unknown`` — the item is not in the graph at all, or it is a
  requirement / ISO item with NO mapping rows (no provenance to
  judge from). Unknown takes precedence over any reachability
  class: without provenance the propagation cannot be graded.

Confidence basis (descriptive bands, NOT probabilities — the
package emits no probabilities anywhere): each classified item
carries a confidence band derived from the provenance of the
mapping rows that touch it (Source_Type authority rank from
``algorithms/common.py`` SOURCE_AUTHORITY_RANK, and the
Confidence field):

* ``ROBUST`` — every touching mapping row is an "Official text
  read" (rank <= 2) with Confidence High.
* ``FRAGILE`` — any touching row is a secondary / mirror source
  (rank >= 5) or has Confidence Low / empty.
* ``MIXED`` — anything in between.
* ``UNKNOWN`` — no mapping rows touch the item, or the item is
  not in the graph.

Category rollups map classified items to what a compliance team
actually re-checks: controls (iso_item nodes), mappings (mapping
edges touching an affected requirement or control), assessments
(requirement nodes — the assessment must be re-run — plus
evidence_artifact nodes), policies (obligation nodes), governance
processes (framework, source, source_version and
enforcement_event nodes).

What existing approaches fail to accomplish
--------------------------------------------
Algorithm 4 counts reach sets; it cannot say "this control is
NOT affected" (its sets are upper bounds), cannot grade a single
item, and treats a DERIVED_FROM hop through a framework node the
same as a SATISFIES_PART hop. Dependency tools in software
engineering (the Bohner & Arnold lineage) classify impact by
edge type and distance, but they assume a complete dependency
graph and a single code base; here the graph is partial (no
SUPERSEDES edges exist, no canonical source registry) and the
"unknown" class is therefore load-bearing, not decorative.

Novel contribution and literature comparison
---------------------------------------------
Classification: (c) adaptation of an established algorithm.
Change-impact analysis by BFS reachability is established
(Bohner & Arnold); the contribution here is the five-class
per-item classifier with the load-bearing / administrative edge
split, the no-demonstrated-impact and unknown classes, the
provenance-graded confidence basis, and the category rollups —
all applied to a regulatory requirement/control graph. The
edge-type weighting is original implementation work on this
graph's schema, not a new graph algorithm. It is NOT claimed as
novel research.

Every output carries the marker
``PREDICTION, NOT A LEGAL CONCLUSION``: these are predictions
about what a change *may* reach, graded by graph structure and
by the provenance of the rows as written. They are not legal
conclusions, not findings of non-compliance, and not a
substitute for attorney review. A "no-demonstrated-impact"
verdict means no propagation path exists in the graph as built
— it does not prove the item is unaffected in law.

Inputs
------
Changed node id + change kind (``source`` / ``provision`` /
``effective_date`` / ``interpretation``, as in algorithm 4);
the built graph dict (or a package root); an optional candidate
item list (node ids); optional mapping rows (for the confidence
basis — otherwise loaded from the package CSVs).

Outputs
-------
One classified item per candidate, each with hop distances,
confidence band + basis, reasoning, and the prediction marker;
counts by class and by category; the method and its limits
stated in the output itself.

Assumptions and limits
-----------------------
* Reachability is an upper bound on what a reviewer must
  consider, not a claim that every reached item actually
  changes (inherited from algorithm 4).
* The load-bearing / administrative edge split is a judgement
  about this schema: DERIVED_FROM edges are bookkeeping (a
  requirement record derived from its obligation / framework),
  REQUIRES_REVIEW / AFFECTED_BY edges point at open triage
  items, not at dependencies. If the schema's edge meanings
  change, the split must be re-derived.
* "No-demonstrated-impact" is a statement about the graph as
  built. The graph has no SUPERSEDES edges and no canonical
  source registry, so a change that replaces a provision, or a
  source change that aliases to another URL, can under-reach.
* Confidence bands describe the provenance of the rows as
  written (Source_Type, Confidence field), not the correctness
  of the underlying legal reading. A ROBUST band on a wrong
  mapping is still wrong.
* The candidate set defaults to every node except jurisdiction
  nodes; on the real graph that is ~1,100 items, so inline
  lists are capped (totals always shown).
* Deterministic, standard library only, no network.

Complexity: two BFS passes O(V + E), plus O(C) classification
over C candidates and O(R) provenance lookup over R mapping
rows. Overall O(V + E + R).
"""

from collections import Counter, defaultdict

from graph import propagate as graph_propagate

from . import common

ALGORITHM_ID = "B"
ALGORITHM_SLUG = "change-propagation"
ALGORITHM_NAME = "Change Propagation Engine"
CLASSIFICATION = ("(c) adaptation of an established algorithm — "
                  "change-impact analysis (Bohner & Arnold) by BFS "
                  "reachability, with a per-item five-class classifier "
                  "over a load-bearing / administrative edge split")

CHANGE_KINDS = ("source", "provision", "effective_date", "interpretation")

# Edges that carry a compliance dependency: a change propagates
# along these because the target's content depends on the source's.
LOAD_BEARING_EDGE_TYPES = frozenset({
    "SATISFIES_PART", "EVALUATED_NO_MAPPING", "SUPPORTS",
    "DEPENDS_ON", "APPLIES_FROM", "EVIDENCED_BY",
    "SUPERSEDES", "CONFLICTS_WITH",
})
# Edges that are bookkeeping / triage structure, not dependencies.
# Reaching an item only through these is "potential", never
# "direct" or "indirect".
ADMINISTRATIVE_EDGE_TYPES = frozenset({
    "DERIVED_FROM", "REQUIRES_REVIEW", "AFFECTED_BY",
})

# Carried on every classified item and on the report itself.
PREDICTION_MARKER = (
    "PREDICTION, NOT A LEGAL CONCLUSION — this classification "
    "predicts what a change may reach, from graph structure and "
    "row provenance as written. It is not a legal conclusion, not "
    "a finding of non-compliance, and not a substitute for "
    "attorney review. 'no-demonstrated-impact' means no "
    "propagation path exists in the graph as built; it does not "
    "prove the item is unaffected in law.")

# Item classes, in the order they are reported.
CLASSES = ("direct", "indirect", "potential",
           "no-demonstrated-impact", "unknown")

# Node types a candidate may have, and the compliance category
# each type rolls up into.
CATEGORY_BY_TYPE = {
    "iso_item": "controls",
    "requirement": "assessments",
    "evidence_artifact": "assessments",
    "obligation": "policies",
    "framework": "governance_processes",
    "source": "governance_processes",
    "source_version": "governance_processes",
    "enforcement_event": "governance_processes",
    "effective_date": "governance_processes",
    "nist_subcategory": "assessments",
}
CATEGORIES = ("controls", "mappings", "assessments", "policies",
              "governance_processes")

_LIST_CAP = 25


def _capped(sorted_ids):
    return {"ids": sorted_ids[:_LIST_CAP],
            "total": len(sorted_ids),
            "truncated": len(sorted_ids) > _LIST_CAP}


def _bfs_limited(graph, start_ids, edge_types):
    """{node_id: hop} BFS restricted to ``edge_types`` (undirected).

    Reuses ``graph.propagate`` with the edge-type restriction; the
    hop is the shortest path using only those edge types.
    """
    return graph_propagate(graph, list(start_ids),
                           edge_types=set(edge_types))


def _provenance_band(item_id, index, rows_by_item):
    """(band, basis) for one item from its touching mapping rows.

    ROBUST: every touching row is a direct read (rank <= 2) with
    Confidence High. FRAGILE: any touching row is secondary /
    mirror (rank >= 5) or Confidence Low / empty. MIXED: anything
    in between. UNKNOWN: no mapping rows touch the item.
    """
    rows = rows_by_item.get(item_id, [])
    if not rows:
        return ("UNKNOWN",
                "No mapping rows touch this item, so no provenance "
                "exists to grade the prediction from.")
    ranks = []
    confidences = []
    for row in rows:
        ranks.append(common.SOURCE_AUTHORITY_RANK.get(
            (row.get("Source_Type") or "").strip(), 99))
        confidences.append((row.get("Confidence") or "").strip())
    if all(r <= 2 for r in ranks) and all(c == "High"
                                          for c in confidences):
        return ("ROBUST",
                "%d touching mapping row(s), all 'Official text "
                "read' (authority rank <= 2) with Confidence High."
                % len(rows))
    if any(r >= 5 for r in ranks) or any(c in ("Low", "")
                                         for c in confidences):
        return ("FRAGILE",
                "%d touching mapping row(s); at least one is a "
                "secondary / mirror source (authority rank >= 5) "
                "or has Confidence Low / empty."
                % len(rows))
    return ("MIXED",
            "%d touching mapping row(s) with mixed source "
            "authority / confidence." % len(rows))


def _classify(item_id, index, full_hops, lb_hops, rows_by_item):
    """(class, reasoning, confidence band, confidence basis)."""
    node = index.get(item_id)
    if node is None:
        return ("unknown",
                "Item %s is not a node in the graph: nothing can be "
                "said about what the change reaches. This is an "
                "unknown, not a no-impact." % item_id,
                "UNKNOWN",
                "Item absent from the graph.")
    ntype = node["type"]
    if ntype in ("requirement", "iso_item") \
            and item_id not in rows_by_item:
        # Unknown takes precedence over reachability: without any
        # mapping row there is no provenance to grade from.
        hop = full_hops.get(item_id)
        return ("unknown",
                "Item %s is a %s with no mapping rows at all, so "
                "its provenance cannot be graded; its reachability "
                "(full-graph hop %s) is reported but the impact "
                "class is unknown."
                % (item_id, ntype,
                   hop if hop is not None else "unreached"),
                "UNKNOWN",
                "No mapping rows touch this item.")
    lb_hop = lb_hops.get(item_id)
    if lb_hop == 1:
        return ("direct",
                "One load-bearing edge from a changed node "
                "(load-bearing hop 1): the item's content depends "
                "directly on the changed node.",
                *_provenance_band(item_id, index, rows_by_item))
    if lb_hop is not None and lb_hop >= 2:
        return ("indirect",
                "Reachable only through load-bearing edges at hop "
                "%d: the change propagates to this item via "
                "intermediate requirements / controls."
                % lb_hop,
                *_provenance_band(item_id, index, rows_by_item))
    if item_id in full_hops:
        return ("potential",
                "Reached in the full graph (hop %d) but by NO "
                "load-bearing path: the only routes run through "
                "administrative edges (DERIVED_FROM / "
                "REQUIRES_REVIEW / AFFECTED_BY), e.g. via a shared "
                "framework node. The item could be affected through "
                "shared structure; nothing in the dependency graph "
                "says so." % full_hops[item_id],
                *_provenance_band(item_id, index, rows_by_item))
    return ("no-demonstrated-impact",
            "Not reached by any edge type in the graph as built: no "
            "propagation path exists from the changed node to this "
            "item. This is a statement about the graph, not a proof "
            "that the item is unaffected in law.",
            *_provenance_band(item_id, index, rows_by_item))


def _default_candidates(graph, changed_ids, index):
    """Every node except jurisdiction nodes and the changed nodes."""
    return sorted(n["id"] for n in graph.get("nodes", [])
                  if n["type"] != "jurisdiction"
                  and n["id"] not in set(changed_ids))


def propagate_change(graph=None, pkg_root=None, node_id=None,
                     change_kind=None, candidates=None,
                     mapping_rows=None):
    """Run the Change Propagation Engine.

    ``node_id`` is required; ``change_kind`` must be one of
    ("source", "provision", "effective_date", "interpretation").
    ``candidates`` is an optional list of node ids to classify;
    when omitted, every node except jurisdiction nodes is
    classified. ``mapping_rows`` optionally supplies the mapping
    rows for the confidence basis (otherwise the package CSVs).
    Raises ValueError on an unknown changed node or an invalid
    change kind. Every classified item and the report itself
    carry the prediction marker.
    """
    if node_id is None:
        raise ValueError("node_id is required (e.g. 'CA-SB53-22757-12', "
                         "'iso-9.1', 'source-<hash>')")
    if change_kind not in CHANGE_KINDS:
        raise ValueError(f"change_kind must be one of {CHANGE_KINDS}, "
                         f"got {change_kind!r}")
    graph = graph if graph is not None else common.load_graph(pkg_root)
    index = common.node_index(graph)
    changed = common.require_node(graph, node_id)

    changed_ids = [node_id]
    co_changed_note = None
    if change_kind == "interpretation" and changed["type"] == "requirement":
        obl_id = "obl-%s" % node_id
        if obl_id in index:
            changed_ids.append(obl_id)
            co_changed_note = (
                "Interpretation changes live on the duty, so the "
                "paired obligation node %s is treated as co-changed "
                "(hop 0)." % obl_id)
    if change_kind == "source" and changed["type"] == "source":
        versions = sorted(n["id"] for n in graph.get("nodes", [])
                          if n["type"] == "source_version"
                          and n.get("source_id") == node_id)
        if versions:
            changed_ids.extend(versions)
            co_changed_note = (
                "A source change also changes its snapshotted "
                "versions, so %d source_version node(s) are treated "
                "as co-changed (hop 0)." % len(versions))

    full_hops = graph_propagate(graph, changed_ids)
    lb_hops = _bfs_limited(graph, changed_ids, LOAD_BEARING_EDGE_TYPES)

    # Mapping rows touching each item, for the confidence basis.
    rows = (mapping_rows if mapping_rows is not None
            else common.load_mapping_rows(pkg_root))
    rows_by_item = defaultdict(list)
    for row in rows:
        req = row.get("Req_ID", "")
        ctrl = row.get("Control_ID", "")
        if req:
            rows_by_item[req].append(row)
        if ctrl:
            rows_by_item["iso-%s" % ctrl].append(row)

    if candidates is None:
        candidate_ids = _default_candidates(graph, changed_ids, index)
    else:
        candidate_ids = list(candidates)
    # Unknown candidates (not in the graph) are still classified.
    seen = set()
    ordered = []
    for cid in candidate_ids:
        if cid not in seen:
            seen.add(cid)
            ordered.append(cid)

    items = []
    by_class = {c: [] for c in CLASSES}
    for cid in ordered:
        cls, reasoning, band, basis = _classify(
            cid, index, full_hops, lb_hops, rows_by_item)
        node = index.get(cid)
        item = {
            "item": cid,
            "type": node["type"] if node else None,
            "category": CATEGORY_BY_TYPE.get(
                node["type"], "governance_processes") if node else None,
            "classification": cls,
            "full_graph_hop": full_hops.get(cid),
            "load_bearing_hop": lb_hops.get(cid),
            "confidence_band": band,
            "confidence_basis": basis,
            "reasoning": reasoning,
            "prediction_marker": PREDICTION_MARKER,
        }
        items.append(item)
        by_class[cls].append(cid)

    # Category rollups: per category, items by class.
    by_category = {}
    for category in CATEGORIES:
        if category == "mappings":
            continue
        members = [i for i in items if i["category"] == category]
        by_category[category] = {
            cls: _capped(sorted(i["item"] for i in members
                                if i["classification"] == cls))
            for cls in CLASSES
        }
        by_category[category]["total"] = len(members)

    # Mappings: mapping edges touching an affected (direct /
    # indirect / potential) requirement or control.
    affected_ids = set(by_class["direct"]) | set(by_class["indirect"]) \
        | set(by_class["potential"])
    mapping_edges = []
    for e in common.mapping_edges(graph):
        if e["source"] in affected_ids or e["target"] in affected_ids \
                or e["source"] in set(changed_ids) \
                or e["target"] in set(changed_ids):
            mapping_edges.append({
                "edge": e["id"], "control": e["source"],
                "requirement": e["target"],
                "strength": e.get("match_strength"),
                "control_class": next(
                    (i["classification"] for i in items
                     if i["item"] == e["source"]), None),
                "requirement_class": next(
                    (i["classification"] for i in items
                     if i["item"] == e["target"]), None),
            })
    mapping_edges.sort(key=lambda m: (m["requirement"], m["control"]))
    by_category["mappings"] = {
        "count": len(mapping_edges),
        "note": ("Mapping edges touching a changed, direct, indirect "
                 "or potential requirement or control. An edge count, "
                 "not a node count."),
        "edges": mapping_edges[:_LIST_CAP],
        "truncated": len(mapping_edges) > _LIST_CAP,
    }

    counts = Counter(i["classification"] for i in items)
    return {
        "algorithm": ALGORITHM_SLUG,
        "name": ALGORITHM_NAME,
        "classification": CLASSIFICATION,
        "prediction_marker": PREDICTION_MARKER,
        "data": common.counts_summary(graph),
        "change": {
            "node_id": node_id,
            "node_type": changed["type"],
            "node_label": changed.get("label", ""),
            "change_kind": change_kind,
            "changed_nodes": changed_ids,
            "co_changed_note": co_changed_note,
        },
        "method": (
            "Two BFS passes: full graph (all edge types, undirected) "
            "and load-bearing edges only "
            "(%s). direct = load-bearing hop 1; indirect = "
            "load-bearing hop >= 2; potential = reached in the full "
            "graph but by no load-bearing path; "
            "no-demonstrated-impact = not reached at all; unknown = "
            "not in the graph, or a requirement / ISO item with no "
            "mapping rows. Confidence bands (ROBUST / MIXED / "
            "FRAGILE / UNKNOWN) grade the provenance of the touching "
            "mapping rows (Source_Type authority rank, Confidence "
            "field); they are descriptive labels, not probabilities."
            % ", ".join(sorted(LOAD_BEARING_EDGE_TYPES))),
        "counts_by_class": {c: counts.get(c, 0) for c in CLASSES},
        "candidates_scored": len(items),
        "items_by_class": {c: _capped(sorted(by_class[c]))
                           for c in CLASSES},
        "by_category": by_category,
        "items": items,
        "limitations": (
            "Reachability is an upper bound, not a claim of actual "
            "change. No SUPERSEDES edges exist in this graph, so a "
            "replacing provision cannot be traced as a supersession "
            "chain. No canonical source registry exists, so a source "
            "change may under- or over-reach when several URLs point "
            "at the same document. 'no-demonstrated-impact' is a "
            "statement about the graph as built, not a proof of "
            "non-impact in law. Confidence bands grade provenance "
            "as written, not legal correctness."),
    }


def run(graph=None, pkg_root=None, node_id=None, change_kind=None,
        candidates=None, mapping_rows=None):
    """Run the Change Propagation Engine (see :func:`propagate_change`)."""
    return propagate_change(graph=graph, pkg_root=pkg_root,
                            node_id=node_id, change_kind=change_kind,
                            candidates=candidates,
                            mapping_rows=mapping_rows)


if __name__ == "__main__":
    import json
    import sys
    result = run(node_id=sys.argv[1] if len(sys.argv) > 1 else None,
                 change_kind=sys.argv[2] if len(sys.argv) > 2 else None)
    print(json.dumps(result, indent=2))
