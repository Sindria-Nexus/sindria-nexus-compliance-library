"""Tests for Pass 6 Part 3 algorithms 6-10 + claim-evidence heuristic.

Stdlib unittest only, no network. Synthetic cases use tiny in-test
requirement/mapping dicts passed via the ``requirements=`` /
``mappings=`` kwargs, so they do not depend on the real CSVs; the
real-data tests load the package and assert structural invariants
(counts are derived from the live data, not hard-coded Pass 5 figures,
except where the task pins them: 101 requirements, 13 no-Partial gaps).
"""

import sys
import unittest
from pathlib import Path

PKG = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(PKG))

from algorithms import claim_evidence as ce
from algorithms import collision_detection as cd
from algorithms import control_survivability as cs
from algorithms import coverage_optimizer as co
from algorithms import source_integrity as si
from algorithms import volatility_forecasting as vf


def _req(rid, fw, summary, theme="", applies="", eff="2026-01-01",
         notes="", snap="2026-12-01"):
    return {"Req_ID": rid, "Framework": fw, "Citation": rid,
            "Plain_Summary": summary, "Theme": theme,
            "Effective_Date": eff, "Applies_To": applies,
            "Status": "In effect", "Notes": notes,
            "Snapshot_Date": snap}


def _map(ctrl, rid, strength="Partial", evidence="risk register; assessment record",
         gap="gap text", source="https://example.gov/text",
         stype="Official text read"):
    return {"Control_ID": ctrl, "Req_ID": rid, "Match_Strength": strength,
            "Gap": gap, "Evidence_Examples": evidence,
            "Rationale": "rationale", "Source_URL": source,
            "Source_Type": stype, "Date_Accessed": "2026-12-01",
            "Snapshot_Date": "2026-12-01", "Confidence": "High",
            "Reviewer": "", "Last_Reviewed": ""}


class TestCollisionDetection(unittest.TestCase):
    def test_confirmed_conflict_synthetic(self):
        # Same actor, same record noun, same duty, different retention years.
        a = _req("CA-X-1", "CA", "The developer must retain assessment records for five years.",
                 applies="developer")
        b = _req("EU-X-1", "EU", "The developer must retain assessment records for ten years.",
                 applies="developer")
        res = cd.run(requirements=[a, b])
        self.assertEqual(res["counts_by_class"]["confirmed_textual_conflict"], 1)
        f = res["findings"][0]
        self.assertEqual(f["classification"], "confirmed_textual_conflict")
        self.assertEqual(f["detail"]["values_a_days"], [1825.0])
        self.assertEqual(f["detail"]["values_b_days"], [3650.0])
        self.assertIn("assessment", f["detail"]["shared_record_nouns"])

    def test_misleading_similarity_is_class_3_not_class_1(self):
        # ~90% shared vocabulary, different actors and different duties:
        # must NEVER be a confirmed conflict.
        a = _req("CA-Y-1", "CA",
                 "The frontier developer must publish a catastrophic risk assessment "
                 "framework and transmit summaries quarterly to the regulator.",
                 applies="frontier developer")
        b = _req("EU-Y-1", "EU",
                 "The provider must publish a catastrophic risk assessment "
                 "framework and transmit summaries quarterly to the regulator.",
                 applies="provider")
        res = cd.run(requirements=[a, b])
        classes = {f["classification"] for f in res["findings"]}
        self.assertNotIn("confirmed_textual_conflict", classes)
        self.assertIn("apparent_conflict_requiring_legal_interpretation",
                      classes)

    def test_same_framework_pairs_never_candidates(self):
        a = _req("CA-Z-1", "CA", "The developer must retain assessment records for five years.",
                 applies="developer")
        b = _req("CA-Z-2", "CA", "The developer must retain assessment records for ten years.",
                 applies="developer")
        res = cd.run(requirements=[a, b])
        self.assertEqual(res["counts_by_class"]["confirmed_textual_conflict"], 0)

    def test_contradictory_dates_are_data_quality_notes(self):
        a = _req("CA-D-1", "CA", "The developer must document the risk assessment.",
                 eff="2026-09-30", notes="Effective 2026-01-01 per codified text.")
        res = cd.run(requirements=[a])
        self.assertTrue(any(n["kind"] == "contradictory_dates"
                            for n in res["date_quality_notes"]))

    def test_missing_requirement_id_skipped(self):
        a = {"Framework": "CA", "Plain_Summary": "The developer must retain records."}
        res = cd.run(requirements=[a])
        self.assertTrue(any(n["kind"] == "missing_requirement_id"
                            for n in res["date_quality_notes"]))

    def test_empty_input(self):
        res = cd.run(requirements=[])
        self.assertEqual(res["requirements_examined"], 0)
        self.assertEqual(res["confirmed_textual_conflicts"], 0)

    def test_real_data_no_confirmed_conflict(self):
        res = cd.run()
        self.assertEqual(res["requirements_examined"], 101)
        self.assertEqual(res["counts_by_class"]["confirmed_textual_conflict"], 0)
        self.assertIn("No confirmed textual conflict", res["statement"])
        total = sum(res["counts_by_class"].values())
        self.assertGreater(total, 0)


class TestVolatilityForecasting(unittest.TestCase):
    def test_litigation_scores_high(self):
        a = _req("CA-V-1", "CA", "Something.", snap="2026-12-01")
        open_items = {"CA-V-1": [{"item_id": "CA-U-05", "kind": "litigation",
                                  "trigger_date": "2026-12-17",
                                  "litigation": True}]}
        from datetime import date
        points, band, factors = vf.score_requirement(a, open_items, date(2026, 12, 4))
        self.assertEqual(band, "HIGH")
        self.assertIn("litigation pending", factors)

    def test_no_factors_scores_low(self):
        # A NIST requirement with no open items still carries the
        # framework-level N-02 revision-watch trigger (76 days out) —
        # one observable factor, still LOW. The point is the band, not 0.
        a = _req("NIST-V-1", "NIST", "Something.", snap="2026-12-01")
        from datetime import date
        points, band, factors = vf.score_requirement(a, {}, date(2026, 12, 4))
        self.assertEqual(band, "LOW")
        self.assertEqual(points, 1)

    def test_never_emits_probability(self):
        res = vf.run()
        blob = str(res)
        self.assertNotIn("probability", blob.lower().replace(
            "not probabilities", "").replace("not a probability", ""))
        self.assertIn("NOT probabilities", res["disclaimer"])

    def test_bands_cover_all_requirements(self):
        res = vf.run()
        total = sum(res["band_distribution"].values())
        self.assertEqual(total, 101)
        self.assertEqual(len(res["requirements"]), 101)

    def test_backtest_too_small_to_validate(self):
        bt = vf.backtest()
        self.assertEqual(bt["genuine_legal_amendment_events"], 0)
        self.assertIn("NOT VALIDATED", bt["verdict"])
        self.assertTrue(len(bt["data_needed_to_validate"]) >= 3)


class TestControlSurvivability(unittest.TestCase):
    def _synthetic(self):
        reqs = [_req("CA-S-1", "CA", "Risk assessment.", snap="2026-12-01"),
                _req("EU-S-1", "EU", "Risk assessment.", snap="2026-12-01"),
                _req("NIST-S-1", "NIST", "Risk assessment.", snap="2026-12-01")]
        maps = [_map("9.1", "CA-S-1", evidence="risk register"),
                _map("9.1", "EU-S-1", evidence="risk register"),
                _map("9.1", "NIST-S-1", evidence="assessment record"),
                _map("A.7.5", "CA-S-1", evidence="assessment record")]
        return reqs, maps

    def test_synthetic_breadth_scores_robust(self):
        reqs, maps = self._synthetic()
        res = cs.run(requirements=reqs, mappings=maps)
        row = next(r for r in res["controls"] if r["control"] == "9.1")
        self.assertEqual(row["frameworks_spanned"], 3)
        self.assertEqual(row["descriptive_band"], "ROBUST")
        self.assertEqual(row["distinct_evidence_artifacts"], 2)

    def test_sole_partial_counts(self):
        reqs, maps = self._synthetic()
        res = cs.run(requirements=reqs, mappings=maps)
        row = next(r for r in res["controls"] if r["control"] == "9.1")
        # EU-S-1 and NIST-S-1 have only 9.1 as Partial.
        self.assertEqual(row["sole_partial_requirements"], 2)

    def test_rvs_omission_declared(self):
        res = cs.run()
        self.assertIn("RVS", res["omitted_factor"]["factor"])
        self.assertIn("NOT survival probabilities", res["disclaimer"])

    def test_real_data_all_controls_scored(self):
        res = cs.run()
        self.assertEqual(res["controls_scored"], 67)
        total = sum(res["band_distribution"].values())
        self.assertEqual(total, 67)
        self.assertTrue(all("descriptive_band" in r for r in res["controls"]))

    def test_empty_evidence_handled(self):
        reqs = [_req("CA-E-1", "CA", "Risk assessment.")]
        maps = [_map("9.1", "CA-E-1", evidence="")]
        res = cs.run(requirements=reqs, mappings=maps)
        row = res["controls"][0]
        self.assertEqual(row["distinct_evidence_artifacts"], 0)


class TestSourceIntegrity(unittest.TestCase):
    def test_substitution_refused_without_reason(self):
        with self.assertRaises(ValueError):
            si.propose_substitution("https://official.example/a",
                                    "https://mirror.example/a", "")

    def test_substitution_accepted_with_reason(self):
        ev = si.propose_substitution("https://official.example/a",
                                     "https://mirror.example/a",
                                     "Official text returned 403 on 2026-11-21.",
                                     requirement="CA-X-1")
        self.assertEqual(ev["event"], "source_substitution")
        self.assertIn("403", ev["reason"])

    def test_classify_status_reused(self):
        self.assertEqual(si.classify_status(200), "OK")
        self.assertEqual(si.classify_status(301), "REDIRECT")
        self.assertEqual(si.classify_status(403), "BLOCKED")
        self.assertEqual(si.classify_status(404), "DEAD")

    def test_snapshot_chain_hash_change_detected(self):
        import json, tempfile
        with tempfile.TemporaryDirectory() as td:
            snap = Path(td)
            snap.joinpath("src-0001.json").write_text(json.dumps({
                "source_id": "src", "seq": 1, "content_hash": "aaa",
                "retrieved_at": "2026-12-01T00:00:00Z"}))
            snap.joinpath("src-0002.json").write_text(json.dumps({
                "source_id": "src", "seq": 2, "content_hash": "bbb",
                "retrieved_at": "2026-12-04T00:00:00Z"}))
            res = si.run(snapshots_dir=str(snap))
        self.assertEqual(res["snapshot_chains"], 1)
        changed = [i for i in res["issues"]["changed"]]
        self.assertTrue(changed)

    def test_superseded_legislation_input(self):
        # A snapshot chain whose latest record supersedes the earlier one
        # is consumed as history, not silently dropped.
        import json, tempfile
        with tempfile.TemporaryDirectory() as td:
            snap = Path(td)
            snap.joinpath("eu-0001.json").write_text(json.dumps({
                "source_id": "eu", "seq": 1, "content_hash": "v1",
                "retrieved_at": "2026-12-01T00:00:00Z",
                "supersedes": None}))
            snap.joinpath("eu-0002.json").write_text(json.dumps({
                "source_id": "eu", "seq": 2, "content_hash": "v2",
                "retrieved_at": "2026-12-04T00:00:00Z",
                "supersedes": "v1"}))
            res = si.run(snapshots_dir=str(snap))
        self.assertEqual(res["snapshot_chains"], 1)
        self.assertTrue(res["issues"]["changed"])

    def test_real_data_unknown_not_assumed(self):
        res = si.run()
        unknowns = [s for s in res["sources"]
                    if s["snapshot_status"] == "UNKNOWN"]
        self.assertEqual(len(unknowns), len(res["sources"]))
        self.assertEqual(len(res["substitution_events"]), 2)
        self.assertGreater(res["sources_examined"], 30)

    def test_missing_official_sources_listed(self):
        res = si.run()
        self.assertGreater(len(res["issues"]["missing_official_source"]), 0)


class TestCoverageOptimizer(unittest.TestCase):
    def _synthetic(self):
        reqs = [_req("CA-O-%d" % i, "CA", "Duty %d." % i) for i in range(1, 5)]
        reqs += [_req("EU-O-1", "EU", "Duty 5.")]
        maps = [_map("9.1", "CA-O-1"), _map("9.1", "CA-O-2"),
                _map("A.7.5", "CA-O-2"), _map("A.7.5", "CA-O-3"),
                _map("6.1.2", "CA-O-4"), _map("6.1.2", "EU-O-1")]
        return reqs, maps

    def test_synthetic_full_cover(self):
        reqs, maps = self._synthetic()
        res = co.run(requirements=reqs, mappings=maps)
        self.assertEqual(res["universe_partial_covered_requirements"], 5)
        self.assertEqual(res["gap_count"], 0)
        self.assertEqual(
            res["plain_greedy"]["picks"][-1]["cumulative_covered"], 5)

    def test_gaps_excluded_and_listed(self):
        reqs, maps = self._synthetic()
        reqs.append(_req("CA-O-9", "CA", "No partial mapping."))
        maps.append(_map("9.1", "CA-O-9", strength="None", evidence=""))
        res = co.run(requirements=reqs, mappings=maps)
        self.assertEqual(res["gap_count"], 1)
        self.assertEqual(res["gaps_no_partial"][0]["requirement"], "CA-O-9")

    def test_circular_dependency_detected_not_looping(self):
        prereq = {"9.1": {"A.7.5"}, "A.7.5": {"9.1"}}
        closed, cycles = co.prerequisite_closure({"9.1"}, prereq)
        self.assertEqual(closed, {"9.1", "A.7.5"})
        self.assertTrue(len(cycles) >= 1)

    def test_cfs_formula(self):
        from datetime import date
        req = _req("CA-C-1", "CA", "Duty.", eff="2027-06-01")
        import math
        val = co.compliance_friction(req, 2, 1, 1, date(2026, 12, 4))
        self.assertAlmostEqual(val, math.log(3) + 1 + 1 + 1, places=3)

    def test_real_data_universe_and_gaps(self):
        res = co.run()
        self.assertEqual(res["universe_partial_covered_requirements"], 88)
        self.assertEqual(res["gap_count"], 13)
        self.assertIn("NEVER be read as legal compliance",
                      res["disclaimer"])

    def test_real_data_greedy_beats_or_matches_naive(self):
        res = co.run()
        b = res["benchmark_comparison"]["greedy_vs_naive_controls_to_full_cover"]
        self.assertLessEqual(b["plain_greedy"], b["naive_frequency"])
        self.assertLessEqual(b["cost_aware_greedy"], b["naive_frequency"] + 5)
        self.assertEqual(res["plain_greedy"]["picks"][-1]["cumulative_covered"], 88)

    def test_trade_off_curve_monotone(self):
        res = co.run()
        for name, cur in res["trade_off_curve"].items():
            covered = [row["covered"] for row in cur]
            self.assertEqual(covered, sorted(covered))
            self.assertEqual(covered[-1], 88)


class TestClaimEvidence(unittest.TestCase):
    def test_consistent_row(self):
        req = _req("CA-K-1", "CA",
                   "The developer must complete a risk assessment before deployment.",
                   theme="Risk assessment")
        row = _map("9.1", "CA-K-1",
                   evidence="risk assessment report; deployment assessment record")
        out = ce.check_row(req, row)
        self.assertEqual(out["label"], "consistent")

    def test_inconsistent_row(self):
        req = _req("CA-K-2", "CA",
                   "The developer must complete a risk assessment before deployment.",
                   theme="Risk assessment")
        row = _map("9.1", "CA-K-2", evidence="board meeting minutes")
        out = ce.check_row(req, row)
        self.assertEqual(out["label"], "inconsistent")

    def test_none_mapping_skipped(self):
        req = _req("CA-K-3", "CA", "Risk assessment.")
        row = _map("9.1", "CA-K-3", strength="None", evidence="")
        out = ce.check_row(req, row)
        self.assertEqual(out["label"], "skipped")

    def test_empty_evidence_flagged(self):
        req = _req("CA-K-4", "CA", "Risk assessment before deployment.")
        row = _map("9.1", "CA-K-4", evidence="")
        out = ce.check_row(req, row)
        self.assertEqual(out["label"], "inconsistent")

    def test_missing_requirement_id(self):
        res = ce.run(requirements=[_req("CA-K-5", "CA", "Duty.")],
                     mappings=[_map("9.1", "CA-NOPE")])
        self.assertEqual(res["rows"][0]["label"], "skipped")

    def test_real_data_counts_add_up(self):
        res = ce.run()
        self.assertEqual(res["mapping_rows_examined"], 387)
        total = sum(res["counts_by_label"].values())
        self.assertEqual(total, 387)
        self.assertEqual(res["counts_by_label"]["skipped"], 61)


class TestInterfaces(unittest.TestCase):
    def test_all_modules_expose_run_and_algorithm(self):
        for mod in (cd, vf, cs, si, co, ce):
            self.assertTrue(callable(mod.run))
            self.assertIn("id", mod.ALGORITHM)
            self.assertIn("name", mod.ALGORITHM)
            self.assertIn("classification", mod.ALGORITHM)

    def test_all_runs_json_serialisable(self):
        import json
        for mod in (cd, vf, cs, si, co, ce):
            out = mod.run()
            json.dumps(out)


if __name__ == "__main__":
    unittest.main()
