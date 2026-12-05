# Changelog

> **NOT YET ATTORNEY-REVIEWED.** This is a public preview, not legal advice.
> **Last verified:** 2 December 2026. **Next check:** 18 February 2027.

## 4 December 2026 — Repository accuracy and consistency remediation (Pass 4)

- **AB 1405 rows corrected.** The two CA-AB1405-11549-82 rows cited the Orrick law-firm PDF while claiming "Official text read". They are now "Secondary (law firm)", Date_Accessed 2026-11-21 (the Orrick read); the §11549.83.5 advertising claim still rests on the Orrick PDF. The 24 November 2026 U-16 close record said the rows were "Official text read" — that was a classification error, corrected here. The leginfo chaptered text was opened 24 Nov 2026 for §§11549.84–11549.86 only (the requirement Notes now say so). Source_Type is now 121 "Official text read" and 2 "Secondary (law firm)". The two SB 813 rows now cite the leginfo bill-text URL instead of the bill-status URL.
- **Terminology.** "69 controls" is replaced by the 31 clause/subclause + 38 Annex A formulation; "control" is now used only for Annex A controls and clause/subclause items are called "mapped items" (the `Control_ID` column name is retained for stability). See the new [ISO-42001-CONTROLS.md](../ISO-42001-CONTROLS.md).
- **Medium coverage stated plainly.** The data dictionary now says the open-item case covers all 34 Medium rows (U-05→12, U-06→4, U-08→4, U-09/U-10→10, U-11→4), not "four rows". "Sources were verified on 24 November 2026" is now "Sources were read 21–24 November 2026 (latest read 24 November 2026)".
- **"Disclosure verification tool".** The three bare shorthands now read "disclosure verification tool". The historical rename note on CA-SB942-22757-2 is unchanged — it correctly records that SB 1000 renamed the tool.
- **Counts re-verified, unchanged:** 40 requirements, 123 mappings (88 Partial / 35 None / 0 Full), 89 High / 34 Medium. Full audit record: [AUDIT_REMEDIATION_REPORT.md](../AUDIT_REMEDIATION_REPORT.md).

## 2 December 2026

The 28 CPPA rows were compared by Johnathan Payne on 2 December 2026 and upgraded to High. Confidence now 89 High / 34 Medium.

## v0.1-preview — 24 November 2026

Note: the confidence figures in this section are corrected from the figures first published on 24 November 2026. The 23 November figure of 33 High counted the 28 CPPA rows as High, but they were held at Medium pending a spot-check, so the running totals were 44, 51, and 61 High — not 72, 79, and 89. The upgrade counts (39, 7, and 10 rows) are unchanged.

U-04 closed: Civil Code §3111 read directly on leginfo 24 Nov 2026; matches the Justia mirror reading. 12 mapping rows (CA-AB2013-3111) now Source_Type 'Official text read', Date_Accessed 2026-11-24, Source_URL the leginfo page. Confidence stays Medium — U-05 (Ninth Circuit decision, No. 26-1591) still bears on the requirement. §3110 was not opened (scope context only; no requirement row). 15 open items remain.

U-14 closed: SB 942 amendment chaptered texts (SB 1000, AB 853, AB 2713) read directly on leginfo 24 Nov 2026; substance matches the text checked. 14 mapping rows (CA-SB942-*) now Source_Type 'Official text read', Date_Accessed 2026-11-24 (Source_URLs were already the leginfo bill text pages). Confidence stays Medium — U-07 (codified read) still bears on all six SB 942 requirements and U-08 still bears on §22757.3. One correction: §22757.3 was not amended by AB 853 — its Citation and Notes now cite SB 1000 only. §22757.3 codified page also opened 24 Nov 2026 (U-07 still open). 14 open items remain.

CA-SB947-1520 added: new requirement row for the §1520(a)–(c) ADS definition and exclusions, added as a definitions provision. Citation and summary from the SB 947 chaptered text; Theme 'ADS definition and scope', Effective_Date 2027-07-01, Status Phased, Snapshot_Date 2026-11-24. The row has no mappings (a definitions provision). Definition read from the SB 947 chaptered text 24 Nov 2026; U-13 close and U-09 codified read still pending. Requirements 39 → 40; mappings stay 123.

U-12, U-01 and U-02 closed: full chaptered text of SB 53 (Stats. 2025, Ch. 138) read directly on leginfo 24 Nov 2026; substance matches the text checked — BPC §§22757.10–22757.16 duties (definitions and thresholds, frontier AI framework, transparency reports, internal-use summaries, false-statement ban and redactions, incident reporting, enforcement) and the SEC. 4 whistleblower chapter (Lab. Code §§1107–1107.1 disclosure protections, anti-retaliation, notice, anonymous internal process; §1107.2 confirmed as a single interpretive sentence — loss of equity value does not count as damage to or loss of property, with no standalone affirmative developer duty). 46 mapping rows (CA-SB53-*) now Source_Type 'Official text read', Date_Accessed 2026-11-24 (Source_URLs were already the leginfo bill text page, except the two CA-SB53-1107.1 rows, whose Source_URLs were mirrors). 39 rows upgraded to High; the 7 rows on CA-SB53-22757-12D and CA-SB53-22757-13 stay Medium — U-03 (CalOES submission portal) still bears on them. Confidence now 44 High / 79 Medium. 11 open items remain.

U-13 closed: chaptered text of SB 947 (Stats. 2026, Ch. 859, approved 30 Sep 2026, operative 1 Jul 2027) read directly on leginfo 24 Nov 2026; substance matches the text checked — ADS definition and exclusions §1520(c), prohibited uses §1522(a), no-sole-reliance and human corroboration §1522(b)–(c), employee data-description right §1522(d)–(e), standalone written post-use notice §1524, anti-retaliation §1526, $500/violation civil penalty §1526.1(e), CBA waiver §1526.5, federal aviation/defense/space carve-out §1526.6. 10 mapping rows (CA-SB947-*) now Source_Type 'Official text read', Date_Accessed 2026-11-24 (Source_URLs were already the leginfo bill text page). Confidence stays Medium — U-09 (codified Lab. Code §§1520–1526.7 read) and U-10 (Labor Commissioner guidance) still bear on all three SB 947 requirements; the codified LAB §1520 (and §§1521–1526.7) code pages were not opened. The CA-SB947-1520 row's Notes now record the U-13 close. 10 open items remain.

U-03 closed: CalOES TFAIA submission portal (Kaseware) opened 24 Nov 2026 and live; the 'Please select your submission type' dropdown was expanded the same day (screenshot) and lists three options: 'Submit a critical safety incident report', a summary of catastrophic-risk assessments from internal frontier-model use (paraphrase, not a quote), and 'File an amendment to a previously submitted incident report'. Both submission paths confirmed by name; the amendment option corroborates the (c)(3) amended-reports note on CA-SB53-22757-13. No test submission executed. 7 mapping rows (CA-SB53-22757-12D: 3, CA-SB53-22757-13: 4) upgraded to High. Confidence now 51 High / 72 Medium. 9 open items remain.

U-07 closed: codified BPC §§22757.1–22757.6 read directly on leginfo 24 Nov 2026; substance matches the text checked (definitions incl. the eight 'minor modification' items in §22757.1(l)(1)–(8), disclosure verification tool, latent disclosure incl. the §22757.3(a)(1) link option, $5,000 penalty and §22757.4(c) abatement, videogames and assistive-technology exemptions, operative date 2 Aug 2026 per §22757.6 as amended by AB 853, Ch. 674, Sec. 6). 10 mapping rows upgraded to High (CA-SB942-22757-2: 2, CA-SB942-22757-3-1: 2, CA-SB942-22757-3-2: 2, CA-SB942-22757-3-3: 3, CA-SB942-22757-4-1: 1); the 4 CA-SB942-22757-3 rows stay Medium under U-08. Confidence now 61 High / 62 Medium. 8 open items remain.

U-15 closed: SB 813 chaptered text §§8898.3–8898.4 read directly on leginfo 24 Nov 2026; substance matches the text checked (§8898.3 annual IVO report to the Agency and Legislature, no sooner than 12 months after designation, with redaction justification and 5-year unredacted retention; §8898.4 non-mandate/non-endorsement rules; §8898.4(b) an audit under a Chapter 14 standard is relevant to, but not conclusive of, an action alleging harm). The two CA-SB813-8898 rows are now 'Official text read', Date_Accessed 2026-11-24; confidence stays Medium (U-11 still bears). U-16 closed: AB 1405 chaptered text §§11549.84–11549.86 read directly on leginfo 24 Nov 2026; substance matches the text checked (§11549.84 violation investigations and removal with notice and cure/contest opportunity, plus CBA referral/investigation duties; §11549.85 APA rulemaking authority; §11549.86(a)–(b) preservation of prior-operative audits and non-endorsement provision). The two CA-AB1405-11549-82 rows are now 'Official text read', Date_Accessed 2026-11-24; confidence stays Medium (U-11 still bears). The §11549.83.5 advertising claim still rests on the Orrick law-firm PDF. Source_Type is now 123 'Official text read' across all rows; Date_Accessed is filled on all 123 rows. Confidence unchanged at 61 High / 62 Medium. 6 open items remain.

## v0.1-preview — 23 November 2026

First public preview of the California module: 39 requirements from seven
California laws (AB 2013, SB 942, the CCPA ADMT / risk-assessment /
cybersecurity-audit regulations, the FEHA employment ADS regulations,
SB 947, SB 53, SB 813 / AB 1405), mapped to ISO/IEC 42001 mapped items in 123
mappings — 88 Partial, 35 None, 0 Full. Confidence: 33 High, 90 Medium.
The 28 rows resting on the official CPPA approved text were held at Medium
pending a spot-check.
16 open items (U-01–U-16), listed in [docs/triage.md](docs/triage.md#open-items).
First published on GitHub.

Sources first verified 24 November 2026; CPPA spot-check 2 December 2026. Next check 18 February 2027.

Not yet attorney-reviewed.
