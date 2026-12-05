"""Tests for Phase 7a Algorithm 7C — Regulatory Contradiction Resolution.

Stdlib unittest only, no network. Benchmark dataset lives in
``benchmarks/datasets/bench_7C_contradiction_resolution.json``
(13 hand-built norm pairs exercising every resolution rule, plus
Phase 1 finding dispositions, with hand-derived ground truth,
methodology in the file's header). Real-data tests assert the
package numbers: 1,002 algorithm 6 class-1/2/3 pairs resolved to
0 genuine conflicts, 6 Phase 1 findings disposed, 2 package
supersession pairs. Run from the package root::

    python3 -m unittest tests.test_contradiction_resolution -v

Every test must pass; exit code is part of the result.
"""

import json
import unittest
from datetime import date
from pathlib import Path

from algorithms import collision_detection
from algorithms import contradiction_resolution as cr

PKG_ROOT = Path(__file__).resolve().parent.parent
DATASETS = PKG_ROOT / "benchmarks" / "datasets"

REF = date(2026, 12, 4)


def _load(name):
    with open(DATASETS / name, encoding="utf-8") as fh:
        return json.load(fh)


def _norm(**overrides):
    norm = {"req_id": "X", "framework": "CA", "jurisdiction": "Testland",
            "authority": "binding_law", "effective_from": "2026-01-01",
            "effective_to": None, "status": "in_effect",
            "scope": "providers", "scope_contains": [],
            "supersedes": None, "superseded_by": None,
            "conduct": ["retention"], "record_nouns": ["records"],
            "actors": ["provider"], "modality": "obligation",
            "values": [1825], "text": "Providers must retain records "
            "for 5 years.", "value_contexts": []}
    norm.update(overrides)
    return norm


# ================================================================ units
class TestRuleOrder(unittest.TestCase):
    def test_supersession_beats_recency(self):
        # Even when the superseded norm is the later one, the explicit
        # supersession link wins over the date rule.
        a = _norm(req_id="A", effective_from="2026-06-01",
                  superseded_by="B")
        b = _norm(req_id="B", effective_from="2025-01-01",
                  supersedes="A")
        result = cr.resolve_pair(a, b, REF)
        self.assertEqual(result["outcome"], "RESOLVED_BY_SUPERSESSION")
        self.assertEqual(result["prevailing"], "B")

    def test_authority_needs_same_jurisdiction(self):
        # A binding law and guidance in DIFFERENT jurisdictions do
        # not resolve by authority: lex superior is within one
        # legal order, not across them.
        a = _norm(req_id="A", jurisdiction="California",
                  authority="binding_law")
        b = _norm(req_id="B", jurisdiction="European Union",
                  authority="guidance")
        result = cr.resolve_pair(a, b, REF)
        self.assertNotEqual(result["outcome"], "RESOLVED_BY_AUTHORITY")

    def test_recency_needs_same_jurisdiction(self):
        a = _norm(req_id="A", jurisdiction="California",
                  effective_from="2025-01-01")
        b = _norm(req_id="B", jurisdiction="European Union",
                  effective_from="2026-01-01")
        result = cr.resolve_pair(a, b, REF)
        self.assertNotEqual(result["outcome"], "RESOLVED_BY_RECENCY")

    def test_missing_fields_refuse_rather_than_guess(self):
        # Same conduct, same actor, both effective — but no
        # jurisdiction, authority or date to rank by. The engine
        # refuses instead of inventing a priority.
        a = _norm(req_id="A", jurisdiction=None, authority=None,
                  effective_from=None, text="")
        b = _norm(req_id="B", jurisdiction=None, authority=None,
                  effective_from=None, text="")
        result = cr.resolve_pair(a, b, REF)
        self.assertEqual(result["outcome"], "UNRESOLVED")
        self.assertIsNone(result["prevailing"])
        self.assertTrue(result["chain"])

    def test_stayed_beats_everything_after_supersession(self):
        a = _norm(req_id="A", status="stayed")
        b = _norm(req_id="B")
        result = cr.resolve_pair(a, b, REF)
        self.assertEqual(result["outcome"], "SUSPENDED_LITIGATION")


class TestGenuineTestGuards(unittest.TestCase):
    def test_whole_word_noun_guard(self):
        # "disclose" in the obligation sentence is not the whole
        # word "disclosure": the sentence-level test must not fire.
        # Different jurisdictions so the pair reaches the genuine
        # test instead of the same-jurisdiction refusal.
        a = _norm(req_id="A", jurisdiction="California",
                  conduct=["documentation"],
                  record_nouns=["disclosure"], modality="prohibition",
                  text="A developer may not prevent a whistleblower "
                  "disclosure.")
        b = _norm(req_id="B", jurisdiction="European Union",
                  conduct=["documentation"],
                  record_nouns=["disclosure"], modality="obligation",
                  text="Providers must disclose AI interaction to "
                  "natural persons.")
        result = cr.resolve_pair(a, b, REF)
        self.assertEqual(result["outcome"],
                         "NOT_A_CONFLICT_PARALLEL_DUTIES")

    def test_numeric_conflict_needs_the_noun_in_both_contexts(self):
        # Same modality, different values, but the values attach to
        # different record nouns: no genuine conflict.
        a = _norm(req_id="A", record_nouns=["assessment records"],
                  values=[1095],
                  value_contexts=["retain assessment records for "
                                  "3 years"])
        b = _norm(req_id="B", record_nouns=["incident logs"],
                  values=[1825],
                  value_contexts=["retain incident logs for 5 years"])
        result = cr.resolve_pair(a, b, REF)
        self.assertEqual(result["outcome"],
                         "NOT_A_CONFLICT_DIFFERENT_CONDUCT")

    def test_same_values_are_parallel_duties(self):
        # Different jurisdictions, same modality, same values:
        # cumulative duties, not a conflict.
        a = _norm(req_id="A", jurisdiction="California")
        b = _norm(req_id="B", jurisdiction="European Union")
        result = cr.resolve_pair(a, b, REF)
        self.assertEqual(result["outcome"],
                         "NOT_A_CONFLICT_PARALLEL_DUTIES")


class TestFindingDispositions(unittest.TestCase):
    def test_none_strength_is_not_a_contradiction(self):
        finding = {"row_id": "R x A.5.1", "kind":
                   "none_strength_substantive_evidence", "fields": [],
                   "strength": "None", "reason": "x", "evidence": "y"}
        result = cr.resolve_detector_finding(finding)
        self.assertEqual(result["disposition"], "NOT_A_CONTRADICTION")

    def test_duplicate_row_is_a_data_conflict(self):
        finding = {"row_id": "R x A.5.1", "kind":
                   "duplicate_row_conflicting_strength", "fields": [],
                   "strength": "Partial", "reason": "x", "evidence": "y"}
        result = cr.resolve_detector_finding(finding)
        self.assertEqual(result["disposition"], "DATA_CONFLICT")

    def test_cross_row_without_rows_needs_rows(self):
        finding = {"row_id": "R x A.6.1", "kind":
                   "control_incompatible_requirements", "fields": [],
                   "strength": "Partial", "reason": "x", "evidence": "y",
                   "related_row_id": "S x A.6.1", "related_req_id": "S"}
        result = cr.resolve_detector_finding(finding, rows=None)
        self.assertEqual(result["disposition"], "NEEDS_ROWS")


# ============================================================== benchmark
class TestBenchmark7C(unittest.TestCase):
    def setUp(self):
        self.data = _load("bench_7C_contradiction_resolution.json")
        self.gt = self.data["ground_truth"]

    def test_every_pair_resolves_as_derived(self):
        for pair in self.data["pairs"]:
            result = cr.resolve_pair(pair["a"], pair["b"], REF)
            self.assertEqual(result["outcome"],
                             pair["expected_outcome"], pair["pair_id"])
            self.assertEqual(result["prevailing"],
                             pair["expected_prevailing"], pair["pair_id"])

    def test_counts_and_genuine_pairs(self):
        report = cr.resolve_pairs(
            [{"a": p["a"], "b": p["b"]} for p in self.data["pairs"]], REF)
        self.assertEqual(report["counts_by_outcome"],
                         self.gt["expected_counts_by_outcome"])
        genuine = sorted(
            p["pair_id"] for p in self.data["pairs"]
            for r in report["resolutions"]
            if r["pair_id"] == "%s <> %s" % (p["a"]["req_id"],
                                             p["b"]["req_id"])
            and r["outcome"] == "GENUINE_CONFLICT")
        self.assertEqual(genuine, self.gt["expected_genuine_pairs"])
        # Naive baseline: 13 genuine -> resolver: 2 genuine.
        self.assertEqual(self.gt["naive_baseline_genuine"], 13)
        self.assertEqual(len(genuine), 2)

    def test_finding_dispositions(self):
        for finding in self.data["findings"]:
            result = cr.resolve_detector_finding(finding)
            self.assertEqual(
                result["disposition"],
                self.gt["expected_finding_dispositions"][
                    finding["row_id"]],
                finding["row_id"])


# ============================================================== real data
class TestRealData7C(unittest.TestCase):
    def test_algorithm_6_counts_reproduced(self):
        result = cr.run()
        # Measured 2026-12-04 after the Pass 7.2 assembly Alg 6 fixes
        # (12-months == 1-year normalization; number-word deadlines):
        # potential rose 38 -> 52 because newly extracted number-word
        # deadlines surface real deadline differences that were invisible
        # before; apparent fell 964 -> 953 and no-conflict 569 -> 568.
        self.assertEqual(result["algorithm_6_counts"],
                         {"confirmed_textual_conflict": 0,
                          "potential_operational_conflict": 52,
                          "apparent_conflict_requiring_legal_interpretation":
                          953,
                          "no_identified_conflict": 568})
        self.assertEqual(result["algorithm_6_pairs_resolved"], 1005)

    def test_all_pairs_resolved_zero_genuine(self):
        result = cr.run()
        self.assertEqual(result["counts_by_outcome"],
                         {"SCHEDULED_NOT_CONFLICTING": 394,
                          "NOT_A_CONFLICT_DIFFERENT_CONDUCT": 273,
                          "NOT_A_CONFLICT_DIFFERENT_ACTOR": 208,
                          "NOT_A_CONFLICT_PARALLEL_DUTIES": 130})
        self.assertEqual(result["baseline_comparison"]
                         ["naive_genuine_conflicts"], 1005)
        self.assertEqual(result["baseline_comparison"]
                         ["resolver_genuine_conflicts"], 0)

    def test_phase1_findings_all_not_contradictions(self):
        result = cr.run()
        self.assertEqual(result["phase1_findings"], 6)
        self.assertEqual(result["phase1_dispositions"],
                         {"NOT_A_CONTRADICTION": 6})
        row_ids = sorted(item["row_id"]
                         for item in result["phase1_disposed"])
        self.assertEqual(row_ids, [
            "CA-AB2013-3111 x A.8.2",
            "CA-FEHA-11009 x 6.1.4",
            "CA-SB53-22757-12 x 6.2",
            "CA-SB53-22757-12 x 6.3",
            "CA-SB947-1522 x 9.3.3",
            "CA-SB947-1524 x 9.3.3",
        ])

    def test_package_supersession_pairs(self):
        result = cr.run()
        supersession = result["package_supersession_pairs"]
        self.assertEqual(supersession["pairs_resolved"], 2)
        self.assertEqual(supersession["counts_by_outcome"],
                         {"RESOLVED_BY_SUPERSESSION": 2})
        prevailing = sorted(r["prevailing"]
                            for r in supersession["resolutions"])
        # The package pairs name the instruments/versions, not the
        # Req_IDs: SB 26-189 (the successor instrument) and the
        # current ART10 version.
        self.assertEqual(prevailing, ["EU-AIA-ART10@current",
                                      "SB-26-189 (Colorado)"])

    def test_norm_from_requirement_uses_feature_extraction(self):
        row = {"Req_ID": "CA-SB53-1107.1", "framework": "CA",
               "Status": "In effect", "Effective_Date": "2026-01-01",
               "Plain_Summary": "A developer must not prevent a "
               "whistleblower disclosure.",
               "Notes": "", "Applies_To": "developers"}
        features = collision_detection.extract_duty_features(row)
        norm = cr.norm_from_requirement(row, features)
        self.assertEqual(norm["jurisdiction"], "California")
        self.assertEqual(norm["authority"], "binding_law")
        self.assertEqual(norm["modality"], "prohibition")
        self.assertIn("disclosure", norm["record_nouns"])

    def test_run_is_json_serialisable(self):
        json.dumps(cr.run())


if __name__ == "__main__":
    unittest.main()
