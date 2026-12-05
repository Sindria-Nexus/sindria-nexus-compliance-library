"""Algorithm 5 — Regulatory Uncertainty Propagation.

Problem
-------
Uncertainty enters at the source and flows downstream: an unread or
secondary source makes the requirement extraction uncertain, which
makes the mapping uncertain, which makes the evidence evaluation
uncertain, which makes every derived analytic uncertain. This module
tracks that flow with explicit propagation rules, so each label can be
traced back along the path that produced it.

Mathematical formulation (ordinal, NOT probabilistic)
------------------------------------------------------
Three-level ORDINAL scale only:

    VERIFIED > PARTIAL > UNKNOWN

There are NO percentages, NO probabilities, and NO numeric scores
anywhere in this module. The research notes found no calibration data
(no observed base rates, no time series of requirement texts), so no
number is invented. A label is a judgment bucket, and the propagation
path is the justification.

Propagation rules (weakest-link default, with stated exceptions):

* DEFAULT (weakest link): a stage's level is the minimum of its
  inputs' levels. Uncertainty never decreases by passing through a
  stage; it can only stay or worsen.
* STAGES, in order:
  1. source_reliability — from the mapping row's Source_Type rank
     (SAS order): rank 1 -> VERIFIED; rank 2 or 5 -> PARTIAL; rank 6
     or unranked -> UNKNOWN. Capped by open items that bear on the
     source itself: EU-U-01 (consolidated EUR-Lex text is not the
     authentic OJ text) caps every EU row at PARTIAL; CO-U-03 (the
     $20,000 figure rests on a mirror read, not a codified read) caps
     CO-SB26189-1706 rows at PARTIAL.
  2. interpretation — the reading of the duty. No independent expert
     review exists anywhere in this package, so VERIFIED is
     unreachable at this stage: with no open item bearing on the
     requirement the level is PARTIAL (interpretation is judgment);
     a litigation open item (CO-U-02, CO-U-05, CA-U-05) drops it to
     UNKNOWN; any other open item keeps it at PARTIAL with the item
     named.
  3. requirement_extraction — weakest(source_reliability,
     interpretation). Additionally capped at UNKNOWN where the
     requirement's own dated facts are unverified: CA-SB947-1526
     (audit §4 U-6: Effective_Date 2026-09-30 UNVERIFIED).
  4. mapping — weakest(source_reliability, interpretation,
     requirement_extraction). EXCEPTION (raise by one): an INDEPENDENT
     reviewer (a filled Reviewer who is not the package author) raises
     the mapping level by one (cap VERIFIED). Self-review (the author)
     and blank Reviewer do NOT raise. On this package's data the
     exception never fires: the only filled reviewer is the author on
     28 rows, the rest are blank — so every mapping is capped at
     PARTIAL or below, and the module says so rather than hiding it.
     (A Partial mapping can never be VERIFIED-complete in any case:
     zero Full mappings exist package-wide, so "verified" here means
     confidence in the recorded judgment, not completeness.)
  5. evidence_evaluation — weakest(mapping, existence, recency),
     where the Algorithm 3 dimension verdicts map SUPPORTED ->
     VERIFIED, PARTIAL -> PARTIAL, NOT SUPPORTED / UNKNOWN -> UNKNOWN.
     (Relevance is a heuristic and does not downgrade this stage;
     authenticity and traceability are already inside the mapping
     stage via source rank and URL presence.)
  6. derived_analytics — each RI analytic inherits the weakest level
     over the mappings it consumes (mapping level for most; evidence
     level for EBI). The limiting inputs are named per analytic.

Inputs: the built graph dict plus the mapping/requirement CSV rows.
Outputs: per-mapping uncertainty labels with the full propagation path
(stage -> level -> reason -> rule applied), and per-analytic labels
with their limiting inputs.

Explicit assumptions
--------------------
* The ordinal scale is a ranking of confidence in the recorded
  judgment, not a probability and not a measure of correctness. A
  VERIFIED label on a source means the source text was directly read;
  it does not mean the mapping built on it is right (audit §7: source
  authority is not mapping correctness).
* Open-item attribution is taken from graph/schema.py OPEN_ITEMS
  (the data dictionary wins over the RI WATCH_ITEMS blast radii where
  they disagree — see graph/README.md).
* "Independent reviewer" means a filled Reviewer other than the
  package author (Johnathan Payne). No such reviewer exists in the
  data; the raise-by-one rule is stated and tested on synthetic data,
  not exercised on the real data.

Known limitations
-----------------
* No calibration data exists: no base rates for amendment /
  litigation / phase-in events, no time series. That is why there are
  no probabilities — Dempster-Shafer belief combination and Bayesian
  updating are the established methods such a propagator would adapt
  (research notes §1, algorithm 5), but both need calibrated masses /
  priors this package does not hold, so neither is implemented here.
* The LUG bucket assignment (UNAVAILABLE_PRIMARY, LITIGATION, ...)
  is a manual judgment per row with no per-row field in the data; this
  module does not reproduce it. It uses the open-item kinds instead,
  which ARE in the data.
* Because interpretation caps at PARTIAL (no expert review), every
  derived analytic on this data is PARTIAL or UNKNOWN. That is the
  honest output of the rules, not a bug: the package's uncertainty
  floor is set by the absence of independent review.
* Requirement Volatility (RVS) priors are stated guesses with zero
  observed events; they are not used anywhere here.

Complexity analysis
-------------------
Per mapping: O(1) stage evaluations over precomputed lookups
(open items per requirement, Algorithm 3 dimensions). Overall
O(M + R) for M mappings and R requirements — linear. Per-analytic
aggregation is O(M) per analytic over its consumed mappings.

Honesty classification: (a) original research hypothesis. The
Legal Uncertainty Gradient (LUG) designed in
REGULATORY_INTELLIGENCE.md is a hypothesis: its bucket assignment is
manual judgment with no per-row field, and RVS priors are guesses
with no observed base rates (research notes §1, algorithm 5).
This module implements the propagation mechanics (ordinal
weakest-link with a stated raise exception) as a hypothesis to be
validated, not as an established method. It must not be cited as a
validated uncertainty quantification.
"""

from collections import Counter

from graph.schema import OPEN_ITEMS

from . import common
from .alg3_evidence import evaluate_requirement

ALGORITHM_ID = "5"
ALGORITHM_SLUG = "uncertainty-propagation"
ALGORITHM_NAME = "Regulatory Uncertainty Propagation"
CLASSIFICATION = ("(a) original research hypothesis — Legal "
                  "Uncertainty Gradient propagation mechanics "
                  "(ordinal weakest-link with a stated raise exception); "
                  "no calibration data exists, so NO percentages and NO "
                  "probabilities are emitted")

# Ordinal ranks (higher = more certain). Comparison only; never printed
# as a score.
_RANK = {"UNKNOWN": 0, "PARTIAL": 1, "VERIFIED": 2}
_LEVEL = {v: k for k, v in _RANK.items()}

# Source-reliability caps from open items that bear on the source itself.
_SOURCE_CAPS = {
    # item -> (cap level, reason)
    "EU-U-01": ("PARTIAL",
                "EU-U-01: consolidated EUR-Lex text is not the authentic "
                "Official Journal text"),
    "CO-U-03": ("PARTIAL",
                "CO-U-03: $20,000 figure rests on a mirror read, not a "
                "direct codified read"),
}
# Requirements whose own dated facts are unverified (audit §4).
_EXTRACTION_CAPS = {
    "CA-SB947-1526": ("UNKNOWN",
                      "Audit §4 U-6: Effective_Date 2026-09-30 UNVERIFIED"),
}

_LITIGATION_ITEMS = {o["item_id"] for o in OPEN_ITEMS
                     if o["kind"] == "litigation"}

# RI analytics and which stage level they inherit (alg3 evidence level
# for EBI, mapping level otherwise). Basis: REGULATORY_INTELLIGENCE.md.
ANALYTIC_INPUTS = {
    "Control Leverage": "mapping",
    "Regulatory Convergence Index": "mapping",
    "Compliance Compression Ratio": "mapping",
    "Evidence Burden Index": "evidence",
    "Exposure Momentum": "extraction",
    "Evidence Decay": "source",
    "Source Authority Score": "source",
    "Early-Warning list": "interpretation",
    "Change-Impact Propagation": "mapping",
    "Dependency Concentration": "mapping",
}


def _min_level(*levels):
    return _LEVEL[min(_RANK[l] for l in levels)]


def _raise_one(level):
    return _LEVEL[min(_RANK[level] + 1, _RANK["VERIFIED"])]


def _verdict_to_level(verdict):
    return {"SUPPORTED": "VERIFIED", "PARTIAL": "PARTIAL",
            "NOT SUPPORTED": "UNKNOWN", "UNKNOWN": "UNKNOWN"}[verdict]


def propagate_mapping(control_id, req_id, row, open_items_for_req,
                      req_row, rows_for_req, graph):
    """Propagate uncertainty for one mapping row.

    Returns {"mapping": (control, req), "levels": {...}, "label": ...,
    "propagation_path": [{stage, level, reason, rule}]}.
    """
    path = []

    # Stage 1: source reliability.
    rank = common.SOURCE_AUTHORITY_RANK.get(row.get("Source_Type"))
    if rank == 1:
        src_level, src_reason = "VERIFIED", (
            f"Source_Type 'Official text read' (SAS rank 1)")
    elif rank in (2, 5):
        src_level, src_reason = "PARTIAL", (
            f"Source_Type {row.get('Source_Type')!r} (SAS rank {rank})")
    elif rank == 6:
        src_level, src_reason = "UNKNOWN", (
            f"Source_Type 'Mirror' (SAS rank 6)")
    else:
        src_level, src_reason = "UNKNOWN", (
            f"Source_Type {row.get('Source_Type')!r} is unranked")
    for item in open_items_for_req:
        cap = _SOURCE_CAPS.get(item)
        if cap and _RANK[cap[0]] < _RANK[src_level]:
            src_level, src_reason = cap[0], cap[1] + (
                f"; caps source reliability at {cap[0]}")
    path.append({"stage": "source_reliability", "level": src_level,
                 "reason": src_reason, "rule": "SAS rank; open-item cap"})

    # Stage 2: interpretation.
    lit_items = [i for i in open_items_for_req if i in _LITIGATION_ITEMS]
    if lit_items:
        int_level = "UNKNOWN"
        int_reason = (f"litigation open item(s) bearing on this "
                      f"requirement: {', '.join(sorted(lit_items))}")
    elif open_items_for_req:
        int_level = "PARTIAL"
        int_reason = (f"open item(s) bearing on this requirement: "
                      f"{', '.join(sorted(open_items_for_req))}; "
                      f"interpretation is judgment")
    else:
        int_level = "PARTIAL"
        int_reason = ("no open item bears on this requirement, but "
                      "interpretation is judgment and no independent "
                      "expert review exists — VERIFIED unreachable")
    path.append({"stage": "interpretation", "level": int_level,
                 "reason": int_reason,
                 "rule": ("litigation -> UNKNOWN; otherwise PARTIAL "
                          "(no expert review)")})

    # Stage 3: requirement extraction (weakest link).
    ext_level = _min_level(src_level, int_level)
    ext_reason = f"weakest link of source ({src_level}) and interpretation ({int_level})"
    cap = _EXTRACTION_CAPS.get(req_id)
    if cap and _RANK[cap[0]] < _RANK[ext_level]:
        ext_level, ext_reason = cap[0], cap[1]
    path.append({"stage": "requirement_extraction", "level": ext_level,
                 "reason": ext_reason, "rule": "weakest link; dated-fact cap"})

    # Stage 4: mapping (weakest link + independent-verification raise).
    map_level = _min_level(src_level, int_level, ext_level)
    map_reason = (f"weakest link of source ({src_level}), interpretation "
                  f"({int_level}), extraction ({ext_level})")
    reviewer = (row.get("Reviewer") or "").strip()
    if reviewer and reviewer != common.PACKAGE_AUTHOR:
        raised = _raise_one(map_level)
        path.append({"stage": "mapping", "level": raised,
                     "reason": (map_reason + f"; independent reviewer "
                                f"{reviewer} raises one level"),
                     "rule": ("weakest link, then independent-verification "
                              "raise by one (cap VERIFIED)")})
        map_level = raised
    else:
        why = ("reviewer is the package author (self-review)"
               if reviewer == common.PACKAGE_AUTHOR else
               "no reviewer recorded")
        path.append({"stage": "mapping", "level": map_level,
                     "reason": map_reason + f"; no raise ({why})",
                     "rule": ("weakest link; raise by one only on "
                              "independent verification")})

    # Stage 5: evidence evaluation (weakest of mapping, existence, recency).
    ev = evaluate_requirement(req_id, req_row, rows_for_req, graph)
    exist_level = _verdict_to_level(
        ev["dimensions"]["existence"]["verdict"])
    recency_level = _verdict_to_level(
        ev["dimensions"]["recency"]["verdict"])
    ev_level = _min_level(map_level, exist_level, recency_level)
    path.append({"stage": "evidence_evaluation", "level": ev_level,
                 "reason": (f"weakest link of mapping ({map_level}), "
                            f"existence ({exist_level}), recency "
                            f"({recency_level})"),
                 "rule": ("weakest link over Algorithm 3 existence / "
                          "recency verdicts (SUPPORTED->VERIFIED, "
                          "PARTIAL->PARTIAL, else UNKNOWN)")})

    levels = {
        "source_reliability": src_level,
        "interpretation": int_level,
        "requirement_extraction": ext_level,
        "mapping": map_level,
        "evidence_evaluation": ev_level,
    }
    return {
        "mapping": {"control": control_id, "requirement": req_id,
                    "strength": row.get("Match_Strength"),
                    "confidence": row.get("Confidence")},
        "levels": levels,
        "label": map_level,
        "evidence_label": ev_level,
        "propagation_path": path,
    }


def run(graph=None, pkg_root=None, mapping_rows=None, requirement_rows=None,
        requirement=None, control=None):
    """Run Regulatory Uncertainty Propagation.

    ``requirement`` / ``control`` optionally restrict to one requirement
    or control (raises ValueError on unknown ids).
    """
    graph = graph if graph is not None else common.load_graph(pkg_root)
    map_rows = (mapping_rows if mapping_rows is not None
                else common.load_mapping_rows(pkg_root))
    req_rows = (requirement_rows if requirement_rows is not None
                else common.load_requirement_rows(pkg_root))
    req_by_id = {r["Req_ID"]: r for r in req_rows}
    rows_by_req = {}
    for r in map_rows:
        rows_by_req.setdefault(r["Req_ID"], []).append(r)

    if requirement is not None and requirement not in req_by_id:
        raise ValueError(f"unknown requirement: {requirement!r}")
    known_controls = {r["Control_ID"] for r in map_rows}
    if control is not None and control not in known_controls:
        raise ValueError(f"unknown control: {control!r}")

    open_items_for_req = {}
    for item in OPEN_ITEMS:
        for req in item["requirements"]:
            open_items_for_req.setdefault(req, set()).add(item["item_id"])
    open_items_for_req = {k: sorted(v)
                          for k, v in open_items_for_req.items()}

    mappings_out = []
    for row in sorted(map_rows,
                      key=lambda r: (r["Req_ID"], r["Control_ID"])):
        req_id = row["Req_ID"]
        if requirement is not None and req_id != requirement:
            continue
        if control is not None and row["Control_ID"] != control:
            continue
        mappings_out.append(propagate_mapping(
            row["Control_ID"], req_id, row,
            open_items_for_req.get(req_id, []),
            req_by_id.get(req_id), rows_by_req.get(req_id, []), graph))

    # Stage 6: derived analytics inherit the weakest level over the
    # mappings they consume.
    analytics = []
    for name, stage in sorted(ANALYTIC_INPUTS.items()):
        if stage == "mapping":
            levels = [m["levels"]["mapping"] for m in mappings_out]
            limiting = [m for m in mappings_out
                        if m["levels"]["mapping"] == min(
                            levels, key=lambda l: _RANK[l])]
        elif stage == "evidence":
            levels = [m["levels"]["evidence_evaluation"] for m in mappings_out]
            limiting = [m for m in mappings_out
                        if m["levels"]["evidence_evaluation"] == min(
                            levels, key=lambda l: _RANK[l])]
        elif stage == "source":
            levels = [m["levels"]["source_reliability"] for m in mappings_out]
            limiting = [m for m in mappings_out
                        if m["levels"]["source_reliability"] == min(
                            levels, key=lambda l: _RANK[l])]
        elif stage == "extraction":
            # Exposure Momentum consumes Effective_Dates: the weakest
            # extraction level over all requirements.
            seen = {}
            for m in mappings_out:
                seen[m["mapping"]["requirement"]] = m["levels"]["requirement_extraction"]
            levels = list(seen.values())
            worst = min(levels, key=lambda l: _RANK[l]) if levels else "UNKNOWN"
            limiting = [{"mapping": {"requirement": r, "control": None},
                         "levels": {"requirement_extraction": v}}
                        for r, v in sorted(seen.items()) if v == worst]
        else:  # interpretation
            levels = [m["levels"]["interpretation"] for m in mappings_out]
            limiting = [m for m in mappings_out
                        if m["levels"]["interpretation"] == min(
                            levels, key=lambda l: _RANK[l])]
        label = min(levels, key=lambda l: _RANK[l]) if levels else "UNKNOWN"
        analytics.append({
            "analytic": name,
            "inherits_stage": stage,
            "label": label,
            "mappings_consumed": len(mappings_out),
            "limiting_inputs": [
                (f"{m['mapping']['control']} x "
                 f"{m['mapping']['requirement']}")
                for m in limiting[:5]
            ],
            "limiting_inputs_total": len(limiting),
            "reason": (f"Weakest {stage} level over the "
                       f"{len(mappings_out)} mapping(s) consumed; "
                       f"{len(limiting)} mapping(s) sit at the weakest "
                       f"level ({label})."),
        })

    label_counts = Counter(m["label"] for m in mappings_out)
    return {
        "algorithm": ALGORITHM_SLUG,
        "name": ALGORITHM_NAME,
        "classification": CLASSIFICATION,
        "data": common.counts_summary(graph),
        "scale": ["VERIFIED", "PARTIAL", "UNKNOWN"],
        "scale_note": ("ORDINAL scale only. No percentages, no "
                       "probabilities, no numeric scores are emitted by "
                       "this module — no calibration data exists."),
        "rules": ("Weakest-link default at every stage; independent "
                  "verification raises a mapping by one level (cap "
                  "VERIFIED); interpretation caps at PARTIAL without "
                  "independent expert review."),
        "mapping_label_counts": dict(label_counts),
        "mappings": mappings_out,
        "derived_analytics": analytics,
    }
