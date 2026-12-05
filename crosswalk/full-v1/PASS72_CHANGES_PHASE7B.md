# Pass 7.2 — Phase 7b Change Fragment: Enhancements E–G

Worker: Phase 7b · Date: 2026-12-04 · Reference date: 2026-12-04
Baseline: Pass 7.1 package (verify 153/153, PQC validation 59/59,
tests 588/588, benchmarks 45/0/1, Python 3.12.3 stdlib-only).
No existing file was modified by this phase: every addition below is
a new file. No push/commit made. Nothing in `pqc/` was modified, and
nothing in `pqc/hub/` was touched.

Scope note: the working copy is shared with other concurrent Phase 7
workers (Phase 3/5/8 fragments and other engines were already present
when this phase started, and the tree changed during this run — e.g.
`pqc/hub/self-check-scoring.py` and `tests/test_security.py` differ
from the baseline hashes, edited by other tracks). The hash check in
"Verification" below therefore distinguishes "files this phase
wrote" (the 10 new files listed here) from "baseline files that
differ" (35 files, none written by this phase — this phase issued no
write/edit call against any of them).

## Change 1 — New module `algorithms/blindspot_prediction.py`
- **Original:** No prediction engine existed. Algorithm E
  (`algorithms/blind_spot.py`) finds gaps already CONFIRMED in the
  package's own data (unmapped requirement, uninvoked control, empty
  evidence). Nothing predicted what might be missing from a
  *customer's* compliance structure.
- **New:** `algorithms/blindspot_prediction.py` (594 lines,
  stdlib-only, deterministic): five prediction rules over a universe
  (default: the package's own CSVs — 101 requirements, 32 PQC
  taxonomy categories, 31 inventory algorithms) and a customer
  structure — `framework_gap`, `requirement_gap`, `taxonomy_gap`
  (via the inventory's `related_taxonomy_ids`), `technology_trigger`
  (keyword table for technologies with no inventory row),
  `peer_pattern` (an implemented control evidencing an uncovered
  requirement). Every output is labelled `PREDICTION` with a
  confidence band (High/Medium/Low, rule-stated, not a probability),
  signals, evidence, and a confirm test plus a refute test.
  `baseline_uncovered()` implements the simpler confirmed-gap rule
  for comparison. `load_universe()` reads the package CSVs; a
  caller-supplied universe is accepted for tests.
- **Evidence:** `tests/test_blindspot_prediction.py` (17 tests, all
  pass); `benchmarks/datasets/bench_7b_blindspot.json` (hand-derived
  ground truth, 22 predictions). Real-data test: a CA+EU customer
  operating in Colorado gets the Colorado framework predicted at
  Medium confidence (6 requirements); RSA technology predicts
  taxonomy categories PQC-C08/C09/C10/C15/C16/C32 from the real
  inventory.
- **Verification:** engine P/R/F1 22/22, 1.0; baseline (confirmed
  gaps only) precision 2/2, recall 2/22, F1 1/6 ≈ 0.167.
- **Impact:** New capability; no existing behaviour changed.
  Classification: adaptation (see ENHANCEMENTS_7E_G.md §E for the
  prior-art check: ComplianceNLP gap detection is established;
  the combination over this package's data model is an original
  implementation).

## Change 2 — New module `algorithms/xjuris_propagation.py`
- **Original:** No cross-jurisdictional propagation engine existed.
  Algorithm B (`change_propagation.py`) propagates a change over the
  package graph within the crosswalk; Algorithm C
  (`divergence_engine.py`) classifies requirement pairs and found
  ZERO strict-rule classes on real data. Neither answered "when a
  rule changes in one jurisdiction, which obligations in other
  jurisdictions does it reach, and by what connection?"
- **New:** `algorithms/xjuris_propagation.py` (571 lines,
  stdlib-only, deterministic): typed-connection reachability. Eight
  connection types (six load-bearing, two non-load-bearing), classes
  `direct` / `indirect` / `potential` / `no-demonstrated-impact` /
  `unknown` / `superseded` (algorithm B's five plus `superseded` for
  repealed instruments), a scope guard (a `shared_standard` link
  carries only the standard's content — a CNSA 2.0 change does not
  directly affect a federal IR 8547 obligation), a proposal guard
  (status `proposed` labels every impact `PREDICTION` with
  `conditional_on_adoption: true`), and `derive_connections()` which
  builds only citation-based links from obligation rows (never
  similarity links). `baseline_similarity()` implements the TF-IDF
  cosine ≥ 0.30 baseline for comparison.
- **Evidence:** `tests/test_xjuris_propagation.py` (15 tests, all
  pass); `benchmarks/datasets/bench_7b_xjuris.json` (hand-derived
  ground truth). Real-data tests: (a) a §6-1-1701 amendment
  propagates direct to CO-SB26189-1702/1704/1705/1706 and indirect
  to CO-SB26189-1703, from the CO rows' own cross-references, while
  the similarity baseline flags none of them; (b) the SB 24-205
  repeal classifies a SB 24-205 obligation as `superseded` with
  SB 26-189 as successor; (c) the Digital Omnibus amendment to AI
  Act Art. 6 / Annex III (Regulation (EU) 2026/1744, adopted —
  verified via the European Parliament briefing EPRS
  BRI(2026)782651, corroborated by Legal 500 and Usercentrics
  summaries) propagates direct to EU-AIA-ART6 and the nine
  high-risk duties, while Arts. 4/5/50/53 are `unknown` (in no
  connection — the stated limitation).
- **Verification:** engine exact class set on the benchmark; baseline
  TF-IDF flags nothing (highest cosine 0.1633): precision 0,
  recall 0, F1 0.
- **Impact:** New capability; no existing behaviour changed.
  Classification: adaptation (see ENHANCEMENTS_7E_G.md §F: the
  propagation concept is named in vendor literature and practised
  commercially; the connection taxonomy, scope/proposal guards and
  `superseded` class are an original implementation).

## Change 3 — New module `algorithms/crypto_migration.py`
- **Original:** No migration-sequencing engine existed. Capability A
  (`pqc_a_dependency.py`) is per-asset and flat; capability B
  (`pqc_b_exposure.py`) ranks by Mosca exposure only; capability G
  (`pqc_g_lifecycle.py`) tracks standard lifecycles. None ordered a
  migration, handled hybrid/legacy/supplier constraints, or measured
  agility — and capability D (agility) and H (supplier readiness)
  were specified-only, blocked on the asset schema and maturity
  model, which now exist.
- **New:** `algorithms/crypto_migration.py` (895 lines, stdlib-only,
  deterministic): transitive dependency chains (Kahn topological
  order, cycles reported not ordered), HNDL via capability B
  (imported, not re-implemented), migration sequencing (dependencies
  first, then risk-model F, then HNDL; legacy-blocked assets
  deferred with containment; deferral propagates to dependents;
  hybrid-first where interop requires), scope-gated replacements
  from the inventory (ML-KEM-768 / ML-DSA-65 general, ML-KEM-1024 /
  ML-DSA-87 NSS-only, SLH-DSA never for NSS, FN-DSA/HQC pending,
  SIKE never-deploy, AES/SHA not-applicable), supplier exposure
  from the asset's own `pqc_support_status` (vendor-asserted, never
  validated), capability D's eight-component agility score (test
  coverage scores 0 with a missing-data flag — the schema has no
  such field), long-term confidentiality against the IR 8547
  2030/2035 gates (planning reference unless federal/NSS scope).
  Reuses `pqc_risk.score_system` unchanged (all six scores A–F
  together, F never without A–E) and `maturity.assess_maturity`.
  `baseline_b_order()` implements the exposure-ranking-only
  baseline for comparison.
- **Evidence:** `tests/test_crypto_migration.py` (14 tests, all
  pass); `benchmarks/datasets/bench_7b_crypto.json` (hand-derived
  ground truth: HNDL margins/scores, replacements, topological
  order, engine sequence, baseline order and violations). Real-data
  tests: every classical algorithm in the 31-row inventory receives
  a final-standard replacement or a documented never-deploy /
  not-applicable verdict; the engine runs over the asset-schema
  template's example row (SYNTHETIC, verdict `vulnerable`).
- **Verification:** baseline order [G-A4, G-A1, G-A2, G-A5, G-A6]
  commits 3 violations (1 dependency — VPN before the TLS service
  it depends on — + 2 legacy-blocked scheduled first); engine order
  [G-A5] commits 0. Two defects found and fixed during this phase
  by the tests (both recorded here, not hidden): (1) substring
  algorithm matching classified ML-DSA as legacy DSA ("dsa" is a
  substring of "ml-dsa") — replaced with exact + prefix matching;
  (2) deferral did not propagate to dependents — added, so a TLS
  service depending on a deferred root CA is itself deferred.
- **Impact:** New capability; no existing behaviour changed.
  Classification: adaptation (see ENHANCEMENTS_7E_G.md §G: CARS
  agility scoring, hybrid-bridge sequencing and Mosca
  prioritisation are established; the combination over this
  package's asset schema is an original implementation).

## Change 4 — New tests (3 files, 46 tests)
- **New:** `tests/test_blindspot_prediction.py` (17 tests),
  `tests/test_xjuris_propagation.py` (15 tests),
  `tests/test_crypto_migration.py` (14 tests). Each file has unit
  tests on small synthetic cases, benchmark tests against its JSON
  dataset (hand-derived ground truth, never copied from engine
  output), and real-data tests over the package's own CSVs.
- **Verification:** 46/46 pass.
- **Impact:** Additive only.

## Change 5 — New benchmark datasets (3 files)
- **New:** `benchmarks/datasets/bench_7b_blindspot.json`,
  `benchmarks/datasets/bench_7b_xjuris.json`,
  `benchmarks/datasets/bench_7b_crypto.json`. All labelled SYNTHETIC
  in-file, with `derivations` and `ground_truth_methodology` stating
  how each expected value was derived by hand. No existing benchmark
  dataset or expected value was altered.
- **Verification:** loaded via `benchmarks.benchutil` in the tests
  above; recorded metrics asserted exactly (E: engine F1 1.0,
  baseline F1 1/6; F: engine exact, baseline F1 0; G: engine 0
  violations, baseline 3).
- **Impact:** Additive only. Harness wiring follows the Pass 7 D/E/F
  precedent (standalone JSON + benchutil tests, not registered in
  `benchmarks/harness.py`, which dispatches over in-memory `Dataset`
  objects); registering the three engines in the harness is left to
  the coordinator.

## Change 6 — New documentation `algorithms/ENHANCEMENTS_7E_G.md`
- **New:** per-engine documentation (579 lines): what each engine
  does, originality assessment with prior-art check, technical
  specification, methodology, intended use, inputs/outputs, baseline
  comparison, failure conditions, benchmark methodology,
  reproducible tests, known limitations, and the
  prediction/hypothesis/fact distinction. Regulatory status claims
  in it follow the `verify_regulatory_status_claims` skill: the
  Digital Omnibus claim (Regulation (EU) 2026/1744, adopted) is
  sourced to the European Parliament briefing EPRS BRI(2026)782651
  with Legal 500 / Usercentrics corroboration; FIPS 203/204/205,
  IR 8547 and CNSA 2.0 facts are the package's own verified facts
  (2026-12-04), restated, not re-asserted from memory.
- **Impact:** Additive only.

## Change 7 — This fragment `PASS72_CHANGES_PHASE7B.md`
- **New:** this file. Every addition as new-file / reason / evidence
  / verification / impact, per the directive.

## Verification (this phase)
- New tests: 46/46 pass.
- Full suite `python3 -m unittest discover -s tests`: **813 tests,
  OK** (latest run). Two earlier runs in this session showed
  failures that did not reproduce: one run reported 9 failures, a
  second reported 1 (`test_security.TestTreeHygiene.
  test_no_dangerous_calls`, which passes in isolation and alongside
  this phase's three test files). The flagged file in that failure
  is `scripts/run_full_suite.py:64: import subprocess` — a file this
  phase never touched, whose import is sanctioned in the test itself
  (the test's own comment: Pass 7.2 Phase 4 design). Note
  `tests/test_security.py` is itself among the 35 concurrently
  changed baseline files below, and the runner's own docstring
  records that the suites are not safe to run in one interpreter
  (which is why the isolated runner exists). The final full-suite
  run is green; the flakiness is recorded here rather than hidden.
  Test-count variation across runs (783/784/813) is also pre-existing
  (dynamic test generation in the monitoring/interface suites).
- Benchmarks harness `python3 -m benchmarks.harness --all`:
  **45 PASS / 0 FAIL / 0 ERROR / 1 INCONCLUSIVE** — unchanged from
  the coordinator's baseline.
- PQC validation `python3 pqc/validation/validate_pqc.py`: **63/63
  pass** (baseline 59/59; the count grew through concurrent work in
  the tree).
- Verify script `python3 scripts/verify_pass4.py`: **149/153**; the
  4 failures are the package-file-inventory and file-count checks
  (260 files in the tree vs the 222-file baseline inventory;
  `missing=[]`). They fail because multiple Phase 7 workers are
  adding files concurrently, not because of this phase: this phase
  added 10 files, all listed among the "unexpected" set, and removed
  none.
- Baseline-hash check against `PASS72_BASELINE_HASHES.json`:
  187/222 baseline files byte-identical, 0 missing, 35 changed.
  The 35 changed files were NOT written by this phase (this phase
  issued no write/edit call against any existing file; its only
  writes are the 10 new files listed here). They include files
  other concurrent tracks are editing (`pqc/hub/self-check-scoring.py`
  — the hub track, which this phase was explicitly told not to
  touch — `pqc/algorithms/pqc_b_exposure.py`,
  `pqc/migration_maturity/maturity.py`, `CHANGELOG.md`,
  `tests/test_security.py`). The coordinator should re-baseline
  before attributing any of those 35 to a phase.

## Open items for the coordinator
1. Register the three engines in `benchmarks/harness.py` (see
   Change 5) or confirm the D/E/F precedent (standalone JSON +
   benchutil tests) is the accepted wiring.
2. Re-baseline `PASS72_BASELINE_HASHES.json` / inventory: the tree
   now holds 260 files vs the 222-file baseline, across several
   concurrent phases.
3. The flaky `test_no_dangerous_calls` failure in full-suite runs
   (passes in isolation) deserves a look by whoever owns
   `tests/test_security.py`, which changed concurrently.
4. Expert/attorney review of the three engines' documentation and
   of the real-data examples (Colorado, Digital Omnibus, CNSA 2.0)
   before any of it is quoted externally.
