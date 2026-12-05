"""Pass 6 benchmark system (Part 6).

Synthetic datasets with known answers, an evaluation harness, and
metrics with defensible ground truth — all over the package's
algorithms, without touching the real data.

    from benchmarks import DATASETS, list_datasets
    from benchmarks.harness import evaluate, evaluate_all

Run from the package root::

    python3 -m benchmarks.harness --list
    python3 -m benchmarks.harness --all --json /tmp/benchmarks.json

Everything here is SYNTHETIC. Synthetic scores do not transfer to
real-world validity; see ``benchmarks/README.md`` and the package-root
``BENCHMARKS.md``.
"""

from benchmarks.datasets import DATASETS, Dataset, get_dataset, list_datasets

__all__ = ["DATASETS", "Dataset", "get_dataset", "list_datasets"]
