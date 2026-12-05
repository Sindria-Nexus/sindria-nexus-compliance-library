# Pass 7.2 Known Limitations

Master remediation, independent verification & intelligence enhancement
of the Pass 7.1 package. Date: 4 December 2026 (assignment date, US
Eastern). This file records what Pass 7.2 did NOT fix, what it could
not verify, and what a reader must not conclude from the package. It
is the Phase 10 record; the per-phase reports hold the detail. The
Pass 7.1 limitations file (`PASS7-1_KNOWN_LIMITATIONS.md`) still
applies to the underlying data and is not repeated here except where
Pass 7.2 changed the position.

## 0. What Pass 7.2 is not

- **Not legal advice, not attorney-reviewed, not a certification.**
  Nothing in this pass was reviewed by an attorney. No crosswalk row
  (base or PQC) is presented as a verified requirement.
- **Not an expert review.** No human expert review is on record for
  any of the 100 PQC crosswalk rows. Automated validation is never
  presented as legal or expert approval.
- **Not a rewrite.** Architecture, algorithms, mappings, research,
  graph structures, PQC capabilities and methodologies are preserved
  unless a demonstrable defect required correction (see
  `PASS72_CHANGE_MANIFEST.md`).

## 1. PQC crosswalk review status (Phase 5)

- **0 rows VERIFIED, 58 VERIFIED WITH LIMITATIONS, 42 REQUIRES EXPERT
  REVIEW** (`pqc/crosswalk/review_status.csv`, dated 2026-12-04).
  VERIFIED WITH LIMITATIONS is the ceiling without a human expert
  sign-off; no row reaches VERIFIED.
- The 42 rows needing expert review: legal 11 (all 9 Direct rows
  plus X031, X032), cryptographic 4 (X079–X082; FIPS 206 / HQC have
  no public draft), subject-matter 26 (all Interpretive rows), weak
  link 1 (X060).
- **Expert-review priority: the 9 Direct rows go first** — PQC-X041,
  PQC-X042, PQC-X043, PQC-X046, PQC-X047, PQC-X048 (NSA CNSA 2.0) and
  PQC-X050, PQC-X051, PQC-X053 (EO 14412 / OMB M-26-15). They are the
  only rows asserting something is mandatory, so they carry the highest
  liability if misread — a lawyer or expert reviews them before any
  other row.
- Headline stands: no general framework explicitly requires PQC for
  the private sector; binding duties are CNSA 2.0 (NSS) and
  EO 14412 / M-26-15 (federal) only.
- **CNSA citation caveat (re-confirmed live 2026-12-04):** the URL
  cited for CNSA 2.0 FAQ v2.2 (Oct 2026) serves v2.1 (Dec 2024) when
  fetched. v2.2 is real per secondaries, but its official NSA URL was
  not located. All substantive CNSA claims were verified in the
  fetched v2.1 primary document. Do not cite that URL as serving v2.2.

## 2. Source verification coverage (Phases 2–3, assembly)

- Records file: 49 rows x 18 columns (`pqc/standards/source_verification_records.csv`).
  Primary 37 / secondary 11 / not verified 1. Confidence High 30 /
  Medium 18 / Low 1.
- **Still not verified:** the CISA PQC list (footnote-8 URL
  fetch returned 403; watchlist stays PENDING; do not seed the URL
  without a successful fetch).
- **Resolved in A-16 (5 Dec 2026):** X-Wing — IETF Internet-Draft
  `draft-connolly-cfrg-xwing-kem-11` (rev. -11, September 2026, expires
  27 March 2027), read live; a draft, not a standard and not an RFC.
- **Still open:** CNSA 2.0 FAQ v2.2 primary unfetched; FIPS 206
  draft-publication unresolved (secondaries disagree; NIST's own page
  lists no draft); NCCoE start date still a 2024-01-01 placeholder;
  NSA Dec 2 advisory PDF 403 (not re-requested); HQC / FAR / ISO
  dates watchlist-tracked; IKEv2 draft expires 29 Dec 2026; CBOM
  minimum elements ~Mar 2027.
- **Independence 0.50 across all 49 records:** every claim group is
  single-source. The catalogue as recorded cannot demonstrate
  independent corroboration for any claim; only real quoted passages
  that match across records would change that.
- **Engine limits (Phase 3):** fingerprints are lexical, not
  semantic; contradiction detection compares fields, not passage
  substance; authenticity is never asserted offline. The engine
  reports four separate dimensions and no composite score, by design.
- **Three Dec 5 timestamps preserved, not backdated** (coordinator
  order, P2-18): NIST-HQC, US-EO-14412, KY-CIMA-RSOG carry
  Verification_Timestamp 2026-12-05 (UTC) with Retrieval_Timestamp
  2026-12-04 and the UTC/Eastern equivalence noted. The engine scores
  their freshness null as a consequence. Every other Dec 5
  verification date was restated to Dec 4 with the original preserved
  in a correction note (see `PASS72_CHANGE_MANIFEST.md` A-04).
- **DORA / CRA date kinds corrected in assembly** (see A-03):
  the catalogue now carries OJ publication dates (CRA 20 Nov 2024,
  DORA 27 Dec 2022); the records file keeps its adoption-date
  convention with explicit date-kind notes. The two files use
  different date conventions by design; each is documented in place.

## 3. Algorithm validation — what is still weak (Phase 6, assembly)

Declined fixes are method choices with no validated replacement, not
oversights. Each is documented here rather than tuned away.

- **RI 8 / Alg 7 — overdue triggers never decay.** Overdue triggers
  stay HIGH indefinitely (one is 718 days overdue); quiet amendments
  score LOW. Alg 7's forecast is NOT VALIDATED as a forecaster: its
  backtest has 0 genuine amendment events. Do not use either to
  predict anything.
- **Alg 3 — None rows contaminate verdicts.** Authenticity is
  weakest-link over ALL rows including None rows; recency takes the
  latest Date_Accessed over ALL rows. A None row can drag a Partial
  row's verdict.
- **Claim-evidence heuristic — method flaw, not 300 wrong mappings.**
  300/387 rows read "inconsistent" by keyword overlap (median 0.073);
  artifact-naming evidence is penalised. Algorithm E republishes all
  300 as CONFIRMED blind spots, so the flaw propagates one-for-one.
  No count derived from this heuristic may be quoted as a count of
  wrong mappings. A recalibration is a research task (Pass 7 F-20),
  not a pass fix.
- **Alg 2 — negation-blind TF-IDF.** "must publish" vs "must not
  publish" scores cosine 1.0. Its median date is an upper median and
  its equivalence verdict is always null.
- **Alg C — zero strict classes on real data.** 2,943
  different_objectives / 255 partial_overlap / 238
  insufficient_signal; max real cosine 0.2683. Modality misreads
  negated duties ("does not require" reads as a mandate).
- **Alg 9 — honest but empty.** All 36 sources UNKNOWN, 0 snapshot
  chains; no liveness signal exists.
- **Alg 6 — fixed in assembly, with residuals.** The false CONFIRMED
  conflict (12 months vs 1 year) and the missed number-word deadlines
  are fixed; real-data counts are now 0 confirmed / 52 potential /
  953 apparent / 568 no-conflict. Residuals: compound number-words
  ("twenty-one", "forty-five") are missed, never misread; "within N
  days of" extracts the same value twice (both regexes match), which
  downgrades a would-be Class 1 to Class 2 (conservative direction);
  52 weeks (364) still differs from a year (365) by 1 day — a genuine
  difference, unlike 12 months = 1 year.
- **RI 5 — fixed in assembly.** Blank/malformed Effective_Date values
  are now counted under `no_effective_date` instead of aborting the
  script. No real row is blank, so real-data output is unchanged.
- **Alg D — 93/101 flags are an evidence-quality signal, never a
  compliance score.** The composite (0.676) is driven by missing
  verification_status (mean 0.042). Quote the flags only with the
  disclaimer and the limiting component.
- **Alg E — 457 findings, but category 3's 300 CONFIRMED are the
  claim-evidence flaw reproduced one-for-one** (see above).
- **Alg F — 6 known misses remain open** (F-01, F-02, F-11, F-12,
  F-17, F-18). Benchmark 18/18 otherwise.
- **PQC capabilities C/D/E/F/H are specified only; no code exists to
  validate.** PQC A/B/G are validated; lifecycle has one cosmetic
  defect (negative `days_in_state` for future-dated statuses).

## 4. Enhancements 7a–7d, E–G (Phases 7a/7b)

- All seven engines are classified **(c) adaptation, NOT novel**.
  No algorithm in this pass is claimed novel; no prior-art
  investigation was run that could support such a claim.
- **Confidence calibration (7D): all six reliability dimensions
  read INSUFFICIENT_DATA on real data.** The engine's headline is a
  refusal to score; `universal_score()` always raises ValueError.
  Its claim of calibration remains unsupported until correctness
  ground truth exists.
- **Blind-spot prediction (E):** synthetic precision/recall/F1 1.0,
  but recall against the confirmed-gap baseline is 2/22
  (F1 about 0.167). Every output is labelled PREDICTION with a
  confidence band, confirm + refute tests, and a prediction horizon.
- **Contradiction resolution (7C):** 1,002 algorithm-6 pairs became
  1,005 after the assembly Alg 6 fixes; 0 genuine conflicts. The
  genuine-conflict boundary is flagged for expert review.
- **Crypto migration (G):** replacements are scope-gated and
  standards-only (ML-KEM-768 / ML-DSA-65 general; ML-KEM-1024 /
  ML-DSA-87 NSS-only; SLH-DSA never for NSS; FN-DSA / HQC pending;
  SIKE never-deploy). Supplier exposure is vendor-asserted only.
- **Benchmark datasets (7a/7b):** seven standalone JSON datasets
  loaded directly by their test files, following the Pass 7 D/E/F
  precedent — deliberately not wired into `benchmarks/harness.py`
  (coordinator decision, A-08).

## 5. Graph integrity (Phase 8)

- Combined graph: **1,612 nodes / 2,886 edges, zero orphans.**
  Base graph byte-identical to Pass 7.1; fragment 24/45.
- **`SELECTS` is a proposed edge type** (standard -> algorithm: the
  issuing authority selected the algorithm for standardisation),
  added by coordinator decision D-2 to resolve the graph's only
  orphan (`pqc-std-hqc-selection` -> `ALG-PQ-07`). It is not part of
  the shipped schema; stretching `STANDARDIZES` was explicitly
  rejected. The schema-v3 judgement is reserved to the coordinator.
- Historical Pass 7.1 records were deliberately not rewritten; they
  describe the Pass 7.1 state (1,612/2,885 at that time).

## 6. Security and reliability (Phase 9, assembly)

- **Findings: 0 Critical, 0 High, 11 Low — all fixed with regression
  tests; 9 Informational, documented.** Customer-data verdict: no
  exposure path exists as shipped — no PQC route in the interface,
  no customer-data persistence, caching, or shared storage.
- **I-1 fixed in assembly:** the schema-conformant inventory adapter
  (`pqc/algorithms/asset_inventory_adapter.py`, 15 tests) now loads
  flat schema rows into the A/B prototype shape. Sensitivity (1..5)
  is deliberately not invented: the schema has no such field, so
  capability B raises `ExposureError` naming the missing field
  instead of scoring on a default.
- **Documented residuals (unchanged):** SSRF protection is a denylist,
  not an allowlist; redirect re-validation happens only after fetch;
  198.18.0.0/15 is deliberately not denied; `detect_cycles` is capped
  at 500; operator CLIs are trusted-input-only. The interface has no
  thread cap / rate limit (acceptable for a localhost-only viewer;
  revisit if it is ever served beyond loopback).
- **Threat model:** static dataset + stdlib-only offline-by-default
  local tool. No accounts, database, hosted deployment, or
  multi-tenancy.

## 7. Standing open items (unchanged from Pass 7/7.1)

- **Attorney review required before v1.0.** Nothing is
  attorney-reviewed; never imply otherwise.
- **Expert review of all 100 PQC crosswalk rows** is still open (see §1).
- **Monitoring is built but NOT operational:** 0 snapshots exist; no
  cron is installed (operator step). First scheduled run 18 February
  2027. CO-U-05 docket watch: PI motion due 17 Dec 2026.
- **OECD / Council of Europe / UNESCO rows (139) are PROPOSALS ONLY,**
  none wired in. Wiring needs shared-document edits outside this
  pass's scope, and the substantive question — whether non-binding /
  soft-law / not-yet-in-force instruments belong in the same strength
  vocabulary as binding requirements — is a decision for Johnathan.
- **AB 1405 §11549.83.5 official-text read** is still open (leginfo
  403); §22757.4.1 Effective_Date 2026-09-30 is UNVERIFIED; CO-U-05
  three limbs (14-day bar, 28-day PI clock, PI-motion-filed) stay open;
  5 FEHA requirements are unmapped by design.
- **Dated re-checks:** U-11 on/after 1 Jan 2027, U-09 on/after
  1 Jul 2027, U-06 before 1 Apr 2028, CO-U-01 before 1 Jan 2027,
  EU-U-05 at the next check; first quarterly re-check 18 Feb 2027.
- **Repo staging is BLOCKED** on the security-flagged clone, awaiting
  Johnathan's fresh-copy vs check-flagged call. Nothing is pushed or
  committed in this pass, and nothing in this ZIP stages a push.
- **The PQC hub website build is a separate track.** The hub bundle
  in this package is corrected where Pass 7.2 found errors (CRA
  number, DORA/CRA dates — see A-03), but three hub-content
  corrections are flagged for the site build in
  `PASS72_CHANGE_MANIFEST.md` (NIS Cooperation Group status,
  CNSA citation caveat, RFC 9909 date) and must be applied to the
  site, not assumed from this ZIP.

## 8. Claims that could not be independently reproduced

- **The "35 findings" figure for Algorithm A** (inherited from Pass 7
  documentation) did not reproduce from any current entry point and
  was corrected in the Phase 6 report. It is not quoted anywhere in
  this pass's deliverables.
- **The 300/387 "inconsistent" claim-evidence figure** reproduces
  exactly as a method artefact (keyword overlap), not as 300 wrong
  mappings. It is recorded as a flaw, not as a finding.
- **V2.2 of the CNSA 2.0 FAQ** is confirmed to exist via secondaries
  only; no primary document was fetched. All substantive CNSA claims
  rest on the fetched v2.1 primary document instead.
- **Algorithm 7's backtest** has 0 genuine amendment events, so its
  forecasting claim is NOT VALIDATED and cannot be reproduced as a
  forecast.
- **Confidence calibration (7D)** has no correctness ground truth, so
  its calibration claim is unsupported by design and the engine
  refuses to score.
