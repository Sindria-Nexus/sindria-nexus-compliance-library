# Audit and Remediation Report — Pass 4

> **NOT YET ATTORNEY-REVIEWED.** This is a public crosswalk, not legal advice.
> **Pass 4 date:** 4 December 2026. **Next check:** 18 February 2027.

## Executive summary

Pass 4 was a full audit and remediation of the crosswalk package (Pass 3c input, 38 files). Five independent read-only audits covered data integrity, California, EU + Colorado, language, and sources + URLs. Every finding was checked against the cited source before a fix was applied; where a fix could not be verified (a blocked official page, an unopened docket), the mapping was preserved and the gap is recorded here under Remaining limitations.

**Headline results**

- **Counts re-verified from the data, unchanged:** 101 requirements, 367 mappings (308 Partial / 59 None / 0 Full), 238 High / 129 Medium. Per framework: California 40/123 (89/34), EU 18/70 (0/70), NIST 37/127 (127/0), Colorado 6/47 (22/25).
- **ISO split verified from the data:** 69 mapped items = 31 Clause 4–10 requirements + 38 Annex A controls. The package previously called all 69 "controls"; every occurrence is corrected, and a new `ISO-42001-CONTROLS.md` lists the 69 items with their classification and the counting convention.
- **Two substantive classification errors corrected:** the two California AB 1405 rows cited a law-firm PDF while claiming "Official text read" (re-typed "Secondary (law firm)"), and the EU Art. 50(2) marking duty was stated as applying from 2 December 2026 when that date is the Art. 111(4) compliance deadline (Art. 50 applies from 2 August 2026).
- **One open item partly closed:** CO-U-05 — the DOJ intervention in *X. AI LLC v. Weiser* is verified from the United States' Complaint in Intervention on justice.gov. Three limbs stay open.
- **Two deliberate data changes:** California Source_Type is now 121 "Official text read" / 2 "Secondary (law firm)"; all 37 NIST requirements change Status from "In effect" to "Current — voluntary guidance". No mapping, confidence, or strength value changed anywhere.
- **Verification dates are now framework-specific throughout:** California 2 December 2026, EU and NIST 1 December 2026, Colorado 4 December 2026. The repo-wide "Last verified: 1 December 2026" banner is gone.

Nothing in this package is attorney-reviewed. Nothing here is legal certification or an independent legal opinion.

## Issues found

Severity: **High** = a false statement about a source, a count, or a legal date; **Medium** = a misleading label, date, or scope statement; **Low** = consistency, wording, or documentation.

| ID | Sev | File(s) | Old | New | Reason / supporting source |
|---|---|---|---|---|---|
| P4-01 | High | `california-preview/data/ca_mappings.csv` (2 rows), `ca_requirements.csv`, `docs/triage.md`, `docs/source-verification.md`, `docs/sources.md`, `data-dictionary.md`, `CHANGELOG.md` | Both CA-AB1405-11549-82 rows: Source_Type "Official text read", Date_Accessed 2026-11-24, Rationale "Source: chaptered text read directly on leginfo 24 Nov 2026 (U-16 closed)." Requirement Notes: "§§11549.80–11549.86 read from the official leginfo chaptered text". | Source_Type "Secondary (law firm)", Date_Accessed 2026-11-21 (the Orrick read), Rationale now names the Orrick PDF as the mapping source and notes the leginfo read covered §§11549.84–11549.86 only. Notes narrowed to "§§11549.84–11549.86 read". Source_Type counts now 121/2. | The rows cite the Orrick law-firm PDF (`media.orrick.com/.../ca-ab-1405.pdf`) while claiming an official read. The package's own `sources.md` labels that PDF "Secondary — law firm", and the U-16 close record enumerates §§11549.84–11549.86 only — §11549.83.5 was not in the 24 Nov leginfo read. A fresh official read was not possible: the leginfo AB 1405 bill-text URL returned HTTP 403 on 4 Dec 2026. The §11549.83.5 advertising claim itself is substantively correct (wording confirmed verbatim in the enrolled chaptered text, Ch. 178), so no mapping substance changed. The 24 Nov U-16 close record's "Official text read" claim is left intact as a historical record and corrected by the Pass 4 changelog entry. |
| P4-02 | High | Root `README.md` (×2), `nist-ai-rmf/docs/methodology.md`, `nist-ai-rmf/docs/sources.md`; pattern fixes in all 4 data dictionaries, all 4 methodology files, all 4 READMEs, all 4 triage files, `NOTICE.md` | "69 controls", "ISO/IEC 42001 controls", "the control helps", "control titles", "the ISO control's scope" | "69 ISO/IEC 42001 mapped items — 31 management-system clause/subclause requirements (Clauses 4–10) plus 38 Annex A reference controls"; "mapped item" everywhere a clause/subclause item is meant; "control" reserved for Annex A controls. New `ISO-42001-CONTROLS.md` lists all 69 items. | Clause 4–10 requirements are not controls. Verified from the data: the 69 distinct `Control_ID` values split 31 clause/subclause + 38 Annex A (computed from the CSVs, not taken on faith). The 31/38 split was stated nowhere in the package before this pass. The `Control_ID` column name is retained for stability; each data dictionary now defines it as "the ISO/IEC 42001 mapped item" with a disclaimer that 'control' is used loosely in `Gap`/`Rationale` text. |
| P4-03 | High | Root `README.md` | "Every requirement in each framework is mapped to the ISO/IEC 42001:2023 controls (69 controls…)" | "The crosswalk maps the in-scope requirements selected and defined by the methodology for each framework to the 69 ISO/IEC 42001 mapped items … that help meet them, or don't." | False on both halves: only 34 of California's 40 requirements are mapped (6 have no ISO mapping), and the 69 are not all controls (see P4-02). |
| P4-04 | High | `eu-ai-act/docs/triage.md` | "mapped to 70 ISO/IEC 42001 controls: 65 Partial, 5 None, 0 Full" | "mapped to ISO/IEC 42001 mapped items in 70 mappings: 65 Partial, 5 None, 0 Full. The 70 mappings use 47 distinct mapped items (17 Clause 4–10 requirements + 30 Annex A controls)." | Count error: 70 is the mapping count, not the control count. 47 distinct items computed from `eu_mappings.csv`. |
| P4-05 | Medium | Root `README.md`, `CHANGELOG.md`, `NOTICE.md`, `CONTRIBUTING.md` | Repo-wide banner "Last verified: 1 December 2026" | "Framework verification dates vary. See each framework directory and source manifest for the applicable verification date." (Next check unchanged: 18 February 2027.) | The single date was misleading: California's verification event is 2 December 2026 and Colorado's latest source check is 3 December 2026. Per-framework banners are unchanged. |
| P4-06 | Medium | `colorado/` — all six files with a banner; root `README.md` table; `colorado/docs/methodology.md` ("What last verified means") | "Last verified: 1 December 2026" | "Last verified: 3 December 2026", with a methodology note that the Final Fiscal Note (LLS 26-0974) was checked 3 December 2026 after the 1 December 2026 data snapshot. | The latest Colorado source check is the Final Fiscal Note, checked 3 December 2026 (`colorado/docs/sources.md`:24). The data snapshot stays 1 December 2026. |
| P4-07 | Medium | `eu-ai-act/README.md`, `eu-ai-act/docs/triage.md` (key dates + Art. 50 row), `eu-ai-act/docs/methodology.md` (Maintenance), root `README.md`; `eu-ai-act/data/data-dictionary.md` (Effective_Date definition) | "The Art. 50(2) marking duty applies from 2 December 2026" / "In effect since 2 Aug 2026" / Effective_Date defined as "the date the duty takes effect" | "Art. 50 applies from 2 August 2026; providers of systems placed on the market before 2 August 2026 must comply with the Art. 50(2) marking duty by 2 December 2026 (Art. 111(4))." Effective_Date now defined as "the date the duty applies from (its application date under Art. 113)". "In effect since" → "Applies since" on the Art. 50 and Art. 53 rows. | Wrong concept: 2 December 2026 is the Art. 111(4) *compliance deadline* for systems placed on the market before 2 August 2026, not the date Art. 50(2) applies from. Verified against the EUR-Lex consolidated text (Reg. (EU) 2024/1689 as amended by Reg. (EU) 2026/1744), Arts. 50, 111(4), 113. CSV Notes already stated it correctly, so no data change was needed. |
| P4-08 | Medium | `california-preview/data/ca_mappings.csv` (2 rows), `california-preview/docs/sources.md` | Both CA-SB813-8898 rows cite the leginfo bill-status URL (`billNavClient`); manifest labels it "SB 813 bill status page" | Both rows now cite the bill-text URL (`billTextClient.xhtml?bill_id=202520260SB813`); manifest label "SB 813 bill text". Source_Type and Date_Accessed unchanged. | Same error class as P4-01 (wrong URL form for an "Official text read" claim), content already verified. The bill-text URL was confirmed live on 4 Dec 2026: it serves the full Gov. Code §§8898–8898.4 text (crawled copy 5 Oct 2026). |
| P4-09 | Medium | `california-preview/data/data-dictionary.md`, `california-preview/README.md` | Medium definition: "The last case covers four rows: the two mappings of CA-ADMT-7157 and the two of CA-CCPA-CYBER-7124…" / README "(four rows)" | "The last case covers all 34 Medium rows: 12 on CA-AB2013-3111 (U-05), 4 on CA-ADMT-7157 and CA-CCPA-CYBER-7124 (U-06), 4 on CA-SB942-22757-3 (U-08), 10 on the SB 947 rows (U-09/U-10), and 4 on CA-SB813-8898 and CA-AB1405-11549-82 (U-11)." The two AB 1405 rows also fall in the secondary-document case. | The old sentence described only the U-06 rows. Breakdown recomputed from `ca_mappings.csv` (verified in `verify_pass4.py`). |
| P4-10 | Medium | `nist-ai-rmf/data/nist_requirements.csv` (37 rows), `nist-ai-rmf/data/data-dictionary.md` | Status "In effect" on all 37 rows | Status "Current — voluntary guidance" on all 37 rows. Effective_Date 2023-01-26 (publication date) unchanged. | The AI RMF is voluntary guidance, not a binding duty; no duty takes effect on any date. "In effect" implied a duty in force. Dictionary definition updated to match. |
| P4-11 | Medium | `colorado/docs/triage.md` (CO-U-02 row + CO-U-05 close-it cell), `colorado/docs/source-verification.md`, `colorado/README.md`, `colorado/docs/methodology.md` (Maintenance), `colorado/data/co_requirements.csv` (CO-SB26189-1706 Notes) | "within 28 days after final adoption of the rules" (unquoted, as if a defined milestone) | "'final adoption'" in quotes, with the note that the order does not define whether the 19 Nov 2026 adoption date or the publication date controls; see CO-U-02. Dated watch added: if 19 Nov 2026 counts as "final adoption", xAI's PI motion would be due 17 Dec 2026 (secondary reporting). | "Final adoption" is the order's term, not a defined milestone — the order does not say whether adoption or publication controls. CO-U-02 confirmation flag kept. |
| P4-12 | Medium | `eu-ai-act/docs/triage.md`, `eu-ai-act/docs/sources.md`, `eu-ai-act/docs/source-verification.md` | EU-U-05 blanket: "Art. 6(5) classification guidelines (due by 2 Feb 2026)" under "not verified as published" | "Art. 6(5) classification guidelines — draft published 19 May 2026 (three documents; consultation to 23 July 2026, per secondary reporting); final version not verified as published as of 1 Dec 2026 (due by 2 Feb 2026)". Row titles now read "publication status" instead of "not verified as published". | The Art. 6(5) guidelines were published in *draft* on 19 May 2026 (three documents; consultation to 23 Jul 2026). The other five deliverables were not re-checked. |
| P4-13 | Medium | `colorado/docs/triage.md` (CO-U-05), `colorado/docs/source-verification.md`, `colorado/docs/sources.md` (fiscal-note row + federal-preemption paragraph), `colorado/README.md` (open-items bullet) | CO-U-05 open on four limbs: 14-day bar, 28-day PI-motion clock, DOJ intervention, PI-motion-filed — all resting on secondary reporting only. Preemption paragraph: "the intervention is unverified". | DOJ intervention verified: the United States' Complaint in Intervention (Doc. 12-2, filed 24 Apr 2026) is published on justice.gov. CO-U-05 narrowed to three limbs (14-day bar, 28-day PI-motion clock, PI-motion-filed). | Primary source: justice.gov, Complaint in Intervention, Doc. 12-2, filed 24 Apr 2026 (verified 4 Dec 2026). The other three limbs stay open — CourtListener returned HTTP 403 on 4 Dec 2026, so the docket could not be opened directly. |
| P4-14 | Low | `colorado/docs/triage.md` | "A separate act, signed 1 July 2026 and effective 1 January 2027" (HB 26-1263) | "signed 29 May 2026" | Official bill history records Governor Signed 29 May 2026; the AG page's 1 July date was the error's source. Effective 1 Jan 2027 is correct. |
| P4-15 | Low | `california-preview/CHANGELOG.md` (U-07), `california-preview/docs/triage.md` (:82, :334) | Bare "verification tool" (3 occurrences) | "disclosure verification tool" (3 occurrences) | Current statutory term after SB 1000 (Ch. 861, Stats. 2026), verified against the Legislative Counsel's digest in the SB 1000 chaptered text. The historical rename note on CA-SB942-22757-2 ("SB 1000 … renamed the tool from 'AI detection tool' to 'disclosure verification tool'") is correct and unchanged. |
| P4-16 | Low | All 8 CSVs | Mixed line endings: CO both files, EU mappings, NIST both files CRLF; CA both + EU requirements LF | All 8 CSVs normalised to LF | Inconsistent endings are a tooling hazard (diff noise, parser edge cases). No cell content changed. |
| P4-17 | Low | `california-preview/docs/sources.md`, `colorado/docs/sources.md` | CA: two mirror rows with no URL recorded (CapitolTrack SB 947, GitHub AB 853); LAB §1107.2 link with trailing period (`sectionNum=1107.2.`). CO: "Date checked" cells dated 1 Dec 2026 for four items never opened. | CA mirror rows deleted (superseded, no URL recorded, no row rests on them); LAB link corrected. CO date cells now "Not opened", with the secondary-source read date in the Status text (eDocket: eDocket itself last checked 23 Nov 2026; CRS §6-1-112: Justia mirror read 1 Dec 2026). | A manifest entry with no URL cannot be verified. A date on a never-opened item misstates what was checked. Deletions recorded here; nothing else rested on those rows. |
| P4-18 | Low | `eu-ai-act/README.md`, `eu-ai-act/docs/sources.md`, `eu-ai-act/docs/source-verification.md`, `eu-ai-act/data/data-dictionary.md`, root `CHANGELOG.md` | "Every requirement rests on the official text read directly in EUR-Lex." (unqualified) | "Every in-scope requirement rests on the consolidated EUR-Lex text read directly (CELEX 02024R1689-20260727) — a documentation tool, not the authentic Official Journal text; see EU-U-01." | The consolidated text is a documentation tool, not the authentic Official Journal text (EU-U-01). The qualification was already in the EU README Status section and the data-dictionary Confidence text; it is now stated wherever the "official text" claim appears. |
| P4-19 | Low | `eu-ai-act/docs/methodology.md`, `eu-ai-act/docs/triage.md` | No "Informational only" or "Deferred verification" categories; exclusion list omitted Art. 71, Arts. 56/61–63, Art. 95, Arts. 96–98, Arts. 28–39, Arts. 102–110, Art. 112; "Their substance is noted in the Art. 17 row"; EU-U-03/04/06 unfindable from triage | Both categories added with definitions; exclusion list extended (Art. 71 with the Art. 49 registration note; Arts. 28–39; Arts. 56, 61–63; Art. 95; Arts. 96–98; Arts. 102–110; Art. 112; Art. 111 transitional provisions recorded in Notes); sentence now "Their exclusion is noted in the Art. 17 row"; triage carries an EU-U-03/04/06 pointer to methodology §'EU scope'. | The conservative methodology is preserved; these are documentation gaps, not coverage changes. No new EU requirement rows were added. |
| P4-20 | Low | `california-preview/README.md`, `california-preview/data/data-dictionary.md`, `eu-ai-act/README.md`, `eu-ai-act/docs/triage.md`, `eu-ai-act/docs/methodology.md`, root `README.md`, `colorado/docs/triage.md` | CA README "Sources were verified on 24 November 2026" (37 of 123 rows have Date_Accessed 2026-11-21); CA dictionary Reviewer/Last_Reviewed rows "Blank by design" with no note that 28 CPPA rows are filled; EU README had no "Dates are a snapshot" sentence; root README had no cross-framework Effective_Date note; EU "In effect since 2 Aug 2026/2025", "take effect" for Art. 5 and Chapter III application dates; CO "repealed effective 1 January 2030" | CA README: "Sources were read 21–24 November 2026 (latest read 24 November 2026…)". CA dictionary Reviewer/Last_Reviewed rows now record the 28 filled CPPA rows (Johnathan Payne, 2026-12-02). EU README: "Dates are a snapshot" sentence added. Root README: Effective_Date cross-framework note added (CA = duty first bites; EU = earliest application date; CO = statute effective date; NIST = publication date). EU "Applies since" / "apply from" throughout. CO: "repealed on 1 January 2030". | Dates must state what was actually checked. The Effective_Date column carries four different concepts across frameworks; the note says so explicitly rather than changing the schema. |
| P4-21 | Low | `california-preview/docs/methodology.md`, `colorado/docs/methodology.md`, `nist-ai-rmf/README.md`, `nist-ai-rmf/docs/methodology.md`, `colorado/docs/triage.md`, `colorado/data/data-dictionary.md` | CA methodology: no grouping rule, no excluded-sections list. CO methodology: no grouping statement. NIST README: never stated the exactly-once result; Section 3 characteristics not labelled context-only. CO-U-03: $20,000 figure with no corroboration recorded. | CA methodology: grouping paragraph added (one duty = one row; multi-duty sections split — SB 53 §22757.12 is three rows, FEHA §11016 is three rows; Civ. Code §3110 scope-context-only, Lab. Code §1107.2 single interpretive sentence; the five FEHA rows with no mapping state employment duties on the employer and are treated as outside the management-system scope of ISO/IEC 42001). CO methodology: "No grouping was applied: each section is one requirement row." NIST README: "The 37 requirements cover all 72 subcategories exactly once — none missing, none repeated". NIST methodology: Section 3 characteristics labelled context-only. CO-U-03: fiscal-note corroboration recorded (Final Fiscal Note, 8 Sep 2026, LLS 26-0974, p. 5 states the $20,000 figure); still open on a direct codified read. | Documentation of existing decisions, not new research. The FEHA reason is supported by the row Notes ("Employer duty", "Accommodation duty sits with the employer", "no freestanding duty on the vendor"). |

## Data integrity

Recomputed from the CSVs by script (`scripts/audit_main.py`, `scripts/audit_nist72.py`, `scripts/audit_iso_split.py`, re-run after the fixes; `scripts/verify_pass4.py` for the Pass 4 assertions). The two doc-check "changes" in the re-run are the two deliberate Pass 4 data changes (P4-10 NIST Status; P4-01 CA Source_Type 121/2) — the dictionaries now state the new values.

| Framework | Requirements | Mappings | Partial | None | Full | High | Medium |
|---|---|---|---|---|---|---|---|
| California | 40 | 123 | 88 | 35 | 0 | 89 | 34 |
| EU AI Act | 18 | 70 | 65 | 5 | 0 | 0 | 70 |
| NIST AI RMF | 37 | 127 | 121 | 6 | 0 | 127 | 0 |
| Colorado | 6 | 47 | 34 | 13 | 0 | 22 | 25 |
| **Total** | **101** | **367** | **308** | **59** | **0** | **238** | **129** |

- **Duplicates:** zero duplicate rows, zero duplicate (Control_ID, Req_ID) pairs, zero bad Req_ID references, zero blank mandatory fields, zero invalid labels, zero malformed URLs, zero date contradictions. 88 repeated (Source_URL, Req_ID) pairs are structural (several mappings share one requirement's source), not duplicates.
- **Orphans:** 6 California requirements have zero mappings (CA-FEHA-11016, CA-FEHA-11016-1, CA-FEHA-11016-2, CA-FEHA-11017-1, CA-FEHA-11072, CA-SB947-1520). Documented as intentional: the five FEHA rows state employment duties on the employer; CA-SB947-1520 is a definitions provision.
- **Missing fields:** none. Date_Accessed is filled on all 367 mapping rows. Reviewer/Last_Reviewed are blank except the 28 CPPA rows (Johnathan Payne, 2026-12-02).
- **Invalid URLs:** none in the CSVs. All 13 distinct CSV URLs pass syntactic validation. Leginfo/Justia/CRD URLs returning 403 or timeouts are bot-gated (unverified), not broken. The NIST PDF HEAD returns a misleading Cloudflare 404; GET returns 200.
- **Classification issues:** the AB 1405 re-type (P4-01) is the only Source_Type error found. All other rows were domain-classified (CA: 84 leginfo, 32 cppa.ca.gov, 5 calcivilrights.ca.gov, 2 Orrick; EU 70, NIST 127, Colorado 47 all clean). No reverse error (no official source labelled secondary).
- **CSV round-trip:** the four edited CSVs were diffed cell-by-cell against the pre-Pass-4 backup. Only the intended rows differ: 2 AB 1405 rows (Source_Type, Date_Accessed, Rationale), 2 SB 813 rows (Source_URL), 1 AB 1405 requirement row (Notes), 37 NIST requirement rows (Status only), 1 Colorado requirement row (Notes). All other rows are byte-identical apart from line-ending normalisation (P4-16).
- **ISO split:** 31 clause/subclause + 38 Annex A = 69, computed from the CSVs. Distinct Control_IDs: CA 69, EU 47, NIST 65, CO 31.
- **NIST 72:** all 72 AI RMF Core subcategories represented exactly once across the 37 grouped requirements (GOVERN 19 / MAP 18 / MEASURE 22 / MANAGE 13; zero duplicates, zero omissions; Req_ID ↔ Citation agree on all 37 rows).
- **Medium breakdown (California):** U-05→12, U-06→4, U-08→4, U-09/U-10→10, U-11→4 = 34. Recomputed from `ca_mappings.csv`.

## Framework status

### ISO/IEC 42001 (the spine)

The 69-item split is verified from the data (31 clause/subclause + 38 Annex A). The terminology fix (P4-02) is the largest change in this pass: the current substantive documentation no longer describes all 69 mapped items as controls; historical changelog entries retain the original wording where necessary to document the remediation history. The `Control_ID` column is defined as "the ISO/IEC 42001 mapped item" in all four data dictionaries, and `ISO-42001-CONTROLS.md` lists every item with its classification and per-framework use. Counting convention: 31 counts leaf-level Clause 4–10 items, counting 9.2 as one item and 6.1, 7.5 and 9.3 at subclause level (fully-exploded leaf count would be 32; bare-clause count 24). No control titles or standard text are reproduced — IDs only. No mapping substance changed.

### EU AI Act

All amendment dates verified against EUR-Lex (Digital Omnibus Reg. (EU) 2026/1744): adopted 8 Jul 2026; OJ publication 24 Jul 2026; entry into force 27 Jul 2026 (Art. 4); Annex III applies from 2 Dec 2027, Annex I from 2 Aug 2028 (amended Art. 113(3)(c)); new Art. 5(ba)/(bb) + (1a)/(1b) apply from 2 Dec 2026 (Art. 113(3)(a)); Chapters I–II from 2 Feb 2025, Chapter V from 2 Aug 2025; Regulation generally applies from 2 Aug 2026; GPAI models placed on the market before 2 Aug 2025 comply by 2 Aug 2027 (Art. 111(3)). EN 18286 is confirmed as the only harmonised standard so far (Implementing Decision (EU) 2026/2274; still the only one as of 4 Dec 2026); Annex ZA coverage remains unverified (EU-U-02). The Art. 50(2) correction (P4-07) and the Art. 6(5) draft/final split (P4-12) are the substantive fixes; the methodology now has Informational and Deferred-verification categories and a fuller exclusion list (P4-19). Open items: EU-U-01 (consolidated text vs OJ), EU-U-02, EU-U-05.

### NIST AI RMF

All 72 Core subcategories represented exactly once across the 37 grouped requirements; the grouping is labelled as this build's derivation with a stated rule, and the README now states the exactly-once result. Status corrected to "Current — voluntary guidance" (P4-10); Section 3 characteristics labelled context-only (P4-21). Open item: N-02 (NIST states AI RMF 1.0 is being revised as part of the White House AI Action Plan; no revised version found as of 1 Dec 2026).

### California

SB 1000 terminology verified: the current statutory term is "disclosure verification tool" (SB 1000, Ch. 861, Stats. 2026); the one historical rename reference is preserved. AB 1405 corrected (P4-01); SB 813 URLs corrected (P4-08); Medium coverage stated plainly (P4-09); grouping rule and FEHA reasoning documented (P4-21). Spot-checks confirmed: SB 53 effective 1 Jan 2026, SB 942 operative 2 Aug 2026 with 2027/2028/2029 phase-ins, FEHA in force 1 Oct 2025, SB 947 operative 1 Jul 2027. Open items: U-05, U-06, U-08, U-09, U-10, U-11 (dated re-checks: U-11 on/after 1 Jan 2027, U-09 on/after 1 Jul 2027, U-06 before 1 Apr 2028).

### Colorado

SB 26-189 dates verified from the signed act: signed 14 May 2026 (Session Laws ch. 131); passed both houses 12 May 2026; general effective date 1 Jan 2027 (§5(1)); applies to decisions on/after 1 Jan 2027 (§5(3)); rulemaking directions (§§6-1-1704(4), 6-1-1705(3), 6-1-1706(6)) took effect upon passage (§5(2)); 60-day cure, repealed 1 Jan 2030. AG rules status: adopted 19 Nov 2026, AG opinion requested under §24-4-103(8)(b), final 20 days after publication (§24-4-103(5)) — not final/effective as of the latest checks (2 Dec 2026 re-check; earliest effective 30 Dec 2026). CO-U-05 partly closed (P4-13); CO-U-03 corroborated by the Final Fiscal Note (P4-21); HB 26-1263 signed date corrected (P4-14); "final adoption" quoted throughout (P4-11); banners moved to 3 Dec 2026 (P4-06). Open items: CO-U-01–CO-U-05 (CO-U-05 narrowed to three limbs).

## Remaining limitations

These are recorded, not hidden. Nothing below was silently fixed, and nothing here is presented as verified when it is not.

1. **AB 1405 §11549.83.5 official-text read still outstanding.** The §11549.83.5 advertising claim rests on the Orrick law-firm PDF. The leginfo AB 1405 bill-text URL returned HTTP 403 on 4 Dec 2026, so no fresh official read was possible in this pass. Re-check at the next check (18 Feb 2027) or when leginfo is reachable. Related tension for the U-11 re-check: the requirement Notes previously said "§§11549.80–11549.86 read" while the U-16 close record enumerates §§11549.84–11549.86 only — the Notes now say .84–.86; whether §§11549.80–11549.83 were ever read from the official source is not established by the package record.
2. **CA §22757.4.1 Effective_Date 2026-09-30 is unverified.** It is corroborated by the SB 1000 urgency/signature date (signed/filed 30 Sep 2026) but was not directly confirmed — the SB 1000 bill-text URL returned only a 71-line excerpt (§22757.1 definitions) on 4 Dec 2026; the urgency clause and §22757.4.1 were not visible. Left unchanged; flagged here, not asserted as confirmed.
3. **CO-U-05: three limbs open.** The 14-day bar, the 28-day PI-motion clock, and whether any PI motion has been filed still rest on secondary reporting. CourtListener returned HTTP 403 on 4 Dec 2026, so the docket could not be opened directly. Dated watch: if 19 Nov 2026 counts as "final adoption", xAI's PI motion is due 17 Dec 2026. Best closed at the next check (18 Feb 2027).
4. **CO-U-01–CO-U-04 open.** AG rules final status (re-check before the 1 Jan 2027 effective date); the stay's docket position; the $20,000 penalty figure's direct codified read (corroborated by the Final Fiscal Note, p. 5, but the codified read is still outstanding); the adopted rules' text (deliberately not used as a source — adopted but not final). The 20 Nov 2026 opinion-request date and current eDocket status remain secondary-sourced, unverified from the eDocket directly.
5. **EU-U-01, EU-U-02, EU-U-05 open.** No article-by-article spot-check against the Official Journal PDFs has been done (all 70 EU mappings are Medium on that account); EN 18286 Annex ZA coverage unverified; five Commission deliverables not verified as published (Art. 6(5) final version included).
6. **California U-05, U-06, U-08, U-09, U-10, U-11 open.** Dated re-checks: U-11 on/after 1 Jan 2027, U-09 on/after 1 Jul 2027, U-06 before 1 Apr 2028. Three SB 53 1 Jan 2027 milestone dates in the triage are unverified (not contradicted).
7. **NIST N-02 open.** AI RMF 1.0 is being revised; no revised version found as of 1 Dec 2026.
8. **Five FEHA requirements remain unmapped by design** (CA-FEHA-11016, -11016-1, -11016-2, -11017-1, -11072). They state employment duties on the employer; the package treats them as outside the management-system scope of ISO/IEC 42001 and carries no mapping row rather than a forced one. Mapping them would be new mapping work, not a correction.
9. **Verification dates are framework-specific and are snapshots.** California: full source read 21–24 Nov 2026, CPPA spot-check 2 Dec 2026. EU and NIST: 1 Dec 2026. Colorado: data snapshot 1 Dec 2026, latest source check 4 Dec 2026 (DOJ Complaint in Intervention; the Final Fiscal Note was checked 3 Dec 2026). Nothing in this package has been reviewed by a California-licensed attorney or any other attorney, and nothing here is legal advice or a compliance guarantee.
10. **Confidence is bookkeeping, not mapping quality, and there is no independent review.** High confidence records that the cited source was read directly and no open item bears on the row; it does not measure whether the mapping itself is correct, and the ISO/IEC 42001 standard text was never read for any row (scope was confirmed from public descriptions). The only filled Reviewer in the package is the author (Johnathan Payne) on the 28 California CPPA rows; the other 339 mapping rows have no reviewer, and no independent expert review has taken place.

## Verification evidence

- `scripts/audit_main.py` (re-run 4 Dec 2026 after the fixes): all expected-vs-actual counts match (101/367, 308/59/0, 238/129); zero bad Req_ID refs, zero blank mandatory fields, zero URL problems, zero date contradictions. The only doc-check deltas vs Pass 3c are the two deliberate changes (P4-01, P4-10).
- `scripts/audit_nist72.py` (re-run): 72 subcategories, exactly once (GOVERN 19 / MAP 18 / MEASURE 22 / MANAGE 13).
- `scripts/audit_iso_split.py` (re-run): 31 clause + 38 Annex A = 69.
- `scripts/verify_pass4.py` (new, Pass 4; distributed with this package since Pass 4.2): checks counts, the CSV cell-level diff vs the pre-Pass-4 backup (runs only when that backup is present — it is a historical Pass 4 build input and is not distributed), line endings, AB 1405/SB 813 rows, NIST Status, the CA Medium breakdown, every prose sweep ("69 controls", "every requirement", "official text read" mislabels, "final adoption", "In effect since", bare "verification tool"), all banners and dates, the new files, both changelog entries, relative-link resolution, and the 44-file inventory (40 package files + 4 distributed scripts). All checks pass.
- `scripts/apply_pass4.py` + `scripts/fixup_pass4.py`: every replacement exact-match with an asserted occurrence count; both scripts re-run clean (idempotent). Remediation-time tooling; not distributed with the package.
- Browser confirmations (4 Dec 2026): SB 813 leginfo bill-text URL serves the full §§8898–8898.4 text; AB 1405 leginfo bill-text URL returns HTTP 403 (not re-tried, per runtime instruction); SB 1000 bill-text URL returns only a 71-line excerpt.

## Pass 4.2 addendum (4 December 2026)

A final documentation/reproducibility remediation. No mapping, confidence, strength, requirement, count, source-classification, or legal conclusion changed.

- **Colorado verification date standardised to 4 December 2026.** The DOJ Complaint in Intervention was verified that day (justice.gov), so the framework's latest verification date moves from 3 December to 4 December 2026: banners in all six Colorado files, the root README framework table, the Colorado README snapshot line ("Sources were verified 1–4 December 2026, latest check 4 December 2026"), and the methodology's "What last verified means" definition (which now names the DOJ verification as the latest check and keeps the Final Fiscal Note's 3 December check as a historical access date). The data snapshot stays 1 December 2026 (`Snapshot_Date` 2026-12-01 on every row); CSV `Date_Accessed` values are untouched.
- **Audit scripts distributed.** `scripts/` now ships with the package: `audit_main.py`, `audit_nist72.py`, `audit_iso_split.py`, and `verify_pass4.py`, adapted from the Pass 4 remediation tooling to run from the repository root (Python 3, standard library only, no network access). The pre-Pass-4 backup diff in `verify_pass4.py` runs only when that backup is present; it is not distributed. See "Reproducibility — audit scripts" in the root README.
- **Colorado methodology wording corrected.** "Two claims rest on sources other than a direct official read" → "Three claims…" — the civil penalty, the enforcement stay, and the eDocket status are three distinct claims (CO-U-03, CO-U-02, CO-U-01); the second bullet is split so each claim stands alone. No substantive analysis changed.
- **Three further 9× sentence duplications removed** (same generation artifact as the Pass 4.1 README duplication): the DOJ-verified sentence in the Colorado triage CO-U-05 cell, the $20,000 corroboration sentence in the Colorado data dictionary, and the Section 3 characteristics bullet in the NIST methodology. Each now appears exactly once; diffs were verified to remove only the duplicates.
- **Counts re-verified, unchanged:** 101 requirements, 367 mappings (308 Partial / 59 None / 0 Full), 238 High / 129 Medium. File inventory is now 44 files (40 + 4 scripts).

## Pass 5 addendum (4 December 2026)

An independent audit of the Pass 4.2 package, applied in full. The audit
checked 22 legal/source claims (16 verified, 5 partially verified,
1 unverified — whether any PI motion has been filed / the current docket
position — 0 contradicted as a whole; one limb, the HB 26-1263 "effective
1 January 2027" statement, was contradicted as literally stated and is
fixed in A1 below), re-verified the ISO split (69 = 31 + 38) and the NIST
72 (GOVERN 19 / MAP 18 / MEASURE 22 / MANAGE 13) from scratch, sampled
36 mappings for cross-framework logic, and red-teamed the verification
scripts and the package's intelligence claims. The audit's verdict was
that the data is sound and the defects are in prose, dates, and test
rigour — not in the mappings. Pass 5 fixes them and adds the intelligence
layer the audit designed.

- **Content corrections (A1–A8).** A1: HB 26-1263 — act effective
12 August 2026, operator duties from 1 January 2027 (LCS Final Fiscal
Note LLS 26-0420); Colorado triage and methodology fixed. A2: ISO
counting arithmetic 33 → 32 (fully-exploded) and 27 → 24 (bare-clause),
in ISO-42001-CONTROLS.md and §"Framework status" of this report;
operative 31 + 38 = 69 untouched. A3: SB 26-189 act-level blanket
statement qualified (deployer-disclosure, consumer-rights and
AG-enforcement sections effective on signing, 14 May 2026). A4: CO-U-03
carries the "Except as provided in subsections (3) and (4)" qualifier.
A5: 21 EU-triage ISO-item parentheticals corrected to their true titles
(the audit's table listed 20; A.6.2.2 occurred twice). A6: five CSV
Gap/Rationale wording fixes (CA-SB947-1526 × A.8.2 Gap + Rationale,
CA-SB813-8898 × 9.2, CA-FEHA-11009 × 6.1.4, EU-AIA-ART11 × 7.5.3,
NIST-MEASURE-1-3 × 7.2 — the fourth "the control" row; the audit said
"exactly three" but its own conservative search rule finds four).
Verdicts, IDs, and counts unchanged; the Pass 4.2-vs-Pass 5 diff shows
only these five rows (0 added, 0 removed). One A6 edit initially left a
punctuation slip in the A.8.2 Rationale (", ."); it was caught by the
diff output, the file was restored from the Pass 4.2 copy, and the fixes
were re-applied as raw-text replacements — the final text reads clean.
A7: the 9× "disclosure" duplication (California triage U-07 and
CHANGELOG) and the 9× methodology sentence (Colorado methodology) each
deduped to one occurrence, diff-verified. A8: this report's executive
summary now reads "Colorado 4 December 2026" (RT-02); the P4-05/P4-06
rows and the Pass 4 changelog entry are historical records and were not
changed.
- **Script / test fixes (B1–B7).** All three audit scripts now exit
non-zero on failure and the README claim is true (verified by running
each script: exit 0 on the current data, and the failure paths were
exercised on a deliberately broken copy — see the implementation report).
`audit_main.py` asserts its doc-claim checks (two stale labels fixed);
`verify_pass4.py` recomputes the NIST 72 inline, asserts banner lines
rather than substrings, sweeps .md files for 3+ consecutive word
repetition, and sweeps the mappings CSVs for clause-item rows calling
the item "the control"; `audit_iso_split.py`'s stale docstring (the
non-existent findings-data.md, the 33/27 figures) is fixed; the README
Reproducibility section now states the truth about hard-coded expected
values. `verify_pass4.py` now runs 129 checks (was 118), all passing.
- **Disclosure fixes (C1–C2).** The README and this report's Remaining
Limitations (item 10) now state what High confidence means and does not
mean, that the standard text was never read, and that the only reviewer
is the author on the 28 CPPA rows. The README framework table carries a
High/Medium column (CA 89/34, EU 0/70, NIST 127/0, CO 22/25).
- **Regulatory intelligence layer (D1–D5).** `scripts/regulatory_intelligence.py`
computes Control Leverage, the Regulatory Convergence Index, the
Compliance Compression Ratio, the Evidence Burden Index, Exposure
Momentum, Evidence Decay, the Source Authority Score, the Early-Warning
list, Change-Impact Propagation, and dependency concentration (see
REGULATORY_INTELLIGENCE.md for the catalog). The audit's worked examples
reproduce, with four recorded discrepancies: (1) three of the audit's
five EBI examples do not reproduce under the stated formula
(CA-SB53-22757-12: audit 33, script 32; CO-SB26189-1702: audit 16,
script 17; EU-AIA-ART27: audit 8, script 7 — the audit's figures appear
hand-computed inconsistently; two examples reproduce exactly);
(2) Exposure Momentum's 12-month bucket is +32 (REM 0.47) under the
script's 4 December 2026 reference but +18 (REM 0.26) under the audit's
1 December 2026 snapshot reference (the 2 Dec 2027 Annex III batch
crosses the boundary; the 13-month figure, +33 / REM 0.49, is the same
under either); (3) the full greedy set cover takes 22 controls under the
script's first-appearance tie-break vs 20 under a weighted tie-break
(the first-eight cumulative numbers are identical); (4) the audit's
blast-radius node counts (62 for CA-SB53-22757-12, 34 for A.8.2) could
not be reproduced from any counting rule consistent with its other
examples — the implemented `impact()` traversal is documented instead.
`scripts/diff_report.py` and `scripts/check_links.py` are new; the
link check's live run (4 Dec 2026, 64 URLs) found 0 DEAD after
correcting two false positives (the NIST PDF serves via GET though HEAD
returns 404; justice.gov returns 401 to automated requests).
- **Counts re-verified, unchanged:** 101 requirements, 367 mappings
(308 Partial / 59 None / 0 Full), 238 High / 129 Medium; CA 40/123,
EU 18/70, NIST 37/127, CO 6/47; 69 = 31 + 38; NIST 72. File inventory
is now 50 files (44 + REGULATORY_INTELLIGENCE.md +
INDEPENDENT_AUDIT_REPORT.md + 4 scripts). The brief's 50-file
arithmetic is reached once the independent audit report is counted.
- **Still open (unchanged from Pass 4.2).** AB 1405 §11549.83.5
official-text read; §22757.4.1 Effective_Date 2026-09-30 unverified;
CO-U-05's three limbs (14-day bar, 28-day PI-motion clock, PI motion
filed); attorney review required before v1.0; nothing is
attorney-reviewed. The audit's cross-framework sample also flagged two
mappings as semantically questionable (CA-SB53-22757-12 × A.2.2;
EU-AIA-ART5 × 6.1.4) and one possible under-mapping (EU-AIA-ART17,
13-aspect QMS mapped to only 4 Partial items) — recorded here for the
expert review, not changed: re-examining a mapping is new mapping work,
not an audit correction, and the audit did not direct a change.


## Pass 6 addendum (4 December 2026)

Pass 6 builds a regulatory-intelligence engine on top of the Pass 5
crosswalk (knowledge graph, 10 algorithms + claim-evidence heuristic,
monitoring framework, benchmarks, local interface, documentation, CI)
and applies the mapping review the Pass 5 audit's open items called
for. Full per-change record: [CHANGE_MANIFEST.md](CHANGE_MANIFEST.md).
The mapping review (report kept outside the package — internal working
file, not included in this repository)
re-examined the 3 questionable mappings and the 9 weak-or-worse
Partials against their sources, and re-checked freshness on every open
item: no verdict changes from freshness; one new watch item (EU
Commission consultation on a draft addendum to the prohibited-practices
guidelines, opened 2 Dec 2026, closes 8 Jan 2027 — added to EU-U-05).

- **Mapping changes (M-1–M-4).** M-1: EU-AIA-ART5 × 6.1.4 Partial →
  **None** — Art. 5 imposes no impact-assessment duty at all; it
  prohibits defined practices outright (EUR-Lex official text read,
  4 Dec 2026); package precedent CA-FEHA-11009 × 6.1.4 (None).
  M-2: EU-AIA-ART5 × A.5.4 Partial → **None** (same rule; the row's
  own Rationale conceded the assessment "does not itself prohibit
  anything"); A.9.4 preserved — intended purpose is determinative
  under Art. 5(1a). M-3: EU-AIA-ART17 **+20 Partial rows** (all
  Medium), each dual-grounded in direct Art. 17(1)(a)–(m) aspect text
  and the package's own prior Partial for the same item on the
  incorporated standalone article; ART17 × 7.1 HELD for expert review
  (reviewer's explicit flag — recorded as H-1). M-4: EU-AIA-ART17 ×
  A.7.5 Gap reword only (the old Gap overstated "does not cover any of
  the thirteen aspects"); verdict stays None. Held for expert review,
  NOT changed: H-1 (ART17 × 7.1), H-2 (Art. 16 obligations), H-3
  (aspect (a) / Clause 6.3), H-4 (A.8.3 direction). Preserved with
  reasons: CA-SB53-22757-12 × A.2.2 (the mapping reviewer dissents
  from the Pass 5 audit — document-vs-document content overlap);
  NIST-MEASURE-2-12-13 × A.5.5 (U-10); all 7 WEAK rows (the two
  thinnest, #5 and #8, are first in line if a Partial-degree threshold
  is ever adopted); all 6 unmapped CA requirements (verified verbatim
  against the CRD Final Text); EU-AIA-ART5 × A.9.4.
- **Correction to the Pass 5 addendum (recorded, not silently
  rewritten).** Two sentences in the Pass 5 addendum above no longer
  hold as written after M-1–M-3, and are corrected here rather than
  edited in place (the Pass 5 addendum is a historical record).
  (1) The greedy-reproduction sentence "(the first-eight cumulative
  numbers are identical)" is now qualified: M-3 gave ART17 a Partial
  on 9.1, so the greedy step-1 cumulative moved 13 → 14 and step-2
  moved 25 → 26; the greedy order, the step-3+ cumulatives, and the
  final totals (22 controls to full cover) still reproduce. (2) The
  "two mappings flagged as semantically questionable + ART17
  under-mapping — recorded for expert review, not changed" item is
  now RESOLVED in part: EU-AIA-ART5 × 6.1.4 (M-1) and EU-AIA-ART5 ×
  A.5.4 (M-2) are changed to None, and the ART17 under-mapping is
  corrected by the +20 Partial rows (M-3). CA-SB53-22757-12 × A.2.2
  remains the one open question from that sentence, preserved by the
  mapping reviewer against the Pass 5 audit's flag.
- **Counts re-verified, changed as stated:** 101 requirements, 387
  mappings (326 Partial / 61 None / 0 Full), 238 High / 149 Medium;
  CA 40/123, EU 18/90 (83 Partial / 7 None), NIST 37/127, CO 6/47;
  69 = 31 + 38; NIST 72. Requirements with at least partial help
  stays 88/101. The Pass 5-vs-Pass 6 diff shows exactly +20 added
  rows, 0 removed, 3 changed rows. File inventory is now 121 files.
- **New components (Part 2/3/5/6/8/9/10/12).** `graph/` (1,145 nodes
  / 1,887 edges, DAG, 0 cycles, 11 node types, 11 defined edge types —
  9 present; SUPERSEDES and CONFLICTS_WITH defined with zero edges,
  because no data exists and inventing them would invent legal facts);
  `algorithms/` (10 algorithms + claim-evidence heuristic, one CLI,
  all 11 ids working); `monitoring/` (5 adapters, SHA-256 change
  detection, versioned snapshots, human review queue, 34 configured
  sources — 0 snapshots yet); `benchmarks/` (12 synthetic datasets,
  harness); `interface/` (stdlib server, 127.0.0.1 only, 13 routes);
  8 docs + 2 CI workflows (credential-free; configured, not yet run
  on GitHub — no badge, no passing claim); `KNOWN_LIMITATIONS.md`
  (Part 12). **Novelty verdict: none of the 10 algorithms is a novel
  algorithm** (literature comparison in RESEARCH_METHODOLOGY.md:
  established baseline #2, #10; adaptation #1, #4, #9; original
  implementation #3; original research hypothesis #5, #6, #7, #8 —
  the last four blocked on missing data and stated as such).
- **Benchmarks — the one FAIL is closed (Pass 7 Phase 1).** 46 specs: 45 PASS / 0 FAIL /
  1 INCONCLUSIVE; 73 metrics: 73 PASS / 0 FAIL. The former FAIL was
  `unsupported-mapping` / `gap_contradiction_flagged`: in Pass 6 no algorithm
  read Gap/Rationale against Match_Strength, so a mapping whose Gap
  contradicts its Partial strength was not flagged. Coverage gap in the
  algorithms as built, not a dataset error; not tuned away; carried to
  KNOWN_LIMITATIONS.md as F-3. Pass 7 Phase 1 added the Gap/Strength
  Contradiction Detector (`algorithms/contradiction.py`); the harness
  now exits 0 and CI records that outcome as blocking. Synthetic results only — no
  benchmark result is a claim about real-world accuracy.
- **Security review (Part 10).** Ran 4 December 2026 over all new /
  changed code plus the interface HTML and monitoring config; live
  probing in `/tmp` copies. **Verdict: 0 CRITICAL, 0 HIGH, 3 MEDIUM,
  10 LOW.** All fixed in this pass (see SECURITY.md §6): M-1 SSRF —
  the monitor fetched a private IP; M-2 redirect-guard bypass via the
  last-two-labels heuristic; M-3 snapshot path traversal via
  unvalidated `source_id`; L-1–L-10 including iterative cycle
  detection, security headers, socket timeout, robots-fetch
  hardening, local read caps, per-id export skipping, HEAD handling,
  traceback removal from benchmark output, and CLI flag validation.
  The three live demonstrations were re-run after the fixes and now
  fail closed. 30 new tests cover the fixes; full suite 288/288.
- **Verification status.** `scripts/verify_pass4.py` 140/140 passing
  (exit 0); full unit suite 536/536 passing (exit 0); `audit_main.py`,
  `audit_nist72.py`, `audit_iso_split.py`,
  `regulatory_intelligence.py` all exit 0; graph build deterministic
  (byte-identical on rebuild). Two discrepancies found by the graph
  build and recorded (WATCH_ITEMS blast radii disagree with the data
  dictionaries for CA-U-05 and CO-U-03; the graph follows the
  dictionaries — see CHANGE_MANIFEST.md).
- **Still open (carried forward + new).** All Pass 5 open items
  remain: AB 1405 §11549.83.5 official-text read; §22757.4.1
  Effective_Date 2026-09-30 unverified; CO-U-05's three limbs;
  attorney review required before v1.0; nothing attorney-reviewed;
  PI-motion re-check 17 Dec 2026; EU consultation closes 8 Jan 2027;
  first quarterly re-check 18 Feb 2027. New in Pass 6: H-1–H-4 held
  mappings (expert review); F-3 benchmark FAIL (gap-contradiction
  coverage gap — closed in Pass 7 Phase 1, no longer open); algorithms #5–#8 blocked on missing data
  (uncertainty propagation, collision detection, volatility
  forecasting, survivability — prototypes only); monitoring has 0
  snapshots and no cron wired up; CI workflows configured, not run on
  GitHub; the ISO/IEC 42001 standard text was still not reviewed.
  Full list: [KNOWN_LIMITATIONS.md](KNOWN_LIMITATIONS.md).

## Pass 7 addendum (4 December 2026)

Pass 7 extends the Pass 6 engine in ten phases (Phase 1 repairs;
Phase 2 six new algorithms; Phase 3 schema-v2 graph; Phase 4
intelligence-expansion proposals; Phase 5 monitoring pipeline;
Phase 6 API; Phase 7 security re-review; Phase 8 benchmarking;
Phase 9 documentation). No mapping substance changed and the verified
counts are unchanged (101 requirements, 387 mappings, 238 High /
149 Medium). Full per-change record:
[PASS7_CHANGE_MANIFEST.md](PASS7_CHANGE_MANIFEST.md); per-phase
build report kept outside the package (internal working file, not
included in this repository).

- **Phase 1 repairs.** (1) Verify self-count: the total verify
  reports is computed from its own CHECKS list, and the package docs
  that state the final total must agree with it — the Pass 6
  "130/130" staleness is fixed by labelling, not silent rewriting
  (Pass 5 history keeps 130/130; Pass 6 build-step rows in
  CHANGE_MANIFEST.md record what verify reported at each step; the
  final Pass 6 state is 131/131). (2) DNS isolation in tests:
  `tests/test_monitoring.py` stubs the resolver module-wide; the full
  suite passes with external network disabled. (3) F-3 fixed for real:
  the Gap/Strength Contradiction Detector is a real, tested module
  (`algorithms/contradiction.py`, 30 tests); the harness exits 0 and
  the `continue-on-error` carve-out is removed.
- **Algorithms A–F.** Six new algorithms with honest classifications,
  independent tests, benchmark datasets, and measured
  precision/recall/F1 (see [ALGORITHM_CATALOG.md](ALGORITHM_CATALOG.md)
  and [PASS7_BENCHMARK_REPORT.md](PASS7_BENCHMARK_REPORT.md)). None
  is claimed novel. All six are registered in the CLI (17 ids total)
  and exposed at `/api/algorithms`.
- **Graph schema v2.** 1,588 nodes / 2,841 edges (was 1,145 / 1,887);
  every v1 node and edge preserved (verified programmatically);
  byte-identical rebuilds. Migration notes:
  [graph/MIGRATION.md](graph/MIGRATION.md).
- **Research proposals (not implemented).** OECD AI Principles,
  Council of Europe Framework Convention on AI, UNESCO Recommendation
  on the Ethics of AI — 139 proposal rows in `research/`, none wired
  in. The wiring decision (including the soft-law character question)
  belongs to Johnathan.
- **Monitoring pipeline.** Full pipeline built (discovery, retrieval,
  normalisation, version comparison, substantive-change classification,
  requirement-level impact, human review, history, provenance,
  reproducible reports). Built but NOT operational: 0 snapshots,
  scheduling cron-based by design (operator step).
- **Security re-review.** Verdict 0 CRITICAL / 0 HIGH / 0 MEDIUM /
  9 LOW (D1–D9); all nine fixed in the Pass 7 integration with
  regression tests (`tests/test_security.py`, decorators removed);
  the three Pass 6 live demonstrations still fail closed. See
  [SECURITY.md](SECURITY.md) §7. Still open from that review: the
  line-by-line read of five files and two wirings (ROADMAP F-18).
- **Benchmarks.** Harness 45 PASS / 0 FAIL / 1 INCONCLUSIVE, exit 0.
  A–F benchmarks measured in their test files; the harness was not
  extended to A–F (proposed future work, ROADMAP F-16).
- **Verification status.** `scripts/verify_pass4.py` 154/154 passing
  (exit 0); full unit suite 536/536 passing (exit 0), including with
  external network disabled (socket-level block allowing loopback
  only, and a network namespace with loopback up and no DNS — both
  536/536); `audit_main.py`, `audit_nist72.py`, `audit_iso_split.py`,
  and `regulatory_intelligence.py` all exit 0; benchmark harness
  exits 0; graph rebuild byte-identical. File inventory is now 154
  files.
- **Still open (carried forward + new).** All Pass 6 open items
  remain: H-1–H-4 held mappings (expert review); attorney review
  required before v1.0; nothing attorney-reviewed; PI-motion re-check
  17 Dec 2026; EU consultation closes 8 Jan 2027; first quarterly
  re-check 18 Feb 2027. New in Pass 7: the research-proposal wiring
  decision (F-19); the monitoring-scheduling decision (F-17);
  harness wiring for A–F (F-16); the line-by-line security read
  (F-18); the claim-evidence recalibration (F-20). Full list:
  [PASS7_KNOWN_LIMITATIONS.md](PASS7_KNOWN_LIMITATIONS.md). Phase 10
  (independent verification of this pass) is NOT part of this
  addendum and runs separately.
