"""Graph integrity regression tests (Pass 7.2, Phase 8).

Stdlib unittest only, no network. Recomputes every count from the
files on disk (nothing is copied from the Pass 7.1 report) and checks
the eleven Phase 8 integrity properties against the shipped graphs:

* ``graph/graph.json`` + ``graph/graph.graphml`` — Pass 7 base graph
  (schema v2), 1,588 nodes / 2,841 edges;
* ``pqc/graph/combined_graph.json`` — base + PQC fragment,
  1,612 nodes / 2,886 edges;
* ``pqc/graph/pqc_nodes.json`` + ``pqc/graph/pqc_edges.json`` —
  the PQC fragment, 24 nodes / 45 edges.

Two known findings are encoded explicitly so the suite guards
against NEW defects while documenting the open ones (see
PASS72_GRAPH_INTEGRITY_REPORT.md):

* D-2 (FIXED in Pass 7.2 by the coordinator): the combined graph
  used to have exactly one degree-0 orphan,
  ``pqc-std-hqc-selection`` — the HQC selection-announcement standard
  node had no edges. The fix added a new proposed edge type
  ``SELECTS`` (standard → algorithm) and the edge ``pqce044``
  (``pqc-std-hqc-selection`` → ``ALG-PQ-07``).
  ``test_combined_has_no_degree_zero_orphans`` now asserts zero
  orphans.
* D-1 (FIXED in Phase 8): the shipped combined graph's
  ``meta["counts"]`` used to carry the BASE counts (1,588 / 2,841)
  while the file held 1,612 / 2,885. ``test_combined_meta_counts``
  is the regression test for that fix.

Run from the package root::

    python3 -m unittest discover -s tests -v
"""

import csv
import hashlib
import json
import unittest
import xml.etree.ElementTree as ET
from collections import Counter, defaultdict
from pathlib import Path

PKG = Path(__file__).resolve().parent.parent

import sys
sys.path.insert(0, str(PKG))

from graph import schema  # noqa: E402

BASE_PATH = PKG / "graph" / "graph.json"
BASE_GRAPHML_PATH = PKG / "graph" / "graph.graphml"
COMBINED_PATH = PKG / "pqc" / "graph" / "combined_graph.json"
FRAG_NODES_PATH = PKG / "pqc" / "graph" / "pqc_nodes.json"
FRAG_EDGES_PATH = PKG / "pqc" / "graph" / "pqc_edges.json"
BASELINE_PATH = PKG / "PASS72_BASELINE_HASHES.json"

# Proposed schema-v3 types for the PQC fragment (see
# pqc/graph/GRAPH_INTEGRATION.md). They are NOT schema-v2 types.
PQC_NODE_TYPES = ("pqc_algorithm", "pqc_standard", "pqc_category")
PQC_EDGE_TYPES = ("STANDARDIZES", "APPROVES", "EXCLUDES", "REPLACES",
                  "BACKUP_FOR", "IN_CATEGORY", "DEPRECATES", "SELECTS")
# Proposed edge direction (source node type, target node type).
PQC_EDGE_DIRECTION = {
    "STANDARDIZES": ("pqc_standard", "pqc_algorithm"),
    "APPROVES": ("pqc_standard", "pqc_algorithm"),
    "EXCLUDES": ("pqc_standard", "pqc_algorithm"),
    "REPLACES": ("pqc_algorithm", "pqc_algorithm"),
    "BACKUP_FOR": ("pqc_algorithm", "pqc_algorithm"),
    "IN_CATEGORY": ("pqc_algorithm", "pqc_category"),
    "DEPRECATES": ("pqc_standard", "pqc_algorithm"),
    "SELECTS": ("pqc_standard", "pqc_algorithm"),
}
PQC_FRAGMENT_NODE_ATTRS = {
    "pqc_algorithm": ("id", "type", "label", "provenance", "function",
                      "status", "quantum_resistant"),
    "pqc_standard": ("id", "type", "label", "provenance", "title",
                     "publisher", "status", "status_date"),
    "pqc_category": ("id", "type", "label", "provenance", "description"),
}

# Defect D-2 (FIXED in Pass 7.2 by the coordinator): the combined
# graph used to have exactly one degree-0 orphan,
# ``pqc-std-hqc-selection``. The fix added proposed edge type
# SELECTS and edge pqce044 (pqc-std-hqc-selection -> ALG-PQ-07);
# the combined graph now has zero orphans.


def _load(path):
    return json.loads(Path(path).read_text(encoding="utf-8"))


def _sha256(path):
    return hashlib.sha256(Path(path).read_bytes()).hexdigest()


def _degree(graph):
    deg = Counter()
    for edge in graph["edges"]:
        deg[edge["source"]] += 1
        deg[edge["target"]] += 1
    return deg


class TestGraphCounts(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.base = _load(BASE_PATH)
        cls.combined = _load(COMBINED_PATH)
        cls.frag_nodes = _load(FRAG_NODES_PATH)
        cls.frag_edges = _load(FRAG_EDGES_PATH)

    def test_base_counts(self):
        self.assertEqual(len(self.base["nodes"]), 1588)
        self.assertEqual(len(self.base["edges"]), 2841)

    def test_combined_counts(self):
        self.assertEqual(len(self.combined["nodes"]), 1612)
        self.assertEqual(len(self.combined["edges"]), 2886)

    def test_fragment_counts(self):
        self.assertEqual(len(self.frag_nodes["nodes"]), 24)
        self.assertEqual(len(self.frag_edges["edges"]), 45)
        self.assertEqual(
            Counter(n["type"] for n in self.frag_nodes["nodes"]),
            {"pqc_algorithm": 14, "pqc_standard": 8, "pqc_category": 2})
        self.assertEqual(
            Counter(e["type"] for e in self.frag_edges["edges"]),
            {"STANDARDIZES": 6, "APPROVES": 4, "EXCLUDES": 1,
             "REPLACES": 10, "BACKUP_FOR": 2, "IN_CATEGORY": 14,
             "DEPRECATES": 7, "SELECTS": 1})

    def test_combined_is_base_plus_fragment(self):
        self.assertEqual(len(self.combined["nodes"]),
                         len(self.base["nodes"])
                         + len(self.frag_nodes["nodes"]))
        self.assertEqual(len(self.combined["edges"]),
                         len(self.base["edges"])
                         + len(self.frag_edges["edges"]))

    def test_base_meta_counts_agree_with_file(self):
        counts = self.base["meta"]["counts"]
        self.assertEqual(counts["nodes"], len(self.base["nodes"]))
        self.assertEqual(counts["edges"], len(self.base["edges"]))
        self.assertEqual(counts["nodes_by_type"],
                         dict(Counter(n["type"]
                                      for n in self.base["nodes"])))
        self.assertEqual(counts["edges_by_type"],
                         dict(Counter(e["type"]
                                      for e in self.base["edges"])))

    def test_combined_meta_counts_agree_with_file(self):
        # Regression test for Phase 8 defect D-1: the Pass 7.1 build
        # copied base meta verbatim, so the combined graph claimed
        # 1,588 nodes / 2,841 edges while holding 1,612 / 2,885.
        counts = self.combined["meta"]["counts"]
        self.assertEqual(counts["nodes"], len(self.combined["nodes"]))
        self.assertEqual(counts["edges"], len(self.combined["edges"]))
        self.assertEqual(counts["nodes_by_type"],
                         dict(Counter(n["type"]
                                      for n in self.combined["nodes"])))
        self.assertEqual(counts["edges_by_type"],
                         dict(Counter(e["type"]
                                      for e in self.combined["edges"])))
        # The base totals stay recoverable in the fragment block.
        self.assertEqual(
            self.combined["meta"]["pqc_fragment"]["base_counts"]["nodes"],
            1588)
        self.assertEqual(
            self.combined["meta"]["pqc_fragment"]["base_counts"]["edges"],
            2841)

    def test_schema_expected_totals(self):
        self.assertEqual(len(self.base["nodes"]),
                         schema.EXPECTED_V2["nodes_total"])
        self.assertEqual(len(self.base["edges"]),
                         schema.EXPECTED_V2["edges_total"])
        by_type = Counter(e["type"] for e in self.base["edges"])
        for etype, expected in schema.EXPECTED_V2["edges_by_type_v2"].items():
            self.assertEqual(by_type[etype], expected, etype)
        nodes_by_type = Counter(n["type"] for n in self.base["nodes"])
        self.assertEqual(nodes_by_type["assessment"],
                         schema.EXPECTED_V2["assessments"])
        self.assertEqual(nodes_by_type["responsible_party"],
                         schema.EXPECTED_V2["responsible_parties"])
        self.assertEqual(nodes_by_type["change_event"],
                         schema.EXPECTED_V2["change_events"])
        self.assertEqual(nodes_by_type["finding"],
                         schema.EXPECTED_V2["findings"])


class TestBaseGraphByteIdentity(unittest.TestCase):
    """The Pass 7 base graph must be byte-identical to the Pass 7.1
    baseline unless a demonstrated defect required a correction
    (none did in Phase 8)."""

    def test_base_graph_files_match_baseline_hashes(self):
        baseline = {entry["path"]: entry["sha256"]
                    for entry in json.loads(
                        BASELINE_PATH.read_text(encoding="utf-8"))}
        for rel in ("graph/graph.json", "graph/graph.graphml"):
            with self.subTest(path=rel):
                self.assertEqual(_sha256(PKG / rel), baseline[rel])


class TestIdentifiersAndReferentialIntegrity(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.base = _load(BASE_PATH)
        cls.combined = _load(COMBINED_PATH)

    def test_unique_node_ids(self):
        for name, graph in (("base", self.base),
                            ("combined", self.combined)):
            with self.subTest(graph=name):
                ids = [n["id"] for n in graph["nodes"]]
                self.assertEqual(len(set(ids)), len(ids))

    def test_unique_edge_ids(self):
        for name, graph in (("base", self.base),
                            ("combined", self.combined)):
            with self.subTest(graph=name):
                ids = [e["id"] for e in graph["edges"]]
                self.assertEqual(len(set(ids)), len(ids))

    def test_node_and_edge_ids_disjoint(self):
        for name, graph in (("base", self.base),
                            ("combined", self.combined)):
            with self.subTest(graph=name):
                node_ids = {n["id"] for n in graph["nodes"]}
                edge_ids = {e["id"] for e in graph["edges"]}
                self.assertFalse(node_ids & edge_ids)

    def test_every_edge_endpoint_exists(self):
        for name, graph in (("base", self.base),
                            ("combined", self.combined)):
            with self.subTest(graph=name):
                node_ids = {n["id"] for n in graph["nodes"]}
                dangling = [e["id"] for e in graph["edges"]
                            if e["source"] not in node_ids
                            or e["target"] not in node_ids]
                self.assertEqual(dangling, [])

    def test_no_duplicate_source_type_target_triples(self):
        for name, graph in (("base", self.base),
                            ("combined", self.combined)):
            with self.subTest(graph=name):
                triples = Counter((e["source"], e["type"], e["target"])
                                  for e in graph["edges"])
                self.assertEqual([t for t, c in triples.items() if c > 1],
                                 [])

    def test_no_self_loops(self):
        for name, graph in (("base", self.base),
                            ("combined", self.combined)):
            with self.subTest(graph=name):
                self.assertEqual([e["id"] for e in graph["edges"]
                                  if e["source"] == e["target"]], [])


class TestTypeConsistency(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.base = _load(BASE_PATH)
        cls.combined = _load(COMBINED_PATH)
        cls.frag_nodes = _load(FRAG_NODES_PATH)
        cls.frag_edges = _load(FRAG_EDGES_PATH)

    def test_base_node_types_are_schema_v2_types(self):
        bad = [n["id"] for n in self.base["nodes"]
               if n["type"] not in set(schema.NODE_TYPES)]
        self.assertEqual(bad, [])

    def test_combined_node_types_are_schema_v2_or_proposed_pqc(self):
        allowed = set(schema.NODE_TYPES) | set(PQC_NODE_TYPES)
        bad = [n["id"] for n in self.combined["nodes"]
               if n["type"] not in allowed]
        self.assertEqual(bad, [])

    def test_base_node_required_attributes(self):
        missing = [(n["id"], attr)
                   for n in self.base["nodes"]
                   for attr in schema.REQUIRED_NODE_ATTRS.get(n["type"], ())
                   if attr not in n]
        self.assertEqual(missing, [])

    def test_fragment_node_required_attributes(self):
        missing = [(n["id"], attr)
                   for n in self.frag_nodes["nodes"]
                   for attr in PQC_FRAGMENT_NODE_ATTRS[n["type"]]
                   if attr not in n]
        self.assertEqual(missing, [])

    def test_every_node_carries_provenance(self):
        for name, graph in (("base", self.base),
                            ("combined", self.combined)):
            with self.subTest(graph=name):
                bad = [n["id"] for n in graph["nodes"]
                       if not (n.get("provenance") or {}).get("source_file")
                       or not (n.get("provenance") or {}).get("ref")]
                self.assertEqual(bad, [])

    def test_base_edge_types_are_schema_v2_types(self):
        bad = [e["id"] for e in self.base["edges"]
               if e["type"] not in set(schema.EDGE_TYPES)]
        self.assertEqual(bad, [])

    def test_combined_edge_types_are_schema_v2_or_proposed_pqc(self):
        allowed = set(schema.EDGE_TYPES) | set(PQC_EDGE_TYPES)
        bad = [e["id"] for e in self.combined["edges"]
               if e["type"] not in allowed]
        self.assertEqual(bad, [])

    def test_every_edge_carries_provenance_and_evidence(self):
        for name, graph in (("base", self.base),
                            ("combined", self.combined)):
            with self.subTest(graph=name):
                bad_prov = [e["id"] for e in graph["edges"]
                            if not (e.get("provenance") or {}).get(
                                "source_file")
                            or not (e.get("provenance") or {}).get("ref")]
                self.assertEqual(bad_prov, [])
                self.assertEqual([e["id"] for e in graph["edges"]
                                  if "evidence" not in e], [])


class TestDirectionality(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.base = _load(BASE_PATH)
        cls.frag_nodes = _load(FRAG_NODES_PATH)
        cls.frag_edges = _load(FRAG_EDGES_PATH)

    def test_base_edges_match_allowed_triples(self):
        node_type = {n["id"]: n["type"] for n in self.base["nodes"]}
        bad = [(e["id"], node_type.get(e["source"]), e["type"],
                node_type.get(e["target"]))
               for e in self.base["edges"]
               if (node_type.get(e["source"]), e["type"],
                   node_type.get(e["target"])) not in schema.ALLOWED_EDGES]
        self.assertEqual(bad, [])

    def test_fragment_edges_match_proposed_direction(self):
        node_type = {n["id"]: n["type"]
                     for n in self.frag_nodes["nodes"]}
        bad = [(e["id"], node_type.get(e["source"]), e["type"],
                node_type.get(e["target"]))
               for e in self.frag_edges["edges"]
               if PQC_EDGE_DIRECTION.get(e["type"])
               != (node_type.get(e["source"]),
                   node_type.get(e["target"]))]
        self.assertEqual(bad, [])

    def test_dependency_edge_targets_exist(self):
        node_ids = {n["id"] for n in self.base["nodes"]}
        bad = [e["id"] for e in self.base["edges"]
               if e["type"] in schema.DEPENDENCY_EDGE_TYPES
               and e["target"] not in node_ids]
        self.assertEqual(bad, [])


class TestMissingRelationshipsAndOrphans(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.base = _load(BASE_PATH)
        cls.combined = _load(COMBINED_PATH)
        cls.by_type = defaultdict(list)
        for node in cls.base["nodes"]:
            cls.by_type[node["type"]].append(node["id"])
        cls.out_edges = defaultdict(list)
        cls.in_edges = defaultdict(list)
        for edge in cls.base["edges"]:
            cls.out_edges[edge["source"]].append(edge)
            cls.in_edges[edge["target"]].append(edge)
        cls.node_type = {n["id"]: n["type"] for n in cls.base["nodes"]}

    def test_base_has_no_degree_zero_orphans(self):
        deg = _degree(self.base)
        orphans = sorted(n["id"] for n in self.base["nodes"]
                         if deg[n["id"]] == 0)
        self.assertEqual(orphans, [])

    def test_combined_has_no_degree_zero_orphans(self):
        # Defect D-2 (FIXED in Pass 7.2): pqc-std-hqc-selection used
        # to have no edges. Edge pqce044 (SELECTS) now links it to
        # ALG-PQ-07, so the combined graph has zero orphans. This
        # test fails if ANY node becomes orphaned.
        deg = _degree(self.combined)
        orphans = sorted(n["id"] for n in self.combined["nodes"]
                         if deg[n["id"]] == 0)
        self.assertEqual(orphans, [])

    def test_unmapped_requirements_are_exactly_the_by_design_set(self):
        unmapped = sorted(
            r for r in self.by_type["requirement"]
            if not [e for e in self.in_edges[r]
                    if e["type"] in ("SATISFIES_PART",
                                     "EVALUATED_NO_MAPPING")])
        self.assertEqual(set(unmapped), set(schema.BY_DESIGN_ORPHANS))

    def test_every_requirement_has_one_obligation(self):
        for req in self.by_type["requirement"]:
            with self.subTest(req=req):
                links = [e for e in self.out_edges[req]
                         if e["type"] == "DERIVED_FROM"
                         and self.node_type[e["target"]] == "obligation"]
                self.assertEqual(len(links), 1)

    def test_every_requirement_has_one_applies_to_and_applies_from(self):
        for req in self.by_type["requirement"]:
            with self.subTest(req=req):
                self.assertEqual(len([e for e in self.out_edges[req]
                                      if e["type"] == "APPLIES_TO"]), 1)
                self.assertEqual(len([e for e in self.out_edges[req]
                                      if e["type"] == "APPLIES_FROM"]), 1)

    def test_mapped_requirements_have_one_source_dependency(self):
        # The six by-design unmapped requirements have no mapping row,
        # hence no cited Source_URL and no DEPENDS_ON edge; every
        # mapped requirement has exactly one.
        mapped = [r for r in self.by_type["requirement"]
                  if r not in schema.BY_DESIGN_ORPHANS]
        self.assertEqual(len(mapped), 95)
        for req in mapped:
            with self.subTest(req=req):
                links = [e for e in self.out_edges[req]
                         if e["type"] == "DEPENDS_ON"
                         and self.node_type[e["target"]] == "source"]
                self.assertEqual(len(links), 1)

    def test_every_assessment_has_two_assessment_of_edges(self):
        for assessment in self.by_type["assessment"]:
            with self.subTest(assessment=assessment):
                links = [e for e in self.out_edges[assessment]
                         if e["type"] == "ASSESSMENT_OF"]
                self.assertEqual(len(links), 2)
                self.assertEqual({self.node_type[e["target"]]
                                  for e in links},
                                 {"requirement", "iso_item"})

    def test_mapping_edges_match_csv_verdicts(self):
        by_type = Counter(e["type"] for e in self.base["edges"])
        self.assertEqual(by_type["SATISFIES_PART"], 326)
        self.assertEqual(by_type["EVALUATED_NO_MAPPING"], 61)
        self.assertEqual(by_type["SATISFIES_PART"]
                         + by_type["EVALUATED_NO_MAPPING"], 387)

    def test_every_iso_item_participates_in_a_mapping(self):
        for iso in self.by_type["iso_item"]:
            with self.subTest(iso=iso):
                links = [e for e in self.out_edges[iso]
                         if e["type"] in ("SATISFIES_PART",
                                          "EVALUATED_NO_MAPPING")]
                self.assertGreaterEqual(len(links), 1)

    def test_every_evidence_artifact_is_evidenced(self):
        for artifact in self.by_type["evidence_artifact"]:
            with self.subTest(artifact=artifact):
                links = [e for e in self.in_edges[artifact]
                         if e["type"] == "EVIDENCED_BY"]
                self.assertGreaterEqual(len(links), 1)

    def test_every_finding_is_attached_to_an_assessment(self):
        for finding in self.by_type["finding"]:
            with self.subTest(finding=finding):
                links = [e for e in self.in_edges[finding]
                         if e["type"] == "HAS_FINDING"]
                self.assertEqual(len(links), 1)

    def test_every_change_event_derives_and_affects(self):
        for event in self.by_type["change_event"]:
            with self.subTest(event=event):
                derived = [e for e in self.out_edges[event]
                           if e["type"] == "DERIVED_FROM"
                           and self.node_type[e["target"]]
                           == "enforcement_event"]
                self.assertEqual(len(derived), 1)
                self.assertGreaterEqual(
                    len([e for e in self.out_edges[event]
                         if e["type"] == "AFFECTS"]), 1)

    def test_frameworks_depend_on_jurisdictions(self):
        for framework in self.by_type["framework"]:
            with self.subTest(framework=framework):
                links = [e for e in self.out_edges[framework]
                         if e["type"] == "DEPENDS_ON"
                         and self.node_type[e["target"]] == "jurisdiction"]
                self.assertEqual(len(links), 1)


class TestGraphMLAgreement(unittest.TestCase):
    def test_graphml_counts_and_ids_match_json(self):
        base = _load(BASE_PATH)
        ns = {"g": "http://graphml.graphdrawing.org/xmlns"}
        root = ET.parse(BASE_GRAPHML_PATH).getroot()
        gml_nodes = root.findall(".//g:node", ns)
        gml_edges = root.findall(".//g:edge", ns)
        self.assertEqual(len(gml_nodes), len(base["nodes"]))
        self.assertEqual(len(gml_edges), len(base["edges"]))
        self.assertEqual({n.get("id") for n in gml_nodes},
                         {n["id"] for n in base["nodes"]})
        self.assertEqual({e.get("id") for e in gml_edges},
                         {e["id"] for e in base["edges"]})


class TestPQCIntegration(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.base = _load(BASE_PATH)
        cls.combined = _load(COMBINED_PATH)
        cls.frag_nodes = _load(FRAG_NODES_PATH)
        cls.frag_edges = _load(FRAG_EDGES_PATH)

    def test_base_preserved_attribute_for_attribute_in_combined(self):
        by_id = {n["id"]: n for n in self.combined["nodes"]}
        for node in self.base["nodes"]:
            self.assertEqual(by_id[node["id"]], node, node["id"])
        by_edge = {e["id"]: e for e in self.combined["edges"]}
        for edge in self.base["edges"]:
            self.assertEqual(by_edge[edge["id"]], edge, edge["id"])

    def test_combined_is_exact_union_of_base_and_fragment(self):
        self.assertEqual(
            {n["id"] for n in self.combined["nodes"]},
            {n["id"] for n in self.base["nodes"]}
            | {n["id"] for n in self.frag_nodes["nodes"]})
        self.assertEqual(
            {e["id"] for e in self.combined["edges"]},
            {e["id"] for e in self.base["edges"]}
            | {e["id"] for e in self.frag_edges["edges"]})

    def test_fragment_edges_are_self_contained(self):
        frag_ids = {n["id"] for n in self.frag_nodes["nodes"]}
        for edge in self.frag_edges["edges"]:
            with self.subTest(edge=edge["id"]):
                self.assertIn(edge["source"], frag_ids)
                self.assertIn(edge["target"], frag_ids)

    def test_fragment_algorithm_ids_are_inventory_ids(self):
        with open(PKG / "pqc" / "algorithm_inventory"
                  / "algorithm_inventory.csv",
                  newline="", encoding="utf-8") as handle:
            inventory_ids = {row["algorithm_id"]
                             for row in csv.DictReader(handle)}
        frag_alg_ids = {n["id"] for n in self.frag_nodes["nodes"]
                        if n["type"] == "pqc_algorithm"}
        self.assertEqual(len(frag_alg_ids), 14)
        self.assertTrue(frag_alg_ids <= inventory_ids)
        self.assertEqual(frag_alg_ids - inventory_ids, set())

    def test_fragment_versions_agree(self):
        self.assertEqual(self.frag_nodes["fragment_version"], "7.1.0")
        self.assertEqual(self.frag_edges["fragment_version"], "7.1.0")
        self.assertEqual(
            self.combined["meta"]["pqc_fragment"]["fragment_version"],
            "7.1.0")


class TestVersionConsistency(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.base = _load(BASE_PATH)
        cls.combined = _load(COMBINED_PATH)

    def test_meta_versions_match_schema(self):
        self.assertEqual(self.base["meta"]["version"], schema.GRAPH_VERSION)
        self.assertEqual(self.base["meta"]["schema_version"],
                         schema.SCHEMA_VERSION)
        self.assertEqual(self.combined["meta"]["version"],
                         self.base["meta"]["version"])
        self.assertEqual(self.combined["meta"]["schema_version"],
                         schema.SCHEMA_VERSION)

    def test_source_sha256_matches_the_eight_csvs(self):
        digest = hashlib.sha256()
        for rel in self.base["meta"]["source_files"]:
            digest.update((PKG / rel).read_bytes())
        self.assertEqual(digest.hexdigest(),
                         self.base["meta"]["source_sha256"])
        self.assertEqual(self.combined["meta"]["source_sha256"],
                         self.base["meta"]["source_sha256"])


class TestAlgorithmIdConsistency(unittest.TestCase):
    """ALGORITHM_CATALOG.md ids vs the algorithms/ registry vs the
    graph's algorithm nodes (the PQC fragment's pqc_algorithm nodes
    vs the algorithm inventory)."""

    CANONICAL_IDS = ["1", "2", "3", "4", "5", "6", "7", "8", "9", "10",
                     "claim-evidence", "A", "B", "C", "D", "E", "F"]

    def test_catalog_ids_match_registry(self):
        from algorithms import ALGORITHMS
        for alg_id in self.CANONICAL_IDS:
            with self.subTest(alg_id=alg_id):
                self.assertIn(alg_id, ALGORITHMS)
        self.assertEqual(
            sorted(k for k in ALGORITHMS
                   if k in self.CANONICAL_IDS),
            sorted(self.CANONICAL_IDS))

    def test_every_registry_module_file_exists(self):
        from algorithms import ALGORITHMS
        for alg_id, entry in ALGORITHMS.items():
            with self.subTest(alg_id=alg_id):
                module_path = PKG / (entry["module"].replace(".", "/")
                                     + ".py")
                self.assertTrue(module_path.is_file(), module_path)

    def test_catalog_mentions_every_canonical_id(self):
        catalog = (PKG / "ALGORITHM_CATALOG.md").read_text(encoding="utf-8")
        for alg_id in self.CANONICAL_IDS:
            with self.subTest(alg_id=alg_id):
                self.assertIn(alg_id, catalog)

    def test_pqc_capability_modules_exist_for_prototyped_algorithms(self):
        # CAPABILITY_SPECIFICATIONS.md: A, B, G prototyped; C-F
        # specified only (blocked on missing data). The prototyped
        # three must have modules; the blocked four must not be
        # presented as implemented.
        modules = {"a": "pqc_a_dependency.py",
                   "b": "pqc_b_exposure.py",
                   "g": "pqc_g_lifecycle.py"}
        for letter in ("a", "b", "g"):
            with self.subTest(algorithm=letter.upper()):
                self.assertTrue(
                    (PKG / "pqc" / "algorithms"
                     / modules[letter]).is_file())


if __name__ == "__main__":
    unittest.main()
