"""Tests for the Pass 7.1 PQC schemas: the graph fragment, the
benchmark datasets, the monitoring watchlist, and the validation
script's own checks.

Stdlib unittest only, no network. These tests assert structure, not
content: the fragment's facts are verified by the research that
produced them (see pqc/graph/GRAPH_INTEGRATION.md), and these tests
make sure the files carrying them are well-formed, complete, and
internally consistent — so a malformed edit fails here instead of
silently reaching the merge or the validator.

Run from the repository root:

    python3 -m unittest discover -s tests -v
"""

import csv
import json
import sys
import unittest
from pathlib import Path

PKG = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(PKG))

PQC = PKG / "pqc"


def _load_json(rel):
    return json.loads((PKG / rel).read_text(encoding="utf-8"))


def _load_csv(rel):
    with open(PKG / rel, newline="", encoding="utf-8") as fh:
        reader = csv.DictReader(fh)
        return reader.fieldnames, list(reader)


class TestFragmentSchema(unittest.TestCase):
    def test_fragment_counts(self):
        nodes = _load_json("pqc/graph/pqc_nodes.json")["nodes"]
        edges = _load_json("pqc/graph/pqc_edges.json")["edges"]
        self.assertEqual(len(nodes), 24)
        self.assertEqual(len(edges), 45)

    def test_fragment_node_types(self):
        nodes = _load_json("pqc/graph/pqc_nodes.json")["nodes"]
        types = {n["type"] for n in nodes}
        self.assertEqual(types, {"pqc_algorithm", "pqc_standard",
                                 "pqc_category"})
        counts = {t: sum(1 for n in nodes if n["type"] == t)
                  for t in types}
        self.assertEqual(counts, {"pqc_algorithm": 14, "pqc_standard": 8,
                                  "pqc_category": 2})

    def test_fragment_nodes_carry_provenance(self):
        nodes = _load_json("pqc/graph/pqc_nodes.json")["nodes"]
        for node in nodes:
            prov = node.get("provenance", {})
            self.assertIn("source_file", prov, node["id"])
            self.assertIn("ref", prov, node["id"])
            self.assertTrue(prov["ref"], node["id"])

    def test_fragment_algorithms_have_status_and_function(self):
        nodes = _load_json("pqc/graph/pqc_nodes.json")["nodes"]
        for node in nodes:
            if node["type"] != "pqc_algorithm":
                continue
            self.assertIn(node["status"],
                          ("final", "draft", "selected",
                           "quantum-vulnerable"), node["id"])
            self.assertIsInstance(node["quantum_resistant"], bool)
            self.assertIn(node["function"],
                          ("key-establishment", "digital-signature"),
                          node["id"])

    def test_fragment_classical_algorithms_carry_ir8547_dates(self):
        nodes = _load_json("pqc/graph/pqc_nodes.json")["nodes"]
        for node in nodes:
            if node["type"] == "pqc_algorithm" \
                    and node["quantum_resistant"] is False:
                self.assertEqual(node["deprecated_after"], "2030",
                                 node["id"])
                self.assertEqual(node["disallowed_after"], "2035",
                                 node["id"])

    def test_fragment_edges_use_only_proposed_types(self):
        edges = _load_json("pqc/graph/pqc_edges.json")["edges"]
        allowed = {"STANDARDIZES", "APPROVES", "EXCLUDES", "REPLACES",
                   "BACKUP_FOR", "IN_CATEGORY", "DEPRECATES", "SELECTS"}
        self.assertTrue(all(e["type"] in allowed for e in edges))
        # No proposed edge type may collide with a schema-v2 type.
        from graph import schema
        self.assertFalse(allowed & set(schema.EDGE_TYPES))

    def test_fragment_edge_endpoints_exist(self):
        nodes = _load_json("pqc/graph/pqc_nodes.json")["nodes"]
        edges = _load_json("pqc/graph/pqc_edges.json")["edges"]
        ids = {n["id"] for n in nodes}
        for edge in edges:
            self.assertIn(edge["source"], ids, edge["id"])
            self.assertIn(edge["target"], ids, edge["id"])
            self.assertTrue(edge.get("evidence"), edge["id"])

    def test_fragment_ids_do_not_collide_with_base_graph(self):
        nodes = _load_json("pqc/graph/pqc_nodes.json")["nodes"]
        edges = _load_json("pqc/graph/pqc_edges.json")["edges"]
        base = _load_json("graph/graph.json")
        base_node_ids = {n["id"] for n in base["nodes"]}
        base_edge_ids = {e["id"] for e in base["edges"]}
        self.assertFalse({n["id"] for n in nodes} & base_node_ids)
        self.assertFalse({e["id"] for e in edges} & base_edge_ids)

    def test_cnsa_exclusion_is_present(self):
        # The SLH-DSA / CNSA 2.0 divergence is the fragment's sharpest
        # fact: a NIST-final algorithm that NSS may not use. It must
        # survive any edit.
        edges = _load_json("pqc/graph/pqc_edges.json")["edges"]
        excludes = [e for e in edges if e["type"] == "EXCLUDES"]
        self.assertEqual(len(excludes), 1)
        self.assertEqual(excludes[0]["source"], "pqc-std-cnsa-2-0")
        self.assertEqual(excludes[0]["target"], "ALG-PQ-03")


class TestBenchmarkDatasetSchema(unittest.TestCase):
    def test_datasets_are_labelled_synthetic(self):
        for name in ("bench_pqc_a", "bench_pqc_b", "bench_pqc_g"):
            doc = _load_json(f"pqc/benchmarks/datasets/{name}.json")
            self.assertTrue(doc["synthetic"], name)
            self.assertIn("ground_truth", doc, name)
            self.assertIn("derivation", doc["ground_truth"], name)
            self.assertIn("limits", doc["ground_truth"], name)
            self.assertIn("SYNTHETIC", doc["description"], name)

    def test_datasets_ground_truth_is_not_empty(self):
        for name in ("bench_pqc_a", "bench_pqc_b", "bench_pqc_g"):
            doc = _load_json(f"pqc/benchmarks/datasets/{name}.json")
            self.assertTrue(doc["ground_truth"], name)


class TestWatchlistSchema(unittest.TestCase):
    EXPECTED_HEADERS = ["source_id", "source_name", "source_url",
                        "check_cadence", "last_checked", "change_trigger",
                        "review_workflow", "owner_role"]

    def test_watchlist_headers_and_rows(self):
        headers, rows = _load_csv("pqc/monitoring/watchlist.csv")
        self.assertEqual(headers, self.EXPECTED_HEADERS)
        self.assertEqual(len(rows), 16)
        self.assertEqual(len({r["source_id"] for r in rows}), 16)

    def test_watchlist_covers_the_directive_categories(self):
        _headers, rows = _load_csv("pqc/monitoring/watchlist.csv")
        names = " ".join(r["source_name"] for r in rows).lower()
        for keyword in ("fips", "ir 8547", "cnsa", "cisa",
                        "european commission", "enisa", "iso/iec",
                        "etsi", "ietf", "ncsc"):
            self.assertIn(keyword, names, keyword)

    def test_watchlist_urls_are_real_or_pending(self):
        import re
        url_re = re.compile(r"^https?://[^/\s]+(?:/\S*)?$")
        _headers, rows = _load_csv("pqc/monitoring/watchlist.csv")
        for row in rows:
            url = row["source_url"]
            self.assertTrue(url == "PENDING" or url_re.match(url),
                            row["source_id"])
        pending = [r["source_id"] for r in rows
                   if r["source_url"] == "PENDING"]
        self.assertEqual(len(pending), 1)


class TestValidationScript(unittest.TestCase):
    def test_validator_exits_zero_on_the_real_tree(self):
        import subprocess
        proc = subprocess.run(
            [sys.executable, "pqc/validation/validate_pqc.py"],
            cwd=str(PKG), capture_output=True, text=True, timeout=120)
        self.assertEqual(proc.returncode, 0, proc.stdout + proc.stderr)
        self.assertIn("ALL PQC VALIDATION CHECKS PASS", proc.stdout)


if __name__ == "__main__":
    unittest.main()
