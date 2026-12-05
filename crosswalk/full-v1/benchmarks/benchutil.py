"""Shared helpers for the Pass 7 (Algorithms D-F) benchmark tests.

Small, stdlib-only utilities the D/E/F benchmark tests share: loading
a ``benchmarks/datasets/bench_*.json`` file, and computing
precision/recall/F1 over known sets (wrapping
``benchmarks.metrics.precision_recall`` and adding the F1 the metrics
module does not define). Nothing here touches the harness
(``benchmarks/harness.py``) or the dataset registry
(``benchmarks/datasets.py``); the D/E/F datasets are standalone JSON
files precisely so the harness wiring stays the parent's integration
job.
"""

import json
import re
from fractions import Fraction
from pathlib import Path

from benchmarks import metrics

DATASETS_DIR = Path(__file__).resolve().parent / "datasets"

# D9 (Pass 7 security review): dataset names are a bare file name, never
# a path. Anything outside this shape is refused before it is joined
# onto DATASETS_DIR.
_DATASET_NAME_RE = re.compile(r"^[A-Za-z0-9_.\-]+$")

# P72-9 (Phase 9): benchmark datasets are small JSON files (8-32 KB
# shipped). Before this fix they were read with an uncapped
# ``json.load`` — the D6 class of gap. Same bound class as the
# monitoring local-JSON cap (5 MB).
MAX_DATASET_JSON_BYTES = 5 * 1024 * 1024


def load_bench_dataset(name):
    """Load ``benchmarks/datasets/<name>.json`` as a dict.

    ``name`` is the file name with or without the ``.json`` suffix.
    Raises FileNotFoundError for an unknown dataset — a loud failure,
    never a silently empty dataset. Raises ValueError for a name that
    is not a bare file name (D9: path traversal via ``..`` is refused)
    or that resolves outside the datasets directory.
    """
    if not isinstance(name, str) or not _DATASET_NAME_RE.match(name):
        raise ValueError(
            f"invalid dataset name {name!r}: expected a bare file name "
            "(letters, digits, '_', '.', '-')")
    filename = name if name.endswith(".json") else name + ".json"
    path = (DATASETS_DIR / filename).resolve()
    if path.parent != DATASETS_DIR.resolve():
        raise ValueError(
            f"invalid dataset name {name!r}: resolves outside the "
            "datasets directory")
    if path.stat().st_size > MAX_DATASET_JSON_BYTES:
        raise ValueError(
            f"{path}: exceeds the {MAX_DATASET_JSON_BYTES}-byte "
            "dataset JSON size cap; refusing to load it")
    with open(path, encoding="utf-8") as fh:
        return json.load(fh)


def f1_score(precision, recall):
    """F1 from precision and recall (Fractions or floats).

    Returns a Fraction when both inputs are Fractions, else a float.
    0.0 when precision + recall is 0 (both zero: nothing retrieved
    and nothing relevant retrieved — undefined as a ratio, reported
    as 0.0 rather than hidden).
    """
    if precision + recall == 0:
        return Fraction(0, 1) if isinstance(precision, Fraction) else 0.0
    return 2 * precision * recall / (precision + recall)


def classification_report(observed_set, expected_set):
    """Precision/recall/F1/FP/FN over known sets.

    Wraps :func:`benchmarks.metrics.precision_recall` and adds F1
    plus the explicit false-positive / false-negative id lists.
    ``observed_set`` is what the algorithm flagged; ``expected_set``
    is the known answer. Both are sets of ids, not samples.
    """
    passed, detail = metrics.precision_recall(observed_set, expected_set)
    obs = set(observed_set or [])
    exp = set(expected_set or [])
    true_pos = len(obs & exp)
    precision = Fraction(true_pos, len(obs)) if obs else Fraction(1, 1) \
        if not exp else Fraction(0, 1)
    recall = Fraction(true_pos, len(exp)) if exp else Fraction(1, 1)
    return {
        "passed": passed,
        "detail": detail,
        "precision": precision,
        "recall": recall,
        "f1": f1_score(precision, recall),
        "true_positives": true_pos,
        "false_positives": sorted(obs - exp),
        "false_negatives": sorted(exp - obs),
    }


def synthetic_graph(source_urls=()):
    """A minimal graph dict for synthetic benchmark runs.

    Carries only source nodes (for algorithm 3's traceability
    cross-check) plus empty edges. Requirement/control counts in
    ``counts_summary`` are 0 by construction — benchmark tests must
    not assert package counts from a synthetic graph.
    """
    nodes = [{"id": "src-syn-%d" % i, "type": "source",
              "label": url, "url": url,
              "provenance": {"source_file": "benchmarks/benchutil.py",
                             "ref": "synthetic benchmark graph"}}
             for i, url in enumerate(source_urls)]
    return {"nodes": nodes, "edges": [],
            "meta": {"graph_version": "synthetic"}}
