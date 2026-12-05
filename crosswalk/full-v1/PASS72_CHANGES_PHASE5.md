# Pass 7.2 Phase 5 Change Fragment — PQC Crosswalk Validation

- **Phase:** 5 — PQC Crosswalk Validation
- **Worker:** Phase 5 worker (Pass 7.2)
- **Date:** 2026-12-04 (one primary-document fetch landed 2026-12-05 UTC; see Change 5)
- **Scope:** `pqc/crosswalk/` only. The 100-row crosswalk (`pqc-crosswalk.csv`) is preserved:
  no row added, removed, or reclassified; no requirement, control, relationship type or
  confidence value altered. No file outside `pqc/crosswalk/` was modified except this
  fragment (pkg root, per the change-manifest convention). No hub file was touched.
- **Review outcome:** 58 rows VERIFIED WITH LIMITATIONS, 42 rows REQUIRES EXPERT REVIEW,
  0 VERIFIED, 0 SOURCE INSUFFICIENT, 0 DISPUTED, 0 OUTDATED as delivered. Full per-row
  record: `pqc/crosswalk/review_status.csv`. Full narrative: `pqc/crosswalk/PASS72_PQC_REVIEW_REPORT.md`.
  Review method appended as §9 to `PQC_CROSSWALK_METHODOLOGY.md`.

## Change 1 — IKEv2 ML-KEM draft updated from superseded draft-08 to draft-09 (PQC-X076, X077, X078)

- **Original:** source_framework `IETF draft-ietf-ipsecme-ikev2-mlkem-08`; source_control_id
  "Post-quantum Key Exchange with ML-KEM in IKEv2 (Internet-Draft, NOT final)"; source_url
  `https://www.ietf.org/archive/id/draft-ietf-ipsecme-ikev2-mlkem-08.txt`; publication_date
  `2026-06-27`; source_section "…expires 29 December 2026"; rationale "draft-ietf-ipsecme-ikev2-mlkem-08
  is an Internet-Draft … (expires 29 Dec 2026)" (and equivalent -08 wording in X077/X078).
- **New:** source_framework `IETF draft-ietf-ipsecme-ikev2-mlkem-09`; source_control_id
  "Post-quantum Key Exchange with ML-KEM in IKEv2 (Internet-Draft draft-ietf-ipsecme-ikev2-mlkem-09)";
  source_url `https://www.ietf.org/archive/id/draft-ietf-ipsecme-ikev2-mlkem-09.txt`;
  publication_date `2026-07-05`; source_section "…expires 6 January 2027"; rationale updated to
  "draft-ietf-ipsecme-ikev2-mlkem-09 is an Internet-Draft, not a standard, and may change or expire
  (expires 6 Jan 2027). IESG approved the draft on 7 Jul 2026 and it is in the RFC Editor queue
  (first edit in progress as of 2 Dec 2026), but no RFC exists yet." (X077/X078 updated equivalently.)
  Each rationale notes the correction: "(Corrected in Pass 7.2 Phase 5: as received this row cited
  superseded draft-08 …)".
- **Reason:** as received, the three rows cited a superseded draft version with a wrong expiry date.
- **Evidence:** IETF datatracker history for draft-ietf-ipsecme-ikev2-mlkem: -09 posted 5 Jul 2026,
  expires 6 Jan 2027; "2026-07-07 … IESG has approved the document"; "2026-12-02 … RPC status changed
  to In Progress (First Edit)". Draft text verified at
  `https://www.ietf.org/archive/id/draft-ietf-ipsecme-ikev2-mlkem-09.txt`.
- **Verification:** live search + IETF datatracker read, 2026-12-04. Relationship stays Research
  hypothesis; review status for all three rows is VERIFIED WITH LIMITATIONS (hypothesis correctly
  hedged after the correction).
- **Impact:** 3 rows, 24 cells (8 per row: source_framework, source_control_id, source_url,
  publication_date, source_publication, source_section, mapping_rationale,
  regulatory_or_standards_reference). No mapping-substance change. As received these rows were
  OUTDATED; as delivered they are current.

## Change 2 — SLH-DSA signature-size range corrected (PQC-X022)

- **Original (technical_interpretation):** "…accept larger signatures (~8 KB) and slower signing."
- **New:** "…accept larger signatures (7,856 bytes for the smallest parameter set, SLH-DSA-128s, up to
  49,856 bytes for SLH-DSA-256f) and slower signing. (Corrected in Pass 7.2 Phase 5: as received this
  read "(~8 KB)", which holds only for the smallest parameter sets.)"
- **Reason:** "~8 KB" is true only for the smallest parameter set (SLH-DSA-128s, 7,856 bytes); the
  fast 256-bit set signs at 49,856 bytes. The original wording understates the size impact for half
  the parameter sets.
- **Evidence:** FIPS 205 parameter-set signature sizes (SLH-DSA-128s 7,856 B; SLH-DSA-256f 49,856 B),
  corroborated by RFC 9909 (SLH-DSA offers small/fast variants at 128/192/256-bit levels) and the
  algorithm-inventory figures in the package.
- **Verification:** cross-checked against FIPS 205 parameter tables, 2026-12-04.
- **Impact:** 1 row, 1 cell. No mapping-substance change.

## Change 3 — Stale "not re-verified" flag cleared, SP 800-53 CM-8 (PQC-X034)

- **Original (mapping_rationale, final sentence):** "Title not re-verified live in this pass; see report."
- **New:** "Title verified live in Pass 7.2 Phase 5 (2026-12-04)."
- **Reason:** the flag was accurate for Pass 7.1 but stale after this review.
- **Evidence:** SP 800-53 Rev. 5 CM-8 title "System Component Inventory" verified live 2026-12-04
  (NIST SP 800-53 Rev. 5 catalog / OSCAL edition and secondary catalogues).
- **Verification:** live search, 2026-12-04.
- **Impact:** 1 row, 1 cell. No mapping-substance change. (The methodology §3 sentence citing CM-8
  as not re-verified is left intact as a Pass 7.1 historical record; §9 records the clearance.)

## Change 4 — Stale "not re-read" flag cleared, GDPR Art. 25(1) (PQC-X088)

- **Original (mapping_rationale, final sentence):** "Article text not re-read live in this pass."
- **New:** "Article text re-read live in Pass 7.2 Phase 5 (2026-12-04)."
- **Reason:** the flag was accurate for Pass 7.1 but stale after this review.
- **Evidence:** GDPR Art. 25(1) text re-read live 2026-12-04 (Regulation (EU) 2016/679, Chapter IV):
  "Taking into account the state of the art, the cost of implementation … the controller shall, both
  at the time of the determination of the means for processing and at the time of the processing itself,
  implement appropriate technical and organisational measures, such as pseudonymisation…".
- **Verification:** live read, 2026-12-04.
- **Impact:** 1 row, 1 cell. No mapping-substance change. Row stays REQUIRES EXPERT REVIEW
  (Interpretive relationship).

## Change 5 — Review-date normalization on the four EO 14412 rows (PQC-X050, X051, X052, X053)

- **Original:** `last_verified_date` `2026-12-05` on all four rows; X053's
  regulatory_or_standards_reference ended "(primary text read live 5 Dec 2026)".
- **New:** `last_verified_date` `2026-12-04` on all four rows; X053's reference ends
  "(primary text read live 4 Dec 2026)".
- **Reason:** the Pass 7.1 rows carried 5 Dec 2026 (UTC date of the overnight build); this
  review is dated 2026-12-04, and the four rows were re-verified live in this pass, so the
  verification date was aligned to the review date.
- **Evidence / verification:** EO 14412 primary text (whitehouse.gov) and M-26-15 re-read live
  in this pass; the dates in the row text (22 Jun 2026, 24 Jun 2026) are unchanged and correct.
- **Impact:** 4 rows, 5 cells (dates only). No mapping-substance change. Total CSV changes in
  this pass: 32 cells across 10 rows (24 in Change 1, 1 each in Changes 2–4, 5 here).

## Change 6 — CNSA 2.0 FAQ citation caveat recorded (PQC-X041–X049, PQC-X100) — NO CSV EDIT

- **Original:** source_publication "NSA, Announcing the Commercial National Security Algorithm Suite 2.0
  (CSA PP-22-1338) and CNSA 2.0 FAQ v2.2 (October 2026 update)"; source_url
  `https://www.nsa.gov/Portals/75/documents/CNSA Suite documents 09-2026/CSI_CNSA_2.0_FAQ_.pdf?ver=TpEt_3h8AhgZ-u21Jf6eZA%3d%3d`.
- **New:** no CSV change. The caveat is recorded in the review notes of all 10 CNSA rows in
  `review_status.csv`, in `PASS72_PQC_REVIEW_REPORT.md` §4.1, and in methodology §9.
- **Reason:** when the cited URL was fetched live on 2026-12-04 (first fetched 2026-12-05 00:55 UTC, i.e. 2026-12-04 19:55 EST; re-confirmed live 2026-12-04), the document served is **FAQ v2.1
  (December 2024, PP-24-4014)**, not v2.2. FAQ v2.2 (October 2026, PP-26-3194) is real — multiple
  secondary sources describe and quote it — but its official NSA URL was not located in this pass
  (the only copy surfaced was on a third-party mirror, which is not cited as a source).
- **Evidence:** fetched primary PDF (crawled 2026-12-05 00:55 UTC): footer "December 2024 Ver. 2.1"
  on every page; Timeframe section states the three CNSSP 15 dates verbatim (1 Jan 2027 new
  acquisitions; 31 Dec 2030 phase-out; 31 Dec 2031 mandated); suite table lists ML-KEM-1024,
  ML-DSA-87, AES-256, SHA-384/512, LMS/XMSS for firmware/software signing; "SLH-DSA … is not part
  of CNSA and is not approved for any use in NSS."
- **Verification:** the substantive CNSA claims are verified in the fetched primary document, so no
  row content is wrong; only the version label at the cited URL is unconfirmed. Relabelling the
  citation v2.1 would be a worse citation (v2.2 is the current version), and the correct v2.2 URL is
  not established — hence no edit. The citation should be corrected to the true v2.2 URL once located.
- **Impact:** 0 cells changed. All 10 CNSA rows carry the caveat in their review notes; the 6 Direct
  CNSA rows are REQUIRES EXPERT REVIEW (legal) in any case.

## Change 7 — New files (no modification of existing files)

- `pqc/crosswalk/review_status.csv` — NEW. 100 rows + header; columns Mapping_ID, Review_Status,
  Review_Notes, Checked_Date (2026-12-04), Checker (Pass 7.2 Phase 5). Statuses: 58 VERIFIED WITH
  LIMITATIONS, 42 REQUIRES EXPERT REVIEW, 0 VERIFIED / SOURCE INSUFFICIENT / DISPUTED / OUTDATED.
- `pqc/crosswalk/PASS72_PQC_REVIEW_REPORT.md` — NEW. Per-row summary table, counts by status ×
  relationship × confidence, expert-review list with reasons, corrections, hub-content flag (§6),
  and the explicit statement of what automated validation did and did not establish.
- `pqc/crosswalk/PQC_CROSSWALK_METHODOLOGY.md` §9 — APPENDED. Review method, status ceiling,
  assignment rule, live-verification record, CNSA citation caveat, corrections.
- `PASS72_CHANGES_PHASE5.md` — NEW (this file, pkg root, per manifest convention).

## Change 8 — Hub-content correction flagged for the site build (hub files NOT edited)

- **Location:** `pqc/hub/pqc-timeline.md`, row "End 2030 — EU — high-risk use cases transitioned;
  quantum-vulnerable public-key mechanisms not used stand-alone" (NIS Cooperation Group).
- **Issue:** Status column says "In force" for a coordinated recommendation. The methodology (§5)
  already records that the NIS Cooperation Group roadmap (June 2025) is a recommendation to Member
  States, not law; "In force" overstates its legal status.
- **Correction for the site build:** change Status from "In force" to "Published" (or
  "Recommendation"). The Type column already says "Coordinated recommendation" — the Status column
  should match it. This belongs in `PASS72_CHANGE_MANIFEST.md` under "Hub-content corrections flagged
  for the site build" at assembly.
- **Verification:** methodology §5 text + the timeline row itself (internal inconsistency, no external
  source needed). Hub spot-checks otherwise sound: FIPS 203/204/205 dates, HQC selection date and
  slipped-draft note, FN-DSA "not final" status, IR 8547 final date, CNSA 2.0 FAQ v2.2 and CNSSP 15
  dates, EO 14412 / M-26-15 dates, RFC 10024 / 9954 statuses, RFC 9909 (SLH-DSA X.509, Dec 2025,
  Standards Track — verified live in this pass), SLH-DSA excluded from CNSA 2.0.

## Non-changes (deliberate)

- No row was promoted to VERIFIED: no human expert review is on record. Automated validation
  (validator, tests) checks structure only and cannot establish legal or cryptographic correctness.
- No mapping substance changed: no requirement/control/relationship/confidence value was altered in
  any row, including the 3 rows found OUTDATED as received (X076–X078) — only their source version,
  URL, dates and rationale wording were updated to the current draft.
- The 42 REQUIRES EXPERT REVIEW rows were not "fixed" by rewording; their review notes name the
  specific expert question. In particular the 9 Direct rows keep their Direct classification with
  their bound populations stated; the classification is correct as far as the sources go, and the
  binding-scope claim itself is what needs a lawyer.
- The headline finding stands: no general framework explicitly requires PQC for the private sector;
  binding duties are CNSA 2.0 (NSS) + EO 14412 / M-26-15 (federal) only.

## Validation

- `python3 pqc/validation/validate_pqc.py` run after all changes: **62/63 checks pass**.
- Single failure: `!! csv pqc/standards/source_catalogue.csv: no ragged rows — rows [34, 47, 75]`.
  That file is in `pqc/standards/`, outside this phase's ownership, and was **not modified in
  this pass** — the ragged rows are pre-existing data (header 11 columns; rows 34/47/75 carry
  13/15/12 fields, apparently unquoted commas in notes fields). Flagged for the coordinator /
  owning phase; not fixed here, and no validator expectation was weakened.
- `pqc/crosswalk/pqc-crosswalk.csv` (101 rows, uniform 19-column width) and the new
  `pqc/crosswalk/review_status.csv` (101 rows, uniform 5-column width) are well-formed and
  introduce no new check failures. The validator does not name `review_status.csv`
  specifically; it parses all PQC CSVs generically and reported no failure for it.
