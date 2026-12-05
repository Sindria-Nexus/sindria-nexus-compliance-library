"""Tests for the Pass 6 benchmark system (Part 6).

Stdlib unittest only, no network. Synthetic datasets are built in
memory by ``benchmarks.datasets``; algorithm 9's synthetic package
root is built in a tempfile (never in the package tree). Run from the
package root::

    python3 -m unittest tests.test_benchmarks -v

Every test must pass; exit code is part of the result.
"""

import io
import json
import sys
import tempfile
import types
import unittest
from contextlib import redirect_stdout
from datetime import date
from pathlib import Path

PKG_ROOT = Path(__file__).resolve().parent.parent
if str(PKG_ROOT) not in sys.path:
    sys.path.insert(0, str(PKG_ROOT))

from algorithms import source_integrity  # noqa: E402
from benchmarks import datasets as datasets_mod  # noqa: E402
from benchmarks import metrics as bench_metrics  # noqa: E402
from benchmarks.datasets import DATASETS, Dataset, get_dataset  # noqa: E402
from benchmarks.harness import (  # noqa: E402
    DatasetError, _evaluate_spec, evaluate, main as harness_main,
    validate_dataset)
from graph import detect_cycles, validate  # noqa: E402


def _jaccard(a, b):
    union = set(a) | set(b)
    return len(set(a) & set(b)) / len(union) if union else 1.0


def _ns_dataset(name, ground_truth, benchmarks, graph, req_rows=(),
                map_rows=(), pkg_root_builder=None):
    """A dataset-shaped namespace (for adversarial tests that cannot go
    through the Dataset constructor)."""
    return types.SimpleNamespace(
        name=name, ground_truth=ground_truth, benchmarks=benchmarks,
        graph=graph, requirement_rows=list(req_rows),
        mapping_rows=list(map_rows), pkg_root_builder=pkg_root_builder)


class TestDatasetGroundTruths(unittest.TestCase):
    def test_all_dataset_graphs_validate(self):
        for name, ds in DATASETS.items():
            self.assertEqual(validate(ds.graph), [], name)

    def test_identical_frameworks_jaccard_by_hand(self):
        ds = get_dataset("identical-frameworks")
        items = {}
        for row in ds.mapping_rows:
            items.setdefault(row["framework"], set()).add(row["Control_ID"])
        self.assertEqual(_jaccard(items["CA"], items["EU"]), 1.0)
        partial = {}
        for row in ds.mapping_rows:
            if row["Match_Strength"] == "Partial":
                partial.setdefault(row["framework"], set()).add(
                    row["Control_ID"])
        self.assertEqual(_jaccard(partial["CA"], partial["EU"]), 1.0)
        self.assertEqual(
            ds.ground_truth["alg2_scope_jaccard_all"]["expected"], 1.0)

    def test_overlapping_frameworks_jaccard_by_hand(self):
        ds = get_dataset("overlapping-frameworks")
        items, partial = {}, {}
        for row in ds.mapping_rows:
            items.setdefault(row["framework"], set()).add(row["Control_ID"])
            if row["Match_Strength"] == "Partial":
                partial.setdefault(row["framework"], set()).add(
                    row["Control_ID"])
        self.assertEqual(_jaccard(items["CA"], items["EU"]), 0.6)
        self.assertEqual(_jaccard(partial["CA"], partial["EU"]), 0.5)
        self.assertEqual(
            ds.ground_truth["alg2_scope_jaccard_all"]["expected"], 0.6)
        self.assertEqual(
            ds.ground_truth["alg2_scope_jaccard_partial"]["expected"], 0.5)

    def test_conflicting_dates_rows_encode_the_conflict(self):
        ds = get_dataset("conflicting-dates")
        ca = next(r for r in ds.requirement_rows
                  if r["Req_ID"] == "CA-SYN-C1")
        eu = next(r for r in ds.requirement_rows
                  if r["Req_ID"] == "EU-SYN-C1")
        self.assertNotEqual(ca["Effective_Date"], eu["Effective_Date"])
        self.assertIn("2026-01-01", ca["Notes"])
        self.assertNotEqual(ca["Effective_Date"], "2026-01-01")
        self.assertEqual(eu["Effective_Date"], "2026-01-01")

    def test_outdated_source_age_is_398_days(self):
        ds = get_dataset("outdated-source")
        row = ds.mapping_rows[0]
        age = (date(2026, 12, 4)
               - date.fromisoformat(row["Snapshot_Date"])).days
        self.assertEqual(age, 398)
        self.assertGreater(age, 365)

    def test_superseded_edge_present_in_graph(self):
        ds = get_dataset("superseded-provision")
        edges = [(e["source"], e["type"], e["target"])
                 for e in ds.graph["edges"]]
        self.assertIn(("CA-SYN-E2", "SUPERSEDES", "CA-SYN-E1"), edges)

    def test_circular_dependency_cycle_detected(self):
        ds = get_dataset("circular-dependency")
        result = detect_cycles(ds.graph)
        self.assertEqual(result["count"], 1)
        self.assertEqual(sorted(result["cycles"][0]),
                         ["CA-SYN-F1", "CA-SYN-F2", "CA-SYN-F3"])

    def test_missing_evidence_row_is_really_empty(self):
        ds = get_dataset("missing-evidence")
        self.assertEqual(ds.mapping_rows[0]["Evidence_Examples"], "")
        self.assertEqual(ds.mapping_rows[0]["Match_Strength"], "Partial")

    def test_unsupported_row_really_contradicts_its_strength(self):
        ds = get_dataset("unsupported-mapping")
        row = ds.mapping_rows[0]
        self.assertEqual(row["Match_Strength"], "Partial")
        self.assertIn("does not address any part", row["Gap"])
        self.assertIn("No overlap", row["Rationale"])

    def test_large_graph_edge_counts_match_ground_truth(self):
        for name in ("large-graph-1x", "large-graph-3x", "large-graph-10x"):
            ds = get_dataset(name)
            self.assertEqual(
                len(ds.graph["edges"]),
                ds.ground_truth["graph_total_edges"]["expected"], name)
        self.assertEqual(len(get_dataset("large-graph-10x").graph["edges"]),
                         18806)

    def test_empty_dataset_is_empty(self):
        ds = get_dataset("empty-graph")
        self.assertEqual(ds.requirement_rows, [])
        self.assertEqual(ds.mapping_rows, [])
        self.assertEqual(ds.graph["nodes"], [])
        self.assertEqual(ds.graph["edges"], [])


class TestMetrics(unittest.TestCase):
    def test_exact_match_floats(self):
        self.assertTrue(bench_metrics.exact_match(0.6, 0.6)[0])
        self.assertTrue(bench_metrics.exact_match(0.3333, 1 / 3,
                                                  tol=1e-4)[0])
        self.assertFalse(bench_metrics.exact_match(0.6, 0.5)[0])

    def test_list_match_order_insensitive(self):
        self.assertTrue(bench_metrics.list_match(["b", "a"], ["a", "b"])[0])
        self.assertFalse(bench_metrics.list_match(["a"], ["a", "b"])[0])

    def test_dict_match(self):
        self.assertTrue(bench_metrics.dict_match({"a": 1}, {"a": 1})[0])
        self.assertFalse(bench_metrics.dict_match({"a": 1}, {"a": 2})[0])
        self.assertFalse(bench_metrics.dict_match({"a": 1},
                                                  {"a": 1, "b": 2})[0])

    def test_subset_contains_allows_extras(self):
        self.assertTrue(bench_metrics.subset_contains(
            ["a", "b", "c"], ["a", "b"])[0])
        self.assertFalse(bench_metrics.subset_contains(["a"], ["a", "b"])[0])

    def test_within_budget(self):
        self.assertTrue(bench_metrics.within_budget(5.054, 120)[0])
        self.assertFalse(bench_metrics.within_budget(120.001, 120)[0])

    def test_precision_recall_exact_fractions(self):
        passed, detail = bench_metrics.precision_recall(
            {"a", "b", "c"}, {"a", "b"})
        self.assertFalse(passed)
        self.assertIn("precision 2/3", detail)
        self.assertIn("recall 1", detail)
        passed, _ = bench_metrics.precision_recall({"a"}, {"a"})
        self.assertTrue(passed)

    def test_brute_force_optimum(self):
        coverage = {"c1": {"x", "y"}, "c2": {"y", "z"}, "c3": {"x", "z"}}
        size, picks = bench_metrics.brute_force_set_cover(coverage)
        self.assertEqual(size, 2)
        covered = set()
        for pick in picks:
            covered |= coverage[pick]
        self.assertEqual(covered, {"x", "y", "z"})

    def test_brute_force_refuses_large_inputs(self):
        coverage = {"c%02d" % i: {"u%d" % i} for i in range(21)}
        with self.assertRaises(ValueError):
            bench_metrics.brute_force_set_cover(coverage)

    def test_harmonic_bound(self):
        self.assertTrue(bench_metrics.greedy_within_harmonic_bound(
            2, 2, 4)[0])
        self.assertFalse(bench_metrics.greedy_within_harmonic_bound(
            5, 2, 2)[0])

    def test_coverage_from_mapping_rows_partial_only(self):
        rows = datasets_mod._MAPS_B
        coverage = bench_metrics.coverage_from_mapping_rows(rows)
        self.assertEqual(set(coverage), {"9.1", "A.5.1", "A.7.5", "A.6.1"})
        self.assertEqual(coverage["A.2.2"] if "A.2.2" in coverage else None,
                         None)


class TestHarnessOutcomes(unittest.TestCase):
    def test_identical_frameworks_passes(self):
        self.assertEqual(evaluate("identical-frameworks")["status"], "PASS")

    def test_overlapping_frameworks_passes(self):
        self.assertEqual(evaluate("overlapping-frameworks")["status"],
                         "PASS")

    def test_conflicting_dates_passes(self):
        self.assertEqual(evaluate("conflicting-dates")["status"], "PASS")

    def test_outdated_source_passes(self):
        self.assertEqual(evaluate("outdated-source")["status"], "PASS")

    def test_superseded_provision_passes(self):
        self.assertEqual(evaluate("superseded-provision")["status"], "PASS")

    def test_circular_dependency_passes(self):
        self.assertEqual(evaluate("circular-dependency")["status"], "PASS")

    def test_missing_evidence_passes(self):
        self.assertEqual(evaluate("missing-evidence")["status"], "PASS")

    def test_unsupported_mapping_passes_on_gap_metric(self):
        # Pass 7 Phase 1: the Gap/Strength Contradiction Detector
        # (algorithms/contradiction.py) closes benchmark F-3. The
        # ground truth (expected True) is unchanged; the observed
        # value is now True because the detector flags the row.
        result = evaluate("unsupported-mapping")
        self.assertEqual(result["status"], "PASS")
        gap = [b for b in result["benchmarks"]
               if b["algorithm"] == "gap-contradiction"][0]
        self.assertEqual(gap["status"], "PASS")
        metric = gap["metrics"][0]
        self.assertEqual(metric["metric"], "gap_contradiction_flagged")
        self.assertIs(metric["observed"], True)
        self.assertIs(metric["expected"], True)

    def test_empty_graph_is_inconclusive_never_pass(self):
        result = evaluate("empty-graph")
        self.assertEqual(result["status"], "INCONCLUSIVE")
        self.assertNotEqual(result["status"], "PASS")

    def test_large_graph_1x_passes(self):
        self.assertEqual(evaluate("large-graph-1x")["status"], "PASS")

    def test_not_applicable_for_unlisted_algorithm(self):
        result = evaluate("conflicting-dates", "10")
        self.assertEqual(result["status"], "NOT_APPLICABLE")

    def test_error_result_carries_no_traceback(self):
        # L-9 (Pass 6 security review): ERROR results must carry the
        # error string only — tracebacks leak local paths into output
        # files. Force an algorithm run to raise and check the shape.
        import unittest.mock as mock
        from benchmarks import harness as harness_mod
        with mock.patch.object(harness_mod.alg1_dependency, "run",
                               side_effect=RuntimeError("boom")):
            result = _evaluate_spec(
                get_dataset("identical-frameworks"),
                {"algorithm": "1", "metrics": []}, None)
        self.assertEqual(result["status"], "ERROR")
        self.assertIn("boom", result["error"])
        self.assertNotIn("traceback", result)

    def test_evaluate_is_deterministic(self):
        first = evaluate("identical-frameworks")
        second = evaluate("identical-frameworks")
        for a, b in zip(first["benchmarks"], second["benchmarks"]):
            self.assertEqual(a["status"], b["status"])
            self.assertEqual(a["metrics"], b["metrics"])


class TestHarnessAdversarial(unittest.TestCase):
    def test_missing_ground_truth_raises(self):
        ds = _ns_dataset("corrupt", None, [], {"nodes": [], "edges": []})
        with self.assertRaises(DatasetError):
            validate_dataset(ds)

    def test_empty_ground_truth_raises(self):
        ds = _ns_dataset("corrupt", {}, [], {"nodes": [], "edges": []})
        with self.assertRaises(DatasetError):
            validate_dataset(ds)

    def test_unknown_metric_raises(self):
        ds = _ns_dataset(
            "corrupt", {"nope": {"expected": 1}},
            [{"algorithm": "1", "run_kwargs": {}, "metrics": ["nope"]}],
            {"nodes": [], "edges": []})
        with self.assertRaises(DatasetError):
            validate_dataset(ds)

    def test_unknown_algorithm_raises(self):
        ds = _ns_dataset(
            "corrupt", {"x": {"expected": 1}},
            [{"algorithm": "99", "run_kwargs": {}, "metrics": ["x"]}],
            {"nodes": [], "edges": []})
        with self.assertRaises(DatasetError):
            validate_dataset(ds)

    def test_metric_without_expected_value_raises(self):
        ds = _ns_dataset(
            "corrupt", {"other": {"expected": 1}},
            [{"algorithm": "1", "run_kwargs": {},
              "metrics": ["alg1_sole_partial"]}],
            {"nodes": [], "edges": []})
        with self.assertRaises(DatasetError):
            validate_dataset(ds)

    def test_unknown_dataset_raises(self):
        with self.assertRaises(DatasetError):
            evaluate("no-such-dataset")

    def test_corrupt_graph_fails_loudly_not_silently(self):
        ds = get_dataset("missing-evidence")
        broken_graph = {"nodes": list(ds.graph["nodes"]),
                        "edges": list(ds.graph["edges"]) + [{
                            "id": "e99999", "source": "CA-SYN-G1",
                            "target": "no-such-node",
                            "type": "DEPENDS_ON",
                            "provenance": {"source_file": "test",
                                           "ref": "test"},
                            "evidence": "test"}],
                        "meta": {}}
        corrupt = _ns_dataset(
            "corrupt-graph",
            {"graph_validate_errors": {
                "expected": [],
                "derivation": "The graph was built to validate; the "
                              "injected dangling edge breaks it.",
                "limits": "Structural validity only."}},
            [{"algorithm": "graph-validate", "run_kwargs": {},
              "metrics": ["graph_validate_errors"]}],
            broken_graph, ds.requirement_rows, ds.mapping_rows)
        result = _evaluate_spec(
            corrupt, corrupt.benchmarks[0], None)
        self.assertEqual(result["status"], "FAIL")
        observed = result["metrics"][0]["observed"]
        self.assertTrue(any("dangling" in e for e in observed),
                        observed)

    def test_depends_on_between_requirements_is_rejected(self):
        # Grounds the circular-dependency dataset's design choice: the
        # schema permits no requirement -> requirement DEPENDS_ON edge,
        # so a DEPENDS_ON cycle cannot be a valid graph.
        ds = get_dataset("circular-dependency")
        nodes = list(ds.graph["nodes"])
        edges = list(ds.graph["edges"]) + [{
            "id": "e99998", "source": "CA-SYN-F1", "target": "CA-SYN-F2",
            "type": "DEPENDS_ON",
            "provenance": {"source_file": "test", "ref": "test"},
            "evidence": "test"}]
        errors = validate({"nodes": nodes, "edges": edges, "meta": {}})
        self.assertTrue(any("disallowed triple" in e for e in errors),
                        errors)

    def test_algorithm_9_without_synthetic_root_is_refused(self):
        ds = get_dataset("missing-evidence")
        spec = {"algorithm": "9", "run_kwargs": {},
                "metrics": ["alg9_source_status"]}
        with self.assertRaises(DatasetError):
            _evaluate_spec(ds, spec, None)

    def test_outdated_pkg_root_builder(self):
        ds = get_dataset("outdated-source")
        with tempfile.TemporaryDirectory() as tmp:
            root = ds.pkg_root_builder(Path(tmp))
            config = json.loads(
                (root / "monitoring" / "config.json").read_text())
            self.assertEqual(config["sources"][0]["source_id"],
                             "syn-old-statute")
            self.assertTrue(
                (root / "california-preview" / "data"
                 / "ca_mappings.csv").exists())
            result = source_integrity.run(pkg_root=root,
                                          reference_date="2026-12-04")
            statuses = {s["source_id"]: s["verification_status"]
                        for s in result["sources"]}
            self.assertEqual(statuses, {"syn-old-statute": "OUTDATED"})


class TestHarnessCLI(unittest.TestCase):
    def test_list_exits_zero(self):
        buf = io.StringIO()
        with redirect_stdout(buf):
            self.assertEqual(harness_main(["--list"]), 0)
        self.assertIn("identical-frameworks", buf.getvalue())

    def test_single_dataset_cli_exits_zero_on_pass(self):
        buf = io.StringIO()
        with redirect_stdout(buf):
            self.assertEqual(
                harness_main(["--dataset", "conflicting-dates"]), 0)

    def test_single_dataset_cli_exits_zero_on_unsupported_mapping(self):
        # Pass 7 Phase 1: benchmark F-3 is closed, so the
        # unsupported-mapping dataset now exits 0 (it exited 1 while
        # the gap_contradiction_flagged FAIL was open).
        buf = io.StringIO()
        with redirect_stdout(buf):
            self.assertEqual(
                harness_main(["--dataset", "unsupported-mapping"]), 0)

    def test_json_output_is_serialisable(self):
        with tempfile.TemporaryDirectory() as tmp:
            out = Path(tmp) / "out.json"
            buf = io.StringIO()
            with redirect_stdout(buf):
                code = harness_main(["--dataset", "conflicting-dates",
                                     "--json", str(out)])
            self.assertEqual(code, 0)
            data = json.loads(out.read_text(encoding="utf-8"))
            self.assertEqual(data[0]["dataset"], "conflicting-dates")
            self.assertEqual(data[0]["status"], "PASS")

    def test_json_output_handles_tuple_keys(self):
        # Regression: claim-evidence ground truth keys are (requirement,
        # control) tuples; --json must not raise TypeError on them.
        from benchmarks.harness import _jsonable
        data = _jsonable({"expected": {("CA-SYN-G1", "A.5.1"):
                                       "inconsistent"}})
        self.assertEqual(data, {"expected": {"CA-SYN-G1|A.5.1":
                                             "inconsistent"}})
        json.dumps(data)  # must not raise


if __name__ == "__main__":
    unittest.main()
