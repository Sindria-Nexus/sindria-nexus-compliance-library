"""Algorithm 7B — Evidence Dependency Intelligence (Pass 7.2, Phase 7a).

Problem
-------
A conclusion in this package never stands alone. A mapping verdict
rests on a requirement text, which rests on a source version, which
rests on a source; the requirement's coverage rests on ISO items,
which rest on evidence artifacts; and every derived score (RCI,
Control Leverage, EBI, the ten Part 3 algorithms, the six Pass 7
algorithms) consumes mapping rows. When an underlying source changes
— the EUR-Lex consolidated text is amended, a leginfo URL dies, a
court docket moves — which conclusions must be re-checked? Algorithm
4 (blast radius) answers a neighbouring question: it counts the nodes
a change *reaches* (CONFIRMED hop 1 / POSSIBLE hop 2+) over the full
graph. It does not say which of those nodes are assessments that cite
the changed source directly, which are reached only through a shared
control, which derived results consume the affected rows, or which
review findings sit on affected assessments. This engine builds the
typed dependency chain Source -> SourceVersion -> Requirement ->
Obligation -> Assessment -> Control -> EvidenceArtifact (+ Finding,
+ DerivedResult) over the graph as built, and answers the
reassessment question per item, with a reason per item.

Formulation (deterministic, stdlib-only)
-----------------------------------------
The engine reads the graph (``graph/graph.json``) read-only and
derives a dependency relation from its typed edges. "X depends on Y"
means: the content or verdict of X cannot be re-checked without Y.
The edge-direction rules (one per edge type, stated here and in the
code — the graph's own edge directions are NOT the dependency
directions):

* requirement DEPENDS_ON source -> requirement depends on source.
* source_version SUPPORTS requirement -> requirement depends on the
  source version (the version is the text as read on the snapshot
  date).
* source_version DERIVED_FROM source -> source version depends on
  its source.
* requirement DERIVED_FROM obligation / framework / nist_subcategory
  -> requirement depends on its obligation, framework, subcategory.
* requirement APPLIES_FROM effective_date -> requirement depends on
  its effective date.
* requirement EVIDENCED_BY evidence_artifact -> requirement depends
  on the artifact (the artifact is the evidence for the coverage).
* iso_item SATISFIES_PART / EVALUATED_NO_MAPPING requirement ->
  requirement depends on the ISO item for its coverage (edge
  reversed: the item is the coverage, the requirement consumes it).
* assessment ASSESSMENT_OF requirement / iso_item -> assessment
  depends on both its requirement and its ISO item.
* assessment HAS_FINDING finding -> finding depends on its
  assessment (edge reversed: the finding is a review item on the
  assessment).
* framework DEPENDS_ON jurisdiction -> framework depends on its
  jurisdiction.
* requirement REQUIRES_REVIEW enforcement_event -> requirement
  depends on the open item (its review status).
* change_event AFFECTS requirement -> requirement depends on the
  change event (edge reversed: the event is a dated fact about the
  requirement's future).

Given that relation:

* ``upstream_chain(node)`` — everything a node rests on, by hop,
  with the edge type and path per node (the audit trail for one
  conclusion).
* ``downstream_impact(changed_node)`` — everything that rests on
  the changed node, grouped by layer, with hop and path.
* ``reassessment_list(changed_source, mappings)`` — the actionable
  output: DIRECT assessments (their mapping row cites the changed
  source's URL), INDIRECT assessments (their requirement is affected
  but their row cites another source, or they share a control with
  a directly affected assessment), the derived results whose input
  rows include affected rows, and the review findings attached to
  affected assessments. Each item carries its reason.
* ``broken_chains(graph)`` — diagnostic: nodes whose dependency
  chain is incomplete in the data as built (requirements with no
  source edge, assessments with no ASSESSMENT_OF edges, sources
  with no source version, requirements with no mapping rows).

Derived results are a virtual layer: the registry
``DERIVED_RESULTS`` states, per derived result, what it consumes
(all mappings, Partial mappings only, requirement dates, or the
graph). A derived result is AFFECTED when at least one row it
consumes is in the affected set; the count of affected input rows
is reported, so "affected" is always traceable to named rows.

Prior art and originality
-------------------------
Classification: (c) adaptation of established methods. Dependency
impact analysis (Bohner & Arnold) and graph reachability are
established; the same foundation underlies algorithm 1, algorithm 4
and algorithm B. Traceability chains (requirement -> control ->
evidence) are standard practice in regulated engineering (and in
this package's own REGULATORY_INTELLIGENCE.md §9 impact
traversal). Evidence-by-design dependency tracking — "a new fact
arrives, flag every conclusion that depends on it for reassessment"
— is the same construction productised by evidence-led
architectures (e.g. Taiga Intelligence's "New fact -> Dependencies
-> Affected products -> Reassess"). What is original here is only
the application: the typed, layered chain over this package's
schema-v2 graph (including assessment and finding nodes, which did
not exist before Pass 7), the direct/indirect assessment split
keyed on the mapping row's Source_URL, and the derived-result
registry that turns "which scores move" into named rows. This is
NOT a novel algorithm in the research sense and is not claimed as
one.

Inputs
------
A graph dict (``graph/graph.json``, or an injected graph in the same
node-link shape), mapping-row dicts (the four mappings CSVs, or
injected rows), and a changed node id (a source node id by default).
``run()`` defaults to the EUR-Lex consolidated EU AI Act source
(``source-6602bc7c5c12``), the source the 90 EU mappings rest on.

Outputs
-------
``run()`` returns a JSON-serialisable dict: the changed node, its
upstream chain (what it rests on), its downstream impact by layer,
the reassessment list (direct / indirect assessments, derived
results, findings, counts), the broken-chain diagnostic, and the
baseline comparison against algorithm 4's blast radius on the same
node. Every reassessment item names its row, its class, and its
reason.

Assumptions and limits
-----------------------
* The graph is read-only input. Missing edges make "no demonstrated
  impact" silent rather than proven — exactly as in algorithm B.
  The engine reports what the data as built can show, never more.
* DIRECT means "the mapping row's Source_URL is the changed
  source's URL". Several URLs can point at the same document and
  the canonical source registry does not exist (the known blocker
  from REGULATORY_INTELLIGENCE.md), so a row citing a mirror URL of
  the same document is INDIRECT, not DIRECT. The limitation is
  stated on every DIRECT/INDIRECT split.
* Derived-result affectedness is input-based: a result is affected
  when an input row is affected, not when its output value would
  change. Recomputing the value is the re-check, not this engine.
* The full-graph downstream impact reaches most of the graph from
  almost any start node (the graph is fully connected through
  shared frameworks, sources and artifacts) — the actionable
  output is the reassessment list, not the raw reach count, and
  both are always reported separately.
* Deterministic, standard library only, no network. Output order
  is sorted by id, never input order.
"""

import json
from collections import defaultdict, deque
from pathlib import Path

ALGORITHM = {
    "id": "evidence-dependency",
    "name": "Evidence Dependency Intelligence",
    "classification": ("(c) adaptation of established methods — "
                       "Bohner & Arnold change-impact analysis and "
                       "typed traceability chains over this package's "
                       "schema-v2 graph; NOT a novel algorithm"),
}

# Package root is the parent of this ``algorithms/`` directory.
PKG_ROOT = Path(__file__).resolve().parent.parent

# Default changed node for run(): the EUR-Lex consolidated EU AI Act
# text (CELEX 02024R1689-20260727), the source the 90 EU mappings
# rest on.
DEFAULT_CHANGED_SOURCE = "source-6602bc7c5c12"

# Node type -> dependency layer (upstream to downstream).
LAYERS = ("source", "source_version", "requirement", "obligation",
          "assessment", "control", "evidence_artifact", "finding",
          "derived_result", "framework", "jurisdiction",
          "effective_date", "responsible_party", "enforcement_event",
          "change_event", "nist_subcategory")

LAYER_OF_TYPE = {
    "source": "source",
    "source_version": "source_version",
    "requirement": "requirement",
    "obligation": "obligation",
    "assessment": "assessment",
    "iso_item": "control",
    "evidence_artifact": "evidence_artifact",
    "finding": "finding",
    "framework": "framework",
    "jurisdiction": "jurisdiction",
    "effective_date": "effective_date",
    "responsible_party": "responsible_party",
    "enforcement_event": "enforcement_event",
    "change_event": "change_event",
    "nist_subcategory": "nist_subcategory",
}

# Derived results and what they consume. "scope" is one of:
#   "all_mappings"      — every mapping row is an input
#   "partial_mappings"  — every Partial mapping row is an input
#   "requirement_dates" — every requirement row's Effective_Date
#   "graph"             — the built graph itself
# A derived result is AFFECTED when at least one input row is in the
# affected set. The registry states the input, so affectedness is
# traceable to named rows; it does NOT say the output value moves.
DERIVED_RESULTS = (
    {"name": "RCI (Regulatory Convergence Index)",
     "scope": "all_mappings"},
    {"name": "Control Leverage (naive + greedy set cover)",
     "scope": "all_mappings"},
    {"name": "CCR (Compliance Compression Ratio)",
     "scope": "all_mappings"},
    {"name": "EBI (Evidence Burden Index)",
     "scope": "all_mappings"},
    {"name": "Exposure Momentum",
     "scope": "requirement_dates"},
    {"name": "Evidence Decay",
     "scope": "all_mappings"},
    {"name": "SAS (Source Authority Score)",
     "scope": "all_mappings"},
    {"name": "Early-Warning list (REWS)",
     "scope": "all_mappings"},
    {"name": "Algorithm 1 (Obligation Dependency)",
     "scope": "partial_mappings"},
    {"name": "Algorithm 3 (Evidence Sufficiency)",
     "scope": "all_mappings"},
    {"name": "Algorithm 4 (Blast Radius)",
     "scope": "graph"},
    {"name": "Algorithm 5 (Uncertainty Propagation)",
     "scope": "all_mappings"},
    {"name": "Algorithm 8 (Control Survivability)",
     "scope": "partial_mappings"},
    {"name": "Algorithm 10 (Coverage Optimizer)",
     "scope": "partial_mappings"},
    {"name": "Algorithm A (Contradiction Intelligence)",
     "scope": "all_mappings"},
    {"name": "Algorithm C (Divergence Engine)",
     "scope": "all_mappings"},
    {"name": "Algorithm D (Evidence Integrity)",
     "scope": "all_mappings"},
    {"name": "Algorithm E (Blind Spot Discovery)",
     "scope": "all_mappings"},
    {"name": "Claim-Evidence Consistency Heuristic",
     "scope": "partial_mappings"},
)


def _depends_on_edges(graph):
    """The dependency relation as (dependent, dependency, edge_type).

    Derived from the graph's typed edges by the rules in the module
    docstring. The graph's own edge directions are NOT the
    dependency directions: several rules reverse an edge (SUPPORTS,
    SATISFIES_PART, HAS_FINDING, AFFECTS). Returns a list of
    (dependent_id, dependency_id, edge_type) triples, deduplicated
    and sorted.
    """
    triples = set()
    for edge in graph.get("edges", []):
        src = edge.get("source")
        dst = edge.get("target")
        etype = edge.get("type")
        if src is None or dst is None or etype is None:
            continue
        if etype == "DEPENDS_ON":
            # requirement -> source; framework -> jurisdiction.
            triples.add((src, dst, etype))
        elif etype == "SUPPORTS":
            # source_version SUPPORTS requirement: the requirement
            # depends on the source version (edge reversed).
            triples.add((dst, src, etype))
        elif etype == "DERIVED_FROM":
            triples.add((src, dst, etype))
        elif etype == "APPLIES_FROM":
            triples.add((src, dst, etype))
        elif etype == "EVIDENCED_BY":
            triples.add((src, dst, etype))
        elif etype in ("SATISFIES_PART", "EVALUATED_NO_MAPPING"):
            # iso_item -> requirement: the requirement depends on
            # the ISO item for its coverage (edge reversed).
            triples.add((dst, src, etype))
        elif etype == "ASSESSMENT_OF":
            triples.add((src, dst, etype))
        elif etype == "HAS_FINDING":
            # assessment HAS_FINDING finding: the finding depends
            # on its assessment (edge reversed).
            triples.add((dst, src, etype))
        elif etype == "REQUIRES_REVIEW":
            triples.add((src, dst, etype))
        elif etype == "AFFECTED_BY":
            triples.add((src, dst, etype))
        elif etype == "AFFECTS":
            # change_event AFFECTS requirement: the requirement's
            # state depends on the change event (edge reversed).
            triples.add((dst, src, etype))
        elif etype == "APPLIES_TO":
            triples.add((src, dst, etype))
        # CONFLICTS_WITH / SUPERSEDES carry no dependency in this
        # engine: no such edges exist in the built graph, and a
        # supersession is a temporal fact (engine 7A), not a
        # dependency. If one appears, it is ignored loudly here
        # rather than silently misread — see broken_chains note.
    return sorted(triples)


def build_dependency_index(graph):
    """(depends_on, depended_by) adjacency over the graph.

    ``depends_on[node]`` is {dependency: edge_type}; ``depended_by``
    is the reverse. Nodes with no dependency edges still appear as
    keys (empty sets) so callers can distinguish "no dependencies"
    from "unknown node".
    """
    depends_on = defaultdict(dict)
    depended_by = defaultdict(dict)
    for node in graph.get("nodes", []):
        depends_on[node["id"]]
        depended_by[node["id"]]
    for dependent, dependency, etype in _depends_on_edges(graph):
        depends_on[dependent][dependency] = etype
        depended_by[dependency][dependent] = etype
    return dict(depends_on), dict(depended_by)


def _bfs_closure(start_ids, adjacency):
    """{node: (hop, via_edge_type, path)} over ``adjacency``.

    Breadth-first, deterministic (neighbours visited in sorted
    order). ``path`` is the list of node ids from a start node to
    the node. Start nodes are hop 0 with via None.
    """
    result = {}
    queue = deque()
    for start in sorted(start_ids):
        result[start] = (0, None, [start])
        queue.append(start)
    while queue:
        node = queue.popleft()
        hop, _, path = result[node]
        for nxt in sorted(adjacency.get(node, {})):
            if nxt in result:
                continue
            result[nxt] = (hop + 1, adjacency[node][nxt],
                           path + [nxt])
            queue.append(nxt)
    return result


def _layer(graph, node_id):
    index = {n["id"]: n.get("type") for n in graph.get("nodes", [])}
    return LAYER_OF_TYPE.get(index.get(node_id), "unknown")


def upstream_chain(graph, node_id):
    """Everything ``node_id`` rests on, by hop.

    Returns ``{"node": ..., "chain": {node_id: {"hop", "via",
    "path", "layer"}}, "layers": {layer: count}}``. Raises
    ValueError on an unknown node — a loud failure, never an empty
    chain for a typo.
    """
    depends_on, _ = build_dependency_index(graph)
    if node_id not in depends_on:
        raise ValueError("unknown node: %r" % (node_id,))
    closure = _bfs_closure([node_id], depends_on)
    chain = {}
    for nid, (hop, via, path) in closure.items():
        if nid == node_id:
            continue
        chain[nid] = {"hop": hop, "via": via, "path": path,
                      "layer": _layer(graph, nid)}
    layers = {}
    for item in chain.values():
        layers[item["layer"]] = layers.get(item["layer"], 0) + 1
    return {"node": node_id, "chain": chain, "layers": layers,
            "total": len(chain)}


def downstream_impact(graph, changed_node_id):
    """Everything that rests on ``changed_node_id``, by layer.

    Returns ``{"node": ..., "impact": {node_id: {"hop", "via",
    "path", "layer"}}, "by_layer": {layer: [node_ids]},
    "total": n}``. Raises ValueError on an unknown node.
    """
    _, depended_by = build_dependency_index(graph)
    if changed_node_id not in depended_by:
        raise ValueError("unknown node: %r" % (changed_node_id,))
    closure = _bfs_closure([changed_node_id], depended_by)
    impact = {}
    for nid, (hop, via, path) in closure.items():
        if nid == changed_node_id:
            continue
        impact[nid] = {"hop": hop, "via": via, "path": path,
                       "layer": _layer(graph, nid)}
    by_layer = defaultdict(list)
    for nid, item in impact.items():
        by_layer[item["layer"]].append(nid)
    return {"node": changed_node_id, "impact": impact,
            "by_layer": {k: sorted(v) for k, v in by_layer.items()},
            "total": len(impact)}


def _node_url(graph, node_id):
    for node in graph.get("nodes", []):
        if node.get("id") == node_id:
            return node.get("url") or node.get("label")
    return None


def _assessment_nodes_for_requirement(graph, req_id):
    """Assessment node ids whose ASSESSMENT_OF target is ``req_id``."""
    out = []
    for edge in graph.get("edges", []):
        if edge.get("type") == "ASSESSMENT_OF" \
                and edge.get("target") == req_id:
            out.append(edge.get("source"))
    return sorted(set(out))


def _assessment_requirement(graph, assessment_id):
    for edge in graph.get("edges", []):
        if edge.get("type") == "ASSESSMENT_OF" \
                and edge.get("source") == assessment_id:
            target = edge.get("target")
            for node in graph.get("nodes", []):
                if node.get("id") == target \
                        and node.get("type") == "requirement":
                    return target
    return None


def _assessment_control(graph, assessment_id):
    for edge in graph.get("edges", []):
        if edge.get("type") == "ASSESSMENT_OF" \
                and edge.get("source") == assessment_id:
            target = edge.get("target")
            for node in graph.get("nodes", []):
                if node.get("id") == target \
                        and node.get("type") == "iso_item":
                    return node.get("control_id") or target
    return None


def reassessment_list(graph, changed_node_id, mappings):
    """The actionable reassessment list for a changed node.

    ``changed_node_id`` is normally a source node. The engine
    resolves it to the requirements it supports (via its source
    versions), then to their assessments, then splits those
    assessments:

    * DIRECT — the mapping row's Source_URL is the changed source's
      URL: the row was read from the very text that changed.
    * INDIRECT — the assessment's requirement is affected but the
      row cites another source (e.g. a mirror URL of the same
      document — the canonical source registry does not exist, so
      this is INDIRECT, not DIRECT), or the assessment shares a
      control with a directly affected assessment (a shared control
      whose scope may have moved).

    Derived results are AFFECTED when at least one input row is in
    the affected set (direct or indirect assessments' rows), with
    the affected input-row count reported. Findings attached to
    affected assessments (HAS_FINDING) are listed for re-review.
    Returns a JSON-serialisable dict with per-item reasons.
    """
    index = {n["id"]: n for n in graph.get("nodes", [])}
    if changed_node_id not in index:
        raise ValueError("unknown node: %r" % (changed_node_id,))
    changed_url = _node_url(graph, changed_node_id)
    impact = downstream_impact(graph, changed_node_id)
    affected_reqs = sorted(
        nid for nid, item in impact["impact"].items()
        if item["layer"] == "requirement")
    rows = list(mappings or [])
    row_by_req = defaultdict(list)
    for row in rows:
        row_by_req[row.get("Req_ID")].append(row)

    direct, indirect = [], []
    affected_row_ids = set()
    for req_id in affected_reqs:
        for row in row_by_req.get(req_id, []):
            row_id = "%s x %s" % (row.get("Req_ID", ""),
                                  row.get("Control_ID", ""))
            affected_row_ids.add(row_id)
            if changed_url is not None and \
                    (row.get("Source_URL") or "").strip() == changed_url:
                direct.append({
                    "row_id": row_id, "req_id": req_id,
                    "control_id": row.get("Control_ID", ""),
                    "class": "DIRECT",
                    "reason": ("mapping row cites the changed source "
                               "directly (Source_URL is the changed "
                               "source's URL)")})
            else:
                indirect.append({
                    "row_id": row_id, "req_id": req_id,
                    "control_id": row.get("Control_ID", ""),
                    "class": "INDIRECT",
                    "reason": ("requirement is affected but the row "
                               "cites a different source (%s); re-check "
                               "whether the row's source text also "
                               "moved" % (row.get("Source_URL")
                                          or "no URL recorded"))})
    # Shared-control indirects: assessments of unaffected
    # requirements that share a control with a directly affected
    # assessment. The control's scope may have moved with the
    # changed source, so these rows are watch-listed, not ignored.
    direct_controls = {item["control_id"] for item in direct}
    affected_req_set = set(affected_reqs)
    shared = []
    for row in rows:
        req_id = row.get("Req_ID")
        if req_id in affected_req_set:
            continue
        if row.get("Control_ID") in direct_controls:
            row_id = "%s x %s" % (req_id, row.get("Control_ID", ""))
            if row_id in affected_row_ids:
                continue
            affected_row_ids.add(row_id)
            shared.append({
                "row_id": row_id, "req_id": req_id,
                "control_id": row.get("Control_ID", ""),
                "class": "INDIRECT",
                "reason": ("shares control %s with a directly "
                           "affected assessment; the control's scope "
                           "may have moved with the changed source"
                           % row.get("Control_ID", ""))})
    indirect.extend(shared)
    direct.sort(key=lambda i: (i["req_id"], i["control_id"]))
    indirect.sort(key=lambda i: (i["req_id"], i["control_id"]))

    # Derived results: affected when an input row is affected.
    affected_reqs_set = set(affected_reqs)
    partial_rows = [r for r in rows
                    if (r.get("Match_Strength") or "") == "Partial"]
    derived = []
    for entry in DERIVED_RESULTS:
        scope = entry["scope"]
        if scope == "all_mappings":
            n_affected = len(affected_row_ids)
        elif scope == "partial_mappings":
            n_affected = len([
                r for r in partial_rows
                if "%s x %s" % (r.get("Req_ID", ""),
                                r.get("Control_ID", ""))
                in affected_row_ids])
        elif scope == "requirement_dates":
            n_affected = len(affected_reqs_set)
        elif scope == "graph":
            n_affected = impact["total"]
        else:
            n_affected = 0
        derived.append({
            "name": entry["name"], "scope": scope,
            "affected": n_affected > 0,
            "affected_input_rows": n_affected,
            "reason": ("consumes %d affected input row(s); "
                       "recompute after the reassessment"
                       % n_affected) if n_affected > 0 else
                      ("consumes no affected input row; unaffected "
                       "by this change")})

    # Findings attached to affected assessments.
    affected_assessments = set()
    for req_id in affected_reqs:
        affected_assessments.update(
            _assessment_nodes_for_requirement(graph, req_id))
    findings = []
    for edge in graph.get("edges", []):
        if edge.get("type") == "HAS_FINDING" \
                and edge.get("source") in affected_assessments:
            findings.append({
                "finding": edge.get("target"),
                "assessment": edge.get("source"),
                "reason": ("finding sits on an affected assessment; "
                           "re-review the finding against the new "
                           "text")})
    findings.sort(key=lambda f: (f["assessment"], f["finding"]))

    all_rows = len(rows)
    return {
        "changed_node": changed_node_id,
        "changed_url": changed_url,
        "affected_requirements": affected_reqs,
        "direct_assessments": direct,
        "indirect_assessments": indirect,
        "derived_results": derived,
        "findings_for_rereview": findings,
        "counts": {
            "affected_requirements": len(affected_reqs),
            "direct_assessments": len(direct),
            "indirect_assessments": len(indirect),
            "affected_assessments_total": len(direct) + len(indirect),
            "unaffected_assessments": all_rows - len(affected_row_ids),
            "derived_results_affected": len(
                [d for d in derived if d["affected"]]),
            "derived_results_total": len(derived),
            "findings_for_rereview": len(findings),
        },
        "note": ("DIRECT means the row's Source_URL is the changed "
                 "source's URL. Several URLs can point at the same "
                 "document and no canonical source registry exists, "
                 "so a row citing a mirror URL reads INDIRECT. "
                 "Derived-result affectedness is input-based: it "
                 "says an input row moved, not that the output "
                 "value moves."),
    }


def broken_chains(graph):
    """Diagnostic: dependency chains incomplete in the data as built.

    * requirements with no DEPENDS_ON source edge;
    * requirements with no mapping rows (no ASSESSMENT_OF edges
      pointing at them);
    * assessments with fewer than two ASSESSMENT_OF edges (one
      requirement + one ISO item by schema);
    * sources with no source_version (DERIVED_FROM) child;
    * SUPERSEDES / CONFLICTS_WITH edges, if any ever appear: the
      engine's dependency rules do not cover them, so they are
      listed here rather than silently ignored.

    An empty list means the built graph's chains are complete by
    these checks — it does not mean the underlying law is complete.
    """
    depends_on, _ = build_dependency_index(graph)
    nodes = {n["id"]: n for n in graph.get("nodes", [])}
    issues = []

    def _add(kind, node_id, detail):
        issues.append({"kind": kind, "node": node_id, "detail": detail})

    for nid, node in sorted(nodes.items()):
        ntype = node.get("type")
        if ntype == "requirement":
            if not any(dep for dep, etype in depends_on[nid].items()
                       if etype == "DEPENDS_ON"):
                _add("requirement_without_source", nid,
                     "no DEPENDS_ON edge to a source: the requirement "
                     "text has no recorded source to re-check")
            if not any(dep for dep, etype in depends_on[nid].items()
                       if etype in ("SATISFIES_PART",
                                    "EVALUATED_NO_MAPPING")):
                _add("requirement_without_mappings", nid,
                     "no mapping edge from any ISO item: the "
                     "requirement carries no assessment")
        elif ntype == "assessment":
            targets = [dep for dep, etype in depends_on[nid].items()
                       if etype == "ASSESSMENT_OF"]
            if len(targets) < 2:
                _add("assessment_incomplete", nid,
                     "fewer than two ASSESSMENT_OF edges (expected "
                     "one requirement + one ISO item); found %d"
                     % len(targets))
        elif ntype == "source":
            versions = [n for n, deps in depends_on.items()
                        if nid in deps
                        and deps[nid] == "DERIVED_FROM"]
            if not versions:
                _add("source_without_version", nid,
                     "no source_version DERIVED_FROM this source: "
                     "the source has no dated read to compare "
                     "against")
    for edge in graph.get("edges", []):
        if edge.get("type") in ("SUPERSEDES", "CONFLICTS_WITH"):
            _add("unmodelled_edge", "%s -> %s" % (
                edge.get("source"), edge.get("target")),
                "edge type %s exists but the dependency rules do "
                "not cover it; see the module docstring"
                % edge.get("type"))
    issues.sort(key=lambda i: (i["kind"], i["node"]))
    return issues


def _load_graph(pkg_root):
    from graph import engine as graph_engine
    return graph_engine.load_graph(
        str(Path(pkg_root) / "graph" / "graph.json"))


def _load_mappings(pkg_root):
    import csv
    rows = []
    for fw, directory in (("CA", "california-preview"),
                          ("EU", "eu-ai-act"),
                          ("NIST", "nist-ai-rmf"),
                          ("CO", "colorado")):
        prefix = {"CA": "ca", "EU": "eu", "NIST": "nist",
                  "CO": "co"}[fw]
        path = Path(pkg_root) / directory / "data" / (
            prefix + "_mappings.csv")
        if path.stat().st_size > 10 * 1024 * 1024:
            raise ValueError("%s: exceeds the CSV size cap" % path)
        with open(path, newline="", encoding="utf-8") as fh:
            for row in csv.DictReader(fh):
                row["framework"] = fw
                rows.append(row)
    return rows


def run(graph=None, mappings=None, changed_node=None, pkg_root=None,
        **kwargs):
    """Run Evidence Dependency Intelligence.

    Injected ``graph`` / ``mappings`` override the package data
    (benchmarks / tests). When omitted, ``graph/graph.json`` and the
    four real mappings CSVs are read. ``changed_node`` defaults to
    the EUR-Lex consolidated EU AI Act source. Returns the upstream
    chain of the changed node, its downstream impact by layer, the
    reassessment list, the broken-chain diagnostic, and the baseline
    comparison against algorithm 4's blast radius on the same node.
    """
    root = Path(pkg_root) if pkg_root is not None else PKG_ROOT
    if graph is None:
        graph = _load_graph(root)
    if mappings is None:
        mappings = _load_mappings(root)
    changed = changed_node or DEFAULT_CHANGED_SOURCE

    chain = upstream_chain(graph, changed)
    impact = downstream_impact(graph, changed)
    reassessment = reassessment_list(graph, changed, mappings)
    broken = broken_chains(graph)

    # Baseline: algorithm 4 blast radius on the same node, change
    # kind "source". Algorithm 4 counts reached nodes (CONFIRMED
    # hop 1 / POSSIBLE hop 2+) over the full graph; this engine
    # names the reassessment work items with classes and reasons.
    baseline = None
    try:
        from . import alg4_blast_radius
        blast = alg4_blast_radius.run(
            graph=graph, node_id=changed, change_kind="source")
        full = blast.get("full_graph_propagate", {})
        mapping_sub = blast.get("mapping_subgraph_impact") or {}
        baseline = {
            "algorithm_4_full_graph_affected": full.get(
                "total_affected_nodes"),
            "algorithm_4_full_graph_confirmed": full.get(
                "confirmed_hop_1_nodes"),
            "algorithm_4_full_graph_possible": full.get(
                "possible_hop_2_plus_nodes"),
            "algorithm_4_mapping_subgraph_affected": mapping_sub.get(
                "total_affected"),
            "algorithm_4_affected_mapping_edges": blast.get(
                "affected_mapping_edges", {}).get("count"),
            "engine_reassessment_items": (
                reassessment["counts"]["affected_assessments_total"]
                + reassessment["counts"]["derived_results_affected"]
                + reassessment["counts"]["findings_for_rereview"]),
            "note": ("Algorithm 4 counts reached nodes; this engine "
                     "names the reassessment work items (direct / "
                     "indirect assessments, derived results, "
                     "findings) with a reason per item. The counts "
                     "answer different questions and are not expected "
                     "to agree."),
        }
    except Exception as exc:  # noqa: BLE001 - baseline is advisory
        baseline = {"error": "algorithm 4 baseline unavailable: %s"
                             % exc}

    return {
        "algorithm": ALGORITHM["name"],
        "classification": ALGORITHM["classification"],
        "changed_node": changed,
        "changed_url": reassessment["changed_url"],
        "upstream_chain": chain,
        "downstream_impact": impact,
        "reassessment": reassessment,
        "broken_chains": broken,
        "baseline_comparison": baseline,
        "note": ("The graph is read-only input. Missing edges make "
                 "'no demonstrated impact' silent rather than "
                 "proven. DIRECT means the row's Source_URL is the "
                 "changed source's URL; mirror URLs read INDIRECT."),
    }


if __name__ == "__main__":
    import sys
    result = run(pkg_root=Path(sys.argv[1]) if len(sys.argv) > 1 else None)
    print(json.dumps(result, indent=2))
