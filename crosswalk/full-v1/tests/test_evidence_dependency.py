"""Tests for Phase 7a Algorithm 7B — Evidence Dependency Intelligence.

Stdlib unittest only, no network. Benchmark dataset lives in
``benchmarks/datasets/bench_7B_evidence_dependency.json`` (a
hand-built 13-node graph with hand-derived ground truth,
methodology in the file's header). Real-data tests assert the
package graph numbers for the EUR-Lex consolidated EU AI Act
source. Run from the package root::

    python3 -m unittest tests.test_evidence_dependency -v

Every test must pass; exit code is part of the result.
"""

import json
import unittest
from pathlib import Path

from algorithms import alg4_blast_radius
from algorithms import evidence_dependency as ed

PKG_ROOT = Path(__file__).resolve().parent.parent
DATASETS = PKG_ROOT / "benchmarks" / "datasets"

EUR_LEX = "source-6602bc7c5c12"


def _load(name):
    with open(DATASETS / name, encoding="utf-8") as fh:
        return json.load(fh)


# ================================================================ units
class TestDependencyIndex(unittest.TestCase):
    def test_depends_on_rules_reverse_some_edges(self):
        # SUPPORTS, SATISFIES_PART and HAS_FINDING are reversed: the
        # requirement depends on the version / the control, and the
        # finding depends on the assessment — not the other way round.
        graph = {
            "nodes": [
                {"id": "s1", "type": "source"},
                {"id": "sv", "type": "source_version"},
                {"id": "r1", "type": "requirement"},
                {"id": "iso", "type": "iso_item"},
                {"id": "asm", "type": "assessment"},
                {"id": "f", "type": "finding"},
            ],
            "edges": [
                {"source": "sv", "target": "s1", "type": "DERIVED_FROM"},
                {"source": "sv", "target": "r1", "type": "SUPPORTS"},
                {"source": "r1", "target": "s1", "type": "DEPENDS_ON"},
                {"source": "iso", "target": "r1", "type": "SATISFIES_PART"},
                {"source": "asm", "target": "r1", "type": "ASSESSMENT_OF"},
                {"source": "asm", "target": "f", "type": "HAS_FINDING"},
            ],
        }
        depends_on, depended_by = ed.build_dependency_index(graph)
        self.assertEqual(depends_on["r1"], {"s1": "DEPENDS_ON",
                                            "sv": "SUPPORTS",
                                            "iso": "SATISFIES_PART"})
        self.assertEqual(depends_on["asm"], {"r1": "ASSESSMENT_OF"})
        self.assertEqual(depends_on["f"], {"asm": "HAS_FINDING"})
        self.assertEqual(sorted(depended_by["s1"]), ["r1", "sv"])

    def test_unknown_node_fails_loudly(self):
        graph = {"nodes": [{"id": "s1", "type": "source"}], "edges": []}
        with self.assertRaises(ValueError):
            ed.upstream_chain(graph, "no-such-node")
        with self.assertRaises(ValueError):
            ed.downstream_impact(graph, "no-such-node")


class TestReassessmentClasses(unittest.TestCase):
    def _graph(self):
        return {
            "nodes": [
                {"id": "s1", "type": "source",
                 "url": "https://example.org/a"},
                {"id": "sv", "type": "source_version"},
                {"id": "r1", "type": "requirement"},
                {"id": "r2", "type": "requirement"},
                {"id": "iso", "type": "iso_item"},
                {"id": "asm1", "type": "assessment"},
                {"id": "asm2", "type": "assessment"},
            ],
            "edges": [
                {"source": "sv", "target": "s1", "type": "DERIVED_FROM"},
                {"source": "sv", "target": "r1", "type": "SUPPORTS"},
                {"source": "r1", "target": "s1", "type": "DEPENDS_ON"},
                {"source": "iso", "target": "r1", "type": "SATISFIES_PART"},
                {"source": "iso", "target": "r2", "type": "SATISFIES_PART"},
                {"source": "asm1", "target": "r1",
                 "type": "ASSESSMENT_OF"},
                {"source": "asm1", "target": "iso",
                 "type": "ASSESSMENT_OF"},
                {"source": "asm2", "target": "r2",
                 "type": "ASSESSMENT_OF"},
                {"source": "asm2", "target": "iso",
                 "type": "ASSESSMENT_OF"},
            ],
        }

    def test_direct_vs_shared_control_indirect(self):
        rows = [
            {"Req_ID": "r1", "Control_ID": "9.1",
             "Match_Strength": "Partial",
             "Source_URL": "https://example.org/a"},
            {"Req_ID": "r2", "Control_ID": "9.1",
             "Match_Strength": "Partial",
             "Source_URL": "https://example.org/other"},
        ]
        result = ed.reassessment_list(self._graph(), "s1", rows)
        self.assertEqual([i["row_id"]
                          for i in result["direct_assessments"]],
                         ["r1 x 9.1"])
        self.assertEqual([i["row_id"]
                          for i in result["indirect_assessments"]],
                         ["r2 x 9.1"])
        self.assertEqual(result["indirect_assessments"][0]["class"],
                         "INDIRECT")
        self.assertIn("shares control",
                      result["indirect_assessments"][0]["reason"])


# ============================================================== benchmark
class TestBenchmark7B(unittest.TestCase):
    def setUp(self):
        self.data = _load("bench_7B_evidence_dependency.json")
        self.gt = self.data["ground_truth"]
        self.graph = self.data["graph"]
        self.mappings = self.data["mappings"]

    def test_upstream_chain(self):
        expected = self.gt["upstream_chain_assessment_expected"]
        chain = ed.upstream_chain(self.graph, "asm-B1-9.1")
        self.assertEqual(chain["total"], expected["total"])
        self.assertEqual(chain["layers"], expected["layers"])
        for node_id, exp in expected["nodes"].items():
            self.assertEqual(chain["chain"][node_id]["hop"],
                             exp["hop"], node_id)
            self.assertEqual(chain["chain"][node_id]["via"],
                             exp["via"], node_id)

    def test_downstream_impact(self):
        expected = self.gt["downstream_impact_expected"]
        impact = ed.downstream_impact(self.graph, "source-S1")
        self.assertEqual(impact["total"], expected["total"])
        self.assertEqual(impact["by_layer"], expected["by_layer"])

    def test_reassessment_list(self):
        expected = self.gt["reassessment_expected"]
        result = ed.reassessment_list(self.graph, "source-S1",
                                      self.mappings)
        self.assertEqual(result["affected_requirements"],
                         expected["affected_requirements"])
        self.assertEqual(result["counts"], expected["counts"])
        self.assertEqual(sorted(i["row_id"]
                                for i in result["direct_assessments"]),
                         expected["direct_row_ids"])
        self.assertEqual(sorted(i["row_id"]
                                for i in result["indirect_assessments"]),
                         expected["indirect_row_ids"])
        self.assertEqual(sorted(f["finding"]
                                for f in result["findings_for_rereview"]),
                         self.gt["findings_for_rereview_expected"])

    def test_broken_chains(self):
        issues = ed.broken_chains(self.graph)
        expected = self.gt["broken_chains_expected"]
        self.assertEqual(
            [(i["kind"], i["node"]) for i in issues],
            [(e["kind"], e["node"]) for e in expected])
        self.assertIn("no source_version DERIVED_FROM",
                      issues[0]["detail"])

    def test_alg4_baseline_hand_count(self):
        expected = self.gt["alg4_baseline_on_source_S1"]
        blast = alg4_blast_radius.run(graph=self.graph,
                                      node_id="source-S1",
                                      change_kind="source")
        full = blast["full_graph_propagate"]
        self.assertEqual(full["total_affected_nodes"],
                         expected["total_affected_nodes"])
        self.assertEqual(full["confirmed_hop_1_nodes"],
                         expected["confirmed_hop_1_nodes"])
        self.assertEqual(full["possible_hop_2_plus_nodes"],
                         expected["possible_hop_2_plus_nodes"])


# ============================================================== real data
class TestRealData7B(unittest.TestCase):
    def test_eur_lex_reassessment(self):
        result = ed.run()
        self.assertEqual(result["changed_node"], EUR_LEX)
        # Upstream: a source node rests on nothing.
        self.assertEqual(result["upstream_chain"]["total"], 0)
        # Downstream: 18 EU requirements, 2 source versions of the
        # EUR-Lex text, and the 90 assessments of the EU mappings
        # (one assessment per EU mapping row).
        impact = result["downstream_impact"]
        self.assertEqual(impact["total"], 110)
        self.assertEqual(impact["by_layer"]["requirement"],
                         sorted(impact["by_layer"]["requirement"]))
        self.assertEqual(len(impact["by_layer"]["requirement"]), 18)
        self.assertEqual(len(impact["by_layer"]["source_version"]), 2)
        self.assertEqual(len(impact["by_layer"]["assessment"]), 90)
        reassessment = result["reassessment"]
        self.assertEqual(reassessment["counts"]["direct_assessments"], 90)
        self.assertEqual(reassessment["counts"]["indirect_assessments"],
                         234)
        self.assertEqual(
            reassessment["counts"]["affected_assessments_total"], 324)
        self.assertEqual(reassessment["counts"]["unaffected_assessments"],
                         63)
        self.assertEqual(
            reassessment["counts"]["derived_results_affected"], 19)
        self.assertEqual(reassessment["counts"]["derived_results_total"],
                         19)
        self.assertEqual(reassessment["counts"]["findings_for_rereview"],
                         0)

    def test_broken_chains_real(self):
        result = ed.run()
        issues = result["broken_chains"]
        self.assertEqual(len(issues), 12)
        kinds = sorted({i["kind"] for i in issues})
        self.assertEqual(kinds, ["requirement_without_mappings",
                                 "requirement_without_source"])
        nodes = sorted(i["node"] for i in issues)
        self.assertEqual(nodes, ["CA-FEHA-11016", "CA-FEHA-11016",
                                 "CA-FEHA-11016-1", "CA-FEHA-11016-1",
                                 "CA-FEHA-11016-2", "CA-FEHA-11016-2",
                                 "CA-FEHA-11017-1", "CA-FEHA-11017-1",
                                 "CA-FEHA-11072", "CA-FEHA-11072",
                                 "CA-SB947-1520", "CA-SB947-1520"])

    def test_baseline_comparison_real(self):
        result = ed.run()
        baseline = result["baseline_comparison"]
        self.assertEqual(baseline["algorithm_4_full_graph_affected"],
                         1587)
        self.assertEqual(baseline["algorithm_4_full_graph_confirmed"],
                         20)
        self.assertEqual(baseline["algorithm_4_full_graph_possible"],
                         1567)
        self.assertIsNone(baseline["algorithm_4_mapping_subgraph_affected"])
        self.assertEqual(baseline["algorithm_4_affected_mapping_edges"],
                         387)
        self.assertEqual(baseline["engine_reassessment_items"], 343)

    def test_run_is_json_serialisable(self):
        json.dumps(ed.run())


if __name__ == "__main__":
    unittest.main()
