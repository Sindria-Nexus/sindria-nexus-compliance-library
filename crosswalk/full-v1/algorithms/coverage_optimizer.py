"""Algorithm 10 — Cross-Jurisdictional Coverage Optimizer (Pass 6, Part 3).

Problem
-------
Given 101 requirements and 69 ISO/IEC 42001 items, which smallest set
of items covers the most requirements across all four jurisdictions,
and what does each additional item buy? The Pass 5 Control Leverage
greedy already answers the unweighted version; this module extends it
with partial coverage, evidence quality, requirement criticality,
per-jurisdiction floors, implementation cost, dependency closure, and
the unresolved gaps — and states every proxy as a proxy.

Formulation (established baseline: greedy set cover — SAY SO)
--------------------------------------------------------------
The core algorithm is GREEDY SET COVER (Johnson 1974; Lovasz 1975;
Chvatal 1979), unchanged: repeatedly pick the set covering the most
not-yet-covered elements. It returns a cover within H_k ~= ln n of
optimal, where n is the size of the largest set (here n <= 13, so the
bound is ln 13 ~= 2.56), and that ln n bound is essentially the best
possible for any polynomial-time algorithm (Dinur & Steurer 2014).
Greedy does NOT find the minimum cover — the Pass 5 catalog documents
22 controls under one tie-break vs 20 under another — and no
multi-objective optimisation is performed here either. What is original
to this package is only the application: the universe is
Partial-covered requirements, the sets are ISO items, and the weights
below are stated priors and proxies, not measurements.

Extensions over Pass 5 greedy:

* Partial coverage only, never Full. The universe is the 88
  requirements with >= 1 Partial mapping; the 13 requirements with no
  Partial are EXCLUDED from coverage and listed as gaps. No
  Partial -> Full conversion is ever performed.
* Evidence quality as a cost weight: each requirement carries its EBI
  (Evidence Burden Index: n_partial + ceil(evidence chars / 500),
  REGULATORY_INTELLIGENCE.md §4). The cost-aware variant scores a
  candidate control by the EBI-weighted value of the requirements it
  newly covers, divided by its cost.
* Requirement criticality: the two-hop blast radius from
  ``graph.engine.impact`` (affected-requirement count, all strengths)
  is used as the criticality proxy — and it is STATE D as a proxy, not
  a legal criticality judgment. A hub requirement counts more than an
  isolated one; nothing here says it matters more in law.
* Jurisdiction floors: a per-framework coverage floor (default 80% of
  each framework's Partial-covered requirements). The trade-off curve
  reports, for each k, the coverage per framework and the first k at
  which each framework reaches its floor. Floors are a policy choice,
  not a legal rule.
* Implementation cost: cost is NOT in the data. The cost proxy is the
  number of DISTINCT evidence artifacts the control's Partial mappings
  cite (``Evidence_Examples`` split on ``;``), plus the Compliance
  Friction effort term (see below). The proxy is STATE D as a proxy.
* Compliance Friction (CFS) folded in as the effort term: CFS(req) =
  ln(1 + n_partial) + n_none + n_open_items + n_future_phase_dates
  (REGULATORY_INTELLIGENCE.md, designed). The RI doc blocked CFS on
  ``n_open_items`` not existing per requirement; that blocker is
  RESOLVED here by the Pass 6 graph's OPEN_ITEMS attribution table,
  which maps open items to requirements — so CFS is now computable,
  and the per-control effort term is the mean CFS over the requirements
  it covers. ``n_future_phase_dates`` is 1 when the requirement's
  Effective_Date is after the reference date, else 0 (one date per row).
* Dependency relationships: a control's prerequisites must be selected
  with it. Prerequisites are read from the graph's DEPENDS_ON edges
  between iso_item nodes. On this data there are NONE (DEPENDS_ON
  edges run requirement -> source and framework -> jurisdiction), so
  the prerequisite closure is empty and the output says so; the
  closure mechanism itself is implemented generically, detects cycles,
  and is exercised on synthetic input in the tests.
* Unresolved gaps: requirements with no Partial mapping (13) are
  excluded from coverage and listed as gaps with their framework.
* Mandatory obligations: ALL requirements are treated as mandatory
  unless marked otherwise — stated assumption. No requirement in the
  data is marked optional.

Outputs
-------
``run()`` returns a JSON-serialisable dict: the plain-greedy selected
set (Pass 5 reproduction), the cost-aware selected set, the naive
frequency-ranking benchmark, the coverage-vs-completeness trade-off
curve (coverage at k = 1..N for each variant, with per-framework
coverage), the floor-attainment table, the prerequisite closure report,
the gap list, and the disclaimer.

NEVER imply optimized coverage means legal compliance. The docstring
says so, the output says so: every covered requirement is covered
PARTIALLY, every Partial leaves a Gap, and a covered requirement is
not a satisfied duty.

Assumptions
-----------
* First-appearance tie-break for plain greedy (CA, EU, NIST, CO row
  order), reproducing Pass 5; control-id tie-break for the cost-aware
  variant (documented, deterministic).
* Framework weights for the CLS-style value: binding law (CA, EU, CO)
  1.0, voluntary guidance (NIST) 0.5 — a stated prior, not a measurement.
* Cost proxy = distinct evidence artifacts + mean CFS; both are
  transparent proxies for implementation effort, not measured cost.

Limitations
-----------
* Greedy is an approximation (ln n bound above); the selected set is
  not proven minimal.
* EBI measures evidence volume, not quality (RI §4); blast radius
  measures structural centrality, not legal importance; artifact count
  measures citation volume, not implementation cost. All three proxies
  can mislead in the same direction (a thin, widely-cited Partial looks
  cheap and valuable).
* Floors are policy; a floor met in Partial coverage is still Partial.

Complexity
----------
O(C * U) per greedy pass for C controls and U universe requirements
(69 x 88 here), times the number of variants; the trade-off curve is
read off the greedy order, O(N). Prerequisite closure is O(C + E).

Honesty classification
-----------------------
(d) Established baseline for the core algorithm (greedy set cover,
Chvatal 1979, ln n bound); (b) original implementation of a known idea
for the application (the universe/sets/weights/proxies as applied to
this crosswalk). The "optimizer" framing overstates it: greedy does
not find the minimum cover, and the cost-aware variant is a
cost-effectiveness heuristic, not an optimiser.
"""

import math
from datetime import date
from pathlib import Path
from . import common

ALGORITHM = {
    "id": "10",
    "name": "Cross-Jurisdictional Coverage Optimizer",
    "classification": "established baseline: greedy set cover (Chvatal 1979)",
}

__all__ = ["ALGORITHM", "run", "greedy_cover", "naive_frequency_cover",
           "prerequisite_closure", "compliance_friction"]

FRAMEWORK_WEIGHTS = {"CA": 1.0, "EU": 1.0, "NIST": 0.5, "CO": 1.0}
FRAMEWORKS = ("CA", "EU", "NIST", "CO")
# Requirements CSVs carry full framework names; everything below uses codes.
FW_CODE = {"California": "CA", "EU AI Act": "EU", "NIST AI RMF": "NIST",
           "Colorado": "CO"}


def _fw_code(name):
    """Framework code for a full name; codes pass through unchanged."""
    return FW_CODE.get(name, name)
# Package reference date (see volatility_forecasting.py).
REFERENCE_DATE = date(2026, 12, 4)


# ---------------------------------------------------------------- data load
def _find_pkg_root(start=None):
    here = Path(start).resolve() if start else Path(__file__).resolve().parent
    for cand in [here, *here.parents]:
        if (cand / "graph" / "graph.json").exists() and \
                (cand / "california-preview" / "data").exists():
            return cand
    return Path(__file__).resolve().parent.parent


def _load(pkg_root, requirements=None, mappings=None):
    import csv
    reqs = {}
    if requirements is not None:
        for r in requirements:
            reqs[r["Req_ID"]] = dict(r)
    else:
        for rel in ("california-preview/data/ca_requirements.csv",
                    "eu-ai-act/data/eu_requirements.csv",
                    "nist-ai-rmf/data/nist_requirements.csv",
                    "colorado/data/co_requirements.csv"):
            path = Path(pkg_root) / rel
            if not path.exists():
                continue
            common.check_csv_size(path)
            with open(path, newline="", encoding="utf-8") as fh:
                for row in csv.DictReader(fh):
                    reqs[row["Req_ID"]] = row
    maps = []
    if mappings is not None:
        maps = [dict(r) for r in mappings]
    else:
        for rel in ("california-preview/data/ca_mappings.csv",
                    "eu-ai-act/data/eu_mappings.csv",
                    "nist-ai-rmf/data/nist_mappings.csv",
                    "colorado/data/co_mappings.csv"):
            path = Path(pkg_root) / rel
            if not path.exists():
                continue
            common.check_csv_size(path)
            with open(path, newline="", encoding="utf-8") as fh:
                maps.extend(csv.DictReader(fh))
    return reqs, maps


def _load_open_items(pkg_root):
    try:
        if str(pkg_root) not in __import__("sys").path:
            __import__("sys").path.insert(0, str(pkg_root))
        from graph.schema import OPEN_ITEMS
        by_req = {}
        for item in OPEN_ITEMS:
            for rid in item.get("requirements", []):
                by_req.setdefault(rid, []).append(item)
        return by_req
    except Exception:
        return {}


def _parse(dstr):
    try:
        return date.fromisoformat((dstr or "").strip())
    except ValueError:
        return None


def _impact_counts(pkg_root, reqs, maps):
    """Two-hop affected count per requirement (graph.impact, else CSV).

    Primary: ``graph.engine.impact`` (mapping subgraph, max_depth 2),
    requirement-type count only, excluding the requirement itself.
    Fallback (graph unavailable, or a requirement missing from the
    graph): the same traversal computed from the mappings CSVs
    (requirement -> controls -> requirements sharing them), also
    excluding the requirement itself. The two agree exactly on the
    package data (validated Phase 6, Pass 7.2).

    NOTE (Phase 6 fix): the previous implementation called
    ``graph_impact(rid)`` — wrong arity (engine.impact takes
    (graph, node_id)) and read a non-existent
    ["all_strengths"]["affected_count"] key — so the graph branch
    always raised, the exception was swallowed, and the CSV fallback
    ran instead. The fallback also counted the requirement itself,
    so its counts ran one higher than graph.impact's convention.
    Both are corrected here; the graph branch is now the primary.
    """
    out = {}
    try:
        from graph import impact as graph_impact
        graph = common.load_graph(pkg_root)
        for rid in reqs:
            try:
                out[rid] = graph_impact(graph, rid)["by_type"].get(
                    "requirement", 0)
            except Exception:
                out[rid] = None
    except Exception:
        out = {}
    if not out or any(v is None for v in out.values()):
        # CSV fallback for whatever the graph path missed.
        ctrl_to_reqs, req_to_ctrls = {}, {}
        for r in maps:
            ctrl_to_reqs.setdefault(r["Control_ID"], set()).add(r["Req_ID"])
            req_to_ctrls.setdefault(r["Req_ID"], set()).add(r["Control_ID"])
        for rid in reqs:
            if out.get(rid) is not None:
                continue
            affected = {o for c in req_to_ctrls.get(rid, set())
                        for o in ctrl_to_reqs.get(c, set())}
            affected.discard(rid)
            out[rid] = len(affected)
    return out


def _load_prerequisites(pkg_root):
    """Prerequisite map control -> set(controls) from graph DEPENDS_ON
    edges between iso_item nodes. Empty on this data (see docstring)."""
    prereq = {}
    try:
        if str(pkg_root) not in __import__("sys").path:
            __import__("sys").path.insert(0, str(pkg_root))
        from graph import load_graph
        graph = load_graph(str(Path(pkg_root) / "graph" / "graph.json"))
        nodes = {n["id"]: n for n in graph["nodes"]}
        for e in graph["edges"]:
            if e["type"] != "DEPENDS_ON":
                continue
            s, t = nodes.get(e["source"], {}), nodes.get(e["target"], {})
            if s.get("type") == "iso_item" and t.get("type") == "iso_item":
                prereq.setdefault(s["control_id"], set()).add(
                    t["control_id"])
    except Exception:
        pass
    return prereq


# ------------------------------------------------------------ friction (CFS)
def compliance_friction(req, n_partial, n_none, n_open_items, ref):
    """CFS(req) = ln(1 + n_partial) + n_none + n_open_items +
    n_future_phase_dates. n_future_phase_dates is 1 when the
    requirement's Effective_Date is after the reference date, else 0.
    (RI design; the n_open_items blocker is resolved by the graph's
    OPEN_ITEMS table — see module docstring.)"""
    eff = _parse(req.get("Effective_Date"))
    future = 1 if (eff is not None and eff > ref) else 0
    return round(math.log(1 + n_partial) + n_none + n_open_items + future, 3)


# -------------------------------------------------------------- set cover
def greedy_cover(coverage, order, value=None, cost=None):
    """Greedy marginal set cover over ``coverage`` (control -> set of
    universe elements). ``order`` is the deterministic tie-break order.
    With ``value``/``cost`` given, picks max marginal value / cost
    (cost-aware variant); otherwise max marginal gain. Returns the
    ordered pick list with cumulative coverage after each pick."""
    universe = set().union(*coverage.values()) if coverage else set()
    uncovered = set(universe)
    remaining = list(order)
    picks = []
    while uncovered and remaining:
        best, best_key = None, None
        for cid in remaining:
            gain = coverage[cid] & uncovered
            if value is not None and cost is not None:
                key = (sum(value.get(e, 1) for e in gain) / cost[cid]
                       if cost.get(cid) else 0.0)
            else:
                key = float(len(gain))
            if best_key is None or key > best_key:
                best, best_key = cid, key
        gain = coverage[best] & uncovered
        uncovered -= gain
        remaining.remove(best)
        picks.append({"control": best, "marginal_gain": len(gain),
                      "newly_covered": sorted(gain),
                      "cumulative_covered": len(universe) - len(uncovered),
                      "cumulative_pct": round(
                          100 * (len(universe) - len(uncovered))
                          / len(universe), 1) if universe else 0.0})
    return picks, universe


def naive_frequency_cover(coverage, order):
    """Benchmark: controls sorted by total Partial count descending
    (frequency ranking), taken in that order until the universe is
    covered. No marginal reasoning — the naive baseline greedy improves
    on."""
    ranked = sorted(order, key=lambda c: (-len(coverage[c]), c))
    universe = set().union(*coverage.values()) if coverage else set()
    covered, picks = set(), []
    for cid in ranked:
        if len(covered) >= len(universe):
            break
        gain = coverage[cid] - covered
        covered |= gain
        picks.append({"control": cid, "marginal_gain": len(gain),
                      "cumulative_covered": len(covered),
                      "cumulative_pct": round(100 * len(covered)
                                              / len(universe), 1)
                      if universe else 0.0})
    return picks, universe


def prerequisite_closure(selected, prereq_map):
    """Close ``selected`` under prerequisites: every prerequisite of a
    selected control is selected too (transitively). Returns
    (closed_set, cycles) where cycles lists prerequisite cycles found
    (reported, never looped forever)."""
    closed = set(selected)
    cycles = []
    visiting = set()

    def visit(node, path):
        if node in visiting:
            cycles.append(list(path[path.index(node):]) + [node])
            return
        visiting.add(node)
        path.append(node)
        for pre in sorted(prereq_map.get(node, set())):
            closed.add(pre)
            visit(pre, path)
        path.pop()
        visiting.discard(node)

    for node in sorted(selected):
        visit(node, [])
    return closed, cycles


# ------------------------------------------------------------------- run
def run(graph_path=None, requirements=None, mappings=None, pkg_root=None,
        reference_date=None, floor_pct=0.8, prerequisites=None, **kwargs):
    """Run the Cross-Jurisdictional Coverage Optimizer."""
    if pkg_root is None:
        pkg_root = _find_pkg_root(
            Path(graph_path).parent.parent if graph_path else None)
    reqs, maps = _load(pkg_root, requirements=requirements, mappings=mappings)
    open_items = _load_open_items(pkg_root)
    if reference_date:
        ref = date.fromisoformat(reference_date)
    else:
        ref = REFERENCE_DATE
    # Universe: Partial-covered requirements only. Gaps: the rest.
    coverage = {}            # control -> {(fw, req)} Partial only
    first_seen = []
    seen = set()
    artifacts = {}           # control -> distinct evidence artifacts
    per_req_partial, per_req_none = {}, {}
    ebi_chars = {}
    for r in maps:
        rid = r["Req_ID"]
        if r.get("Match_Strength") == "Partial":
            per_req_partial[rid] = per_req_partial.get(rid, 0) + 1
            ebi_chars[rid] = ebi_chars.get(rid, 0) + \
                len(r.get("Evidence_Examples") or "")
            fw = _fw_code(reqs.get(rid, {}).get("Framework", "?"))
            coverage.setdefault(r["Control_ID"], set()).add((fw, rid))
            if r["Control_ID"] not in seen:
                seen.add(r["Control_ID"])
                first_seen.append(r["Control_ID"])
            arts = artifacts.setdefault(r["Control_ID"], set())
            for frag in (r.get("Evidence_Examples") or "").split(";"):
                frag = frag.strip()
                if frag:
                    arts.add(frag.lower())
        elif r.get("Match_Strength") == "None":
            per_req_none[rid] = per_req_none.get(rid, 0) + 1
    universe = set().union(*coverage.values()) if coverage else set()
    gaps = sorted([{"requirement": rid,
                    "framework": _fw_code(reqs[rid].get("Framework")),
                    "reason": "no Partial mapping; excluded from coverage"}
                   for rid in reqs if (_fw_code(reqs[rid].get("Framework")), rid)
                   not in universe],
                  key=lambda g: g["requirement"])
    # EBI per requirement (evidence-quality weight) + CFS per requirement.
    ebi = {}
    cfs = {}
    for (fw, rid) in universe:
        n_p = per_req_partial.get(rid, 0)
        ebi[(fw, rid)] = n_p + math.ceil(ebi_chars.get(rid, 0) / 500)
        cfs[(fw, rid)] = compliance_friction(
            reqs[rid], n_p, per_req_none.get(rid, 0),
            len(open_items.get(rid, [])), ref)
    # Criticality proxy: two-hop blast radius per requirement.
    impact_counts = _impact_counts(pkg_root, reqs, maps)
    value = {}
    for (fw, rid) in universe:
        value[(fw, rid)] = (
            FRAMEWORK_WEIGHTS.get(fw, 1.0)
            * (1 + math.log(1 + (impact_counts.get(rid) or 0))))
    # Cost proxy per control: distinct artifacts + mean CFS effort term.
    cost, cost_detail = {}, {}
    for ctrl, elems in coverage.items():
        mean_cfs = round(sum(cfs[e] for e in elems) / len(elems), 3) \
            if elems else 0.0
        n_art = len(artifacts.get(ctrl, set()))
        cost[ctrl] = n_art + mean_cfs
        cost_detail[ctrl] = {"distinct_evidence_artifacts": n_art,
                             "mean_friction_cfs": mean_cfs,
                             "combined_cost": round(n_art + mean_cfs, 3)}
    # Plain greedy (Pass 5 reproduction: first-appearance tie-break).
    plain_picks, _ = greedy_cover(coverage, first_seen)
    # Cost-aware greedy: max EBI/blast-radius-weighted marginal value
    # per unit cost; tie-break by control id.
    wvalue = {(fw, rid): value[(fw, rid)] * ebi[(fw, rid)]
              for (fw, rid) in universe}
    aware_order = sorted(coverage, key=lambda c: c)
    aware_picks, _ = greedy_cover(coverage, aware_order, value=wvalue,
                                  cost=cost)
    # Naive frequency benchmark.
    naive_picks, _ = naive_frequency_cover(coverage, list(coverage))
    # Trade-off curve: coverage at k = 1..N for each variant, with
    # per-framework coverage.
    def curve(picks):
        out = []
        covered = set()
        for k, p in enumerate(picks, start=1):
            covered |= coverage[p["control"]]
            by_fw = {}
            for fw in FRAMEWORKS:
                fw_total = len([e for e in universe if e[0] == fw])
                fw_cov = len([e for e in covered if e[0] == fw])
                by_fw[fw] = {"covered": fw_cov, "total": fw_total,
                             "pct": round(100 * fw_cov / fw_total, 1)
                             if fw_total else 0.0}
            out.append({"k": k, "control": p["control"],
                        "covered": len(covered),
                        "pct": round(100 * len(covered) / len(universe), 1)
                        if universe else 0.0,
                        "per_framework": by_fw})
        return out
    curves = {"plain_greedy": curve(plain_picks),
              "cost_aware_greedy": curve(aware_picks),
              "naive_frequency": curve(naive_picks)}
    # Floor attainment: first k where each framework reaches floor_pct.
    floors = {}
    for name, cur in curves.items():
        floors[name] = {}
        for fw in FRAMEWORKS:
            fw_total = len([e for e in universe if e[0] == fw])
            target = math.ceil(floor_pct * fw_total)
            hit = next((row["k"] for row in cur
                        if row["per_framework"][fw]["covered"] >= target),
                       None)
            floors[name][fw] = {"floor_pct": floor_pct,
                                "target_requirements": target,
                                "total": fw_total,
                                "first_k_reaching_floor": hit}
    # Prerequisites.
    prereq_map = prerequisites if prerequisites is not None \
        else _load_prerequisites(pkg_root)
    selected = {p["control"] for p in aware_picks}
    closed, cycles = prerequisite_closure(selected, prereq_map)
    return {
        "algorithm": ALGORITHM,
        "reference_date": ref.isoformat(),
        "universe_partial_covered_requirements": len(universe),
        "controls_with_partial": len(coverage),
        "gaps_no_partial": gaps,
        "gap_count": len(gaps),
        "assumption_mandatory": "All requirements are treated as "
                                "mandatory unless marked otherwise; no "
                                "requirement in the data is marked optional.",
        "plain_greedy": {
            "controls_to_full_coverage": len(plain_picks),
            "picks": plain_picks,
            "coverage_at_k5": plain_picks[4]["cumulative_covered"]
                              if len(plain_picks) >= 5 else None,
            "coverage_at_k8": plain_picks[7]["cumulative_covered"]
                              if len(plain_picks) >= 8 else None},
        "cost_aware_greedy": {
            "controls_to_full_coverage": len(aware_picks),
            "picks": aware_picks,
            "cost_detail": cost_detail},
        "naive_frequency_benchmark": {
            "controls_to_full_coverage": len(naive_picks),
            "picks": naive_picks,
            "coverage_at_k5": naive_picks[4]["cumulative_covered"]
                              if len(naive_picks) >= 5 else None,
            "coverage_at_k8": naive_picks[7]["cumulative_covered"]
                              if len(naive_picks) >= 8 else None},
        "benchmark_comparison": {
            "greedy_vs_naive_controls_to_full_cover": {
                "plain_greedy": len(plain_picks),
                "cost_aware_greedy": len(aware_picks),
                "naive_frequency": len(naive_picks)},
            "note": "Greedy set cover is within ln n of optimal "
                    "(n = largest set size); naive frequency ranking has "
                    "no such bound."},
        "trade_off_curve": curves,
        "floor_attainment": floors,
        "prerequisites": {
            "prerequisite_edges_found": sum(len(v) for v in
                                            prereq_map.values()),
            "closure_added": sorted(closed - selected),
            "cycles_detected": cycles,
            "note": "No control-to-control DEPENDS_ON edges exist in "
                    "this graph (DEPENDS_ON runs requirement -> source "
                    "and framework -> jurisdiction), so the prerequisite "
                    "closure is empty on the real data. The mechanism is "
                    "implemented generically and cycle-safe.",
        },
        "proxies_declared": {
            "criticality": "Two-hop blast radius (impact affected count) "
                           "is a structural-centrality proxy, NOT a legal "
                           "criticality judgment.",
            "cost": "Distinct evidence-artifact count + mean CFS is a "
                    "transparent proxy for implementation cost; cost is "
                    "NOT in the data.",
            "evidence_quality": "EBI measures evidence volume (count + "
                                "character volume), not quality.",
        },
        "disclaimer": "Optimized coverage means PARTIAL coverage only. "
                      "Every covered requirement still leaves a Gap, and "
                      "a covered requirement is NOT a satisfied duty. "
                      "This output must NEVER be read as legal compliance.",
    }


if __name__ == "__main__":
    import json
    print(json.dumps(run(), indent=2))
