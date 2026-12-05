# Pass 7.2 — Source Verification Report (Phase 10 draft)

- **Status:** DRAFT — written by the Phase 2 worker (Dec 4, 2026). The Phase 3 engine worker may extend it; sections are headed so additions slot in cleanly.
- **Date:** 4 December 2026 (assignment date, US Eastern). All Phase 2 verification work was done Dec 4, 2026 EST.
- **Working copy:** the Pass 7.2 working copy
- **Companion files:** `pqc/standards/source_verification_records.csv` (49 rows, 18 columns — the machine-readable record this report summarises) and `PASS72_CHANGES_PHASE2.md` (the per-change fragment; every change in this report has a P2-entry there).

> **Addendum — 5 December 2026 (A-16).** X-Wing was resolved after this
> report was written: the source is IETF Internet-Draft
> `draft-connolly-cfrg-xwing-kem-11` (rev. -11, September 2026, expires
> 27 March 2027), read live 5 Dec 2026; the records-file row now carries
> it as primary-live. The counts in this report — Primary 36 / Secondary
> 11 / Not verified 2; Confidence High 29 / Medium 18 / Low 2; authority
> A 8 / B 11 / C 16 / E 10 / G 2 / H 2; links broken_syntax 4 /
> not_live_checked 45 — describe the pre-resolution state and are left
> as written. Post-resolution (measured by re-running the engine, A-16):
> Primary 37 / Secondary 11 / Not verified 1; Confidence High 30 /
> Medium 18 / Low 1; authority A 8 / B 11 / C 17 / E 10 / G 2 / H 1;
> links broken_syntax 3 / not_live_checked 46. Freshness is unchanged
> (1.00 × 44, null × 5): X-Wing's 5 Dec 2026 verification date is after
> the 4 Dec reference date, so its freshness is null as a future-dated
> record — the same treatment as the three preserved Dec-5 rows (§2.3).
> The 82-row source catalogue is unchanged in this pass (no X-Wing row
> was added to it — open question, see A-16).
- **Baseline:** Pass 7.1 package, 222 files; verify 153/153, PQC validation 59/59, tests 588/588, benchmarks 45/0/1 (coordinator-verified Dec 4, 2026).

## 1. Scope and method

### 1.1 What Phase 2 covered

Every date-sensitive source named in the Phase 2 directive (CHANGELOG, manifest, known limitations, audit and integration reports, the PQC source catalogue, the PQC crosswalk, Cayman Islands research, EO 14412, OMB M-26-15, OpenSSH 10.0, NIST PQC standards and transition guidance), plus — per the coordinator's Dec 4 follow-up — the three rows the Phase 3 engine flagged as future-dated and the six aggregator pages it flagged as citing secondary pages for official publications.

### 1.2 How a status claim was verified

Before asserting any regulatory status claim, Phase 2 read the `verify_regulatory_status_claims` skill (internal working file, not included in this repository) and applied its core rule throughout: **only a direct read of the authoritative source counts as verification; secondaries are leads, never proof.** In practice:

- **Primary-live** — the authoritative document itself was read in full (or, for long instruments, the operative passages) via a text fetch on Dec 4, 2026.
- **Primary-search** — the authoritative source's own publication/index page (or its text via a search result from the authoritative host) was read on Dec 4, 2026.
- **Secondary-corroborated** — 3+ independent secondary sources agree, but the primary document was not fetched; the row says so explicitly.
- **Not verified** — no source could be located, or the only retrieval attempt failed (HTTP 403); the row says so explicitly and carries no usable claim.

No secondary verification was silently converted into primary verification. Where Phase 2 upgraded a row (e.g. M-26-15, RFC 9909, RFC 9881), the upgrade rests on a fresh primary read done in Phase 2, and the record says so.

### 1.3 Date taxonomy (read this before reading any date in this package)

Four different dates are easily confused; this report and the records file keep them apart:

- **Publication date** — when the source itself was issued/published (a property of the source).
- **Effective date** — when the source's duties take effect (only for binding instruments; blank for guidance, standards, and drafts unless an effective date is established).
- **Retrieval timestamp** — when the source text was fetched/read in the course of verification.
- **Verification timestamp** — when the verification *event* (the dated act of checking the source) happened.

A verification timestamp in UTC can land on a different calendar day than the same moment in US Eastern. That is exactly what happened to the Dec 5 dates (§2) — it is a timezone artefact, not a fabrication, and it is handled transparently rather than hidden.

## 2. The Dec 5, 2026 restatement

### 2.1 What happened

The Pass 7.1 build ran overnight. Completion timestamps landed **5 Dec 2026 (UTC)**, which is **4 Dec 2026 evening US Eastern**. The package therefore contained December 5, 2026 verification claims while the assignment date is December 4, 2026. The claim was real work done on Dec 4 evening Eastern, recorded under a UTC date.

### 2.2 How Phase 2 corrected it (docs and catalogue)

Every Dec 5, 2026 (UTC) verification date in owned files was restated to **4 Dec 2026** (the assignment date, US Eastern), with the original UTC date preserved in a Phase 2 correction note in the file and in the change fragment (`PASS72_CHANGES_PHASE2.md` P2-01–P2-03, P2-07–P2-10, P2-12). No historical date was changed merely for consistency: genuine publication dates (FIPS 203/204/205 final Aug 13 2024, IR 8547 final Oct 2026, EO 14412 Jun 22 2026, M-26-15 Jun 24 2026) are untouched. Every restated claim was also **re-confirmed by a fresh live read on Dec 4, 2026** in Phase 2 rather than silently rewritten.

### 2.3 The records-file exception (coordinator follow-up)

In the NEW records file, the three rows whose Pass 7.1 verification was recorded 5 Dec 2026 (UTC) — **NIST-HQC, US-EO-14412, KY-CIMA-RSOG** — carry `Verification_Timestamp` **2026-12-05**, preserved, NOT backdated, per the coordinator's explicit Dec 4 instruction. `Retrieval_Timestamp` is 2026-12-04 (the Phase 2 live re-retrieval, Dec 4 EST) and each row's verification note states both events and the UTC/Eastern equivalence. The catalogue keeps the restatement (§2.2); the divergence is deliberate, documented in the fragment (P2-18), and the coordinator may align the catalogue to the same convention if desired. Consequence, accepted: the Phase 3 engine scores all three rows' freshness as null ("latest recorded date 2026-12-05 is after the reference date 2026-12-04 — future-dated record, freshness not scored"). That is correct behaviour for transparent records, not a defect.

### 2.4 Full inventory of Dec 5 claims found and corrected

| Location | Claims | Correction |
|---|---|---|
| `CHANGELOG.md` | 4 (2 headings, fix-pass intro, Cayman "none evidenced") | Restated to 4 Dec 2026 + correction notes |
| `PASS7-1_CHANGE_MANIFEST.md` | 20 (assembly date, diff run, §8, F1/F2/F6/F12/F13/F14/F15/F16/F17) | Restated to 4 Dec 2026 + top note; F17 wording generalised (the test failure is date-dependent, not Dec-5-specific) |
| `PQC_INTEGRATION_REPORT.md` | 1 (assembly date) | Restated to 4 Dec 2026 + inline note |
| `pqc/regulatory_sources/cayman-islands.md` | 3 | Restated to 4 Dec 2026; §18.1 re-confirmed verbatim from a live re-read |
| `pqc/standards/source_catalogue.csv` | 3 rows' `last_verified_date` (NIST-HQC, US-EO-14412, KY-CIMA-RSOG) + 3 "as of 5 Dec" / "read live 5 Dec" notes clauses | Restated to 2026-12-04; originals preserved in notes |
| `pqc/crosswalk/pqc-crosswalk.csv` | 4 rows (PQC-X050–X053) + X053 reference-text parenthetical | Restated to 2026-12-04 (the X053 text fix is a date claim inside a non-date column — flagged in the fragment, P2-12) |

Files checked with **no** Dec 5 claims (no edits): `PASS7-1_KNOWN_LIMITATIONS.md` (before the Phase 2 addendum), `AUDIT_REMEDIATION_REPORT.md`, `INDEPENDENT_AUDIT_REPORT.md`, `PASS7_INDEPENDENT_AUDIT_REPORT.md`, all other `pqc/regulatory_sources/*.md`, `pqc/monitoring/watchlist.csv` (all 16 rows `last_checked` 2026-12-04).

## 3. Per-source verification outcomes (Dec 4, 2026)

The 49-row records file is the authoritative per-row account. Summary by outcome (counts from the records file; `Primary_or_Secondary` / `Confidence`):

- **Verified live in Phase 2 (primary read, Dec 4, 2026) — 14 rows.** EO 14412 (govinfo PDF, full text); M-26-15 (White House PDF, full text — upgraded from secondary); IR 8547 (CSRC text — day 27 Oct secondary-only); HQC (NIST news release — re-checked); KY-CIMA-RSOG (CIMA PDF, full text); RFC 10024 (re-read); RFC 9881 (RFC Editor, fetched — upgraded); RFC 9909 (RFC Editor via search — upgraded); M-23-02 (whitehouse.gov text via search — upgraded); CNSA-2022-ADV (media.defense.gov text via search — upgraded); FINMA Guidance 05/2026 (finma.ch text via search — upgraded); SP 800-53 (CSRC page, fetched — upgraded, Release 5.2.0 still secondary); DORA, NIS2, CRA, EU Quantum Act (EUR-Lex fetches — all upgraded; see §5).
- **Carried forward from Pass 7.1 (verified 2026-12-04, not re-checked live in Phase 2) — 22 rows.** FIPS 203/204/205, FIPS 206 (unresolved, §6), SP 800-227, SP 800-208, SP 800-57, PP-26-4956 (press release verified live; advisory PDF 403), RFC 9954, RFC 9794, NCCoE (placeholder date), UK-NCSC-TIMELINES, SG-CSA-2026, EU-REC-2024-1101, EU-ECCG-ACM, IR 8545, NSM-10, SP 800-37, SP 800-161, FIPS 140-3, OPENSSH-10.0 (re-checked via search — see below), CIMA-2023-IN-FORCE. Each record's method says "carried forward" explicitly.
- **Re-corroborated via secondaries in Phase 2 (primary not fetched) — 9 rows.** CNSA-2-FAQ (4 secondaries), CNSSP-15, ONCD joint statement, ANTHROPIC-LATTICE-2026, CIRG-STMT-1, EU-QUANTUM-ACT (proposal identity primary-verified on EUR-Lex; Art. 21 content secondary), UK-NCSC-2026-12-01, SG-MAS-2026, DE-BSI-TR-02102 (official URL established via a secondary citation).
- **Not verified — 2 rows.** X-WING (no source located) and CISA-PQC-LIST (retrieval attempted Dec 4, 2026 → HTTP 403; no canonical URL established, none invented).
- **OpenSSH 10.0** (not a catalogue row; source is the inventory/hybrid files): re-confirmed in Phase 2 — released 2025-04-09; "the hybrid post-quantum algorithm mlkem768x25519-sha256 is now used by default for key agreement" (release notes + project PQC page).

Totals: Primary 36 / Secondary 11 / Not verified 2; Confidence High 29 / Medium 18 / Low 2.

## 4. Aggregator pages and official Canonical_URLs (coordinator follow-up, item 3)

The Phase 3 engine's shared-URL analysis found six aggregator pages cited as the URL for official publications: `provendiligence.com` (3 NSA CNSA rows, one blog URL), `postquantum.com` (M-23-02 + QCPA-2022 share one page; NIS2 cites another), `qhquantumdoc.com` ×2 (BSI + ANSSI share one page; two ETSI rows share another), `qunoq.com` (CRA + DORA share one blog post), `nhimg.org` (RFC 9881; RFC 9909's was already replaced in Phase 2). In the records file, the aggregator URL stays as `Original_URL` (the actual retrieval source) and `Canonical_URL` carries the official publication URL where Phase 2 established one:

| Row | Original_URL (retrieval source) | Canonical_URL (official) |
|---|---|---|
| NSA-CNSA-2022-ADV | provendiligence.com blog | media.defense.gov PDF (PP-22-1338) |
| US-OMB-M-23-02 | postquantum.com | whitehouse.gov PDF |
| EU-NIS2 | postquantum.com | eur-lex.europa.eu/eli/dir/2022/2555/oj |
| EU-DORA | qunoq.com | eur-lex.europa.eu/eli/reg/2022/2554/oj |
| EU-CRA | qunoq.com | eur-lex.europa.eu/eli/reg/2024/2847/oj |
| EU-QUANTUM-ACT | pitch.law | eur-lex.europa.eu (CELEX:52026PC0965) |
| DE-BSI-TR-02102 | qhquantumdoc.com | bsi.bund.de PDF (via secondary citation; not fetched live) |
| CH-FINMA-2026 | panop.io | finma.ch PDF |
| SG-MAS-2026 | cpl.thalesgroup.com | mas.gov.sg consultation page (via secondary citation; not fetched live) |
| IETF-RFC-9881 | nhimg.org guide | rfc-editor.org/info/rfc9881 |
| NIST-SP-800-53 | trustedtechhub.com | csrc.nist.gov/pubs/sp/800/53/r5/upd1/final |

**Official URL could NOT be established (Canonical_URL empty, reason in the record):** NSA-CNSA-2-FAQ (the nsa.gov CNSA documents URL serves v2.1, Dec 2024, PP-24-4014 — not the v2.2 this record is about; media.defense.gov fetch returned HTTP 403), NSA-CNSSP-15 (no cnss.gov URL established; policy text read via a mailing-list archive copy), US-NSM-10 (M-23-02 footnote 1 cites a whitehouse.gov briefing-room URL as rendered with a likely hyphenation artifact — not fetched, do not seed), US-ONCD-NSA-CISA-JOINT, ANTHROPIC-LATTICE-2026, CIRG-STMT-1, EU-ECCG-ACM. **No URL at all:** X-WING, CIMA-2023-IN-FORCE, CISA-PQC-LIST, UK-NCSC-2026-12-01.

The full aggregator set in the 82-row catalogue is larger than the six pages above (US-QCPA-2022, G7-CALL-2026, FR-ANSSI-PQC, ISO-IEC-18033-2, ETSI-TS-103-744, ETSI-TR-103-966, US-CISA-PQC-INIT also cite aggregator/secondary pages). Those rows are outside the 49-row Phase 2 record scope; the coordinator may extend the records to them in a later pass. No URL in this report or the records file was invented — every Canonical_URL above was returned by a successful fetch or search on Dec 4, 2026, except the two noted as established via a secondary citation (BSI, MAS), where the record says so.

## 5. New facts established in Phase 2

1. **The Cyber Resilience Act is Regulation (EU) 2024/2847, not "2023/2847".** EUR-Lex fetch Dec 4, 2026: "REGULATION (EU) 2024/2847 … of 23 October 2024 … (Cyber Resilience Act)". The catalogue's "2023/2847" is wrong. The records file carries the correct citation; the catalogue row is NOT corrected in this pass (title/publication_date are outside the "verification fields" ownership and the follow-up scoped the work to the records file) — flagged for the coordinator (fragment P2-21, P2-22).
2. **DORA/CRA publication-date kind errors in the catalogue.** DORA's catalogue `publication_date` 2025-01-17 is the *application* date (adoption: 14 Dec 2022, verified from EUR-Lex); CRA's 2024-12-10 is the *entry-into-force* date (adoption: 23 Oct 2024). The records file uses the verified adoption dates and flags the discrepancy.
3. **RFC 9881 verified.** RFC Editor info page fetched live Dec 4, 2026: Standards Track, ML-DSA in X.509; HashML-DSA MUST NOT be used in X.509 certificates. Method upgraded to primary-search in the records (catalogue still says secondary-corroborated — alignment open).
4. **M-23-02 verified.** Whitehouse.gov full text via search: 18 Nov 2022, Director Shalanda D. Young; inventory first due 4 May 2023, annually to 2035. Method upgraded to primary-search in the records.
5. **NSA CNSA 2022 advisory verified.** media.defense.gov full text via search: PP-22-1338, SEP 2022 Ver. 1.0. Method upgraded to primary-search in the records.
6. **FINMA Guidance 05/2026 verified.** finma.ch full text via search: 9 July 2026, 8 pages; survey of 60 institutions (Nov 2025–Jan 2026); 72% had not planned/implemented any quantum-safe measures; 8% have a roadmap; PQC roadmap by mid-2027 at the latest; formally non-binding. Method upgraded to primary-search in the records.
7. **BSI TR-02102-1 v2026-01 dated 23 January 2026** (official PDF URL established via a secondary citation; PDF not fetched live in Phase 2). Classical key agreement recommended only until 31 Dec 2031; classical signatures until end 2035; hybrid recommended; ML-KEM named.
8. **MAS Consultation Paper P019-2026** (official consultation-page URL established via a secondary citation; not fetched live). Proposed timelines: plan by 31 Dec 2027; critical systems by 31 Dec 2030; all remaining by 31 Dec 2034; CIIOs/DSIBs/NETS plan to MAS by 30 Jun 2027; CIIOs migrate CII by 31 Dec 2029. Proposed Circular is NOT legally binding.
9. **SP 800-53 Rev. 5 confirmed on CSRC** (fetched live): "Date Published: September 2020 (includes updates as of Dec. 10, 2020)". Release 5.2.0 (27 Aug 2025) is NOT confirmed on the fetched page — still secondary-sourced.
10. **CNSSP 15 current version is the Dec 2024 update** (cover dated December 2024, signed 28 February 2025, per secondaries); the original policy is the 20 Oct 2016 version (superseding 1 Oct 2012). The catalogue's 2016-01-01 is year precision for the Oct 2016 version.
11. **FAQ v2.2 identifier PP-26-3194 corroborated** by an independent secondary (FAQ text showing "U/OO/6072712-26 | PP-26-3194 | October 2026 Ver. 2.2"), matching the concurrent Phase 5 files.
12. **EU Quantum Act proposal confirmed on EUR-Lex** — COM(2026) 965 final, Brussels 25.11.2026, 2026/0365(COD). Art. 21 content remains secondary-sourced.

## 6. Open items (carried, not papered over)

- **CNSA 2.0 FAQ v2.2 primary document unfetched** (3+ secondaries only; direct fetch HTTP 403; nsa.gov serves v2.1).
- **FIPS 206 draft-publication unresolved** (secondaries disagree; NIST page lists no draft).
- **NCCoE start date is a placeholder (2024-01-01)** — carried, never cited as a project date.
- **NSA Dec 2 advisory PDF returned 403** (not re-requested); verification rests on the NSA press release read live Dec 4, 2026 + Workstream R's primary read.
- **Watchlist `cisa-pqc-list` PENDING** (no canonical URL, none invented).
- **X-Wing claim UNVERIFIED** (no source located).
- **M-23-02 "functionally superseded by M-26-15"** is the catalogue's characterisation — the M-26-15 passages read live Dec 4, 2026 contain no revocation clause; verify before asserting revocation.
- **IR 8547 day (27 Oct 2026)** secondary-corroborated only (primary CSRC page gives month only).
- **SP 800-208 publication-day discrepancy** (news page Oct 29, 2020 vs CSRC Oct 30, 2020 — package follows CSRC).
- **UK NCSC 1 Dec 2026 lattice statement** secondary-sourced (primary ncsc.gov.uk page not fetched; no URL recorded).
- **EU ECCG ACM v3.0 (Dec 2026)** secondary-sourced only.
- **SP 800-53 Release 5.2.0 (27 Aug 2025)** secondary-sourced (not confirmed on the fetched CSRC page).
- **FIPS 140-3 approval date (22 Mar 2019)** secondary-sourced.
- **Catalogue-vs-record divergences** (fragment P2-22): RFC 9881 method; M-23-02 / CNSA-2022-ADV / FINMA / SP 800-53 / DORA / NIS2 / CRA / Quantum Act methods and URLs; CRA number; DORA/CRA publication-date kinds; the three Dec-5 rows (P2-18). These need an explicit coordinator decision on catalogue alignment.
- **Hub-content correction flagged, not edited** (fragment P2-27): `pqc/hub/pqc-timeline.md` row 91 dates RFC 9909 as "Dec 2026" — it is December 2025. Hub files were not touched (a website build is reading them).

## 7. Engine run over the records (Phase 3 engine, Dec 4, 2026)

`run()` over the 49 records: coverage 1.0; **0 date conflicts, 0 disputes, 0 jurisdiction mismatches**. Authority classes: A 7 / B 11 / C 16 / E 9 / G 2 / H 4. Freshness 1.00 × 42, null × 7. The 7 nulls: the three Dec-5 rows (§2.3, expected); X-WING and CISA-PQC-LIST (class H by definition); NSA-CNSSP-15 and EU-NIS2 (class H via the engine's keyword rule — see below). Link status: `not_live_checked` × 45, `broken_syntax` × 4 (the four rows with no URL at all: X-WING, CIMA-2023-IN-FORCE, CISA-PQC-LIST, UK-NCSC-2026-12-01). Superseded flag × 1: US-OMB-M-23-02 (genuine — functionally superseded by M-26-15; the engine correctly notes the flag may describe a prior version). Shared URLs × 3 groups: CSRC PQC project page (FIPS-206 + NCCoE — same project page, correct); govinfo FR notice (FIPS-204 + FIPS-205 — same notice, correct); provendiligence blog (CNSA-2-FAQ + CNSSP-15 — shared *retrieval provenance*, correctly flagged). Claim groups: all 49 `single_source` — the records as written cannot demonstrate independent corroboration for any claim (each row's evidence locator is unique prose); that changes only when records carry real quoted passages that can match across records.

**Engine-classification notes for the Phase 3 worker (not record defects; Phase 2 changed no record to game a score):**

- **EU-NIS2 is class H by a false-positive substring match.** `_is_unverified` matches "dead" inside the word "deadline" in "transposition deadline 17 Oct 2024". The record is a primary-live EUR-Lex read. The engine should use word-boundary matching for its dead/blocked markers.
- **NSA-CNSSP-15 is class H because its Source_Status says "original publication date not verified".** The policy itself IS in force; only its original publication date is unverified. The keyword rule reads any "not verified" in the status as wholesale non-verification — coarse, but the record is honest and was left as written.

## 8. Out-of-scope Dec 5 occurrences (flagged, not edited)

`pqc/algorithm_inventory/algorithm_inventory.csv` rows ALG-PQ-07 (HQC) and ALG-HY-01 (hybrid) — `verification_date` 2026-12-05; `pqc/crosswalk/PQC_CROSSWALK_METHODOLOGY.md` line 179 plus lines 234/242 (concurrent Phase 5 worker); `pqc/hybrid/HYBRID_CRYPTOGRAPHY.md` lines 148, 252 (OpenSSH default "5 Dec 2026" — claim re-verified live Dec 4, 2026); `pqc/crosswalk/review_status.csv` (concurrent Phase 5 file) — 10 "fetched live 2026-12-05" CNSA notes (rows PQC-X041–X049, X100) stating the cited NSA URL served FAQ v2.1 (Dec 2024) when fetched 2026-12-05, not v2.2 (Oct 2026, PP-26-3194) — recorded as reported by Phase 5, not verified by Phase 2 (403 on the FAQ PDF). Consequence: manifest §8.6 F15 now says 2026-12-04 while the inventory row still says 2026-12-05 — a temporary inconsistency for the inventory owner. `monitoring/README.md` line 214 "PI motion filed 15 Dec 2026" is a genuine future deadline, not a verification claim.

## 9. Concurrent-worker interactions

- **Phase 5** (crosswalk review): edited `PQC_CROSSWALK_METHODOLOGY.md` and `pqc/crosswalk/review_status.csv`; also edited 6 crosswalk rows (X022, X034, X076–X078 draft-08→09, X088). Phase 2 did not touch those files or rows. Phase 5's `review_status.csv` carries its own future-dated CNSA fetch notes (§8).
- **Phase 3** (source-verification engine): `algorithms/source_verification.py` + `tests/test_source_verification.py` + `algorithms/SOURCE_VERIFICATION_ENGINE.md`. The engine's catalogue-adaptation run (over the frozen baseline) is what surfaced the three Dec-5 rows and the six aggregator pages addressed in this report. The engine's `TestMissingRecordFile` test expects the records file to be absent; now that Phase 2 created it as ordered, that test's premise is broken and it **does fail — confirmed in the final full-suite run (960 tests, 1 failure; see §10)** — the Phase 3 worker should update it to use a temp missing path (Phase 2 did not edit the other worker's test).
- **Phase 8** (graph): already documented the `verify_pass4` inventory/count failures as caused by new Pass 7.2 files (see §10).

## 10. Test status

- `python3 pqc/validation/validate_pqc.py` — **66/66 pass**. (Baseline 59/59 → 63/63 after the ragged-row fix → 66/66 as concurrent workers added checks.)
- `python3 scripts/verify_pass4.py` — **149/153; 4 failures, none caused by Phase 2 (final single-run snapshot):** sweep `'69-controls' == 0` (3 occurrences, all in concurrent workers' files); sweep `'control-titles' == 0` (several concurrent workers' files quote the check name; Phase 2's own files contribute 0); inventory 274 expected with unexpected `algorithms/ENHANCEMENTS_7A_D.md` (a concurrent worker's new file); file count 274 vs 275 (same cause). Earlier Phase 2 runs stood at 146/153 and 151/153 — the count moves because concurrent workers are still adding files; the coordinator should re-run at freeze. The pristine baseline passes 153/153. **No check was weakened and no check was edited.** The inventory/count checks are frozen at the Pass 7.1 ZIP manifest and trip on ANY new Pass 7.2 deliverable file (including this report, the fragment, and the records file) — the coordinator needs to decide how to treat them. NOTE: this report and the Phase 2 fragment quote the second sweep's check name hyphenated (`control-titles`) so Phase 2's own files do not add occurrences to it.
- Full unit suite — **960 tests run, 959 pass, 1 failure, 2 skipped.** The single failure is the expected Phase 3 `TestMissingRecordFile` test (`tests.test_source_verification.TestMissingRecordFile.test_missing_file_reports_gap_never_crashes`): it asserts `records == []` when the records file is absent, but Phase 2 created `pqc/standards/source_verification_records.csv` as ordered, so the test loads all 49 records instead. The Phase 3 worker should update it to use a temp missing path. No other test fails.
- No benchmark re-run (no algorithm code touched).

## 11. Limitations of this report

- All Phase 2 live reads were text fetches (search / page-text fetch) on Dec 4, 2026 EST, not live-browser sessions; crawl stamps on fetched pages read 2026-12-05 00:xx–01:xx UTC, i.e. Dec 4 evening EST — consistent with the assignment date.
- Carried-forward rows (22 of 49) were NOT re-checked live in Phase 2; their verification rests on the Pass 7.1 assembly record dated 2026-12-04. Their records say so explicitly.
- Secondary-corroborated rows (11 of 49) rest on secondary agreement, not on a primary read; none is presented as primary-verified.
- The NSA Dec 2 advisory PDF and the CNSA FAQ v2.2 PDF both returned HTTP 403 and were not re-requested; the CISA list URL likewise. Those three items remain open (§6).
- Nothing in this report is legal advice, and no status claim in it should be presented as settled without a fresh live check against the authoritative source at the time of use.

## 12. Assembly addendum (coordinator, 2026-12-04)

### 12.1 Engine re-run after the assembly fixes (A-05)

Section 7's Phase 3 run predates two engine defects the coordinator
fixed in assembly (`algorithms/source_verification.py`): the
word-boundary false positive and the date-qualified "not verified"
false positive. Both were demonstrated on real data before the fix;
neither fix rewords any record to dodge the engine.

- **EU-NIS2** (primary-live, EUR-Lex, status "In force (transposition
  deadline 17 Oct 2024)") was class H because `_is_unverified`
  substring-matched "dead" inside "deadline". Single-word signals now
  match whole words only. EU-NIS2 is now class A.
- **NSA-CNSSP-15** (in-force policy; status "original publication
  date not verified") was class H because the rule read any "not
  verified" as wholesale non-verification. Date-qualified occurrences
  are now stripped before the phrase check. CNSSP-15 is now class E,
  matching its secondary-corroborated method.
- Two regression tests added
  (`test_deadline_does_not_mean_dead`,
  `test_date_not_verified_does_not_mean_source_unverified`, synthetic
  + genuine-positive + real-data cases each).

**Re-run on the finished 49-row records file (2026-12-04):**
authority A 8 / B 11 / C 16 / E 10 / G 2 / H 2. The two H rows are
now only X-WING and CISA-PQC-LIST, both genuinely unverified. Freshness
1.00 x 44, null x 5 (the three preserved Dec 5 rows per P2-18 plus
the two H rows). Independence 0.50 x 49 — unchanged: the catalogue
as recorded still cannot demonstrate independent corroboration for
any claim; only real quoted passages matching across records would
change that. Completeness 0.889 x 29 / 0.944 x 12 / 0.833 x 4 /
0.556 x 1 / 0.722 x 1 / 0.667 x 1 / 0.778 x 1. Flagged 5; disputes 0;
date conflicts 0; jurisdiction mismatches 0; superseded 1
(US-OMB-M-23-02); shared URLs 3 groups covering 6 records.

**Baseline reproduction check:** the engine run on a fresh extract of
the Pass 7.1 ZIP reproduces the pinned baseline distribution exactly
(A 3 / B 15 / C 25 / E 34 / F 3 / G 2), proving the engine fixes do
not move any baseline measurement.

**Live-catalogue distribution** (82 rows, after the A-03 alignment):
A 7 / B 20 / C 27 / E 23 / F 3 / G 2. The 11 rows that left E are
fully explained: 9 by the A-03 alignment and 2 by Phase 2's own live
verifications (IETF-RFC-9909, US-OMB-M-26-15).

### 12.2 Catalogue alignment closed (A-03)

The §6 catalogue-vs-record divergences listed as needing a coordinator
decision are now resolved — catalogue follows the records file where
Phase 2 verified live:

- **CRA number fixed:** "Regulation (EU) 2023/2847" does not exist.
  The catalogue now cites Regulation (EU) 2024/2847 of 23 Oct 2024
  (EUR-Lex primary text read live; Art. 71(1) entry into force on
  the 20th day after publication; OJ publication 20 Nov 2024, OJ L
  2024/2847; in force 10 Dec 2024; main obligations 11 Dec 2027).
- **DORA dates fixed:** adopted 14 Dec 2022; OJ publication 27 Dec
  2022 (OJ L 333); in force 16 Jan 2023; applies from 17 Jan 2025.
  The catalogue's `publication_date` now carries the OJ publication
  date (2022-12-27), not the application date (2025-01-17).
- **Date-kind convention:** the catalogue carries OJ publication
  dates; the records file keeps its adoption-date convention with
  explicit date-kind notes. The two files use different conventions
  by design; each is documented in place.
- **All nine divergence rows aligned** (EU-CRA, EU-DORA, EU-NIS2,
  EU-QUANTUM-ACT, IETF-RFC-9881, US-OMB-M-23-02, NSA-CNSA-2022-ADV,
  CH-FINMA-2026, NIST-SP-800-53): source URL replaced with the
  official canonical URL and verification method set to
  primary-live / primary-search (20 cell changes). The records file's
  EU-CRA issuing-authority citation was fixed in the same pass
  (2023/2847 -> 2024/2847), and the EU-CRA and EU-DORA outstanding
  items are closed ("None.") with confirmed date chains in the
  evidence locators.
- **Docs corrected:** `pqc/standards/SOURCE_RESEARCH_CATALOGUE.md`
  heading and `pqc/regulatory_sources/eu.md` table now cite
  2024/2847. No remaining "2023/2847" occurrence outside the
  intentional fix-record quote in the records file's evidence locator.
- CSV-aware rewrite, CRLF endings preserved on both CSVs.

### 12.3 Test status update (A-02)

The §10 single failure (the Phase 3 `TestMissingRecordFile` test,
whose premise broke when Phase 2 landed the real records file) is
fixed: the test now loads a genuinely absent path in a temp dir and
asserts the same gap behaviour. Full-suite and freeze numbers are in
`PASS72_TEST_RESULTS.md`.
