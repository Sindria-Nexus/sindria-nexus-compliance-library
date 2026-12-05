"""Tests for the PQC graph merge (pqc/graph/merge_pqc_graph.py).

Stdlib unittest only, no network. The merge reads the base graph and
the PQC fragment and writes a combined graph to a NEW file. These
tests prove, against temporary copies so the real files are never
touched:

* the combined counts are base + fragment (1,588 + 24 nodes,
  2,841 + 45 edges);
* every base node and edge is preserved attribute-for-attribute;
* the merge is deterministic (two runs, byte-identical output);
* the merge refuses to write over the base graph;
* a fragment with a colliding id, a dangling edge, or an unknown
  edge type fails loudly instead of merging.

Run from the repository root:

    python3 -m unittest discover -s tests -v
"""

import importlib.util
import json
import sys
import tempfile
import unittest
from pathlib import Path

PKG = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(PKG))

MERGE_PATH = PKG / "pqc" / "graph" / "merge_pqc_graph.py"


def _load_merge():
    spec = importlib.util.spec_from_file_location(
        "pqc_merge_under_test", MERGE_PATH)
    module = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(module)
    return module


class TestMerge(unittest.TestCase):
    def test_combined_counts_and_preservation(self):
        merge = _load_merge()
        with tempfile.TemporaryDirectory() as tmp:
            out = Path(tmp) / "combined.json"
            combined, counts, base_counts = merge.merge(out_path=out)
            self.assertEqual(base_counts, {"nodes": 1588, "edges": 2841})
            self.assertEqual(counts, {"nodes": 1612, "edges": 2886})
            self.assertTrue(out.exists())
            base = json.loads((PKG / "graph" / "graph.json")
                              .read_text(encoding="utf-8"))
            by_id = {n["id"]: n for n in combined["nodes"]}
            for node in base["nodes"]:
                self.assertEqual(by_id[node["id"]], node, node["id"])
            by_edge = {e["id"]: e for e in combined["edges"]}
            for edge in base["edges"]:
                self.assertEqual(by_edge[edge["id"]], edge, edge["id"])
            self.assertEqual(combined["meta"]["pqc_fragment"]
                             ["nodes_added"], 24)
            self.assertEqual(combined["meta"]["pqc_fragment"]
                             ["edges_added"], 45)
            self.assertIn("NOT schema v2",
                          combined["meta"]["pqc_fragment"]["schema_note"])

    def test_merge_is_deterministic(self):
        merge = _load_merge()
        with tempfile.TemporaryDirectory() as tmp:
            out1 = Path(tmp) / "c1.json"
            out2 = Path(tmp) / "c2.json"
            merge.merge(out_path=out1)
            merge.merge(out_path=out2)
            self.assertEqual(out1.read_bytes(), out2.read_bytes())

    def test_merge_refuses_to_overwrite_base_graph(self):
        merge = _load_merge()
        with self.assertRaises(merge.MergeError):
            merge.merge(out_path=PKG / "graph" / "graph.json")

    def test_shipped_combined_graph_matches_a_fresh_merge(self):
        merge = _load_merge()
        shipped = json.loads(
            (PKG / "pqc" / "graph" / "combined_graph.json")
            .read_text(encoding="utf-8"))
        with tempfile.TemporaryDirectory() as tmp:
            out = Path(tmp) / "fresh.json"
            fresh, _counts, _base = merge.merge(out_path=out)
            self.assertEqual(shipped, fresh)


class TestMergeFailures(unittest.TestCase):
    """Failure paths, exercised against synthetic fragments in a
    temporary package root so the real fragment is never modified."""

    def _temp_pkg_with_fragment(self, nodes, edges):
        tmp = tempfile.TemporaryDirectory()
        root = Path(tmp.name)
        (root / "graph").mkdir()
        (root / "pqc" / "graph").mkdir(parents=True)
        (root / "graph" / "graph.json").write_text(
            json.dumps({"meta": {}, "nodes": [], "edges": []}),
            encoding="utf-8")
        (root / "pqc" / "graph" / "pqc_nodes.json").write_text(
            json.dumps({"nodes": nodes}), encoding="utf-8")
        (root / "pqc" / "graph" / "pqc_edges.json").write_text(
            json.dumps({"edges": edges}), encoding="utf-8")
        return tmp, root

    def _node(self, nid, ntype="pqc_algorithm"):
        return {"id": nid, "type": ntype, "label": nid,
                "provenance": {"source_file": "x", "ref": "y"}}

    def _edge(self, eid, source, target, etype="REPLACES"):
        return {"id": eid, "source": source, "target": target,
                "type": etype,
                "provenance": {"source_file": "x", "ref": "y"},
                "evidence": "test"}

    def test_duplicate_fragment_node_id_fails(self):
        merge = _load_merge()
        tmp, root = self._temp_pkg_with_fragment(
            [self._node("pqc-alg-a"), self._node("pqc-alg-a")],
            [self._edge("pqce1", "pqc-alg-a", "pqc-alg-a")])
        try:
            merge.FRAGMENT_NODES = root / "pqc" / "graph" / "pqc_nodes.json"
            merge.FRAGMENT_EDGES = root / "pqc" / "graph" / "pqc_edges.json"
            with self.assertRaises(merge.MergeError):
                merge.load_fragment()
        finally:
            tmp.cleanup()

    def test_dangling_edge_fails(self):
        merge = _load_merge()
        tmp, root = self._temp_pkg_with_fragment(
            [self._node("pqc-alg-a")],
            [self._edge("pqce1", "pqc-alg-a", "pqc-alg-missing")])
        try:
            merge.FRAGMENT_NODES = root / "pqc" / "graph" / "pqc_nodes.json"
            merge.FRAGMENT_EDGES = root / "pqc" / "graph" / "pqc_edges.json"
            with self.assertRaises(merge.MergeError):
                merge.load_fragment()
        finally:
            tmp.cleanup()

    def test_unknown_edge_type_fails(self):
        merge = _load_merge()
        tmp, root = self._temp_pkg_with_fragment(
            [self._node("pqc-alg-a")],
            [self._edge("pqce1", "pqc-alg-a", "pqc-alg-a",
                        etype="INVENTED_TYPE")])
        try:
            merge.FRAGMENT_NODES = root / "pqc" / "graph" / "pqc_nodes.json"
            merge.FRAGMENT_EDGES = root / "pqc" / "graph" / "pqc_edges.json"
            with self.assertRaises(merge.MergeError):
                merge.load_fragment()
        finally:
            tmp.cleanup()


if __name__ == "__main__":
    unittest.main()
