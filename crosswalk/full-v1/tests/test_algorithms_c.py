"""Tests for Pass 7 Algorithms A-C (Algorithm Engineer C).

Stdlib unittest only, no network. Benchmark datasets live in
``benchmarks/datasets/bench_*.json`` (synthetic scenarios with KNOWN
answers, ground-truth methodology in each file's header). Each
benchmark test loads its dataset, runs the algorithm, computes
precision/recall/F1/false-positive/false-negative rates with
``benchmarks.metrics.precision_recall``, and asserts against the
recorded baseline numbers in the dataset file. Run from the
package root::

    python3 -m unittest tests.test_algorithms_c -v

Every test must pass; exit code is part of the result.
"""

import json
import unittest
from fractions import Fraction
from pathlib import Path

from algorithms import change_propagation
from algorithms import divergence_engine
from algorithms.contradiction import (
    check_row_extended,
    contradiction_report,
    detect_contradictions,
    detect_cross_row_contradictions,
)
from algorithms import alg4_blast_radius
from algorithms import common
from benchmarks import metrics

PKG_ROOT = Path(__file__).resolve().parent.parent
DATASETS = PKG_ROOT / "benchmarks" / "datasets"


def _load(name):
    with open(DATASETS / name, encoding="utf-8") as fh:
        return json.load(fh)


def _frac_str(frac):
    """'1/1' style string for a Fraction (str(Fraction(1, 1)) is '1')."""
    return "%d/%d" % (frac.numerator, frac.denominator)


def _prf(observed, expected):
    """(precision, recall, f1) as Fractions + (fp, fn) sorted lists."""
    obs, exp = set(observed), set(expected)
    tp = len(obs & exp)
    precision = Fraction(tp, len(obs)) if obs else Fraction(1, 1) \
        if not exp else Fraction(0, 1)
    recall = Fraction(tp, len(exp)) if exp else Fraction(1, 1)
    f1 = (2 * precision * recall / (precision + recall)
          if (precision + recall) > 0 else Fraction(0, 1))
    return precision, recall, f1, sorted(obs - exp), sorted(exp - obs)


def _row(req="CA-SYN-X1", control="A.5.1", strength="Partial",
         gap="", rationale="", evidence="risk register; policy document",
         source_url="https://example.org/syn/benchmark-source",
         source_type="Official text read"):
    return {"Req_ID": req, "Control_ID": control,
            "Match_Strength": strength, "Gap": gap,
            "Rationale": rationale, "Evidence_Examples": evidence,
            "Source_URL": source_url, "Source_Type": source_type}


# ============================================================ Algorithm A
class TestContradictionExtendedRow(unittest.TestCase):
    def test_missing_evidence(self):
        found = check_row_extended(
            _row(gap="The control covers only part.", evidence=""))
        self.assertEqual([f["kind"] for f in found],
                         ["missing_evidence"])
        self.assertEqual(found[0]["fields"],
                         ["Match_Strength", "Evidence_Examples"])

    def test_missing_evidence_only_for_partial(self):
        self.assertEqual(check_row_extended(
            _row(strength="None", evidence="")), [])

    def test_unsupported_claim(self):
        found = check_row_extended(
            _row(gap="", rationale="", evidence="risk register"))
        self.assertEqual([f["kind"] for f in found],
                         ["unsupported_compliance_claim"])
        self.assertEqual(found[0]["fields"],
                         ["Match_Strength", "Gap", "Rationale"])

    def test_unsupported_claim_needs_both_fields_empty(self):
        self.assertEqual(check_row_extended(
            _row(gap="The control covers only part.",
                 rationale="")), [])

    def test_evidence_gap_conflict(self):
        found = check_row_extended(_row(
            strength="None",
            gap="The control partly helps by surfacing the harms.",
            evidence="None — no evidence from this control."))
        self.assertEqual([f["kind"] for f in found],
                         ["evidence_gap_conflict"])

    def test_evidence_gap_conflict_needs_no_evidence_text(self):
        self.assertEqual(check_row_extended(_row(
            gap="The control partly helps.",
            evidence="risk register")), [])


class TestContradictionCrossRow(unittest.TestCase):
    def test_duplicate_conflicting_strength(self):
        rows = [_row(req="CA-SYN-D1", strength="Partial"),
                _row(req="CA-SYN-D1", strength="None",
                     gap="The control does not address any part.",
                     evidence="No artefact exists under this section.")]
        found = detect_cross_row_contradictions(rows)
        self.assertEqual(len(found), 1)
        self.assertEqual(found[0]["kind"],
                         "duplicate_row_conflicting_strength")
        self.assertEqual(found[0]["row_id"], "CA-SYN-D1 x A.5.1")
        self.assertIn("Partial", found[0]["reason"])
        self.assertIn("None", found[0]["reason"])

    def test_duplicate_same_strength_is_not_a_conflict(self):
        rows = [_row(req="CA-SYN-D1"), _row(req="CA-SYN-D1")]
        self.assertEqual(detect_cross_row_contradictions(rows), [])

    def test_control_incompatible_requirements(self):
        rows = [
            _row(req="CA-SYN-I1", control="A.6.1",
                 gap="The control does not require an annual review "
                     "of the framework."),
            _row(req="CA-SYN-I2", control="A.6.1",
                 rationale="The control provides an annual review "
                           "process that partly evidences the duty."),
        ]
        found = detect_cross_row_contradictions(rows)
        self.assertEqual(len(found), 1)
        self.assertEqual(found[0]["kind"],
                         "control_incompatible_requirements")
        self.assertEqual(found[0]["related_req_id"], "CA-SYN-I2")
        self.assertIn("HEURISTIC CANDIDATE", found[0]["reason"])

    def test_scoping_language_is_not_an_incompatibility(self):
        # The real-data guard: "a privacy risk assessment, not a
        # general AI risk assessment method" denies an identity,
        # not the aspect — must NOT flag.
        rows = [
            _row(req="CA-SYN-I1", control="A.6.1",
                 gap=("It is a privacy risk assessment, not a "
                      "general AI risk assessment method, and does "
                      "not cover non-privacy AI risks.")),
            _row(req="CA-SYN-I2", control="A.6.1",
                 rationale=("Clause 6.1.2 requires a defined risk "
                            "assessment method.")),
        ]
        self.assertEqual(detect_cross_row_contradictions(rows), [])

    def test_equivalent_classification_conflict(self):
        rows = [
            _row(req="CA-SYN-E1", control="A.5.2",
                 rationale="This requirement has the same duty as "
                           "CA-SYN-E2."),
            _row(req="CA-SYN-E2", control="A.5.3"),
        ]
        found = detect_cross_row_contradictions(rows)
        self.assertEqual(len(found), 1)
        self.assertEqual(found[0]["kind"],
                         "equivalent_classification_conflict")
        self.assertEqual(found[0]["related_req_id"], "CA-SYN-E2")

    def test_equivalent_with_identical_control_sets_is_not_a_conflict(self):
        rows = [
            _row(req="CA-SYN-E1", control="A.5.2",
                 rationale="This requirement has the same duty as "
                           "CA-SYN-E2."),
            _row(req="CA-SYN-E2", control="A.5.2"),
        ]
        self.assertEqual(detect_cross_row_contradictions(rows), [])

    def test_equivalent_naming_an_unknown_requirement_is_skipped(self):
        rows = [_row(req="CA-SYN-E1", control="A.5.2",
                     rationale="This requirement has the same duty "
                               "as CA-SYN-NOPE.")]
        self.assertEqual(detect_cross_row_contradictions(rows), [])


class TestContradictionReport(unittest.TestCase):
    def test_report_groups_by_type_and_severity(self):
        report = contradiction_report(rows=[
            _row(req="CA-SYN-R1",
                 gap="The control does not address any part."),
            _row(req="CA-SYN-R2",
                 gap="The control covers only part.", evidence=""),
        ])
        self.assertEqual(report["rows_scored"], 2)
        self.assertEqual(report["counts_by_kind"],
                         {"missing_evidence": 1,
                          "partial_strength_total_denial": 1})
        self.assertEqual(report["counts_by_severity"],
                         {"HIGH": 1, "LOW": 1, "MEDIUM": 0})
        self.assertEqual(report["counts_by_layer"],
                         {"phase1_row_level": 1,
                          "extended_row_level": 1, "cross_row": 0})
        self.assertIn("partial_strength_total_denial",
                      report["grouped_by_type"])
        self.assertEqual(len(report["grouped_by_severity"]["HIGH"]), 1)

    def test_phase1_api_is_stable_on_benchmark_rows(self):
        # Phase 1 detect_contradictions must return exactly its own
        # three findings on the bench A rows — the engine layers add
        # findings, they never change Phase 1's.
        data = _load("bench_A_contradiction.json")
        found = detect_contradictions(data["mapping_rows"])
        # A2 fires twice in Phase 1 (Gap and Rationale each claim
        # partial help for a None verdict) — a per-field rule, so
        # the finding list carries the pair twice.
        self.assertEqual(
            sorted((f["row_id"], f["kind"]) for f in found),
            [("CA-SYN-A1 x A.5.1", "partial_strength_total_denial"),
             ("CA-SYN-A2 x A.5.1", "none_strength_partial_help"),
             ("CA-SYN-A2 x A.5.1", "none_strength_partial_help"),
             ("CA-SYN-A3 x A.5.1", "partial_strength_no_evidence")])


class TestBenchmarkA(unittest.TestCase):
    def test_engine_finds_all_nine_with_no_false_positives(self):
        data = _load("bench_A_contradiction.json")
        report = contradiction_report(rows=data["mapping_rows"])
        observed = {(f["row_id"], f["kind"])
                    for f in report["findings"]}
        expected = {tuple(pair)
                    for pair in data["ground_truth"]["expected_findings"]}
        passed, detail = metrics.precision_recall(observed, expected)
        self.assertTrue(passed, detail)
        precision, recall, f1, fp, fn = _prf(observed, expected)
        gt = data["ground_truth"]
        self.assertEqual(_frac_str(precision), gt["precision"])
        self.assertEqual(_frac_str(recall), gt["recall"])
        self.assertEqual(_frac_str(f1), gt["f1"])
        self.assertEqual(fp, gt["false_positives"])
        self.assertEqual(fn, gt["false_negatives"])
        self.assertEqual(report["findings_count"],
                         data["header"]["expected_findings_count"])
        self.assertEqual(report["counts_by_layer"],
                         gt["expected_counts_by_layer"])
        self.assertEqual(report["counts_by_severity"],
                         gt["expected_counts_by_severity"])

    def test_phase1_baseline_recall_is_one_third(self):
        # Baseline comparison: Phase 1 alone on the same rows.
        # Set-based: Phase 1 finds 3 unique (row_id, kind) pairs
        # out of the 9 expected (the 4th finding is A2 firing
        # twice, once per field — counted in findings_found).
        data = _load("bench_A_contradiction.json")
        expected = {tuple(pair)
                    for pair in data["ground_truth"]["expected_findings"]}
        phase1_list = detect_contradictions(data["mapping_rows"])
        phase1 = {(f["row_id"], f["kind"]) for f in phase1_list}
        precision, recall, f1, fp, fn = _prf(phase1, expected)
        gt = data["ground_truth"]["baseline_phase1"]
        self.assertEqual(_frac_str(precision), gt["precision"])
        self.assertEqual(_frac_str(recall), gt["recall"])
        self.assertEqual(_frac_str(f1), gt["f1"])
        self.assertEqual(len(phase1_list), gt["findings_found"])


class TestRealDataA(unittest.TestCase):
    def test_real_data_report_is_the_calibrated_set(self):
        # Phase 1's calibrated 6 findings are preserved; the
        # extended and cross-row layers fire 0 times on the real
        # 387 rows (the tightened aspect heuristic produces no
        # false positives on real prose — recorded, not assumed).
        report = contradiction_report()
        self.assertEqual(report["rows_scored"], 387)
        self.assertEqual(report["findings_count"], 6)
        self.assertEqual(report["counts_by_kind"],
                         {"none_strength_substantive_evidence": 6})
        self.assertEqual(report["counts_by_layer"],
                         {"phase1_row_level": 6,
                          "extended_row_level": 0, "cross_row": 0})


# ============================================================ Algorithm B
def _bench_b_graph(data):
    return data["graph"]


class TestChangePropagationUnits(unittest.TestCase):
    def test_invalid_inputs_raise(self):
        data = _load("bench_B_change_propagation.json")
        graph = _bench_b_graph(data)
        with self.assertRaises(ValueError):
            change_propagation.propagate_change(graph=graph)
        with self.assertRaises(ValueError):
            change_propagation.propagate_change(
                graph=graph, node_id="R1", change_kind="nope")
        with self.assertRaises(ValueError):
            change_propagation.propagate_change(
                graph=graph, node_id="NOPE", change_kind="provision")

    def test_prediction_marker_on_every_item_and_report(self):
        data = _load("bench_B_change_propagation.json")
        result = change_propagation.propagate_change(
            graph=_bench_b_graph(data), node_id="R1",
            change_kind="provision",
            candidates=list(
                data["ground_truth"]["expected_classifications"]),
            mapping_rows=data["mapping_rows"])
        marker = change_propagation.PREDICTION_MARKER
        self.assertTrue(result["prediction_marker"].startswith(
            "PREDICTION, NOT A LEGAL CONCLUSION"))
        for item in result["items"]:
            self.assertEqual(item["prediction_marker"], marker)


class TestBenchmarkB(unittest.TestCase):
    def test_expected_classifications_hops_and_counts(self):
        data = _load("bench_B_change_propagation.json")
        gt = data["ground_truth"]
        result = change_propagation.propagate_change(
            graph=_bench_b_graph(data),
            node_id=data["changed_node"],
            change_kind=data["change_kind"],
            candidates=list(gt["expected_classifications"]),
            mapping_rows=data["mapping_rows"])
        observed = {i["item"]: i["classification"]
                    for i in result["items"]}
        self.assertEqual(observed, gt["expected_classifications"])
        self.assertEqual(result["counts_by_class"],
                         gt["counts_by_class"])
        for item, hop in gt["expected_load_bearing_hops"].items():
            got = next(i for i in result["items"]
                       if i["item"] == item)
            self.assertEqual(got["load_bearing_hop"], hop, item)
        for item, band in gt["expected_confidence_bands"].items():
            got = next(i for i in result["items"]
                       if i["item"] == item)
            self.assertEqual(got["confidence_band"], band, item)
        self.assertEqual(
            result["by_category"]["mappings"]["count"],
            gt["expected_mapping_edge_count"])
        self.assertTrue(gt["prediction_marker_present_on_all_items"])
        # Precision/recall over the classification task itself:
        # every candidate classified exactly as hand-derived.
        correct = sum(1 for item, cls in observed.items()
                      if gt["expected_classifications"][item] == cls)
        self.assertEqual(correct, len(gt["expected_classifications"]))

    def test_alg4_baseline_counts_and_the_two_demotions(self):
        # Baseline comparison (not better/worse — different
        # questions): algorithm 4 puts the two administrative-edge
        # items {O1, F} in CONFIRMED; this engine demotes them to
        # potential. Algorithm 4 expresses no no-impact/unknown
        # class; this engine expresses 3 items there.
        data = _load("bench_B_change_propagation.json")
        gt = data["ground_truth"]["alg4_baseline"]
        base = alg4_blast_radius.run(
            graph=_bench_b_graph(data), node_id="R1",
            change_kind="provision")
        self.assertEqual(
            base["full_graph_propagate"]["confirmed_hop_1_nodes"],
            gt["confirmed_hop_1_count"])
        self.assertEqual(
            base["full_graph_propagate"]["possible_hop_2_plus_nodes"],
            gt["possible_hop_2_plus_count"])
        confirmed = {n["node"]
                     for n in base["confirmed_impacts"]["nodes"]}
        self.assertEqual(confirmed, set(gt["confirmed_hop_1_nodes"]))
        self.assertIn("O1", confirmed)
        self.assertIn("F", confirmed)


class TestRealDataB(unittest.TestCase):
    def test_real_graph_small_candidate_set(self):
        graph = common.load_graph()
        result = change_propagation.propagate_change(
            graph=graph, node_id="CA-SB53-22757-12",
            change_kind="provision",
            candidates=["iso-A.2.2", "iso-A.2.4", "CA-SB53-22757-11",
                        "NO-SUCH-NODE"])
        by_item = {i["item"]: i for i in result["items"]}
        # A.2.2 is a direct Partial mapping of the changed
        # requirement: one load-bearing edge away.
        self.assertEqual(by_item["iso-A.2.2"]["classification"],
                         "direct")
        self.assertEqual(by_item["iso-A.2.2"]["load_bearing_hop"], 1)
        self.assertEqual(by_item["NO-SUCH-NODE"]["classification"],
                         "unknown")
        for item in result["items"]:
            self.assertTrue(item["prediction_marker"].startswith(
                "PREDICTION, NOT A LEGAL CONCLUSION"))


# ============================================================ Algorithm C
class TestDivergenceModality(unittest.TestCase):
    def test_prohibition_checked_before_mandate(self):
        self.assertEqual(divergence_engine.modality(
            "Developers must not disclose the weights."), "prohibition")
        self.assertEqual(divergence_engine.modality(
            "Developers must publish a framework."), "mandate")
        self.assertEqual(divergence_engine.modality(
            "Developers should maintain documentation."),
            "recommendation")
        self.assertEqual(divergence_engine.modality(
            "Developers may use a template."), "permission")
        self.assertEqual(divergence_engine.modality(
            "Definitions and thresholds."), "unspecified")


class TestDivergenceAnalysePair(unittest.TestCase):
    def _rows(self, a_summary, b_summary, a_theme="T", b_theme="T",
              a_date="2026-01-01", b_date="2026-02-01",
              a_applies="developers", b_applies="developers"):
        ra = {"Req_ID": "CA-X", "framework": "CA",
              "Plain_Summary": a_summary, "Theme": a_theme,
              "Effective_Date": a_date, "Applies_To": a_applies}
        rb = {"Req_ID": "EU-X", "framework": "EU",
              "Plain_Summary": b_summary, "Theme": b_theme,
              "Effective_Date": b_date, "Applies_To": b_applies}
        return ra, rb

    def test_incompatible_same_words_opposite_duty(self):
        ra, rb = self._rows(
            "Developers must not disclose the weights of a model.",
            "Developers must disclose the weights of a model.")
        out = divergence_engine.analyse_pair(
            ra, rb, {"A.5.1"}, {"A.6.1"}, 0.74, ["weights", "disclose"])
        self.assertEqual(out["classification"], "incompatible")
        self.assertIn("CA-X", out["explanation"])
        self.assertIn("EU-X", out["explanation"])
        self.assertIn("prohibition", out["explanation"])

    def test_no_signal_pair(self):
        ra, rb = self._rows("", "", a_theme="", b_theme="")
        out = divergence_engine.analyse_pair(ra, rb, set(), set(),
                                             0.0, [])
        self.assertEqual(out["classification"], "insufficient_signal")

    def test_every_pair_carries_a_traceable_explanation(self):
        ra, rb = self._rows("Developers must assess risk.",
                            "Providers must assess risk.")
        out = divergence_engine.analyse_pair(
            ra, rb, {"A.5.1"}, {"A.5.1", "A.6.1"}, 0.5, ["assess"])
        self.assertTrue(out["explanation"])
        self.assertIn("Rule fired:", out["explanation"])
        self.assertIn("A.5.1", out["explanation"])
        self.assertEqual(out["status"].split(" — ")[0],
                         "CANDIDATE FOR HUMAN REVIEW")


class TestBenchmarkC(unittest.TestCase):
    def test_designated_pairs_classify_as_hand_derived(self):
        data = _load("bench_C_divergence.json")
        result = divergence_engine.run(
            requirement_rows=data["requirement_rows"],
            mapping_rows=data["mapping_rows"])
        got = {(p["requirement_a"], p["requirement_b"]):
               p["classification"] for p in result["pairs"]}
        expected = {(a, b): cls for a, b, cls
                    in data["ground_truth"]["designated_pairs"]}
        for pair, cls in expected.items():
            self.assertEqual(got[pair], cls, pair)
        correct = sum(1 for pair in expected
                      if got[pair] == expected[pair])
        self.assertEqual("%d/%d" % (correct, len(expected)),
                         data["ground_truth"]["expected_accuracy"])

    def test_aligned_task_precision_recall_f1(self):
        # Binary task: "aligned" detection over the 7 designated
        # pairs. Engine: P=R=F1=1. Naive cosine>=0.5 baseline:
        # P=1/4, R=1/1, F1=2/5.
        data = _load("bench_C_divergence.json")
        gt = data["ground_truth"]
        result = divergence_engine.run(
            requirement_rows=data["requirement_rows"],
            mapping_rows=data["mapping_rows"])
        got = {(p["requirement_a"], p["requirement_b"]):
               p for p in result["pairs"]}
        designated = [tuple(pair[:2]) for pair in
                      gt["designated_pairs"]]
        expected_aligned = {pair for pair in designated
                            if dict((tuple(p[:2]), p[2]) for p in
                                    gt["designated_pairs"])[pair]
                            == "aligned"}
        observed_aligned = {pair for pair in designated
                            if got[pair]["classification"] == "aligned"}
        precision, recall, f1, fp, fn = _prf(observed_aligned,
                                             expected_aligned)
        self.assertEqual(_frac_str(precision), gt["precision"])
        self.assertEqual(_frac_str(recall), gt["recall"])
        self.assertEqual(_frac_str(f1), gt["f1"])
        self.assertEqual(fp, gt["false_positives"])
        self.assertEqual(fn, gt["false_negatives"])
        # Naive baseline from the same run's cosine features.
        naive_aligned = {pair for pair in designated
                         if got[pair]["features"]["tfidf_cosine"]
                         >= 0.5}
        n_precision, n_recall, n_f1, n_fp, n_fn = _prf(
            naive_aligned, expected_aligned)
        base = gt["baseline_naive_cosine"]
        self.assertEqual(_frac_str(n_precision), base["precision"])
        self.assertEqual(_frac_str(n_recall), base["recall"])
        self.assertEqual(_frac_str(n_f1), base["f1"])
        self.assertEqual(["%s x %s" % pair for pair in n_fp],
                         base["false_positives"])

    def test_top_cosine_pair_is_not_an_alignment(self):
        data = _load("bench_C_divergence.json")
        gt = data["ground_truth"]["top_cosine_pair"]
        result = divergence_engine.run(
            requirement_rows=data["requirement_rows"],
            mapping_rows=data["mapping_rows"])
        top = max(result["pairs"],
                  key=lambda p: p["features"]["tfidf_cosine"])
        self.assertEqual(
            (top["requirement_a"], top["requirement_b"]),
            tuple(gt["pair"]))
        self.assertAlmostEqual(top["features"]["tfidf_cosine"],
                               gt["cosine"], places=4)
        self.assertEqual(top["classification"], gt["classification"])


class TestRealDataC(unittest.TestCase):
    def test_real_data_run_completes_with_no_equivalence_verdict(self):
        result = divergence_engine.run()
        self.assertEqual(result["requirements_compared"], 101)
        self.assertGreater(result["pairs_compared"], 0)
        self.assertIsNone(result["equivalence_verdict"])
        for pair in result["pairs"]:
            self.assertIn(pair["classification"],
                          divergence_engine.CLASSES)
            self.assertTrue(pair["explanation"])


if __name__ == "__main__":
    unittest.main()
