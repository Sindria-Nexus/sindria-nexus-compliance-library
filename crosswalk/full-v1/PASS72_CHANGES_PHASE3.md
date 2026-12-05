# Pass 7.2 — Phase 3 Change Fragment: Complete Source Verification Engine

Worker: Phase 3 · Date: 2026-12-04 · Reference date: 2026-12-04
Baseline: Pass 7.1 package (verify 153/153, PQC validation 59/59,
tests 588/588, benchmarks 45/0/1, Python 3.12.3 stdlib-only).
No file outside Phase 3 ownership was modified. No push/commit made.
`pqc/standards/source_verification_records.csv` does not exist yet
(Phase 2 is building it concurrently); the engine was therefore
measured against the adapted 82-row PQC source catalogue, run against
the frozen baseline copy at `/tmp/pass72-baseline` because the live
catalogue file was mid-edit by Phase 2 during this run (its
distribution shifted between two runs an hour apart: B 15→16,
C 25→26, E 33→31, shared URLs 14→13).

## Change 1 — New module `algorithms/source_verification.py`
- **Original:** No source-level verification engine existed. Algorithm D
  (`evidence_integrity.py`) scored a requirement's evidence base with a
  six-rank `Source_Type` authority component and a 0.50 offline
  traceability ceiling; Algorithm 9 (`source_integrity.py`) tracked
  per-source integrity from monitoring snapshots. Neither classified
  authority into primary/guidance/standards/interpretation/secondary/
  industry/vendor/unverified, evaluated independence, or adjudicated
  disputes between sources.
- **New:** `algorithms/source_verification.py` (~700 lines, stdlib-only,
  deterministic): eight-class authority classification (A–H) with
  stated scores (A 1.00, C 0.95, B 0.85, D 0.60, E 0.45, F 0.35,
  G 0.20, H 0.00) and per-class freshness thresholds; freshness,
  completeness, and independence as four SEPARATE dimensions (no
  composite score anywhere); version/revision tracking; offline
  authenticity signals (always `unconfirmed`, never asserted);
  traceability-critical field reporting; URL normalisation +
  passage-fingerprint duplicate/derivative detection;
  claim-group independence analysis (independent / duplicate /
  derivative / single-source); dispute records preserving BOTH
  positions with `resolution` always
  `"unresolved — requires authority evaluation"` (newest source never
  auto-selected); superseded detection; offline broken-link
  classification (`broken_syntax` / `suspect` / `not_live_checked`,
  liveness never asserted; opt-in `live_check()` never called by
  `run()`); jurisdiction checks; publication-vs-effective-date
  validation; `load_verification_records` missing-file handling
  (coverage gap reported, never a crash, never a full-coverage claim);
  `catalogue_to_records` INFERRED adapter for the 82-row PQC catalogue.
- **Reason:** Phase 3 directive: strengthen the engine so it
  distinguishes the eight source classes and implements the twelve
  listed capabilities, with independence EVALUATED from provenance,
  never assumed.
- **Evidence:** Module docstring documents methodology, weights,
  thresholds, missing-data treatment, and limitations; worked examples
  on real catalogue rows in `algorithms/SOURCE_VERIFICATION_ENGINE.md`
  §5.
- **Verification:** `python3 -m unittest tests.test_source_verification`
  — 37/37 pass (see Change 2). `python3 -m unittest discover -s tests`
  full suite: 685 tests, failures are confined to other concurrent
  Phase workers' modules (blindspot_prediction, crypto_migration,
  xjuris_propagation) and to this module's two live-catalogue tests
  only while Phase 2 is mid-edit (they pass against the frozen
  baseline copy; the live-file pins were replaced by invariants +
  a baseline-copy pinned test).
- **Impact:** Additive only. No existing module, CSV, graph, or doc
  was modified. New public API: `classify_source`,
  `freshness_score`, `completeness_score`, `check_link`,
  `check_authenticity`, `check_dates`, `check_jurisdiction`,
  `analyse_claim_groups`, `detect_superseded`, `detect_disputes`,
  `detect_shared_urls`, `evaluate_record`,
  `load_verification_records`, `catalogue_to_records`,
  `load_catalogue_records`, `run`, `run_catalogue`, `live_check`.

## Change 2 — New tests `tests/test_source_verification.py`
- **Original:** No tests for source verification.
- **New:** 37 stdlib-unittest tests. 33 synthetic fixtures (all
  labelled `SYN-`): authority classes A/B/C/G/H; freshness
  (fresh/stale/missing-dates-null/class-H-null); completeness
  (full record 1.00, missing fields listed in contract order);
  duplicate vs independent corroboration (same passage on two vendor
  blogs → `derivative_only`, copy scores 0.00; same claim on two
  different domains → `independent_corroboration`, both 1.00;
  same URL → duplicate; same domain → derivative); superseded
  (later revision supersedes; explicit withdrawn marker);
  contradictory sources (Final vs Draft: both positions preserved,
  resolution never auto-selected); broken link (bad syntax, missing
  URL, valid URL → `not_live_checked`); date conflicts
  (effective-before-publication, in-force-before-effective,
  consistent dates clean); jurisdiction (match/missing/global);
  missing record file (gap reported, no crash, no composite);
  issuer-vs-subject regression (CIRG assessment of Anthropic's work
  → E, not G). 4 real-data tests run the engine over the adapted
  catalogue: live-file structural invariants + pinned distribution
  against the frozen baseline copy (skipped, never failed, if the
  baseline copy is absent).
- **Reason:** Directive required fixtures for duplicate vs independent
  corroboration, syndicated/derivative detection, superseded source,
  contradictory sources (both preserved), broken link, stale source,
  jurisdiction mismatch, publication-vs-effective-date conflict,
  unverified source.
- **Evidence:** Test file header documents the synthetic/real split.
- **Verification:** 37/37 pass standalone
  (`python3 -m unittest tests.test_source_verification`, 0.6 s).
- **Impact:** Additive only; baseline 588 tests untouched (full-suite
  count rose to 685 with all concurrent Phase workers' tests included).

## Change 3 — New methodology doc `algorithms/SOURCE_VERIFICATION_ENGINE.md`
- **Original:** No methodology document for source verification.
- **New:** Methodology, contract schema, worked examples on real
  catalogue rows, and the measured distribution run against the
  frozen baseline copy: 82 records; authority A 3, B 15, C 25, D 0,
  E 34, F 3, G 2, H 0; freshness 79 × 1.00, 3 × null (verified
  2026-12-05, after the reference date); independence 0.50 × 82
  (all claim groups `single_source` — the catalogue as recorded
  cannot demonstrate independent corroboration for any claim);
  completeness 0.778 × 60, 0.833 × 22 (structural: no catalogue
  columns for Jurisdiction/Effective_Date/Confidence); 14 shared
  URLs covering 34 records, six of them aggregator pages cited for
  official publications; 3 supersession flags (scope to confirm);
  0 disputes, 0 date conflicts, 0 broken/suspect links, 0 class H.
  The doc states the live-file mid-edit caveat and the INFERRED
  nature of the catalogue adaptation.
- **Reason:** Directive required methodology, schema, and worked
  examples on real package sources with actual (not fabricated)
  results.
- **Evidence:** Every figure is engine output from
  `run_catalogue('/tmp/pass72-baseline')`; the test file pins the
  distribution independently.
- **Verification:** Figures re-checked by an independent
  `run_catalogue` call during this run; distribution test passes
  against the baseline copy.
- **Impact:** New file; no existing doc modified.

## Change 4 — No extension to `evidence_integrity.py` (deliberate non-change)
- **Original:** Algorithm D as shipped in Pass 7.
- **New:** Nothing. The directive permitted extending the
  evidence-integrity module only where additive and documented.
  No extension was needed: the new engine is a separate,
  source-level module, and it produces no composite, so there is
  nothing to merge into D's per-requirement composite without
  changing D's published weights — a change that would invalidate
  D's pinned baselines. D's real-data finding (93/101 rows flagged,
  driven by missing `verification_status`) is cited in the new
  doc (§6) as consistent with this engine's source-level finding
  (Jurisdiction/Effective_Date/Confidence absent on all 82 rows).
- **Reason:** Preserve D's verified baseline; keep the new engine
  independently testable.
- **Evidence:** `evidence_integrity.py` byte-identical to baseline
  (no edit made).
- **Verification:** Full-suite Algorithm D tests still pass (no
  D-test failures in the full run).
- **Impact:** None.

## Verification summary (this run, 2026-12-04)
- `python3 -m unittest tests.test_source_verification` — **37/37 OK**.
- `python3 -m unittest discover -s tests` — 685 tests; failures are
  all in other concurrent Phase workers' modules
  (test_blindspot_prediction, test_crypto_migration,
  test_xjuris_propagation) or transient live-catalogue pins while
  Phase 2 edits the catalogue. No failure touches Algorithm D, the
  crosswalk, the graph, or this engine's synthetic fixtures.
- `python3 scripts/verify_pass4.py` — 145–148/153 PASS depending on
  the moment (concurrent workers keep adding files). The FAILs are:
  file inventory/count (all concurrent Phase workers' new files,
  including this phase's 3 — expected; the coordinator merges at
  assembly); `.py`/`.json` outside allowed dirs (the two pre-existing
  baseline JSON files at the package root); prose sweep
  `control-titles` (a phrase in another worker's
  `pqc/crosswalk/PASS72_PQC_REVIEW_REPORT.md`); PQC fragment/merge
  checks (another worker's graph edit, edge `pqce043`); PQC
  validator (catalogue ragged rows [34, 47, 75] in the live file
  Phase 2 is editing). Baseline copy: **153/153 PASS**. None of
  these FAILs is caused by a Phase 3 file, and no Phase 3 file sits
  outside an allowed directory.
- No regulatory status claim in this fragment or the new doc was
  verified live in this run; all statuses are reported as recorded
  in the catalogue (see `verify_regulatory_status_claims` skill).
