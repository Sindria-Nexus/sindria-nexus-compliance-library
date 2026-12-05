"""Algorithm 7D — Confidence Calibration (Pass 7.2, Phase 7a).

Problem
-------
The package records a Confidence band (High / Medium) on every one
of its 387 mapping rows, and algorithm D (Evidence Integrity) rolls
eight component scores into a single evidence-quality composite
(0.676 on the real data). Two questions are never asked. First: do
the confidence bands correspond to actual correctness — are
High-confidence rows actually right more often than Medium ones?
Second: does the single composite hide disagreement between the
things it averages — a row with an authoritative source but no
evidence text, or a fresh verification of a thin mapping? A single
number cannot answer either question, and a single number that
averages six different kinds of confidence into a "compliance
score" would be actively misleading: it would let a strong source
compensate for missing evidence, and a fresh date compensate for an
unverified verdict. This engine measures calibration separately for
six dimensions — source reliability, mapping confidence, evidence
completeness, applicability confidence, temporal validity,
algorithmic certainty — and refuses to collapse them into one
number. The refusal is implemented, not just stated:
``universal_score()`` raises ValueError.

Formulation (deterministic, stdlib-only)
-----------------------------------------
A *calibration item* is ``{"item_id", "dimension", "band",
"correct"}`` where ``band`` is an ordinal band (High / Medium /
Low, or the dimension's own bands) and ``correct`` is True / False
when correctness is independently known, else None. Calibration is
measured per dimension, per band, as exact fractions — never as
probabilities, per the package rule that no algorithm emits a
probability:

* ``reliability_table(items, dimension)`` — per band: n items,
  n correct, observed correct rate as a Fraction, and a verdict:
  CALIBRATED (observed rates monotone in the expected direction
  High >= Medium >= Low, with at least MIN_N labelled items per
  band), OVERCONFIDENT (observed High < observed Medium — the
  bands rank correctness backwards), UNDERCONFIDENT (observed Low
  > observed Medium), INSUFFICIENT_DATA (fewer than MIN_N labelled
  items in any band, or no labelled items at all). The
  ``discrimination_gap`` (observed High minus observed Low, as a
  Fraction) says whether the bands separate correct from incorrect
  items at all.
* ``calibration_report(items)`` — one reliability table per
  dimension, plus a cross-dimension summary that lists, per
  dimension, its verdict. No aggregation across dimensions.
* ``universal_score()`` — raises ValueError. A universal score
  would average incommensurable things (source authority is not
  evidence completeness; a fresh date is not a verified verdict)
  and would let a strong dimension compensate for a failed one.
  The function exists so the refusal is testable.

What is NOT computed, and why (the package's honesty pattern):
ECE and the Brier score are NOT COMPUTED. Both need numeric
forecasts; the package's confidence is ordinal (High / Medium /
Low) with no stated numeric meaning per band. Inventing numeric
nominals (High = 0.9, Medium = 0.6) would be unmeasured arithmetic
on guesses — the same defect that blocks the RVS priors and
RDI_strength. The reliability table is the measurement that
ordinal bands support: observed rates per band, monotonicity, and
sample sizes.

The six dimensions, and what each measures on the real data
------------------------------------------------------------
1. source_reliability — weakest Source Authority Score rank over a
   requirement's mappings (common.SOURCE_AUTHORITY_RANK). No
   correctness ground truth exists for real rows (no independent
   expert review), so the real-data verdict is INSUFFICIENT_DATA
   by construction; the dimension is measured, not calibrated.
2. mapping_confidence — the CSV Confidence band per mapping row.
   Correctness proxy: the Phase 1 contradiction detector's
   findings (a flagged row is treated as "not correct as written"
   for calibration purposes only — a flag is a review item, not a
   proof of error; the proxy is stated wherever it is used).
3. evidence_completeness — share of a requirement's Partial rows
   with non-empty Evidence_Examples, banded COMPLETE / PARTIAL /
   EMPTY / UNKNOWN (no Partial rows). Cross-tabulated against the
   requirement's Confidence band.
4. applicability_confidence — whether the requirement's Applies_To
   names a bounded actor class (from a curated actor lexicon) or a
   generic one. Cross-tabulated against Confidence.
5. temporal_validity — days since last verification (max of
   Snapshot_Date / Last_Reviewed) against the framework's decay
   threshold (common.DECAY_THRESHOLDS_DAYS, governing class per
   framework): FRESH / DUE / STALE. Cross-tabulated against
   Confidence.
6. algorithmic_certainty — agreement between independent detectors
   on the same rows: the Phase 1 findings against the
   claim-evidence heuristic's labels, and algorithm D's flag state
   against Confidence. Agreement is reported as counts; two
   detectors agreeing does not prove correctness, it proves they
   see the same thing.

Baseline comparison
-------------------
The baseline is the universal-score approach: map each dimension
to a 0–1 score, average them per requirement, and report the mean.
On the real data the engine computes that mean AND the count of
requirements where the mean hides a failure — a requirement whose
mean sits in the middle band (0.4–0.7) while at least one dimension
is at its worst value. The count is the baseline's defect, stated
as a number: a single score cannot say which dimension failed, so
it cannot say what to fix.

Prior art and originality
-------------------------
Classification: (c) adaptation of established methods.
Calibration measurement — reliability diagrams, expected
calibration error, the Brier score (Brier 1950) and its Murphy
decomposition into reliability / resolution / uncertainty, and
proper scoring rules (Gneiting & Raftery 2007) — is established
machine-learning practice, developed for probabilistic forecasts.
What is original here is only the application: the ordinal
reliability table (bands + exact fractions + monotonicity verdict)
applied to this package's confidence bands and its six separate
confidence dimensions, with the explicit refusal to compute ECE /
Brier / a universal score where the inputs do not support them.
This is NOT a novel algorithm in the research sense and is not
claimed as one.

Inputs
------
Calibration items (injected labelled items, or the package's own
rows), mapping-row dicts and requirement-row dicts (the eight CSVs,
or injected rows), and a reference date (default 2026-12-04).
``run()`` defaults to the real package data.

Outputs
-------
``run()`` returns a JSON-serialisable dict: one reliability table
per dimension, the cross-dimension verdicts, the detector-agreement
counts, the universal-score refusal, and the baseline comparison
(the universal mean and the hidden-failure count). Every rate is an
exact fraction (``"3/238"``) with its counts alongside.

Assumptions and limits
-----------------------
* No correctness ground truth exists for real mapping rows: no
  independent expert review has ever been done, and the ISO/IEC
  42001 standard text was never read for any row. Real-data
  calibration therefore uses PROXIES (detector flags), and every
  proxy is labelled as one. A proxy verdict is about the proxy, not
  about legal correctness.
* The Phase 1 flag proxy is weak by design: 6 flagged rows out of
  387. A calibration verdict on 6 items is INSUFFICIENT_DATA, and
  the engine says so rather than claiming High and Medium are (or
  are not) calibrated.
* The claim-evidence heuristic labels 300/387 rows "inconsistent"
  because of its own denominator defect (ALGORITHM_CATALOG.md); it
  is used in the agreement dimension only as "the heuristic's
  label", never as correctness.
* Bands are ordinal. No numeric forecast is invented for any band,
  and no ECE / Brier score is emitted anywhere in this module.
* Deterministic, standard library only, no network.
"""

import json
from collections import Counter, defaultdict
from datetime import date
from fractions import Fraction
from pathlib import Path

ALGORITHM = {
    "id": "confidence-calibration",
    "name": "Confidence Calibration",
    "classification": ("(c) adaptation of established methods — "
                       "reliability-table calibration (Brier 1950; "
                       "Gneiting & Raftery 2007) applied ordinally to "
                       "this package's confidence bands and six "
                       "separate confidence dimensions; NOT a novel "
                       "algorithm"),
}

# Package root is the parent of this ``algorithms/`` directory.
PKG_ROOT = Path(__file__).resolve().parent.parent

REFERENCE_DATE = date(2026, 12, 4)

# Minimum labelled items per band for a calibration verdict. Below
# this, the verdict is INSUFFICIENT_DATA — a small sample cannot
# support a claim about a band. Stated convention, not a
# measurement.
MIN_N_PER_BAND = 10

# Band order, best first. Calibration requires observed correct
# rates to be monotone in this order.
BAND_ORDER = ("High", "Medium", "Low")

# The six dimensions, measured separately and never aggregated.
DIMENSIONS = ("source_reliability", "mapping_confidence",
              "evidence_completeness", "applicability_confidence",
              "temporal_validity", "algorithmic_certainty")

# Actor words that make an Applies_To a bounded actor class rather
# than a generic one. Curated from the package's own Applies_To
# values; a requirement naming none of these is GENERIC.
ACTOR_WORDS = ("provider", "deployer", "developer",
               "frontier developer", "large frontier developer",
               "employer", "organisation", "organization",
               "operator", "importer", "distributor",
               "authorised representative",
               "authorized representative", "notified body",
               "market surveillance authority", "user",
               "employee", "covered employee")


def parse_date(value):
    """Parse an ISO date string (or a date) to a date, or None."""
    if value is None:
        return None
    if isinstance(value, date):
        return value
    text = str(value).strip()
    if not text:
        return None
    try:
        year, month, day = (int(part) for part in text.split("-"))
        return date(year, month, day)
    except (ValueError, TypeError):
        return None


def _frac_str(frac):
    """An exact Fraction as "n/d" (or "n" when d == 1)."""
    frac = Fraction(frac)
    if frac.denominator == 1:
        return str(frac.numerator)
    return "%d/%d" % (frac.numerator, frac.denominator)


def reliability_table(items, dimension):
    """Calibration table for one dimension over labelled items.

    ``items`` are ``{"item_id", "dimension", "band", "correct"}``
    dicts; only items of ``dimension`` with ``correct`` True/False
    are labelled (``correct`` None = unlabelled, counted separately
    and never treated as correct or incorrect). Returns per-band
    counts, observed correct rates as exact fractions, the
    discrimination gap (observed High minus observed Low), and a
    verdict: CALIBRATED / OVERCONFIDENT / UNDERCONFIDENT /
    INSUFFICIENT_DATA. The verdict rules are in the module
    docstring; the table carries the counts so any reader can
    recompute it.
    """
    bands = {}
    unlabelled = 0
    for item in items or []:
        if item.get("dimension") != dimension:
            continue
        band = item.get("band")
        if band not in BAND_ORDER:
            continue
        correct = item.get("correct")
        if correct is None:
            unlabelled += 1
            continue
        entry = bands.setdefault(band, {"n": 0, "n_correct": 0})
        entry["n"] += 1
        if correct:
            entry["n_correct"] += 1
    table = {}
    for band in BAND_ORDER:
        entry = bands.get(band, {"n": 0, "n_correct": 0})
        n, n_correct = entry["n"], entry["n_correct"]
        table[band] = {
            "n": n, "n_correct": n_correct,
            "observed_rate": (_frac_str(Fraction(n_correct, n))
                              if n else None),
        }
    labelled_bands = [b for b in BAND_ORDER if table[b]["n"] > 0]
    n_incorrect = sum(table[b]["n"] - table[b]["n_correct"]
                      for b in labelled_bands)
    if not labelled_bands:
        verdict = "INSUFFICIENT_DATA"
        verdict_reason = "no labelled items in any band"
    elif n_incorrect < MIN_N_PER_BAND:
        # Calibration is a claim about the incorrect items: with
        # fewer than MIN_N of them in total, no band rate can be
        # estimated. (On the real data this is the binding
        # constraint: 6 flagged rows out of 387.)
        verdict = "INSUFFICIENT_DATA"
        verdict_reason = ("only %d incorrect items in total (fewer "
                          "than %d): band rates cannot be estimated"
                          % (n_incorrect, MIN_N_PER_BAND))
    elif any(table[b]["n"] < MIN_N_PER_BAND for b in labelled_bands):
        verdict = "INSUFFICIENT_DATA"
        verdict_reason = ("fewer than %d labelled items in at least "
                          "one band (%s)"
                          % (MIN_N_PER_BAND,
                             {b: table[b]["n"] for b in labelled_bands}))
    else:
        rates = {b: Fraction(table[b]["n_correct"], table[b]["n"])
                 for b in labelled_bands}
        ordered = [rates[b] for b in BAND_ORDER if b in rates]
        if all(ordered[i] >= ordered[i + 1]
               for i in range(len(ordered) - 1)):
            verdict = "CALIBRATED"
            verdict_reason = ("observed correct rates are monotone in "
                              "band order: %s"
                              % {b: _frac_str(rates[b])
                                 for b in labelled_bands})
        elif "High" in rates and "Medium" in rates \
                and rates["High"] < rates["Medium"]:
            verdict = "OVERCONFIDENT"
            verdict_reason = ("observed High rate (%s) is below the "
                              "observed Medium rate (%s): the bands "
                              "rank correctness backwards"
                              % (_frac_str(rates["High"]),
                                 _frac_str(rates["Medium"])))
        elif "Low" in rates and "Medium" in rates \
                and rates["Low"] > rates["Medium"]:
            verdict = "UNDERCONFIDENT"
            verdict_reason = ("observed Low rate (%s) is above the "
                              "observed Medium rate (%s)"
                              % (_frac_str(rates["Low"]),
                                 _frac_str(rates["Medium"])))
        else:
            verdict = "CALIBRATED"
            verdict_reason = ("observed correct rates are monotone in "
                              "band order: %s"
                              % {b: _frac_str(rates[b])
                                 for b in labelled_bands})
    gap = None
    if table["High"]["n"] and table["Low"]["n"]:
        gap = _frac_str(
            Fraction(table["High"]["n_correct"], table["High"]["n"])
            - Fraction(table["Low"]["n_correct"], table["Low"]["n"]))
    return {"dimension": dimension, "bands": table,
            "unlabelled_items": unlabelled,
            "discrimination_gap_high_minus_low": gap,
            "verdict": verdict, "verdict_reason": verdict_reason}


def calibration_report(items):
    """One reliability table per dimension; no aggregation.

    Returns ``{"dimensions": {dimension: table}, "verdicts":
    {dimension: verdict}}``. Dimensions with no items at all report
    INSUFFICIENT_DATA with zero counts — an empty dimension is a
    missing measurement, not a passing one.
    """
    tables = {}
    verdicts = {}
    for dimension in DIMENSIONS:
        table = reliability_table(items, dimension)
        tables[dimension] = table
        verdicts[dimension] = table["verdict"]
    return {"dimensions": tables, "verdicts": verdicts}


def universal_score(*args, **kwargs):
    """Refuse to compute a universal compliance score.

    Raises ValueError, always. A single number averaging source
    reliability, mapping confidence, evidence completeness,
    applicability, temporal validity and algorithmic certainty would
    let a strong dimension compensate for a failed one and would
    read as a compliance verdict, which no component supports. The
    refusal is implemented here so tests can assert it, mirroring
    ``source_integrity.propose_substitution`` refusing an
    undocumented substitution.
    """
    raise ValueError(
        "refusing to compute a universal compliance score: the six "
        "confidence dimensions are incommensurable (source authority "
        "is not evidence completeness; a fresh date is not a verified "
        "verdict) and a mean would let a strong dimension compensate "
        "for a failed one. Read the six reliability tables, not a "
        "single number.")


# ------------------------------------------------------- real-data measures
def _requirement_confidence_band(rows):
    """A requirement's Confidence band from its mapping rows.

    "High" when all rows are High, "Medium" when all are Medium,
    "Mixed" otherwise (including no rows). "Mixed" is not a band in
    BAND_ORDER, so mixed requirements are excluded from the
    calibration tables and counted separately.
    """
    bands = {(r.get("Confidence") or "").strip() for r in rows}
    if bands == {"High"}:
        return "High"
    if bands == {"Medium"}:
        return "Medium"
    return "Mixed"


def _evidence_completeness_band(rows):
    """COMPLETE / PARTIAL / EMPTY / UNKNOWN for a requirement.

    Over its Partial rows only (None rows carry no evidence artifacts
    by construction): COMPLETE when every Partial row has
    non-empty Evidence_Examples, PARTIAL when some do and some do
    not, EMPTY when none do, UNKNOWN when the requirement has no
    Partial rows.
    """
    partial = [r for r in rows
               if (r.get("Match_Strength") or "") == "Partial"]
    if not partial:
        return "UNKNOWN"
    filled = [r for r in partial
              if (r.get("Evidence_Examples") or "").strip()]
    if len(filled) == len(partial):
        return "COMPLETE"
    if not filled:
        return "EMPTY"
    return "PARTIAL"


def _applicability_band(row):
    """SPECIFIC when Applies_To names a bounded actor class, else
    GENERIC. The lexicon is ACTOR_WORDS; a requirement whose
    Applies_To names no actor word is generic — the duty's
    applicability is unbounded in the text as recorded."""
    applies = (row.get("Applies_To") or "").lower()
    return ("SPECIFIC" if any(word in applies for word in ACTOR_WORDS)
            else "GENERIC")


def _temporal_band(row, reference_date):
    """FRESH / DUE / STALE for a requirement row.

    Last verification is max(Snapshot_Date, Last_Reviewed); the
    threshold is the framework's governing class
    (common.DECAY_THRESHOLDS_DAYS): FRESH within the threshold,
    DUE within twice it, STALE beyond. The 2x DUE boundary is the
    stated convention from REGULATORY_INTELLIGENCE.md §6, not a
    legal rule.
    """
    from . import common
    fw = (row.get("framework") or "").strip()
    governing = common.DECAY_GOVERNING_CLASS.get(fw)
    threshold = common.DECAY_THRESHOLDS_DAYS.get(governing)
    last = None
    for field in ("Snapshot_Date", "Last_Reviewed"):
        parsed = parse_date(row.get(field))
        if parsed is not None and (last is None or parsed > last):
            last = parsed
    if last is None or threshold is None:
        return "UNKNOWN"
    age = (reference_date - last).days
    if age <= threshold:
        return "FRESH"
    if age <= 2 * threshold:
        return "DUE"
    return "STALE"


def measure_dimensions(mappings, requirements, reference_date=None):
    """The six dimensions over the real package rows.

    Returns ``{"per_requirement": [...], "cross_tabs": {...},
    "labelled_items": [...]}``. ``labelled_items`` are calibration
    items for the mapping_confidence dimension only — the only
    dimension with an independent correctness proxy on real data
    (the Phase 1 detector's findings). Every other dimension's
    items are unlabelled (correct None) on real data: no correctness
    ground truth exists, and the tables say INSUFFICIENT_DATA.
    """
    from . import common, contradiction
    ref = parse_date(reference_date) or REFERENCE_DATE
    rows_by_req = defaultdict(list)
    for row in mappings or []:
        rows_by_req[row.get("Req_ID")].append(row)
    req_by_id = {r.get("Req_ID"): r for r in requirements or []}

    flagged = {(f["req_id"], f["control_id"])
               for f in contradiction.detect_contradictions(mappings)}
    labelled_items = []
    for row in mappings or []:
        key = (row.get("Req_ID"), row.get("Control_ID"))
        labelled_items.append({
            "item_id": "%s x %s" % key,
            "dimension": "mapping_confidence",
            "band": (row.get("Confidence") or "").strip(),
            # Proxy: a Phase 1 flag means "not correct as written"
            # for calibration purposes only. A flag is a review
            # item, not a proof of error — the proxy is stated here
            # and in every output that uses it.
            "correct": key not in flagged,
            "proxy": "phase1_detector_flag",
        })

    per_requirement = []
    for req_id in sorted(req_by_id):
        req = req_by_id[req_id]
        rows = rows_by_req.get(req_id, [])
        weakest = None
        for row in rows:
            rank = common.SOURCE_AUTHORITY_RANK.get(
                (row.get("Source_Type") or "").strip())
            if rank is not None and (weakest is None or rank > weakest):
                weakest = rank
        per_requirement.append({
            "req_id": req_id,
            "framework": req.get("framework", ""),
            "confidence_band": _requirement_confidence_band(rows),
            "source_reliability_rank": weakest,
            "evidence_completeness": _evidence_completeness_band(rows),
            "applicability": _applicability_band(req),
            "temporal_validity": _temporal_band(req, ref),
            "mapping_rows": len(rows),
        })

    cross_tabs = {}
    # Mapping confidence vs Phase 1 flags (the calibration proxy).
    flag_by_band = defaultdict(lambda: {"n": 0, "flagged": 0})
    for item in labelled_items:
        entry = flag_by_band[item["band"]]
        entry["n"] += 1
        if not item["correct"]:
            entry["flagged"] += 1
    cross_tabs["mapping_confidence_vs_phase1_flags"] = {
        band: {"n": entry["n"], "flagged": entry["flagged"],
               "flag_rate": _frac_str(Fraction(entry["flagged"],
                                               entry["n"]))
               if entry["n"] else None}
        for band, entry in sorted(flag_by_band.items())}
    # Confidence band vs each other dimension (does Confidence
    # separate the dimensions?).
    for dim in ("source_reliability_rank", "evidence_completeness",
                "applicability", "temporal_validity"):
        tab = defaultdict(Counter)
        for entry in per_requirement:
            tab[entry["confidence_band"]][str(entry[dim])] += 1
        cross_tabs["confidence_vs_%s" % dim] = {
            band: dict(sorted(counts.items()))
            for band, counts in sorted(tab.items())}
    return {"per_requirement": per_requirement,
            "cross_tabs": cross_tabs,
            "labelled_items": labelled_items}


def detector_agreement(mappings, requirements, reference_date=None):
    """Agreement between independent detectors on the same rows.

    Compares the Phase 1 contradiction detector's flagged rows
    against the claim-evidence heuristic's labels on the same rows,
    and algorithm D's flagged requirements against the Confidence
    bands. Agreement is reported as counts; two detectors agreeing
    does not prove correctness, it proves they see the same thing.
    The claim-evidence heuristic's "inconsistent" label is used as
    the heuristic's label, never as correctness (its denominator
    defect is documented in ALGORITHM_CATALOG.md).
    """
    from . import claim_evidence, contradiction, evidence_integrity
    flagged_phase1 = {(f["req_id"], f["control_id"])
                      for f in contradiction.detect_contradictions(
                          mappings)}
    heuristic = claim_evidence.run(requirements=requirements,
                                   mappings=mappings)
    heuristic_label = {(r["requirement"], r["control"]): r["label"]
                       for r in heuristic["rows"]}
    agreement = Counter()
    for key in flagged_phase1:
        agreement["phase1_flagged_%s"
                  % heuristic_label.get(key, "unknown")] += 1
    total_inconsistent = sum(
        1 for label in heuristic_label.values()
        if label == "inconsistent")
    # Algorithm D flags, per requirement, against Confidence bands.
    # The flag field is ``low_integrity_flag`` (composite below the
    # 0.50 threshold); the catalog's "93 of 101 flagged" counts it.
    integrity = evidence_integrity.run(mapping_rows=mappings,
                                       requirement_rows=requirements)
    d_flagged = {r["requirement"] for r in integrity["requirements"]
                 if r.get("low_integrity_flag")}
    rows_by_req = defaultdict(list)
    for row in mappings or []:
        rows_by_req[row.get("Req_ID")].append(row)
    d_by_band = defaultdict(lambda: {"n": 0, "flagged": 0})
    for req_id, rows in rows_by_req.items():
        band = _requirement_confidence_band(rows)
        entry = d_by_band[band]
        entry["n"] += 1
        if req_id in d_flagged:
            entry["flagged"] += 1
    return {
        "phase1_flagged_rows": len(flagged_phase1),
        "phase1_flagged_by_heuristic_label": dict(agreement),
        "heuristic_inconsistent_rows_total": total_inconsistent,
        "algorithm_d_flagged_requirements": len(d_flagged),
        "algorithm_d_flagged_by_confidence_band": {
            band: dict(entry)
            for band, entry in sorted(d_by_band.items())},
        "note": ("Agreement counts only. The heuristic SKIPS None "
                 "rows (no evidence artifacts by construction), so "
                 "all 6 Phase 1 flagged rows — all None rows — read "
                 "'skipped' from the heuristic: the two detectors "
                 "cannot agree or disagree on them, because the "
                 "heuristic does not judge None rows at all. The "
                 "heuristic's 'inconsistent' label is its own label, "
                 "not correctness; algorithm D flags evidence "
                 "quality, not legal correctness."),
    }


def _dimension_score_0_to_1(entry):
    """0–1 score per dimension, for the BASELINE ONLY.

    This mapping exists solely to demonstrate the universal-score
    baseline's defect (it is the thing the engine refuses to ship).
    The scores are stated conventions, not measurements: source rank
    1 -> 1.0 stepping down 0.2 per rank; Confidence High -> 1.0,
    Medium -> 0.5, Mixed -> 0.5; completeness COMPLETE -> 1.0,
    PARTIAL -> 0.5, EMPTY -> 0.0, UNKNOWN -> 0.0; applicability
    SPECIFIC -> 1.0, GENERIC -> 0.0; temporal FRESH -> 1.0, DUE ->
    0.5, STALE -> 0.0, UNKNOWN -> 0.0.
    """
    scores = {}
    rank = entry["source_reliability_rank"]
    scores["source_reliability"] = (
        max(0.0, 1.0 - 0.2 * (rank - 1)) if rank is not None else 0.0)
    scores["mapping_confidence"] = {
        "High": 1.0, "Medium": 0.5, "Mixed": 0.5}.get(
            entry["confidence_band"], 0.0)
    scores["evidence_completeness"] = {
        "COMPLETE": 1.0, "PARTIAL": 0.5, "EMPTY": 0.0,
        "UNKNOWN": 0.0}.get(entry["evidence_completeness"], 0.0)
    scores["applicability_confidence"] = (
        1.0 if entry["applicability"] == "SPECIFIC" else 0.0)
    scores["temporal_validity"] = {
        "FRESH": 1.0, "DUE": 0.5, "STALE": 0.0,
        "UNKNOWN": 0.0}.get(entry["temporal_validity"], 0.0)
    # Algorithmic certainty has no per-requirement 0-1 form in this
    # engine; the baseline omits it and says so (a sixth dimension
    # the single number cannot even represent).
    return scores


def baseline_universal_mean(per_requirement):
    """The universal-score baseline, computed to be rejected.

    Returns the per-requirement mean of the five scorable dimensions
    (algorithmic certainty omitted — it has no per-requirement 0–1
    form) and the hidden-failure count: requirements whose mean sits
    in the middle band (0.4–0.7) while at least one dimension is at
    its worst value (0.0). The count is the baseline's defect, as a
    number: a single score cannot say which dimension failed, so it
    cannot say what to fix.
    """
    means = []
    hidden_failures = []
    for entry in per_requirement:
        scores = _dimension_score_0_to_1(entry)
        mean = sum(scores.values()) / len(scores)
        means.append({"req_id": entry["req_id"],
                      "universal_mean": round(mean, 4),
                      "dimension_scores": scores})
        if 0.4 <= mean <= 0.7 and min(scores.values()) == 0.0:
            hidden_failures.append({
                "req_id": entry["req_id"],
                "universal_mean": round(mean, 4),
                "worst_dimensions": sorted(
                    k for k, v in scores.items() if v == 0.0),
                "dimension_scores": scores})
    return {"per_requirement_means": means,
            "hidden_failure_count": len(hidden_failures),
            "hidden_failures": hidden_failures,
            "note": ("The universal mean is computed here ONLY as a "
                     "baseline to be rejected: it averages "
                     "incommensurable dimensions, omits algorithmic "
                     "certainty entirely (no per-requirement 0-1 "
                     "form), and hides which dimension failed. "
                     "universal_score() refuses to produce it as a "
                     "result.")}


def run(mappings=None, requirements=None, items=None, pkg_root=None,
        reference_date=None, **kwargs):
    """Run Confidence Calibration.

    Injected ``mappings`` / ``requirements`` / ``items`` override the
    package data (benchmarks / tests). When omitted, the eight real
    CSVs are read. ``items`` are labelled calibration items for the
    reliability tables; when omitted, the real-data labelled items
    are the mapping rows with the Phase 1 flag proxy (see
    ``measure_dimensions``). Returns one reliability table per
    dimension, the detector-agreement counts, the universal-score
    refusal, and the baseline comparison.
    """
    from . import common
    ref = parse_date(reference_date) or REFERENCE_DATE
    root = Path(pkg_root) if pkg_root is not None else PKG_ROOT
    if mappings is None:
        mappings = common.load_mapping_rows(root)
    else:
        mappings = list(mappings)
    if requirements is None:
        requirements = common.load_requirement_rows(root)
    else:
        requirements = list(requirements)

    measured = measure_dimensions(mappings, requirements, ref)
    if items is None:
        items = measured["labelled_items"]
    else:
        items = list(items)
    report = calibration_report(items)
    agreement = detector_agreement(mappings, requirements, ref)
    baseline = baseline_universal_mean(measured["per_requirement"])
    try:
        universal_score()
        refusal = None
    except ValueError as exc:
        refusal = str(exc)

    return {
        "algorithm": ALGORITHM["name"],
        "classification": ALGORITHM["classification"],
        "reference_date": ref.isoformat(),
        "dimensions": report["dimensions"],
        "verdicts_by_dimension": report["verdicts"],
        "cross_tabs": measured["cross_tabs"],
        "detector_agreement": agreement,
        "universal_score": None,
        "universal_score_refusal": refusal,
        "baseline_comparison": baseline,
        "note": ("No correctness ground truth exists for real mapping "
                 "rows (no independent expert review; the ISO/IEC "
                 "42001 text was never read). Real-data calibration "
                 "uses the Phase 1 detector flag as a PROXY for "
                 "mapping_confidence only, and every other dimension "
                 "reports INSUFFICIENT_DATA. ECE and the Brier score "
                 "are NOT COMPUTED: the package's confidence is "
                 "ordinal with no stated numeric meaning per band."),
    }


if __name__ == "__main__":
    import sys
    result = run(pkg_root=Path(sys.argv[1]) if len(sys.argv) > 1 else None)
    print(json.dumps(result, indent=2))
