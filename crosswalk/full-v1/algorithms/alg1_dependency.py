"""Algorithm 1 — Obligation Dependency Engine.

Problem
-------
Which requirements and ISO items does the crosswalk structurally lean on?
A requirement that shares its controls with many other requirements is a
hub: a change to its text (or to a shared control's scope) ripples. A
control whose removal orphans requirements is a single point of failure.
This module makes that structure explicit and explains each top-ranked
requirement in terms of the controls and dependents that put it there.

Mathematical formulation
------------------------
Work on the bipartite graph G = (R, C, E) where R is the set of
requirement nodes, C the set of ISO-item nodes, and E the mapping edges.
The primary reading uses Partial edges only (a None row is an evaluated
non-mapping, not a dependency); all-strengths figures are reported
alongside for comparison.

* Degree centrality: deg(v) = |neighbours(v)|; normalised by the size of
  the opposite partition.
* Betweenness centrality (Brandes, 2001): for each node v,
  C_B(v) = sum_{s != v != t} sigma_st(v) / sigma_st, where sigma_st is
  the number of shortest paths between s and t and sigma_st(v) those
  passing through v. Computed with Brandes' BFS accumulation in O(VE)
  for the unweighted graph; the undirected normaliser is
  (n-1)(n-2)/2 over the n = |R| + |C| bipartite nodes.
* Articulation points (Tarjan DFS low-link): a node whose removal (with
  its incident edges) increases the number of connected components.
* Sole-Partial requirements: requirements with exactly one Partial
  control — the true single points of failure, which a degree ranking
  hides (REGULATORY_INTELLIGENCE.md §10, false negatives).
* Conditional dependencies: requirements linked by sharing a triage
  open item (REQUIRES_REVIEW edges to the same enforcement_event node).
* Cascading impacts: via ``graph.impact`` (mapping subgraph, depth 2)
  and ``graph.propagate`` (full graph, unlimited depth) — never
  reimplemented here.

Inputs: the built graph dict (``graph/graph.json`` shape).
Outputs: degree and betweenness rankings for requirements and controls,
articulation points, sole-Partial list, independent obligations,
conditional-dependency groups, and a per-top-requirement explanation
naming its shared controls and dependents.

Explicit assumptions
--------------------
* Partial edges are the dependency edges. None edges record that an item
  was considered and does not help; they are not dependencies.
* The bipartite graph is treated as undirected for centrality: a mapping
  edge is a structural link between a requirement and a control, and
  influence flows both ways along it for the purpose of "what moves
  together".
* Betweenness is computed on the Partial-only bipartite graph.

Known limitations
-----------------
* Betweenness on a bipartite mapping graph measures STRUCTURAL POSITION,
  not legal importance. A requirement can sit on many shortest paths
  because it shares thin Partial mappings with many others, while
  imposing no duty of particular legal weight. Never read a betweenness
  rank as a legal-priority rank.
* "Partial" has no degree (audit §7): a 90%-satisfying Partial and a
  5%-satisfying Partial count identically here.
* Articulation points are computed on the Partial-only graph: removing a
  control means removing its Partial mappings. A requirement that keeps
  a None edge to another control is still uncovered, not rescued.
* The graph is a single snapshot (Nov-Dec 2026); centrality says nothing
  about how the structure will change.

Complexity analysis
-------------------
Brandes betweenness: O(VE) time, O(V + E) space, for unweighted graphs
(V = |R| + |C| = 170, E = 326 Partial edges on the real graph — trivial).
Articulation points (Tarjan DFS low-link): O(V + E) time, O(V) space.
Degree, sole-Partial and conditional-dependency scans: O(V + E).
Cascading impact delegates to ``graph.impact`` / ``graph.propagate``
(BFS, O(V + E)).

Honesty classification: (c) adaptation of an established algorithm.
Change-impact analysis (Bohner & Arnold) and graph centrality (degree,
betweenness, articulation points) are established methods; this module
adapts them to a regulatory bipartite requirement-control graph, as
classified in ``pass6-research-notes.md`` §1 (algorithm 1) and direction
E (Regulatory Dependency Risk). Brandes' algorithm is the standard
O(VE) betweenness method; Tarjan's low-link articulation test is the
standard O(V + E) method. Nothing here is a novel algorithm.
"""

from collections import defaultdict

from graph import impact as graph_impact
from graph import propagate as graph_propagate

from . import common

ALGORITHM_ID = "1"
ALGORITHM_SLUG = "obligation-dependency"
ALGORITHM_NAME = "Obligation Dependency Engine"
CLASSIFICATION = ("(c) adaptation of an established algorithm — "
                  "change-impact analysis (Bohner & Arnold) and graph "
                  "centrality (degree, Brandes betweenness, Tarjan "
                  "articulation points) applied to the regulatory "
                  "bipartite requirement-control graph")


def _undirected_adjacency(req_to_controls, control_to_reqs):
    """Adjacency dict for the undirected bipartite graph."""
    adj = defaultdict(set)
    for req, ctrls in req_to_controls.items():
        for ctrl in ctrls:
            adj[req].add(ctrl)
            adj[ctrl].add(req)
    return {n: sorted(ns) for n, ns in adj.items()}


def brandes_betweenness(adjacency):
    """Brandes betweenness for an unweighted undirected graph.

    ``adjacency``: {node: [neighbours]} (sorted for determinism).
    Returns {node: normalised betweenness in [0, 1]}. Runs in O(VE).
    Isolated nodes score 0.0. For an undirected graph each pair is
    counted once (final values halved) and normalised by
    (n-1)(n-2)/2, the number of unordered node pairs excluding v.
    """
    nodes = sorted(adjacency)
    n = len(nodes)
    betweenness = {v: 0.0 for v in nodes}
    if n < 3:
        return betweenness
    for s in nodes:
        stack = []
        pred = {v: [] for v in nodes}
        sigma = {v: 0 for v in nodes}
        sigma[s] = 1
        dist = {v: -1 for v in nodes}
        dist[s] = 0
        queue = [s]
        head = 0
        while head < len(queue):
            v = queue[head]
            head += 1
            stack.append(v)
            for w in adjacency.get(v, []):
                if dist[w] < 0:
                    dist[w] = dist[v] + 1
                    queue.append(w)
                if dist[w] == dist[v] + 1:
                    sigma[w] += sigma[v]
                    pred[w].append(v)
        delta = {v: 0.0 for v in nodes}
        while stack:
            w = stack.pop()
            for v in pred[w]:
                if sigma[w] > 0:
                    delta[v] += (sigma[v] / sigma[w]) * (1.0 + delta[w])
            if w != s:
                betweenness[w] += delta[w]
    # Undirected: every pair counted twice; halve, then normalise.
    normaliser = (n - 1) * (n - 2) / 2.0
    return {v: (betweenness[v] / 2.0) / normaliser if normaliser else 0.0
            for v in nodes}


def articulation_points(adjacency):
    """Tarjan DFS low-link articulation points of an undirected graph.

    Returns a sorted list of node ids whose removal increases the number
    of connected components. O(V + E). Iterative implementation so deep
    graphs cannot hit the recursion limit.
    """
    nodes = sorted(adjacency)
    disc = {}
    low = {}
    parent = {}
    is_art = set()
    time = [0]

    for start in nodes:
        if start in disc:
            continue
        # Iterative DFS carrying (node, neighbour-index) frames.
        parent[start] = None
        disc[start] = low[start] = time[0]
        time[0] += 1
        children = defaultdict(int)
        stack = [(start, iter(sorted(adjacency.get(start, []))))]
        while stack:
            v, it = stack[-1]
            advanced = False
            for w in it:
                if w not in disc:
                    parent[w] = v
                    children[v] += 1
                    disc[w] = low[w] = time[0]
                    time[0] += 1
                    stack.append((w, iter(sorted(adjacency.get(w, [])))))
                    advanced = True
                    break
                elif w != parent[v]:
                    low[v] = min(low[v], disc[w])
            if advanced:
                continue
            stack.pop()
            p = parent[v]
            if p is not None:
                low[p] = min(low[p], low[v])
                if parent[p] is not None and low[v] >= disc[p]:
                    is_art.add(p)
        if children[start] > 1:
            is_art.add(start)
    return sorted(is_art)


def degree_ranking(req_to_controls, control_to_reqs):
    """Degree centrality for both partitions, normalised by the opposite
    partition size. Returns (req_ranking, control_ranking) sorted by
    (-degree, node id)."""
    n_ctrls = len(control_to_reqs)
    n_reqs = len(req_to_controls)
    req_rank = sorted(
        ((req, len(ctrls), (len(ctrls) / n_ctrls if n_ctrls else 0.0))
         for req, ctrls in req_to_controls.items()),
        key=lambda t: (-t[1], t[0]))
    ctrl_rank = sorted(
        ((ctrl, len(reqs), (len(reqs) / n_reqs if n_reqs else 0.0))
         for ctrl, reqs in control_to_reqs.items()),
        key=lambda t: (-t[1], t[0]))
    return req_rank, ctrl_rank


def explain_requirement(req, req_to_controls, control_to_reqs, graph):
    """Why a requirement is structurally important: its shared controls
    and the dependents reached through them, plus its impact traversal."""
    ctrls = sorted(req_to_controls.get(req, ()))
    shared = [c for c in ctrls if len(control_to_reqs.get(c, ())) > 1]
    exclusive = [c for c in ctrls if len(control_to_reqs.get(c, ())) == 1]
    dependents = sorted({r for c in shared
                         for r in control_to_reqs.get(c, ())
                         if r != req})
    explanation = {
        "requirement": req,
        "controls_partial": len(ctrls),
        "shared_controls": shared,
        "exclusive_controls": exclusive,
        "dependents_via_shared_controls": dependents,
        "dependent_count": len(dependents),
        "text": (
            f"{req} touches {len(ctrls)} Partial control(s); "
            f"{len(shared)} of them are shared with other requirements "
            f"({', '.join(shared) if shared else 'none'}), linking it to "
            f"{len(dependents)} other requirement(s). "
            f"{len(exclusive)} control(s) serve it alone."
        ),
    }
    try:
        imp_all = graph_impact(graph, req)
        imp_part = graph_impact(graph, req,
                                edge_types=("SATISFIES_PART",))
        explanation["impact_all_strengths"] = {
            "total_affected": imp_all["total_affected"],
            "by_type": imp_all["by_type"],
            "by_hop": imp_all["by_hop"],
        }
        explanation["impact_partial_only"] = {
            "total_affected": imp_part["total_affected"],
            "by_type": imp_part["by_type"],
            "by_hop": imp_part["by_hop"],
        }
    except ValueError:
        explanation["impact_all_strengths"] = None
        explanation["impact_partial_only"] = None
    return explanation


def run(graph=None, pkg_root=None, top_n=10):
    """Run the Obligation Dependency Engine on ``graph`` (default: the
    built package graph). Returns a JSON-serialisable dict."""
    graph = graph if graph is not None else common.load_graph(pkg_root)
    req_to_controls, control_to_reqs = common.build_bipartite(
        graph, strengths=("Partial",))
    req_to_controls_all, control_to_reqs_all = common.build_bipartite(
        graph, strengths=None)
    adjacency = _undirected_adjacency(req_to_controls, control_to_reqs)
    # Nodes with no Partial edges still belong to the graph; give them an
    # empty adjacency entry so they appear with centrality 0.0.
    for req in common.requirement_ids(graph):
        adjacency.setdefault(req, [])
    for node in graph.get("nodes", []):
        if node.get("type") == "iso_item":
            adjacency.setdefault(node["id"], [])

    betweenness = brandes_betweenness(adjacency)
    arts = articulation_points(adjacency)
    req_deg, ctrl_deg = degree_ranking(req_to_controls, control_to_reqs)

    nodes = sorted(adjacency)
    betw_rank = sorted(((v, betweenness[v]) for v in nodes),
                       key=lambda t: (-t[1], t[0]))
    req_betw = [(v, b) for v, b in betw_rank
                if v in set(common.requirement_ids(graph))]
    ctrl_betw = [(v, b) for v, b in betw_rank
                 if v.startswith("iso-")]

    # Sole-Partial requirements: exactly one Partial control.
    sole_partial = sorted(req for req, ctrls in req_to_controls.items()
                          if len(ctrls) == 1)
    # Independent obligations: every Partial control serves only them.
    # (Requirements with no Partial at all are listed separately as
    # uncovered — "independent" must not be confused with "uncovered".)
    independent = sorted(
        req for req, ctrls in req_to_controls.items()
        if ctrls and all(len(control_to_reqs.get(c, ())) == 1 for c in ctrls))
    uncovered = sorted(set(common.requirement_ids(graph))
                       - set(req_to_controls))

    # Conditional dependencies: requirements sharing a triage open item.
    by_event = defaultdict(list)
    event_info = {}
    for e in common.edges_by_type(graph, ("REQUIRES_REVIEW",)):
        by_event[e["target"]].append(e["source"])
    for node in graph.get("nodes", []):
        if node.get("type") == "enforcement_event":
            event_info[node["id"]] = {
                "kind": node.get("kind"),
                "title": node.get("title"),
            }
    conditional = []
    for event, reqs in sorted(by_event.items()):
        if len(reqs) > 1:
            conditional.append({
                "open_item": event,
                "kind": event_info.get(event, {}).get("kind"),
                "title": event_info.get(event, {}).get("title"),
                "requirements": sorted(reqs),
                "note": ("These requirements are conditionally linked: if "
                         "the open item resolves, all of them may need "
                         "re-mapping together. This is a triage linkage, "
                         "not a legal dependency."),
            })

    top_reqs = [req for req, _ in req_betw[:top_n]]
    explanations = [explain_requirement(r, req_to_controls, control_to_reqs,
                                        graph) for r in top_reqs]

    # Cascading impact for the top hub (full-graph propagate + mapping impact).
    cascade = None
    if top_reqs:
        hub = top_reqs[0]
        reached = graph_propagate(graph, [hub])
        cascade = {
            "hub": hub,
            "propagate_reach_nodes": len(reached) - 1,
            "propagate_max_hop": max(reached.values()) if reached else 0,
            "note": ("propagate() reaches every node in the graph from "
                     "this hub (count excludes the hub itself); it is the "
                     "conservative full-graph re-check set (all edge "
                     "types, undirected, unlimited depth) and is "
                     "deliberately broad — see graph/README.md."),
        }

    return {
        "algorithm": ALGORITHM_SLUG,
        "name": ALGORITHM_NAME,
        "classification": CLASSIFICATION,
        "data": common.counts_summary(graph),
        "graph_scope": {
            "edge_reading": "Partial mappings only (None rows are evaluated "
                            "non-mappings, not dependencies)",
            "bipartite_nodes": len(adjacency),
            "bipartite_partial_edges": sum(len(v) for v in
                                           req_to_controls.values()),
            "requirements_with_partial": len(req_to_controls),
            "controls_with_partial": len(control_to_reqs),
            "requirements_with_partial_all_strengths":
                len(req_to_controls_all),
        },
        "betweenness": {
            "method": "Brandes BFS accumulation, O(VE), unweighted "
                      "undirected bipartite graph, normalised by "
                      "(n-1)(n-2)/2",
            "caveat": ("Betweenness measures STRUCTURAL POSITION, not "
                       "legal importance. A high rank means the node sits "
                       "on many shortest paths through shared controls; "
                       "it says nothing about the legal weight of the duty."),
            "top_requirements": [{"requirement": v, "betweenness": round(b, 6)}
                                 for v, b in req_betw[:top_n]],
            "top_controls": [{"control": v, "betweenness": round(b, 6)}
                             for v, b in ctrl_betw[:top_n]],
        },
        "degree": {
            "top_requirements": [
                {"requirement": r, "degree": d,
                 "normalised": round(n, 4)} for r, d, n in req_deg[:top_n]],
            "top_controls": [
                {"control": c, "degree": d,
                 "normalised": round(n, 4)} for c, d, n in ctrl_deg[:top_n]],
        },
        "articulation_points": {
            "method": "Tarjan DFS low-link, O(V+E), Partial-only "
                      "undirected bipartite graph",
            "nodes": arts,
            "count": len(arts),
            "note": ("Removing one of these nodes (with its mappings) "
                     "splits the Partial-dependency graph into more "
                     "components. Control articulation points are the "
                     "structural single points of failure."),
        },
        "sole_partial_requirements": {
            "requirements": [
                {"requirement": r,
                 "only_partial_control": sorted(req_to_controls[r])[0]}
                for r in sole_partial],
            "count": len(sole_partial),
            "note": ("Each of these requirements has exactly one Partial "
                     "control: if that control's scope is read "
                     "differently, the requirement loses all Partial "
                     "coverage. Degree ranking hides them."),
        },
        "independent_obligations": {
            "requirements": independent,
            "count": len(independent),
            "note": ("Every Partial control of these requirements serves "
                     "that requirement alone — no shared controls, so no "
                     "structural coupling to other requirements."),
        },
        "uncovered_requirements": {
            "requirements": uncovered,
            "count": len(uncovered),
            "note": ("No Partial mapping at all. Listed separately from "
                     "'independent': uncovered is not independent, it is "
                     "unserved."),
        },
        "conditional_dependencies": conditional,
        "top_requirement_explanations": explanations,
        "cascading_impact_top_hub": cascade,
    }


def benchmark_degree_vs_betweenness(graph=None, pkg_root=None, top_n=10):
    """Baseline comparison: degree-centrality ranking vs betweenness
    ranking on the real graph.

    Degree centrality is the established baseline (REGULATORY
    INTELLIGENCE.md §10 Dependency Concentration already ranks by
    degree). This reports agreement/disagreement between the two
    rankings; it does NOT claim betweenness is superior — the two
    measure different things (local fan-out vs brokerage position).
    Returns overlap counts and the symmetric difference of the top-N sets.
    """
    result = run(graph=graph, pkg_root=pkg_root, top_n=top_n)
    deg_reqs = [e["requirement"] for e in result["degree"]["top_requirements"]]
    bet_reqs = [e["requirement"] for e in
                result["betweenness"]["top_requirements"]]
    deg_ctrls = [e["control"] for e in result["degree"]["top_controls"]]
    bet_ctrls = [e["control"] for e in result["betweenness"]["top_controls"]]
    return {
        "top_n": top_n,
        "requirements": {
            "degree_top": deg_reqs,
            "betweenness_top": bet_reqs,
            "overlap_count": len(set(deg_reqs) & set(bet_reqs)),
            "only_in_degree": sorted(set(deg_reqs) - set(bet_reqs)),
            "only_in_betweenness": sorted(set(bet_reqs) - set(deg_reqs)),
            "same_top_1": bool(deg_reqs and bet_reqs
                               and deg_reqs[0] == bet_reqs[0]),
        },
        "controls": {
            "degree_top": deg_ctrls,
            "betweenness_top": bet_ctrls,
            "overlap_count": len(set(deg_ctrls) & set(bet_ctrls)),
            "only_in_degree": sorted(set(deg_ctrls) - set(bet_ctrls)),
            "only_in_betweenness": sorted(set(bet_ctrls) - set(deg_ctrls)),
            "same_top_1": bool(deg_ctrls and bet_ctrls
                               and deg_ctrls[0] == bet_ctrls[0]),
        },
        "interpretation": (
            "Degree and betweenness agree on the hub set to the extent "
            "shown above. Disagreement is expected: degree rewards local "
            "fan-out, betweenness rewards brokerage between otherwise "
            "separate requirement clusters. Neither ranking is a "
            "legal-priority ranking."),
    }
