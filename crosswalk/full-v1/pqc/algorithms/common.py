"""Shared loaders and helpers for the Pass 7.1 PQC algorithms (A, B, G).

Standard library only, no network, deterministic. Everything here
reads the package's own data: the PQC graph fragment
(``pqc/graph/pqc_nodes.json`` / ``pqc_edges.json``) and synthetic
benchmark datasets under ``pqc/benchmarks/datasets/``. Nothing here
fetches, and nothing here invents a fact: the fragment's contents are
the verified facts recorded in ``pqc/graph/GRAPH_INTEGRATION.md``.

Reference date for every date-relative verdict: the package's latest
verification date (2026-12-04), stated, not "today", so results are
reproducible on any run date (the same convention as
``algorithms/common.py``).
"""

import json
import re
from datetime import date
from pathlib import Path

# Package root is the parent of this ``pqc/`` directory.
PKG_ROOT = Path(__file__).resolve().parent.parent.parent
PQC_DIR = PKG_ROOT / "pqc"

REFERENCE_DATE = date(2026, 12, 4)

MAX_JSON_BYTES = 50 * 1024 * 1024


def load_fragment_nodes(pkg_root=None):
    """The PQC fragment's node list (as plain dicts)."""
    root = Path(pkg_root) if pkg_root else PKG_ROOT
    path = root / "pqc" / "graph" / "pqc_nodes.json"
    if path.stat().st_size > MAX_JSON_BYTES:
        raise ValueError(f"{path}: exceeds the JSON size cap")
    return json.loads(path.read_text(encoding="utf-8"))["nodes"]


def load_fragment_edges(pkg_root=None):
    """The PQC fragment's edge list (as plain dicts)."""
    root = Path(pkg_root) if pkg_root else PKG_ROOT
    path = root / "pqc" / "graph" / "pqc_edges.json"
    if path.stat().st_size > MAX_JSON_BYTES:
        raise ValueError(f"{path}: exceeds the JSON size cap")
    return json.loads(path.read_text(encoding="utf-8"))["edges"]


def load_fragment(pkg_root=None):
    """(nodes, edges) of the PQC fragment."""
    return load_fragment_nodes(pkg_root), load_fragment_edges(pkg_root)


def algorithm_nodes(nodes):
    """{algorithm id: node} for the fragment's pqc_algorithm nodes."""
    return {n["id"]: n for n in nodes if n.get("type") == "pqc_algorithm"}


def vulnerable_algorithms(nodes):
    """Ids of fragment algorithms with quantum_resistant == False."""
    return sorted(n["id"] for n in nodes
                  if n.get("type") == "pqc_algorithm"
                  and n.get("quantum_resistant") is False)


def replacement_map(edges):
    """{classical algorithm id: [replacement algorithm ids]} from
    REPLACES edges (source replaces target). Sorted, deterministic."""
    out = {}
    for e in edges:
        if e.get("type") == "REPLACES":
            out.setdefault(e["target"], []).append(e["source"])
    return {k: sorted(v) for k, v in sorted(out.items())}


def standardizing_map(edges):
    """{algorithm id: [standard ids]} from STANDARDIZES edges."""
    out = {}
    for e in edges:
        if e.get("type") == "STANDARDIZES":
            out.setdefault(e["target"], []).append(e["source"])
    return {k: sorted(v) for k, v in sorted(out.items())}


def parse_date(text):
    """Parse an ISO date (or YYYY-MM month) or return None; never raises."""
    if not text or not str(text).strip():
        return None
    text = str(text).strip()
    try:
        if len(text) == 7:  # YYYY-MM (month precision, e.g. CNSA 2.0 v2.2)
            return date(int(text[:4]), int(text[5:7]), 1)
        return date.fromisoformat(text)
    except ValueError:
        return None


def load_json_capped(path, what="JSON file"):
    """Parse a JSON file, refusing anything over the JSON size cap.

    Shared by the PQC CLI entry points (``main()`` in the A/B/G
    modules), whose input files are operator-supplied customer
    inventories / catalogues: an uncapped ``json.load`` lets one
    oversized file exhaust memory (Phase 9, H-4). The bound is the
    package's JSON bound (50 MB, same as ``graph/export.py``).
    Raises ValueError on an oversized file.
    """
    path = Path(path)
    if path.stat().st_size > MAX_JSON_BYTES:
        raise ValueError(
            f"{path}: exceeds the {MAX_JSON_BYTES}-byte JSON size cap; "
            f"refusing to load it")
    return json.loads(path.read_text(encoding="utf-8"))


# P72-1 (Phase 9 security review): dataset names are a bare file name,
# never a path — the same rule as benchmarks/benchutil.py (D9, Pass 7).
# Anything outside this shape is refused before it is joined onto the
# datasets directory, and the resolved path must stay inside it.
_DATASET_NAME_RE = re.compile(r"^[A-Za-z0-9_.\-]+$")


def load_benchmark_dataset(name, pkg_root=None):
    """Load one synthetic PQC benchmark dataset by file stem."""
    if not isinstance(name, str) or not _DATASET_NAME_RE.match(name):
        raise ValueError(
            f"invalid dataset name {name!r}: expected a bare file name "
            "(letters, digits, '_', '.', '-')")
    root = Path(pkg_root) if pkg_root else PKG_ROOT
    datasets_dir = (root / "pqc" / "benchmarks" / "datasets").resolve()
    path = (datasets_dir / f"{name}.json").resolve()
    if path.parent != datasets_dir:
        raise ValueError(
            f"invalid dataset name {name!r}: resolves outside the "
            "datasets directory")
    if path.stat().st_size > MAX_JSON_BYTES:
        raise ValueError(f"{path}: exceeds the JSON size cap")
    return json.loads(path.read_text(encoding="utf-8"))
