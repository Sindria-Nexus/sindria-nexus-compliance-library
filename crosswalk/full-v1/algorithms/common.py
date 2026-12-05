"""Shared loading, text and graph helpers for the Pass 6 algorithms 1-5.

Standard library only, no network, deterministic. Everything here reads
the package's own data: the built knowledge graph (``graph/graph.json``)
and the eight data CSVs under the package root.

Important data note (found while building these algorithms, 4 Dec 2026):
the Pass 5 documents quote 367 mappings (308 Partial / 59 None), but the
Pass 6 package data actually holds **387 mappings (326 Partial / 61
None)** over the same 101 requirements, and the built graph
(``graph/graph.json``) carries those 387. The graph's own reconciliation
(``graph/schema.py`` EXPECTED) agrees with 387. All algorithms in this
package compute from the data as loaded and report the loaded counts; the
367 figure in the older prose is stale and is not used.
"""

import csv
import math
import re
import sys
from collections import Counter, defaultdict
from datetime import date
from pathlib import Path

# Package root is the parent of this ``algorithms/`` directory.
PKG_ROOT = Path(__file__).resolve().parent.parent

if str(PKG_ROOT) not in sys.path:
    sys.path.insert(0, str(PKG_ROOT))

# Reference date for every date-relative verdict in this package: the
# package's latest verification date (the graph build date, 2026-12-04).
# Stated, not "today", so results are reproducible on any run date.
REFERENCE_DATE = date(2026, 12, 4)

FRAMEWORKS = ("CA", "EU", "NIST", "CO")
FRAMEWORK_DIRS = {"CA": "california-preview", "EU": "eu-ai-act",
                  "NIST": "nist-ai-rmf", "CO": "colorado"}
# D5 (Pass 7 security review): CSV size cap, reusing the graph/build.py
# bound (L-5). The shipped mapping/requirement CSVs are ~100 KB each;
# 10 MB is a generous bound. Every algorithm CSV loader refuses files
# over this cap instead of reading unbounded input into memory.
MAX_CSV_BYTES = 10 * 1024 * 1024


def check_csv_size(path):
    """Raise ValueError if the CSV at *path* exceeds MAX_CSV_BYTES."""
    path = Path(path)
    if path.stat().st_size > MAX_CSV_BYTES:
        raise ValueError(
            f"{path}: exceeds the {MAX_CSV_BYTES}-byte CSV size cap; "
            "refusing to load it")
# Governing source class per framework, from REGULATORY_INTELLIGENCE.md §6.
DECAY_GOVERNING_CLASS = {"CA": "statute", "EU": "regulation",
                         "NIST": "standards documentation", "CO": "statute"}
DECAY_THRESHOLDS_DAYS = {
    "statute": 365, "regulation": 180, "court docket": 30,
    "guidance": 180, "standards documentation": 365,
    "secondary commentary": 90,
}
# Source Authority Score rank order (REGULATORY_INTELLIGENCE.md §7).
# Lower is stronger. Ranks 3-4 do not occur in this package's data.
SOURCE_AUTHORITY_RANK = {
    "Official text read": 1,
    "Official URL cited; direct read not confirmed": 2,
    "Government document": 3,
    "Court/docket record directly read": 4,
    "Secondary (law firm)": 5,
    "Mirror": 6,
}
# The only filled Reviewer in the package is the author himself
# (INDEPENDENT_AUDIT_REPORT.md §5 item 17): self-review, not independent
# verification. Any other filled reviewer name is treated as independent.
PACKAGE_AUTHOR = "Johnathan Payne"

MAPPING_EDGE_TYPES = ("SATISFIES_PART", "EVALUATED_NO_MAPPING")

STOPWORDS = frozenset("""
a an and are as at be by for from has have in is it its of on or that the
to was were will with without under over between into through after before
per via each all any no not nor this that these those which who whom whose
when where what how shall must may can could should would do does did done
being been also than then so such more most other others some such only
""".split())

_WORD_RE = re.compile(r"[a-z][a-z\-]{1,}")
_URL_RE = re.compile(r"^https?://[^/\s]+(?:/\S*)?$")


# ------------------------------------------------------------------ loading
def load_graph(pkg_root=None):
    """Load the built graph (``graph/graph.json``) as a plain dict."""
    from graph import load_graph as _load

    root = Path(pkg_root) if pkg_root else PKG_ROOT
    path = root / "graph" / "graph.json"
    if path.exists():
        return _load(path)
    from graph import build_graph

    return build_graph(root)


def load_mapping_rows(pkg_root=None):
    """All mapping CSV rows, each with a ``framework`` key added."""
    root = Path(pkg_root) if pkg_root else PKG_ROOT
    rows = []
    for fw in FRAMEWORKS:
        path = root / FRAMEWORK_DIRS[fw] / "data" / f"{fw.lower()}_mappings.csv"
        check_csv_size(path)
        with open(path, newline="", encoding="utf-8") as fh:
            for row in csv.DictReader(fh):
                row = dict(row)
                row["framework"] = fw
                rows.append(row)
    return rows


def load_requirement_rows(pkg_root=None):
    """All requirement CSV rows, each with a ``framework`` key added."""
    root = Path(pkg_root) if pkg_root else PKG_ROOT
    rows = []
    for fw in FRAMEWORKS:
        path = root / FRAMEWORK_DIRS[fw] / "data" / f"{fw.lower()}_requirements.csv"
        check_csv_size(path)
        with open(path, newline="", encoding="utf-8") as fh:
            for row in csv.DictReader(fh):
                row = dict(row)
                row["framework"] = fw
                rows.append(row)
    return rows


def node_index(graph):
    """{node_id: node dict} for a graph dict."""
    return {n["id"]: n for n in graph.get("nodes", [])}


def edges_by_type(graph, edge_types=None):
    """Edges of the graph, optionally restricted to the given types."""
    if edge_types is None:
        return list(graph.get("edges", []))
    wanted = set(edge_types)
    return [e for e in graph.get("edges", []) if e["type"] in wanted]


def mapping_edges(graph, strengths=None):
    """Mapping edges (SATISFIES_PART / EVALUATED_NO_MAPPING).

    ``strengths`` optionally restricts to ("Partial",) or ("None",).
    Edge ``source`` is the ``iso-<Control_ID>`` node, ``target`` the
    requirement id.
    """
    out = []
    for e in edges_by_type(graph, MAPPING_EDGE_TYPES):
        if strengths is not None and e.get("match_strength") not in strengths:
            continue
        out.append(e)
    return out


def build_bipartite(graph, strengths=("Partial",)):
    """Requirement <-> ISO-item adjacency from mapping edges.

    Returns ``(req_to_controls, control_to_reqs)`` as dicts of sorted
    sets. ``strengths=("Partial",)`` is the dependency reading: a None
    row is an evaluated non-mapping, not a dependency, so it is excluded
    by default; pass ``strengths=None`` for all-strengths adjacency.
    """
    req_to_controls = defaultdict(set)
    control_to_reqs = defaultdict(set)
    for e in mapping_edges(graph, strengths=strengths):
        req, ctrl = e["target"], e["source"]
        req_to_controls[req].add(ctrl)
        control_to_reqs[ctrl].add(req)
    return dict(req_to_controls), dict(control_to_reqs)


def requirement_ids(graph):
    """Sorted requirement node ids present in the graph."""
    return sorted(n["id"] for n in graph.get("nodes", [])
                  if n.get("type") == "requirement")


def require_node(graph, node_id):
    """Return the node dict for ``node_id`` or raise ValueError."""
    node = node_index(graph).get(node_id)
    if node is None:
        raise ValueError(f"unknown node: {node_id!r}")
    return node


def is_valid_url(text):
    """Syntactic check only: http(s) URL with a host. NOT a liveness check."""
    return bool(text) and bool(_URL_RE.match(text.strip()))


# --------------------------------------------------------------------- text
def tokenize(text):
    """Lower-cased word tokens (length >= 2, hyphens kept), stopwords out."""
    if not text:
        return []
    return [t for t in _WORD_RE.findall(text.lower())
            if t not in STOPWORDS and len(t) >= 2]


def token_set(text):
    return set(tokenize(text))


def tfidf_vectors(docs):
    """TF-IDF vectors (dicts term -> weight) for a list of texts.

    Classic tf * idf with SMOOTHED idf, log(1 + N/df): the unsmoothed
    log(N/df) zeroes every term that appears in all documents, which
    makes two identical short texts score cosine 0.0 — plainly wrong
    for a similarity signal. Smoothing keeps shared vocabulary
    informative while still down-weighting ubiquitous terms. Vectors
    are L2-normalised. Deterministic.
    """
    token_lists = [tokenize(d) for d in docs]
    n = len(docs)
    df = Counter()
    for toks in token_lists:
        for t in set(toks):
            df[t] += 1
    vectors = []
    for toks in token_lists:
        tf = Counter(toks)
        vec = {}
        for term, count in tf.items():
            vec[term] = count * math.log(1 + n / df[term]) if df[term] else 0.0
        norm = math.sqrt(sum(v * v for v in vec.values()))
        if norm > 0:
            vec = {t: v / norm for t, v in vec.items()}
        vectors.append(vec)
    return vectors


def cosine(vec_a, vec_b):
    """Cosine similarity of two sparse (dict) vectors; 0.0 if either is empty."""
    if not vec_a or not vec_b:
        return 0.0
    if len(vec_a) > len(vec_b):
        vec_a, vec_b = vec_b, vec_a
    return sum(w * vec_b.get(t, 0.0) for t, w in vec_a.items())


def shared_terms(vec_a, vec_b, top_n=8):
    """Highest-weight terms present in both vectors, for quoting the basis."""
    shared = [(t, vec_a[t] + vec_b[t]) for t in vec_a if t in vec_b]
    shared.sort(key=lambda kv: (-kv[1], kv[0]))
    return [t for t, _ in shared[:top_n]]


def parse_date(text):
    """Parse an ISO date or return None (never raises on bad input)."""
    if not text or not str(text).strip():
        return None
    try:
        return date.fromisoformat(str(text).strip())
    except ValueError:
        return None


def counts_summary(graph):
    """Loaded-data counts, reported by every algorithm run for auditability."""
    reqs = [n for n in graph.get("nodes", []) if n.get("type") == "requirement"]
    partial = mapping_edges(graph, strengths=("Partial",))
    none = mapping_edges(graph, strengths=("None",))
    return {
        "requirements": len(reqs),
        "mappings": len(partial) + len(none),
        "partial_mappings": len(partial),
        "none_mappings": len(none),
        "iso_items": len([n for n in graph.get("nodes", [])
                          if n.get("type") == "iso_item"]),
        "graph_version": graph.get("meta", {}).get("graph_version"),
    }
