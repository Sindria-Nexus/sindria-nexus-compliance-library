"""Tests for Phase 7b Engine F - Cross-Jurisdictional Change Propagation.

Stdlib unittest only, no network. Covers:

* unit tests on small synthetic cases (in-test dicts);
* benchmark tests that load ``benchmarks/datasets/bench_7b_xjuris.json``
  via ``benchmarks.benchutil``, run the engine, and assert the exact
  hand-derived class set (never copied from the engine's output),
  reporting the TF-IDF baseline's precision/recall/F1 alongside;
* real-data tests over the package's own Colorado and EU requirement
  rows: (a) an amendment to SB 26-189 SS6-1-1701 propagates direct
  to the duties that cite its scope tests and indirect to the rest;
  (b) the repeal of SB 24-205 classifies a SB 24-205 obligation as
  ``superseded`` with SB 26-189 as successor; (c) the Digital
  Omnibus amendment to AI Act Art. 6 / Annex III (Regulation (EU)
  2026/1744, adopted) propagates direct to EU-AIA-ART6 and via
  referenced-instrument to the high-risk duties, while Art. 4/5/50/53
  show no demonstrated impact.

A test failure here means either the engine or the hand derivation
is wrong. Per the Pass 6 precedent, the derivation is corrected
first when the engine implements its documented rule correctly.

Run from the repository root::

    python3 -m unittest tests.test_xjuris_propagation -v
"""

import csv
import sys
import unittest
from fractions import Fraction
from pathlib import Path

PKG = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(PKG))

from algorithms import xjuris_propagation as engine  # noqa: E402
from benchmarks import benchutil  # noqa: E402


def _classes(result):
    return {oid: res["class"] for oid, res in result["results"].items()}


def _load_co_obligations():
    obligations = []
    with open(PKG / "colorado" / "data" / "co_requirements.csv",
              encoding="utf-8") as fh:
        for row in csv.DictReader(fh):
            obligations.append({
                "id": row["Req_ID"], "jurisdiction": "Colorado",
                "instrument": "SB 26-189", "provision": row["Citation"],
                "citation": row["Citation"], "text": row["Plain_Summary"],
                "notes": row["Notes"], "scope": "Colorado state law",
            })
    return obligations


def _load_eu_obligations():
    obligations = []
    with open(PKG / "eu-ai-act" / "data" / "eu_requirements.csv",
              encoding="utf-8") as fh:
        for row in csv.DictReader(fh):
            obligations.append({
                "id": row["Req_ID"], "jurisdiction": "European Union",
                "instrument": "Regulation (EU) 2024/1689",
                "provision": row["Citation"], "citation": row["Citation"],
                "text": row["Plain_Summary"], "notes": row["Notes"],
                "scope": "European Union",
            })
    return obligations


class TestUnit(unittest.TestCase):
    def test_unknown_connection_type_raises(self):
        with self.assertRaises(engine.PropagationError):
            engine.run(
                {"change_kind": "amendment", "status": "in_force"},
                [{"id": "A", "text": "x"}],
                [{"source_id": "A", "target_id": "A",
                  "connection_type": "telepathy", "evidence": "none"}])

    def test_connection_without_evidence_raises(self):
        with self.assertRaises(engine.PropagationError):
            engine.run(
                {"change_kind": "amendment", "status": "in_force"},
                [{"id": "A", "text": "x"}, {"id": "B", "text": "y"}],
                [{"source_id": "A", "target_id": "B",
                  "connection_type": "shared_standard", "evidence": ""}])

    def test_connection_to_unknown_obligation_raises(self):
        with self.assertRaises(engine.PropagationError):
            engine.run(
                {"change_kind": "amendment", "status": "in_force"},
                [{"id": "A", "text": "x"}],
                [{"source_id": "A", "target_id": "ZZZ",
                  "connection_type": "shared_standard", "evidence": "e"}])

    def test_no_connections_means_unknown(self):
        result = engine.run(
            {"change_kind": "amendment", "status": "in_force",
             "obligation_id": "A", "summary": "change to A"},
            [{"id": "A", "text": "alpha"}, {"id": "B", "text": "beta"}],
            [])
        self.assertEqual(_classes(result),
                         {"A": "direct", "B": "unknown"})

    def test_proposal_guard_labels_everything_prediction(self):
        result = engine.run(
            {"change_kind": "proposal", "status": "proposed",
             "obligation_id": "A", "summary": "proposed change to A"},
            [{"id": "A", "text": "alpha"}, {"id": "B", "text": "beta"}],
            [{"source_id": "A", "target_id": "B",
              "connection_type": "referenced_instrument",
              "evidence": "B cites A"}])
        self.assertTrue(result["conditional_on_adoption"])
        self.assertTrue(all(r["status"] == "PREDICTION"
                            for r in result["results"].values()))
        self.assertEqual(_classes(result),
                         {"A": "direct", "B": "direct"})

    def test_superseded_class(self):
        result = engine.run(
            {"change_kind": "repeal", "status": "in_force",
             "instrument": "Old Act", "summary": "Old Act repealed"},
            [{"id": "OLD-1", "instrument": "Old Act", "text": "old duty"},
             {"id": "NEW-1", "instrument": "New Act", "text": "new duty"}],
            [{"source_id": "OLD-1", "target_id": "NEW-1",
              "connection_type": "successor_instrument",
              "evidence": "New Act repeals and re-enacts Old Act"}])
        self.assertEqual(result["results"]["OLD-1"]["class"], "superseded")
        self.assertIn("NEW-1", result["results"]["OLD-1"]["reason"])


class TestBenchmark(unittest.TestCase):
    def setUp(self):
        self.data = benchutil.load_bench_dataset("bench_7b_xjuris")
        self.result = engine.run(self.data["change"],
                                 self.data["obligations"],
                                 self.data["connections"])

    def test_class_set_exact(self):
        self.assertEqual(_classes(self.result),
                         self.data["ground_truth"]["classes"])

    def test_counts_by_class(self):
        self.assertEqual(self.result["counts_by_class"],
                         self.data["ground_truth"]["counts_by_class"])

    def test_scope_guard_downgraded_federal_to_potential(self):
        fed = self.result["results"]["US-FED-1"]
        self.assertEqual(fed["class"], "potential")
        self.assertIn("scope", fed["reason"])
        self.assertEqual(fed["connection"]["connection_type"],
                         "shared_standard")

    def test_baseline_reported_alongside(self):
        # The baseline is TF-IDF cosine >= 0.30. Against the affected
        # ground truth {US-NSS-1, US-FED-1} (the two obligations whose
        # duties the change reaches through a shared standard), the
        # baseline's precision/recall/F1 are reported, not asserted
        # as passing: the point of the comparison is the difference.
        baseline = self.result["baseline_similarity"]
        flagged = {oid for oid, v in baseline.items() if v["affected"]}
        expected_affected = {"US-NSS-1", "US-FED-1"}
        tp = len(flagged & expected_affected)
        precision = Fraction(tp, len(flagged)) if flagged else Fraction(0, 1)
        recall = Fraction(tp, len(expected_affected))
        f1 = benchutil.f1_score(precision, recall)
        # The baseline must NOT achieve the engine's exactness: it
        # flags by vocabulary, so it either misses the scope-limited
        # federal obligation or fires on the EU/Colorado clusters.
        self.assertFalse(precision == 1 and recall == 1,
                         "baseline unexpectedly exact: %s (P=%s R=%s F1=%s)"
                         % (flagged, precision, recall, f1))
        self.assertIsInstance(f1, Fraction)


class TestRealData(unittest.TestCase):
    def test_colorado_1701_amendment_propagates(self):
        obligations = _load_co_obligations()
        connections = engine.derive_connections(obligations)
        self.assertTrue(connections, "no citation links derived from CO rows")
        change = {
            "change_id": "REAL-CO-1701", "source_jurisdiction": "Colorado",
            "instrument": "SB 26-189", "provision": "CRS 6-1-1701",
            "obligation_id": "CO-SB26189-1701", "change_kind": "amendment",
            "status": "in_force",
            "summary": "Amendment to the definitions and scope tests in CRS 6-1-1701",
            "scope": "Colorado state law",
        }
        result = engine.run(change, obligations, connections)
        classes = _classes(result)
        # Hand-derived from the CO rows' own cross-references:
        # 1702, 1704, 1705, 1706 cite 1701 (or are cited by it) -> direct;
        # 1703 reaches 1701 only through 1702 -> indirect.
        self.assertEqual(classes["CO-SB26189-1701"], "direct")
        self.assertEqual(classes["CO-SB26189-1702"], "direct")
        self.assertEqual(classes["CO-SB26189-1704"], "direct")
        self.assertEqual(classes["CO-SB26189-1705"], "direct")
        self.assertEqual(classes["CO-SB26189-1706"], "direct")
        self.assertEqual(classes["CO-SB26189-1703"], "indirect")
        # The similarity baseline must not reproduce this: the 1701
        # summary shares almost no vocabulary with the duty texts.
        flagged = {oid for oid, v in
                   result["baseline_similarity"].items() if v["affected"]}
        self.assertEqual(flagged, set())

    def test_colorado_sb24205_repeal_supersedes(self):
        obligations = _load_co_obligations()
        # The repealed instrument's duty, reconstructed from the CO
        # rows' own Notes (which record the repeal-and-reenact):
        # SB 24-205, the 2024 Colorado AI Act, never took effect.
        obligations.append({
            "id": "CO-SB24205-OLD", "jurisdiction": "Colorado",
            "instrument": "SB 24-205", "provision": "SB 24-205 (2024 AI Act)",
            "citation": "SB 24-205", "text": "2024 Colorado AI Act duties.",
            "notes": "", "scope": "Colorado state law",
        })
        connections = engine.derive_connections(obligations)
        change = {
            "change_id": "REAL-CO-REPEAL", "source_jurisdiction": "Colorado",
            "instrument": "SB 24-205", "change_kind": "repeal",
            "status": "in_force",
            "summary": "SB 26-189 repeals and re-enacts SB 24-205",
            "scope": "Colorado state law",
        }
        result = engine.run(change, obligations, connections)
        old = result["results"]["CO-SB24205-OLD"]
        self.assertEqual(old["class"], "superseded")
        self.assertIn("SB 26-189", old["reason"])
        # The SB 26-189 rows are NOT superseded by the repeal of
        # their predecessor: they are the successor instrument.
        for oid in ("CO-SB26189-1701", "CO-SB26189-1702"):
            self.assertNotEqual(result["results"][oid]["class"], "superseded")

    def test_digital_omnibus_amends_ai_act_article_6(self):
        obligations = _load_eu_obligations()
        # Connections hand-asserted with evidence from the AI Act
        # structure: Arts. 9-15, 17, 43 apply to the high-risk
        # systems classified under Art. 6; Arts. 4, 5, 50, 53 do not
        # depend on Art. 6.
        high_risk = ["EU-AIA-ART9", "EU-AIA-ART10", "EU-AIA-ART11",
                     "EU-AIA-ART12", "EU-AIA-ART13", "EU-AIA-ART14",
                     "EU-AIA-ART15", "EU-AIA-ART17", "EU-AIA-ART43"]
        connections = [
            {"source_id": "EU-AIA-ART6", "target_id": oid,
             "connection_type": "referenced_instrument",
             "evidence": "Art. %s duties apply to the high-risk systems "
                         "classified under Art. 6 and Annex III." % oid[7:]}
            for oid in high_risk]
        change = {
            "change_id": "REAL-EU-OMNIBUS", "source_jurisdiction": "European Union",
            "instrument": "Regulation (EU) 2026/1744 (Digital Omnibus on AI)",
            "provision": "AI Act Art. 6 and Annex III timelines",
            "obligation_id": "EU-AIA-ART6", "change_kind": "amendment",
            "status": "adopted",
            "summary": "Digital Omnibus amends the AI Act high-risk timelines: Annex III systems 2 December 2027, Annex I systems 2 August 2028",
            "scope": "European Union",
        }
        result = engine.run(change, obligations, connections)
        classes = _classes(result)
        self.assertEqual(classes["EU-AIA-ART6"], "direct")
        for oid in high_risk:
            self.assertEqual(classes[oid], "direct", oid)
        for oid in ("EU-AIA-ART4", "EU-AIA-ART5", "EU-AIA-ART50",
                    "EU-AIA-ART53"):
            # These obligations appear in no connection in the graph,
            # so the propagation cannot be graded from the data as
            # built: "unknown", not a clean bill. That is the honest
            # limitation of a connection graph - absence of a link is
            # not evidence of absence of impact.
            self.assertEqual(classes[oid], "unknown", oid)


if __name__ == "__main__":
    unittest.main()
