"""Tests for the Phase 3 (Pass 7.2) Complete Source Verification Engine.

Stdlib unittest only, no network. All fixtures are SYNTHETIC (labelled
``SYN-``) except the real-data tests at the end, which run the engine
over the adapted 82-row PQC source catalogue and assert structural
invariants plus the measured distribution recorded in
``algorithms/SOURCE_VERIFICATION_ENGINE.md`` (re-measure, do not copy
blindly, if the catalogue changes).
"""

import sys
import tempfile
import unittest
from pathlib import Path

PKG = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(PKG))

from algorithms import source_verification as sv

PASSAGE_A = ("The standard specifies ML-KEM-768 as the key encapsulation "
             "mechanism for all new systems after 2030")
PASSAGE_B = ("Agencies must inventory vulnerable systems and report "
             "annually until the migration is complete in 2035")


def _rec(sid, **over):
    """SYNTHETIC verification-record fixture (contract schema)."""
    rec = {
        "Source_ID": sid,
        "Source_Title": "Module-Lattice-Based Key-Encapsulation Mechanism Standard",
        "Issuing_Authority": "NIST",
        "Original_URL": "https://www.nist.gov/publications/example-standard",
        "Canonical_URL": "https://www.nist.gov/publications/example-standard",
        "Publication_Date": "2024-08-13",
        "Effective_Date": "2024-08-13",
        "Revision_or_Version": "Final",
        "Retrieval_Timestamp": "2026-12-04",
        "Verification_Timestamp": "2026-12-04",
        "Verification_Method": "primary-live",
        "Primary_or_Secondary": "primary",
        "Source_Status": "Final",
        "Quoted_Passage_or_Evidence_Locator": PASSAGE_A,
        "Jurisdiction": "US",
        "Applicability_Limitations": "All",
        "Confidence": "High",
        "Outstanding_Verification_Requirements": "None",
    }
    rec.update(over)
    return rec


class TestAuthorityClassification(unittest.TestCase):
    def test_primary_standard_is_class_C(self):
        cls, score, _ = sv.classify_source(_rec("SYN-A1"))
        self.assertEqual(cls, "C")
        self.assertEqual(score, 0.95)

    def test_primary_law_is_class_A(self):
        rec = _rec("SYN-A2", Source_Title="Quantum Readiness Act",
                   Issuing_Authority="US Congress",
                   Source_Status="Federal law (in force)")
        cls, score, _ = sv.classify_source(rec)
        self.assertEqual(cls, "A")
        self.assertEqual(score, 1.00)

    def test_government_guidance_is_class_B(self):
        rec = _rec("SYN-A3", Source_Title="CNSA 2.0 FAQ",
                   Issuing_Authority="NSA",
                   Source_Status="Final (FAQ version 2.2)")
        cls, score, _ = sv.classify_source(rec)
        self.assertEqual(cls, "B")
        self.assertEqual(score, 0.85)

    def test_vendor_is_class_G(self):
        rec = _rec("SYN-A4", Source_Title="Keeping HTTPS Connections Safe",
                   Issuing_Authority="Google Chrome (security blog)",
                   Primary_or_Secondary="primary")
        cls, score, _ = sv.classify_source(rec)
        self.assertEqual(cls, "G")
        self.assertEqual(score, 0.20)

    def test_subject_mention_does_not_make_vendor(self):
        # SYNTHETIC regression: an independent assessment OF
        # Anthropic's work is secondary research, not a vendor
        # publication — vendor/industry/interpretation signals are
        # read from the ISSUING AUTHORITY, never the title.
        rec = _rec("SYN-A6",
                   Source_Title="Initial Assessment of Anthropic's "
                                "Findings on Lattice Cryptography",
                   Issuing_Authority="Cryptography Incident Review Group",
                   Primary_or_Secondary="secondary",
                   Verification_Method="secondary-corroborated")
        cls, score, _ = sv.classify_source(rec)
        self.assertEqual(cls, "E")
        self.assertEqual(score, 0.45)

    def test_unverified_is_class_H_regardless_of_issuer(self):
        rec = _rec("SYN-A5", Source_Status="unverified",
                   Original_URL="", Canonical_URL="",
                   Quoted_Passage_or_Evidence_Locator="")
        cls, score, _ = sv.classify_source(rec)
        self.assertEqual(cls, "H")
        self.assertEqual(score, 0.00)
        rec = _rec("SYN-A5", Source_Status="unverified",
                   Original_URL="", Canonical_URL="",
                   Quoted_Passage_or_Evidence_Locator="")
        cls, score, _ = sv.classify_source(rec)
        self.assertEqual(cls, "H")
        self.assertEqual(score, 0.00)

    def test_deadline_does_not_mean_dead(self):
        # REGRESSION (Pass 7.2 assembly): _is_unverified substring-matched
        # "dead" inside "deadline", so EU-NIS2 — primary-live, EUR-Lex,
        # "In force (transposition deadline 17 Oct 2024)" — was class H.
        # Single-word signals now match on whole words only.
        rec = _rec("SYN-A7", Source_Status="In force (transposition "
                   "deadline 17 Oct 2024)")
        cls, _, _ = sv.classify_source(rec)
        self.assertNotEqual(cls, "H")
        # A genuine whole-word "dead" still means unverified.
        rec = _rec("SYN-A8", Source_Status="Link dead",
                   Original_URL="", Canonical_URL="",
                   Quoted_Passage_or_Evidence_Locator="")
        cls, score, _ = sv.classify_source(rec)
        self.assertEqual(cls, "H")
        self.assertEqual(score, 0.00)
        # Real data: EU-NIS2 in the finished records file is not class H.
        records, _ = sv.load_verification_records(
            PKG / "pqc/standards/source_verification_records.csv")
        nis2 = next(r for r in records if r["Source_ID"] == "EU-NIS2")
        cls, _, _ = sv.classify_source(nis2)
        self.assertNotEqual(cls, "H")

    def test_date_not_verified_does_not_mean_source_unverified(self):
        # REGRESSION (Pass 7.2 assembly): CNSSP-15 is an in-force policy
        # whose ORIGINAL PUBLICATION DATE is unverified; the engine read
        # "not verified" in its status as the source being unverified
        # and gave it class H. A date-qualified "not verified" must not
        # trigger H; a source-qualified one still must.
        rec = _rec("SYN-A9", Source_Status="In force (policy); original "
                   "publication date not verified",
                   Issuing_Authority="CNSSP 15 (Committee on National "
                   "Security Systems Policy 15)")
        cls, _, _ = sv.classify_source(rec)
        self.assertNotEqual(cls, "H")
        rec = _rec("SYN-A10", Source_Status="Source not verified",
                   Original_URL="", Canonical_URL="",
                   Quoted_Passage_or_Evidence_Locator="")
        cls, score, _ = sv.classify_source(rec)
        self.assertEqual(cls, "H")
        self.assertEqual(score, 0.00)
        # Real data: CNSSP-15 in the finished records file is not class H.
        records, _ = sv.load_verification_records(
            PKG / "pqc/standards/source_verification_records.csv")
        cnssp = next(r for r in records
                     if r["Source_ID"] == "NSA-CNSSP-15")
        cls, _, _ = sv.classify_source(cnssp)
        self.assertNotEqual(cls, "H")


class TestFreshness(unittest.TestCase):
    def test_fresh_primary_standard(self):
        score, _ = sv.freshness_score(_rec("SYN-F1"))
        self.assertEqual(score, 1.00)

    def test_stale_secondary_research(self):
        rec = _rec("SYN-F2", Primary_or_Secondary="secondary",
                   Issuing_Authority="Research Institute",
                   Source_Title="Post-Quantum Survey 2020",
                   Publication_Date="2020-01-01",
                   Retrieval_Timestamp="2020-06-01",
                   Verification_Timestamp="2020-06-01",
                   Verification_Method="secondary-corroborated")
        score, reason = sv.freshness_score(rec)
        self.assertEqual(score, 0.00)
        self.assertIn("very stale", reason)

    def test_missing_dates_is_null_not_zero(self):
        rec = _rec("SYN-F3", Publication_Date="",
                   Retrieval_Timestamp="", Verification_Timestamp="")
        score, reason = sv.freshness_score(rec)
        self.assertIsNone(score)
        self.assertIn("no verification", reason)

    def test_class_H_freshness_is_null(self):
        rec = _rec("SYN-F4", Source_Status="unverified",
                   Original_URL="", Canonical_URL="",
                   Quoted_Passage_or_Evidence_Locator="")
        score, _ = sv.freshness_score(rec)
        self.assertIsNone(score)


class TestCompleteness(unittest.TestCase):
    def test_full_record_scores_one(self):
        score, missing, trace = sv.completeness_score(_rec("SYN-C1"))
        self.assertEqual(score, 1.00)
        self.assertEqual(missing, [])
        self.assertEqual(trace, [])

    def test_missing_fields_listed(self):
        rec = _rec("SYN-C2", Effective_Date="", Confidence="",
                   Quoted_Passage_or_Evidence_Locator="")
        score, missing, trace = sv.completeness_score(rec)
        self.assertEqual(missing, ["Effective_Date",
                                   "Quoted_Passage_or_Evidence_Locator",
                                   "Confidence"])
        self.assertIn("Quoted_Passage_or_Evidence_Locator", trace)
        self.assertAlmostEqual(score, 15 / 18, places=3)


class TestDuplicateVsIndependent(unittest.TestCase):
    def test_two_websites_same_claim_are_derivative_not_corroboration(self):
        # SYNTHETIC: same quoted passage, different vendor/industry URLs.
        a = _rec("SYN-D1", Issuing_Authority="Vendor Blog A",
                 Original_URL="https://blog-a.example.com/pqc-deadlines",
                 Canonical_URL="https://blog-a.example.com/pqc-deadlines",
                 Primary_or_Secondary="secondary",
                 Verification_Method="secondary-corroborated")
        b = _rec("SYN-D2", Issuing_Authority="Vendor Blog B",
                 Original_URL="https://blog-b.example.com/pqc-deadlines",
                 Canonical_URL="https://blog-b.example.com/pqc-deadlines",
                 Primary_or_Secondary="secondary",
                 Verification_Method="secondary-corroborated")
        groups, ind = sv.analyse_claim_groups([a, b])
        self.assertEqual(groups[0]["verdict"], "derivative_only")
        self.assertEqual(ind["SYN-D2"][0], 0.00)  # copy adds nothing
        self.assertEqual(ind["SYN-D1"][0], 0.50)  # origin, not corroboration

    def test_same_url_is_duplicate(self):
        a = _rec("SYN-D3")
        b = _rec("SYN-D4")  # identical URL and passage
        groups, ind = sv.analyse_claim_groups([a, b])
        self.assertEqual(groups[0]["derivation_edges"][0]["relation"],
                         "duplicate")
        self.assertEqual(ind["SYN-D4"][0], 0.00)

    def test_two_genuinely_independent_sources_corroborate(self):
        # SYNTHETIC: same claim (same title + authority, so one claim
        # group), different registrable domains, no quoted passage on
        # either — so neither passage fingerprint nor domain matches.
        a = _rec("SYN-D5", Quoted_Passage_or_Evidence_Locator="")
        b = _rec("SYN-D6",
                 Original_URL="https://research.example.org/ml-kem-review",
                 Canonical_URL="https://research.example.org/ml-kem-review",
                 Primary_or_Secondary="secondary",
                 Verification_Method="secondary-corroborated",
                 Quoted_Passage_or_Evidence_Locator="")
        groups, ind = sv.analyse_claim_groups([a, b])
        self.assertEqual(groups[0]["verdict"], "independent_corroboration")
        self.assertEqual(ind["SYN-D5"][0], 1.00)
        self.assertEqual(ind["SYN-D6"][0], 1.00)

    def test_syndicated_same_domain_is_derivative(self):
        a = _rec("SYN-D7", Original_URL="https://news.example.com/pqc-1",
                 Canonical_URL="https://news.example.com/pqc-1")
        b = _rec("SYN-D8", Original_URL="https://news.example.com/pqc-2",
                 Canonical_URL="https://news.example.com/pqc-2",
                 Quoted_Passage_or_Evidence_Locator="")
        a["Quoted_Passage_or_Evidence_Locator"] = ""
        groups, ind = sv.analyse_claim_groups([a, b])
        self.assertEqual(groups[0]["verdict"], "derivative_only")
        self.assertEqual(ind["SYN-D8"][0], 0.00)


class TestSuperseded(unittest.TestCase):
    def test_later_revision_supersedes_earlier(self):
        old = _rec("SYN-S1", Publication_Date="2020-05-01",
                   Revision_or_Version="Rev. 1",
                   Source_Title="Migration Guidance",
                   Issuing_Authority="NIST")
        new = _rec("SYN-S2", Publication_Date="2024-11-01",
                   Revision_or_Version="Rev. 1 Update 1",
                   Source_Title="Migration Guidance",
                   Issuing_Authority="NIST",
                   Original_URL="https://www.nist.gov/publications/other",
                   Canonical_URL="https://www.nist.gov/publications/other")
        sup = sv.detect_superseded([old, new])
        self.assertIn("SYN-S1", sup)
        self.assertEqual(sup["SYN-S1"]["superseded_by"], "SYN-S2")
        self.assertNotIn("SYN-S2", sup)

    def test_explicit_withdrawn_marker(self):
        rec = _rec("SYN-S3", Source_Status="Withdrawn — superseded by Rev. 2")
        sup = sv.detect_superseded([rec])
        self.assertIn("SYN-S3", sup)
        self.assertIsNone(sup["SYN-S3"]["superseded_by"])


class TestContradictorySources(unittest.TestCase):
    def test_both_positions_preserved_never_auto_resolved(self):
        # SYNTHETIC: same claim (same title + authority, no passage),
        # disagreeing on Source_Status.
        a = _rec("SYN-X1", Source_Status="Final",
                 Quoted_Passage_or_Evidence_Locator="")
        b = _rec("SYN-X2", Source_Status="Draft (not final)",
                 Original_URL="https://www.nist.gov/publications/other",
                 Canonical_URL="https://www.nist.gov/publications/other",
                 Primary_or_Secondary="secondary",
                 Verification_Method="secondary-corroborated",
                 Quoted_Passage_or_Evidence_Locator="")
        disputes = sv.detect_disputes([a, b])
        self.assertEqual(len(disputes), 1)
        d = disputes[0]
        self.assertIn("Source_Status", d["disputed_points"])
        self.assertEqual(len(d["positions"]), 2)
        self.assertEqual(d["resolution"],
                         "unresolved — requires authority evaluation")
        self.assertEqual(d["higher_authority_position"], "SYN-X1")
        # Newest must not win automatically: the draft is not newer here
        # in any case, and the rule is structural — resolution is never
        # a selection.
        self.assertNotIn("selected", d["resolution"])

    def test_agreeing_sources_produce_no_dispute(self):
        a = _rec("SYN-X3", Quoted_Passage_or_Evidence_Locator="")
        b = _rec("SYN-X4", Quoted_Passage_or_Evidence_Locator="",
                 Original_URL="https://www.nist.gov/publications/other",
                 Canonical_URL="https://www.nist.gov/publications/other")
        self.assertEqual(sv.detect_disputes([a, b]), [])


class TestBrokenLinkAndDates(unittest.TestCase):
    def test_broken_link_syntax(self):
        rec = _rec("SYN-L1", Original_URL="not a url",
                   Canonical_URL="not a url")
        status, _ = sv.check_link(rec)
        self.assertEqual(status, "broken_syntax")

    def test_missing_url_is_broken(self):
        rec = _rec("SYN-L2", Original_URL="", Canonical_URL="")
        status, _ = sv.check_link(rec)
        self.assertEqual(status, "broken_syntax")

    def test_valid_url_is_not_live_checked_offline(self):
        status, reason = sv.check_link(_rec("SYN-L3"))
        self.assertEqual(status, "not_live_checked")
        self.assertIn("NOT re-checked", reason)

    def test_effective_before_publication_conflict(self):
        rec = _rec("SYN-L4", Publication_Date="2026-06-01",
                   Effective_Date="2026-01-01")
        conflicts = sv.check_dates(rec)
        self.assertEqual([c["type"] for c in conflicts],
                         ["effective_before_publication"])

    def test_in_force_before_effective_conflict(self):
        rec = _rec("SYN-L5", Publication_Date="2026-01-01",
                   Effective_Date="2027-06-01",
                   Source_Status="In force")
        conflicts = sv.check_dates(rec)
        self.assertEqual([c["type"] for c in conflicts],
                         ["in_force_before_effective"])

    def test_consistent_dates_no_conflict(self):
        self.assertEqual(sv.check_dates(_rec("SYN-L6")), [])


class TestJurisdiction(unittest.TestCase):
    def test_mismatch_flagged(self):
        status, _ = sv.check_jurisdiction(_rec("SYN-J1"), "US")
        self.assertEqual(status, "applicable")
        status, _ = sv.check_jurisdiction(
            _rec("SYN-J2", Jurisdiction="Cayman Islands"), "US")
        self.assertEqual(status, "mismatch")

    def test_missing_jurisdiction_is_unknown(self):
        status, _ = sv.check_jurisdiction(_rec("SYN-J3", Jurisdiction=""), "US")
        self.assertEqual(status, "unknown")

    def test_global_record_applies_anywhere(self):
        status, _ = sv.check_jurisdiction(
            _rec("SYN-J4", Jurisdiction="Global"), "EU")
        self.assertEqual(status, "applicable")


class TestMissingRecordFile(unittest.TestCase):
    def test_missing_file_reports_gap_never_crashes(self):
        # Phase 2 landed the real records file (49 rows) as ordered, so the
        # package path no longer exercises the missing-file branch. Use a
        # genuinely absent path in a temp dir instead.
        with tempfile.TemporaryDirectory() as tmp:
            records, coverage = sv.load_verification_records(
                Path(tmp) / "no-such-records.csv")
        self.assertEqual(records, [])
        self.assertFalse(coverage["file_present"])
        self.assertEqual(coverage["coverage"], 0.0)
        self.assertIn("absent", coverage["gap"])

    def test_run_with_no_records_reports_zero_coverage(self):
        result = sv.run(records=[])
        self.assertEqual(result["records_assessed"], 0)
        self.assertEqual(result["summary_counts"]["flagged_records"], 0)
        self.assertIn("No composite score", result["disclaimer"])

    def test_no_composite_anywhere(self):
        result = sv.run(records=[_rec("SYN-N1")])
        self.assertNotIn("composite", str(result).lower().replace(
            "no composite score", "").replace(
            "composite score is produced", ""))


class TestRealCatalogue(unittest.TestCase):
    """REAL data: the adapted 82-row PQC source catalogue."""

    def test_catalogue_loads_and_runs(self):
        result = sv.run_catalogue(PKG)
        self.assertEqual(result["records_assessed"], 82)
        self.assertEqual(result["coverage"]["records_loaded"], 82)
        self.assertIn("INFERRED", result["source"])

    def test_catalogue_distribution_is_measured_not_fabricated(self):
        # The live catalogue is owned by Phase 2 and may be mid-edit
        # (it changed during this run), so the live-file test asserts
        # structural invariants only. Exact pinned numbers live in
        # test_baseline_catalogue_distribution below, run against the
        # frozen baseline copy.
        result = sv.run_catalogue(PKG)
        dist = result["authority_class_distribution"]
        self.assertEqual(sum(dist.values()), 82)
        self.assertEqual(dist.get("H", 0), 0)
        self.assertEqual(dist.get("D", 0), 0)
        self.assertGreater(dist.get("C", 0), 20)  # standards dominate
        self.assertGreater(dist.get("E", 0), 20)  # secondary-corroborated
        self.assertGreaterEqual(dist.get("A", 0), 1)

    def test_baseline_catalogue_distribution(self):
        # PINNED against the frozen Pass 7.1 baseline copy
        # (/tmp/pass72-baseline), measured 2026-12-04. If the baseline
        # copy is absent this test is skipped, never failed.
        baseline = Path("/tmp/pass72-baseline")
        if not (baseline / "pqc/standards/source_catalogue.csv").exists():
            self.skipTest("baseline copy absent")
        result = sv.run_catalogue(baseline)
        dist = result["authority_class_distribution"]
        self.assertEqual(dist, {"A": 3, "B": 15, "C": 25, "E": 34,
                                "F": 3, "G": 2})
        self.assertEqual(result["summary_counts"]["shared_urls"], 14)
        self.assertEqual(
            result["summary_counts"]["records_sharing_a_url"], 34)
        self.assertEqual(
            result["summary_counts"]["superseded_records"], 3)
        self.assertEqual(result["summary_counts"]["disputes"], 0)
        self.assertEqual(result["summary_counts"]["date_conflicts"], 0)

    def test_catalogue_known_rows(self):
        # Pinned against the frozen baseline copy (the live file is
        # Phase 2's and was mid-edit during this run).
        baseline = Path("/tmp/pass72-baseline")
        if not (baseline / "pqc/standards/source_catalogue.csv").exists():
            self.skipTest("baseline copy absent")
        result = sv.run_catalogue(baseline)
        by_id = {r["Source_ID"]: r for r in result["records"]}
        # NIST FIPS 203: primary standard, fresh, complete-ish.
        fips = by_id["NIST-FIPS-203"]
        self.assertEqual(fips["authority_class"], "C")
        self.assertEqual(fips["dimensions"]["freshness"], 1.00)
        # FIPS 206: draft, no publication date — but freshness is
        # driven by the latest date, and the record was verified
        # 2026-12-04, so it scores fresh; the missing publication
        # date shows up in completeness instead.
        f206 = by_id["NIST-FIPS-206"]
        self.assertEqual(f206["authority_class"], "C")
        self.assertEqual(f206["dimensions"]["freshness"], 1.00)
        self.assertIn("Publication_Date", f206["missing_fields"])
        # Chrome announcement: vendor publication.
        chrome = by_id["GOOGLE-CHROME-P256"]
        self.assertEqual(chrome["authority_class"], "G")
        # CIMA consultation paper: primary law-kind instrument, proposed.
        cima = by_id["KY-CIMA-RSOG"]
        self.assertEqual(cima["authority_class"], "A")
        # The three freshness-null rows were verified 2026-12-05, one
        # day AFTER the package reference date 2026-12-04, so their
        # freshness is null (future-dated), not scored.
        for sid in ("NIST-HQC", "US-EO-14412", "KY-CIMA-RSOG"):
            self.assertIsNone(by_id[sid]["dimensions"]["freshness"])

    def test_catalogue_shared_urls_detected(self):
        result = sv.run_catalogue(PKG)
        # Canonical URLs are cited by 2+ catalogue rows — a shared
        # source between different publications, not a duplicate
        # claim. No two catalogue rows share a passage fingerprint,
        # so every claim group is single_source and no group counts
        # as independent corroboration: the catalogue as recorded
        # cannot demonstrate corroboration for any claim.
        self.assertGreaterEqual(
            result["summary_counts"]["shared_urls"], 10)
        self.assertGreaterEqual(
            result["summary_counts"]["records_sharing_a_url"], 25)
        self.assertEqual(result["claim_group_verdicts"],
                         {"single_source": 82})
        self.assertEqual(
            result["summary_counts"]["independent_corroboration_groups"], 0)
        # Spot-check: FIPS 204 and FIPS 205 legitimately share the
        # Federal Register notice URL.
        shared = {g["canonical_url"]: g["member_ids"]
                  for g in result["shared_urls"]}
        fr = ("https://govinfo.gov/content/pkg/fr-2024-08-14/html/"
              "2024-17956.htm")
        self.assertIn(fr, shared)
        self.assertEqual(shared[fr], ["NIST-FIPS-204", "NIST-FIPS-205"])


if __name__ == "__main__":
    unittest.main()
