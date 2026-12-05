"""Algorithm D — Evidence Integrity and Confidence Engine (Pass 7).

Problem
-------
Algorithm 3 scores each requirement on seven evidence dimensions and
deliberately refuses to aggregate them: a single score would hide
which dimension fails. That refusal is correct for a per-requirement
sufficiency read, but it leaves the package without any answer to the
package-level question: *how sound is the evidence base as a whole,
and where is it weakest?* A reader who wants that answer today has
only two numbers — the raw Partial count (88/101 requirements have at
least one Partial) and algorithm 3's verdict tally — neither of which
separates strong evidence from thin evidence, and the first of which
is routinely misread as a compliance figure.

This module is the package-level integrity engine. It scores eight
explicit components per requirement and per framework, exposes every
component score in every output, and — where a composite is computed
— labels it, in the output itself, as an EVIDENCE-QUALITY COMPOSITE,
never as compliance. It is a meta-engine: it consumes algorithm 3's
dimension verdicts, the Gap/Strength Contradiction Detector
(``algorithms/contradiction.py``), the claim-evidence heuristic, and
the raw mapping rows, and adds the components no earlier algorithm
computed (directness of the source read, contradiction-free rate,
per-framework requirement coverage, and a sensitivity note saying
which component most limits the composite).

Mathematical / computational foundation
----------------------------------------
Eight components, each a score in [0, 1] (or ``null`` where the data
gives no basis — a null component is excluded from the composite and
named in the output, never silently scored 0):

1. ``source_authority`` — weakest-link Source_Type rank over the
   requirement's rows, mapped rank -> score by a stated table:
   rank 1 (Official text read) 1.00, rank 2 0.80, rank 3 0.70,
   rank 4 (Court/docket directly read) 0.90, rank 5 (Secondary,
   law firm) 0.40, rank 6 (Mirror) 0.10; unranked Source_Type 0.25.
   Weakest link, because one secondary source caps the authority of
   the whole requirement's evidence base. Null when the requirement
   has no rows.
2. ``evidence_completeness`` — fraction of the requirement's Partial
   rows whose Evidence_Examples text is non-empty, times the
   claim-evidence consistency share: the fraction of Partial rows
   the claim-evidence heuristic labels ``consistent`` or ``weak``
   (i.e. not ``inconsistent``). The product is a stated convention:
   evidence must both exist and be topically connected to the
   requirement. Null when the requirement has no Partial rows.
3. ``traceability`` — fraction of rows with a syntactically valid
   Source_URL, capped at 0.50 offline: liveness was NOT re-checked
   in this run, so SUPPORTED-equivalent traceability (1.00) is
   unreachable here, exactly as algorithm 3 caps traceability at
   PARTIAL offline. The 0.50 ceiling and the dated external live
   check (4 Dec 2026: 64 URLs, 0 DEAD, 35 BLOCKED) are stated in
   every output. Null when the requirement has no rows.
4. ``recency`` — fraction of rows whose Date_Accessed is within the
   governing-class Evidence Decay threshold
   (``common.DECAY_THRESHOLDS_DAYS``) at the package reference date
   2026-12-04. Null when no dates exist.
5. ``directness`` — per-row source-read directness averaged over
   rows: direct-read types ("Official text read",
   "Court/docket record directly read") 1.00; "Official URL cited;
   direct read not confirmed" and "Government document" 0.50;
   "Secondary (law firm)" 0.25; "Mirror" 0.00; unlisted 0.25.
   Null when the requirement has no rows.
6. ``contradiction_free`` — 1 - (rows flagged by
   ``contradiction.detect_contradictions`` / total rows) for the
   requirement. A row flagged by the detector is a row whose prose
   contradicts its own verdict; it cannot count as clean evidence.
   Null when the requirement has no rows.
7. ``verification_status`` — per-row reviewer score averaged over
   rows: an independent reviewer (anyone other than the package
   author) 1.00; the author himself (self-review) 0.50; blank 0.00.
   Null when the requirement has no rows.
8. ``requirement_coverage`` — package/framework level only:
   fraction of requirements with >= 1 Partial mapping. This is a
   coverage component, not a per-requirement score.

Per-requirement composite (the EVIDENCE-QUALITY COMPOSITE):
weighted mean over the requirement's KNOWN components only, weights
renormalised over the known set. Base weights — authority 0.20,
completeness 0.15, traceability 0.15, recency 0.10, directness 0.10,
contradiction_free 0.15, verification_status 0.15 (sum 1.00).
The weights are stated conventions, not measurements: no calibration
data exists (there is no independent list of which requirements are
truly well-evidenced), so the weights encode a judgment — authority
and freedom from self-contradiction matter most — and the sensitivity
note in the output says which component most limits each composite.

Package / framework composite: 0.90 * (mean of per-requirement
composites over requirements that have at least one known component)
+ 0.10 * requirement_coverage. Both terms and both weights are
reported; the coverage term is what stops a package of ten
well-evidenced requirements and ninety unmapped ones from scoring
high.

Flag rule (``low_integrity``): a requirement is flagged when its
composite is < 0.50, or when any known component scores 0.00. The
flag is a review queue, not a verdict of wrongness.

EVIDENCE QUALITY IS NOT COMPLIANCE.
------------------------------------
Nothing in this module says whether a mapping is correct, whether a
duty is satisfied, or whether an organisation is compliant. A
requirement can score 1.00 on every component while its mapping is
still wrong: the ISO/IEC 42001 standard text was never read for any
row, and there has been no independent expert review. The composite
measures properties of the RECORDED evidence (authority, volume,
freshness, traceability, self-consistency), not the correctness of
the mapping judgment. Every output carries this disclaimer and the
composite is labelled "evidence-quality composite" wherever it
appears. No output of this module contains a compliance percentage,
a compliance score, or any field named "compliance".

What existing approaches fail to accomplish
--------------------------------------------
* Algorithm 3 refuses aggregation by design, so it cannot rank
  frameworks or the package by evidence soundness, and it has no
  contradiction or directness component at all.
* The Evidence Burden Index (REGULATORY_INTELLIGENCE.md §1) is a
  volume measure (mapping count + character volume); volume is not
  quality, and a long Gap does not make evidence sound.
* The claim-evidence heuristic measures topical word overlap only;
  it says nothing about authority, recency, traceability, or
  whether the row contradicts itself.
* The contradiction detector flags self-contradictory prose but
  does not score the rest of the evidence base.

Novel contribution and literature comparison
---------------------------------------------
Classification: (b) original implementation of a known idea.
The known ideas are ISO 19011's evidence-based approach
(sufficiency + appropriateness, as algorithm 3 implements it),
Dempster-Shafer-style belief combination (NOT implemented — there
is no calibrated mass assignment for this data, and inventing one
would be inventing precision), and composite-indicator practice
(OECD Handbook on Constructing Composite Indicators, 2008: explicit
weights, sensitivity analysis, and the rule that a composite must
never hide its components — which this module follows by exposing
all eight components in every output and naming the limiting
component). The eight-component rule set, the weakest-link authority
mapping, the 0.50 offline traceability ceiling, the contradiction
component, and the coverage-weighted package composite are an
original implementation over this package's columns. It is NOT a
novel algorithm: weighted-mean aggregation of normalised indicators
is an established baseline method, and the module claims nothing
more. The honest novelty is the application — a package-level,
component-transparent integrity read over a four-framework
crosswalk — plus the explicit refusal to let the composite be read
as compliance.

Inputs
------
The built graph dict plus the mapping/requirement CSV rows (or
injected equivalents). Optionally the precomputed algorithm-3
results (``evaluate_requirement`` is called directly when not
supplied, so the module never duplicates algorithm 3's rules).

Outputs
-------
``run()`` returns a JSON-serialisable dict: per-requirement
component scores + composite + limiting component + flag, per-
framework component means + composite, package component means +
composite, the baseline comparison (existence-only score and
algorithm-3 SUPPORTED share), and the disclaimer. Every composite
is labelled "evidence-quality composite".

Assumptions
-----------
* Evidence_Examples text is the evidence record (no artifact
  corpus exists — see algorithm 3).
* The component weights are stated conventions, not measurements;
  changing them changes the composite, and the sensitivity note
  exists precisely so a reader can see that.
* The traceability ceiling (0.50 offline) follows algorithm 3's
  PARTIAL ceiling; a live liveness re-check would be needed to
  lift it, and this module never performs one.
* Contradiction findings are review items, not proof of error;
  the contradiction_free component inherits that limitation.

Known limitations
-----------------
* No calibration data: the weights and the 0.50 flag threshold are
  conventions. The module reports component scores so any reader
  can re-weight; it does not claim the composite is "the" measure.
* A requirement with a single strong row can out-score a
  requirement with many mediocre rows; the composite does not
  reward evidence volume (deliberately — volume is not quality).
* Completeness multiplies existence by topical consistency, so a
  row whose evidence names artifacts without repeating the
  requirement's words (the known claim-evidence weakness) scores
  low on completeness while being genuinely evidenced. The
  component score is exposed, so the cause is visible.
* Directness and authority both read Source_Type, so they are
  correlated by construction; the composite double-counts source
  quality to that extent, and the docstring says so.
* The composite is a weighted mean: a 0.00 on one component can be
  masked by high scores elsewhere. The flag rule (any component
  0.00 flags the requirement) exists to stop that masking.

Complexity
----------
Per requirement: O(M) over its M mappings plus one
contradiction-detector pass over the same rows (linear) and one
claim-evidence check per Partial row (linear in key terms).
Overall linear in the data size; trivial at 387 mappings.

Honesty classification: (b) original implementation of a known
idea — ISO 19011 evidence-based approach + OECD composite-
indicator practice (explicit weights, exposed components,
sensitivity note); weighted-mean aggregation is an established
baseline method, not a novel algorithm.
"""

import json
from collections import Counter

from . import alg3_evidence
from . import claim_evidence
from . import common
from . import contradiction

ALGORITHM_ID = "D"
ALGORITHM_SLUG = "evidence-integrity"
ALGORITHM_NAME = "Evidence Integrity and Confidence Engine"
CLASSIFICATION = ("(b) original implementation of a known idea — "
                  "ISO 19011 evidence-based approach + OECD "
                  "composite-indicator practice (explicit weights, "
                  "exposed components, sensitivity note); weighted-mean "
                  "aggregation is an established baseline method, NOT "
                  "a novel algorithm; Dempster-Shafer combination NOT "
                  "implemented")

# Stated-convention weights for the per-requirement composite (sum 1.0).
# Renormalised over the known components when some are null.
COMPONENT_WEIGHTS = {
    "source_authority": 0.20,
    "evidence_completeness": 0.15,
    "traceability": 0.15,
    "recency": 0.10,
    "directness": 0.10,
    "contradiction_free": 0.15,
    "verification_status": 0.15,
}
# Package composite: 0.90 * mean per-requirement composite +
# 0.10 * requirement_coverage.
PACKAGE_COVERAGE_WEIGHT = 0.10
FLAG_THRESHOLD = 0.50
# Offline traceability ceiling: liveness was NOT re-checked here.
TRACEABILITY_OFFLINE_CEILING = 0.50

# Rank -> score table for source authority (weakest link).
_AUTHORITY_SCORE = {1: 1.00, 2: 0.80, 3: 0.70, 4: 0.90, 5: 0.40, 6: 0.10}
_AUTHORITY_UNRANKED = 0.25
# Source_Type -> directness score.
_DIRECTNESS_SCORE = {
    "Official text read": 1.00,
    "Court/docket record directly read": 1.00,
    "Official URL cited; direct read not confirmed": 0.50,
    "Government document": 0.50,
    "Secondary (law firm)": 0.25,
    "Mirror": 0.00,
}
_DIRECTNESS_UNLISTED = 0.25

DISCLAIMER = (
    "EVIDENCE QUALITY IS NOT COMPLIANCE. The composite in this output "
    "is an EVIDENCE-QUALITY COMPOSITE: it measures properties of the "
    "recorded evidence (source authority, completeness, traceability, "
    "recency, directness, freedom from self-contradiction, verification "
    "status). It does not say whether any mapping is correct, whether "
    "any duty is satisfied, or whether any organisation is compliant. "
    "No compliance percentage or compliance score is produced by this "
    "module. The ISO/IEC 42001 standard text was never read for any "
    "row, and there has been no independent expert review.")

LIVE_CHECK_NOTE = (
    "Traceability is capped at 0.50 offline: link liveness was NOT "
    "re-checked in this run. Dated external check (audit live run "
    "4 Dec 2026, check_links.py): 64 URLs, 0 DEAD, 35 BLOCKED — cited, "
    "not re-verified.")


def _authority(rows):
    """Weakest-link source-authority score, or None (no rows)."""
    if not rows:
        return None, "no mapping rows, no source to rank"
    scores = []
    for r in rows:
        rank = common.SOURCE_AUTHORITY_RANK.get(r.get("Source_Type"))
        scores.append(_AUTHORITY_SCORE.get(rank, _AUTHORITY_UNRANKED)
                      if rank is not None else _AUTHORITY_UNRANKED)
    weakest = min(scores)
    return round(weakest, 3), (
        "weakest-link Source_Type rank over %d row(s); weakest score %.2f"
        % (len(rows), weakest))


def _completeness(req_row, partials):
    """Existence x topical-consistency share, or None (no Partials)."""
    if not partials:
        return None, "no Partial mappings to evidence"
    present = sum(1 for r in partials
                  if (r.get("Evidence_Examples") or "").strip())
    existence = present / len(partials)
    consistent = 0
    for r in partials:
        label = claim_evidence.check_row(req_row or {}, r)["label"]
        if label in ("consistent", "weak"):
            consistent += 1
    topical = consistent / len(partials)
    score = existence * topical
    return round(score, 3), (
        "evidence present on %d/%d Partial rows (%.3f) x "
        "claim-evidence not-inconsistent on %d/%d (%.3f); the topical "
        "term is a keyword-overlap heuristic — artifact naming without "
        "the requirement's words scores low here"
        % (present, len(partials), existence, consistent, len(partials),
           topical))


def _traceability(rows):
    """Valid-URL share x offline ceiling, or None (no rows)."""
    if not rows:
        return None, "no mapping rows, nothing to trace"
    valid = sum(1 for r in rows
                if common.is_valid_url(r.get("Source_URL", "")))
    share = valid / len(rows)
    score = share * TRACEABILITY_OFFLINE_CEILING
    return round(score, 3), (
        "%d/%d Source_URL(s) syntactically valid (%.3f); x %.2f offline "
        "ceiling (liveness NOT re-checked) = %.3f"
        % (valid, len(rows), share, TRACEABILITY_OFFLINE_CEILING, score))


def _recency(req_row, rows):
    """Share of rows within the governing-class decay threshold."""
    if not rows:
        return None, "no mapping rows, no dates to age"
    fw = (req_row or {}).get("framework") or rows[0].get("framework")
    dates = [common.parse_date(r.get("Date_Accessed")) for r in rows]
    dates = [d for d in dates if d]
    if not dates or not fw:
        return None, "no Date_Accessed values on this requirement's rows"
    cls = common.DECAY_GOVERNING_CLASS.get(fw, "statute")
    threshold = common.DECAY_THRESHOLDS_DAYS[cls]
    fresh = sum(1 for d in dates
                if (common.REFERENCE_DATE - d).days <= threshold)
    return round(fresh / len(dates), 3), (
        "%d/%d Date_Accessed within %d-day %s threshold at reference "
        "%s" % (fresh, len(dates), threshold, cls,
                common.REFERENCE_DATE.isoformat()))


def _directness(rows):
    """Mean per-row source-read directness, or None (no rows)."""
    if not rows:
        return None, "no mapping rows, no source read to grade"
    scores = [_DIRECTNESS_SCORE.get(r.get("Source_Type"),
                                    _DIRECTNESS_UNLISTED) for r in rows]
    return round(sum(scores) / len(scores), 3), (
        "mean directness %.3f over %d row(s); direct-read types score "
        "1.00, secondary 0.25, mirror 0.00"
        % (sum(scores) / len(scores), len(rows)))


def _contradiction_free(rows, findings=None):
    """1 - flagged/total rows, or None (no rows)."""
    if not rows:
        return None, "no mapping rows, nothing to contradict"
    if findings is None:
        findings = contradiction.detect_contradictions(rows)
    flagged = {f["row_id"] for f in findings}
    flagged_here = sum(
        1 for r in rows
        if "%s x %s" % (r.get("Req_ID", ""), r.get("Control_ID", ""))
        in flagged)
    score = 1.0 - flagged_here / len(rows)
    return round(score, 3), (
        "%d/%d rows flagged by the Gap/Strength Contradiction Detector"
        % (flagged_here, len(rows)))


def _verification(rows):
    """Mean per-row reviewer score, or None (no rows)."""
    if not rows:
        return None, "no mapping rows, no reviewer to grade"
    scores = []
    for r in rows:
        reviewer = (r.get("Reviewer") or "").strip()
        if not reviewer:
            scores.append(0.00)
        elif reviewer == common.PACKAGE_AUTHOR:
            scores.append(0.50)
        else:
            scores.append(1.00)
    return round(sum(scores) / len(scores), 3), (
        "mean reviewer score %.3f over %d row(s); independent 1.00, "
        "author self-review 0.50, blank 0.00"
        % (sum(scores) / len(scores), len(rows)))


def _composite(components):
    """Weighted mean over known components; (composite, limiting, weights)."""
    known = {k: v for k, v in components.items() if v is not None}
    if not known:
        return None, None, {}
    total = sum(COMPONENT_WEIGHTS[k] for k in known)
    weights = {k: round(COMPONENT_WEIGHTS[k] / total, 4) for k in known}
    value = sum(components[k] * weights[k] for k in known)
    limiting = min(known, key=lambda k: (known[k], k))
    return round(value, 3), limiting, weights


def evaluate_requirement(req_id, req_row, rows, graph=None,
                         contradiction_findings=None):
    """Component scores + evidence-quality composite for one requirement."""
    partials = [r for r in rows if r.get("Match_Strength") == "Partial"]
    scores = {}
    reasons = {}
    for name, fn in (
            ("source_authority", lambda: _authority(rows)),
            ("evidence_completeness",
             lambda: _completeness(req_row, partials)),
            ("traceability", lambda: _traceability(rows)),
            ("recency", lambda: _recency(req_row, rows)),
            ("directness", lambda: _directness(rows)),
            ("contradiction_free",
             lambda: _contradiction_free(rows, contradiction_findings)),
            ("verification_status", lambda: _verification(rows))):
        value, reason = fn()
        scores[name] = value
        reasons[name] = reason
    composite, limiting, weights = _composite(scores)
    flagged = bool(
        composite is not None and composite < FLAG_THRESHOLD) or \
        any(v == 0.0 for v in scores.values() if v is not None)
    flag_reason = ""
    if composite is not None and composite < FLAG_THRESHOLD:
        flag_reason = ("evidence-quality composite %.3f below threshold "
                       "%.2f" % (composite, FLAG_THRESHOLD))
    zeroed = sorted(k for k, v in scores.items() if v == 0.0)
    if zeroed:
        flag_reason = (flag_reason + "; " if flag_reason else "") + \
            "component(s) at 0.00: " + ", ".join(zeroed)
    return {
        "requirement": req_id,
        "framework": (req_row or {}).get("framework")
                     or (rows[0].get("framework") if rows else None),
        "components": scores,
        "component_reasons": reasons,
        "evidence_quality_composite": composite,
        "composite_weights_used": weights,
        "limiting_component": limiting,
        "low_integrity_flag": flagged,
        "flag_reason": flag_reason or None,
    }


def _aggregate(results, coverage):
    """Framework/package aggregate: component means + composite."""
    scored = [r for r in results
              if r["evidence_quality_composite"] is not None]
    means = {}
    for name in COMPONENT_WEIGHTS:
        vals = [r["components"][name] for r in results
                if r["components"][name] is not None]
        means[name] = round(sum(vals) / len(vals), 3) if vals else None
    mean_composite = (round(sum(r["evidence_quality_composite"]
                                for r in scored) / len(scored), 3)
                      if scored else None)
    composite = None
    if mean_composite is not None and coverage is not None:
        composite = round(
            (1.0 - PACKAGE_COVERAGE_WEIGHT) * mean_composite
            + PACKAGE_COVERAGE_WEIGHT * coverage, 3)
    limiting = None
    known_means = {k: v for k, v in means.items() if v is not None}
    if known_means:
        limiting = min(known_means, key=lambda k: (known_means[k], k))
    flag_causes = Counter()
    for r in results:
        if not r["low_integrity_flag"]:
            continue
        if (r["evidence_quality_composite"] is not None
                and r["evidence_quality_composite"] < FLAG_THRESHOLD):
            flag_causes["composite_below_threshold"] += 1
        for k, v in r["components"].items():
            if v == 0.0:
                flag_causes["component_zero:" + k] += 1
    return {
        "component_means": means,
        "mean_per_requirement_composite": mean_composite,
        "requirement_coverage": coverage,
        "evidence_quality_composite": composite,
        "limiting_component": limiting,
        "requirements_scored": len(scored),
        "low_integrity_flags": sum(1 for r in results
                                   if r["low_integrity_flag"]),
        "flag_causes": dict(flag_causes),
    }


def run(graph=None, pkg_root=None, mapping_rows=None, requirement_rows=None,
        requirement=None):
    """Run the Evidence Integrity and Confidence Engine.

    ``requirement`` optionally restricts to one Req_ID (raises
    ValueError on an unknown id).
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

    if requirement is not None:
        if requirement not in req_by_id and requirement not in rows_by_req:
            raise ValueError(f"unknown requirement: {requirement!r}")
        targets = [requirement]
    else:
        targets = sorted(req_by_id)

    all_findings = contradiction.detect_contradictions(map_rows)
    findings_by_req = {}
    for f in all_findings:
        findings_by_req.setdefault(f["req_id"], []).append(f)

    results = [evaluate_requirement(
        t, req_by_id.get(t), rows_by_req.get(t, []), graph,
        findings_by_req.get(t, [])) for t in targets]

    # Baseline comparison: (a) existence-only score — the number a
    # reader misreads as compliance today; (b) algorithm 3's
    # SUPPORTED share over all (requirement, dimension) verdicts.
    with_partial = sum(
        1 for t in targets
        if any(r.get("Match_Strength") == "Partial"
               for r in rows_by_req.get(t, [])))
    existence_only = round(with_partial / len(targets), 3) if targets else None
    alg3_results = [alg3_evidence.evaluate_requirement(
        t, req_by_id.get(t), rows_by_req.get(t, []), graph)
        for t in targets]
    verdict_counts = Counter()
    for res in alg3_results:
        for dim in res["dimensions"].values():
            verdict_counts[dim["verdict"]] += 1
    total_dims = sum(verdict_counts.values())
    alg3_supported_share = (round(verdict_counts.get("SUPPORTED", 0)
                                  / total_dims, 3) if total_dims else None)

    coverage = existence_only
    package = _aggregate(results, coverage)

    by_framework = {}
    for fw in common.FRAMEWORKS:
        fw_results = [r for r in results if r["framework"] == fw]
        if not fw_results:
            continue
        fw_targets = [t for t in targets
                      if (req_by_id.get(t) or {}).get("framework") == fw]
        fw_with_partial = sum(
            1 for t in fw_targets
            if any(r.get("Match_Strength") == "Partial"
                   for r in rows_by_req.get(t, [])))
        fw_coverage = (round(fw_with_partial / len(fw_targets), 3)
                       if fw_targets else None)
        by_framework[fw] = _aggregate(fw_results, fw_coverage)

    return {
        "algorithm": ALGORITHM_SLUG,
        "name": ALGORITHM_NAME,
        "classification": CLASSIFICATION,
        "data": common.counts_summary(graph),
        "reference_date": common.REFERENCE_DATE.isoformat(),
        "disclaimer": DISCLAIMER,
        "traceability_note": LIVE_CHECK_NOTE,
        "component_weights": COMPONENT_WEIGHTS,
        "flag_threshold": FLAG_THRESHOLD,
        "package": package,
        "by_framework": by_framework,
        "requirements": results,
        "baseline_comparison": {
            "existence_only_score": existence_only,
            "existence_only_note": (
                "Fraction of requirements with >= 1 Partial mapping. "
                "This is the number most often misread as a compliance "
                "figure; it measures mapping existence only, not "
                "evidence quality."),
            "algorithm3_supported_share": alg3_supported_share,
            "algorithm3_verdict_counts": dict(verdict_counts),
            "algorithm3_note": (
                "Share of algorithm-3 (requirement, dimension) verdicts "
                "that are SUPPORTED. Algorithm 3 refuses aggregation; "
                "this share is reported only as the baseline this "
                "engine is compared against, not as a score."),
        },
    }


if __name__ == "__main__":
    import sys
    result = run(pkg_root=sys.argv[1] if len(sys.argv) > 1 else None)
    print(json.dumps(result, indent=2))
