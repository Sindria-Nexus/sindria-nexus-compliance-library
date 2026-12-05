"""Tests for Pass 7 Algorithms D, E, F + their benchmark datasets.

Stdlib unittest only, no network. Each algorithm gets:

* unit tests on small synthetic cases (in-test dicts, not the real CSVs);
* benchmark tests that load its dataset from
  ``benchmarks/datasets/bench_{D,E,F}_*.json``, run the algorithm,
  compute precision/recall/F1/false-positive/false-negative rates,
  and assert against the recorded baseline numbers in the dataset
  file's ``ground_truth`` (hand-derived, never copied from the
  algorithm's output);
* real-data tests that load the package and assert structural
  invariants plus the pinned counts measured on the frozen Pass 7
  data (101 requirements, 387 mappings, 13 no-Partial requirements).

A test failure here means either the algorithm or the hand
derivation is wrong. Per the Pass 6 precedent, the derivation is
corrected first when the algorithm implements its documented rule
correctly — the two GEN-F-03 / F-15 expectation corrections (empty
evidence is caught by claim-evidence, not by the contradiction
detector, whose no-evidence rule needs the text to STATE that no
evidence exists) are that precedent applied.
"""

import json
import sys
import unittest
from fractions import Fraction
from pathlib import Path

PKG = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(PKG))

from algorithms import adversarial as adv
from algorithms import blind_spot as bs
from algorithms import claim_evidence as ce
from algorithms import contradiction
from algorithms import evidence_integrity as ei
from benchmarks import benchutil
from benchmarks import metrics

SYN_URL = "https://example.org/syn/benchmark-source"


def _req(rid, fw, summary, theme="", applies="developer",
         eff="2026-01-01", notes="", snap="2026-12-01"):
    return {"Req_ID": rid, "Framework": fw, "Citation": rid,
            "Plain_Summary": summary, "Theme": theme,
            "Effective_Date": eff, "Applies_To": applies,
            "Status": "In effect", "Notes": notes,
            "Snapshot_Date": snap, "framework": fw}


def _map(ctrl, rid, strength="Partial",
         evidence="risk register; assessment record",
         gap="The control partly addresses the requirement.",
         source=SYN_URL, stype="Official text read",
         date="2026-12-01", reviewer=""):
    return {"Control_ID": ctrl, "Req_ID": rid, "Match_Strength": strength,
            "Gap": gap, "Evidence_Examples": evidence,
            "Rationale": "The control partly helps by requiring a "
                         "documented assessment.",
            "Source_URL": source, "Source_Type": stype,
            "Date_Accessed": date, "Snapshot_Date": "2026-12-01",
            "Confidence": "High", "Reviewer": reviewer,
            "Last_Reviewed": "", "framework": "CA"}


# ============================================================== Algorithm D
class TestEvidenceIntegrityUnits(unittest.TestCase):
    def test_strong_requirement_composite(self):
        req = _req("SYN-D1", "CA",
                   "The developer must assess risks before deployment "
                   "and keep a risk register.", theme="risk assessment")
        row = _map("6.1.2", "SYN-D1", reviewer="Independent Reviewer")
        res = ei.evaluate_requirement("SYN-D1", req, [row], None, [])
        # Hand-derived: 0.20*1.0 + 0.15*1.0 + 0.15*0.5 + 0.10*1.0
        #   + 0.10*1.0 + 0.15*1.0 + 0.15*1.0 = 0.925.
        self.assertEqual(res["components"]["source_authority"], 1.0)
        self.assertEqual(res["components"]["evidence_completeness"], 1.0)
        self.assertEqual(res["components"]["traceability"], 0.5)
        self.assertEqual(res["components"]["recency"], 1.0)
        self.assertEqual(res["components"]["directness"], 1.0)
        self.assertEqual(res["components"]["contradiction_free"], 1.0)
        self.assertEqual(res["components"]["verification_status"], 1.0)
        self.assertEqual(res["evidence_quality_composite"], 0.925)
        self.assertFalse(res["low_integrity_flag"])
        self.assertEqual(res["limiting_component"], "traceability")

    def test_stale_mirror_requirement(self):
        req = _req("SYN-D2", "CA",
                   "The developer must assess risks before deployment "
                   "and keep a risk register.", theme="risk assessment")
        row = _map("6.1.2", "SYN-D2", stype="Mirror", date="2024-06-01")
        res = ei.evaluate_requirement("SYN-D2", req, [row], None, [])
        self.assertEqual(res["components"]["source_authority"], 0.1)
        self.assertEqual(res["components"]["recency"], 0.0)
        self.assertEqual(res["components"]["directness"], 0.0)
        self.assertEqual(res["components"]["verification_status"], 0.0)
        self.assertEqual(res["evidence_quality_composite"], 0.395)
        self.assertTrue(res["low_integrity_flag"])

    def test_unmapped_requirement_is_unscored_not_zero(self):
        req = _req("SYN-D4", "CA",
                   "The developer must notify users of material changes.",
                   theme="notification")
        res = ei.evaluate_requirement("SYN-D4", req, [], None, [])
        self.assertTrue(all(v is None for v in res["components"].values()))
        self.assertIsNone(res["evidence_quality_composite"])
        self.assertFalse(res["low_integrity_flag"])

    def test_none_only_requirement_renormalises_weights(self):
        req = _req("SYN-D5", "CA",
                   "The developer must publish an annual transparency "
                   "report.", theme="transparency")
        rows = [_map("6.1.2", "SYN-D5", strength="None",
                     evidence="None — no evidence from this control",
                     gap="The control does not address any part of this "
                         "requirement."),
                _map("9.1", "SYN-D5", strength="None",
                     evidence="None — no evidence from this control",
                     gap="The control does not address any part of this "
                         "requirement.")]
        res = ei.evaluate_requirement("SYN-D5", req, rows, None, [])
        self.assertIsNone(res["components"]["evidence_completeness"])
        # Renormalised weights over 6 known components:
        # 0.2353*1.0 + 0.1765*0.5 + 0.1176*1.0 + 0.1176*1.0
        #   + 0.1765*1.0 + 0.1765*0.0 = 0.735.
        self.assertEqual(res["evidence_quality_composite"], 0.735)
        self.assertTrue(res["low_integrity_flag"])

    def test_no_compliance_percentage_anywhere(self):
        # The module must never emit a compliance score or percentage.
        req = _req("SYN-D1", "CA",
                   "The developer must assess risks before deployment "
                   "and keep a risk register.", theme="risk assessment")
        row = _map("6.1.2", "SYN-D1", reviewer="Independent Reviewer")
        res = ei.evaluate_requirement("SYN-D1", req, [row], None, [])
        blob = json.dumps(res)
        self.assertNotIn("compliance_score", blob)
        self.assertNotIn("compliance_percentage", blob)
        self.assertNotIn("compliance%", blob)
        self.assertIn("evidence_quality_composite", blob)


class TestEvidenceIntegrityBenchmark(unittest.TestCase):
    def setUp(self):
        self.data = benchutil.load_bench_dataset("bench_D_evidence_integrity")
        self.gt = self.data["ground_truth"]
        # Synthetic graph carrying the benchmark source node, so
        # algorithm 3's traceability cross-check (used for the
        # baseline comparison) sees the URL as a graph source node
        # and reaches PARTIAL, as the hand derivation assumes.
        graph = benchutil.synthetic_graph([SYN_URL])
        self.result = ei.run(graph=graph,
                             mapping_rows=self.data["mappings"],
                             requirement_rows=self.data["requirements"])

    def test_benchmark_components_and_composites(self):
        by_id = {r["requirement"]: r
                 for r in self.result["requirements"]}
        for req_id, expected in self.gt["per_requirement_components"].items():
            got = by_id[req_id]
            for key, value in expected.items():
                if key == "low_integrity_flag":
                    self.assertEqual(got["low_integrity_flag"], value,
                                     req_id)
                else:
                    self.assertEqual(got["components"].get(key)
                                     if key != "evidence_quality_composite"
                                     else got["evidence_quality_composite"],
                                     value, (req_id, key))

    def test_benchmark_package_aggregate(self):
        pkg = self.result["package"]
        expected = self.gt["package"]
        self.assertEqual(pkg["component_means"],
                         expected["component_means"])
        self.assertEqual(pkg["mean_per_requirement_composite"],
                         expected["mean_per_requirement_composite"])
        self.assertEqual(pkg["requirement_coverage"],
                         expected["requirement_coverage"])
        self.assertEqual(pkg["evidence_quality_composite"],
                         expected["evidence_quality_composite"])
        self.assertEqual(pkg["limiting_component"],
                         expected["limiting_component"])
        self.assertEqual(pkg["low_integrity_flags"],
                         expected["low_integrity_flags"])
        self.assertEqual(pkg["requirements_scored"],
                         expected["requirements_scored"])

    def test_benchmark_flag_precision_recall_f1(self):
        observed = {r["requirement"] for r in self.result["requirements"]
                    if r["low_integrity_flag"]}
        expected = set(self.gt["flagged_requirements"])
        report = benchutil.classification_report(observed, expected)
        recorded = self.gt["recorded_metrics"]
        self.assertEqual(report["precision"], Fraction(4, 4))
        self.assertEqual(report["recall"], Fraction(4, 4))
        self.assertEqual(report["f1"], Fraction(1, 1))
        self.assertEqual(report["false_positives"], [])
        self.assertEqual(report["false_negatives"], [])
        self.assertEqual(report["precision"],
                         Fraction(recorded["flag_precision"]))
        self.assertEqual(report["recall"],
                         Fraction(recorded["flag_recall"]))
        self.assertEqual(report["f1"], recorded["flag_f1"])

    def test_benchmark_baseline_comparison(self):
        base = self.result["baseline_comparison"]
        expected = self.gt["baseline"]
        self.assertEqual(base["existence_only_score"],
                         expected["existence_only_score"])
        self.assertEqual(base["algorithm3_supported_share"],
                         expected["algorithm3_supported_share"])
        self.assertEqual(base["algorithm3_verdict_counts"],
                         expected["algorithm3_verdict_counts"])
        # The point of the baseline comparison: existence-only (0.667)
        # overstates the evidence base relative to D's composite
        # (0.640), because existence counts stale and empty-evidence
        # Partials as successes while D penalises them.
        self.assertLess(self.result["package"]["evidence_quality_composite"],
                        base["existence_only_score"])

    def test_benchmark_framework_aggregate_equals_package(self):
        # All dataset rows are CA, so the CA aggregate is the package
        # aggregate.
        self.assertEqual(
            self.result["by_framework"]["CA"]["evidence_quality_composite"],
            self.result["package"]["evidence_quality_composite"])

    def test_benchmark_output_is_json_serialisable(self):
        json.dumps(self.result)


class TestEvidenceIntegrityRealData(unittest.TestCase):
    def test_real_data_structure_and_pinned_numbers(self):
        result = ei.run()
        # Pinned counts (frozen Pass 7 data): 101 requirements, 387
        # mappings (326 Partial / 61 None), 238 High / 149 Medium.
        self.assertEqual(result["data"]["requirements"], 101)
        self.assertEqual(result["data"]["mappings"], 387)
        self.assertEqual(len(result["requirements"]), 101)
        # 6 by-design orphans have no rows: unscored, not zero.
        unscored = [r for r in result["requirements"]
                    if r["evidence_quality_composite"] is None]
        self.assertEqual(len(unscored), 6)
        self.assertEqual(result["package"]["requirements_scored"], 95)
        # Measured on the frozen data (see the Pass 7 report): the
        # package evidence-quality composite sits between the
        # existence-only score and the algorithm-3 SUPPORTED share —
        # three different numbers measuring three different things.
        self.assertEqual(
            result["baseline_comparison"]["existence_only_score"], 0.871)
        self.assertEqual(
            result["baseline_comparison"]["algorithm3_supported_share"],
            0.393)
        self.assertEqual(result["package"]["evidence_quality_composite"],
                         0.676)
        self.assertEqual(result["package"]["low_integrity_flags"], 93)
        # The flag rate is dominated by the two known weak components:
        # verification (no independent reviewer exists in the data)
        # and completeness (the claim-evidence topical term).
        causes = result["package"]["flag_causes"]
        self.assertEqual(causes["component_zero:verification_status"], 87)
        self.assertEqual(causes["component_zero:evidence_completeness"], 69)
        # Every composite is labelled as evidence quality, never as
        # compliance; the disclaimer travels with the output.
        self.assertIn("EVIDENCE QUALITY IS NOT COMPLIANCE",
                      result["disclaimer"])
        self.assertNotIn("compliance_score", json.dumps(result))


# ============================================================== Algorithm E
class TestBlindSpotUnits(unittest.TestCase):
    def test_unmapped_and_no_partial(self):
        reqs = [_req("R1", "CA", "Summary one."),
                _req("R2", "CA", "Summary two."),
                _req("R3", "CA", "Summary three.")]
        maps = [_map("6.1.2", "R2", strength="None",
                     evidence="None — no evidence from this control"),
                _map("6.1.2", "R3")]
        findings, _ = bs.find_blind_spots(
            maps, reqs, graph=None, open_items=[], by_design_orphans=set(),
            control_universe=["6.1.2"])
        by_cat = {}
        for f in findings:
            by_cat.setdefault(f["category"], []).append(f["subject"])
        self.assertEqual(by_cat["unmapped_requirement"], ["R1"])
        self.assertEqual(by_cat["no_partial_requirement"], ["R2"])
        self.assertNotIn("R3", by_cat.get("unmapped_requirement", []))

    def test_missing_responsibility_and_open_item(self):
        reqs = [_req("R1", "CA", "Summary one.", applies=""),
                _req("R2", "CA", "Summary two.")]
        maps = [_map("6.1.2", "R1"), _map("6.1.2", "R2")]
        open_items = [{"item_id": "SYN-U-01", "kind": "litigation",
                       "title": "Synthetic open item",
                       "what_is_unverified": "Whether the duty applies.",
                       "requirements": ["R2"]}]
        findings, _ = bs.find_blind_spots(
            maps, reqs, graph=None, open_items=open_items,
            by_design_orphans=set(), control_universe=["6.1.2"])
        subjects = {(f["category"], f["subject"]) for f in findings}
        self.assertIn(("missing_organizational_responsibility", "R1"),
                      subjects)
        self.assertIn(("unresolved_dependency", "R2"), subjects)
        self.assertTrue(all(f["reason"] for f in findings))

    def test_hypothesis_never_presented_as_confirmed(self):
        # Same control, Partial in CA and None in EU, near-identical
        # summaries -> HYPOTHESIS, never CONFIRMED.
        reqs = [_req("CA-X", "CA",
                    "The developer must assess risks before deployment "
                    "and keep a risk register.", theme="risk assessment"),
                _req("EU-X", "EU",
                    "The provider must assess risks before deployment "
                    "and keep a risk register.", theme="risk assessment")]
        maps = [_map("6.1.2", "CA-X"),
                _map("6.1.2", "EU-X", strength="None",
                     evidence="None — no evidence from this control",
                     gap="The control does not address any part of this "
                         "requirement.")]
        findings, _ = bs.find_blind_spots(
            maps, reqs, graph=None, open_items=[], by_design_orphans=set(),
            control_universe=["6.1.2"])
        hypo = [f for f in findings
                if f["category"] == "inconsistent_jurisdictional_treatment"]
        self.assertEqual(len(hypo), 1)
        self.assertEqual(hypo[0]["status"], "HYPOTHESIS")
        self.assertEqual(hypo[0]["subject"], "6.1.2")

    def test_no_graph_means_control_category_not_assessable(self):
        reqs = [_req("R1", "CA", "Summary one.")]
        maps = [_map("6.1.2", "R1")]
        _, not_assessable = bs.find_blind_spots(
            maps, reqs, graph=None, open_items=[], by_design_orphans=set(),
            control_universe=None)
        self.assertTrue(any("NOT ASSESSED" in note
                            for note in not_assessable))


class TestBlindSpotBenchmark(unittest.TestCase):
    def setUp(self):
        self.data = benchutil.load_bench_dataset("bench_E_blind_spot")
        self.gt = self.data["ground_truth"]
        graph = benchutil.synthetic_graph([SYN_URL])
        self.result = bs.run(
            graph=graph, mapping_rows=self.data["mappings"],
            requirement_rows=self.data["requirements"],
            open_items=self.data["open_items"],
            by_design_orphans=set(),
            control_universe=self.data["control_universe"])

    def test_benchmark_finding_set(self):
        observed = {(f["category"], f["subject"], f["status"])
                    for f in self.result["findings"]}
        expected = {(f["category"], f["subject"], f["status"])
                    for f in self.gt["findings"]}
        self.assertEqual(observed, expected)

    def test_benchmark_counts(self):
        self.assertEqual(self.result["counts_by_category"],
                         self.gt["counts_by_category"])
        self.assertEqual(self.result["counts_by_status"],
                         self.gt["counts_by_status"])
        self.assertEqual(len(self.result["findings"]),
                         self.gt["total_findings"])

    def test_benchmark_precision_recall_f1(self):
        observed = {(f["category"], f["subject"])
                    for f in self.result["findings"]}
        expected = {(f["category"], f["subject"])
                    for f in self.gt["findings"]}
        report = benchutil.classification_report(observed, expected)
        recorded = self.gt["recorded_metrics"]
        self.assertEqual(report["precision"], Fraction(11, 11))
        self.assertEqual(report["recall"], Fraction(11, 11))
        self.assertEqual(report["f1"], Fraction(1, 1))
        self.assertEqual(report["false_positives"], [])
        self.assertEqual(report["false_negatives"], [])
        self.assertEqual(report["f1"], recorded["category_f1"])

    def test_benchmark_true_negative_requirement(self):
        # R-E11 is clean: no finding names it as a requirement subject.
        subjects = {f["subject"] for f in self.result["findings"]}
        self.assertNotIn("R-E11", subjects)
        self.assertNotIn("R-E11 x 6.1.2", subjects)

    def test_benchmark_hypothesis_separation(self):
        hypo = self.result["hypothesis_findings"]
        self.assertEqual(len(hypo), 1)
        self.assertEqual(hypo[0]["category"],
                         "inconsistent_jurisdictional_treatment")
        self.assertEqual(hypo[0]["subject"], "6.1.2")
        confirmed = self.result["confirmed_findings"]
        self.assertEqual(len(confirmed), 10)
        self.assertTrue(all(f["status"] == "CONFIRMED"
                            for f in confirmed))

    def test_benchmark_baseline_comparison(self):
        # Baseline = the Algorithm 1 'uncovered' rule (requirements
        # with no Partial mapping). E finds the baseline's 3 as
        # unmapped/no-Partial, plus 8 more findings in 6 further
        # categories the baseline cannot see.
        baseline = set(self.gt["baseline"]["algorithm1_uncovered_rule_set"])
        e_uncovered = {f["subject"] for f in self.result["findings"]
                       if f["category"] in ("unmapped_requirement",
                                            "no_partial_requirement")}
        self.assertEqual(e_uncovered, baseline)
        self.assertEqual(len(self.result["findings"]), 11)
        self.assertGreater(len(self.result["findings"]), len(baseline))
        self.assertEqual(self.gt["baseline"]["e_total_findings"], 11)

    def test_benchmark_every_finding_has_a_reason(self):
        for f in self.result["findings"]:
            self.assertTrue(f["reason"], f)

    def test_benchmark_output_is_json_serialisable(self):
        json.dumps(self.result)


class TestBlindSpotRealData(unittest.TestCase):
    def test_real_data_counts_and_pinned_subjects(self):
        result = bs.run()
        counts = result["counts_by_category"]
        # Pinned on the frozen Pass 7 data (see the Pass 7 report).
        self.assertEqual(counts["unmapped_requirement"], 6)
        self.assertEqual(counts["no_partial_requirement"], 7)
        self.assertEqual(counts["control_without_supporting_requirements"],
                         2)
        self.assertEqual(counts["missing_organizational_responsibility"], 0)
        self.assertEqual(counts["inadequate_implementation_coverage"], 10)
        self.assertEqual(counts["inconsistent_jurisdictional_treatment"],
                         10)
        self.assertEqual(counts["unresolved_dependency"], 122)
        self.assertEqual(counts["mapping_without_adequate_evidence"], 300)
        # The 6 unmapped requirements are exactly the by-design
        # orphans; the 2 uninvoked controls match Algorithm 8's
        # "67 items with at least one Partial" (69 - 67 = 2).
        self.assertEqual(result["by_design_unmapped"], 6)
        unsupported = sorted(
            f["subject"] for f in result["findings"]
            if f["category"] == "control_without_supporting_requirements")
        self.assertEqual(unsupported, ["7.5.2", "9.3.3"])
        self.assertEqual(result["counts_by_status"],
                         {"CONFIRMED": 447, "HYPOTHESIS": 10})
        # Status separation holds on real data too: the only
        # hypotheses are jurisdictional-treatment findings.
        self.assertTrue(all(
            f["category"] == "inconsistent_jurisdictional_treatment"
            for f in result["hypothesis_findings"]))


# ============================================================== Algorithm F
class TestAdversarialUnits(unittest.TestCase):
    def test_clean_row_is_not_flagged(self):
        cases = adv.generate_adversarial_cases()
        control = [c for c in cases if c["case_id"] == "GEN-F-09"][0]
        res = adv.evaluate_case(control)
        self.assertFalse(res["caught"])
        self.assertTrue(res["matches_expectation"])

    def test_generator_mutants_are_deterministic(self):
        first = adv.generate_adversarial_cases()
        second = adv.generate_adversarial_cases()
        self.assertEqual(first, second)
        self.assertEqual(len(first), 9)

    def test_each_mutant_names_its_expected_detector(self):
        for case in adv.generate_adversarial_cases():
            if case["expected"]["caught"]:
                self.assertIn(case["expected"]["detector"],
                              (adv.DETECTOR_CONTRADICTION,
                               adv.DETECTOR_CLAIM_EVIDENCE,
                               adv.DETECTOR_ALG3))


class TestAdversarialBenchmark(unittest.TestCase):
    def setUp(self):
        self.data = benchutil.load_bench_dataset("bench_F_adversarial")
        self.gt = self.data["ground_truth"]
        self.result = adv.evaluate_fixtures(self.data["cases"])

    def test_fixture_expectation_matches(self):
        self.assertEqual(self.result["cases_evaluated"],
                         self.gt["cases_evaluated"])
        self.assertEqual(self.result["expectation_matches"],
                         self.gt["expectation_matches"])
        self.assertEqual(self.result["expectation_mismatches"], [])

    def test_fixture_confusion_and_metrics(self):
        confusion = self.result["confusion"]
        expected = self.gt["confusion"]
        for key in ("true_positives", "false_positives",
                    "false_negatives", "true_negatives"):
            self.assertEqual(confusion[key], expected[key], key)
        for key in ("precision", "recall", "f1"):
            self.assertEqual(confusion[key], expected[key], key)
        # Precision/recall/F1 over the expected-caught set (12 cases
        # expected caught, 6 known misses): 1.000 across the board.
        self.assertEqual(confusion["precision"], 1.0)
        self.assertEqual(confusion["recall"], 1.0)
        self.assertEqual(confusion["f1"], 1.0)

    def test_fixture_per_type_detection_rates(self):
        expected = self.gt["per_type"]
        for case_type, exp in expected.items():
            got = self.result["per_type"][case_type]
            self.assertEqual(got["cases"], exp["cases"], case_type)
            self.assertEqual(got["expected_caught"], exp["expected_caught"],
                             case_type)
            self.assertEqual(got["caught"], exp["caught"], case_type)
            self.assertEqual(got["caught_of_expected"],
                             exp["caught_of_expected"], case_type)
            self.assertEqual(got["detection_rate_of_expected"],
                             exp["detection_rate_of_expected"], case_type)
            self.assertEqual(got["detection_rate_overall"],
                             exp["detection_rate_overall"], case_type)

    def test_fixture_known_misses_are_exactly_types_1_6_9(self):
        # The six known misses are the documented detector blind
        # spots: misleading keyword similarity, incorrect
        # jurisdictional attribution, ambiguous legal terminology —
        # two cases each, none caught.
        misses = [c for c in self.result["cases"]
                  if not c["expected_caught"]]
        self.assertEqual(len(misses), 6)
        self.assertEqual(
            sorted({c["case_type"] for c in misses}),
            ["ambiguous_legal_terminology",
             "incorrect_jurisdictional_attribution",
             "misleading_keyword_similarity"])
        self.assertTrue(all(not c["caught"] for c in misses))

    def test_fixture_cases_are_independent(self):
        # Fixtures are hand-written JSON under benchmarks/datasets/,
        # each carrying its own hand-stated expectation; the
        # generator never supplies a fixture expectation.
        for case in self.data["cases"]:
            self.assertIn("expected", case)
            self.assertIn("caught", case["expected"])
            self.assertIn("requirement", case)
            self.assertIn("mappings", case)
        self.assertEqual(len(self.data["cases"]), 18)
        self.assertEqual(len({c["case_id"] for c in self.data["cases"]}),
                         18)

    def test_generated_mutants_match_expectations(self):
        result = adv.evaluate_fixtures(adv.generate_adversarial_cases())
        self.assertEqual(result["cases_evaluated"], 9)
        self.assertEqual(result["expectation_matches"], 9)
        self.assertEqual(result["expectation_mismatches"], [])
        self.assertEqual(result["confusion"]["precision"], 1.0)
        self.assertEqual(result["confusion"]["recall"], 1.0)
        self.assertEqual(result["confusion"]["f1"], 1.0)

    def test_benchmark_output_is_json_serialisable(self):
        json.dumps(self.result)


class TestAdversarialRealData(unittest.TestCase):
    def test_real_data_detector_baseline(self):
        # The detectors F relies on reproduce their pinned real-data
        # numbers: the contradiction detector reports 6 findings on
        # the 387 real rows (Pass 7 Phase 1), and the claim-evidence
        # heuristic reports consistent 1 / weak 25 / inconsistent 300
        # / skipped 61 (Pass 6 catalog).
        rows = contradiction._load_real_mappings(PKG)
        self.assertEqual(len(rows), 387)
        findings = contradiction.detect_contradictions(rows)
        self.assertEqual(len(findings), 6)
        self.assertTrue(all(f["kind"] ==
                            "none_strength_substantive_evidence"
                            for f in findings))
        ce_result = ce.run(pkg_root=PKG)
        self.assertEqual(ce_result["counts_by_label"],
                         {"consistent": 1, "weak": 25,
                          "inconsistent": 300, "skipped": 61,
                          "no_key_terms": 0})


if __name__ == "__main__":
    unittest.main()
