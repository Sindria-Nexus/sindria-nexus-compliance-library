# Independent Audit Report — Sindria Nexus Compliance Crosswalk, Pass 5

**Package audited:** `sindria-nexus-crosswalk-pass5.zip` (50 files)
**Audit date:** 4 December 2026
**Auditor:** Independent verification pass (four parallel audit streams, followed by an independent implementation and re-verification pass)
**Verdict: PASS WITH CONDITIONS** (see §1 and §13)

---

## 1. Executive verdict

**The package is sound and releasable as a documented, audited crosswalk — with five conditions.**

This is a PASS WITH CONDITIONS, not a clean PASS, because the audit found three things that a reader could still get wrong, and two things that remain genuinely unknown:

1. **Two mappings are semantically questionable and one requirement looks under-mapped.** CA-SB53-22757-12 × A.2.2 (Partial/High — a frontier-model risk framework treated as an org-wide AI policy), EU-AIA-ART5 × 6.1.4 (Partial/Medium — an impact assessment cannot partly satisfy an outright prohibition), and EU-AIA-ART17 (a 13-aspect QMS mapped to only 4 Partial items). These are recorded for expert review. They were NOT changed in this pass: re-examining a mapping is new mapping work, not an audit correction, and changing a verdict on an auditor's say-so would be exactly the kind of unverified edit this audit exists to prevent.
2. **Three Colorado open items are only partially verified.** CO-U-01 (AG rules "Filing pending" not directly observable), CO-U-02 (the PI-motion-filed question), and CO-U-03 (the $20,000 figure corroborated but no official consolidated CRS text opened). The PI-motion date — 17 December 2026 — is the nearest dated trigger in the package.
3. **"High" confidence is not what it looks like.** 238 of 367 mappings are rated High, yet the ISO/IEC 42001 standard text was never read for any row, and the only reviewer in the package is the author himself on 28 rows. High records source-reading diligence and open-item bookkeeping, not mapping correctness. The package now says this plainly (§7, README, audit report).
4. **The "367 mappings" headline includes 59 documented non-mappings.** The honest headline is 308 partial mappings and 59 requirements-control pairs evaluated and found to have no mapping. The package's own text is clear about this; any public summary must be too.
5. **No attorney review has happened.** Nothing in this package is attorney-reviewed. The audit is a data and source audit, not a legal opinion. California-licensed attorney review is required before the California module is sold.

What the audit did NOT find: no duplicate rows, no orphan mappings, no miscounts, no contradicted legal claim, no broken internal link. Every count was recomputed independently three times (two audit streams plus the implementation pass) with zero discrepancies.

**Headline numbers (verified, unchanged since Pass 4.2):**

| | Requirements | Mappings | Partial | None | Full | High | Medium |
|---|---|---|---|---|---|---|---|
| California AI laws | 40 | 123 | 88 | 35 | 0 | 89 | 34 |
| EU AI Act | 18 | 70 | 65 | 5 | 0 | 0 | 70 |
| NIST AI RMF | 37 | 127 | 121 | 6 | 0 | 127 | 0 |
| Colorado SB 26-189 | 6 | 47 | 34 | 13 | 0 | 22 | 25 |
| **Total** | **101** | **367** | **308** | **59** | **0** | **238** | **129** |

ISO/IEC 42001 split: 69 mapped items = 31 Clause 4–10 items + 38 Annex A controls. NIST AI RMF: 72 subcategories across 37 requirements (GOVERN 19 / MAP 18 / MEASURE 22 / MANAGE 13). Zero requirements in the package map fully to any ISO item.

---

## 2. Verification scorecard

Every check below was run by the audit streams and re-run by the implementation pass on the final package. Exit codes are part of the result: all four distributed scripts now exit non-zero on failure (fixed in this pass — see §5, item 7).

| # | Check | Result | Evidence / limitation |
|---|---|---|---|
| 2.1 | Counts recomputed independently (fresh code, not the repo scripts) | 101 / 367 / 308 / 59 / 0 / 238 / 129 — zero discrepancies | Per-framework counts match; 69 = 31 + 38; NIST 72 (19/18/22/13) |
| 2.2 | `scripts/verify_pass4.py` (distributed) | **130/130 checks pass** | Counts, CSV diff vs pre-Pass-4 backup (when present), line endings, AB 1405 / SB 813 / NIST Status / CO-1706 rows, CA Medium breakdown, prose sweeps, banners, dates, new files, links, inventory |
| 2.3 | `scripts/audit_main.py` | Pass | 0 expected mismatches; 0 real duplicates; 0 bad requirement references; 0 blank mandatory fields; 0 URL problems; 0 date problems; 88 "duplicate Source_URL" are structural (one source per requirement), not duplicates |
| 2.4 | `scripts/audit_nist72.py` | Pass | 72 distinct subcategories; per-function counts exact; no subcategory in two requirements; Req_ID↔Citation agreement on all 37 rows |
| 2.5 | `scripts/audit_iso_split.py` | Pass | 69-item split verified from the CSVs; 31 + 38 |
| 2.6 | `scripts/regulatory_intelligence.py` | Pass | Reproduces the audit's worked examples exactly (see §9) |
| 2.7 | `scripts/test_regulatory_intelligence.py` | 13/13 unit tests pass | Hand-calculated cases: Jaccard, greedy set-cover, decay boundaries, compression ratio, authority ordering, impact traversal |
| 2.8 | `scripts/diff_report.py` (Pass 4.2 → Pass 5) | +0 added, −0 removed, 5 changed rows | The 5 changed rows are exactly the five intended prose fixes (§11); no mapping substance moved |
| 2.9 | `scripts/check_links.py` (live run, 4 Dec 2026) | 64 URLs: 29 OK, 35 BLOCKED, **0 DEAD** | BLOCKED = 401/403/429 — could not verify, not dead. The NIST AI RMF PDF serves via GET though HEAD returns 404; justice.gov returns 401 to automated requests for documents verified in the browser in Pass 4 |
| 2.10 | Legal/source verification (22 claims, live-checked) | 16 VERIFIED, 5 PARTIALLY VERIFIED, 1 UNVERIFIED, 0 CONTRADICTED | CO-U-04 and CO-U-05 VERIFIED (full 19-page DOJ Complaint in Intervention read on justice.gov, Doc. 12-2, filed 24 Apr 2026). CO-U-01, CO-U-02, CO-U-03 PARTIALLY VERIFIED. PI-motion-filed is the 1 UNVERIFIED item (CourtListener returned HTTP 403) |
| 2.11 | Mapping-strength sample (36 rows, stratified) | DIRECT 0, STRONG 1, PARTIAL 19, WEAK 7, SEMANTICALLY QUESTIONABLE 2, NO VALID MAPPING 7 | All 7 NO VALID fall on package "None" rows — the None verdicts are reliable. Of 29 sampled "Partial" rows, 27 directionally right, 9 weak-or-worse |
| 2.12 | Failure-path tests | All five scripts exit 1 on deliberately broken copies | verify_pass4, audit_main, audit_nist72, audit_iso_split, regulatory_intelligence each failed with a specific message on a corrupted copy |
| 2.13 | Internal links | 0 broken | Re-run with a second implementation — same result |
| 2.14 | File inventory | 50 files, no unexpected files | Tamper-detection manifest in `scripts/verify_pass4.py` |

---

## 3. Verified facts

These claims were checked against live authoritative sources (Part 3) or recomputed from the data (Parts 1–2, 4–6). Every item below is a fact the package states and the audit confirmed.

- **Colorado SB 24-205 never took effect.** It was repealed and replaced by SB 26-189. The package never maps it. Correct.
- **SB 26-189:** signed 14 May 2026; the deployer-disclosure, consumer-rights and AG-enforcement sections took effect on signing; the remaining sections take effect 1 January 2027. (The package's per-duty framing — all six mapped duties take effect 1 January 2027 — is accurate; the act-level blanket statement was qualified in this pass.)
- **HB 26-1263 (Chatbot Safety Act):** signed 29 May 2026; the act took effect 12 August 2026; operator duties begin 1 January 2027. The package previously said the act was effective 1 January 2027. Fixed in this pass (§5, item 1). The coag.gov AI page's "signed 1 July 2026" is wrong; the package's 29 May 2026 is correct and was NOT changed.
- **DOJ intervention in X. AI LLC v. Weiser:** verified from the full 19-page Complaint in Intervention on justice.gov (Doc. 12-2, filed 24 April 2026, United States as plaintiff-intervenor on xAI's side). CO-U-04 and CO-U-05's intervention limb are VERIFIED.
- **EU AI Act:** as amended by the Digital Omnibus, Regulation (EU) 2026/1744. Annex III high-risk classifications apply 2 December 2027; Annex I applies 2 August 2028. EN 18286 is the only harmonised standard (Implementing Decision (EU) 2026/2274). Art. 50(2) applies from 2 August 2026; 2 December 2026 is the Art. 111(4) deadline, not the Art. 50(2) date. All verified.
- **SB 947 veto / AB 331 death:** SB 1047 was vetoed and AB 331 died — neither is mapped anywhere. Correct.
- **FEHA ADS regulations:** in force 1 October 2025. Verified.
- **SB 53:** in force 1 January 2026. **SB 942:** operative 2 August 2026. Verified.
- **NIST AI RMF:** voluntary guidance, not a regulation. All 37 rows now carry "Current — voluntary guidance". Verified.
- **ISO/IEC 42001 certification alone buys no EU AI Act presumption of conformity.** Correct, and the package says so.
- **Federal preemption:** none as of 24 November 2026. Verified.
- **ISO split:** all 38 Annex A controls are real and used; all 31 clause items are real; the classification convention is consistent. The fully-exploded leaf count is 32 (not 33) and the bare-clause count is 24 (not 27) — fixed in this pass (§5, item 2). The derivation: 31 + 1 (9.2 explodes to 9.2.1/9.2.2); 31 − 3 (6.1.1–6.1.4 → 6.1) − 2 (7.5.1–7.5.3 → 7.5) − 2 (9.3.1–9.3.3 → 9.3) = 24.
- **NIST 72:** rebuilt independently from the NIST AI 100-1 text with the auditor's own code: GOVERN 19, MAP 18, MEASURE 22, MANAGE 13, contiguous, no duplicates, 5 spot-checks match the standard.
- **California confidence history:** 23 November 5 High / 118 Medium → 24 November 61 / 62 → 2 December 89 / 34. The 33/90 figure the 23 November release stated counted the CPPA rows as High while its own prose said they were held at Medium; the true row state on 23 November was 5/118.

---

## 4. Unresolved items

Nothing in this section is marked verified. Each item states what is unknown, what would close it, and when.

| # | Item | Status | What closes it |
|---|---|---|---|
| U-1 | CO-U-01 — AG rules (4 CCR 904-6) "Filing pending" status (eDocket 2026-00360) | PARTIALLY VERIFIED | Fresh eDocket read before 1 January 2027 |
| U-2 | CO-U-02 — enforcement stay; whether the PI motion was filed | PARTIALLY VERIFIED / UNVERIFIED (PI-motion-filed) | CourtListener docket read via live browser; PI motion due 17 December 2026 if 19 November 2026 counts as 'final adoption' — re-check on/after that date |
| U-3 | CO-U-03 — $20,000 civil-penalty figure; §6-1-112(1)(a) qualifier | PARTIALLY VERIFIED | Direct read of official consolidated CRS text (the package now carries the "Except as provided in subsections (3) and (4)" qualifier) |
| U-4 | CO-U-05 — 14-day bar, 28-day PI clock | Open | Docket check; best closed at the 18 February 2027 quarterly check |
| U-5 | AB 1405 §11549.83.5 official-text read | Open | leginfo read (403 at last attempt) |
| U-6 | CA-SB947-1526 §22757.4.1 Effective_Date 2026-09-30 | UNVERIFIED | Codified-text read |
| U-7 | CA-SB53-22757-12 × A.2.2 (Partial/High) | Semantically questionable | Expert review: does a frontier-model risk framework partly satisfy an org-wide AI policy? |
| U-8 | EU-AIA-ART5 × 6.1.4 (Partial/Medium) | Semantically questionable | Expert review: can an impact assessment partly satisfy an outright prohibition? |
| U-9 | EU-AIA-ART17 under-mapping (13-aspect QMS → 4 Partial items) | Candidate | Expert review: are additional ISO items in scope? |
| U-10 | NIST-MEASURE-2-12-13 × A.5.5 (Partial/High) | Weak | Expert review: bundled environmental + TEVV requirement vs societal-impact control |
| U-11 | Attorney review (California module) | Not started | California-licensed attorney review before v1.0 / before sale |
| U-12 | CA U-05 (Ninth Circuit No. 26-1591, SB 53) | Open | Decision watch |
| U-13 | CA U-06 (§7157/§7124 submission portals) | Open | Re-check before 1 April 2028 |
| U-14 | CA U-08 (AG §22757.3(c) report-receipt mechanism) | Open | Re-check at next verification |
| U-15 | CA U-09 (Lab. Code §§1520–1526.7 display) | Open | Re-check on/after 1 July 2027 |
| U-16 | CA U-10 (Labor Commissioner guidance on SB 947) | Open | Re-check on/after 1 July 2027 |
| U-17 | CA U-11 (Gov. Code §§8898–8898.4 / §§11549.80–11549.86) | Open | Re-check on/after 1 January 2027 |
| U-18 | EU-U-05 (Commission deliverables publication) | Open | Re-check at next verification |
| U-19 | N-02 (AI RMF revision, White House AI Action Plan) | Open | Watch; blast radius 37 requirements |

First quarterly re-check: **18 February 2027**.

---

## 5. Errors found and fixed in Pass 5

All 18 items below were found by the audit and fixed in this pass, except the three mapping questions (U-7, U-8, U-9), which are recorded for expert review and deliberately not changed.

1. **HB 26-1263 effective date (material).** Package said the act was "effective 1 January 2027" in `colorado/docs/triage.md:293` and `colorado/docs/methodology.md:113–116`. The official LCS Final Fiscal Note (LLS 26-0420) says the act took effect 12 August 2026; only the operator duties begin 1 January 2027. Fixed in both places. Signing date 29 May 2026 was correct and untouched.
2. **ISO leaf counts (arithmetic).** "Fully-exploded leaf count would be 33" → 32; "bare-clause count 27" → 24, in `ISO-42001-CONTROLS.md:14` and `AUDIT_REMEDIATION_REPORT.md:75`. Operative counts (31 + 38 = 69) were correct and untouched.
3. **SB 26-189 blanket effective-date statement.** The act-level statement in `colorado/README.md:31–33` read as though the whole act took effect 1 January 2027. Qualified: the deployer-disclosure, consumer-rights and AG-enforcement sections took effect on signing (14 May 2026); the remaining sections take effect 1 January 2027.
4. **CO-U-03 qualifier omitted.** CRS §6-1-112(1)(a) opens "Except as provided in subsections (3) and (4)". The qualifier is now in the triage row. The $20,000 figure is unchanged.
5. **EU triage mislabels ISO items in 20 instances (21 replacements in the file).** The findings table listed 20 instances in 15 rows; A.6.2.2 at :143 was missed by the findings table, and 6.1.4 occurs twice. Examples: A.6.2.6 called "verification and validation" three times (true title: "AI system operation and monitoring"); A.8.3 called "AI system change management" three times (true title: "External reporting"); "AI policy" wrongly attached to A.2.3, A.4.4 and A.4.3; risk assessment and impact assessment confused twice each way (6.1.2↔6.1.4, 8.2↔8.4). All corrected to the true titles. CSV IDs were never affected — prose only.
6. **F-3: CA-SB947-1526 × A.8.2 Gap misstates A.8.2** as impact assessment (that is A.5.4's subject). Reworded. Verdict stays None.
7. **Exit-code defect (introduced in Pass 4.2).** The README claimed all four scripts "exit non-zero if any expected invariant fails" — only `verify_pass4.py` had `sys.exit(1)`; the other three always exited 0. All four now exit non-zero on failure, with precise conditions (the structural 88 Source_URL duplicates and the 6 by-design orphan requirements do not fail the run). Verified on deliberately broken copies.
8. **Three more 9× duplications** the sentence-level sweeps could not see: "disclosure" repeated 9 times before the verification-tool phrase in `california-preview/docs/triage.md:333` (U-07) and `california-preview/CHANGELOG.md:34`; "No grouping was applied: each section is one requirement row." 9 times inline in `colorado/docs/methodology.md`. All deduped to one. A word-level repetition sweep is now in `verify_pass4.py`.
9. **Stale date in the audit report.** `AUDIT_REMEDIATION_REPORT.md:17` still said "Colorado 3 December 2026" in the executive summary (Pass 4.2 had moved the date to 4 December). Fixed. The audit report is excluded from the prose sweeps, which is why this survived — noted as a test gap.
10. **`verify_pass4.py` NIST-72 check was a stub.** The comment said "NIST 72 subcategories exactly once" but the code only checked that there were 37 rows. Replaced with a real recomputation: 72 distinct subcategories, per-function counts, contiguity, no duplicates, Req_ID↔Citation agreement.
11. **README overstatement.** "Calculates rather than hard-coding counts" corrected to the truth: the scripts calculate actuals from the data and compare them against EXPECTED values hard-coded from the audit brief; the comparison is the check.
12. **Doc-claim checks never asserted.** `audit_main.py` printed its doc-claim checks without failing on them. Two stale labels were hiding there: the NIST entry still said "Status In effect 37" (actual: "Current — voluntary guidance") and the "Source_Type 'Official text read' on all rows" entry was false for CA (121 Official / 2 Secondary). Both fixed; the checks now assert.
13. **Banner checks were substring-presence only.** The six CO banner checks passed if "4 December 2026" appeared anywhere in the file. They now assert the banner line itself reads "**Last verified:** 4 December 2026".
14. **Stale docstring.** `audit_iso_split.py` referenced `findings-data.md`, a file that does not exist in the package. Removed.
15. **Terminology drift in CSV text.** 22–23 clause-item rows used "control" in Gap/Rationale text (the P4-02 fix had corrected only the .md prose). Four rows that called the clause item itself "the control" were reworded; a CSV terminology sweep is now in `verify_pass4.py`. Generic vocabulary ("document control", "operational control") is untouched.
16. **Confidence inflation (design).** 238/367 High, yet the standard text was never read and no independent expert review exists. No re-rating was performed — re-rating 308 rows on an auditor's say-so would be unverified. Instead the package now discloses, in the README and the audit report, exactly what High measures (source-reading diligence + open-item bookkeeping) and that review is self-review.
17. **Self-review presented as expert review (process).** The only filled Reviewer is the author (Johnathan Payne) on the 28 CPPA rows; 339 rows have no reviewer. The package now states this plainly. No independent expert review exists.
18. **Headline presentation.** The framework table in the root README now carries a High/Medium confidence column (CA 89/34, EU 0/70, NIST 127/0, CO 22/25) so the 65% headline High rate cannot hide the EU 0% High.

---

## 6. False-positive tests

Things the audit suspected and cleared. These are recorded so the next reviewer does not re-litigate them.

- **The 88 audit_main "duplicates" are structural, not duplicates.** One source URL per requirement is the package's design; 360 of 367 rows share their requirement's single URL. Zero real duplicates of any kind (exact rows, (Control_ID, Req_ID) pairs, Req_IDs).
- **The 6 orphan requirements are intentional.** Five unmapped FEHA rows plus CA-SB947-1520 are unmapped by design and documented as such.
- **The signing date 29 May 2026 is correct.** The coag.gov AI page says 1 July 2026; it is wrong. The package was not "corrected" from it.
- **The historical wording that called all 69 mapped items controls, in changelog entries, is a fix record, not a live claim.** Only current substantive documentation was required to drop the term; the changelogs keep the wording as history.
- **"Colo." (5 occurrences) is "D. Colo." in legal citations.** Legitimate abbreviation, not a naming inconsistency.
- **The audit's own Evidence Burden Index worked examples were hand-computed approximations and three of five do not reproduce.** The implementation's exact computation governs: CA-SB53-22757-12 EBI 32 (26 Partial, 2,851 chars — the audit estimated ~3,100), CO-SB26189-1702 EBI 17 (13 Partial, 1,631 chars — the audit estimated ~1,400), EU-AIA-ART27 EBI 7 (5 Partial, 526 chars — the audit used 6, the total row count, as n_partial). The other two examples (CA-ADMT-7150: 16; NIST-GOVERN-1-1: 4) reproduce exactly. This is an audit error, not a package error, and the catalog carries the exact figures.
- **The Exposure Momentum 12-month figure differs by reference date, not by error.** The audit's +18 (REM 0.26) used the 1 December 2026 snapshot; the script uses the package's latest verification date, 4 December 2026, giving +32 (REM 0.47). The 14 EU Annex III requirements effective 2 December 2027 fall inside 13 months from either date but inside 12 months only from 4 December. The 13-month figure (+33, REM 0.49) is identical either way. `--reference-date 2026-12-01` reproduces the audit's figure.
- **The greedy set-cover tail differs by tie-break, not by error.** First eight controls are identical under either rule (62/88); covering all 88 takes 22 controls under the first-appearance tie-break and 20 under a weighted tie-break. The implemented rule (first appearance) is documented in the catalog.
- **The audit's blast-radius node counts (62 for CA-SB53-22757-12, 34 for A.8.2) could not be reproduced from any counting rule consistent with its other examples.** The implemented `impact()` traversal (66 requirements, all strengths; 61 Partial-only) is documented instead.
- **The four `exitCode 1` exec results in the build's handoff record were deliberate failure-path tests**, not build failures. The scripts were expected to exit 1 on the corrupted copies.

---

## 7. Crosswalk quality assessment

**What is strong.** The counts are exact and independently reproducible. The None verdicts are reliable (all 7 sampled no-valid-mapping rows were already None). The ISO split and the NIST 72 are correct against public sources. The legal claims that matter most — the DOJ intervention, the SB 53/SB 942/FEHA dates, the EU amendment, the SB 24-205 repeal — are verified from official texts. The package's own audit tooling now actually fails when it should.

**What is weak, stated plainly.**

- **"Partial" has no degree.** A mapping that satisfies 90% of a requirement and one that satisfies 5% are both "Partial". The stratified sample says 9 of 29 sampled Partial rows are weak-or-worse. The package does not pretend otherwise, but a reader who counts Partials as coverage will overstate it.
- **Confidence measures diligence, not correctness.** High means the cited source was read directly and no open item bears on the row. It does not mean the mapping judgment is right. EU is 0% High for the unrelated EU-U-01 reason; NIST is 100% High because NIST's source is a single public document. The framework split in the README table now makes this visible.
- **Source concentration.** 365 of 367 mappings rest on "Official text read"; the CA module has 2 Secondary (law firm) rows. One URL per framework for EU, NIST and CO. There is no link-liveness monitoring; the live check found 35 of 64 URLs BLOCKED to automated requests (not dead — 0 DEAD), which means automated re-verification will keep hitting walls that a browser would not.
- **The strength distribution is the story.** Zero Full mappings package-wide. 88 of 101 requirements get at least partial help; 13 get none. The highest-leverage control is 9.1 (monitoring, measurement, analysis and evaluation), not the most-mapped A.8.2 — A.8.2 has 17 total mappings but 6 are None; on Partial-only it is 11, joint fourth. A reader who sorts by total mappings will pick the wrong control first.
- **No script can detect a spurious or a missing mapping.** All the automated checks verify structure, counts, dates and prose. Whether a mapping *should* exist is a judgment no script in this package can make. The durable defense is the new `scripts/diff_report.py`: every release must ship with a row-level diff against the previous release, so a mapping change is always visible, attributed, and reviewable.

**The honest headline.** "101 requirements, 367 evaluated pairs: 308 partial mappings, 59 evaluated non-mappings, 0 full mappings. 238 High / 129 Medium confidence, where High records source-reading diligence, not mapping correctness. No attorney review."

---

## 8. Industry insights

Computed from the package data (all OBSERVED or DERIVED unless marked otherwise). Full workings in `REGULATORY_INTELLIGENCE.md`.

- **No requirement maps fully.** 0 Full mappings package-wide — the entire crosswalk is partial coverage or documented non-coverage. (OBSERVED)
- **88 of 101 requirements get at least partial help; 13 get none.** The 13 are the 6 unmapped CA rows plus 7 requirements whose every evaluated pair is None. (OBSERVED)
- **The leverage order is not the frequency order.** Greedy marginal set-cover: 9.1 (+13) → A.7.5 (+12) → A.5.4 (+9) → 6.1.2 (+7) → A.6.2.4 (+6) → A.8.2 (+6) → A.9.2 (+5) → A.8.4 (+4). The first five controls cover 47 of 88 Partial-covered requirements (53%); eight cover 62 (70%). A.8.2, the most-mapped control overall, is sixth in leverage. (DERIVED)
- **Regulatory convergence is high where it matters.** Jaccard over ISO-item sets: CA–NIST 0.94, CA–EU 0.68, EU–NIST 0.67, EU–CO 0.50, CA–CO 0.45, NIST–CO 0.43; mean 0.61. A control set built for California transfers almost entirely to NIST; Colorado is the outlier, as a single-act state regime should be. (DERIVED)
- **Exposure momentum is +49% over 13 months.** 33 of the 68 already-effective requirements' worth of new effective requirements arrive within 13 months of 4 December 2026, and 42% of that growth lands on a single day — 14 requirements on 2 December 2027 (EU Annex III). (DERIVED)
- **Evidence burden is extremely concentrated.** The heaviest requirement (CA-SB53-22757-12, EBI 32) carries eight times the median burden (EBI 4). The top two requirements account for nearly a quarter of the package's total evidence burden. (DERIVED)
- **The nearest dated trigger is 13 days out.** The Early-Warning list (lexicographic, no weights) surfaces the 17 December 2026 PI-motion date first, then the 1 January 2027 Colorado effective date, then the 2 December 2027 Annex III date. (DERIVED)
- **Compression is real but modest.** Effective compression ratio 1.31 requirements per control; greedy ordering reaches 9.4 requirements per control at k=5 and 7.75 at k=8. (DERIVED)

---

## 9. Proprietary algorithm catalog

Ten algorithms are **implemented** in `scripts/regulatory_intelligence.py` and documented with formulas, inputs, worked examples and failure modes in `REGULATORY_INTELLIGENCE.md`. Five further concepts are **designed** there with their formulas and the exact missing inputs that block implementation. Nothing in this catalog is claimed as patented or protected; the differentiators are the marginal set-cover construction and the Jaccard convergence construction applied to this dataset, and the catalog says so.

**Implemented:** Control Leverage (naive + greedy marginal set-cover); Regulatory Convergence Index (Jaccard); Compliance Compression Ratio (effective + greedy); Evidence Burden Index; Exposure Momentum; Evidence Decay; Source Authority Score; Early-Warning Score (lexicographic); Change-Impact Propagation (`impact()` graph traversal); Dependency Concentration.

**Designed (not implemented):** Requirement Volatility, Compliance Friction, Blast-Radius (as a scored index — the traversal exists, the scoring does not), Claim-Evidence Consistency Engine, Divergence Index, Legal Uncertainty Gradient, Obligation Collision Detector, Control Survivability. Each names the missing input (e.g. amendment history, evidence-refresh cadence, per-duty effective dates) so a future implementer knows exactly what data to collect.

**Corrections to the audit's own worked examples** (see §6): the EBI table's three hand-computed figures, the REM reference-date dependence, the greedy tie-break, and the unreproducible blast-radius counts are all resolved in the catalog in favour of the exact computation, with the reason stated.

---

## 10. Competitive differentiation

- **No standalone commercial crosswalk was found** in the market scan (21 November 2026). The closest rival, Alchemy Consulting (Leeds, David Viney), covers three frameworks in a free GitHub beta and has not launched. This package covers four frameworks, 101 requirements, 367 evaluated pairs, with distributed verification scripts and an intelligence layer. That is the differentiation — and it is the only differentiation claimed here.
- **The audit tooling is the moat, not the mappings.** Any competitor can publish a spreadsheet. This package ships `verify_pass4.py`, `audit_main.py`, `audit_nist72.py`, `audit_iso_split.py`, `regulatory_intelligence.py`, `diff_report.py` and `check_links.py` — all runnable from the repository root, standard library only, no network for the core checks — plus 13 unit tests. A buyer can re-run the audit. That is unusual in this market and it is verifiable.
- **The intelligence layer is computed, not asserted.** Leverage order, convergence, compression, burden, momentum, decay, authority and early-warning are all derived from the package's own CSVs by published formulas. A competitor claiming the same numbers would have to show the same computation.
- **What this package does not claim:** it is not legal advice, not attorney-reviewed, not a certification, and ISO 42001 certification alone buys no EU AI Act presumption of conformity. Any competitor claiming otherwise is wrong.

---

## 11. Implemented changes (Pass 5)

All changes below are in this package. No mapping, confidence, or strength value changed anywhere; the Pass 4.2 → Pass 5 diff is exactly five CSV prose cells (0 added, 0 removed rows).

- **Content:** HB 26-1263 effective date corrected in two files; ISO leaf counts corrected (33→32, 27→24) in two files; SB 26-189 act-level statement qualified; CO-U-03 qualifier added; 19 EU triage parentheticals corrected (21 replacements); F-3 Gap reworded; four "the control" CSV rows reworded; three 9× duplications removed; audit-report stale date fixed.
- **Scripts:** exit codes fixed on three scripts; doc-claim checks now assert (two stale labels fixed); NIST-72 check rebuilt as a real recomputation; banner checks now assert the banner line; stale docstring removed; README reproducibility claim corrected; word-level repetition sweep added; CSV terminology sweep added.
- **Disclosure:** "What High confidence means" note in the README; self-review stated plainly in the README and audit report; confidence column added to the framework table.
- **Intelligence layer:** `scripts/regulatory_intelligence.py` (10 algorithms), `REGULATORY_INTELLIGENCE.md` (implemented + designed catalog), `scripts/test_regulatory_intelligence.py` (13 tests), `scripts/diff_report.py` (release-diff defense), `scripts/check_links.py` (opt-in link liveness).
- **Documentation:** Pass 5 entries in `CHANGELOG.md` and `AUDIT_REMEDIATION_REPORT.md` (Pass 5 addendum); this report (`INDEPENDENT_AUDIT_REPORT.md`).
- **Verification:** 130/130 checks, 13/13 unit tests, all failure-path tests exit 1, independent recount with zero discrepancies, link check 0 DEAD.

---

## 12. Remaining recommendations

1. **Expert review before any public claim of accuracy.** An ISO/IEC 42001 expert and a California AI-law practitioner should review the three mapping questions (U-7, U-8, U-9) and a fresh stratified strength sample. The audit's sample says 9 of 29 Partial rows are weak-or-worse; that rate, not the headline count, is the number to improve.
2. **California-licensed attorney review before v1.0 and before sale.** Non-negotiable; the audit is not a legal opinion.
3. **Re-check the PI motion on/after 17 December 2026** (CO-U-02/U-05) and the AG rules before 1 January 2027 (CO-U-01). The Early-Warning list orders these first for a reason.
4. **Ship a diff report with every release.** Run `scripts/diff_report.py <old> <new>` and include the output in the release notes. It is the only durable defense against a spurious or missing mapping, and it costs nothing.
5. **Decide the Partial-degree question.** "Partial" currently covers 5% and 90% alike. Either add a degree (with a stated construction — never an unexplained score) or keep Partial and say so in the README. Do not add a degree silently.
6. **Monitor link liveness.** 35 of 64 load-bearing URLs are BLOCKED to automated requests. Re-run `scripts/check_links.py` monthly; a URL that moves from BLOCKED to DEAD is a verification event, not a footnote.
7. **First quarterly re-check: 18 February 2027.** Re-read the CO docket, the CA U-05 Ninth Circuit decision, and the EU-U-05 Commission deliverables.
8. **Do not push to GitHub until the repository question is settled.** The staging is still blocked on the security-flagged clone; the owner's call (fresh copy vs check the flagged copy first) is outstanding.

---

## 13. Final release readiness

**Release checklist:**

| Item | Status |
|---|---|
| Counts verified (independent recount, zero discrepancies) | ✅ |
| All distributed scripts pass; exit codes correct | ✅ 130/130 checks, 13/13 tests |
| Intelligence layer implemented, tested, documented | ✅ |
| Errors found by the audit fixed or recorded | ✅ 18 fixed, 3 recorded for expert review |
| Legal claims live-checked (16 verified, 5 partial, 1 unverified, 0 contradicted) | ✅ |
| Disclosure of confidence meaning and self-review | ✅ |
| Release diff tool in place | ✅ |
| Expert review of 3 mapping questions | ⏳ Outstanding |
| Attorney review (California module) | ⏳ Not started |
| PI-motion re-check (17 Dec 2026) | ⏳ Dated trigger |
| Repository staging decision | ⏳ Owner's call outstanding |

**Release statement.** This package is releasable as an audited, documented crosswalk with its limitations stated in the open. It is not releasable as a legal opinion, a certification, or a claim of full coverage — and it does not present itself as any of those. The verdict is PASS WITH CONDITIONS: the conditions are expert review of three mapping questions, attorney review before sale, and the dated re-checks in §4. Nothing in this report was invented, fabricated, or inflated; where the audit's own worked examples were wrong, the report says so and gives the exact computation.

*— Independent audit, 4 December 2026. Verification: `python3 scripts/verify_pass4.py` (130/130), `python3 scripts/audit_main.py`, `python3 scripts/audit_nist72.py`, `python3 scripts/audit_iso_split.py`, `python3 scripts/regulatory_intelligence.py`, `python3 -m unittest scripts.test_regulatory_intelligence` (13/13), `python3 scripts/diff_report.py <previous> <this>`.*
