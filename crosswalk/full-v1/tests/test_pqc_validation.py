"""Tests for pqc/validation/validate_pqc.py.

Stdlib unittest only, no network. The positive case (exit 0 on the
real tree) is covered in tests/test_pqc_schemas.py; this file covers
the failure paths. Each negative case builds a minimal synthetic
package root in a temporary directory — a copy of the validator plus
just enough pqc/ files to exercise one rule — and runs the validator
as a subprocess, asserting a non-zero exit and a FAIL line naming
the broken rule. The real tree is never modified.

Run from the repository root:

    python3 -m unittest discover -s tests -v
"""

import json
import shutil
import subprocess
import sys
import tempfile
import unittest
from pathlib import Path

PKG = Path(__file__).resolve().parent.parent
VALIDATOR = PKG / "pqc" / "validation" / "validate_pqc.py"


def _fragment_nodes(nodes):
    return {"fragment": "pqc", "nodes": nodes}


def _fragment_edges(edges):
    return {"fragment": "pqc", "edges": edges}


def _node(nid, ntype="pqc_algorithm", **extra):
    node = {"id": nid, "type": ntype, "label": nid,
            "provenance": {"source_file": "pqc/graph/pqc_nodes.json",
                           "ref": "test"}}
    node.update(extra)
    return node


def _edge(eid, source, target, etype="REPLACES"):
    return {"id": eid, "source": source, "target": target, "type": etype,
            "provenance": {"source_file": "pqc/graph/pqc_edges.json",
                           "ref": "test"},
            "evidence": "test"}


def _good_nodes():
    return [
        _node("pqc-alg-a", function="key-establishment", status="final",
              quantum_resistant=True),
        _node("pqc-alg-b", function="key-establishment",
              status="quantum-vulnerable", quantum_resistant=False,
              deprecated_after="2030", disallowed_after="2035"),
        _node("pqc-std-s", "pqc_standard", title="t", publisher="NIST",
              status="final", status_date="2024-01-01"),
        _node("pqc-cat-c", "pqc_category", description="d"),
    ]


def _good_edges():
    return [_edge("pqce1", "pqc-alg-a", "pqc-alg-b"),
            _edge("pqce2", "pqc-alg-a", "pqc-cat-c",
                  etype="IN_CATEGORY")]


class _TempPkgTest(unittest.TestCase):
    """Build a minimal package root with the validator + chosen files."""

    def _build(self, nodes=None, edges=None, extra_files=None):
        tmp = tempfile.TemporaryDirectory()
        root = Path(tmp.name)
        (root / "graph").mkdir()
        (root / "pqc" / "graph").mkdir(parents=True)
        (root / "pqc" / "validation").mkdir(parents=True)
        (root / "pqc" / "monitoring").mkdir(parents=True)
        (root / "pqc" / "benchmarks" / "datasets").mkdir(parents=True)
        (root / "graph" / "graph.json").write_text(
            json.dumps({"meta": {}, "nodes": [], "edges": []}),
            encoding="utf-8")
        shutil.copy2(VALIDATOR, root / "pqc" / "validation"
                     / "validate_pqc.py")
        if nodes is not None:
            (root / "pqc" / "graph" / "pqc_nodes.json").write_text(
                json.dumps(_fragment_nodes(nodes)), encoding="utf-8")
        if edges is not None:
            (root / "pqc" / "graph" / "pqc_edges.json").write_text(
                json.dumps(_fragment_edges(edges)), encoding="utf-8")
        (root / "pqc" / "monitoring" / "watchlist.csv").write_text(
            "source_id,source_name,source_url,check_cadence,last_checked,"
            "change_trigger,review_workflow,owner_role\n"
            "s1,Test Source,https://example.org/test,30 days,2026-12-04,"
            "change,review-affected-mappings,PQC analyst\n",
            encoding="utf-8")
        for name, doc in {
                "bench_pqc_a": {"synthetic": True,
                                "ground_truth": {"derivation": "d",
                                                 "limits": "l"},
                                "assets": []},
                "bench_pqc_b": {"synthetic": True,
                                "ground_truth": {"derivation": "d",
                                                 "limits": "l"},
                                "assets": []},
                "bench_pqc_g": {"synthetic": True,
                                "ground_truth": {"derivation": "d",
                                                 "limits": "l"},
                                "catalogue": []},
                }.items():
            (root / "pqc" / "benchmarks" / "datasets" / f"{name}.json"
             ).write_text(json.dumps(doc), encoding="utf-8")
        for rel, text in (extra_files or {}).items():
            path = root / rel
            path.parent.mkdir(parents=True, exist_ok=True)
            path.write_text(text, encoding="utf-8")
        return tmp, root

    def _run(self, root):
        proc = subprocess.run(
            [sys.executable, "pqc/validation/validate_pqc.py"],
            cwd=str(root), capture_output=True, text=True, timeout=120)
        return proc


class TestValidatorPositive(_TempPkgTest):
    def test_minimal_good_tree_passes(self):
        tmp, root = self._build(nodes=_good_nodes(),
                                edges=_good_edges())
        try:
            proc = self._run(root)
            self.assertEqual(proc.returncode, 0,
                             proc.stdout + proc.stderr)
            self.assertIn("ALL PQC VALIDATION CHECKS PASS", proc.stdout)
        finally:
            tmp.cleanup()


class TestValidatorFailures(_TempPkgTest):
    def test_duplicate_fragment_node_id_fails(self):
        nodes = _good_nodes() + [_node("pqc-alg-a",
                                       function="key-establishment",
                                       status="final",
                                       quantum_resistant=True)]
        tmp, root = self._build(nodes=nodes, edges=_good_edges())
        try:
            proc = self._run(root)
            self.assertNotEqual(proc.returncode, 0)
            self.assertIn("FAIL fragment: node ids unique", proc.stdout)
        finally:
            tmp.cleanup()

    def test_dangling_fragment_edge_fails(self):
        edges = [_edge("pqce1", "pqc-alg-a", "pqc-alg-missing")]
        tmp, root = self._build(nodes=_good_nodes(), edges=edges)
        try:
            proc = self._run(root)
            self.assertNotEqual(proc.returncode, 0)
            self.assertIn("FAIL fragment: edges well-formed",
                          proc.stdout)
        finally:
            tmp.cleanup()

    def test_unsynthetic_benchmark_fails(self):
        tmp, root = self._build(nodes=_good_nodes(),
                                edges=_good_edges())
        try:
            bad = {"synthetic": False,
                   "ground_truth": {"derivation": "d", "limits": "l"}}
            (root / "pqc" / "benchmarks" / "datasets" / "bench_pqc_a.json"
             ).write_text(json.dumps(bad), encoding="utf-8")
            proc = self._run(root)
            self.assertNotEqual(proc.returncode, 0)
            self.assertIn("FAIL benchmark pqc/benchmarks/datasets/"
                          "bench_pqc_a.json", proc.stdout)
        finally:
            tmp.cleanup()

    def test_bad_watchlist_url_fails(self):
        tmp, root = self._build(nodes=_good_nodes(),
                                edges=_good_edges())
        try:
            (root / "pqc" / "monitoring" / "watchlist.csv").write_text(
                "source_id,source_name,source_url,check_cadence,"
                "last_checked,change_trigger,review_workflow,owner_role\n"
                "s1,Test Source,not-a-url,30 days,2026-12-04,change,"
                "review-affected-mappings,PQC analyst\n",
                encoding="utf-8")
            proc = self._run(root)
            self.assertNotEqual(proc.returncode, 0)
            self.assertIn("FAIL watchlist: source_url", proc.stdout)
        finally:
            tmp.cleanup()

    def test_broken_markdown_link_fails(self):
        tmp, root = self._build(
            nodes=_good_nodes(), edges=_good_edges(),
            extra_files={"pqc/notes.md": "See [the doc](missing.md).\n"})
        try:
            proc = self._run(root)
            self.assertNotEqual(proc.returncode, 0)
            self.assertIn("FAIL no pqc file references a missing file",
                          proc.stdout)
        finally:
            tmp.cleanup()

    def test_crosswalk_duplicate_mapping_id_fails(self):
        csv_text = ("mapping_id,pqc_category,source_url,"
                    "mapping_rationale\n"
                    "M1,PQC-C01,https://example.org/a,because\n"
                    "M1,PQC-C01,https://example.org/b,because\n")
        tmp, root = self._build(
            nodes=_good_nodes(), edges=_good_edges(),
            extra_files={"pqc/crosswalk/pqc-crosswalk.csv": csv_text})
        try:
            proc = self._run(root)
            self.assertNotEqual(proc.returncode, 0)
            self.assertIn("FAIL crosswalk pqc/crosswalk/pqc-crosswalk.csv:"
                          " mapping ids unique", proc.stdout)
        finally:
            tmp.cleanup()

    def test_crosswalk_empty_rationale_fails(self):
        csv_text = ("mapping_id,pqc_category,source_url,"
                    "mapping_rationale\n"
                    "M1,PQC-C01,https://example.org/a,\n")
        tmp, root = self._build(
            nodes=_good_nodes(), edges=_good_edges(),
            extra_files={"pqc/crosswalk/pqc-crosswalk.csv": csv_text})
        try:
            proc = self._run(root)
            self.assertNotEqual(proc.returncode, 0)
            self.assertIn("FAIL crosswalk pqc/crosswalk/pqc-crosswalk.csv:"
                          " source URL + rationale non-empty", proc.stdout)
        finally:
            tmp.cleanup()

    def test_crosswalk_unknown_category_fails(self):
        csv_text = ("mapping_id,pqc_category,source_url,"
                    "mapping_rationale\n"
                    "M1,PQC-C99,https://example.org/a,because\n")
        taxonomy = ("taxonomy_id,category_name\n"
                    "PQC-C01,Example category\n")
        tmp, root = self._build(
            nodes=_good_nodes(), edges=_good_edges(),
            extra_files={"pqc/crosswalk/pqc-crosswalk.csv": csv_text,
                         "pqc/control_taxonomy/control_taxonomy.csv":
                         taxonomy})
        try:
            proc = self._run(root)
            self.assertNotEqual(proc.returncode, 0)
            self.assertIn("FAIL crosswalk pqc/crosswalk/pqc-crosswalk.csv:"
                          " category ids exist in the taxonomy",
                          proc.stdout)
        finally:
            tmp.cleanup()


if __name__ == "__main__":
    unittest.main()
