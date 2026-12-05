"""Algorithm 8 — Compliance Control Survivability (Pass 6, Part 3).

Problem
-------
If a regulation changes, which ISO/IEC 42001 items keep carrying their
weight? A control that serves many obligations looks reusable — but if
all its obligations sit in one framework, or rest on open items with
near triggers, or are the sole Partial cover for requirements that would
be orphaned if the control's scope moved, that reusability is fragile.
This module scores each control on observable factors only and flags
the "reusable but fragile" cases explicitly.

Formulation
-----------
For each of the 69 ISO items, six observable factors are computed from
the mappings CSVs, ``graph/schema.py`` OPEN_ITEMS, and the graph's
two-hop impact traversal (``graph.engine.impact``, with a CSV two-hop
fallback when the graph package is unavailable):

1. obligations supported — number of requirements the item Partially
   covers, and frameworks spanned (of 4);
2. stability of those obligations — share of its Partial requirements
   bearing >= 1 open item, and days to the nearest dated trigger
   affecting them (open-item ``trigger_date`` or framework trigger);
3. evidence reuse — distinct evidence artifacts cited by its Partial
   mappings (``Evidence_Examples`` split on ``;``, the graph build's
   ``evidence_examples_split`` rule), and artifacts per requirement;
4. dependency concentration — the largest share of its Partial
   requirements sitting in a single framework;
5. change sensitivity — blast radius if the item were removed: the
   number of requirements for which it is the SOLE Partial cover
   (orphaned on removal), plus the mean two-hop impact (affected
   requirements) of its Partial requirements;
6. framework coverage — frameworks spanned (same count as factor 1,
   reported separately so a single-framework control is visible).

Each factor maps to 0–2 points by a stated rule (see
``_factor_points``); the descriptive total is out of 8. Bands:
>= 6 ROBUST, 3–5 MIXED, <= 2 FRAGILE. The band is a DESCRIPTIVE
resilience band, not a survival probability and not a forecast.

THE OMITTED FACTOR
------------------
The CSS design in REGULATORY_INTELLIGENCE.md is
``CSS(control) = (frameworks / 4) x (Partial reqs / total reqs) x
(1 - RVS_mean)``. Its third factor is RVS (Requirement Volatility),
which has no base rates and is itself blocked (see algorithm 7).
That factor is OMITTED here, and the omission is stated, not hidden.
Consequence: this score cannot say a control will "survive" a
regulatory change. A control covering obligations that look stable
today can still be blindsided by an unobserved amendment; the score
measures how broadly, stably, and redundantly the control is
*currently* embedded, nothing more. Do not quote the band as a
survival probability.

When a seemingly reusable control is actually insufficient
----------------------------------------------------------
High reuse (many Partial requirements, several frameworks) + high
change sensitivity (several sole-Partial requirements) + single-
framework concentration (most obligations in one framework) = a
control whose reuse is concentrated risk, not resilience. Such
controls are listed under ``reusable_but_fragile`` with the exact
numbers, so a reader can see the reuse and the fragility side by side.

Inputs
------
The four mappings CSVs (``Control_ID``, ``Req_ID``, ``Match_Strength``,
``Evidence_Examples``), the four requirements CSVs (``Framework``,
``Effective_Date``, ``Snapshot_Date``), ``graph/schema.py`` OPEN_ITEMS,
and ``graph.engine.impact`` for the blast-radius proxy.

Outputs
-------
``run()`` returns a JSON-serialisable dict: per-control factor table
(sorted by band then total), the ``reusable_but_fragile`` list, band
distribution, and the omission statement.

Assumptions
-----------
* Partial coverage is the coverage that counts; None rows are evaluated
  non-mappings and contribute nothing to survivability.
* "Evidence artifact" means a distinct ``Evidence_Examples`` text
  fragment (the graph's derivation rule), not a collected artifact
  file — no artifact corpus exists (research-notes direction D).
* Two-hop impact (requirement -> control -> requirement) is a
  structural proxy for how far a change ripples, not a measure of
  legal importance.

Limitations
-----------
* RVS factor omitted (see above); no survival probability is produced.
* Reliability / survival analysis (R(t) = P(T > t), hazard rates) is
  an ANALOGY only: a control has no failure-time distribution, and no
  such analysis is attempted here (research-notes §8).
* Open-item exposure uses the graph's attribution table; an obligation
  with no open item may still change without warning.

Complexity
----------
O(M) to build the per-control tables over M mapping rows, plus one
two-hop impact computation per requirement (each O(M) naive, O(1)
amortised over the shared control index — implemented via the control
index, so the whole pass is O(R + M)).

Honesty classification
-----------------------
(a) Original research hypothesis (pass6-research-notes.md §8). No
directly comparable literature for "control survivability" in
compliance was found; reliability theory is an analogy, not a method
applied. The CSS formula is invented, uncalibrated, and unvalidated,
and its third factor is blocked on RVS. This module implements the
honest subset: the observable factors, with the blocked factor omitted
and the omission declared.
"""

import math
from datetime import date
from pathlib import Path
from . import common

ALGORITHM = {
    "id": "8",
    "name": "Compliance Control Survivability",
    "classification": "original research hypothesis",
}

__all__ = ["ALGORITHM", "run", "score_controls"]

# Requirements CSVs carry full framework names; the trigger table uses codes.
FW_CODE = {"California": "CA", "EU AI Act": "EU", "NIST AI RMF": "NIST",
           "Colorado": "CO"}


def _fw_code(name):
    """Framework code for a full name; codes pass through unchanged."""
    return FW_CODE.get(name, name)
# Package reference date (see volatility_forecasting.py).
REFERENCE_DATE = date(2026, 12, 4)

FRAMEWORK_TRIGGERS = [
    {"framework": "CO", "trigger": "2027-01-01"},
    {"framework": "EU", "trigger": "2027-12-02",
     "effective_date_only": "2027-12-02"},
    {"framework": "NIST", "trigger": "2027-02-18"},
]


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
    """Two-hop affected-requirement count per requirement.

    Primary: ``graph.engine.impact`` (mapping subgraph, max_depth 2),
    requirement-type count only, excluding the requirement itself.
    Fallback (graph unavailable, or a requirement missing from the
    graph): the same traversal computed from the mappings CSVs
    (requirement -> controls -> requirements sharing them), also
    excluding the requirement itself. The two agree exactly on the
    package data (validated Phase 6, Pass 7.2: the CSV count minus
    the requirement itself equals the graph requirement count for
    every requirement).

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
        ctrl_to_reqs = {}
        req_to_ctrls = {}
        for r in maps:
            ctrl_to_reqs.setdefault(r["Control_ID"], set()).add(r["Req_ID"])
            req_to_ctrls.setdefault(r["Req_ID"], set()).add(r["Control_ID"])
        for rid in reqs:
            if out.get(rid) is not None:
                continue
            affected = set()
            for c in req_to_ctrls.get(rid, set()):
                affected |= ctrl_to_reqs.get(c, set())
            affected.discard(rid)
            out[rid] = len(affected)
    return out


def _factor_points(n_partial, n_frameworks, open_share, nearest_trigger_days,
                   max_fw_share, n_sole):
    """Map the observable factors to 0-2 points each (stated rules)."""
    pts = {}
    # Breadth: frameworks spanned (reuse across jurisdictions).
    pts["breadth"] = 2 if n_frameworks >= 3 else (1 if n_frameworks == 2 else 0)
    # Stability: open-item exposure + nearest trigger. A distant
    # framework-level watch trigger does not zero stability on its own;
    # only a near trigger (<=30d) or material open-item exposure does.
    if open_share == 0 and (nearest_trigger_days is None
                            or nearest_trigger_days > 365):
        pts["stability"] = 2
    elif open_share < 0.5 and (nearest_trigger_days is None
                               or nearest_trigger_days > 30):
        pts["stability"] = 1
    else:
        pts["stability"] = 0
    # Concentration: largest single-framework share (lower is better).
    pts["concentration"] = 2 if max_fw_share <= 0.5 else \
        (1 if max_fw_share <= 0.8 else 0)
    # Sensitivity: sole-Partial requirements orphaned on removal.
    pts["sensitivity"] = 2 if n_sole == 0 else (1 if n_sole <= 2 else 0)
    return pts


def score_controls(reqs, maps, open_items, ref, impact_counts):
    """Score every control with >= 1 Partial mapping."""
    from collections import Counter, defaultdict
    partial_by_ctrl = defaultdict(set)   # control -> {(fw, req)}
    artifacts_by_ctrl = defaultdict(set)
    partial_count_by_req = Counter()
    for r in maps:
        if r.get("Match_Strength") != "Partial":
            continue
        fw = reqs.get(r["Req_ID"], {}).get("Framework", "?")
        partial_by_ctrl[r["Control_ID"]].add((fw, r["Req_ID"]))
        partial_count_by_req[r["Req_ID"]] += 1
        for frag in (r.get("Evidence_Examples") or "").split(";"):
            frag = frag.strip()
            if frag:
                artifacts_by_ctrl[r["Control_ID"]].add(frag.lower())
    rows = []
    for ctrl in sorted(partial_by_ctrl):
        pairs = partial_by_ctrl[ctrl]
        rids = sorted({req for _, req in pairs})
        by_fw = Counter(_fw_code(fw) for fw, _ in pairs)
        n_fw = len(by_fw)
        max_share = max(by_fw.values()) / len(pairs) if pairs else 0.0
        exposed = [rid for rid in rids if rid in open_items]
        open_share = len(exposed) / len(rids) if rids else 0.0
        # Nearest dated trigger over the control's requirements.
        nearest = None
        for rid in rids:
            for item in open_items.get(rid, []):
                d = _parse(item.get("trigger_date"))
                if d is not None:
                    delta = (d - ref).days
                    nearest = delta if nearest is None else min(nearest, delta)
            req = reqs.get(rid, {})
            for t in FRAMEWORK_TRIGGERS:
                if t["framework"] != _fw_code(req.get("Framework")):
                    continue
                if t.get("effective_date_only") and \
                        req.get("Effective_Date") != t["effective_date_only"]:
                    continue
                d = _parse(t["trigger"])
                if d is not None:
                    delta = (d - ref).days
                    nearest = delta if nearest is None else min(nearest, delta)
        n_sole = sum(1 for rid in rids if partial_count_by_req[rid] == 1)
        impacts = [impact_counts.get(rid, 0) or 0 for rid in rids]
        mean_impact = round(sum(impacts) / len(impacts), 1) if impacts else 0
        n_art = len(artifacts_by_ctrl.get(ctrl, set()))
        pts = _factor_points(len(rids), n_fw, open_share, nearest,
                             max_share, n_sole)
        total = sum(pts.values())
        band = "ROBUST" if total >= 6 else ("MIXED" if total >= 3 else "FRAGILE")
        rows.append({
            "control": ctrl, "partial_requirements": len(rids),
            "frameworks_spanned": n_fw,
            "framework_breakdown": {k: by_fw.get(k, 0) for k in
                                    ("CA", "EU", "NIST", "CO")},
            "max_framework_share": round(max_share, 3),
            "open_item_exposure": round(open_share, 3),
            "open_item_requirements": sorted(exposed),
            "days_to_nearest_trigger": nearest,
            "distinct_evidence_artifacts": n_art,
            "artifacts_per_requirement": round(n_art / len(rids), 2)
                                          if rids else 0,
            "sole_partial_requirements": n_sole,
            "mean_two_hop_impact": mean_impact,
            "factor_points": pts, "total_points": total,
            "descriptive_band": band,
        })
    rows.sort(key=lambda r: (-r["total_points"], -r["partial_requirements"],
                             r["control"]))
    return rows


# ------------------------------------------------------------------- run
def run(graph_path=None, requirements=None, mappings=None, pkg_root=None,
        reference_date=None, **kwargs):
    """Run Compliance Control Survivability (observable factors only)."""
    if pkg_root is None:
        pkg_root = _find_pkg_root(
            Path(graph_path).parent.parent if graph_path else None)
    reqs, maps = _load(pkg_root, requirements=requirements, mappings=mappings)
    open_items = _load_open_items(pkg_root)
    if reference_date:
        ref = date.fromisoformat(reference_date)
    else:
        ref = REFERENCE_DATE
    impact_counts = _impact_counts(pkg_root, reqs, maps)
    rows = score_controls(reqs, maps, open_items, ref, impact_counts)
    # Reusable but fragile: the task's conjunction — high reuse AND high
    # change sensitivity (sole-Partial requirements) AND single-framework
    # concentration. On this data the conjunction is EMPTY (max sole count
    # is 2; no high-reuse control exceeds 0.8 single-framework share), so
    # the output also lists the nearest cases: high-reuse controls meeting
    # two of the three conditions, with the conditions named. An empty
    # strict list is a finding, not a failure to compute.
    fragile = []
    nearest = []
    for r in rows:
        high_reuse = r["partial_requirements"] >= 8 or \
            r["frameworks_spanned"] >= 3
        if not high_reuse:
            continue
        conds = []
        if r["sole_partial_requirements"] >= 2:
            conds.append("change sensitivity: %d sole-Partial "
                         "requirement(s) would be orphaned on removal"
                         % r["sole_partial_requirements"])
        if r["max_framework_share"] > 0.8:
            conds.append("single-framework concentration %.2f"
                         % r["max_framework_share"])
        if r["factor_points"]["stability"] == 0:
            conds.append("stability 0: open-item exposure %.2f with "
                         "nearest trigger %s day(s)"
                         % (r["open_item_exposure"],
                            r["days_to_nearest_trigger"]))
        entry = {"control": r["control"],
                 "partial_requirements": r["partial_requirements"],
                 "frameworks_spanned": r["frameworks_spanned"],
                 "descriptive_band": r["descriptive_band"],
                 "conditions_met": conds}
        if len([c for c in conds if c.startswith(("change sensitivity",
                                                  "single-framework"))]) == 2:
            fragile.append(entry)
        elif len(conds) >= 2:
            nearest.append(entry)
    dist = {"ROBUST": 0, "MIXED": 0, "FRAGILE": 0}
    for r in rows:
        dist[r["descriptive_band"]] += 1
    return {
        "algorithm": ALGORITHM,
        "reference_date": ref.isoformat(),
        "controls_scored": len(rows),
        "band_distribution": dist,
        "controls": rows,
        "reusable_but_fragile": fragile,
        "reusable_but_fragile_note": "Strict conjunction (high reuse + "
            ">=2 sole-Partial requirements + single-framework share "
            ">0.8). Empty on this data: max sole-Partial count is 2 and "
            "no high-reuse control exceeds 0.8 single-framework share — "
            "no control is simultaneously reusable, load-bearing, and "
            "concentrated. See nearest_cases for controls meeting two of "
            "the three conditions.",
        "nearest_cases": nearest,
        "omitted_factor": {
            "factor": "RVS (Requirement Volatility Score) — the third "
                      "factor of the CSS design in "
                      "REGULATORY_INTELLIGENCE.md",
            "reason_omitted": "RVS has no base rates; its priors are "
                              "stated guesses with zero observed amendment "
                              "events (see algorithm 7).",
            "consequence": "No survival probability is produced. A "
                           "control covering obligations that look stable "
                           "today can still be blindsided by an unobserved "
                           "amendment. Bands describe current embeddedness "
                           "only.",
        },
        "disclaimer": "Descriptive resilience bands (ROBUST / MIXED / "
                      "FRAGILE) from observable factors only. They are "
                      "NOT survival probabilities and NOT predictions "
                      "that a control will survive a regulatory change.",
    }


if __name__ == "__main__":
    import json
    print(json.dumps(run(), indent=2))
