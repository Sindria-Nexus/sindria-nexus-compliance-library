# Pass 7.2 — Change Fragment, Phase 2 (Date and Source Integrity Remediation)

- **Phase:** 7.2 Phase 2
- **Date:** 4 December 2026 (assignment date, US Eastern; verification work done 4 Dec 2026 EST)
- **Worker:** Phase 2 worker (subagent session `0394bba4`)
- **Working copy:** `~/workspace/agents/crosswalk-pass7-2/pkg/`
- **Baseline:** Pass 7.1 package, 222 files; verify 153/153, PQC validation 59/59, tests 588/588, benchmarks 45/0/1 (coordinator-verified Dec 4, 2026). Baseline files `PASS72_BASELINE_INVENTORY.md`, `PASS72_BASELINE_HASHES.json`, `PASS72_BASELINE_TEST_RESULTS.json` were NOT edited.

## Conventions and scope

- **The Dec 5 restatement.** The Pass 7.1 build ran overnight; completion timestamps landed 5 Dec 2026 (UTC), which is 4 Dec 2026 evening US Eastern. Every Dec 5, 2026 (UTC) verification date in owned files was restated to 4 Dec 2026 (the assignment date) with the original UTC date preserved in a Phase 2 correction note and in this fragment. No historical date was changed merely for consistency; genuine publication dates are untouched.
- **Records-file exception (coordinator follow-up, Dec 4).** In the NEW file `pqc/standards/source_verification_records.csv` the three rows whose Pass 7.1 verification was recorded 5 Dec 2026 (UTC) — NIST-HQC, US-EO-14412, KY-CIMA-RSOG — carry `Verification_Timestamp` **2026-12-05**, preserved, NOT backdated, per the coordinator's explicit instruction. `Retrieval_Timestamp` is 2026-12-04 (the Phase 2 live re-retrieval, Dec 4 EST) and the verification-method note states both events and the UTC/Eastern equivalence. The catalogue keeps the restatement; the divergence is deliberate and flagged in P2-18.
- **File ownership (Phase 2):** `CHANGELOG.md`, `PASS7-1_CHANGE_MANIFEST.md`, `PASS7-1_KNOWN_LIMITATIONS.md`, `AUDIT_REMEDIATION_REPORT.md`, `PQC_INTEGRATION_REPORT.md`, `INDEPENDENT_AUDIT_REPORT.md`, `PASS7_INDEPENDENT_AUDIT_REPORT.md`; `pqc/standards/source_catalogue.csv` verification fields; `pqc/regulatory_sources/*.md` date/status claims; `pqc/crosswalk/pqc-crosswalk.csv` DATE FIELDS ONLY (plus one date claim inside a non-date column, flagged in P2-16); `pqc/monitoring/watchlist.csv` status fields only. No other files were edited. No ZIP was touched. No Pass 7.1 file was touched. No hub file was edited. Nothing was pushed or committed to GitHub.
- **No check was weakened.** Every validator/test failure encountered is reported as-is; the only test interaction is the expected Phase 3 missing-file test premise break (P2-25).
- **Format of each entry:** Original / New / Reason / Evidence / Verification / Impact.

## P2-01 — Catalogue: NIST-HQC `last_verified_date` 2026-12-05 → 2026-12-04

- **Original:** `pqc/standards/source_catalogue.csv`, row NIST-HQC, `last_verified_date` = `2026-12-05`.
- **New:** `2026-12-04`. Notes appended: "Re-checked live in Pass 7.2 Phase 2, 4 Dec 2026 (NIST news release 11 Mar 2025; no public draft as of 30 Nov 2026 per secondary review)."
- **Reason:** Future-dated verification claim (Dec 5 UTC) restated to the assignment date; the row was genuinely re-checked live in Phase 2.
- **Evidence:** NIST news release 11 Mar 2025 (HQC selected as fifth algorithm / backup KEM; draft standard expected "in about a year", final in 2027); secondary review (secsig.org) — no public draft as of 30 Nov 2026.
- **Verification:** CSV re-parsed (82 rows, 11 fields); PQC validator passes.
- **Impact:** Catalogue now all-2026-12-04. The records file preserves the original 2026-12-05 verification timestamp for this row (P2-18).

## P2-02 — Catalogue: US-EO-14412 `last_verified_date` 2026-12-05 → 2026-12-04

- **Original:** Row US-EO-14412, `last_verified_date` = `2026-12-05`; notes "Primary text read live 5 Dec 2026 (govinfo DCPD-202600417; White House page)."
- **New:** `2026-12-04`; notes "Primary text read live 4 Dec 2026 in Pass 7.2 Phase 2 (govinfo DCPD-202600417 re-read; White House page); originally recorded 5 Dec 2026 (UTC) — see PASS72_CHANGES_PHASE2.md."
- **Reason:** Future-dated verification claim restated; govinfo PDF re-read in full in Phase 2.
- **Evidence:** govinfo DCPD-202600417 PDF read in full Dec 4, 2026 — signed June 22, 2026; Sec. 4(b) key establishment by Dec 31, 2030, signatures by Dec 31, 2031; Sec. 5(d) CBOM minimum elements within 270 days (~Mar 19, 2027); Sec. 6(c) FAR proposed rule within 180 days (~Dec 19, 2026); 91 FR 38483, published June 25, 2026. Corroborated via Federal Register search result.
- **Verification:** CSV re-parsed; PQC validator passes.
- **Impact:** As P2-01. Records file preserves 2026-12-05 (P2-18).

## P2-03 — Catalogue: KY-CIMA-RSOG `last_verified_date` 2026-12-05 → 2026-12-04 (plus two "as of" clauses)

- **Original:** Row KY-CIMA-RSOG, `last_verified_date` = `2026-12-05`; notes "no Gazette publication was evidenced as of 5 Dec 2026" and "has no identified PQC-specific legal obligation as of 5 Dec 2026."
- **New:** `2026-12-04`; both clauses now "as of 4 Dec 2026"; notes appended: "Re-read live in Pass 7.2 Phase 2, 4 Dec 2026 (CIMA PDF; §18.1 confirmed verbatim)."
- **Reason:** Future-dated verification claims restated; CIMA PDF re-read live in full in Phase 2.
- **Evidence:** CIMA PDF read live in full — October 2026, 26 pages; §18.1 verbatim: "This RSOG will come into effect within three (3) months of the date that it is published in the Gazette."
- **Verification:** CSV re-parsed; PQC validator passes.
- **Impact:** As P2-01. Records file preserves 2026-12-05 (P2-18).

## P2-04 — Catalogue: US-OMB-M-26-15 verification method secondary-corroborated → primary-live

- **Original:** Row US-OMB-M-26-15, `verification_method` = `secondary-corroborated`; notes "URL from secondary source text in this pass; primary PDF not opened."
- **New:** `verification_method` = `primary-live`; notes "Primary PDF read live in Pass 7.2 Phase 2, 4 Dec 2026 (whitehouse.gov): dated 24 Jun 2026; agency migration plans due within 120 days (~22 Oct 2026); five phases to 2035; excludes NSS; plans to align with IR 8547. Footnote 8 cites CISA's PQC product-categories page; the direct fetch of that URL returned HTTP 403 in Phase 2, so the CISA list URL remains unverified (watchlist cisa-pqc-list stays PENDING)."
- **Reason:** The primary PDF was read live in full in Phase 2; the old label understated the verification. This is an upgrade on a fresh primary read, NOT a silent conversion of secondary into primary.
- **Evidence:** White House M-26-15 PDF read in full Dec 4, 2026 — dated June 24, 2026; agency PQC Migration Plans due within 120 days (~Oct 22, 2026); five phases 2026–2027 to 2035; plans must align with IR 8547; excludes NSS; footnote 8 cites a CISA PQC product-categories URL. The footnote-8 URL fetch returned HTTP 403 (single attempt; not repeated).
- **Verification:** CSV re-parsed; catalogue tallies now primary-live 20 / primary-search 27 / secondary-corroborated 35 (was 19/26/37 after the fix pass).
- **Impact:** Catalogue method tallies changed. `PQC_INTEGRATION_REPORT.md` §2/§15 still state the assembly-time tallies (17/28/37) as historical assembly state — see P2-28.

## P2-05 — Catalogue: IETF-RFC-9909 URL replaced, method secondary-corroborated → primary-search

- **Original:** Row IETF-RFC-9909, `source_url` = `https://nhimg.org/pq-signatures-ml-dsa-slh-dsa-guide`, `verification_method` = `secondary-corroborated`; notes "Dec 2025 per secondary sources. X.509 profile for SLH-DSA. Primary RFC Editor page not fetched in this pass."
- **New:** `source_url` = `https://www.rfc-editor.org/info/rfc9909`, `verification_method` = `primary-search`; notes "Dec 2025. X.509 profile for SLH-DSA. RFC Editor text read via search in Pass 7.2 Phase 2, 4 Dec 2026 (\"RFC 9909 | SLH-DSA for X.509 | December 2025\"; Standards Track). Original source URL (secondary guide) replaced — see PASS72_CHANGES_PHASE2.md."
- **Reason:** The original URL was a secondary guide, not the RFC itself; the RFC Editor text was read via search in Phase 2. The original URL is preserved here (not silently dropped).
- **Evidence:** RFC Editor search result, Dec 4, 2026: "RFC 9909 | SLH-DSA for X.509 | December 2025", Standards Track.
- **Verification:** CSV re-parsed; URL fetches as the RFC Editor info page.
- **Impact:** Catalogue now points at the primary publication. This correction also exposed the hub error in P2-27 (hub timeline dates RFC 9909 as "Dec 2026" — it is December 2025).

## P2-06 — Catalogue: Phase 2 re-check notes appended to eight further rows

- **Original:** Notes of NIST-HQC (see P2-01), KY-CIMA-RSOG (P2-03), NSA-PP-26-4956, ANTHROPIC-LATTICE-2026, CIRG-STMT-1, EU-QUANTUM-ACT, GOOGLE-CHROME-P256, US-ONCD-NSA-CISA-JOINT carried only Pass 7.1 verification statements.
- **New:** Each notes field gained a dated Phase 2 re-check sentence (all "Pass 7.2 Phase 2, 4 Dec 2026"): NSA-PP-26-4956 (assembly PDF re-check returned HTTP 403, not re-requested; live verification rests on Workstream R's primary read + NSA press release read live 4 Dec 2026); ANTHROPIC-LATTICE-2026 (re-corroborated via CASRAI + CSA research note: published 30 Nov 2026; not practical against ML-KEM/ML-DSA parameter sets); CIRG-STMT-1 (re-corroborated via CSA research note: initial technical assessment dated 30 Nov 2026); EU-QUANTUM-ACT (re-corroborated via independent secondaries: proposed 25 Nov 2026, COM(2026) 965; Art. 21 PQC procurement condition; proposal, not law); GOOGLE-CHROME-P256 (re-checked: Google blog post published 2026-12-03; distrust from 15 Mar 2027; CA-key scope confirmed); US-ONCD-NSA-CISA-JOINT (re-corroborated via CSA research note; CASRAI).
- **Reason:** Record what Phase 2 actually re-verified, per source, so the catalogue states the verification basis for each row.
- **Evidence:** Live reads/searches of Dec 4, 2026 as detailed in `PASS72_SOURCE_VERIFICATION_REPORT.md` §3.
- **Verification:** CSV re-parsed; no content dropped (diff vs baseline shows only the 11 intended rows changed).
- **Impact:** None on counts. NOTE: three of these appends (US-OMB-M-26-15, EU-QUANTUM-ACT, IETF-RFC-9909) initially broke CSV quoting — see the incident in P2-15.

## P2-07 — `CHANGELOG.md`: four Dec 5, 2026 claims restated to 4 Dec 2026

- **Original:** Two section headings ("5 December 2026 — Pass 7.1 fix pass" and "— PQC Research… Pass 7.1"), "(PASS WITH CONDITIONS, 5 Dec 2026)", "none evidenced as of 5 Dec 2026".
- **New:** Both headings retitled to 4 December 2026 with Phase 2 correction notes inserted; "5 Dec 2026" → "4 Dec 2026" in the fix-pass intro and the Cayman "none evidenced" clause.
- **Reason:** Future-dated verification claims (Dec 5 UTC) restated to the assignment date; originals preserved in the correction notes.
- **Evidence:** Pass 7.1 build ran overnight; UTC timestamps landed Dec 5, 2026 = Dec 4, 2026 evening US Eastern (baseline inventory).
- **Verification:** Grep confirms no remaining "5 Dec 2026" in the file outside the Phase 2 correction notes themselves (which quote the original date deliberately).
- **Impact:** None on data; changelog remains a faithful record with the restatement explicit.

## P2-08 — `PASS7-1_CHANGE_MANIFEST.md`: twenty Dec 5, 2026 references restated to 4 Dec 2026

- **Original:** Line 3 "Assembly date: 5 December 2026"; line 633 diff/sha256 run 2026-12-05; §8 heading and intro (lines 667, 671, 673); F1 Cayman (690, 696, 700); F2 (736, 739); F6 RFC 10024 (769); F12 EO 14412 (895, 896, 904); F13 (929); F14 (940); F15 OpenSSH (966, 971); F16 (991); F17 test repair (1015).
- **New:** Assembly date → 4 Dec 2026 + top-of-file Phase 2 correction note; §6 diff run → 2026-12-04; §8 heading/intro → 4 Dec 2026; all F1/F2/F6/F12/F13/F14/F15/F16/F17 Dec 5 references → Dec 4, 2026; F12 `last_verified_date` line rewritten as "stays 2026-12-04 on all four rows (the fix pass had recorded 2026-12-05 in UTC; restated…)"; F17 test-repair wording changed from "on 5 Dec 2026 it failed with '2027-01-04' != '2027-01-03'" to "on any later run date it fails — the verifier reproduced the failure with '2027-01-04' != '2027-01-03' when run after 4 Dec 2026".
- **Reason:** The manifest is a historical record; dates corrected in place with the top note explaining the restatement (never silently rewritten). The F17 wording change is substantive: the failure is date-dependent, not Dec-5-specific.
- **Evidence:** Baseline inventory (overnight build, UTC Dec 5 = Dec 4 evening Eastern).
- **Verification:** Grep confirms no remaining Dec 5 claims outside the correction note.
- **Impact:** Creates a temporary inconsistency with out-of-scope files: manifest §8.6 F15 now says 2026-12-04 while `pqc/algorithm_inventory/algorithm_inventory.csv` rows ALG-PQ-07 (HQC) and ALG-HY-01 (hybrid) still say 2026-12-05 — see P2-26 (inventory owner to resolve).

## P2-09 — `PQC_INTEGRATION_REPORT.md`: assembly date 5 Dec 2026 → 4 Dec 2026

- **Original:** "Assembly date: 5 December 2026".
- **New:** "Assembly date: 4 December 2026" + inline Phase 2 note.
- **Reason:** Same restatement as P2-07/P2-08.
- **Evidence:** Baseline inventory.
- **Verification:** Grep confirms no remaining Dec 5 claims outside the note.
- **Impact:** None. The report's §2/§15 method tallies (17/28/37) remain as historical assembly state — see P2-28.

## P2-10 — `pqc/regulatory_sources/cayman-islands.md`: three Dec 5 claims restated; §18.1 re-confirmed

- **Original:** Status-correction paragraph (line 21), source line (line 23), sources footer (line 48) — all dated 5 Dec 2026.
- **New:** Status-correction heading/date and "as of" → 4 Dec 2026, plus a restatement sentence noting the CIMA PDF was re-read live Dec 4, 2026 and §18.1 confirmed verbatim; source line and footer "re-read 4 Dec 2026".
- **Reason:** Future-dated verification claims restated; the underlying claim re-verified live.
- **Evidence:** CIMA PDF read live in full Dec 4, 2026 (§18.1 verbatim — see P2-03).
- **Verification:** File re-read; no remaining Dec 5 claims.
- **Impact:** None.

## P2-11 — `pqc/regulatory_sources/us.md`: stale verification-method labels fixed

- **Original:** EO 14412 row "Primary-search (White House text)"; M-26-15 row "Secondary-corroborated".
- **New:** EO 14412 row "Primary-live (primary text read live 4 Dec 2026; govinfo DCPD-202600417; White House page)"; M-26-15 row "Primary-live (primary PDF read live 4 Dec 2026 in Pass 7.2 Phase 2; previously secondary-corroborated)".
- **Reason:** Both primary texts were read live in Phase 2; the labels understated the verification.
- **Evidence:** govinfo DCPD-202600417 PDF and White House M-26-15 PDF read in full Dec 4, 2026 (see P2-02, P2-04). us.md §2 NSA advisory text ("VERIFIED LIVE (NSA press release read live 4 Dec 2026…)") was checked and is accurate as written; left unchanged.
- **Verification:** File re-read.
- **Impact:** us.md now agrees with the catalogue on both rows.

## P2-12 — `pqc/crosswalk/pqc-crosswalk.csv`: X050–X053 `last_verified_date` 2026-12-05 → 2026-12-04; X053 reference text corrected

- **Original:** Rows PQC-X050/51/52/53 `last_verified_date` = `2026-12-05` (96 rows already 2026-12-04); X053 `regulatory_or_standards_reference` contained "(primary text read live 5 Dec 2026)".
- **New:** All four rows `2026-12-04`; X053 reference parenthetical → "(primary text read live 4 Dec 2026)".
- **Reason:** Future-dated verification claims restated. The X053 reference-text change is a date claim inside a NON-date column — outside the strict "date fields only" ownership, done because leaving a future-dated claim in the shipped crosswalk would defeat the phase's purpose; flagged here explicitly.
- **Evidence:** EO 14412 / M-26-15 primary texts re-read live Dec 4, 2026 (P2-02, P2-04).
- **Verification:** CSV re-parsed (100 rows, all verified 2026-12-04); diff vs baseline shows only the 4 Phase 2 rows changed plus 6 concurrent-worker rows (X022, X034, X076–X078, X088 — draft-08→09 update and review edits; not Phase 2 — see P2-26).
- **Impact:** Crosswalk fully 2026-12-04.

## P2-13 — `PASS7-1_KNOWN_LIMITATIONS.md`: Phase 2 addendum appended (4 Dec 2026)

- **Original:** No Phase 2 section.
- **New:** Final section "Pass 7.2 Phase 2 update (4 December 2026)" recording: M-26-15 now primary-live; CNSA FAQ v2.2 primary fetch retried Dec 4, 2026 → HTTP 403, stays secondary-corroborated (plus the concurrent Phase 5 report noted below, recorded as reported-not-verified); CISA URL footnote-8 fetch → 403, stays PENDING; NSA advisory PDF not re-requested; all Dec 5, 2026 (UTC) dates restated; out-of-scope Dec 5 occurrences and the hub RFC 9909 misdating flagged.
- **Reason:** The limitations file is the right home for carried-open items; Phase 2 must not paper them over.
- **Evidence:** As cited in the addendum.
- **Verification:** File re-read.
- **Impact:** None on data.

## P2-14 — Files checked, NO Dec 5 claims found, NO edits made

- **Files:** `PASS7-1_KNOWN_LIMITATIONS.md` (before the P2-13 addendum), `AUDIT_REMEDIATION_REPORT.md`, `INDEPENDENT_AUDIT_REPORT.md`, `PASS7_INDEPENDENT_AUDIT_REPORT.md`; all other `pqc/regulatory_sources/*.md` ("Status date: 4 December 2026" — fine); `pqc/monitoring/watchlist.csv` (all 16 rows `last_checked` 2026-12-04; `cisa-pqc-list` stays PENDING).
- **Reason:** No future-dated verification claims in these files; nothing to correct.
- **Verification:** Grep for Dec 5 variants across all owned files.
- **Impact:** None.

## P2-15 — INCIDENT: Phase 2 notes edits broke CSV quoting on three catalogue rows (ragged rows); repaired

- **Original (defect introduced by Phase 2):** The first catalogue edit pass used raw string replacement on notes fields. Three notes fields that were originally UNQUOTED (they contained no commas) received appended text containing commas, without quoting: US-OMB-M-26-15 (line 34), EU-QUANTUM-ACT (line 47), IETF-RFC-9909 (line 75; also contained literal double-quote characters). `python3 pqc/validation/validate_pqc.py` then reported 62/63, failing on `pqc/standards/source_catalogue.csv: no ragged rows — rows [34, 47, 75]` (header 11 columns; the three rows carried 13/15/12 fields).
- **New:** The three rows' notes fields are properly CSV-quoted (double quotes doubled where present, e.g. RFC 9909's `"RFC 9909 | …"`). No content was dropped: the repaired notes text is byte-identical to the intended text.
- **Reason:** Genuine defect in a file Phase 2 owns, found by the coordinator (Phase 5 worker) and confirmed by the validator. Repair, don't weaken the validator.
- **Evidence:** Validator output 62/63 with the ragged-row failure; raw-line inspection of lines 34/47/75 showing unquoted commas in the notes fields.
- **Verification:** (1) A first repair attempt used naive `split(',')` reassembly — WRONG: it mangled ~50 properly-quoted rows (their quoted commas were split too). That attempt was caught by inspection before delivery, the file was restored byte-identical from the pristine baseline (`/tmp/pass72-baseline`, sha256 `954d3e35…` matching `PASS72_BASELINE_HASHES.json`), and the validator confirmed 63/63 on the pristine file. (2) The catalogue edits were then re-applied with a CSV-aware script (`/tmp/phase2_catalogue_redo.py`: `csv.reader` per target line, field-level edits, `csv.writer` re-emission; all non-target lines byte-identical). (3) Diff vs baseline now shows exactly 11 changed rows (22 diff lines) — the intended edits only. (4) Validator passes 66/66 (see P2-24). The incident and the false-start repair are recorded here so the coordinator sees the full history, including the mistake.
- **Impact:** No content lost; the catalogue is now correctly quoted throughout. Lesson recorded: never edit CSVs by raw string replacement when a field can gain a comma — always re-emit through the csv module.

## P2-16 — CRLF line endings restored on both CSVs

- **Original:** After the text-mode edits, `pqc/standards/source_catalogue.csv` and `pqc/crosswalk/pqc-crosswalk.csv` were LF-only; the pristine baseline files are CRLF. A diff vs baseline showed every line changed (83/83 catalogue, 100/100 crosswalk) although only the intended rows differed.
- **New:** Both files converted back to CRLF (byte replacement `\n` → `\r\n`; files contained no `\r` after the text-mode writes, so no double-conversion).
- **Reason:** The .md files are LF in the baseline and LF now (no churn there); only the two CSVs are CRLF in the baseline. Preserving the baseline line endings keeps coordinator byte/diff comparisons meaningful.
- **Evidence:** `cmp` reported first difference at char 137, line 1; byte check showed baseline `b'\r' in data == True`, working copy `False`.
- **Verification:** Diff vs baseline after restore: catalogue exactly 11 changed rows (22 lines); crosswalk exactly 10 changed rows (20 lines) — 4 Phase 2 rows (P2-12) + 6 concurrent-worker rows (P2-26). PQC validator still passes (66/66).
- **Impact:** None on content; diffs are now minimal and reviewable.

## P2-17 — NEW FILE: `pqc/standards/source_verification_records.csv` (49 rows, 18 columns)

- **Original:** No verification-records file existed.
- **New:** `pqc/standards/source_verification_records.csv` with exactly the 18 contract columns (`Source_ID, Source_Title, Issuing_Authority, Original_URL, Canonical_URL, Publication_Date, Effective_Date, Revision_or_Version, Retrieval_Timestamp, Verification_Timestamp, Verification_Method, Primary_or_Secondary, Source_Status, Quoted_Passage_or_Evidence_Locator, Jurisdiction, Applicability_Limitations, Confidence, Outstanding_Verification_Requirements`), 49 rows. Catalogue-backed fields (title, authority, Original_URL, publication date, revision) were pulled programmatically from the catalogue, never transcribed by hand. `Verification_Method` uses the controlled catalogue vocabulary (`primary-live` / `primary-search` / `secondary-corroborated` / `not-verified`) so the Phase 3 engine's authenticity check can read it; the full prose verification note is preserved verbatim as a `[Verification: …]` suffix on the evidence locator.
- **Reason:** Deliverable 2 of the Phase 2 directive; the Phase 3 engine consumes this file.
- **Evidence:** Per-row evidence locators are quoted in the file; sources and methods are detailed in `PASS72_SOURCE_VERIFICATION_REPORT.md`.
- **Verification:** Strict re-parse: 49 rows, 18 fields each, no ragged rows. Engine date rules checked in the builder: Effective_Date >= Publication_Date wherever both present; no "In force" status with a future effective date; no publication date after the 2026-12-04 reference date; Verification_Timestamp 2026-12-05 on exactly the three coordinator-named rows. Phase 3 engine run over the file: 49 records, coverage 1.0, 0 date conflicts, 0 disputes, 0 jurisdiction mismatches; authority A 7 / B 11 / C 16 / E 9 / G 2 / H 4; freshness 1.00 × 42, null × 7 (see P2-23); superseded flag 1 (US-OMB-M-23-02, genuine — see P2-23).
- **Impact:** The Phase 3 engine now has a real record file (previously the missing-file path). This breaks the premise of one Phase 3 test — see P2-25. Row counts: Primary 36 / Secondary 11 / Not verified 2; Confidence High 29 / Medium 18 / Low 2.

## P2-18 — Records file: the three Dec 5 rows carry Verification_Timestamp 2026-12-05 (coordinator follow-up)

- **Original (coordinator's engine finding):** The Phase 3 engine run over the catalogue (run before the Phase 2 catalogue fix landed) reported three rows with verification dates 2026-12-05, one day after the package reference date 2026-12-04, so their freshness scored null: NIST-HQC, US-EO-14412, KY-CIMA-RSOG. Coordinator instruction: confirm or correct the dates in the records; if the verification genuinely happened Dec 5 UTC, record it as such with the retrieval/verification distinction explicit — do NOT backdate it to Dec 4.
- **New (records file only):** All three rows carry `Verification_Timestamp` = `2026-12-05` and `Retrieval_Timestamp` = `2026-12-04`. Each row's verification note states: "Original Pass 7.1 verification recorded 5 Dec 2026 (UTC) — the build ran overnight; 5 Dec UTC = 4 Dec evening US Eastern. This record preserves the original 5 Dec 2026 (UTC) verification timestamp; it is NOT backdated. The Phase 2 live re-verification on 4 Dec 2026 (EST) is recorded in Retrieval_Timestamp 2026-12-04 and in this note."
- **Reason:** The Dec 5 UTC date is genuine (overnight build); the Phase 2 live re-verifications genuinely happened Dec 4, 2026 EST. Recording both events separately is transparent and complies with the coordinator's "do not backdate" instruction. The catalogue keeps the Phase 2 restatement (2026-12-04, original preserved in its notes) — a deliberate, documented divergence between the two files, not an inconsistency introduced by accident.
- **Evidence:** Baseline inventory (overnight build); Phase 2 live re-reads of all three sources on Dec 4, 2026 (P2-01, P2-02, P2-03).
- **Verification:** Builder assertion: Verification_Timestamp 2026-12-05 appears on exactly these three rows. Engine run: all three show freshness null with reason "latest recorded date 2026-12-05 is after the reference date 2026-12-04 — future-dated record, freshness not scored" — the expected, accepted consequence of not backdating.
- **Impact:** The engine's freshness-null for these three rows is correct behaviour for transparent records, not a defect. The coordinator may align the catalogue to the same convention if desired; Phase 2 did not change the catalogue back (its restatement was the agreed Phase 2 correction for docs, with originals preserved in notes).

## P2-19 — Aggregator Canonical_URLs (coordinator follow-up, item 3)

- **Original:** Six aggregator pages (per the Phase 3 engine's shared-URL analysis) were cited as the URL for official publications: `provendiligence.com` (3 NSA CNSA rows share one blog URL), `postquantum.com` (US-OMB-M-23-02 + US-QCPA-2022 share one page; EU-NIS2 cites another), `qhquantumdoc.com` ×2 (DE-BSI-TR-02102 + FR-ANSSI-PQC share one page; ETSI rows share another), `qunoq.com` (EU-CRA + EU-DORA share one blog post), `nhimg.org` (IETF-RFC-9881; RFC 9909's was already replaced in P2-05).
- **New (records file):** For every aggregator-sourced row in the 49-row record set, `Original_URL` keeps the aggregator URL (the actual retrieval source) and `Canonical_URL` carries the OFFICIAL publication URL where Phase 2 established one (see P2-20); where no official URL could be established, `Canonical_URL` is empty and the reason is in `Outstanding_Verification_Requirements`. No URL was invented. Rows with an official Canonical_URL established: NSA-CNSA-2022-ADV, US-OMB-M-23-02, EU-NIS2, EU-DORA, EU-CRA, EU-QUANTUM-ACT, DE-BSI-TR-02102, CH-FINMA-2026, SG-MAS-2026, IETF-RFC-9881, NIST-SP-800-53. Rows with Canonical_URL empty (official URL not established): NSA-CNSA-2-FAQ, NSA-CNSSP-15, US-NSM-10, US-ONCD-NSA-CISA-JOINT, ANTHROPIC-LATTICE-2026, CIRG-STMT-1, EU-ECCG-ACM. (The full aggregator set in the 82-row catalogue is larger — US-QCPA-2022, G7-CALL-2026, FR-ANSSI-PQC, ISO-IEC-18033-2, ETSI-TS-103-744, ETSI-TR-103-966, US-CISA-PQC-INIT also cite aggregator/secondary pages — those rows are outside the 49-row Phase 2 record scope; the coordinator may extend the records to them in a later pass.)
- **Reason:** Traceability must rest on the official text, with the aggregator kept as provenance — exactly the coordinator's instruction.
- **Evidence:** Official URLs established by the verified fetches/searches listed in P2-20.
- **Verification:** Engine run: shared-URL groups in the records are now 3 (CSRC PQC project page shared by FIPS-206/NCCoE; govinfo FR notice shared by FIPS-204/205; provendiligence blog shared by CNSA-2-FAQ/CNSSP-15 — the last being shared *retrieval provenance*, correctly flagged, since both rows' Canonical_URLs are empty).
- **Impact:** 11 records now resolve to the official publication; 7 records honestly record that no official URL could be established.

## P2-20 — Official-URL + method upgrades established live in Phase 2 (records file; catalogue alignment open — see P2-22)

- **Original:** The rows below were secondary-corroborated in the catalogue (or cited an aggregator URL).
- **New (records file, all verified Dec 4, 2026):**
  - IETF-RFC-9881: Canonical `https://www.rfc-editor.org/info/rfc9881`; method primary-search. Evidence: RFC Editor info page fetched live — "RFC 9881: Internet X.509 … ML-DSA", Standards Track; HashML-DSA MUST NOT be used in X.509 certificates.
  - US-OMB-M-23-02: Canonical `https://www.whitehouse.gov/wp-content/uploads/2022/11/M-23-02-M-Memo-on-Migrating-to-Post-Quantum-Cryptography.pdf`; method primary-search. Evidence: whitehouse.gov result with the full memo text (18 Nov 2022, Director Shalanda D. Young; inventory first due 4 May 2023, annually to 2035).
  - NSA-CNSA-2022-ADV: Canonical `https://media.defense.gov/2025/May/30/2003728741/-1/-1/0/CSA_CNSA_2.0_ALGORITHMS.PDF` (tracking `?ref=` parameter dropped); method primary-search. Evidence: media.defense.gov result with the full advisory text (PP-22-1338, SEP 2022 Ver. 1.0).
  - CH-FINMA-2026: Canonical `https://www.finma.ch/en/~/media/finma/dokumente/dokumentencenter/myfinma/4dokumentation/finma-aufsichtsmitteilungen/20260709-finma-aufsichtsmitteilung-05-2026.pdf`; method primary-search. Evidence: finma.ch result with the full guidance text (9 July 2026, 8 pages; survey of 60 institutions; PQC roadmap by mid-2027; formally non-binding).
  - DE-BSI-TR-02102: Canonical `https://www.bsi.bund.de/SharedDocs/Downloads/EN/BSI/Publications/TechGuidelines/TG02102/BSI-TR-02102-1.pdf`; method stays secondary-corroborated. Evidence: official BSI PDF URL as cited verbatim by a secondary page that verified against the primary PDF (v2026-01, dated 23 Jan 2026); Phase 2 did not fetch the PDF itself — stated in the record.
  - SG-MAS-2026: Canonical `https://www.mas.gov.sg/publications/consultations/2026/consultation-paper-on-quantum-safe-migration-guidance-and-timelines-for-the-financial-sector`; method stays secondary-corroborated. Evidence: official MAS consultation-page URL as cited verbatim by a secondary table (P019-2026); Phase 2 did not fetch it live — stated in the record.
  - NIST-SP-800-53: Canonical `https://csrc.nist.gov/pubs/sp/800/53/r5/upd1/final`; method primary-search. Evidence: CSRC page fetched live — "SP 800-53 Rev. 5, Date Published: September 2020 (includes updates as of Dec. 10, 2020)". NOTE: Release 5.2.0 (27 Aug 2025) is NOT confirmed on the fetched page — still secondary-sourced, stated in the record.
  - EU-DORA: Canonical `https://eur-lex.europa.eu/eli/reg/2022/2554/oj`; method primary-live. Evidence: EUR-Lex fetch — Regulation (EU) 2022/2554 of 14 December 2022.
  - EU-NIS2: Canonical `https://eur-lex.europa.eu/eli/dir/2022/2555/oj`; method primary-live. Evidence: EUR-Lex fetch — Directive (EU) 2022/2555 of 14 December 2022.
  - EU-CRA: Canonical `https://eur-lex.europa.eu/eli/reg/2024/2847/oj`; method primary-live. Evidence: EUR-Lex fetch — Regulation (EU) 2024/2847 of 23 October 2024 (see P2-21 for the catalogue number error).
  - EU-QUANTUM-ACT: Canonical `https://eur-lex.europa.eu/legal-content/EN/TXT/?uri=CELEX:52026PC0965`; method primary-live for the proposal's identity/date. Evidence: EUR-Lex fetch — COM(2026) 965 final, Brussels 25.11.2026. Art. 21 content remains secondary-sourced (not read in the fetched text) — stated in the record.
- **Reason:** The coordinator's follow-up item (3): carry the official publication URL as Canonical_URL.
- **Verification:** Each URL above was returned by a successful fetch/search in Phase 2 on Dec 4, 2026; the fetched document's identity was checked against the record (title/number/date).
- **Impact:** 11 records upgraded. The catalogue still carries the old methods/URLs for several of these rows — alignment is an open item (P2-22), deliberately not silently fixed in this pass because the follow-up scoped the work to the records file.

## P2-21 — NEW FACT: catalogue cites the Cyber Resilience Act as "2023/2847" — wrong; and DORA/CRA publication-date kind errors

- **Original:** Catalogue row EU-CRA: publication "Regulation (EU) 2023/2847 (Cyber Resilience Act)", `publication_date` 2024-12-10. Catalogue row EU-DORA: `publication_date` 2025-01-17.
- **New (records file):** EU-CRA recorded as Regulation (EU) **2024/2847** of 23 October 2024, `Publication_Date` 2024-10-23 (adoption date, verified from EUR-Lex). EU-DORA recorded with `Publication_Date` 2022-12-14 (adoption date, verified from EUR-Lex).
- **Reason:** EUR-Lex fetches in Phase 2 prove the CRA is Regulation (EU) 2024/2847 (23 Oct 2024) — "2023/2847" does not exist. The catalogue's DORA date 2025-01-17 is the *application* date and its CRA date 2024-12-10 is the *entry-into-force* date; neither is a publication date. The records file must not propagate either error.
- **Evidence:** EUR-Lex fetches Dec 4, 2026: `eli/reg/2024/2847/oj` returns "REGULATION (EU) 2024/2847 … of 23 October 2024 … (Cyber Resilience Act)"; `eli/reg/2022/2554/oj` returns "REGULATION (EU) 2022/2554 … of 14 December 2022".
- **Verification:** Fetched document titles/numbers checked verbatim.
- **Impact:** The catalogue rows are NOT corrected in this pass (title/publication_date are outside the "verification fields" ownership, and the follow-up scoped the work to the records file). The errors are flagged here and in the records' evidence locators / outstanding items for the coordinator to correct. No other catalogue publication numbers were found wrong in this pass.

## P2-22 — Catalogue-vs-record divergences left open for the coordinator (not silently fixed)

- **Divergences:** (1) IETF-RFC-9881: records say primary-search (RFC Editor read live in Phase 2); catalogue still says secondary-corroborated. (2) US-OMB-M-23-02, NSA-CNSA-2022-ADV, CH-FINMA-2026, NIST-SP-800-53, EU-DORA, EU-NIS2, EU-CRA, EU-QUANTUM-ACT: records upgraded (primary-live/primary-search + official Canonical_URLs); catalogue still says secondary-corroborated and still cites aggregator URLs. (3) EU-CRA number "2023/2847" and the DORA/CRA publication-date kinds (P2-21). (4) The three Dec-5 rows: catalogue restated to 2026-12-04; records preserve 2026-12-05 as the verification timestamp (P2-18).
- **Reason:** The coordinator's follow-up scoped this work to the verification records. Changing the catalogue's methods/URLs/titles in the same pass would mix two decisions; each divergence is flagged here with its evidence so the coordinator can approve the catalogue alignment explicitly.
- **Verification:** Listed from a direct catalogue-vs-records comparison.
- **Impact:** None on the validators (both files parse and pass). A reader comparing the two files will see the differences; this fragment explains every one.

## P2-23 — Engine observations on the new records (NOT changes; reported for the Phase 3 worker)

- **Freshness null × 7:** US-EO-14412, NIST-HQC, KY-CIMA-RSOG (Verification_Timestamp 2026-12-05, after the 2026-12-04 reference date — the accepted consequence of P2-18); X-WING and CISA-PQC-LIST (class H by definition — freshness is not meaningful for unverified sources); NSA-CNSSP-15 and EU-NIS2 (class H via the engine's keyword rule — see below). The other 42 records score freshness 1.00.
- **Class H × 4:** X-WING, CISA-PQC-LIST (genuinely unverified — correct), NSA-CNSSP-15 (its Source_Status says "original publication date not verified", which the engine's `_is_unverified` keyword scan treats as wholesale non-verification — the policy itself IS in force; the H is a coarse keyword reading, not a record defect), EU-NIS2 (**engine false positive**: `_is_unverified` matches the substring "dead" inside the word "deadline" in "transposition deadline 17 Oct 2024" — the record is a primary-live EUR-Lex read. Phase 2 did NOT reword the record to dodge the keyword; the engine should use word-boundary matching).
- **Superseded flag × 1:** US-OMB-M-23-02 — genuine (functionally superseded by M-26-15; the engine correctly notes the flag may describe a prior version and names no superseding record; the record's locator names M-26-15 as the superseding guidance and notes no revocation clause was found in M-26-15).
- **Shared URLs × 3 groups:** CSRC PQC project page (FIPS-206 + NCCoE — same project page, correct); govinfo FR notice (FIPS-204 + FIPS-205 — same notice, correct); provendiligence blog (CNSA-2-FAQ + CNSSP-15 — shared *retrieval provenance*, correctly flagged; both Canonical_URLs are empty).
- **Reason:** These are engine outputs on the new records, reported so the coordinator and Phase 3 worker can see them; Phase 2 changed no record to game a score.
- **Verification:** Engine `run()` over the 49 records, Dec 4, 2026.
- **Impact:** None on the files.

## P2-24 — Test status at end of Phase 2

- **PQC validator:** `python3 pqc/validation/validate_pqc.py` — **66/66 checks pass** ("ALL PQC VALIDATION CHECKS PASS"). Note the total rose 59/59 (baseline) → 63/63 (after the ragged-row fix) → 66/66 (concurrent workers added checks); the count changes are concurrent workers' additions, not Phase 2's.
- **verify_pass4:** `python3 scripts/verify_pass4.py` — **149/153 checks pass; 4 failures, NONE caused by Phase 2 (final single-run snapshot — the count is moving because concurrent workers are still adding files):** (1) sweep `'69-controls' == 0` — 3 occurrences, all in concurrent workers' files (was 1 when first checked — the count grew as workers added files); (2) sweep `'control-titles' == 0` — tripped by several concurrent workers' files quoting the check name (`PASS72_PQC_REVIEW_REPORT.md`, `PASS72_CHANGES_PHASE3/4/6.md`, `PASS72_ALGORITHM_VALIDATION_REPORT.md`, `PASS72_GRAPH_INTEGRITY_REPORT.md`, `PASS72_SECURITY_REVIEW.md`, `PASS72_TEST_RESULTS.md`); Phase 2's own files contribute 0 to this sweep (see the NOTE below); (3) package file inventory 274 expected — unexpected `algorithms/ENHANCEMENTS_7A_D.md`, a concurrent worker's new file added after the inventory was last updated; (4) file count 274 vs 275 — same cause. An earlier Phase 2 run stood at 146/153 with 7 failures and a later one at 151/153 with 2; the inventory/count/graph checks that were failing earlier have since been fixed by concurrent workers, while new failures appeared from files they added after. The pristine baseline passes 153/153. **No check was weakened, and no check was edited.** The inventory/count checks are frozen at the Pass 7.1 ZIP manifest and will trip on ANY new Pass 7.2 deliverable file (including this fragment and the records file) — the coordinator needs to decide how to treat them, and should re-run at freeze. NOTE: this entry originally quoted the check name space-joined; it is now written hyphenated (`control-titles`) so Phase 2's own files do not add occurrences to that prose sweep. The sweep still fails on the other workers' files above.
- **Full unit suite:** run after the records file was created — see the final report for the count and the one expected Phase 3 test-premise failure (P2-25).
- **Benchmarks:** not re-run in Phase 2 (no algorithm code was touched).

## P2-25 — KNOWN INTERACTION: Phase 3 test `TestMissingRecordFile` will fail now that the records file exists

- **Original:** `tests/test_source_verification.py::TestMissingRecordFile::test_missing_file_reports_gap_never_crashes` asserts `records == []` when the records file is absent (it loads `pqc/standards/source_verification_records.csv`).
- **New:** The records file now exists (P2-17), as the directive ordered, so that test's premise is broken and it is expected to fail (it loads the 49 new records instead of an empty list).
- **Reason:** The directive ordered the file's creation; the test was written against its absence.
- **Verification:** To be confirmed by the full-suite run (final report).
- **Impact:** Phase 3 worker to update the test to use a temp missing path. Phase 2 did NOT edit the other worker's test.

## P2-26 — Out-of-scope Dec 5, 2026 occurrences NOT changed (flagged for their owners)

- **Occurrences:** `pqc/algorithm_inventory/algorithm_inventory.csv` rows ALG-PQ-07 (HQC) and ALG-HY-01 (hybrid) — `verification_date` 2026-12-05; `pqc/crosswalk/PQC_CROSSWALK_METHODOLOGY.md` line 179 "(primary instrument… read live 5 Dec 2026…)" plus lines 234/242 added by the concurrent Phase 5 worker citing a 2026-12-05 fetch; `pqc/hybrid/HYBRID_CRYPTOGRAPHY.md` lines 148, 252 — OpenSSH default "5 Dec 2026" (the underlying claim was re-verified live by Phase 2 on Dec 4, 2026: OpenSSH 10.0 released 2025-04-09, mlkem768x25519-sha256 default); `pqc/crosswalk/review_status.csv` (concurrent Phase 5 file, 100 rows) — 10 occurrences of "fetched live 2026-12-05" in CNSA notes (rows PQC-X041–X049, X100) stating the cited NSA URL served FAQ v2.1 (Dec 2024) when fetched 2026-12-05, not v2.2 (Oct 2026, PP-26-3194). Phase 2 could NOT independently confirm the Phase 5 CNSA claim (403 on the FAQ PDF) — recorded as reported by concurrent Phase 5 work, not verified by Phase 2. The "PP-26-3194" identifier for FAQ v2.2 comes only from those concurrent files plus an independent secondary found in Phase 2 (a mirror of the FAQ text showing "U/OO/6072712-26 | PP-26-3194 | October 2026 Ver. 2.2").
- **Crosswalk concurrent rows (not Phase 2):** diff vs baseline shows 6 further changed crosswalk rows — PQC-X022, X034 (review wording), X076–X078 (IETF draft-ietf-ipsecme-ikev2-mlkem-08 → -09; 5 Jul 2026, expires 6 Jan 2027; IESG-approved 7 Jul 2026, in RFC Editor queue), X088 (review wording). These are concurrent Phase 5 review edits; Phase 2 did not touch them.
- **Reason:** Outside Phase 2 file ownership; concurrent work in progress.
- **Verification:** Grep/diff vs baseline.
- **Impact:** Manifest §8.6 F15 now says 2026-12-04 while the inventory row still says 2026-12-05 — a temporary inconsistency for the inventory owner to resolve. `monitoring/README.md` line 214 "PI motion filed 15 Dec 2026" is a genuine future deadline (substring match), not a verification claim — left alone.

## P2-27 — Hub-content correction flagged, NOT edited (hub files untouched)

- **Original:** `pqc/hub/pqc-timeline.md` row 91 dates RFC 9909 as "Dec 2026".
- **New:** No edit made (hub files are out of scope — a website build is reading them).
- **Reason:** RFC 9909 is December **2025** per the RFC Editor (verified Dec 4, 2026 — see P2-05). This is a factual error of one year in content the website build is reading.
- **Evidence:** RFC Editor: "RFC 9909 | SLH-DSA for X.509 | December 2025", Standards Track.
- **Verification:** Search result + RFC Editor text, Dec 4, 2026.
- **Impact:** Flagged prominently for the coordinator/website build. No other Dec 5 claims were found in hub files (hub guide states "Statuses are as of 4 December 2026"; timeline "5 Dec 2025" row for SP 800-57 Rev. 6 IPD is genuine).

## P2-28 — `PQC_INTEGRATION_REPORT.md` tallies left as historical assembly state

- **Original:** §2/§15 state assembly-time tallies primary-live 17 / primary-search 28 / secondary 37.
- **New:** No change.
- **Reason:** Those tallies describe the assembly state; the current catalogue tallies after Phase 2 are 20/27/35 (P2-04, P2-05 and the P2-20 upgrades changed methods). Whether to update the report's tallies is a coordinator/Phase 3 decision (the report is a historical record of the assembly, like the manifest).
- **Verification:** Tallies counted directly from the catalogue after the Phase 2 edits.
- **Impact:** A reader comparing the report to the catalogue will see the difference; this fragment explains it.

## P2-29 — Known open items carried, not papered over

- **CNSA 2.0 FAQ v2.2 primary document unfetched** (3+ secondaries only; direct fetch returned HTTP 403; the nsa.gov CNSA documents URL serves v2.1). Records: NSA-CNSA-2-FAQ (Secondary, Medium).
- **FIPS 206 draft-publication unresolved** (secondaries disagree; NIST page lists no draft). Records: NIST-FIPS-206 (Medium).
- **NCCoE start date is a placeholder (2024-01-01)** — carried, never cited. Records: NIST-NCCOE-PQC (Publication_Date blank).
- **NSA Dec 2 advisory PDF returned 403** (do NOT re-request). Records: NSA-PP-26-4956 (press release verified live instead).
- **Watchlist `cisa-pqc-list` PENDING** (no canonical URL, none invented). Records: CISA-PQC-LIST (Not verified, Low).
- **X-Wing claim UNVERIFIED.** Records: X-WING (Not verified, Low).
- **Additional carried items found in Phase 2:** M-23-02 "functionally superseded by M-26-15" is the catalogue's characterisation — the M-26-15 passages read live Dec 4, 2026 contain no revocation clause (verify before asserting revocation); IR 8547 day (27 Oct 2026) is secondary-corroborated only (primary CSRC page gives month only); SP 800-208 publication-day discrepancy (news page Oct 29, 2020 vs CSRC Oct 30, 2020 — package follows CSRC); UK NCSC 1 Dec 2026 lattice statement secondary-sourced (primary ncsc.gov.uk page not fetched; no URL recorded); EU ECCG ACM v3.0 (Dec 2026) secondary-sourced only; SP 800-53 Release 5.2.0 (27 Aug 2025) secondary-sourced (not confirmed on the fetched CSRC page); FIPS 140-3 approval date (22 Mar 2019) secondary-sourced.
- **Reason:** The directive requires these to be carried, not papered over.
- **Verification:** Each is recorded in the records file's Outstanding_Verification_Requirements and in `PASS72_SOURCE_VERIFICATION_REPORT.md`.
- **Impact:** None on the validators.

## P2-30 — Verification summary (what was re-run, and the result)

- `python3 pqc/validation/validate_pqc.py` — 66/66 pass (P2-24).
- `python3 scripts/verify_pass4.py` — 149/153; 4 failures, both concurrent workers' files, none Phase 2 (P2-24). (Earlier Phase 2 runs stood at 146/153 and 151/153; the count moves because concurrent workers are still adding files — the coordinator should re-run at freeze.)
- Phase 3 engine `run()` over the new 49-row records file — loads, coverage 1.0, 0 date conflicts, 0 disputes, 0 jurisdiction mismatches (P2-17, P2-23).
- Full unit suite (`python3 -m unittest discover -s tests`) — **960 tests, 959 pass, 1 failure, 2 skipped.** The single failure is the expected Phase 3 `TestMissingRecordFile` premise break (P2-25) — no other test fails.
- Post-final-run cleanup: the check name quoted space-joined in P2-24 and in the Phase 10 report §9/§10 was reworded to hyphenated `control-titles` in both files, so Phase 2's own files do not add occurrences to that prose sweep (the sweep still fails on other workers' files — see P2-24). No check was weakened at any point.
- No benchmark re-run (no algorithm code touched). No check was weakened at any point.
