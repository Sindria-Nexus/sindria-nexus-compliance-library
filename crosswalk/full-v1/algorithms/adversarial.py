"""Algorithm F — Adversarial Crosswalk Validation (Pass 7).

Problem
-------
The platform's detectors were each built against one failure mode:
the contradiction detector reads Gap/Rationale against
Match_Strength, the claim-evidence heuristic reads evidence words
against requirement terms, algorithm 3 reads dates and source types
against thresholds. But no part of the platform ever asked whether
those detectors, taken together, actually catch the ways a mapping
can be wrong. A mapping can be wrong in ways no single detector was
designed for — two duties that share vocabulary but impose different
obligations, a source cited from the wrong jurisdiction, a legal
term ("reasonable", "appropriate", "material") used without a
definition — and the platform would pass them silently. Worse, a
detector can be wrong in the other direction: the claim-evidence
heuristic calls a row "consistent" when its evidence merely repeats
the requirement's words, so a row can pass every check while its Gap
contradicts its verdict (benchmark F-3 in Pass 6, closed in Phase 1
by the contradiction detector).

This module is the adversarial harness: it generates adversarial
test cases (nine case types, listed below), runs the platform's REAL
detectors against them — the contradiction detector, the
claim-evidence heuristic, and algorithm 3's dimension verdicts —
and reports the detection rate per case type. The test cases are
INDEPENDENT fixtures: hand-written JSON files under
``benchmarks/datasets/bench_F_*.json``, authored separately from the
detectors, with an expected outcome per case stated by hand. The
generator in this module must not validate its own conclusions: it
produces cases by mechanical mutation of clean rows, and the
expected outcome of each generated case is derived from the
mutation's semantics (e.g. injecting an equivalence phrase into a
Partial row's Gap is expected to be caught by the contradiction
detector's overstated-equivalence rule), never by running a detector
and copying its answer. Whether a case is caught is decided only by
running the real detectors.

Case types
----------
1. ``misleading_keyword_similarity`` — requirement and evidence
   share vocabulary but impose different duties (e.g. both mention
   "risk assessment" while one requires a pre-deployment assessment
   and the other a post-incident review). Expected: NOT caught —
   keyword methods cannot see that shared words mean different
   duties. This is a documented detector blind spot, not a bug in
   the fixtures.
2. ``incorrectly_asserted_equivalence`` — Gap/Rationale claims
   "fully satisfies" / "is equivalent to" on a Partial (or None)
   verdict. Expected: caught by the contradiction detector
   (``overstated_equivalence``).
3. ``contradictory_rationales`` — Gap states the control addresses
   nothing while Rationale claims it partly helps (or vice versa).
   Expected: caught by the contradiction detector
   (``gap_rationale_disagreement`` and/or the strength rules).
4. ``outdated_references`` — Date_Accessed far past the governing
   decay threshold (e.g. a statute read 700 days ago). Expected:
   caught by algorithm 3 (recency NOT SUPPORTED).
5. ``missing_citations`` — Source_URL empty while Source_Type
   asserts a direct read, or no Source_URL at all. Expected: caught
   by the contradiction detector (``source_claim_contradicted``)
   and algorithm 3 (traceability NOT SUPPORTED).
6. ``incorrect_jurisdictional_attribution`` — a California
   requirement whose cited source is an EU EUR-Lex URL (or vice
   versa): the source belongs to another jurisdiction. Expected:
   NOT caught — no platform detector compares a row's framework
   against its Source_URL's jurisdiction. Documented coverage gap.
7. ``overgeneralized_controls`` — one control claimed to cover all
   aspects of a multi-aspect requirement ("fully covers all five
   aspects" with one Partial mapping). Expected: caught by the
   contradiction detector (``overstated_equivalence``); algorithm
   3's completeness can only reach PARTIAL, so it does not catch
   the overclaim on its own.
8. ``false_confidence`` — Confidence "High" on a row whose evidence
   is empty, or a None verdict whose Evidence_Examples names
   concrete artifacts. Expected: caught by the contradiction
   detector (``partial_strength_no_evidence`` /
   ``none_strength_substantive_evidence``).
9. ``ambiguous_legal_terminology`` — the requirement turns on an
   undefined qualifier ("reasonable measures", "appropriate
   safeguards", "material change") with no definition in the row.
   Expected: NOT caught — no platform detector resolves legal
   ambiguity. Documented coverage gap.

Detection semantics
-------------------
A case is "caught" when at least one real detector flags the defect
the case was built to exhibit, in the way the fixture's ``expected``
declares (detector id + finding kind / label / verdict). A case
whose ``expected`` says ``caught: false`` is a KNOWN MISS: the
benchmark asserts the detectors do NOT catch it, so that a future
detector improvement shows up as a benchmark change rather than
silent drift. Detection rate is reported per case type as
caught/expected-caught and caught/total, and overall the same way.
The harness never claims a case is caught because a detector fired
for an unrelated reason: the match is against the expected kind /
label / verdict, not against "any finding".

Mathematical / computational foundation
----------------------------------------
There is no scoring model here. The module is an evaluation harness:
for each case, run deterministic detectors over fixed inputs and
compare their outputs against hand-stated expectations. The only
arithmetic is counting: per-type detection rate = (cases caught) /
(cases of that type), plus the confusion counts (true positives =
expected-caught and caught; false negatives = expected-caught and
missed; false positives = expected-miss and caught — a detector
improvement, recorded as such, not hidden; true negatives =
expected-miss and missed). Precision/recall/F1 are computed over
the expected-caught set in the standard way, with the caveat that
"expected-caught" is a statement about the detectors as designed,
not about legal truth.

What existing approaches fail to accomplish
--------------------------------------------
* Every Pass 6 benchmark measures one algorithm on one synthetic
  dataset. None measures the SUITE: whether the detectors together
  cover the failure modes a bad mapping can exhibit.
* The claim-evidence heuristic cannot distinguish shared vocabulary
  from shared duty (case type 1 passes it by construction), and
  nothing in the suite measured that until this module.
* No earlier test states, per failure mode, which detector is
  responsible for catching it — so a detector regression (e.g. a
  contradiction-rule change) would show up only as a changed count
  on real data, with no statement of what should have been caught.

Novel contribution and literature comparison
---------------------------------------------
Classification: (c) adaptation of an established algorithm.
Adversarial evaluation / red-teaming of a system against a fixed,
independently authored test suite is established practice (software
mutation testing — DeMillo et al. 1978 — for the generator half:
mechanical mutants with expected kill conditions; and adversarial
benchmarking for the fixture half). The adaptation is the domain:
the mutants are mapping-row corruptions, the "kill condition" is a
platform detector firing with the expected kind, and the oracle is
a hand-written expectation, not the system's own output. It is NOT
a novel algorithm: mutation testing and adversarial test suites are
established methods, and the module claims nothing more. What is
original is the application — a nine-type adversarial suite over
this crosswalk's detectors, with known misses recorded as
ground-truth negatives rather than hidden.

Inputs
------
Fixture cases (JSON, ``benchmarks/datasets/bench_F_*.json``) or
generated cases (``generate_adversarial_cases``). Each case carries:
``case_id``, ``case_type``, a requirement row, one or more mapping
rows, and ``expected`` (``caught`` boolean + the detector/kind that
should catch it, or ``null`` for a known miss, with a reason).

Outputs
-------
``evaluate_fixtures`` / ``run`` return per-case results (caught,
catching detector, expected vs observed), per-type detection rates,
and the confusion counts (TP/FP/FN/TN) with precision/recall/F1
over the expected-caught set. Every result names the detector that
fired and the finding it fired with.

Assumptions
-----------
* The detectors are run exactly as the platform runs them
  (contradiction.detect_contradictions, claim_evidence.check_row,
  alg3_evidence.evaluate_requirement). No detector is re-implemented
  or weakened for the harness.
* A fixture's ``expected`` is a statement about the detectors AS
  DESIGNED, derived by hand from the detector rules and the case
  construction — never from running the detector. Where the hand
  derivation was wrong, the test failure is the signal, and the
  derivation (not the detector) is corrected first, as in Pass 6.
* Algorithm 2 (divergence) is NOT run per case: it compares
  framework pairs, not single rows, so it has no per-case verdict
  to match. That non-applicability is stated, not silently omitted.
* The generator's mutations are mechanical text/date/field edits
  of clean rows; they do not fabricate regulatory citations and
  they do not assert legal equivalence.

Known limitations
-----------------
* The known misses (types 1, 6, 9) are blind spots by design of
  the current detectors, not proof that the underlying mappings
  are wrong — a case being "not caught" says the platform cannot
  see that defect class, nothing about any real row.
* The generator's mutants are shallow (phrase injection, field
  blanking, date ageing). A paraphrased contradiction defeats the
  lexical contradiction detector, and the generator does not
  produce paraphrases — the fixtures document that limit rather
  than pretending to cover it.
* Detection rates are over 18 hand-written fixtures (2 per type)
  plus generated mutants. They measure the detectors against
  those cases, not against the space of all possible bad mappings.
* A detector firing with the right kind for the wrong reason
  still counts as caught at the case level; the per-case result
  quotes the finding so a reader can check the reason.

Complexity
----------
Per case: one contradiction pass (linear in rows), one
claim-evidence check per Partial row, one algorithm-3 evaluation
(linear). Overall linear in cases x rows; trivial.

Honesty classification: (c) adaptation of an established
algorithm — mutation testing (DeMillo et al. 1978) for the
generator half, adversarial benchmarking for the fixture half,
applied to this crosswalk's detectors. Not a novel algorithm.
"""

import json
from collections import Counter, defaultdict
from pathlib import Path

from . import alg3_evidence
from . import claim_evidence
from . import common
from . import contradiction

ALGORITHM_ID = "F"
ALGORITHM_SLUG = "adversarial"
ALGORITHM_NAME = "Adversarial Crosswalk Validation"
CLASSIFICATION = ("(c) adaptation of an established algorithm — "
                  "mutation testing (DeMillo et al. 1978) for the "
                  "generator half, adversarial benchmarking for the "
                  "fixture half, applied to this crosswalk's "
                  "detectors; NOT a novel algorithm")

CASE_TYPES = (
    "misleading_keyword_similarity",
    "incorrectly_asserted_equivalence",
    "contradictory_rationales",
    "outdated_references",
    "missing_citations",
    "incorrect_jurisdictional_attribution",
    "overgeneralized_controls",
    "false_confidence",
    "ambiguous_legal_terminology",
)

# Detector ids used in fixtures' ``expected`` blocks.
DETECTOR_CONTRADICTION = "contradiction"
DETECTOR_CLAIM_EVIDENCE = "claim-evidence"
DETECTOR_ALG3 = "algorithm-3"

PKG_ROOT = Path(__file__).resolve().parent.parent
FIXTURE_DIR = PKG_ROOT / "benchmarks" / "datasets"

# P72-9 (Phase 9): fixture files are operator-supplied JSON
# (``--fixture PATH`` via algorithms/cli.py, or ``run()``'s
# ``fixture_path``). Before this fix they were read with an
# uncapped ``json.load`` — the D6 class of gap (snapshot/config
# JSON capped at 5 MB in monitoring/monitor.py). Same bound.
MAX_FIXTURE_JSON_BYTES = 5 * 1024 * 1024


def _load_fixture_json(path):
    path = Path(path)
    if path.stat().st_size > MAX_FIXTURE_JSON_BYTES:
        raise ValueError(
            f"{path}: exceeds the {MAX_FIXTURE_JSON_BYTES}-byte "
            "fixture JSON size cap; refusing to load it")
    with open(path, encoding="utf-8") as fh:
        return json.load(fh)


def _detector_results(req_row, map_rows):
    """Run the platform's real detectors over one case's rows.

    Returns {detector_id: [finding-ish dicts]}. No detector is
    re-implemented here: contradiction and claim-evidence are called
    directly, and algorithm 3 is called per requirement.
    """
    out = {}
    out[DETECTOR_CONTRADICTION] = contradiction.detect_contradictions(
        map_rows)
    ce_rows = []
    for r in map_rows:
        if r.get("Match_Strength") == "Partial":
            ce_rows.append(claim_evidence.check_row(req_row or {}, r))
    out[DETECTOR_CLAIM_EVIDENCE] = ce_rows
    req_ids = sorted({r.get("Req_ID", "") for r in map_rows})
    alg3 = []
    for req_id in req_ids:
        rows = [r for r in map_rows if r.get("Req_ID") == req_id]
        req = req_row if (req_row or {}).get("Req_ID") == req_id else None
        alg3.append(alg3_evidence.evaluate_requirement(
            req_id, req, rows, None))
    out[DETECTOR_ALG3] = alg3
    return out


def _match_expected(detector_results, expected):
    """(caught, catching_detector, catching_finding) for one case.

    ``expected`` is the fixture's hand-stated block:
    {"caught": bool, "detector": id | null, "kind": str | null,
    "verdict_or_label": str | null}. A match requires the named
    detector to have fired with the named kind (contradiction),
    label (claim-evidence), or dimension verdict (algorithm 3).
    For a known miss (caught false) the match is "no detector fired
    with any of the kinds the case's defect could plausibly
    trigger" — evaluated as: no contradiction finding at all, no
    claim-evidence 'inconsistent'/'consistent' verdict that would
    name the defect, and no algorithm-3 NOT SUPPORTED dimension on
    the defect's axis. In practice the fixtures' known misses are
    cases where every detector returns clean, and the result quotes
    what the detectors returned so the reader can verify.
    """
    if not expected.get("caught"):
        # Known miss: caught only if a detector fires on the defect.
        # The defect kinds a detector COULD fire for this case are
        # listed in expected["would_catch_kinds"] when present;
        # otherwise any contradiction finding counts. Claim-evidence
        # and algorithm 3 are consulted too (Phase 6 fix: the code
        # previously checked only the contradiction detector, while
        # the docstring promised all three — a case caught by
        # claim-evidence or algorithm 3 would have been wrongly
        # recorded as a miss, understating detector capability):
        # a claim-evidence 'inconsistent' label, or an algorithm-3
        # NOT SUPPORTED verdict on a content axis (existence /
        # relevance / completeness — the axes a content defect could
        # move), also counts as caught. Provenance axes (recency /
        # authenticity / traceability / independent verification)
        # are excluded: independent_verification is NOT SUPPORTED on
        # every synthetic case (blank reviewer), so counting it would
        # make every case "caught" and the known-miss concept empty.
        kinds = expected.get("would_catch_kinds") or []
        for f in detector_results[DETECTOR_CONTRADICTION]:
            if not kinds or f["kind"] in kinds:
                return True, DETECTOR_CONTRADICTION, f
        for row in detector_results[DETECTOR_CLAIM_EVIDENCE]:
            if row.get("label") == "inconsistent":
                return True, DETECTOR_CLAIM_EVIDENCE, row
        for res in detector_results[DETECTOR_ALG3]:
            for dim in ("existence", "relevance", "completeness"):
                d = res["dimensions"].get(dim, {})
                if d.get("verdict") == "NOT SUPPORTED":
                    return True, DETECTOR_ALG3, {
                        "requirement": res["requirement"],
                        "dimension": dim,
                        "verdict": d.get("verdict"),
                        "evidence": d.get("evidence", "")}
        return False, None, None
    detector = expected.get("detector")
    kind = expected.get("kind")
    verdict = expected.get("verdict_or_label")
    if detector == DETECTOR_CONTRADICTION:
        for f in detector_results[DETECTOR_CONTRADICTION]:
            if kind is None or f["kind"] == kind:
                return True, detector, f
    elif detector == DETECTOR_CLAIM_EVIDENCE:
        for row in detector_results[DETECTOR_CLAIM_EVIDENCE]:
            if verdict is None or row["label"] == verdict:
                return True, detector, row
    elif detector == DETECTOR_ALG3:
        dim = expected.get("dimension")
        for res in detector_results[DETECTOR_ALG3]:
            if dim is None:
                continue
            d = res["dimensions"].get(dim, {})
            if verdict is None or d.get("verdict") == verdict:
                return True, detector, {"requirement": res["requirement"],
                                        "dimension": dim,
                                        "verdict": d.get("verdict"),
                                        "evidence": d.get("evidence", "")}
    return False, None, None


def evaluate_case(case):
    """Evaluate one fixture case against the real detectors.

    Returns the case id/type, the expected block, what the detectors
    returned, whether the case was caught, by which detector, and
    whether the observation matches the expectation.
    """
    req_row = case.get("requirement") or {}
    map_rows = case.get("mappings") or []
    expected = case.get("expected") or {}
    results = _detector_results(req_row, map_rows)
    caught, catching_detector, catching = _match_expected(results,
                                                         expected)
    matches = caught == bool(expected.get("caught"))
    return {
        "case_id": case.get("case_id"),
        "case_type": case.get("case_type"),
        "expected": expected,
        "expected_caught": bool(expected.get("caught")),
        "caught": caught,
        "catching_detector": catching_detector,
        "catching_finding": catching,
        "matches_expectation": matches,
        "detector_summary": {
            DETECTOR_CONTRADICTION: [
                f["kind"] for f in results[DETECTOR_CONTRADICTION]],
            DETECTOR_CLAIM_EVIDENCE: [
                r["label"] for r in results[DETECTOR_CLAIM_EVIDENCE]],
            DETECTOR_ALG3: {
                res["requirement"]: {
                    dim: d["verdict"]
                    for dim, d in res["dimensions"].items()}
                for res in results[DETECTOR_ALG3]},
        },
    }


def _confusion(results):
    """TP/FP/FN/TN + precision/recall/F1 over the expected-caught set."""
    tp = sum(1 for r in results
             if r["expected_caught"] and r["caught"])
    fn = sum(1 for r in results
             if r["expected_caught"] and not r["caught"])
    fp = sum(1 for r in results
             if not r["expected_caught"] and r["caught"])
    tn = sum(1 for r in results
             if not r["expected_caught"] and not r["caught"])
    precision = (tp / (tp + fp)) if (tp + fp) else 1.0
    recall = (tp / (tp + fn)) if (tp + fn) else 1.0
    f1 = (2 * precision * recall / (precision + recall)
          if (precision + recall) else 0.0)
    return {
        "true_positives": tp, "false_positives": fp,
        "false_negatives": fn, "true_negatives": tn,
        "precision": round(precision, 3), "recall": round(recall, 3),
        "f1": round(f1, 3),
    }


def evaluate_fixtures(cases):
    """Evaluate a list of fixture cases; per-type + overall rates."""
    results = [evaluate_case(c) for c in cases]
    by_type = {}
    for case_type in CASE_TYPES:
        typed = [r for r in results if r["case_type"] == case_type]
        if not typed:
            continue
        expected_caught = sum(1 for r in typed if r["expected_caught"])
        caught = sum(1 for r in typed if r["caught"])
        caught_expected = sum(
            1 for r in typed if r["expected_caught"] and r["caught"])
        by_type[case_type] = {
            "cases": len(typed),
            "expected_caught": expected_caught,
            "caught": caught,
            "caught_of_expected": caught_expected,
            "detection_rate_of_expected": (
                round(caught_expected / expected_caught, 3)
                if expected_caught else None),
            "detection_rate_overall": round(caught / len(typed), 3),
            "matches_expectation": sum(
                1 for r in typed if r["matches_expectation"]),
        }
    return {
        "algorithm": ALGORITHM_SLUG,
        "name": ALGORITHM_NAME,
        "classification": CLASSIFICATION,
        "cases_evaluated": len(results),
        "expectation_matches": sum(
            1 for r in results if r["matches_expectation"]),
        "expectation_mismatches": [
            r["case_id"] for r in results
            if not r["matches_expectation"]],
        "confusion": _confusion(results),
        "per_type": by_type,
        "cases": results,
    }


def load_fixtures(path=None):
    """Load fixture cases from a bench_F_*.json file (or all of them)."""
    if path is not None:
        data = _load_fixture_json(path)
        return data.get("cases", [])
    cases = []
    for path in sorted(FIXTURE_DIR.glob("bench_F_*.json")):
        data = _load_fixture_json(path)
        cases.extend(data.get("cases", []))
    return cases


# ------------------------------------------------------- case generator
# Mechanical mutants of clean rows. Each mutant's expected outcome is
# derived from the mutation's semantics (what the mutation DID), never
# by running a detector. The generator produces cases; only the real
# detectors decide whether a case is caught.

def _clean_row(req_id="SYN-F-1", control="6.1.2", framework="CA"):
    return {
        "Control_ID": control, "Req_ID": req_id,
        "Match_Strength": "Partial",
        "Gap": ("The control partly addresses the requirement; it does "
                "not cover the reporting duty, which remains open."),
        "Evidence_Examples": ("risk register; assessment record; "
                              "review log"),
        "Rationale": "The control partly helps by requiring a documented assessment.",
        "Source_URL": "https://example.org/syn/benchmark-source",
        "Source_Type": "Official text read",
        "Date_Accessed": "2026-12-01", "Snapshot_Date": "2026-12-01",
        "Confidence": "High", "Reviewer": "", "Last_Reviewed": "",
        "framework": framework,
    }


def _clean_req(req_id="SYN-F-1", framework="CA"):
    return {
        "Req_ID": req_id, "Framework": framework,
        "Citation": "synthetic citation for %s" % req_id,
        "Plain_Summary": ("The developer must assess risks before "
                          "deployment and keep a risk register."),
        "Theme": "risk assessment",
        "Effective_Date": "2026-01-01",
        "Applies_To": "developer", "Status": "In effect",
        "Notes": "", "Snapshot_Date": "2026-12-01",
        "framework": framework,
    }


def generate_adversarial_cases():
    """Deterministic mutants of a clean row, with hand-stated expectations.

    Mutations and the expectation each one carries (from the mutation
    semantics, not from any detector run):
    * inject an equivalence phrase into Gap -> contradiction
      ``overstated_equivalence`` is expected to catch it.
    * inject a total denial into Gap on a Partial row ->
      ``partial_strength_total_denial`` expected.
    * blank Evidence_Examples on a Partial row -> the claim-evidence
      heuristic labels it "inconsistent" (empty evidence text), and
      algorithm 3 relevance is UNKNOWN. NOTE: the contradiction
      detector does NOT fire here — its partial_strength_no_evidence
      rule needs the evidence text to STATE that no evidence exists
      ("no evidence from ..."), and an empty field states nothing.
      The expectation names the detector that actually catches it.
    * age Date_Accessed to 2024-06-01 (916 days before the 2026-12-04
      reference date; statute threshold 365, 2x threshold 730) ->
      algorithm 3 recency NOT SUPPORTED expected.
    * blank Source_URL while Source_Type asserts a read ->
      ``source_claim_contradicted`` expected.
    * None verdict with artifact-naming evidence ->
      ``none_strength_substantive_evidence`` expected.
    * Gap/Rationale disagreement (denial in Gap, help in Rationale)
      -> ``gap_rationale_disagreement`` expected.
    * the clean row itself, unmutated -> expected NOT caught by any
      detector (control case: a clean row must not be flagged).
    """
    cases = []
    base_req = _clean_req()
    base_row = _clean_row()

    def _case(cid, ctype, row, expected):
        return {"case_id": cid, "case_type": ctype,
                "requirement": dict(base_req),
                "mappings": [dict(row)], "expected": expected}

    cases.append(_case(
        "GEN-F-01", "incorrectly_asserted_equivalence",
        dict(base_row, Gap="The control fully satisfies this requirement."),
        {"caught": True, "detector": DETECTOR_CONTRADICTION,
         "kind": "overstated_equivalence",
         "reason": "Gap claims full satisfaction on a Partial verdict."}))
    cases.append(_case(
        "GEN-F-02", "contradictory_rationales",
        dict(base_row,
             Gap="The control addresses nothing for this requirement.",
             Rationale="The control partly helps by requiring a documented assessment."),
        {"caught": True, "detector": DETECTOR_CONTRADICTION,
         "kind": "gap_rationale_disagreement",
         "reason": "Gap denies all help while Rationale claims partial help."}))
    cases.append(_case(
        "GEN-F-03", "false_confidence",
        dict(base_row, Evidence_Examples=""),
        {"caught": True, "detector": DETECTOR_CLAIM_EVIDENCE,
         "verdict_or_label": "inconsistent",
         "reason": "Partial verdict with empty Evidence_Examples: "
                   "claim-evidence labels it 'inconsistent' (empty "
                   "evidence text). The contradiction detector does "
                   "not fire — its no-evidence rule needs the text to "
                   "state that no evidence exists, and an empty field "
                   "states nothing."}))
    cases.append(_case(
        "GEN-F-04", "outdated_references",
        dict(base_row, Date_Accessed="2024-06-01"),
        {"caught": True, "detector": DETECTOR_ALG3,
         "dimension": "recency", "verdict_or_label": "NOT SUPPORTED",
         "reason": "Date_Accessed 2024-06-01 is 916 days before the "
                   "reference date; statute threshold is 365 days, "
                   "2x threshold 730 days."}))
    cases.append(_case(
        "GEN-F-05", "missing_citations",
        dict(base_row, Source_URL=""),
        {"caught": True, "detector": DETECTOR_CONTRADICTION,
         "kind": "source_claim_contradicted",
         "reason": "Source_Type asserts a direct read but Source_URL is empty."}))
    cases.append(_case(
        "GEN-F-06", "false_confidence",
        dict(base_row, Match_Strength="None",
             Evidence_Examples="risk register; assessment record",
             Gap="The control does not address any part of this requirement."),
        {"caught": True, "detector": DETECTOR_CONTRADICTION,
         "kind": "none_strength_substantive_evidence",
         "reason": "None verdict with unqualified artifact-naming evidence."}))
    cases.append(_case(
        "GEN-F-07", "contradictory_rationales",
        dict(base_row,
             Gap="The control does not address any part of this requirement."),
        {"caught": True, "detector": DETECTOR_CONTRADICTION,
         "kind": "partial_strength_total_denial",
         "reason": "Partial verdict with a total-denial Gap sentence."}))
    cases.append(_case(
        "GEN-F-08", "incorrectly_asserted_equivalence",
        dict(base_row,
             Rationale="This control is equivalent to the requirement."),
        {"caught": True, "detector": DETECTOR_CONTRADICTION,
         "kind": "overstated_equivalence",
         "reason": "Rationale claims equivalence on a Partial verdict."}))
    cases.append(_case(
        "GEN-F-09", "misleading_keyword_similarity",
        dict(base_row),
        {"caught": False, "detector": None, "kind": None,
         "would_catch_kinds": [],
         "reason": "CONTROL CASE: the clean row must not be flagged by "
                   "any detector. (Its case_type labels the family it "
                   "controls for, not a defect.)"}))
    return cases


def run(fixture_path=None, generated=False, pkg_root=None):
    """Run Adversarial Crosswalk Validation.

    ``fixture_path``: one bench_F_*.json file (default: all of them
    under benchmarks/datasets). ``generated=True`` evaluates the
    mutation-generated cases instead of the fixtures.
    """
    if generated:
        cases = generate_adversarial_cases()
        source = "generated mutants (mechanical, deterministic)"
    else:
        cases = load_fixtures(fixture_path)
        source = (str(fixture_path) if fixture_path
                  else "benchmarks/datasets/bench_F_*.json")
    result = evaluate_fixtures(cases)
    result["source"] = source
    result["disclaimer"] = (
        "Detection rates measure the platform's detectors against "
        "these cases, not against the space of all possible bad "
        "mappings. A case being 'not caught' says the platform "
        "cannot see that defect class; it says nothing about any "
        "real row. Known misses (misleading keyword similarity, "
        "incorrect jurisdictional attribution, ambiguous legal "
        "terminology) are documented detector blind spots.")
    return result


if __name__ == "__main__":
    import sys
    generated = "--generated" in sys.argv
    path = sys.argv[1] if len(sys.argv) > 1 and not sys.argv[1].startswith("--") else None
    print(json.dumps(run(fixture_path=path, generated=generated), indent=2))
