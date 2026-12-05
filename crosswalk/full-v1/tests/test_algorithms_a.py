"""Tests for Pass 6 algorithms 1-5 (Algorithm Engineer A).

Stdlib unittest only, no network. Synthetic graphs/CSVs are built in
/tmp fixtures inside the tests (tempfile), never in the package tree.
Run from the package root::

    python3 -m unittest tests.test_algorithms_a -v

Every test must pass; exit code is part of the result.
"""

import json
import sys
import tempfile
import unittest
from pathlib import Path

PKG_ROOT = Path(__file__).resolve().parent.parent
if str(PKG_ROOT) not in sys.path:
    sys.path.insert(0, str(PKG_ROOT))

from algorithms import ALGORITHMS  # noqa: E402
from algorithms import alg1_dependency, alg2_divergence  # noqa: E402
from algorithms import alg3_evidence, alg4_blast_radius  # noqa: E402
from algorithms import alg5_uncertainty  # noqa: E402
from algorithms import cli as alg_cli  # noqa: E402
from algorithms import common  # noqa: E402
from graph import detect_cycles, load_graph  # noqa: E402


def _node(nid, ntype, **attrs):
    node = {"id": nid, "type": ntype, "label": nid,
            "provenance": {"source_file": "test", "ref": "test"}}
    node.update(attrs)
    return node


def _edge(eid, src, dst, etype, **attrs):
    edge = {"id": eid, "source": src, "target": dst, "type": etype,
            "provenance": {"source_file": "test", "ref": "test"},
            "evidence": "test"}
    edge.update(attrs)
    return edge


def _mapping_edge(eid, control, req, strength="Partial", **kw):
    edge = _edge(eid, f"iso-{control}", req,
                 "SATISFIES_PART" if strength == "Partial"
                 else "EVALUATED_NO_MAPPING",
                 match_strength=strength, framework="CA",
                 source_type="Official text read",
                 source_url="https://example.org/text",
                 date_accessed="2026-12-01", snapshot_date="2026-12-01",
                 reviewer="", confidence="High", last_reviewed="",
                 gap="", rationale="")
    edge.update(kw)
    return edge


def _req_row(req_id, framework="CA", summary="", theme="testing"):
    return {"Req_ID": req_id, "Framework": framework, "Citation": "test",
            "Plain_Summary": summary, "Theme": theme,
            "Effective_Date": "2026-01-01", "Applies_To": "testers",
            "Status": "In effect", "Notes": "", "Snapshot_Date": "2026-12-01",
            "framework": framework}


def _map_row(control, req, strength="Partial", **kw):
    row = {"Control_ID": control, "Req_ID": req, "Match_Strength": strength,
           "Gap": "", "Evidence_Examples": "testing record; test log",
           "Rationale": "", "Source_URL": "https://example.org/text",
           "Source_Type": "Official text read",
           "Date_Accessed": "2026-12-01", "Snapshot_Date": "2026-12-01",
           "Confidence": "High", "Reviewer": "", "Last_Reviewed": "",
           "framework": "CA"}
    row.update(kw)
    return row


def _bipartite_graph(pairs, req_ids=None, ctrl_ids=None):
    """Tiny bipartite graph dict from (requirement, control) Partial pairs."""
    nodes, edges = [], []
    reqs = sorted({r for r, _ in pairs} | set(req_ids or ()))
    ctrls = sorted({c for _, c in pairs} | set(ctrl_ids or ()))
    for r in reqs:
        nodes.append(_node(r, "requirement", framework="CA",
                           citation="test", plain_summary="test",
                           theme="testing", effective_date="2026-01-01",
                           applies_to="testers", status="In effect",
                           snapshot_date="2026-12-01"))
    for c in ctrls:
        nodes.append(_node(f"iso-{c}", "iso_item", control_id=c,
                           kind="annex_a"))
    for i, (r, c) in enumerate(sorted(pairs)):
        edges.append(_mapping_edge(f"e{i:04d}", c, r))
    return {"nodes": nodes, "edges": edges, "meta": {}}


class TestAlg1Centrality(unittest.TestCase):
    def test_brandes_star_centre_is_one(self):
        adj = {"c": ["l1", "l2", "l3", "l4"],
               "l1": ["c"], "l2": ["c"], "l3": ["c"], "l4": ["c"]}
        b = alg1_dependency.brandes_betweenness(adj)
        self.assertAlmostEqual(b["c"], 1.0)
        for leaf in ("l1", "l2", "l3", "l4"):
            self.assertAlmostEqual(b[leaf], 0.0)

    def test_brandes_path_middles_beat_ends_and_are_equal(self):
        adj = {"0": ["1"], "1": ["0", "2"], "2": ["1", "3"], "3": ["2"]}
        b = alg1_dependency.brandes_betweenness(adj)
        self.assertAlmostEqual(b["1"], b["2"])
        self.assertGreater(b["1"], 0.0)
        self.assertAlmostEqual(b["0"], 0.0)
        self.assertAlmostEqual(b["3"], 0.0)

    def test_brandes_triangle_all_zero(self):
        adj = {"a": ["b", "c"], "b": ["a", "c"], "c": ["a", "b"]}
        b = alg1_dependency.brandes_betweenness(adj)
        self.assertTrue(all(v == 0.0 for v in b.values()))

    def test_articulation_path(self):
        adj = {"0": ["1"], "1": ["0", "2"], "2": ["1", "3"], "3": ["2"]}
        self.assertEqual(alg1_dependency.articulation_points(adj),
                         ["1", "2"])

    def test_articulation_star_and_cycle(self):
        star = {"c": ["l1", "l2", "l3"], "l1": ["c"], "l2": ["c"],
                "l3": ["c"]}
        self.assertEqual(alg1_dependency.articulation_points(star), ["c"])
        cycle = {"a": ["b", "d"], "b": ["a", "c"], "c": ["b", "d"],
                 "d": ["a", "c"]}
        self.assertEqual(alg1_dependency.articulation_points(cycle), [])

    def test_articulation_two_triangles_share_vertex(self):
        adj = {"x": ["a", "b", "c", "d"], "a": ["x", "b"], "b": ["x", "a"],
               "c": ["x", "d"], "d": ["x", "c"]}
        self.assertEqual(alg1_dependency.articulation_points(adj), ["x"])

    def test_empty_graph(self):
        result = alg1_dependency.run(graph={"nodes": [], "edges": [],
                                            "meta": {}})
        self.assertEqual(result["betweenness"]["top_requirements"], [])
        self.assertEqual(result["articulation_points"]["nodes"], [])
        self.assertEqual(result["sole_partial_requirements"]["count"], 0)

    def test_single_node_graph(self):
        graph = {"nodes": [_node("R1", "requirement")], "edges": [],
                 "meta": {}}
        result = alg1_dependency.run(graph=graph)
        self.assertEqual(result["uncovered_requirements"]["requirements"],
                         ["R1"])
        # The lone node is still the (only) top-ranked node; its cascade
        # reaches nothing.
        self.assertEqual(
            result["cascading_impact_top_hub"]["propagate_reach_nodes"], 0)

    def test_circular_dependency_input_terminates(self):
        # Square cycle R1-C1-R2-C2-R1: a cycle in the bipartite graph.
        graph = _bipartite_graph([("R1", "C1"), ("R1", "C2"),
                                  ("R2", "C1"), ("R2", "C2")])
        result = alg1_dependency.run(graph=graph)
        self.assertEqual(result["graph_scope"]["bipartite_partial_edges"], 4)
        self.assertEqual(result["articulation_points"]["nodes"], [])
        # And the engine's directed cycle detector sees a directed cycle
        # when the same square is given directed edges.
        cyclic = {"nodes": [_node("a", "requirement"),
                            _node("b", "requirement"),
                            _node("c", "requirement")],
                  "edges": [_edge("e1", "a", "b", "SATISFIES_PART"),
                            _edge("e2", "b", "c", "SATISFIES_PART"),
                            _edge("e3", "c", "a", "SATISFIES_PART")],
                  "meta": {}}
        found = detect_cycles(cyclic)
        self.assertGreater(found["count"], 0)

    def test_sole_partial_and_independent(self):
        graph = _bipartite_graph([("R1", "C1"), ("R2", "C1"),
                                  ("R3", "C2")])
        result = alg1_dependency.run(graph=graph)
        # Sole-Partial means exactly ONE Partial control, even if that
        # control is shared: R1 and R2 each have only C1.
        sole = {e["requirement"]: e["only_partial_control"]
                for e in result["sole_partial_requirements"]["requirements"]}
        self.assertEqual(sole, {"R1": "iso-C1", "R2": "iso-C1",
                                "R3": "iso-C2"})
        # Independent means every Partial control serves only that
        # requirement: only R3 (C2 serves R3 alone).
        self.assertEqual(result["independent_obligations"]["requirements"],
                         ["R3"])

    def test_real_graph_hub_is_sb53_22757_12(self):
        graph = load_graph(PKG_ROOT / "graph" / "graph.json")
        result = alg1_dependency.run(graph=graph, top_n=5)
        top = result["betweenness"]["top_requirements"][0]
        self.assertEqual(top["requirement"], "CA-SB53-22757-12")
        self.assertGreater(top["betweenness"], 0.2)
        # Degree top control is 9.1 on the current data (14 Partial).
        self.assertEqual(result["degree"]["top_controls"][0]["control"],
                         "iso-9.1")
        self.assertEqual(result["degree"]["top_controls"][0]["degree"], 14)
        # 13 requirements have no Partial at all (audit §8).
        self.assertEqual(result["uncovered_requirements"]["count"], 13)


class TestAlg1Benchmark(unittest.TestCase):
    def test_degree_vs_betweenness_on_real_graph(self):
        graph = load_graph(PKG_ROOT / "graph" / "graph.json")
        bench = alg1_dependency.benchmark_degree_vs_betweenness(
            graph=graph, top_n=5)
        reqs = bench["requirements"]
        self.assertTrue(reqs["same_top_1"])
        self.assertEqual(reqs["overlap_count"], 4)
        self.assertEqual(reqs["only_in_degree"], ["CA-AB2013-3111"])
        self.assertEqual(reqs["only_in_betweenness"], ["CO-SB26189-1705"])
        ctrls = bench["controls"]
        self.assertTrue(ctrls["same_top_1"])
        self.assertEqual(ctrls["overlap_count"], 4)
        # No superiority claim is made by the benchmark itself.
        self.assertIn("Neither ranking is a legal-priority ranking",
                      bench["interpretation"])


class TestAlg2Divergence(unittest.TestCase):
    def _two_fw_rows(self, text_a, text_b, date_a="2026-01-01",
                     date_b="2027-01-01"):
        req_rows = [
            _req_row("CA-R1", "CA", text_a, "alpha"),
            _req_row("EU-R1", "EU", text_b, "beta"),
        ]
        map_rows = [
            _map_row("9.1", "CA-R1", framework="CA"),
            _map_row("9.1", "EU-R1", framework="EU"),
            _map_row("6.1.2", "EU-R1", framework="EU"),
        ]
        req_rows[0]["Effective_Date"] = date_a
        req_rows[1]["Effective_Date"] = date_b
        return req_rows, map_rows

    def test_identical_texts_cosine_one(self):
        req_rows, map_rows = self._two_fw_rows(
            "frontier model risk assessment framework",
            "frontier model risk assessment framework")
        # Same Theme as well as same summary: the two documents are
        # then identical, so cosine must be 1.0.
        req_rows[0]["Theme"] = "same theme"
        req_rows[1]["Theme"] = "same theme"
        result = alg2_divergence.run(
            graph={"nodes": [], "edges": [], "meta": {}},
            mapping_rows=map_rows, requirement_rows=req_rows, pair="CA-EU")
        pair = result["pairs"][0]
        self.assertAlmostEqual(pair["terminology_tfidf_cosine"]["max"], 1.0)
        # Still no equivalence verdict.
        self.assertIsNone(pair["equivalence_verdict"])

    def test_disjoint_texts_cosine_zero(self):
        req_rows, map_rows = self._two_fw_rows(
            "whistleblower hotline posting notice",
            "quantum entanglement photon polarisation")
        result = alg2_divergence.run(
            graph={"nodes": [], "edges": [], "meta": {}},
            mapping_rows=map_rows, requirement_rows=req_rows, pair="CA-EU")
        pair = result["pairs"][0]
        self.assertAlmostEqual(pair["terminology_tfidf_cosine"]["max"], 0.0)

    def test_empty_requirement_text_no_crash(self):
        req_rows, map_rows = self._two_fw_rows("", "")
        result = alg2_divergence.run(
            graph={"nodes": [], "edges": [], "meta": {}},
            mapping_rows=map_rows, requirement_rows=req_rows, pair="CA-EU")
        pair = result["pairs"][0]
        self.assertEqual(pair["terminology_tfidf_cosine"]["max"], 0.0)
        self.assertEqual(pair["terminology_tfidf_cosine"]["mean"], 0.0)

    def test_contradictory_dates_signed_delta(self):
        # Framework A's median date is AFTER framework B's: the delta is
        # signed, never silently reordered.
        req_rows, map_rows = self._two_fw_rows(
            "alpha text", "beta text",
            date_a="2027-06-01", date_b="2026-01-01")
        result = alg2_divergence.run(
            graph={"nodes": [], "edges": [], "meta": {}},
            mapping_rows=map_rows, requirement_rows=req_rows, pair="CA-EU")
        pair = result["pairs"][0]
        self.assertLess(pair["deadline"]["median_delta_days"], 0)

    def test_rdi_strength_not_computed(self):
        req_rows, map_rows = self._two_fw_rows("alpha", "beta")
        result = alg2_divergence.run(
            graph={"nodes": [], "edges": [], "meta": {}},
            mapping_rows=map_rows, requirement_rows=req_rows, pair="CA-EU")
        self.assertIsNone(result["pairs"][0]["rdi_strength"]["value"])

    def test_unknown_pair_raises(self):
        with self.assertRaises(ValueError):
            alg2_divergence.run(
                graph={"nodes": [], "edges": [], "meta": {}},
                mapping_rows=[], requirement_rows=[], pair="CA-XX")

    def test_real_graph_jaccard_reproduces_ri_doc(self):
        graph = load_graph(PKG_ROOT / "graph" / "graph.json")
        result = alg2_divergence.run(graph=graph)
        by_pair = {tuple(p["frameworks"]): p for p in result["pairs"]}
        self.assertAlmostEqual(
            by_pair[("CA", "NIST")]["scope_jaccard_all_mappings"], 0.942, 3)
        self.assertAlmostEqual(
            by_pair[("CA", "EU")]["scope_jaccard_all_mappings"], 0.681, 3)
        for pair in result["pairs"]:
            self.assertIsNone(pair["equivalence_verdict"])
            self.assertEqual(len(pair["differences"]), 7)


class TestAlg3Evidence(unittest.TestCase):
    def test_no_mappings_existence_not_supported(self):
        row = _req_row("CA-R1", summary="testing duty")
        result = alg3_evidence.evaluate_requirement("CA-R1", row, [])
        self.assertEqual(result["dimensions"]["existence"]["verdict"],
                         "NOT SUPPORTED")
        self.assertEqual(result["dimensions"]["recency"]["verdict"],
                         "UNKNOWN")

    def test_empty_evidence_examples_relevance_unknown(self):
        row = _req_row("CA-R1", summary="testing duty")
        map_row = _map_row("9.1", "CA-R1", Evidence_Examples="")
        result = alg3_evidence.evaluate_requirement("CA-R1", row, [map_row])
        self.assertEqual(result["dimensions"]["relevance"]["verdict"],
                         "UNKNOWN")

    def test_author_reviewer_is_partial_not_supported(self):
        row = _req_row("CA-R1", summary="testing duty")
        map_row = _map_row("9.1", "CA-R1", Reviewer="Johnathan Payne")
        result = alg3_evidence.evaluate_requirement("CA-R1", row, [map_row])
        self.assertEqual(
            result["dimensions"]["independent_verification"]["verdict"],
            "PARTIAL")

    def test_independent_reviewer_is_supported(self):
        row = _req_row("CA-R1", summary="testing duty")
        map_row = _map_row("9.1", "CA-R1", Reviewer="Independent Expert")
        result = alg3_evidence.evaluate_requirement("CA-R1", row, [map_row])
        self.assertEqual(
            result["dimensions"]["independent_verification"]["verdict"],
            "SUPPORTED")

    def test_completeness_unknown_without_enumeration(self):
        row = _req_row("CA-R1",
                       summary="Providers must keep records of testing.")
        map_row = _map_row("9.1", "CA-R1")
        result = alg3_evidence.evaluate_requirement("CA-R1", row, [map_row])
        self.assertEqual(result["dimensions"]["completeness"]["verdict"],
                         "UNKNOWN")

    def test_completeness_partial_with_enumeration(self):
        row = _req_row(
            "CA-R1",
            summary="The framework covers three topics: risk thresholds, "
                    "mitigations, and deploy-decision review.")
        rows = [_map_row("9.1", "CA-R1"), _map_row("6.1.2", "CA-R1")]
        result = alg3_evidence.evaluate_requirement("CA-R1", row, rows)
        dim = result["dimensions"]["completeness"]
        self.assertEqual(dim["verdict"], "PARTIAL")
        self.assertEqual(dim["aspect_count"], 3)
        self.assertIn("shortfall 1", dim["evidence"])

    def test_missing_requirement_id_raises(self):
        with self.assertRaises(ValueError):
            alg3_evidence.run(graph={"nodes": [], "edges": [], "meta": {}},
                              mapping_rows=[], requirement_rows=[],
                              requirement="NO-SUCH-REQ")

    def test_real_graph_counts(self):
        graph = load_graph(PKG_ROOT / "graph" / "graph.json")
        result = alg3_evidence.run(graph=graph)
        self.assertEqual(len(result["requirements"]), 101)
        from collections import Counter
        existence = Counter(r["dimensions"]["existence"]["verdict"]
                            for r in result["requirements"])
        # Audit §8: 88 requirements get at least partial help; 13 none.
        self.assertEqual(existence["SUPPORTED"], 88)
        self.assertEqual(existence["NOT SUPPORTED"], 13)
        # No aggregate score is emitted.
        self.assertNotIn("score", json.dumps(result).lower().replace(
            "source authority score", ""))


class TestAlg4BlastRadius(unittest.TestCase):
    def test_unknown_node_raises(self):
        graph = load_graph(PKG_ROOT / "graph" / "graph.json")
        with self.assertRaises(ValueError):
            alg4_blast_radius.run(graph=graph, node_id="NO-SUCH-NODE",
                                  change_kind="provision")

    def test_invalid_change_kind_raises(self):
        graph = load_graph(PKG_ROOT / "graph" / "graph.json")
        with self.assertRaises(ValueError):
            alg4_blast_radius.run(graph=graph, node_id="iso-9.1",
                                  change_kind="repeal")

    def test_single_node_graph_zero_affected(self):
        graph = {"nodes": [_node("R1", "requirement")], "edges": [],
                 "meta": {}}
        result = alg4_blast_radius.run(graph=graph, node_id="R1",
                                       change_kind="provision")
        self.assertEqual(
            result["full_graph_propagate"]["total_affected_nodes"], 0)
        self.assertEqual(result["confirmed_impacts"]["count"], 0)
        self.assertIn("NODE-COUNTING CONVENTION",
                      result["node_counting_convention"])

    def test_chain_confirmed_vs_possible_with_hop(self):
        # R1 -C1- R2 -C2- R3 chain (undirected bipartite edges).
        graph = _bipartite_graph([("R1", "C1"), ("R2", "C1"),
                                  ("R2", "C2"), ("R3", "C2")])
        result = alg4_blast_radius.run(graph=graph, node_id="R1",
                                       change_kind="provision")
        confirmed = {n["node"] for n in result["confirmed_impacts"]["nodes"]}
        self.assertEqual(confirmed, {"iso-C1"})
        possible = result["possible_impacts"]["by_type"]
        req_hops = possible["requirement"]
        self.assertEqual(req_hops["total"], 2)
        # R2 at hop 2, R3 at hop 4.
        self.assertEqual(
            result["full_graph_propagate"]["affected_by_type_and_hop"]
            ["requirement"], {"2": ["R2"], "4": ["R3"]})

    def test_interpretation_adds_obligation_co_changed(self):
        graph = _bipartite_graph([("R1", "C1")])
        graph["nodes"].append(_node("obl-R1", "obligation",
                                    requirement="R1"))
        result = alg4_blast_radius.run(graph=graph, node_id="R1",
                                       change_kind="interpretation")
        self.assertIn("obl-R1", result["change"]["changed_nodes"])
        self.assertIsNotNone(result["change"]["co_changed_note"])

    def test_real_graph_convention_and_downstream(self):
        graph = load_graph(PKG_ROOT / "graph" / "graph.json")
        result = alg4_blast_radius.run(
            graph=graph, node_id="CA-SB53-22757-12",
            change_kind="provision")
        # Full graph is connected: every other node is reached.
        # Schema v2 (Pass 7): 1,588 nodes, so 1,587 others.
        self.assertEqual(
            result["full_graph_propagate"]["total_affected_nodes"], 1587)
        # Mapping subgraph (depth 2) reproduces the README figures:
        # 31 ISO items + 65 other requirements (66 incl. self).
        mi = result["mapping_subgraph_impact"]
        # README: 31 ISO items at hop 1, 65 OTHER requirements at hop 2
        # (66 requirements including the node itself). engine by_type
        # excludes the node itself, so requirement == 65, total == 96.
        self.assertEqual(mi["by_type"], {"iso_item": 31, "requirement": 65})
        self.assertEqual(mi["total_affected"], 96)
        names = {d["analytic"] for d in
                 result["downstream_analytic_results_affected"]}
        self.assertIn("Control Leverage (greedy marginal set cover)", names)
        self.assertIn("Regulatory Convergence Index (Jaccard)", names)
        # CONFIRMED direct neighbours include the 31 mapping controls.
        confirmed_types = {n["type"] for n in
                           result["confirmed_impacts"]["nodes"]}
        self.assertIn("iso_item", confirmed_types)
        self.assertIn("evidence_artifact", confirmed_types)

    def test_source_change_names_link_monitoring(self):
        graph = load_graph(PKG_ROOT / "graph" / "graph.json")
        source_id = next(n["id"] for n in graph["nodes"]
                         if n["type"] == "source")
        result = alg4_blast_radius.run(graph=graph, node_id=source_id,
                                       change_kind="source")
        names = {d["analytic"]: d["status"] for d in
                 result["downstream_analytic_results_affected"]}
        self.assertEqual(names.get("Link-liveness monitoring (check_links.py)"),
                         "CONFIRMED")


class TestAlg5Uncertainty(unittest.TestCase):
    def test_weakest_link_litigation(self):
        row = _map_row("9.1", "CA-AB2013-3111")
        out = alg5_uncertainty.propagate_mapping(
            "9.1", "CA-AB2013-3111", row, ["CA-U-05"],
            _req_row("CA-AB2013-3111"), [row], None)
        self.assertEqual(out["levels"]["interpretation"], "UNKNOWN")
        self.assertEqual(out["label"], "UNKNOWN")
        stages = [s["stage"] for s in out["propagation_path"]]
        self.assertEqual(stages, ["source_reliability", "interpretation",
                                  "requirement_extraction", "mapping",
                                  "evidence_evaluation"])

    def test_independent_reviewer_raises_one_level(self):
        row = _map_row("9.1", "CA-R1", Reviewer="Independent Expert")
        out = alg5_uncertainty.propagate_mapping(
            "9.1", "CA-R1", row, [], _req_row("CA-R1"), [row], None)
        # Source VERIFIED, interpretation PARTIAL (no expert review at
        # the interpretation stage), so weakest is PARTIAL; the
        # independent reviewer raises the mapping to VERIFIED.
        self.assertEqual(out["levels"]["mapping"], "VERIFIED")
        self.assertIn("raises one level",
                      out["propagation_path"][3]["reason"])

    def test_author_reviewer_does_not_raise(self):
        row = _map_row("9.1", "CA-R1", Reviewer="Johnathan Payne")
        out = alg5_uncertainty.propagate_mapping(
            "9.1", "CA-R1", row, [], _req_row("CA-R1"), [row], None)
        self.assertEqual(out["levels"]["mapping"], "PARTIAL")

    def test_no_percentages_or_probabilities_in_output(self):
        graph = load_graph(PKG_ROOT / "graph" / "graph.json")
        result = alg5_uncertainty.run(graph=graph)
        blob = json.dumps(result)
        # No "%" character anywhere: no percentage is ever emitted.
        self.assertNotIn("%", blob)
        # The words "percent"/"probability" occur ONLY inside the fixed
        # disclaimer sentences that state none are emitted.
        scrubbed = blob.lower().replace(
            "no percentages and no probabilities are emitted", "")
        scrubbed = scrubbed.replace(
            "no percentages, no probabilities, no numeric scores are "
            "emitted by this module", "")
        self.assertNotIn("percent", scrubbed)
        self.assertNotIn("probability", scrubbed)
        self.assertEqual(set(result["scale"]),
                         {"VERIFIED", "PARTIAL", "UNKNOWN"})

    def test_real_graph_label_counts(self):
        graph = load_graph(PKG_ROOT / "graph" / "graph.json")
        result = alg5_uncertainty.run(graph=graph)
        # 62 UNKNOWN: all 47 CO mappings (CO-U-05 litigation) + 12
        # CA-AB2013-3111 (CA-U-05 litigation) + 3 CA-SB947-1526 (audit
        # U-6 unverified Effective_Date). The rest are PARTIAL; none
        # are VERIFIED (no independent review exists).
        self.assertEqual(result["mapping_label_counts"],
                         {"PARTIAL": 325, "UNKNOWN": 62})
        labels = {a["analytic"]: a["label"]
                  for a in result["derived_analytics"]}
        self.assertEqual(labels["Source Authority Score"], "PARTIAL")
        self.assertEqual(labels["Evidence Decay"], "PARTIAL")
        self.assertEqual(labels["Exposure Momentum"], "UNKNOWN")
        self.assertEqual(labels["Control Leverage"], "UNKNOWN")


class TestRegistryAndCli(unittest.TestCase):
    def test_registry_covers_five_algorithms(self):
        slugs = {"obligation-dependency", "regulatory-divergence",
                 "evidence-sufficiency", "blast-radius",
                 "uncertainty-propagation"}
        self.assertTrue(slugs <= set(ALGORITHMS))
        for key in ("1", "2", "3", "4", "5"):
            spec = ALGORITHMS[key]
            self.assertIn("name", spec)
            self.assertIn("classification", spec)
            self.assertTrue(callable(spec["run"]))

    def test_cli_all_algorithms_exit_zero(self):
        with tempfile.TemporaryDirectory() as tmp:
            for alg in ("1", "2", "3", "5"):
                out = str(Path(tmp) / f"alg{alg}.json")
                self.assertEqual(alg_cli.main([alg, "--json", out]), 0)
                self.assertTrue(Path(out).exists())
                json.loads(Path(out).read_text())
            out = str(Path(tmp) / "alg4.json")
            self.assertEqual(alg_cli.main(
                ["4", "--node", "iso-9.1", "--change-kind", "source",
                 "--json", out]), 0)

    def test_cli_unknown_algorithm_exits_nonzero(self):
        self.assertEqual(alg_cli.main(["99"]), 2)

    def test_cli_unknown_node_exits_nonzero(self):
        self.assertEqual(alg_cli.main(
            ["4", "--node", "NO-SUCH-NODE", "--change-kind", "provision"]), 1)

    def test_cli_missing_change_kind_exits_nonzero(self):
        self.assertEqual(alg_cli.main(["4", "--node", "iso-9.1"]), 1)


class TestCommonHelpers(unittest.TestCase):
    def test_counts_summary_real_graph(self):
        graph = load_graph(PKG_ROOT / "graph" / "graph.json")
        summary = common.counts_summary(graph)
        self.assertEqual(summary["requirements"], 101)
        self.assertEqual(summary["mappings"], 387)
        self.assertEqual(summary["partial_mappings"], 326)
        self.assertEqual(summary["none_mappings"], 61)

    def test_tfidf_cosine_identical_and_orthogonal(self):
        vecs = common.tfidf_vectors(["alpha beta gamma", "alpha beta gamma",
                                     "delta epsilon zeta"])
        self.assertAlmostEqual(common.cosine(vecs[0], vecs[1]), 1.0)
        self.assertAlmostEqual(common.cosine(vecs[0], vecs[2]), 0.0)

    def test_parse_date_bad_input_returns_none(self):
        self.assertIsNone(common.parse_date(""))
        self.assertIsNone(common.parse_date("not-a-date"))
        self.assertIsNone(common.parse_date(None))


if __name__ == "__main__":
    unittest.main()
