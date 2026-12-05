"""Tests for algorithms/contradiction.py (Pass 7 Phase 1).

Stdlib unittest only, no network. The benchmark row (dataset (h))
is covered end-to-end via the harness; these tests pin the detector's
rules, the negation guards, and the calibrated real-data finding set
(6 findings, all none_strength_substantive_evidence — see the module
docstring for why the other rules fire 0 times on the real CSVs).
Run from the repository root:

    python3 -m unittest tests.test_contradiction -v
"""

import csv
import unittest
from pathlib import Path

from algorithms.contradiction import (
    check_row,
    detect_contradictions,
    run,
)

PKG_ROOT = Path(__file__).resolve().parent.parent


def row(req="CA-SYN-X1", control="A.5.1", strength="Partial",
        gap="", rationale="", evidence="risk register; policy document",
        source_url="https://example.org/syn/benchmark-source",
        source_type="Official text read"):
    return {"Req_ID": req, "Control_ID": control,
            "Match_Strength": strength, "Gap": gap,
            "Rationale": rationale, "Evidence_Examples": evidence,
            "Source_URL": source_url, "Source_Type": source_type}


def kinds(findings):
    return sorted(f["kind"] for f in findings)


class TestBenchmarkRow(unittest.TestCase):
    def test_benchmark_row_h_is_flagged(self):
        # The exact dataset (h) row: Partial, Gap/Rationale state
        # the control addresses nothing.
        r = row(req="CA-SYN-H1", gap=(
            "The control does not address any part of this "
            "requirement; there is no overlap between the control's "
            "scope and the duty."),
            rationale=(
                "No overlap found; the control is unrelated to this "
                "requirement."))
        found = check_row(r)
        self.assertEqual(len(found), 2)
        self.assertEqual({f["kind"] for f in found},
                         {"partial_strength_total_denial"})
        self.assertEqual({f["row_id"] for f in found},
                         {"CA-SYN-H1 x A.5.1"})
        fields = {f["fields"][1] for f in found}
        self.assertEqual(fields, {"Gap", "Rationale"})
        for f in found:
            self.assertEqual(f["strength"], "Partial")
            self.assertIn("Partial", f["reason"])
            self.assertTrue(f["evidence"])

    def test_detect_contradictions_flags_dataset_h_rows(self):
        from benchmarks.datasets import get_dataset
        ds = get_dataset("unsupported-mapping")
        found = detect_contradictions(ds.mapping_rows)
        self.assertTrue(found)
        self.assertEqual(kinds(found),
                         ["partial_strength_total_denial",
                          "partial_strength_total_denial"])


class TestNoneVerdict(unittest.TestCase):
    def test_none_with_partial_help_is_flagged(self):
        r = row(strength="None",
                gap="The control partly helps by surfacing the harms.",
                rationale="Assessing impact partly evidences the duty.",
                evidence="None — no evidence from this control supports "
                         "the requirement.")
        found = check_row(r)
        self.assertEqual(kinds(found),
                         ["none_strength_partial_help",
                          "none_strength_partial_help"])

    def test_none_with_negated_partial_help_is_not_flagged(self):
        # The real ART5 rows (M-1/M-2): "neither performs nor partly
        # performs" is a denial, not a claim of help.
        r = row(strength="None",
                gap=("Art. 5 imposes no impact-assessment duty at all: "
                     "it prohibits defined practices outright. An "
                     "impact-assessment process neither performs nor "
                     "partly performs a prohibition."),
                rationale=("Clause 6.1.4 is an AI system "
                           "impact-assessment process. Art. 5 contains "
                           "no assessment component."),
                evidence="None — no evidence from this clause item "
                         "supports a prohibition.")
        self.assertEqual(check_row(r), [])

    def test_real_art5_rows_produce_no_findings(self):
        # Regression test for the negation guard on the real CSVs.
        with open(PKG_ROOT / "eu-ai-act" / "data" / "eu_mappings.csv",
                  newline="", encoding="utf-8") as f:
            eu = list(csv.DictReader(f))
        art5 = [x for x in eu if x["Req_ID"] == "EU-AIA-ART5"]
        self.assertEqual(len(art5), 4)
        self.assertEqual(detect_contradictions(art5), [])


class TestPartialVerdict(unittest.TestCase):
    def test_partial_with_rationale_denial_only(self):
        r = row(rationale="No overlap found; the control is unrelated "
                          "to this requirement.")
        found = check_row(r)
        self.assertEqual(len(found), 1)
        self.assertEqual(found[0]["kind"],
                         "partial_strength_total_denial")
        self.assertEqual(found[0]["fields"],
                         ["Match_Strength", "Rationale"])

    def test_aspect_specific_denial_is_not_a_total_denial(self):
        # Normal Partial-row language: the Gap states the boundary
        # of the partial help ("does not prohibit") while claiming
        # help ("partly helps"). Must NOT flag — this is the
        # false-positive guard the whole rule set turns on.
        r = row(gap=("An impact assessment identifies harms; it does "
                     "not prohibit a practice, but it partly helps by "
                     "surfacing the harms."),
                rationale=("The assessment partly evidences the "
                           "screening, though it does not itself "
                           "prohibit anything."))
        self.assertEqual(check_row(r), [])

    def test_partial_with_no_evidence_text_is_flagged(self):
        r = row(evidence="None — no evidence from this control "
                         "supports the requirement.")
        found = check_row(r)
        self.assertEqual(kinds(found), ["partial_strength_no_evidence"])
        self.assertEqual(found[0]["fields"],
                         ["Match_Strength", "Evidence_Examples"])


class TestEvidenceAgainstNone(unittest.TestCase):
    def test_none_with_unqualified_artifacts_is_flagged(self):
        r = row(strength="None",
                evidence=("Published frontier AI framework; annual "
                          "framework review record"))
        found = check_row(r)
        self.assertEqual(kinds(found),
                         ["none_strength_substantive_evidence"])

    def test_none_with_would_evidence_disclaimer_is_not_flagged(self):
        r = row(strength="None",
                evidence=("No artefact exists under this section; a "
                          "risk assessment record would evidence the "
                          "control itself"))
        self.assertEqual(check_row(r), [])

    def test_none_with_shows_the_gap_disclaimer_is_not_flagged(self):
        r = row(strength="None",
                evidence=("Published framework (shows the gap: a "
                          "framework, not a design standard); "
                          "lifecycle procedure (no SB 53 counterpart)"))
        self.assertEqual(check_row(r), [])

    def test_none_with_none_of_these_evidences_is_not_flagged(self):
        r = row(strength="None",
                evidence=("Control-side artifacts only: role competence "
                          "matrix; training records. None of these "
                          "evidences a §1522 duty."))
        self.assertEqual(check_row(r), [])

    def test_none_with_empty_evidence_is_not_flagged(self):
        self.assertEqual(check_row(row(strength="None", evidence="")),
                         [])


class TestGapRationaleDisagreement(unittest.TestCase):
    def test_gap_denies_rationale_claims_help(self):
        r = row(gap="The control does not address any part of this "
                    "requirement.",
                rationale="The control partly helps by surfacing the "
                          "harms.")
        found = check_row(r)
        self.assertIn("gap_rationale_disagreement", kinds(found))
        self.assertIn("partial_strength_total_denial", kinds(found))

    def test_agreeing_fields_do_not_disagree(self):
        r = row(gap="The control does not address any part of this "
                    "requirement.",
                rationale="No overlap found; the control is unrelated "
                          "to this requirement.")
        self.assertNotIn("gap_rationale_disagreement",
                         kinds(check_row(r)))


class TestEquivalence(unittest.TestCase):
    def test_fully_satisfies_on_partial_is_flagged(self):
        r = row(rationale="The control fully satisfies the requirement.")
        found = check_row(r)
        self.assertEqual(kinds(found), ["overstated_equivalence"])
        self.assertEqual(found[0]["fields"], ["Rationale"])

    def test_is_equivalent_to_is_flagged(self):
        r = row(gap="This control is equivalent to the duty.")
        self.assertEqual(kinds(check_row(r)), ["overstated_equivalence"])

    def test_negated_equivalence_is_not_flagged(self):
        # "does not fully satisfy" is partial-help language,
        # consistent with Partial.
        r = row(gap=("The control does not fully satisfy the duty; it "
                     "partly helps by surfacing the harms."),
                rationale="The control partly evidences the duty.")
        self.assertEqual(check_row(r), [])

    def test_equivalence_in_evidence_is_flagged(self):
        r = row(evidence="A register identical to the required record.")
        self.assertIn("overstated_equivalence", kinds(check_row(r)))


class TestSourceReferences(unittest.TestCase):
    def test_source_type_read_but_prose_says_not_read(self):
        r = row(rationale="The consolidated text was not read; the "
                          "claim rests on a summary.")
        found = check_row(r)
        self.assertEqual(kinds(found), ["source_claim_contradicted"])
        self.assertEqual(found[0]["fields"],
                         ["Source_Type", "Rationale"])

    def test_empty_source_url_with_read_asserting_type(self):
        r = row(source_url="")
        found = check_row(r)
        self.assertEqual(kinds(found), ["source_claim_contradicted"])
        self.assertEqual(found[0]["fields"],
                         ["Source_Type", "Source_URL"])

    def test_secondary_source_type_with_not_read_is_not_flagged(self):
        # The source rule only bites when the Source_Type asserts a
        # direct read.
        r = row(source_type="Secondary (law firm)",
                rationale="The text was not read directly.")
        self.assertEqual(check_row(r), [])


class TestEdgeCases(unittest.TestCase):
    def test_full_with_partial_help_is_flagged(self):
        r = row(strength="Full",
                rationale="The control partly helps with the duty.")
        self.assertEqual(kinds(check_row(r)), ["full_strength_not_full"])

    def test_unknown_strength_is_skipped_silently(self):
        self.assertEqual(check_row(row(strength="Maybe")), [])

    def test_missing_fields_do_not_raise(self):
        self.assertEqual(check_row({}), [])
        self.assertEqual(check_row({"Req_ID": "X", "Control_ID": "Y"}),
                         [])

    def test_finding_shape(self):
        r = row(gap="The control does not address any part of this "
                    "requirement.")
        f = check_row(r)[0]
        self.assertEqual(set(f), {"row_id", "req_id", "control_id",
                                  "kind", "fields", "strength",
                                  "reason", "evidence"})
        self.assertEqual(f["row_id"], "CA-SYN-X1 x A.5.1")
        self.assertEqual(f["req_id"], "CA-SYN-X1")
        self.assertEqual(f["control_id"], "A.5.1")

    def test_output_is_sorted_not_input_ordered(self):
        rows = [row(req="CA-SYN-Z9",
                    gap="The control does not address any part."),
                row(req="CA-SYN-A1",
                    gap="The control does not address any part.")]
        found = detect_contradictions(rows)
        self.assertEqual([f["req_id"] for f in found],
                         ["CA-SYN-A1", "CA-SYN-Z9"])

    def test_run_counts_and_flagged_rows(self):
        result = run(mappings=[
            row(req="CA-SYN-H1",
                gap="The control does not address any part."),
            row(req="CA-SYN-H2", gap="The control partly helps.")])
        self.assertEqual(result["rows_scored"], 2)
        self.assertEqual(result["findings_count"], 1)
        self.assertEqual(result["flagged_rows"], ["CA-SYN-H1 x A.5.1"])
        self.assertEqual(result["counts_by_kind"],
                         {"partial_strength_total_denial": 1})


class TestRealData(unittest.TestCase):
    def test_real_csv_finding_set_is_the_calibrated_six(self):
        # Calibrated 4 Dec 2026 (Pass 7 Phase 1): rules (a), (b),
        # (c1), (d), (e) fire 0 times on the real 387 rows; rule
        # (c2) fires on exactly these 6 None rows, whose
        # Evidence_Examples name concrete artifacts with no
        # disclaimer. Findings are review items, not errors.
        result = run()
        self.assertEqual(result["rows_scored"], 387)
        self.assertEqual(result["findings_count"], 6)
        self.assertEqual(result["counts_by_kind"],
                         {"none_strength_substantive_evidence": 6})
        self.assertEqual(result["flagged_rows"], [
            "CA-AB2013-3111 x A.8.2",
            "CA-FEHA-11009 x 6.1.4",
            "CA-SB53-22757-12 x 6.2",
            "CA-SB53-22757-12 x 6.3",
            "CA-SB947-1522 x 9.3.3",
            "CA-SB947-1524 x 9.3.3",
        ])

    def test_preserved_questionable_mappings_are_not_flagged(self):
        # The two preserved mappings (Pass 5/6) stay preserved and
        # are not contradiction findings.
        result = run()
        self.assertNotIn("CA-SB53-22757-12 x A.2.2",
                         result["flagged_rows"])
        self.assertNotIn("NIST-MEASURE-2-12-13 x A.5.5",
                         result["flagged_rows"])


if __name__ == "__main__":
    unittest.main()
