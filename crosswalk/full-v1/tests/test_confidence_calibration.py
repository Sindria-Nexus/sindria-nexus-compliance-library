"""Tests for Phase 7a Algorithm 7D — Confidence Calibration.

Stdlib unittest only, no network. Benchmark dataset lives in
``benchmarks/datasets/bench_7D_confidence_calibration.json``
(hand-labelled calibration items with hand-derived reliability
tables for every verdict, plus a universal-mean baseline with
one hidden failure, methodology in the file's header). Real-data
tests assert the package numbers: all six dimensions
INSUFFICIENT_DATA, flag rates, detector agreement, and 12 hidden
failures in the baseline. Run from the package root::

    python3 -m unittest tests.test_confidence_calibration -v

Every test must pass; exit code is part of the result.
"""

import json
import unittest
from fractions import Fraction
from pathlib import Path

from algorithms import confidence_calibration as cc

PKG_ROOT = Path(__file__).resolve().parent.parent
DATASETS = PKG_ROOT / "benchmarks" / "datasets"


def _load(name):
    with open(DATASETS / name, encoding="utf-8") as fh:
        return json.load(fh)


def _items(dimension, band, n_correct, n_total, prefix="T"):
    out = []
    for i in range(n_total):
        out.append({"item_id": "%s-%s-%02d" % (prefix, band, i + 1),
                    "dimension": dimension, "band": band,
                    "correct": i < n_correct})
    return out


# ================================================================ units
class TestReliabilityTable(unittest.TestCase):
    def test_exact_fractions_not_floats(self):
        items = _items("mapping_confidence", "High", 2, 3)
        table = cc.reliability_table(items, "mapping_confidence")
        self.assertEqual(table["bands"]["High"]["observed_rate"], "2/3")
        self.assertIsInstance(table["bands"]["High"]["observed_rate"],
                              str)

    def test_unlabelled_items_never_count_as_correct(self):
        items = ([{"item_id": "u1", "dimension": "mapping_confidence",
                   "band": "High", "correct": None}] * 5
                 + _items("mapping_confidence", "High", 10, 10))
        table = cc.reliability_table(items, "mapping_confidence")
        self.assertEqual(table["bands"]["High"]["n"], 10)
        self.assertEqual(table["unlabelled_items"], 5)
        # 0 incorrect items: still insufficient, the unlabelled
        # five do not rescue the estimate.
        self.assertEqual(table["verdict"], "INSUFFICIENT_DATA")

    def test_unknown_band_is_ignored(self):
        items = [{"item_id": "x", "dimension": "mapping_confidence",
                  "band": "Very High", "correct": True}]
        table = cc.reliability_table(items, "mapping_confidence")
        self.assertEqual(table["bands"]["High"]["n"], 0)
        self.assertEqual(table["verdict"], "INSUFFICIENT_DATA")

    def test_calibration_is_about_incorrect_items(self):
        # 235/238 vs 146/149 looks monotone — but only 6 incorrect
        # items exist, so no band rate can be estimated. This is the
        # real-data situation; the table must refuse.
        items = (_items("mapping_confidence", "High", 235, 238, "H")
                 + _items("mapping_confidence", "Medium", 146, 149,
                          "M"))
        table = cc.reliability_table(items, "mapping_confidence")
        self.assertEqual(table["verdict"], "INSUFFICIENT_DATA")
        self.assertIn("6 incorrect", table["verdict_reason"])

    def test_overconfident_when_high_below_medium(self):
        items = (_items("source_reliability", "High", 3, 10)
                 + _items("source_reliability", "Medium", 6, 10)
                 + _items("source_reliability", "Low", 8, 10))
        table = cc.reliability_table(items, "source_reliability")
        self.assertEqual(table["verdict"], "OVERCONFIDENT")
        self.assertEqual(table["discrimination_gap_high_minus_low"],
                         "-1/2")

    def test_underconfident_when_low_above_medium(self):
        # 20 per band: 12 incorrect items in total, so the
        # incorrect-item floor (10) is met and the verdict rules
        # are reached. High 20/20, Medium 10/20, Low 18/20.
        items = (_items("algorithmic_certainty", "High", 20, 20)
                 + _items("algorithmic_certainty", "Medium", 10, 20)
                 + _items("algorithmic_certainty", "Low", 18, 20))
        table = cc.reliability_table(items, "algorithmic_certainty")
        self.assertEqual(table["verdict"], "UNDERCONFIDENT")
        self.assertEqual(table["discrimination_gap_high_minus_low"],
                         "1/10")


class TestUniversalScoreRefusal(unittest.TestCase):
    def test_universal_score_always_raises(self):
        with self.assertRaises(ValueError) as ctx:
            cc.universal_score()
        self.assertIn("refusing", str(ctx.exception).lower())

    def test_baseline_hidden_failure_is_named(self):
        per_requirement = [
            {"req_id": "R1", "framework": "CA", "confidence_band":
             "High", "source_reliability_rank": 1,
             "evidence_completeness": "COMPLETE", "applicability":
             "SPECIFIC", "temporal_validity": "FRESH",
             "mapping_rows": 2},
            {"req_id": "R2", "framework": "CO", "confidence_band":
             "Mixed", "source_reliability_rank": None,
             "evidence_completeness": "UNKNOWN", "applicability":
             "SPECIFIC", "temporal_validity": "FRESH",
             "mapping_rows": 0},
        ]
        baseline = cc.baseline_universal_mean(per_requirement)
        self.assertEqual(baseline["hidden_failure_count"], 1)
        failure = baseline["hidden_failures"][0]
        self.assertEqual(failure["req_id"], "R2")
        self.assertEqual(failure["universal_mean"], 0.5)
        self.assertEqual(failure["worst_dimensions"],
                         ["evidence_completeness",
                          "source_reliability"])


# ============================================================== benchmark
class TestBenchmark7D(unittest.TestCase):
    def setUp(self):
        self.data = _load("bench_7D_confidence_calibration.json")
        self.gt = self.data["ground_truth"]
        self.items = self.data["labelled_items"]

    def test_reliability_tables(self):
        report = cc.calibration_report(self.items)
        for dimension, expected in self.gt["reliability_tables"].items():
            table = report["dimensions"][dimension]
            self.assertEqual(table["verdict"], expected["verdict"],
                             dimension)
            self.assertEqual(
                table["discrimination_gap_high_minus_low"],
                expected["discrimination_gap_high_minus_low"], dimension)
            for band, exp in expected["bands"].items():
                self.assertEqual(table["bands"][band]["n"], exp["n"],
                                 (dimension, band))
                self.assertEqual(table["bands"][band]["n_correct"],
                                 exp["n_correct"], (dimension, band))
                self.assertEqual(table["bands"][band]["observed_rate"],
                                 exp["observed_rate"], (dimension, band))
            self.assertEqual(table["unlabelled_items"],
                             expected.get("unlabelled_items", 0),
                             dimension)

    def test_baseline_means_and_hidden_failure(self):
        baseline = cc.baseline_universal_mean(
            self.data["per_requirement_baseline"])
        means = {m["req_id"]: m["universal_mean"]
                 for m in baseline["per_requirement_means"]}
        for req_id, expected in self.gt[
                "baseline_universal_means"].items():
            self.assertAlmostEqual(means[req_id], expected,
                                   places=4, msg=req_id)
        self.assertEqual(baseline["hidden_failure_count"],
                         self.gt["baseline_hidden_failure_count"])
        self.assertEqual([f["req_id"]
                          for f in baseline["hidden_failures"]],
                         self.gt["baseline_hidden_failure_ids"])


# ============================================================== real data
class TestRealData7D(unittest.TestCase):
    def test_all_six_dimensions_insufficient(self):
        result = cc.run()
        self.assertEqual(result["verdicts_by_dimension"],
                         {"source_reliability": "INSUFFICIENT_DATA",
                          "mapping_confidence": "INSUFFICIENT_DATA",
                          "evidence_completeness": "INSUFFICIENT_DATA",
                          "applicability_confidence": "INSUFFICIENT_DATA",
                          "temporal_validity": "INSUFFICIENT_DATA",
                          "algorithmic_certainty": "INSUFFICIENT_DATA"})
        self.assertIsNone(result["universal_score"])
        self.assertIn("refusing",
                      result["universal_score_refusal"].lower())

    def test_mapping_confidence_flag_rates(self):
        result = cc.run()
        table = result["dimensions"]["mapping_confidence"]
        # 3 of 238 High rows and 3 of 149 Medium rows carry the
        # Phase 1 flag proxy — 6 incorrect items, not a calibration
        # sample.
        self.assertEqual(table["bands"]["High"]["n"], 238)
        self.assertEqual(table["bands"]["High"]["n_correct"], 235)
        self.assertEqual(table["bands"]["Medium"]["n"], 149)
        self.assertEqual(table["bands"]["Medium"]["n_correct"], 146)
        self.assertEqual(table["bands"]["Low"]["n"], 0)

    def test_cross_tabs(self):
        result = cc.run()
        tabs = result["cross_tabs"]
        # Flag rates: 3/238 High, 3/149 Medium.
        self.assertEqual(
            tabs["mapping_confidence_vs_phase1_flags"],
            {"High": {"n": 238, "flagged": 3, "flag_rate": "3/238"},
             "Medium": {"n": 149, "flagged": 3,
                        "flag_rate": "3/149"}})
        # Evidence completeness: COMPLETE 59+29 = 88, UNKNOWN 13
        # (5 High + 2 Medium + the 6 unmapped Mixed rows). Presence
        # only, not sufficiency.
        self.assertEqual(
            tabs["confidence_vs_evidence_completeness"],
            {"High": {"COMPLETE": 59, "UNKNOWN": 5},
             "Medium": {"COMPLETE": 29, "UNKNOWN": 2},
             "Mixed": {"UNKNOWN": 6}})
        # Temporal validity: all 101 FRESH.
        self.assertEqual(
            tabs["confidence_vs_temporal_validity"],
            {"High": {"FRESH": 64}, "Medium": {"FRESH": 31},
             "Mixed": {"FRESH": 6}})
        # Applicability: High GENERIC 10 / SPECIFIC 54; Medium
        # GENERIC 3 / SPECIFIC 28; the 6 unmapped read SPECIFIC.
        self.assertEqual(
            tabs["confidence_vs_applicability"],
            {"High": {"GENERIC": 10, "SPECIFIC": 54},
             "Medium": {"GENERIC": 3, "SPECIFIC": 28},
             "Mixed": {"SPECIFIC": 6}})
        # Source ranks: all 64 High-band rows rank 1; Medium has
        # 30 rank 1 + 1 rank 5 (CA-AB1405-11549-82, secondary);
        # the 6 unmapped have no rank.
        self.assertEqual(
            tabs["confidence_vs_source_reliability_rank"],
            {"High": {"1": 64}, "Medium": {"1": 30, "5": 1},
             "Mixed": {"None": 6}})

    def test_detector_agreement(self):
        result = cc.run()
        agreement = result["detector_agreement"]
        self.assertEqual(agreement["phase1_flagged_rows"], 6)
        self.assertEqual(agreement["phase1_flagged_by_heuristic_label"],
                         {"phase1_flagged_skipped": 6})
        self.assertEqual(agreement["heuristic_inconsistent_rows_total"],
                         300)
        self.assertEqual(agreement["algorithm_d_flagged_requirements"],
                         93)
        by_band = agreement["algorithm_d_flagged_by_confidence_band"]
        self.assertEqual(by_band["High"], {"n": 64, "flagged": 62})
        self.assertEqual(by_band["Medium"], {"n": 31, "flagged": 31})

    def test_baseline_hidden_failures(self):
        result = cc.run()
        baseline = result["baseline_comparison"]
        self.assertEqual(baseline["hidden_failure_count"], 12)
        hidden = sorted(f["req_id"] for f in baseline["hidden_failures"])
        self.assertIn("CA-FEHA-11016", hidden)
        self.assertIn("CA-ADMT-7157", hidden)
        self.assertIn("CA-CCPA-CYBER-7124", hidden)
        for failure in baseline["hidden_failures"]:
            self.assertTrue(0.4 <= failure["universal_mean"] <= 0.7)
            self.assertTrue(failure["worst_dimensions"])

    def test_run_is_json_serialisable(self):
        json.dumps(cc.run())


if __name__ == "__main__":
    unittest.main()
