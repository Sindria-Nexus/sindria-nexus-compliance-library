"""Tests for Phase 7a Algorithm 7A — Regulatory Temporal Intelligence.

Stdlib unittest only, no network. Benchmark dataset lives in
``benchmarks/datasets/bench_7A_temporal.json`` (synthetic version
chains with hand-derived ground truth, methodology in the file's
header). Real-data tests assert the package's own dated timeline:
the Digital Omnibus amendment, the SB 26-189 repeal-and-replace,
and the IR 8547 draft-to-final change. Run from the package root::

    python3 -m unittest tests.test_temporal -v

Every test must pass; exit code is part of the result.
"""

import json
import unittest
from datetime import date
from pathlib import Path

from algorithms import temporal_intelligence as ti

PKG_ROOT = Path(__file__).resolve().parent.parent
DATASETS = PKG_ROOT / "benchmarks" / "datasets"

REF = date(2026, 12, 4)


def _load(name):
    with open(DATASETS / name, encoding="utf-8") as fh:
        return json.load(fh)


def _version(version_id, req_id, text, effective_from, effective_to,
             status, superseded_by=""):
    return {"req_id": req_id, "version_id": version_id, "framework": "CA",
            "text": text, "effective_from": effective_from,
            "effective_to": effective_to, "status": status,
            "superseded_by": superseded_by, "snapshot_date": "2026-12-04",
            "source_ref": "unit test", "kind": "requirement"}


# ================================================================ units
class TestClassifyVersion(unittest.TestCase):
    def test_state_machine_each_state(self):
        cases = [
            (_version("v1", "R1", "t", "2026-01-01", None, "in_effect"),
             "CURRENTLY_REQUIRED"),
            (_version("v1", "R1", "t", "2025-01-01", "2026-06-01",
                      "superseded", "v2"), "SUPERSEDED"),
            # Repealed is REPEALED whatever the dates say (rule 2);
            # a closed window with no successor and no repeal is
            # PREVIOUSLY_REQUIRED (rule 5).
            (_version("v1", "R1", "t", "2025-01-01", "2026-03-01",
                      "repealed"), "REPEALED"),
            (_version("v1", "R1", "t", "2025-01-01", "2026-03-01",
                      "repealed", "v2"), "REPEALED"),
            (_version("v1", "R1", "t", "2025-01-01", "2026-03-01",
                      "in_effect"), "PREVIOUSLY_REQUIRED"),
            (_version("v1", "R1", "t", "2027-01-01", None,
                      "in_effect"), "NOT_YET_EFFECTIVE"),
            (_version("v1", "R1", "t", None, None, "proposed"),
             "PROPOSED_NOT_EFFECTIVE"),
            (_version("v1", "R1", "t", "2026-01-01", None, "draft"),
             "PROPOSED_NOT_EFFECTIVE"),
            (_version("v1", "R1", "t", "2026-01-01", None, "stayed"),
             "STAYED"),
        ]
        for version, expected in cases:
            state, _reason = ti.classify_version(version, REF)
            self.assertEqual(state, expected, version)

    def test_repealed_beats_dates(self):
        # A repealed version is REPEALED even when its window would
        # otherwise read as previously required.
        version = _version("v1", "R1", "t", "2025-01-01", "2026-03-01",
                           "repealed")
        state, reason = ti.classify_version(version, REF)
        self.assertEqual(state, "REPEALED")
        self.assertIn("repealed", reason)

    def test_stayed_beats_dates(self):
        version = _version("v1", "R1", "t", "2026-01-01", None, "stayed")
        state, _ = ti.classify_version(version, REF)
        self.assertEqual(state, "STAYED")

    def test_parse_date_never_guesses(self):
        self.assertIsNone(ti.parse_date(""))
        self.assertIsNone(ti.parse_date(None))
        self.assertIsNone(ti.parse_date("not-a-date"))
        self.assertEqual(ti.parse_date("2026-07-27"), date(2026, 7, 27))

    def test_as_of_rejects_a_bad_date(self):
        with self.assertRaises(ValueError):
            ti.as_of([], "not-a-date")


class TestRequirementTimeline(unittest.TestCase):
    def test_scheduled_change_flag(self):
        versions = [
            _version("v1", "R1", "old", "2026-01-01", None, "in_effect"),
            _version("v2", "R1", "new", "2027-01-01", None, "in_effect"),
        ]
        timeline = ti.requirement_timeline(versions, "R1", REF)
        self.assertEqual(timeline["state"], "CURRENTLY_REQUIRED")
        self.assertTrue(timeline["scheduled_change"])
        self.assertEqual(timeline["successor_versions"], ["v2"])

    def test_no_version_in_force_reports_successor_state(self):
        versions = [_version("v1", "R1", "t", "2027-01-01", None,
                             "in_effect")]
        timeline = ti.requirement_timeline(versions, "R1", REF)
        self.assertEqual(timeline["state"], "NOT_YET_EFFECTIVE")
        self.assertIsNone(timeline["current_version"])

    def test_fully_repealed_reports_predecessor_state(self):
        versions = [_version("v1", "R1", "t", "2025-01-01", "2026-03-01",
                             "repealed")]
        timeline = ti.requirement_timeline(versions, "R1", REF)
        self.assertEqual(timeline["state"], "REPEALED")


class TestAsOfAndDiff(unittest.TestCase):
    def test_as_of_names_nearest_versions_when_not_in_force(self):
        versions = [
            _version("v1", "R1", "old", "2025-01-01", "2026-03-01",
                     "superseded", "v2"),
            _version("v2", "R1", "new", "2026-06-01", None, "in_effect"),
        ]
        result = ti.as_of(versions, date(2026, 4, 15))
        self.assertEqual(result["R1"]["state"], "NOT_IN_FORCE")
        self.assertEqual(result["R1"]["nearest_past"], "v1")
        self.assertEqual(result["R1"]["nearest_future"], "v2")

    def test_diff_separates_text_from_date_changes(self):
        old = [_version("v1", "R1", "text one", "2026-01-01", None,
                        "in_effect"),
               _version("v1", "R2", "same text", "2026-01-01", None,
                        "in_effect"),
               _version("v1", "R3", "gone", "2026-01-01", None,
                        "in_effect")]
        new = [_version("v2", "R1", "text two", "2026-01-01", None,
                        "in_effect"),
               _version("v1", "R2", "same text", "2027-01-01", None,
                        "in_effect"),
               _version("v1", "R4", "new", "2026-01-01", None,
                        "in_effect")]
        diff = ti.diff_versions(old, new)
        self.assertEqual([d["req_id"] for d in diff["changed_text"]],
                         ["R1"])
        self.assertEqual([d["req_id"] for d in diff["changed_dates"]],
                         ["R2"])
        self.assertEqual([d["req_id"] for d in diff["added"]], ["R4"])
        self.assertEqual([d["req_id"] for d in diff["removed"]], ["R3"])
        self.assertEqual(diff["unchanged"], [])

    def test_naive_diff_is_blind_to_text_changes(self):
        naive = ti.naive_diff(["R1", "R2"], ["R1", "R2"])
        self.assertEqual(naive, {"added": [], "removed": []})


class TestAssessmentImpact(unittest.TestCase):
    def _rows(self):
        return [
            {"Req_ID": "R1", "Control_ID": "9.1", "Match_Strength":
             "Partial", "Date_Accessed": "2026-01-15"},
            {"Req_ID": "R2", "Control_ID": "9.1", "Match_Strength":
             "Partial", "Date_Accessed": "2026-01-15"},
        ]

    def test_future_text_change_is_monitor_not_reassess(self):
        events = [{"event_id": "E1", "kind": "amendment",
                   "instrument": "Future Act", "date": "2027-06-01",
                   "affected": ["R1"], "description": "x",
                   "source_ref": "unit test"}]
        impact = ti.assessment_impact(events, self._rows(), REF)
        self.assertEqual(impact[0]["counts_by_class"], {"MONITOR": 1})
        self.assertIn("scheduled for 2027-06-01",
                      impact[0]["assessments"][0]["reason"])

    def test_unknown_kind_is_watchlisted_not_ignored(self):
        events = [{"event_id": "E9", "kind": "mystery",
                   "instrument": "?", "date": "2026-01-01",
                   "affected": ["R1"], "description": "x",
                   "source_ref": "unit test"}]
        impact = ti.assessment_impact(events, self._rows(), REF)
        self.assertEqual(impact[0]["counts_by_class"], {"MONITOR": 1})

    def test_event_with_no_rows_reports_zero(self):
        events = [{"event_id": "E0", "kind": "amendment",
                   "instrument": "Nobody", "date": "2026-01-01",
                   "affected": ["R9"], "description": "x",
                   "source_ref": "unit test"}]
        impact = ti.assessment_impact(events, self._rows(), REF)
        self.assertEqual(impact[0]["assessments_touched"], 0)


# ============================================================== benchmark
class TestBenchmark7A(unittest.TestCase):
    def setUp(self):
        self.data = _load("bench_7A_temporal.json")
        self.gt = self.data["ground_truth"]

    def test_version_states(self):
        for version in self.data["versions"]:
            state, reason = ti.classify_version(version, REF)
            expected_state, expected_substr = self.gt["version_states"][
                version["version_id"]]
            self.assertEqual(state, expected_state, version["version_id"])
            self.assertIn(expected_substr, reason, version["version_id"])

    def test_requirement_timelines(self):
        for req_id, expected in self.gt["requirement_timelines"].items():
            got = ti.requirement_timeline(self.data["versions"], req_id,
                                          REF)
            for key, value in expected.items():
                self.assertEqual(got[key], value, (req_id, key))

    def test_as_of_reconstructions(self):
        for target, expected in (
                (date(2026, 3, 15), self.gt["as_of_2026_03_15"]),
                (REF, self.gt["as_of_2026_12_04"])):
            got = ti.as_of(self.data["versions"], target)
            for req_id, exp in expected.items():
                self.assertEqual(got[req_id], exp, (target, req_id))

    def test_diff_and_naive_baseline(self):
        by_id = {v["version_id"]: v for v in self.data["versions"]}
        old = [by_id[vid] for vid in self.gt["diff_old_snapshot"]]
        new = [by_id[vid] for vid in self.gt["diff_new_snapshot"]]
        diff = ti.diff_versions(old, new)
        expected = self.gt["diff_expected"]
        for key in ("added", "removed", "changed_text", "changed_dates",
                    "unchanged"):
            self.assertEqual([d["req_id"] for d in diff[key]],
                             expected[key], key)
        naive = ti.naive_diff([v["req_id"] for v in old],
                              [v["req_id"] for v in new])
        self.assertEqual(naive, self.gt["naive_diff_expected"])
        # The baseline gap: naive finds 0 changes, the engine 2.
        self.assertEqual(len(naive["added"]) + len(naive["removed"]), 0)
        self.assertEqual(len(diff["changed_text"]), 2)

    def test_assessment_impact(self):
        impact = ti.assessment_impact(self.data["events"],
                                      self.data["mappings"], REF)
        by_event = {item["event_id"]: item for item in impact}
        for event_id, expected in self.gt[
                "assessment_impact_expected"].items():
            got = by_event[event_id]
            self.assertEqual(got["assessments_touched"],
                             expected["assessments_touched"], event_id)
            self.assertEqual(got["counts_by_class"],
                             expected["counts_by_class"], event_id)
            self.assertEqual(sorted(a["row_id"]
                                    for a in got["assessments"]),
                             expected["row_ids"], event_id)


# ============================================================== real data
class TestRealData7A(unittest.TestCase):
    def test_package_timeline_states(self):
        result = ti.run()
        # 101 requirements + IR-8547 as a versioned standard.
        self.assertEqual(result["requirements_scored"], 102)
        # 6 CO + 13 CA phased rows are not yet effective; the rest
        # of the current versions are in force.
        self.assertEqual(result["counts_by_state"],
                         {"CURRENTLY_REQUIRED": 83,
                          "NOT_YET_EFFECTIVE": 19})
        self.assertEqual(result["scheduled_change_requirements"], [])

    def test_omnibus_diff_and_naive_baseline(self):
        result = ti.run()
        diff = result["omnibus_diff"]
        self.assertEqual([d["req_id"] for d in diff["changed_text"]],
                         ["EU-AIA-ART10", "EU-AIA-ART5", "EU-AIA-ART6"])
        self.assertEqual(diff["added"], [])
        self.assertEqual(diff["removed"], [])
        self.assertEqual(result["naive_baseline_diff"],
                         {"added": [], "removed": []})
        self.assertEqual(result["baseline_comparison"]
                         ["naive_changes_found"], 0)
        self.assertEqual(result["baseline_comparison"]
                         ["temporal_changes_found"], 3)

    def test_as_of_either_side_of_the_omnibus(self):
        result = ti.run()
        pre = result["as_of_2026_07_01"]["EU-AIA-ART10"]
        self.assertEqual(pre["version_id"],
                         "EU-AIA-ART10@v2024-pre-omnibus")
        self.assertEqual(pre["state"], "IN_FORCE")
        post = result["as_of_reference_date"]["EU-AIA-ART10"]
        self.assertEqual(post["version_id"], "EU-AIA-ART10@current")
        self.assertEqual(post["state"], "IN_FORCE")
        # Colorado on 1 July 2026: SB 24-205 repealed 14 May, SB
        # 26-189 not effective until 1 January 2027 — a genuine gap.
        co = result["as_of_2026_07_01"]["CO-SB26189-1701"]
        self.assertEqual(co["state"], "NOT_IN_FORCE")
        self.assertEqual(co["nearest_past"],
                         "CO-SB26189-1701@sb24-205")
        self.assertEqual(co["nearest_future"],
                         "CO-SB26189-1701@current")
        # IR 8547: draft in force in July 2026, final by December.
        self.assertEqual(
            result["as_of_2026_07_01"]["IR-8547"]["version_id"],
            "IR-8547@draft-2024-11")
        self.assertEqual(
            result["as_of_reference_date"]["IR-8547"]["version_id"],
            "IR-8547@final-2026-10")

    def test_assessment_impact_counts(self):
        result = ti.run()
        by_event = {item["event_id"]: item
                    for item in result["assessment_impact"]}
        # ART5 (4 rows) + ART6 (3) + ART10 (5) = 12 REASSESS.
        self.assertEqual(
            by_event["EU-OMNIBUS-2026-1744"]["counts_by_class"],
            {"REASSESS": 12})
        # All 47 CO mappings: repeal REASSESS, stay MONITOR,
        # phase-in REVIEW_DATES.
        self.assertEqual(
            by_event["CO-SB26189-REPEAL-REPLACE"]["counts_by_class"],
            {"REASSESS": 47})
        self.assertEqual(
            by_event["CO-ENFORCEMENT-STAY"]["counts_by_class"],
            {"MONITOR": 47})
        self.assertEqual(
            by_event["CO-EFF-2027"]["counts_by_class"],
            {"REVIEW_DATES": 47})
        # 14 Annex III requirements, 76 mappings.
        self.assertEqual(
            by_event["EU-ANNEX-III-2027"]["counts_by_class"],
            {"REVIEW_DATES": 76})
        # IR 8547 touches no mapping row (it is a standard, not a
        # mapped requirement).
        self.assertEqual(
            by_event["NIST-IR8547-FINAL"]["assessments_touched"], 0)

    def test_run_is_json_serialisable(self):
        result = ti.run()
        json.dumps(result)


if __name__ == "__main__":
    unittest.main()
