"""Tests for the Pass 7.1 PQC capabilities A, B and G + their benchmark
datasets.

Stdlib unittest only, no network. Each prototype gets:

* unit tests on small synthetic cases (in-test dicts, not the real
  fragment data where a rule is being pinned);
* benchmark tests that load its dataset from
  ``pqc/benchmarks/datasets/bench_pqc_{a,b,g}.json``, run the
  prototype, compute precision/recall/F1/false-positive/false-negative
  rates with ``benchmarks.metrics`` / ``benchmarks.benchutil``, and
  assert against the recorded baseline numbers in the dataset file's
  ``ground_truth`` (hand-derived, never copied from the prototype's
  output);
* real-data tests: capability G runs over Workstream R's real
  82-row source catalogue (status classification on real free text);
  capability A/B error paths are exercised against unknown algorithm
  ids.

A test failure here means either the prototype or the hand
derivation is wrong. Per the Pass 6 precedent, the derivation is
corrected first when the prototype implements its documented rule
correctly.

Run from the repository root:

    python3 -m unittest discover -s tests -v
"""

import csv
import json
import sys
import unittest
from fractions import Fraction
from pathlib import Path

PKG = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(PKG))

from benchmarks import benchutil  # noqa: E402
from benchmarks import metrics  # noqa: E402
from pqc.algorithms import common as pqc_common  # noqa: E402
from pqc.algorithms import pqc_a_dependency as cap_a  # noqa: E402
from pqc.algorithms import pqc_b_exposure as cap_b  # noqa: E402
from pqc.algorithms import pqc_g_lifecycle as cap_g  # noqa: E402


def _load_dataset(name):
    return pqc_common.load_benchmark_dataset(name)


def _prf(observed, expected):
    """classification_report shorthand: returns the dict."""
    return benchutil.classification_report(set(observed), set(expected))


# ============================================================== Capability A
class TestCapabilityAUnits(unittest.TestCase):
    def test_clean_asset(self):
        res = cap_a.run([{"asset_id": "T1", "name": "t", "owner": "o",
                          "crypto": [{"algorithm_id": "ALG-PQ-01",
                                      "use": "TLS", "protocol": "TLS 1.3"}]}])
        self.assertEqual(res["by_verdict"]["clean"], ["T1"])
        self.assertEqual(res["assets"][0]["verdict"], "clean")

    def test_vulnerable_asset_lists_replacements(self):
        res = cap_a.run([{"asset_id": "T1", "name": "t", "owner": "o",
                          "crypto": [{"algorithm_id": "ALG-CL-04",
                                      "use": "key exchange"}]}])
        use = res["assets"][0]["uses"][0]
        self.assertEqual(use["status"], "quantum-vulnerable")
        self.assertEqual(use["deprecated_after"], "2030")
        self.assertEqual(use["disallowed_after"], "2035")
        self.assertEqual(use["final_replacements"], ["ALG-PQ-01"])
        self.assertEqual(res["by_verdict"]["vulnerable"], ["T1"])

    def test_draft_only_asset(self):
        res = cap_a.run([{"asset_id": "T1", "name": "t", "owner": "o",
                          "crypto": [{"algorithm_id": "ALG-PQ-07",
                                      "use": "KEM"}]}])
        self.assertEqual(res["assets"][0]["verdict"], "draft-only")

    def test_unassessed_asset_is_not_clean(self):
        res = cap_a.run([{"asset_id": "T1", "name": "t", "owner": "o",
                          "crypto": []}])
        self.assertEqual(res["assets"][0]["verdict"], "unassessed")
        self.assertEqual(res["by_verdict"]["clean"], [])

    def test_unknown_algorithm_id_is_an_error(self):
        with self.assertRaises(cap_a.DependencyError) as ctx:
            cap_a.run([{"asset_id": "T1", "name": "t", "owner": "o",
                        "crypto": [{"algorithm_id": "ALG-XX-99",
                                    "use": "TLS"}]}])
        self.assertIn("ALG-XX-99", str(ctx.exception))

    def test_migration_paths_cover_every_classical_algorithm(self):
        nodes, edges = pqc_common.load_fragment()
        paths = cap_a.migration_paths(pqc_common.algorithm_nodes(nodes),
                                      pqc_common.replacement_map(edges))
        self.assertEqual(sorted(paths),
                         sorted(pqc_common.vulnerable_algorithms(nodes)))
        for alg_id, path in paths.items():
            self.assertTrue(path["has_replacement"], alg_id)
            self.assertTrue(path["final"], alg_id)


class TestCapabilityABenchmark(unittest.TestCase):
    def test_bench_pqc_a_verdicts_blast_radii_paths(self):
        ds = _load_dataset("bench_pqc_a")
        self.assertTrue(ds["synthetic"])
        res = cap_a.run(ds["assets"])
        gt = ds["ground_truth"]
        for verdict, expected in gt["by_verdict"].items():
            self.assertEqual(res["by_verdict"][verdict], expected, verdict)
        for alg_id, expected in gt["blast_radius"].items():
            self.assertEqual(res["blast_radius"].get(alg_id), expected,
                             alg_id)
        for alg_id, expected in gt["migration_paths"].items():
            got = res["migration_paths"][alg_id]
            self.assertEqual(got["final"], expected["final"], alg_id)
            self.assertEqual(got["pending"], expected["pending"], alg_id)
            self.assertEqual(got["has_replacement"],
                             expected["has_replacement"], alg_id)
        # Precision/recall/F1 of the vulnerable set vs ground truth.
        report = _prf(res["by_verdict"]["vulnerable"],
                      gt["by_verdict"]["vulnerable"])
        self.assertEqual(report["precision"], Fraction(1, 1))
        self.assertEqual(report["recall"], Fraction(1, 1))
        self.assertEqual(report["f1"], Fraction(1, 1))
        self.assertEqual(report["false_positives"], [])
        self.assertEqual(report["false_negatives"], [])


# ============================================================== Capability B
class TestCapabilityBUnits(unittest.TestCase):
    def _asset(self, aid, alg, x, y, s):
        return {"asset_id": aid, "name": aid, "owner": "o",
                "crypto": [{"algorithm_id": alg, "use": "u"}],
                "data_lifetime_years": x, "migration_years": y,
                "sensitivity": s}

    def test_mosca_boundary(self):
        # X+Y == Z exactly: margin 0 -> not exposed, MEDIUM band.
        row = cap_b.score_asset(self._asset("T", "ALG-CL-02", 7, 3, 3),
                                True, 10)
        self.assertFalse(row["exposed"])
        self.assertEqual(row["priority"], "MEDIUM")
        self.assertEqual(row["margin_years"], 0)

    def test_score_formula(self):
        # Hand-derived: urgency 1-7/10=0.3; 0.6*2/5 + 0.4*0.3 = 0.36.
        row = cap_b.score_asset(self._asset("T", "ALG-CL-07", 2, 1, 2),
                                True, 10)
        self.assertEqual(row["score"], 0.36)
        self.assertEqual(row["priority"], "LOW")

    def test_non_vulnerable_asset_is_not_exposed(self):
        row = cap_b.score_asset(self._asset("T", "ALG-PQ-01", 25, 5, 5),
                                False, 10)
        self.assertFalse(row["exposed"])
        self.assertIsNone(row["score"])
        self.assertEqual(row["priority"], "NOT EXPOSED")

    def test_missing_fields_raise(self):
        with self.assertRaises(cap_b.ExposureError):
            cap_b.run([{"asset_id": "T", "name": "t", "owner": "o",
                        "crypto": [{"algorithm_id": "ALG-CL-02",
                                    "use": "u"}]}])

    def test_sensitivity_out_of_range_raises(self):
        with self.assertRaises(cap_b.ExposureError):
            cap_b.run([self._asset("T", "ALG-CL-02", 5, 1, 6)])

    def test_ranking_is_deterministic(self):
        ds = _load_dataset("bench_pqc_b")
        first = cap_b.run(ds["assets"], horizon_years=10)["ranking"]
        second = cap_b.run(ds["assets"], horizon_years=10)["ranking"]
        self.assertEqual(first, second)


class TestCapabilityBBenchmark(unittest.TestCase):
    def test_bench_pqc_b_z10(self):
        ds = _load_dataset("bench_pqc_b")
        self.assertTrue(ds["synthetic"])
        res = cap_b.run(ds["assets"], horizon_years=10)
        gt = ds["ground_truth"]
        self.assertEqual([r["asset_id"] for r in res["ranking"]],
                         gt["ranking_z10"])
        for aid, expected in gt["priorities_z10"].items():
            got = next(r for r in res["ranking"] if r["asset_id"] == aid)
            self.assertEqual(got["priority"], expected, aid)
        for aid, expected in gt["scores_z10"].items():
            got = next(r for r in res["ranking"] if r["asset_id"] == aid)
            self.assertEqual(got["score"], expected, aid)
        exposed = {r["asset_id"] for r in res["ranking"] if r["exposed"]}
        report = _prf(exposed, gt["exposed_z10"])
        self.assertEqual(report["precision"], Fraction(1, 1))
        self.assertEqual(report["recall"], Fraction(1, 1))
        self.assertEqual(report["f1"], Fraction(1, 1))
        # The naive baseline over-flags: precision 2/4, recall 2/2.
        naive = cap_b.naive_baseline_vulnerable(
            ds["assets"],
            set(pqc_common.vulnerable_algorithms(
                pqc_common.load_fragment_nodes())))
        naive_report = _prf(naive, gt["exposed_z10"])
        self.assertEqual(naive_report["precision"], Fraction(2, 4))
        self.assertEqual(naive_report["recall"], Fraction(2, 2))
        self.assertEqual(naive_report["f1"], Fraction(2, 3))
        self.assertEqual(naive_report["false_positives"], ["SYN-A3", "SYN-A7"])

    def test_bench_pqc_b_z20(self):
        ds = _load_dataset("bench_pqc_b")
        res = cap_b.run(ds["assets"], horizon_years=20)
        gt = ds["ground_truth"]
        for aid, expected in gt["priorities_z20"].items():
            got = next(r for r in res["ranking"] if r["asset_id"] == aid)
            self.assertEqual(got["priority"], expected, aid)
        for aid, expected in gt["scores_z20"].items():
            got = next(r for r in res["ranking"] if r["asset_id"] == aid)
            self.assertEqual(got["score"], expected, aid)
        exposed = {r["asset_id"] for r in res["ranking"] if r["exposed"]}
        report = _prf(exposed, gt["exposed_z20"])
        self.assertEqual(report["precision"], Fraction(1, 1))
        self.assertEqual(report["recall"], Fraction(1, 1))


# ============================================================== Capability G
class TestCapabilityGUnits(unittest.TestCase):
    def test_classify_status_cases(self):
        cases = {
            "Final": "final",
            "finalised": "final",
            "DRAFT": "draft",
            "Initial Public Draft": "draft",
            "Draft (not final)": "draft",
            "Selected for standardisation": "selected",
            "Selected (standard pending)": "selected",
            "In force": "final",
            "Final (FAQ version 2.2)": "final",
            "Proposed (consultation)": "proposed",
            "deprecated after 2030": "deprecated",
            "disallowed after 2035": "disallowed",
            "Withdrawn": "superseded",
            "Announced (browser policy — not a standard)": "unknown",
            "": "unknown",
            "nonsense words": "unknown",
        }
        for text, expected in cases.items():
            self.assertEqual(cap_g.classify_status(text), expected, text)

    def test_time_in_state_and_flags(self):
        row = {"standard_id": "T", "title": "t", "status": "draft",
               "status_date": "2025-08-28", "source_url": None,
               "review_interval_days": 365}
        assessed = cap_g.assess_standard(row)
        self.assertEqual(assessed["days_in_state"], 463)
        self.assertEqual(assessed["flags"], ["stale-draft"])

    def test_projection_never_becomes_a_date(self):
        row = {"standard_id": "T", "title": "t", "status": "selected",
               "status_date": "2025-03-11", "source_url": None,
               "final_expected": "late 2026 or early 2027 (projected)"}
        assessed = cap_g.assess_standard(row)
        self.assertEqual(assessed["transitions"], [])
        self.assertEqual(assessed["projections"],
                         ["late 2026 or early 2027 (projected)"])

    def test_missing_date_flagged(self):
        row = {"standard_id": "T", "title": "t", "status": "final",
               "status_date": None, "source_url": None}
        assessed = cap_g.assess_standard(row)
        self.assertIsNone(assessed["days_in_state"])
        self.assertEqual(assessed["flags"], ["missing-status-date"])


class TestCapabilityGBenchmark(unittest.TestCase):
    def test_bench_pqc_g(self):
        ds = _load_dataset("bench_pqc_g")
        self.assertTrue(ds["synthetic"])
        res = cap_g.run(ds["catalogue"])
        gt = ds["ground_truth"]
        for text, expected in gt["classify_cases"].items():
            self.assertEqual(cap_g.classify_status(text), expected, text)
        for row in res["standards"]:
            sid = row["standard_id"]
            self.assertEqual(row["status"], gt["statuses"][sid], sid)
            self.assertEqual(row["days_in_state"], gt["days_in_state"][sid],
                             sid)
            self.assertEqual(row["flags"], gt["flags"][sid], sid)
            self.assertEqual(row["projections"],
                             gt["projections"].get(sid, []), sid)
        self.assertEqual(res["upcoming_transitions"],
                         gt["upcoming_transitions"])
        # Status-classification P/R/F1 over the eight rows.
        for state, expected in gt["by_status"].items():
            report = _prf(res["by_status"][state], expected)
            self.assertEqual(report["precision"], Fraction(1, 1), state)
            self.assertEqual(report["recall"], Fraction(1, 1), state)


class TestCapabilityGRealCatalogue(unittest.TestCase):
    """Capability G over Workstream R's real 82-row source catalogue.

    No synthetic data here: the catalogue is the package's own
    research. Assertions pin only hand-verified rows (FIPS 203/204/
    205 final, FIPS 206 draft, IR 8547 final) plus structural
    invariants; the full status distribution is reported, not
    pinned, because the catalogue is another workstream's living
    file.
    """

    def _real_catalogue(self):
        path = PKG / "pqc" / "standards" / "source_catalogue.csv"
        with open(path, newline="", encoding="utf-8") as fh:
            rows = list(csv.DictReader(fh))
        return [{"standard_id": r["source_id"], "title": r["title"],
                 "status": r["status"],
                 "status_date": r["publication_date"] or None,
                 "source_url": r["source_url"] or None}
                for r in rows]

    def test_real_catalogue_classifies(self):
        catalogue = self._real_catalogue()
        self.assertEqual(len(catalogue), 82)
        res = cap_g.run(catalogue)
        self.assertEqual(res["standards_assessed"], 82)
        by_id = {s["standard_id"]: s for s in res["standards"]}
        # Hand-verified rows (read from the catalogue file itself).
        self.assertEqual(by_id["NIST-FIPS-203"]["status"], "final")
        self.assertEqual(by_id["NIST-FIPS-204"]["status"], "final")
        self.assertEqual(by_id["NIST-FIPS-205"]["status"], "final")
        self.assertEqual(by_id["NIST-FIPS-203"]["days_in_state"], 843)
        self.assertEqual(by_id["NIST-FIPS-206"]["status"], "draft")
        self.assertEqual(by_id["NIST-IR-8547"]["status"], "final")
        self.assertEqual(by_id["NIST-IR-8547"]["days_in_state"], 38)
        self.assertEqual(by_id["NIST-HQC"]["status"], "selected")
        # Every row lands in a canonical state (never a crash, never
        # a non-canonical value).
        canonical = {"proposed", "selected", "draft", "final",
                     "deprecated", "disallowed", "superseded", "unknown"}
        self.assertTrue(all(s["status"] in canonical
                            for s in res["standards"]))
        # Rows without a publication date have no days-in-state.
        nodate = [s["standard_id"] for s in res["standards"]
                  if s["days_in_state"] is None]
        self.assertEqual(len(nodate), 1)
        self.assertIn("missing-status-date",
                      by_id[nodate[0]]["flags"])
        # The classifier's unknown rate on real free text is reported
        # (not pinned): it is the honest measure of the rule set's
        # coverage of the catalogue's status vocabulary.
        unknown = res["by_status"]["unknown"]
        print(f"\n[real catalogue] unknown statuses: {len(unknown)} "
              f"of 82: {unknown}")
        self.assertLessEqual(len(unknown), 10)


if __name__ == "__main__":
    unittest.main()
