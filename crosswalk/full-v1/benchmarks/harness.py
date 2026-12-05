"""Evaluation harness for the Pass 6 benchmark datasets.

Runs a named algorithm over a named dataset and returns a structured
result: dataset, algorithm, metric values, expected vs observed,
pass/fail per metric, runtime seconds. Deterministic (no randomness;
fixed reference date 2026-12-04).

Usage (from the package root)::

    python3 -m benchmarks.harness --list
    python3 -m benchmarks.harness --dataset conflicting-dates
    python3 -m benchmarks.harness --dataset identical-frameworks --algorithm 2
    python3 -m benchmarks.harness --all [--json /tmp/benchmarks.json]

Exit code: 0 when no benchmark FAILs or ERRORs (INCONCLUSIVE and
NOT_APPLICABLE do not fail the run); 1 when at least one benchmark
fails or errors; 2 on a usage or dataset-configuration error.

Loud-failure rules (never a silent pass):

* A dataset whose ground truth is missing, empty, or references an
  unknown metric/algorithm raises :class:`DatasetError`.
* An algorithm that raises is reported as status ERROR with the
  exception text — never as a pass.
* An empty dataset (no rows, no nodes) is INCONCLUSIVE for every
  metric: there is no signal, so nothing may pass vacuously.
* Algorithm 9 reads package files, not injected rows, so it only runs
  on datasets that materialise a synthetic package root
  (``pkg_root_builder``). Asking for it elsewhere is a configuration
  error, not a run against the real package data.
"""

import argparse
import json
import sys
import tempfile
import time
from pathlib import Path

PKG_ROOT = Path(__file__).resolve().parent.parent
if str(PKG_ROOT) not in sys.path:
    sys.path.insert(0, str(PKG_ROOT))

from algorithms import alg1_dependency  # noqa: E402
from algorithms import alg2_divergence  # noqa: E402
from algorithms import alg3_evidence  # noqa: E402
from algorithms import alg4_blast_radius  # noqa: E402
from algorithms import alg5_uncertainty  # noqa: E402
from algorithms import claim_evidence  # noqa: E402
from algorithms import collision_detection  # noqa: E402
from algorithms import contradiction  # noqa: E402
from algorithms import control_survivability  # noqa: E402
from algorithms import coverage_optimizer  # noqa: E402
from algorithms import source_integrity  # noqa: E402
from algorithms import volatility_forecasting  # noqa: E402
from graph import detect_cycles, validate  # noqa: E402

from benchmarks import datasets as datasets_mod  # noqa: E402
from benchmarks import metrics as bench_metrics  # noqa: E402

REFERENCE_DATE = "2026-12-04"

# Algorithm ids the harness can run. "1"-"10" and "claim-evidence" are
# the package's algorithms; "graph-validate" / "graph-cycles" are
# foundation checks over the dataset graph; "gap-contradiction" is a
# cross-algorithm coverage check (see _run_gap_contradiction).
ALGORITHM_IDS = ("1", "2", "3", "4", "5", "6", "7", "8", "9", "10",
                 "claim-evidence", "graph-validate", "graph-cycles",
                 "gap-contradiction")

ALGORITHM_NAMES = {
    "1": alg1_dependency.ALGORITHM_NAME,
    "2": alg2_divergence.ALGORITHM_NAME,
    "3": alg3_evidence.ALGORITHM_NAME,
    "4": alg4_blast_radius.ALGORITHM_NAME,
    "5": alg5_uncertainty.ALGORITHM_NAME,
    "6": collision_detection.ALGORITHM["name"],
    "7": volatility_forecasting.ALGORITHM["name"],
    "8": control_survivability.ALGORITHM["name"],
    "9": source_integrity.ALGORITHM["name"],
    "10": coverage_optimizer.ALGORITHM["name"],
    "claim-evidence": claim_evidence.ALGORITHM["name"],
    "graph-validate": "Graph validation (graph.validate)",
    "graph-cycles": "Cycle detection (graph.detect_cycles)",
    "gap-contradiction": "Gap/strength contradiction coverage check",
}

# Algorithms that accept injected synthetic rows (as opposed to reading
# package files). Algorithm 9 is excluded: it reads monitoring/config.json
# and the mapping CSVs from a package root, so it only runs where the
# dataset materialises a synthetic root.
INJECTABLE_ALGORITHMS = ("1", "2", "3", "4", "5", "6", "7", "8", "10",
                         "claim-evidence")


class DatasetError(Exception):
    """A dataset is misconfigured (missing/corrupt ground truth, unknown
    algorithm or metric). Raised loudly; never a silent pass."""


# ------------------------------------------------------------------ running
def _run_algorithm(algorithm_id, dataset, run_kwargs, pkg_root):
    """Dispatch one algorithm over the dataset's synthetic inputs."""
    graph = dataset.graph
    req_rows = dataset.requirement_rows
    map_rows = dataset.mapping_rows
    if algorithm_id == "1":
        return alg1_dependency.run(graph=graph, **run_kwargs)
    if algorithm_id == "2":
        return alg2_divergence.run(graph=graph, mapping_rows=map_rows,
                                   requirement_rows=req_rows, **run_kwargs)
    if algorithm_id == "3":
        return alg3_evidence.run(graph=graph, mapping_rows=map_rows,
                                 requirement_rows=req_rows, **run_kwargs)
    if algorithm_id == "4":
        return alg4_blast_radius.run(graph=graph, **run_kwargs)
    if algorithm_id == "5":
        return alg5_uncertainty.run(graph=graph, mapping_rows=map_rows,
                                    requirement_rows=req_rows, **run_kwargs)
    if algorithm_id == "6":
        return collision_detection.run(requirements=req_rows, **run_kwargs)
    if algorithm_id == "7":
        return volatility_forecasting.run(
            requirements=req_rows, pkg_root=pkg_root,
            reference_date=REFERENCE_DATE, **run_kwargs)
    if algorithm_id == "8":
        return control_survivability.run(
            requirements=req_rows, mappings=map_rows, pkg_root=pkg_root,
            reference_date=REFERENCE_DATE, **run_kwargs)
    if algorithm_id == "9":
        return source_integrity.run(pkg_root=pkg_root, **run_kwargs)
    if algorithm_id == "10":
        return coverage_optimizer.run(
            requirements=req_rows, mappings=map_rows, pkg_root=pkg_root,
            reference_date=REFERENCE_DATE, **run_kwargs)
    if algorithm_id == "claim-evidence":
        return claim_evidence.run(requirements=req_rows, mappings=map_rows,
                                  pkg_root=pkg_root, **run_kwargs)
    if algorithm_id == "graph-validate":
        return {"errors": validate(graph)}
    if algorithm_id == "graph-cycles":
        return detect_cycles(graph)
    if algorithm_id == "gap-contradiction":
        return _run_gap_contradiction(dataset, pkg_root)
    raise DatasetError("unknown algorithm id: %r" % (algorithm_id,))


def _run_gap_contradiction(dataset, pkg_root):
    """Coverage check: does ANY algorithm flag a Partial row whose
    Gap/Rationale contradict its strength?

    The Gap/Strength Contradiction Detector
    (``algorithms/contradiction.py``, Pass 7 Phase 1) runs over the
    dataset's mapping rows and reports explainable findings (row id,
    kind, fields, reason). ``flagged`` is True when it finds at
    least one contradiction. The other injectable algorithms are
    still run for the audit trail (they complete without emitting a
    contradiction flag — the keyword-overlap checks cannot see a
    Gap/strength contradiction), and algorithm 9 is skipped with
    its reason: it reads package files, not injected rows.
    """
    checked = {}
    for alg_id in INJECTABLE_ALGORITHMS:
        kwargs = {}
        if alg_id == "4":
            if not dataset.requirement_rows:
                checked[alg_id] = "skipped: no requirement node to change"
                continue
            kwargs = {"node_id": dataset.requirement_rows[0]["Req_ID"],
                      "change_kind": "provision"}
        try:
            _run_algorithm(alg_id, dataset, kwargs, pkg_root)
        except Exception as exc:  # noqa: BLE001 - recorded, not hidden
            checked[alg_id] = "error: %s" % exc
            continue
        checked[alg_id] = "ran: no Gap/strength contradiction flag emitted"
    findings = contradiction.detect_contradictions(dataset.mapping_rows)
    flagged = bool(findings)
    return {"flagged": flagged,
            "checked_algorithms": checked,
            "findings": findings,
            "reason": ("Gap/Strength Contradiction Detector flagged "
                       "%d contradiction(s) on this dataset's mapping "
                       "rows; the keyword-overlap checks still cannot "
                       "see them (see checked_algorithms)."
                       % len(findings)) if flagged else
                      "No contradiction found on this dataset's mapping "
                      "rows (detector ran; the keyword-overlap checks "
                      "still cannot see Gap/strength contradictions)."}


# --------------------------------------------------------------- extraction
def _pair(result, spec):
    """The single framework-pair report for an algorithm 2 benchmark."""
    pairs = result.get("pairs", [])
    wanted = spec.get("run_kwargs", {}).get("pair")
    if wanted:
        for pair in pairs:
            if "-".join(pair.get("frameworks", [])) == wanted:
                return pair
        raise DatasetError("algorithm 2 produced no %s pair report"
                           % wanted)
    if len(pairs) != 1:
        raise DatasetError("expected exactly one pair report, got %d"
                           % len(pairs))
    return pairs[0]


def _req_map(result, key, field):
    """{requirement id: field} over an algorithm result's requirement list."""
    out = {}
    for row in result.get(key, []):
        out[row["requirement"]] = row[field]
    return out


def _norm_claim_key(key):
    if isinstance(key, (tuple, list)):
        return "|".join(str(k) for k in key)
    return str(key)


EXTRACTORS = {
    "alg2_scope_jaccard_all":
        lambda r, d, s, spec: _pair(r, spec)["scope_jaccard_all_mappings"],
    "alg2_scope_jaccard_partial":
        lambda r, d, s, spec: _pair(r, spec)["scope_jaccard_partial_only"],
    "alg2_rdi_presence":
        lambda r, d, s, spec: _pair(r, spec)["rdi_presence"],
    "alg2_max_tfidf_cosine":
        lambda r, d, s, spec: _pair(r, spec)["terminology_tfidf_cosine"]["max"],
    "alg2_median_effective_date":
        lambda r, d, s, spec: dict(_pair(r, spec)["deadline"]
                                  ["median_effective_date"]),
    "alg2_median_delta_days":
        lambda r, d, s, spec: _pair(r, spec)["deadline"]["median_delta_days"],
    "alg1_degree_map":
        lambda r, d, s, spec: {e["requirement"]: e["degree"]
                               for e in r["degree"]["top_requirements"]},
    "alg1_sole_partial":
        lambda r, d, s, spec: sorted(
            e["requirement"] for e in
            r["sole_partial_requirements"]["requirements"]),
    "alg1_uncovered":
        lambda r, d, s, spec: sorted(r["uncovered_requirements"]
                                    ["requirements"]),
    "alg1_articulation_points":
        lambda r, d, s, spec: sorted(r["articulation_points"]["nodes"]),
    "alg1_bipartite_partial_edges":
        lambda r, d, s, spec: r["graph_scope"]["bipartite_partial_edges"],
    "alg3_relevance_verdicts":
        lambda r, d, s, spec: {row["requirement"]:
                               row["dimensions"]["relevance"]["verdict"]
                               for row in r["requirements"]},
    "alg3_relevance_overlaps":
        lambda r, d, s, spec: {row["requirement"]:
                               row["dimensions"]["relevance"]["overlap"]
                               for row in r["requirements"]},
    "alg5_mapping_labels":
        lambda r, d, s, spec: {m["mapping"]["requirement"]: m["label"]
                               for m in r["mappings"]},
    "alg5_evidence_labels":
        lambda r, d, s, spec: {m["mapping"]["requirement"]:
                               m["evidence_label"] for m in r["mappings"]},
    "alg4_confirmed_contains":
        lambda r, d, s, spec: sorted(
            n["node"] for n in r["confirmed_impacts"]["nodes"]),
    "alg4_confirmed_via_supersedes":
        lambda r, d, s, spec: {n["node"]: sorted(n["via_edge_types"])
                               for n in r["confirmed_impacts"]["nodes"]},
    "alg6_contradictory_date_notes":
        lambda r, d, s, spec: sorted(
            n["requirement"] for n in r["date_quality_notes"]
            if n.get("kind") == "contradictory_dates"),
    "alg6_confirmed_conflicts":
        lambda r, d, s, spec: r["counts_by_class"]
        ["confirmed_textual_conflict"],
    "alg6_potential_conflicts":
        lambda r, d, s, spec: r["counts_by_class"]
        ["potential_operational_conflict"],
    "alg7_points":
        lambda r, d, s, spec: _req_map(r, "requirements", "points"),
    "alg7_factors":
        lambda r, d, s, spec: _req_map(r, "requirements", "factors"),
    "alg8_controls_scored":
        lambda r, d, s, spec: r["controls_scored"],
    "alg9_source_status":
        lambda r, d, s, spec: {s2["source_id"]: s2["verification_status"]
                               for s2 in r["sources"]},
    "alg9_outdated_issues":
        lambda r, d, s, spec: sorted(
            i["source_id"] for i in r["issues"]["outdated_version"]),
    "alg10_plain_greedy_size":
        lambda r, d, s, spec: r["plain_greedy"]
        ["controls_to_full_coverage"],
    "alg10_brute_force_optimum":
        lambda r, d, s, spec: bench_metrics.brute_force_set_cover(
            bench_metrics.coverage_from_mapping_rows(d.mapping_rows))[0],
    "alg10_greedy_within_harmonic_bound":
        lambda r, d, s, spec: _harmonic_bound_ok(r, d),
    "claim_evidence_labels":
        lambda r, d, s, spec: {
            "%s|%s" % (row["requirement"], row["control"]): row["label"]
            for row in r["rows"] if row["label"] != "skipped"},
    "graph_validate_errors":
        lambda r, d, s, spec: list(r["errors"]),
    "graph_cycle_count":
        lambda r, d, s, spec: r["count"],
    "graph_cycle_members":
        lambda r, d, s, spec: sorted({n for c in r["cycles"] for n in c}),
    "graph_total_edges":
        lambda r, d, s, spec: len(d.graph["edges"]),
    "runtime_within_budget":
        lambda r, d, s, spec: s,
    "gap_contradiction_flagged":
        lambda r, d, s, spec: bool(r["flagged"]),
}


def _harmonic_bound_ok(result, dataset):
    """Greedy size vs exact optimum under the Chvatal harmonic bound."""
    coverage = bench_metrics.coverage_from_mapping_rows(dataset.mapping_rows)
    optimum, _ = bench_metrics.brute_force_set_cover(coverage)
    max_set = max((len(v) for v in coverage.values()), default=0)
    greedy = result["plain_greedy"]["controls_to_full_coverage"]
    passed, _ = bench_metrics.greedy_within_harmonic_bound(
        greedy, optimum, max_set)
    return passed


def _claim_labels_comparator(observed, expected):
    """dict_match with (requirement, control) tuple keys normalised to
    'requirement|control' strings on the expected side."""
    normed = {_norm_claim_key(k): v for k, v in (expected or {}).items()}
    return bench_metrics.dict_match(observed, normed)


COMPARATORS = {
    "alg2_scope_jaccard_all": bench_metrics.exact_match,
    "alg2_scope_jaccard_partial": bench_metrics.exact_match,
    "alg2_rdi_presence": bench_metrics.exact_match,
    "alg2_max_tfidf_cosine": bench_metrics.exact_match,
    "alg2_median_effective_date": bench_metrics.dict_match,
    "alg2_median_delta_days": bench_metrics.exact_match,
    "alg1_degree_map": bench_metrics.dict_match,
    "alg1_sole_partial": bench_metrics.list_match,
    "alg1_uncovered": bench_metrics.list_match,
    "alg1_articulation_points": bench_metrics.list_match,
    "alg1_bipartite_partial_edges": bench_metrics.exact_match,
    "alg3_relevance_verdicts": bench_metrics.dict_match,
    "alg3_relevance_overlaps": bench_metrics.dict_match,
    "alg5_mapping_labels": bench_metrics.dict_match,
    "alg5_evidence_labels": bench_metrics.dict_match,
    "alg4_confirmed_contains": bench_metrics.subset_contains,
    "alg4_confirmed_via_supersedes": bench_metrics.dict_subset_match,
    "alg6_contradictory_date_notes": bench_metrics.list_match,
    "alg6_confirmed_conflicts": bench_metrics.exact_match,
    "alg6_potential_conflicts": bench_metrics.exact_match,
    "alg7_points": bench_metrics.dict_match,
    "alg7_factors": bench_metrics.dict_match,
    "alg8_controls_scored": bench_metrics.exact_match,
    "alg9_source_status": bench_metrics.dict_match,
    "alg9_outdated_issues": bench_metrics.list_match,
    "alg10_plain_greedy_size": bench_metrics.exact_match,
    "alg10_brute_force_optimum": bench_metrics.exact_match,
    "alg10_greedy_within_harmonic_bound": bench_metrics.exact_match,
    "claim_evidence_labels": _claim_labels_comparator,
    "graph_validate_errors": bench_metrics.list_match,
    "graph_cycle_count": bench_metrics.exact_match,
    "graph_cycle_members": bench_metrics.list_match,
    "graph_total_edges": bench_metrics.exact_match,
    "runtime_within_budget": bench_metrics.within_budget,
    "gap_contradiction_flagged": bench_metrics.exact_match,
}


# --------------------------------------------------------------- validation
def validate_dataset(dataset):
    """Loud validation of a dataset's benchmark contract.

    Raises DatasetError if the ground truth is missing/empty, a
    benchmark names an unknown algorithm, a metric has no extractor,
    or a benchmark's metric has no stated expected value. A dataset
    that fails validation can never produce a result — silent passes
    are impossible.
    """
    problems = []
    name = getattr(dataset, "name", None)
    if not name:
        problems.append("dataset has no name")
    ground_truth = getattr(dataset, "ground_truth", None)
    if not isinstance(ground_truth, dict) or not ground_truth:
        problems.append("dataset %r: ground_truth is missing or empty"
                        % (name,))
    for spec in getattr(dataset, "benchmarks", []) or []:
        alg = spec.get("algorithm")
        if alg not in ALGORITHM_IDS:
            problems.append("dataset %r: unknown algorithm %r"
                            % (name, alg))
        for metric in spec.get("metrics", []) or []:
            if metric not in EXTRACTORS:
                problems.append("dataset %r: unknown metric %r"
                                % (name, metric))
            elif isinstance(ground_truth, dict) \
                    and metric not in ground_truth:
                problems.append("dataset %r: metric %r has no expected "
                                "value in ground_truth" % (name, metric))
    if problems:
        raise DatasetError("; ".join(problems))


def _is_empty(dataset):
    return (not dataset.requirement_rows and not dataset.mapping_rows
            and not dataset.graph.get("nodes"))


# --------------------------------------------------------------- evaluation
def evaluate(dataset_name, algorithm_id=None):
    """Run every benchmark spec for ``dataset_name`` (optionally
    restricted to one algorithm) and return a structured result dict.

    Result statuses: PASS (every metric passed), FAIL (at least one
    metric failed), ERROR (the algorithm raised), INCONCLUSIVE (empty
    dataset — no signal — or a run that completed but has no
    ground-truth metric), NOT_APPLICABLE (no benchmark spec for the
    requested algorithm on this dataset).
    """
    try:
        dataset = datasets_mod.get_dataset(dataset_name)
    except KeyError:
        raise DatasetError("unknown dataset: %r (use --list)"
                           % (dataset_name,))
    validate_dataset(dataset)
    specs = [s for s in dataset.benchmarks
             if algorithm_id is None or s["algorithm"] == algorithm_id]
    if algorithm_id is not None and not specs:
        return {"dataset": dataset_name, "algorithm": algorithm_id,
                "algorithm_name": ALGORITHM_NAMES.get(algorithm_id,
                                                      algorithm_id),
                "status": "NOT_APPLICABLE",
                "reason": "no benchmark spec for algorithm %r on dataset "
                          "%r" % (algorithm_id, dataset_name),
                "metrics": [], "runtime_seconds": 0.0}
    if _is_empty(dataset):
        return {"dataset": dataset_name, "algorithm": algorithm_id,
                "algorithm_name": "all" if algorithm_id is None
                                  else ALGORITHM_NAMES.get(algorithm_id),
                "status": "INCONCLUSIVE",
                "reason": "empty dataset: no rows and no graph nodes, so "
                          "there is no signal; nothing may pass vacuously",
                "metrics": [], "runtime_seconds": 0.0}

    results = []
    pkg_root_ctx = None
    pkg_root = None
    if dataset.pkg_root_builder is not None:
        pkg_root_ctx = tempfile.TemporaryDirectory(prefix="benchmark-pkg-")
        pkg_root = Path(pkg_root_ctx.name)
        dataset.pkg_root_builder(pkg_root)
    try:
        for spec in specs:
            results.append(_evaluate_spec(dataset, spec, pkg_root))
    finally:
        if pkg_root_ctx is not None:
            pkg_root_ctx.cleanup()
    statuses = [r["status"] for r in results]
    if "ERROR" in statuses:
        status = "ERROR"
    elif "FAIL" in statuses:
        status = "FAIL"
    elif "INCONCLUSIVE" in statuses and "PASS" not in statuses:
        status = "INCONCLUSIVE"
    else:
        status = "PASS"
    return {"dataset": dataset_name,
            "algorithm": algorithm_id,
            "status": status,
            "benchmarks": results,
            "runtime_seconds": round(
                sum(r["runtime_seconds"] for r in results), 3)}


def _evaluate_spec(dataset, spec, pkg_root):
    """Run one benchmark spec and compare every metric."""
    alg_id = spec["algorithm"]
    if alg_id == "9" and dataset.pkg_root_builder is None:
        raise DatasetError(
            "algorithm 9 needs a synthetic package root (dataset %r has "
            "no pkg_root_builder); refusing to run it against the real "
            "package data" % (dataset.name,))
    started = time.perf_counter()
    try:
        raw = _run_algorithm(alg_id, dataset, spec.get("run_kwargs", {}),
                             pkg_root)
    except Exception as exc:  # noqa: BLE001 - recorded, not hidden
        runtime = round(time.perf_counter() - started, 3)
        return {"dataset": dataset.name, "algorithm": alg_id,
                "algorithm_name": ALGORITHM_NAMES[alg_id],
                "status": "ERROR",
                # The error string only — no traceback in the structured
                # result (L-9, Pass 6 security review: tracebacks leak
                # local paths into output files).
                "error": "%s: %s" % (type(exc).__name__, exc),
                "metrics": [], "runtime_seconds": runtime}
    runtime = round(time.perf_counter() - started, 3)
    metric_results = []
    for metric_name in spec.get("metrics", []):
        truth = dataset.ground_truth[metric_name]
        try:
            observed = EXTRACTORS[metric_name](raw, dataset, runtime, spec)
        except Exception as exc:  # noqa: BLE001 - recorded, not hidden
            metric_results.append({
                "metric": metric_name, "passed": False,
                "expected": truth["expected"], "observed": None,
                "detail": "extraction failed: %s: %s"
                          % (type(exc).__name__, exc),
                "derivation": truth.get("derivation", ""),
                "limits": truth.get("limits", "")})
            continue
        passed, detail = COMPARATORS[metric_name](observed,
                                                  truth["expected"])
        metric_results.append({
            "metric": metric_name, "passed": bool(passed),
            "expected": truth["expected"], "observed": observed,
            "detail": detail, "derivation": truth.get("derivation", ""),
            "limits": truth.get("limits", "")})
    if not metric_results:
        status = "INCONCLUSIVE"
    elif all(m["passed"] for m in metric_results):
        status = "PASS"
    else:
        status = "FAIL"
    return {"dataset": dataset.name, "algorithm": alg_id,
            "algorithm_name": ALGORITHM_NAMES[alg_id],
            "status": status, "metrics": metric_results,
            "runtime_seconds": runtime}


def evaluate_all():
    """Run every benchmark spec of every dataset."""
    out = []
    for name in datasets_mod.list_datasets():
        out.append(evaluate(name))
    return out


# ---------------------------------------------------------------------- CLI
def _jsonable(value):
    """Recursively convert a result structure to JSON-safe values.

    Tuple dict keys (used by the claim-evidence ground truth, keyed by
    (requirement, control)) become "requirement|control" strings; any
    other non-JSON value falls back to str().
    """
    if isinstance(value, dict):
        out = {}
        for key, item in value.items():
            if isinstance(key, (tuple, list)):
                key = "|".join(str(k) for k in key)
            out[str(key)] = _jsonable(item)
        return out
    if isinstance(value, (list, tuple)):
        return [_jsonable(item) for item in value]
    if isinstance(value, (str, int, float, bool)) or value is None:
        return value
    return str(value)


def _print_result(result, indent=0):
    pad = " " * indent
    if "benchmarks" in result:
        print("%s[%s] dataset=%s status=%s (%.3fs)"
              % (pad, result.get("algorithm") or "all",
                 result["dataset"], result["status"],
                 result["runtime_seconds"]))
        for bench in result["benchmarks"]:
            _print_result(bench, indent + 2)
        return
    print("%s%s (%s): %s (%.3fs)"
          % (pad, result["algorithm"], result["algorithm_name"],
             result["status"], result["runtime_seconds"]))
    if result["status"] == "ERROR":
        print("%s  error: %s" % (pad, result.get("error")))
    elif result["status"] in ("NOT_APPLICABLE", "INCONCLUSIVE"):
        print("%s  %s" % (pad, result.get("reason", "")))
    for metric in result.get("metrics", []):
        mark = "PASS" if metric["passed"] else "FAIL"
        print("%s  [%s] %s: %s"
              % (pad, mark, metric["metric"], metric["detail"]))
        if not metric["passed"]:
            print("%s        expected: %r"
                  % (pad, metric["expected"]))
            print("%s        observed: %r"
                  % (pad, metric["observed"]))


def main(argv=None):
    ap = argparse.ArgumentParser(
        description="Run Pass 6 benchmark datasets over the algorithms.")
    ap.add_argument("--list", action="store_true",
                    help="list datasets and algorithms and exit")
    ap.add_argument("--dataset", default=None,
                    help="dataset name (see --list)")
    ap.add_argument("--algorithm", default=None,
                    help="algorithm id 1-10, claim-evidence, "
                         "graph-validate, graph-cycles, gap-contradiction")
    ap.add_argument("--all", action="store_true",
                    help="run every dataset x applicable algorithm")
    ap.add_argument("--json", metavar="PATH", default=None,
                    help="write the full structured results JSON to PATH")
    args = ap.parse_args(argv)

    if args.list:
        print("Datasets:")
        for name in datasets_mod.list_datasets():
            ds = datasets_mod.get_dataset(name)
            print("  %s (scenario %s): %s"
                  % (name, ds.scenario, ds.description))
        print("Algorithms:")
        for alg_id in ALGORITHM_IDS:
            print("  %s: %s" % (alg_id, ALGORITHM_NAMES[alg_id]))
        return 0

    if args.all:
        results = evaluate_all()
    elif args.dataset:
        results = [evaluate(args.dataset, args.algorithm)]
    else:
        ap.error("give --dataset, --all, or --list")
        return 2

    for result in results:
        _print_result(result)
    n_pass = n_fail = n_err = n_inc = 0
    for result in results:
        for bench in result.get("benchmarks", [result]):
            if bench["status"] == "PASS":
                n_pass += 1
            elif bench["status"] == "FAIL":
                n_fail += 1
            elif bench["status"] == "ERROR":
                n_err += 1
            else:
                n_inc += 1
    print("\nBenchmarks: %d PASS, %d FAIL, %d ERROR, %d INCONCLUSIVE / "
          "NOT_APPLICABLE" % (n_pass, n_fail, n_err, n_inc))
    if args.json:
        Path(args.json).write_text(
            json.dumps(_jsonable(results), indent=2), encoding="utf-8")
        print("wrote %s" % args.json)
    return 1 if (n_fail or n_err) else 0


if __name__ == "__main__":
    sys.exit(main())
