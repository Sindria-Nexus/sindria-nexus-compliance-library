"""Tests for the Sindria Nexus crosswalk knowledge graph (Pass 6).

Standard library unittest only; no network. Run from the package root::

    python3 -m unittest discover -s tests -v
    python3 tests/test_graph.py

The real graph is built once from the package CSVs (module level). The
adversarial build tests copy the eight source CSVs into a temporary
directory, mutate one, and assert the build fails loudly.
"""

import copy
import csv
import hashlib
import json
import shutil
import subprocess
import sys
import tempfile
import unittest
from pathlib import Path

PKG = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(PKG))

from graph import schema
from graph.build import BuildError, build_graph, csv_paths
from graph.engine import (
    bfs,
    detect_cycles,
    find_orphans,
    impact,
    load_graph,
    lookup_provenance,
    neighbors,
    propagate,
    validate,
)
from graph.export import export_graphml, export_json, load_graphml, load_json

GRAPH = build_graph(PKG)
NODES = {n["id"]: n for n in GRAPH["nodes"]}
EDGES = GRAPH["edges"]


def _synthetic_graph():
    """Small hand-built graph with a directed 2-cycle (b <-> d via
    CONFLICTS_WITH) plus an iso_item -> requirement edge. All triples are
    legal per graph/schema.py, so validate() passes on the fixture."""
    def node(nid, ntype="requirement", **kw):
        d = {"id": nid, "type": ntype, "label": nid,
             "provenance": {"source_file": "test", "ref": "synthetic"}}
        d.update(kw)
        return d

    def edge(eid, src, etype, dst):
        return {"id": eid, "source": src, "type": etype, "target": dst,
                "provenance": {"source_file": "test", "ref": "synthetic"},
                "evidence": "synthetic"}

    req_attrs = {"framework": "CA", "citation": "c", "plain_summary": "s",
                 "theme": "t", "effective_date": "2026-01-01", "applies_to": "x",
                 "status": "In effect", "snapshot_date": "2026-12-01"}
    nodes = [
        node("a", "iso_item", control_id="9.1", kind="clause"),
        node("b", "requirement", **req_attrs),
        node("c", "iso_item", control_id="6.1.2", kind="clause"),
        node("d", "requirement", **req_attrs),
    ]
    edges = [
        edge("e1", "b", "CONFLICTS_WITH", "d"),
        edge("e2", "d", "CONFLICTS_WITH", "b"),
        edge("e3", "b", "SUPERSEDES", "d"),
        edge("e4", "a", "SATISFIES_PART", "b"),
    ]
    return {"nodes": nodes, "edges": edges, "meta": {}}


def _copy_csvs(tmpdir):
    """Copy the eight source CSVs into tmpdir, preserving relative paths."""
    for _, _, rel in csv_paths(PKG):
        src = PKG / rel
        dst = Path(tmpdir) / rel
        dst.parent.mkdir(parents=True, exist_ok=True)
        shutil.copy(src, dst)
    return Path(tmpdir)


class TestReconciliation(unittest.TestCase):
    def test_counts(self):
        counts = GRAPH["meta"]["counts"]
        self.assertEqual(counts["nodes_by_type"]["requirement"], 101)
        self.assertEqual(counts["nodes_by_type"]["iso_item"], 69)
        self.assertEqual(counts["nodes_by_type"]["nist_subcategory"], 72)
        self.assertEqual(counts["edges_by_type"]["SATISFIES_PART"], 326)
        self.assertEqual(counts["edges_by_type"]["EVALUATED_NO_MAPPING"], 61)
        mapping = (counts["edges_by_type"]["SATISFIES_PART"]
                   + counts["edges_by_type"]["EVALUATED_NO_MAPPING"])
        self.assertEqual(mapping, 387)

    def test_iso_split(self):
        kinds = [n for n in GRAPH["nodes"] if n["type"] == "iso_item"]
        self.assertEqual(sum(1 for n in kinds if n["kind"] == "clause"), 31)
        self.assertEqual(sum(1 for n in kinds if n["kind"] == "annex_a"), 38)

    def test_nist_per_function(self):
        subs = [n for n in GRAPH["nodes"] if n["type"] == "nist_subcategory"]
        per_func = {}
        for n in subs:
            per_func[n["function"]] = per_func.get(n["function"], 0) + 1
        self.assertEqual(per_func, {"GOVERN": 19, "MAP": 18, "MEASURE": 22, "MANAGE": 13})

    def test_no_full_and_no_invented_edges(self):
        self.assertEqual(GRAPH["meta"]["counts"]["edges_by_type"].get("SUPERSEDES", 0), 0)
        self.assertEqual(GRAPH["meta"]["counts"]["edges_by_type"].get("CONFLICTS_WITH", 0), 0)
        for e in EDGES:
            self.assertNotEqual(e.get("match_strength"), "Full")

    def test_manifest(self):
        meta = GRAPH["meta"]
        self.assertTrue(meta["graph_version"].startswith("6.0.0+2026-12-04+"))
        self.assertEqual(meta["version"], "6.0.0")
        self.assertEqual(meta["build_date"], "2026-12-04")
        # SHA-256 of the concatenated source CSV bytes, sorted rel paths.
        h = hashlib.sha256()
        for _, _, rel in csv_paths(PKG):
            h.update((PKG / rel).read_bytes())
        self.assertEqual(meta["source_sha256"], h.hexdigest())
        self.assertEqual(len(meta["source_files"]), 8)


class TestSchemaValidation(unittest.TestCase):
    def test_real_graph_validates(self):
        self.assertEqual(validate(GRAPH), [])

    def test_every_node_and_edge_has_provenance(self):
        for n in GRAPH["nodes"]:
            self.assertIn("source_file", n["provenance"])
            self.assertIn("ref", n["provenance"])
        for e in EDGES:
            self.assertIn("source_file", e["provenance"])
            self.assertIn("ref", e["provenance"])
            self.assertTrue(e["evidence"])

    def test_unknown_node_type(self):
        g = copy.deepcopy(GRAPH)
        g["nodes"][0] = dict(g["nodes"][0], type="teleporter")
        self.assertTrue(any("unknown type" in err for err in validate(g)))

    def test_unknown_edge_type(self):
        g = copy.deepcopy(GRAPH)
        g["edges"][0] = dict(g["edges"][0], type="TELEPORTS_TO")
        self.assertTrue(any("unknown type" in err for err in validate(g)))

    def test_missing_required_attribute(self):
        g = copy.deepcopy(GRAPH)
        node = dict(NODES["CA-SB53-22757-12"])
        del node["citation"]
        g["nodes"] = [node if n["id"] == node["id"] else n for n in g["nodes"]]
        self.assertTrue(any("citation" in err for err in validate(g)))

    def test_duplicate_edge(self):
        g = copy.deepcopy(GRAPH)
        dup = dict(EDGES[0], id="e99999")
        g["edges"].append(dup)
        self.assertTrue(any("duplicate edge" in err for err in validate(g)))

    def test_self_loop(self):
        g = copy.deepcopy(GRAPH)
        g["edges"].append({"id": "e99998", "source": "CA-SB53-22757-12",
                           "type": "CONFLICTS_WITH", "target": "CA-SB53-22757-12",
                           "provenance": {"source_file": "test", "ref": "x"},
                           "evidence": "synthetic self-loop"})
        self.assertTrue(any("self-loop" in err for err in validate(g)))

    def test_dangling_edge_reference(self):
        g = copy.deepcopy(GRAPH)
        g["edges"].append({"id": "e99997", "source": "CA-SB53-22757-12",
                           "type": "CONFLICTS_WITH", "target": "NO-SUCH-NODE",
                           "provenance": {"source_file": "test", "ref": "x"},
                           "evidence": "synthetic dangling edge"})
        self.assertTrue(any("dangling target" in err for err in validate(g)))

    def test_disallowed_triple(self):
        g = copy.deepcopy(GRAPH)
        g["edges"].append({"id": "e99996", "source": "CA-SB53-22757-12",
                           "type": "SATISFIES_PART", "target": "iso-9.1",
                           "provenance": {"source_file": "test", "ref": "x"},
                           "evidence": "reversed mapping edge"})
        self.assertTrue(any("disallowed triple" in err for err in validate(g)))


class TestTraversalImpactPropagate(unittest.TestCase):
    def test_neighbors_single_hop(self):
        nbrs = neighbors(GRAPH, "iso-9.1", edge_types=("SATISFIES_PART",))
        self.assertEqual(len(nbrs), 14)  # 9.1 Partially covers 14 requirements (13 in Pass 5 + EU-AIA-ART17 in Pass 6)
        self.assertIn("CA-SB53-22757-12", nbrs)

    def test_impact_reproduces_regulatory_intelligence(self):
        # REGULATORY_INTELLIGENCE.md section 9: 31 controls, 66 requirements
        # affected (65 others + itself), all strengths.
        rep = impact(GRAPH, "CA-SB53-22757-12")
        self.assertEqual(len(rep["by_hop"]["1"]["iso_item"]), 31)
        self.assertEqual(len(rep["by_hop"]["2"]["requirement"]), 65)
        self.assertEqual(rep["total_affected"], 96)
        self.assertEqual(rep["by_type"]["requirement"], 65)
        self.assertEqual(rep["by_type"]["iso_item"], 31)

    def test_impact_partial_only(self):
        # Partial-only traversal: 26 controls, 61 requirements incl. self.
        rep = impact(GRAPH, "CA-SB53-22757-12",
                     edge_types=("SATISFIES_PART",))
        self.assertEqual(len(rep["by_hop"]["1"]["iso_item"]), 26)
        self.assertEqual(len(rep["by_hop"]["2"]["requirement"]), 60)

    def test_impact_depth_limit(self):
        rep = impact(GRAPH, "CA-SB53-22757-12", max_depth=1)
        self.assertEqual(set(rep["by_hop"]), {"0", "1"})
        self.assertEqual(rep["total_affected"], 31)

    def test_impact_unknown_node(self):
        with self.assertRaises(ValueError):
            impact(GRAPH, "NO-SUCH-NODE")

    def test_impact_unmapped_requirement(self):
        rep = impact(GRAPH, "CA-SB947-1520")
        self.assertEqual(rep["total_affected"], 0)
        self.assertEqual(rep["by_hop"]["0"]["requirement"], ["CA-SB947-1520"])

    def test_propagate_from_control(self):
        result = propagate(GRAPH, ["iso-9.1"],
                           edge_types=("SATISFIES_PART", "EVALUATED_NO_MAPPING"))
        self.assertEqual(result["iso-9.1"], 0)
        self.assertEqual(result["CA-SB53-22757-12"], 1)
        # Unlimited depth walks the whole connected mapping component:
        # hop 2 reaches the other ISO items of 9.1's requirements, and
        # further hops reach the rest of the component.
        self.assertGreater(len(result), 13)
        self.assertGreaterEqual(max(result.values()), 2)
        self.assertIn("iso-6.1.2", result)

    def test_propagate_unknown_node(self):
        with self.assertRaises(ValueError):
            propagate(GRAPH, ["NO-SUCH-NODE"])

    def test_bfs_cycle_guard(self):
        g = _synthetic_graph()
        # b <-> d is a 2-cycle; unlimited BFS must still terminate.
        # Undirected: b reaches d and a (via a -SATISFIES_PART-> b) at hop 1.
        result = bfs(g, ["b"])
        self.assertEqual(result, {"b": 0, "d": 1, "a": 1})


class TestCycles(unittest.TestCase):
    def test_real_graph_is_acyclic(self):
        self.assertEqual(detect_cycles(GRAPH)["cycles"], [])

    def test_synthetic_cycle_found(self):
        g = _synthetic_graph()
        found = detect_cycles(g)
        self.assertEqual(found["count"], 1)
        self.assertEqual(found["cycles"][0], ["b", "d"])

    def test_self_loop_is_a_cycle(self):
        g = _synthetic_graph()
        g["edges"].append({"id": "e9", "source": "b", "type": "SUPERSEDES",
                           "target": "b",
                           "provenance": {"source_file": "test", "ref": "x"},
                           "evidence": "synthetic self-loop"})
        cycles = detect_cycles(g)["cycles"]
        self.assertIn(["b"], cycles)

    def test_deep_chain_does_not_recurse(self):
        # L-1 (Pass 6 security review): the former recursive DFS crashed
        # with RecursionError on a 3,000-node chain. The iterative
        # implementation must find the one long cycle.
        n = 3000
        nodes = [{"id": f"c{i}", "type": "requirement"} for i in range(n)]
        edges = [{"id": f"e{i}", "source": f"c{i}", "target": f"c{i + 1}",
                  "type": "DEPENDS_ON"} for i in range(n - 1)]
        edges.append({"id": "e-loop", "source": f"c{n - 1}", "target": "c0",
                      "type": "DEPENDS_ON"})
        found = detect_cycles({"nodes": nodes, "edges": edges})
        self.assertEqual(found["count"], 1)
        self.assertEqual(len(found["cycles"][0]), n)
        self.assertFalse(found["capped"])


class TestOrphans(unittest.TestCase):
    def test_no_degree_zero_orphans(self):
        self.assertEqual(find_orphans(GRAPH)["orphans"], [])

    def test_six_by_design_orphans(self):
        orph = find_orphans(GRAPH)
        self.assertEqual(orph["by_design"], sorted(schema.BY_DESIGN_ORPHANS))
        self.assertEqual(orph["unexpected_mapping_orphans"], [])
        self.assertEqual(set(orph["by_design"]), {
            "CA-FEHA-11016", "CA-FEHA-11016-1", "CA-FEHA-11016-2",
            "CA-FEHA-11017-1", "CA-FEHA-11072", "CA-SB947-1520"})

    def test_unexpected_mapping_orphan_detected(self):
        g = copy.deepcopy(GRAPH)
        # Remove every mapping edge touching one requirement.
        g["edges"] = [e for e in g["edges"]
                      if not (e["type"] in ("SATISFIES_PART", "EVALUATED_NO_MAPPING")
                              and e["target"] == "EU-AIA-ART4")]
        orph = find_orphans(g)
        self.assertIn("EU-AIA-ART4", orph["unexpected_mapping_orphans"])


class TestProvenance(unittest.TestCase):
    def test_lookup_node(self):
        got = lookup_provenance(GRAPH, "CA-SB53-22757-12")
        self.assertEqual(got["kind"], "node")
        self.assertEqual(got["provenance"]["source_file"],
                         "california-preview/data/ca_requirements.csv")

    def test_lookup_edge(self):
        edge = next(e for e in EDGES
                    if e["type"] == "SATISFIES_PART"
                    and e["target"] == "CA-SB53-22757-12"
                    and e["source"] == "iso-A.2.2")
        got = lookup_provenance(GRAPH, edge["id"])
        self.assertEqual(got["kind"], "edge")
        self.assertIn("ca_mappings.csv", got["provenance"]["source_file"])
        self.assertIn("Partial", got["evidence"])

    def test_lookup_unknown(self):
        self.assertIsNone(lookup_provenance(GRAPH, "NO-SUCH-ID"))

    def test_derived_artifacts_marked(self):
        arts = [n for n in GRAPH["nodes"] if n["type"] == "evidence_artifact"]
        self.assertEqual(len(arts), 741)  # 711 in Pass 5; net +30 after the Pass 6 EU review (20 new ART17 rows' Evidence_Examples, less the 2 demoted ART5 rows' evidence, artifact nodes deduplicated by text)
        self.assertTrue(all(n["derived"] is True for n in arts))
        self.assertTrue(all(n["derivation_rule"] == "evidence_examples_split"
                            for n in arts))

    def test_enforcement_events_grounded_in_triage(self):
        events = [n for n in GRAPH["nodes"] if n["type"] == "enforcement_event"]
        self.assertEqual(len(events), 15)
        for ev in events:
            self.assertTrue(ev["provenance"]["source_file"].endswith("docs/triage.md"))
            self.assertTrue(ev["requirements"])


class TestRoundTripAndDeterminism(unittest.TestCase):
    def test_json_round_trip(self):
        with tempfile.TemporaryDirectory() as tmp:
            path = Path(tmp) / "g.json"
            export_json(GRAPH, path)
            self.assertEqual(load_json(path), GRAPH)
            self.assertEqual(load_graph(path), GRAPH)

    def test_load_json_refuses_oversize_file(self):
        # L-5 (Pass 6 security review): a huge local graph file must
        # fail loudly instead of being read unboundedly.
        from graph.export import MAX_GRAPH_JSON_BYTES
        with tempfile.TemporaryDirectory() as tmp:
            path = Path(tmp) / "big.json"
            path.write_bytes(b"x" * (MAX_GRAPH_JSON_BYTES + 1))
            with self.assertRaises(ValueError):
                load_json(path)

    def test_graphml_round_trip(self):
        with tempfile.TemporaryDirectory() as tmp:
            path = Path(tmp) / "g.graphml"
            export_graphml(GRAPH, path)
            back = load_graphml(path)
            self.assertEqual(sorted(back["nodes"], key=lambda n: n["id"]),
                             sorted(GRAPH["nodes"], key=lambda n: n["id"]))
            self.assertEqual(sorted(back["edges"], key=lambda e: e["id"]),
                             sorted(GRAPH["edges"], key=lambda e: e["id"]))
            self.assertEqual(load_graph(path)["nodes"], back["nodes"])

    def test_graphml_is_well_formed_xml(self):
        import xml.etree.ElementTree as ET
        with tempfile.TemporaryDirectory() as tmp:
            path = Path(tmp) / "g.graphml"
            export_graphml(GRAPH, path)
            ET.parse(path)  # raises on malformed XML
            text = path.read_text(encoding="utf-8")
            self.assertIn("graphml", text)
            self.assertIn('edgedefault="directed"', text)

    def test_determinism_build_twice(self):
        with tempfile.TemporaryDirectory() as tmp:
            d1, d2 = Path(tmp) / "a", Path(tmp) / "b"
            g1 = build_graph(PKG)
            g2 = build_graph(PKG)
            export_json(g1, d1 / "graph.json")
            export_graphml(g1, d1 / "graph.graphml")
            export_json(g2, d2 / "graph.json")
            export_graphml(g2, d2 / "graph.graphml")
            self.assertEqual((d1 / "graph.json").read_bytes(),
                             (d2 / "graph.json").read_bytes())
            self.assertEqual((d1 / "graph.graphml").read_bytes(),
                             (d2 / "graph.graphml").read_bytes())
            # And identical to the shipped deliverables.
            self.assertEqual((d1 / "graph.json").read_bytes(),
                             (PKG / "graph" / "graph.json").read_bytes())
            self.assertEqual((d1 / "graph.graphml").read_bytes(),
                             (PKG / "graph" / "graph.graphml").read_bytes())


class TestAdversarialBuilds(unittest.TestCase):
    def _mutate_mapping(self, tmpdir, fn):
        _copy_csvs(tmpdir)
        path = Path(tmpdir) / "california-preview" / "data" / "ca_mappings.csv"
        with open(path, newline="", encoding="utf-8") as fh:
            rows = list(csv.DictReader(fh))
        fn(rows)
        with open(path, "w", newline="", encoding="utf-8") as fh:
            writer = csv.DictWriter(fh, fieldnames=list(rows[0].keys()))
            writer.writeheader()
            writer.writerows(rows)

    def test_missing_requirement_id(self):
        with tempfile.TemporaryDirectory() as tmp:
            def mutate(rows):
                rows[0]["Req_ID"] = "CA-NOPE-1"
            self._mutate_mapping(tmp, mutate)
            with self.assertRaises(BuildError) as ctx:
                build_graph(tmp)
            self.assertIn("CA-NOPE-1", str(ctx.exception))

    def test_duplicate_mapping_edge(self):
        with tempfile.TemporaryDirectory() as tmp:
            def mutate(rows):
                rows.append(dict(rows[0]))
            self._mutate_mapping(tmp, mutate)
            with self.assertRaises(BuildError) as ctx:
                build_graph(tmp)
            self.assertIn("duplicate", str(ctx.exception))

    def test_missing_requirement_row_id(self):
        with tempfile.TemporaryDirectory() as tmp:
            _copy_csvs(tmp)
            path = Path(tmp) / "california-preview" / "data" / "ca_requirements.csv"
            with open(path, newline="", encoding="utf-8") as fh:
                rows = list(csv.DictReader(fh))
            rows[0]["Req_ID"] = ""
            with open(path, "w", newline="", encoding="utf-8") as fh:
                writer = csv.DictWriter(fh, fieldnames=list(rows[0].keys()))
                writer.writeheader()
                writer.writerows(rows)
            with self.assertRaises(BuildError):
                build_graph(tmp)

    def test_full_strength_rejected(self):
        with tempfile.TemporaryDirectory() as tmp:
            def mutate(rows):
                rows[0]["Match_Strength"] = "Full"
            self._mutate_mapping(tmp, mutate)
            with self.assertRaises(BuildError) as ctx:
                build_graph(tmp)
            self.assertIn("Full", str(ctx.exception))


class TestCLI(unittest.TestCase):
    def test_build_cli_no_export(self):
        proc = subprocess.run([sys.executable, "-m", "graph.build", "--no-export"],
                              cwd=PKG, capture_output=True, text=True)
        self.assertEqual(proc.returncode, 0, proc.stderr)
        # Schema v2 (Pass 7): 1145 v1 nodes + 387 assessments + 41
        # responsible parties + 9 change events + 6 findings.
        self.assertIn("nodes: 1588", proc.stdout)

    def test_engine_cli_impact(self):
        proc = subprocess.run(
            [sys.executable, "-m", "graph.engine", "--impact", "CA-SB53-22757-12"],
            cwd=PKG, capture_output=True, text=True)
        self.assertEqual(proc.returncode, 0, proc.stderr)
        self.assertIn("total affected (excluding self): 96", proc.stdout)

    def test_engine_cli_unknown_node_exits_nonzero(self):
        proc = subprocess.run(
            [sys.executable, "-m", "graph.engine", "--impact", "NO-SUCH-NODE"],
            cwd=PKG, capture_output=True, text=True)
        self.assertNotEqual(proc.returncode, 0)


if __name__ == "__main__":
    unittest.main(verbosity=2)


# =============================================================== schema v2
# Pass 7 additions: assessment / responsible_party / change_event /
# finding nodes; ASSESSMENT_OF / APPLIES_TO / AFFECTS / HAS_FINDING
# edges; dependency analysis, conflict detection, provenance chain,
# uncertainty tracking, integrity checks. Existing v1 tests above are
# untouched (except the one CLI node-count literal, updated in place
# for the mandated v2 total).

from collections import Counter  # noqa: E402 - v2 tests use Counter

from graph.engine import (  # noqa: E402 - v2 engine API, appended tests
    check_integrity,
    dependency_analysis,
    detect_conflicts,
    impact_with_uncertainty,
    provenance_chain,
    provenance_summary,
    subrequirements,
    uncertainty_summary,
)

V1_NODES_BY_TYPE = {
    "effective_date": 11, "enforcement_event": 15, "evidence_artifact": 741,
    "framework": 4, "iso_item": 69, "jurisdiction": 4,
    "nist_subcategory": 72, "obligation": 101, "requirement": 101,
    "source": 13, "source_version": 14,
}
V1_EDGES_BY_TYPE = {
    "AFFECTED_BY": 15, "APPLIES_FROM": 101, "DEPENDS_ON": 99,
    "DERIVED_FROM": 288, "EVALUATED_NO_MAPPING": 61, "EVIDENCED_BY": 811,
    "REQUIRES_REVIEW": 89, "SATISFIES_PART": 326, "SUPPORTS": 97,
}


class TestSchemaV2Counts(unittest.TestCase):
    def test_totals(self):
        counts = GRAPH["meta"]["counts"]
        self.assertEqual(counts["nodes"], 1588)
        self.assertEqual(counts["edges"], 2841)

    def test_new_node_types(self):
        by_type = GRAPH["meta"]["counts"]["nodes_by_type"]
        self.assertEqual(by_type["assessment"], 387)
        self.assertEqual(by_type["responsible_party"], 41)
        self.assertEqual(by_type["change_event"], 9)
        self.assertEqual(by_type["finding"], 6)

    def test_new_edge_types(self):
        by_type = GRAPH["meta"]["counts"]["edges_by_type"]
        self.assertEqual(by_type["ASSESSMENT_OF"], 774)
        self.assertEqual(by_type["APPLIES_TO"], 101)
        self.assertEqual(by_type["AFFECTS"], 64)
        self.assertEqual(by_type["HAS_FINDING"], 6)
        self.assertEqual(by_type["DERIVED_FROM"], 297)

    def test_meta_schema_version(self):
        meta = GRAPH["meta"]
        self.assertEqual(meta["schema_version"], "2")
        # The package graph version is unchanged (same CSV bytes):
        # schema v2 is a schema change, not a re-release of the data.
        self.assertEqual(meta["version"], "6.0.0")
        self.assertTrue(meta["graph_version"].startswith("6.0.0+2026-12-04+"))
        self.assertEqual(meta["graph_version"],
                         "6.0.0+2026-12-04+8e7eeda36959bbd7fd9ec8b20a280ad46c1f4e70e21d8622209e1b9887de967f")

    def test_v1_node_and_edge_types_unchanged(self):
        by_type = GRAPH["meta"]["counts"]["nodes_by_type"]
        for ntype, want in V1_NODES_BY_TYPE.items():
            self.assertEqual(by_type[ntype], want, ntype)
        edge_type = GRAPH["meta"]["counts"]["edges_by_type"]
        for etype, want in V1_EDGES_BY_TYPE.items():
            # DERIVED_FROM grows by the 9 change_event edges; the v1
            # DERIVED_FROM edges themselves are unchanged (see
            # TestBackwardCompatibility).
            if etype == "DERIVED_FROM":
                continue
            self.assertEqual(edge_type[etype], want, etype)


class TestAssessmentNodes(unittest.TestCase):
    def _assessments(self):
        return [n for n in GRAPH["nodes"] if n["type"] == "assessment"]

    def test_one_per_mapping_row(self):
        self.assertEqual(len(self._assessments()), 387)
        mapping_pairs = {(e["source"][4:], e["target"]) for e in EDGES
                         if e["type"] in ("SATISFIES_PART", "EVALUATED_NO_MAPPING")}
        assess_pairs = {(n["control_id"], n["requirement"])
                        for n in self._assessments()}
        self.assertEqual(assess_pairs, mapping_pairs)

    def test_assessment_fields_match_mapping_edge(self):
        edges = {(e["source"][4:], e["target"]): e for e in EDGES
                 if e["type"] in ("SATISFIES_PART", "EVALUATED_NO_MAPPING")}
        for node in self._assessments():
            edge = edges[(node["control_id"], node["requirement"])]
            self.assertEqual(node["match_strength"], edge["match_strength"])
            self.assertEqual(node["confidence"], edge["confidence"])
            self.assertEqual(node["gap"], edge["gap"])
            self.assertEqual(node["rationale"], edge["rationale"])
            self.assertEqual(node["source_url"], edge["source_url"])
            self.assertEqual(node["framework"], edge["framework"])

    def test_strengths_and_reviewed_rows(self):
        strengths = Counter(n["match_strength"] for n in self._assessments())
        self.assertEqual(strengths, {"Partial": 326, "None": 61})
        reviewed = [n for n in self._assessments() if n["reviewer"]]
        self.assertEqual(len(reviewed), 28)
        self.assertTrue(all(n["reviewer"] == "Johnathan Payne"
                            for n in reviewed))
        self.assertTrue(all(n["last_reviewed"] == "2026-12-02"
                            for n in reviewed))
        # Unreviewed rows carry the attributes as empty strings, never
        # a placeholder reviewer.
        self.assertTrue(all("reviewer" in n and "last_reviewed" in n
                            for n in self._assessments()))

    def test_each_assessment_has_two_assessment_of_edges(self):
        counts = Counter(e["source"] for e in EDGES
                         if e["type"] == "ASSESSMENT_OF")
        for node in self._assessments():
            self.assertEqual(counts[node["id"]], 2)
            targets = {e["target"] for e in EDGES
                       if e["type"] == "ASSESSMENT_OF"
                       and e["source"] == node["id"]}
            self.assertEqual(targets, {node["requirement"],
                                       f"iso-{node['control_id']}"})


class TestResponsibleParties(unittest.TestCase):
    def _parties(self):
        return [n for n in GRAPH["nodes"] if n["type"] == "responsible_party"]

    def test_distinct_applies_to_values(self):
        self.assertEqual(len(self._parties()), 41)
        total = sum(n["requirement_count"] for n in self._parties())
        self.assertEqual(total, 101)

    def test_largest_party_is_all_ai_actors(self):
        party = next(n for n in self._parties()
                     if n["text"].startswith("All AI actors"))
        self.assertEqual(party["requirement_count"], 37)
        self.assertEqual(party["frameworks"], ["NIST"])

    def test_every_requirement_has_exactly_one_applies_to(self):
        counts = Counter(e["source"] for e in EDGES
                         if e["type"] == "APPLIES_TO")
        reqs = [n for n in GRAPH["nodes"] if n["type"] == "requirement"]
        self.assertEqual(len(counts), 101)
        for req in reqs:
            self.assertEqual(counts[req["id"]], 1)
        # The party's requirement_count matches the edge count.
        party_counts = Counter(e["target"] for e in EDGES
                               if e["type"] == "APPLIES_TO")
        for party in self._parties():
            self.assertEqual(party_counts[party["id"]],
                             party["requirement_count"])


class TestChangeEvents(unittest.TestCase):
    def _events(self):
        return [n for n in GRAPH["nodes"] if n["type"] == "change_event"]

    def test_nine_trigger_dated_items(self):
        self.assertEqual(len(self._events()), 9)
        got = {n["item_id"]: n["trigger_date"] for n in self._events()}
        want = {item["item_id"]: item["trigger_date"]
                for item in schema.CHANGE_EVENTS}
        self.assertEqual(got, want)

    def test_affects_edges_match_attribution(self):
        self.assertEqual(
            sum(1 for e in EDGES if e["type"] == "AFFECTS"), 64)
        for event in self._events():
            targets = sorted(e["target"] for e in EDGES
                             if e["type"] == "AFFECTS"
                             and e["source"] == event["id"])
            item = next(i for i in schema.CHANGE_EVENTS
                        if i["item_id"] == event["item_id"])
            self.assertEqual(targets, sorted(item["requirements"]))

    def test_each_change_event_derives_from_its_enforcement_event(self):
        for event in self._events():
            links = [e for e in EDGES
                     if e["type"] == "DERIVED_FROM"
                     and e["source"] == event["id"]]
            self.assertEqual(len(links), 1)
            self.assertEqual(links[0]["target"], event["item_id"])
        # The CO PI-motion deadline event affects exactly one requirement.
        targets = [e["target"] for e in EDGES
                   if e["type"] == "AFFECTS" and e["source"] == "chg-CO-U-02"]
        self.assertEqual(targets, ["CO-SB26189-1706"])


class TestFindingNodes(unittest.TestCase):
    def _findings(self):
        return [n for n in GRAPH["nodes"] if n["type"] == "finding"]

    def test_six_findings_all_one_kind(self):
        self.assertEqual(len(self._findings()), 6)
        kinds = Counter(n["kind"] for n in self._findings())
        self.assertEqual(kinds, {"none_strength_substantive_evidence": 6})

    def test_findings_link_to_assessments(self):
        assessments = {n["id"] for n in GRAPH["nodes"]
                       if n["type"] == "assessment"}
        for node in self._findings():
            self.assertIn(node["assessment"], assessments)
            self.assertEqual(node["strength"], "None")
            self.assertTrue(node["reason"])
            self.assertTrue(node["evidence"])
            self.assertEqual(
                node["detector"],
                "gap-contradiction (algorithms/contradiction.py)")
            links = [e for e in EDGES
                     if e["type"] == "HAS_FINDING"
                     and e["target"] == node["id"]]
            self.assertEqual(len(links), 1)
            self.assertEqual(links[0]["source"], node["assessment"])

    def test_no_conflicts_with_edges(self):
        # Findings are review items, not confirmed conflicts.
        self.assertEqual(
            sum(1 for e in EDGES if e["type"] == "CONFLICTS_WITH"), 0)

    def test_flagged_rows_are_the_expected_six(self):
        got = sorted(n["row_id"] for n in self._findings())
        self.assertEqual(got, [
            "CA-AB2013-3111 x A.8.2",
            "CA-FEHA-11009 x 6.1.4",
            "CA-SB53-22757-12 x 6.2",
            "CA-SB53-22757-12 x 6.3",
            "CA-SB947-1522 x 9.3.3",
            "CA-SB947-1524 x 9.3.3",
        ])


class TestConflictDetection(unittest.TestCase):
    def test_recomputed_findings_match_graph_nodes(self):
        result = detect_conflicts(GRAPH)
        self.assertEqual(result["count"], 6)
        self.assertEqual(result["by_kind"],
                         {"none_strength_substantive_evidence": 6})
        graph_finding_ids = {n["id"] for n in GRAPH["nodes"]
                             if n["type"] == "finding"}
        recomputed_ids = {f["finding_node"] for f in result["findings"]}
        self.assertEqual(recomputed_ids, graph_finding_ids)
        for finding in result["findings"]:
            self.assertIn(finding["assessment"],
                          {n["id"] for n in GRAPH["nodes"]
                           if n["type"] == "assessment"})

    def test_detector_runs_from_graph_alone(self):
        # Strip nothing: the detector reads only assessment nodes.
        result = detect_conflicts({"nodes": GRAPH["nodes"], "edges": [],
                                   "meta": {}})
        self.assertEqual(result["count"], 6)


class TestDependencyAnalysis(unittest.TestCase):
    def test_upstream_requirement(self):
        rep = dependency_analysis(GRAPH, "CA-SB53-22757-12")
        self.assertEqual(rep["direction"], "upstream")
        hop1 = rep["by_hop"]["1"]
        self.assertIn("obl-CA-SB53-22757-12", hop1["obligation"])
        self.assertIn("fw-ca", hop1["framework"])
        self.assertEqual(len(hop1["source"]), 1)

    def test_downstream_requirement_is_its_assessments(self):
        rep = dependency_analysis(GRAPH, "CA-SB53-22757-12",
                                  direction="downstream")
        self.assertEqual(rep["total"], 31)
        self.assertEqual(set(rep["by_type"]), {"assessment"})

    def test_upstream_iso_item(self):
        rep = dependency_analysis(GRAPH, "iso-9.1", direction="upstream")
        self.assertEqual(rep["total"], 0)

    def test_downstream_iso_item_is_its_assessments(self):
        # Dependency edges point assessment -> iso_item, so downstream
        # of an ISO item is the assessments that evaluate it (15 for
        # 9.1). Requirements are reached from an ISO item via impact()
        # over the mapping subgraph, not via dependency traversal.
        rep = dependency_analysis(GRAPH, "iso-9.1", direction="downstream")
        self.assertEqual(rep["total"], 15)
        self.assertEqual(rep["by_type"], {"assessment": 15})
        self.assertEqual(set(rep["by_hop"]), {"0", "1"})

    def test_max_depth_respected(self):
        rep = dependency_analysis(GRAPH, "CA-SB53-22757-12",
                                  direction="downstream", max_depth=1)
        self.assertEqual(set(rep["by_hop"]), {"0", "1"})
        self.assertEqual(rep["total"], 31)

    def test_unknown_node_and_direction(self):
        with self.assertRaises(ValueError):
            dependency_analysis(GRAPH, "NO-SUCH-NODE")
        with self.assertRaises(ValueError):
            dependency_analysis(GRAPH, "CA-SB53-22757-12",
                                direction="sideways")


class TestSubrequirements(unittest.TestCase):
    def test_single_subcategory(self):
        self.assertEqual(subrequirements(GRAPH, "NIST-GOVERN-1-1"),
                         ["nist-GOVERN-1.1"])

    def test_range_requirement_groups_several(self):
        self.assertEqual(subrequirements(GRAPH, "NIST-GOVERN-1-3-4"),
                         ["nist-GOVERN-1.3", "nist-GOVERN-1.4"])
        self.assertEqual(subrequirements(GRAPH, "NIST-MEASURE-2-12-13"),
                         ["nist-MEASURE-2.12", "nist-MEASURE-2.13"])

    def test_non_nist_requirement_has_none(self):
        self.assertEqual(subrequirements(GRAPH, "CA-SB53-22757-12"), [])
        self.assertEqual(subrequirements(GRAPH, "EU-AIA-ART17"), [])

    def test_errors(self):
        with self.assertRaises(ValueError):
            subrequirements(GRAPH, "NO-SUCH-NODE")
        with self.assertRaises(ValueError):
            subrequirements(GRAPH, "iso-9.1")


class TestProvenanceChainAndSummary(unittest.TestCase):
    def test_chain_reaches_source(self):
        chain = provenance_chain(GRAPH, "CA-SB53-22757-12")
        ids = [entry["id"] for entry in chain["chain"]]
        self.assertEqual(ids[0], "CA-SB53-22757-12")
        self.assertEqual(len(chain["chain"]), 5)
        self.assertEqual(len(chain["sources_reached"]), 1)
        self.assertEqual(chain["chain"][0]["hop"], 0)
        for entry in chain["chain"]:
            self.assertIn("source_file", entry["provenance"])
            self.assertIn("ref", entry["provenance"])

    def test_chain_from_assessment_reaches_mapping_row(self):
        aid = next(n["id"] for n in GRAPH["nodes"]
                   if n["type"] == "assessment"
                   and n["requirement"] == "CA-SB53-22757-12"
                   and n["control_id"] == "A.2.2")
        chain = provenance_chain(GRAPH, aid)
        ids = [entry["id"] for entry in chain["chain"]]
        self.assertIn("CA-SB53-22757-12", ids)
        self.assertIn("iso-A.2.2", ids)

    def test_chain_unknown_node(self):
        with self.assertRaises(ValueError):
            provenance_chain(GRAPH, "NO-SUCH-NODE")

    def test_summary_covers_everything(self):
        summary = provenance_summary(GRAPH)
        self.assertEqual(summary["nodes_missing_provenance"], 0)
        self.assertEqual(summary["edges_missing_provenance"], 0)
        self.assertEqual(sum(summary["nodes_by_source_file"].values()), 1588)
        self.assertEqual(sum(summary["edges_by_source_file"].values()), 2841)
        # The detector is a provenance source for exactly 6 edges.
        self.assertEqual(
            summary["edges_by_source_file"]["algorithms/contradiction.py"], 6)


class TestUncertainty(unittest.TestCase):
    def test_summary_counts(self):
        unc = uncertainty_summary(GRAPH)
        self.assertEqual(unc["mapping_edges_by_confidence"],
                         {"High": 238, "Medium": 149})
        self.assertEqual(unc["assessments_by_confidence"],
                         {"High": 238, "Medium": 149})
        self.assertEqual(len(unc["requirements_all_high"]), 64)
        self.assertEqual(len(unc["requirements_all_medium"]), 31)
        self.assertEqual(unc["requirements_mixed"], [])
        self.assertEqual(unc["requirements_unmapped"],
                         sorted(schema.BY_DESIGN_ORPHANS))
        self.assertEqual(unc["findings_by_kind"],
                         {"none_strength_substantive_evidence": 6})
        self.assertAlmostEqual(unc["medium_share"], 149 / 387)

    def test_summary_partitions_all_requirements(self):
        unc = uncertainty_summary(GRAPH)
        total = (len(unc["requirements_all_high"])
                 + len(unc["requirements_all_medium"])
                 + len(unc["requirements_mixed"])
                 + len(unc["requirements_unmapped"]))
        self.assertEqual(total, 101)

    def test_impact_with_uncertainty_sb53(self):
        rep = impact_with_uncertainty(GRAPH, "CA-SB53-22757-12")
        self.assertEqual(rep["total_affected"], 96)
        self.assertEqual(rep["uncertainty"]["hop1_medium"], [])
        self.assertEqual(len(rep["uncertainty"]["hop1_high"]), 31)
        self.assertEqual(
            len(rep["uncertainty"]["hop2_requirements_all_medium"]), 22)
        self.assertEqual(
            rep["uncertainty"]["hop2_requirements_any_medium"],
            rep["uncertainty"]["hop2_requirements_all_medium"])

    def test_impact_with_uncertainty_unmapped(self):
        rep = impact_with_uncertainty(GRAPH, "CA-SB947-1520")
        self.assertEqual(rep["total_affected"], 0)
        self.assertEqual(rep["uncertainty"]["hop1_medium"], [])
        self.assertEqual(rep["uncertainty"]["hop1_high"], [])
        self.assertEqual(rep["uncertainty"]["hop2_requirements_all_medium"], [])


class TestIntegrity(unittest.TestCase):
    def test_real_graph_is_ok(self):
        result = check_integrity(GRAPH)
        self.assertTrue(result["ok"])
        self.assertEqual(result["schema_version"], "2")
        checks = result["checks"]
        self.assertEqual(checks["validation_errors"], [])
        self.assertEqual(checks["cycles"]["count"], 0)
        self.assertTrue(checks["assessments"]["mapping_edge_match"])
        self.assertTrue(checks["findings"]["detector_match"])
        self.assertEqual(checks["findings"]["detector_recomputed"], 6)

    def test_missing_assessment_fails(self):
        g = copy.deepcopy(GRAPH)
        g["nodes"] = [n for n in g["nodes"]
                      if not (n["type"] == "assessment"
                              and n["control_id"] == "A.2.2"
                              and n["requirement"] == "CA-SB53-22757-12")]
        self.assertFalse(check_integrity(g)["ok"])

    def test_missing_applies_to_edge_fails(self):
        g = copy.deepcopy(GRAPH)
        g["edges"] = [e for e in g["edges"]
                      if not (e["type"] == "APPLIES_TO"
                              and e["source"] == "CA-SB53-22757-12")]
        result = check_integrity(g)
        self.assertFalse(result["ok"])
        self.assertFalse(result["checks"]["responsible_parties"]
                         ["each_requirement_has_one_applies_to"])

    def test_missing_finding_fails(self):
        g = copy.deepcopy(GRAPH)
        g["nodes"] = [n for n in g["nodes"] if n["type"] != "finding"
                      or n["row_id"] != "CA-SB53-22757-12 x 6.2"]
        result = check_integrity(g)
        self.assertFalse(result["ok"])
        self.assertEqual(result["checks"]["findings"]["count"], 5)
        self.assertFalse(result["checks"]["findings"]["detector_match"])

    def test_missing_change_event_fails(self):
        g = copy.deepcopy(GRAPH)
        g["nodes"] = [n for n in g["nodes"] if n["id"] != "chg-CO-U-02"]
        self.assertFalse(check_integrity(g)["ok"])


class TestBackwardCompatibility(unittest.TestCase):
    def test_node_link_structure_unchanged(self):
        self.assertEqual(sorted(GRAPH.keys()), ["edges", "meta", "nodes"])
        for node in GRAPH["nodes"]:
            self.assertIn("id", node)
            self.assertIn("type", node)
            self.assertIn("label", node)
            self.assertIn("provenance", node)
        for edge in GRAPH["edges"]:
            self.assertIn("id", edge)
            self.assertIn("source", edge)
            self.assertIn("target", edge)
            self.assertIn("type", edge)
            self.assertIn("provenance", edge)
            self.assertIn("evidence", edge)

    def test_v1_mapping_edges_unchanged(self):
        # The v1 verdict edges keep their meaning and attributes.
        edge = next(e for e in EDGES
                    if e["type"] == "SATISFIES_PART"
                    and e["target"] == "CA-SB53-22757-12"
                    and e["source"] == "iso-A.2.2")
        self.assertEqual(edge["match_strength"], "Partial")
        self.assertEqual(edge["confidence"], "High")
        self.assertTrue(edge["gap"])
        self.assertTrue(edge["rationale"])

    def test_graph_loads_from_json_and_graphml(self):
        with tempfile.TemporaryDirectory() as tmp:
            jpath = Path(tmp) / "g.json"
            xpath = Path(tmp) / "g.graphml"
            export_json(GRAPH, jpath)
            export_graphml(GRAPH, xpath)
            self.assertEqual(load_json(jpath), GRAPH)
            back = load_graphml(xpath)
            self.assertEqual(sorted(back["nodes"], key=lambda n: n["id"]),
                             sorted(GRAPH["nodes"], key=lambda n: n["id"]))
            self.assertEqual(sorted(back["edges"], key=lambda e: e["id"]),
                             sorted(GRAPH["edges"], key=lambda e: e["id"]))

    def test_edge_ids_are_positional_not_stable(self):
        # Edge ids are assigned after the deterministic sort, so a v2
        # edge id is NOT a stable identifier across schema versions;
        # consumers must key on (source, type, target). Assert the
        # ids are at least dense and sequential.
        ids = sorted(e["id"] for e in EDGES)
        self.assertEqual(ids, [f"e{i:05d}" for i in range(len(EDGES))])


class TestCLIV2(unittest.TestCase):
    def _run_engine(self, *args):
        return subprocess.run(
            [sys.executable, "-m", "graph.engine", *args],
            cwd=PKG, capture_output=True, text=True)

    def test_integrity_cli(self):
        proc = self._run_engine("--integrity")
        self.assertEqual(proc.returncode, 0, proc.stderr)
        self.assertIn("Integrity: OK (schema v2)", proc.stdout)

    def test_conflicts_cli(self):
        proc = self._run_engine("--conflicts")
        self.assertEqual(proc.returncode, 0, proc.stderr)
        self.assertIn("Contradiction-detector findings: 6", proc.stdout)

    def test_uncertainty_cli(self):
        proc = self._run_engine("--uncertainty")
        self.assertEqual(proc.returncode, 0, proc.stderr)
        self.assertIn("Requirements all-High: 64, all-Medium: 31", proc.stdout)

    def test_dependencies_cli(self):
        proc = self._run_engine("--dependencies", "CA-SB53-22757-12",
                                "--direction", "downstream")
        self.assertEqual(proc.returncode, 0, proc.stderr)
        self.assertIn("total (excluding self): 31", proc.stdout)

    def test_dependencies_cli_unknown_node_exits_nonzero(self):
        proc = self._run_engine("--dependencies", "NO-SUCH-NODE")
        self.assertNotEqual(proc.returncode, 0)

    def test_subrequirements_cli(self):
        proc = self._run_engine("--subrequirements", "NIST-GOVERN-1-3-4")
        self.assertEqual(proc.returncode, 0, proc.stderr)
        self.assertIn("nist-GOVERN-1.3, nist-GOVERN-1.4", proc.stdout)

    def test_provenance_chain_cli(self):
        proc = self._run_engine("--provenance-chain", "CA-SB53-22757-12")
        self.assertEqual(proc.returncode, 0, proc.stderr)
        self.assertIn("sources reached: ['source-a5d6900e775b']", proc.stdout)
