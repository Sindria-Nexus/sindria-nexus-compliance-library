"""Tests for Phase 7b Engine E - Regulatory Blind-Spot Prediction.

Stdlib unittest only, no network. Covers:

* unit tests on small synthetic cases (in-test dicts);
* benchmark tests that load ``benchmarks/datasets/bench_7b_blindspot.json``
  via ``benchmarks.benchutil``, run the engine, compute
  precision/recall/F1 with ``benchmarks.metrics`` / ``benchutil``,
  and assert against the recorded baseline numbers in the dataset
  file's ``ground_truth`` (hand-derived, never copied from the
  engine's output);
* real-data tests: the engine runs over the package's own universe
  (``load_universe``) and predicts the Colorado framework for a
  customer operating in Colorado who covers only CA+EU.

A test failure here means either the engine or the hand derivation
is wrong. Per the Pass 6 precedent, the derivation is corrected
first when the engine implements its documented rule correctly.

Run from the repository root::

    python3 -m unittest tests.test_blindspot_prediction -v
"""

import sys
import unittest
from fractions import Fraction
from pathlib import Path

PKG = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(PKG))

from algorithms import blindspot_prediction as engine  # noqa: E402
from benchmarks import benchutil  # noqa: E402


def _pred_set(result):
    return {(p["kind"], p["subject"], p["confidence"])
            for p in result["predictions"]}


def _small_universe():
    return {
        "requirements": [
            {"Req_ID": "S1", "Framework": "CA", "Citation": "syn CA 1",
             "Plain_Summary": "x", "Theme": "t", "framework": "CA"},
            {"Req_ID": "S2", "Framework": "EU", "Citation": "syn EU 1",
             "Plain_Summary": "y", "Theme": "t", "framework": "EU"},
        ],
        "mappings": [
            {"Req_ID": "S1", "Control_ID": "6.1.2", "Match_Strength": "Partial"},
            {"Req_ID": "S2", "Control_ID": "6.1.2", "Match_Strength": "Partial"},
        ],
        "taxonomy": [],
        "inventory": [],
    }


class TestUnit(unittest.TestCase):
    def test_empty_customer_predicts_only_low_frameworks(self):
        result = engine.run({}, universe=_small_universe())
        kinds = {p["kind"] for p in result["predictions"]}
        self.assertEqual(kinds, {"framework_gap"})
        self.assertTrue(all(p["confidence"] == "Low"
                            for p in result["predictions"]))
        self.assertTrue(all(p["status"] == "PREDICTION"
                            for p in result["predictions"]))

    def test_every_prediction_carries_confirm_and_refute(self):
        result = engine.run(
            {"frameworks_covered": ["CA"], "jurisdictions": ["Colorado"],
             "activities": ["consequential decisions"],
             "controls_implemented": ["6.1.2"], "technologies": ["RSA"],
             "requirements_covered": [], "taxonomy_covered": []},
            universe=_small_universe())
        for pred in result["predictions"]:
            self.assertTrue(pred["confirm_test"], pred)
            self.assertTrue(pred["refute_test"], pred)
            self.assertTrue(pred["evidence_for"], pred)
            self.assertEqual(pred["status"], "PREDICTION")

    def test_unknown_framework_raises(self):
        with self.assertRaises(engine.BlindSpotPredictionError):
            engine.run({"frameworks_covered": ["XX"]},
                       universe=_small_universe())

    def test_unknown_taxonomy_raises(self):
        with self.assertRaises(engine.BlindSpotPredictionError):
            engine.run({"taxonomy_covered": ["PQC-C99"]},
                       universe=_small_universe())

    def test_peer_pattern_fires_on_shared_control(self):
        result = engine.run(
            {"frameworks_covered": ["CA"], "jurisdictions": [],
             "activities": [], "controls_implemented": ["6.1.2"],
             "technologies": [], "requirements_covered": ["S1"],
             "taxonomy_covered": []},
            universe=_small_universe())
        peers = [p for p in result["predictions"]
                 if p["kind"] == "peer_pattern"]
        self.assertEqual([(p["subject"], p["confidence"]) for p in peers],
                         [("S2", "Low")])

    def test_baseline_counts_confirmed_uncovered_only(self):
        customer = {"frameworks_covered": ["CA"], "jurisdictions": [],
                    "activities": [], "controls_implemented": [],
                    "technologies": [], "requirements_covered": [],
                    "taxonomy_covered": []}
        self.assertEqual(
            engine.baseline_uncovered(customer, _small_universe()), ["S1"])


class TestBenchmark(unittest.TestCase):
    def setUp(self):
        self.data = benchutil.load_bench_dataset("bench_7b_blindspot")
        self.result = engine.run(self.data["customer"],
                                 universe=self.data["universe"])
        self.expected = {
            (p["kind"], p["subject"], p["confidence"])
            for p in self.data["ground_truth"]["predictions"]}

    def test_prediction_set_exact(self):
        self.assertEqual(_pred_set(self.result), self.expected)

    def test_total_and_counts(self):
        gt = self.data["ground_truth"]
        self.assertEqual(self.result["total_predictions"],
                         gt["total_predictions"])
        self.assertEqual(self.result["counts_by_kind"],
                         gt["counts_by_kind"])
        self.assertEqual(self.result["counts_by_confidence"],
                         gt["counts_by_confidence"])

    def test_baseline(self):
        gt = self.data["ground_truth"]["baseline"]
        self.assertEqual(self.result["baseline"]["uncovered_requirements"],
                         gt["uncovered_requirements"])
        self.assertEqual(self.result["baseline"]["count"], gt["count"])

    def test_precision_recall_f1(self):
        observed = _pred_set(self.result)
        tp = len(observed & self.expected)
        precision = Fraction(tp, len(observed))
        recall = Fraction(tp, len(self.expected))
        f1 = benchutil.f1_score(precision, recall)
        recorded = self.data["ground_truth"]["recorded_metrics"]
        self.assertEqual(precision, Fraction(22, 22))
        self.assertEqual(recall, Fraction(22, 22))
        self.assertEqual(float(f1), recorded["engine_f1"])
        # Baseline: it retrieves only the two requirement_gap subjects.
        base_pairs = {("requirement_gap", r)
                      for r in self.result["baseline"]["uncovered_requirements"]}
        expected_pairs = {(k, s) for k, s, _ in self.expected}
        b_tp = len(base_pairs & expected_pairs)
        b_precision = Fraction(b_tp, len(base_pairs))
        b_recall = Fraction(b_tp, len(expected_pairs))
        b_f1 = benchutil.f1_score(b_precision, b_recall)
        self.assertEqual(b_precision, Fraction(2, 2))
        self.assertEqual(b_recall, Fraction(2, 22))
        self.assertAlmostEqual(float(b_f1), recorded["baseline_f1"], places=6)


class TestRealData(unittest.TestCase):
    def test_real_universe_colorado_prediction(self):
        universe = engine.load_universe()
        customer = {
            "frameworks_covered": ["CA", "EU"],
            "jurisdictions": ["California", "Colorado", "European Union"],
            "activities": ["consequential decisions about Colorado residents"],
            "controls_implemented": ["4.3"],
            "technologies": ["RSA-2048 TLS"],
            "requirements_covered": [],
            "taxonomy_covered": [],
        }
        result = engine.run(customer, universe=universe)
        fw = [p for p in result["predictions"]
              if p["kind"] == "framework_gap"]
        subjects = [p["subject"] for p in fw]
        # Colorado is predicted (trigger fires); NIST has no trigger.
        self.assertTrue(any(s.startswith("framework:CO") for s in subjects))
        co = [p for p in fw if p["subject"].startswith("framework:CO")][0]
        self.assertEqual(co["confidence"], "Medium")
        self.assertIn("6 requirements", co["subject"])
        nist = [p for p in fw if p["subject"].startswith("framework:NIST")]
        self.assertEqual(len(nist), 1)
        self.assertEqual(nist[0]["confidence"], "Low")
        # Real universe size sanity: 101 requirements across 4 frameworks.
        self.assertEqual(result["universe_summary"]["requirements"], 101)
        self.assertEqual(result["universe_summary"]["taxonomy_categories"], 32)
        self.assertEqual(result["universe_summary"]["inventory_algorithms"], 31)

    def test_real_universe_rsa_taxonomy_predictions(self):
        universe = engine.load_universe()
        customer = {
            "frameworks_covered": ["CA", "EU", "NIST", "CO"],
            "jurisdictions": [], "activities": [],
            "controls_implemented": [], "technologies": ["RSA-2048"],
            "requirements_covered": [], "taxonomy_covered": [],
        }
        result = engine.run(customer, universe=universe)
        tax = {p["subject"] for p in result["predictions"]
               if p["kind"] == "taxonomy_gap"}
        # The real inventory links RSA (digital signature) to these.
        self.assertTrue({"PQC-C08", "PQC-C09", "PQC-C10", "PQC-C15",
                         "PQC-C16", "PQC-C32"} <= tax)


if __name__ == "__main__":
    unittest.main()
