# PASS 7.2 — Phase 7a Change Fragment: Enhancements 7A–7D

Date: 2026-12-04. Worker: Phase 7a. Working copy:
`~/workspace/agents/crosswalk-pass7-2/pkg/`.

**These are additions, not modifications.** Every item below is a new
file. No existing algorithm file was modified. No ZIP was touched.
Nothing was pushed or committed. The Pass 7.1 package
(`~/workspace/agents/crosswalk-pass7-1/pkg/`, including `pqc/hub/`)
was not touched.

## New files

### 1. `algorithms/temporal_intelligence.py` — NEW

- **Reason.** The package had no way to say what a requirement *was*,
  *is*, or *will be*: version states, point-in-time reconstruction,
  and change-to-assessment impact were all manual. Directive Phase 7,
  enhancement A.
- **Evidence.** Reads the package's own dated data: the EU Digital
  Omnibus amendment (Reg. (EU) 2026/1744), Colorado SB 24-205
  repeal/replacement by SB 26-189, IR 8547 draft-to-final. Real-data
  run: 102 versioned items, 83 CURRENTLY_REQUIRED / 19
  NOT_YET_EFFECTIVE; Omnibus diff 3 changed_text (ART5, ART6, ART10)
  vs naive baseline 0; Omnibus REASSESS 12, CO repeal REASSESS 47,
  CO stay MONITOR 47, Annex III REVIEW_DATES 76; `as_of` 2026-07-01
  exposes the genuine Colorado gap (neither SB 24-205 nor SB 26-189
  in force on 1 July 2026).
- **Verification.** `tests/test_temporal.py`, 24 tests, all passing.
  Benchmark `bench_7A_temporal.json` (synthetic, hand-derived ground
  truth) passes.
- **Impact.** New capability only. The instrument-EIF rule (version
  `effective_from` = instrument entry into force, not CSV
  Effective_Date) is the load-bearing convention; it is stated in the
  module docstring and in `ENHANCEMENTS_7A_D.md`. Pre-change versions
  carry change notes, not full pre-change texts (the package holds one
  snapshot per requirement).

### 2. `algorithms/evidence_dependency.py` — NEW

- **Reason.** Algorithm 4's blast radius counts reached nodes over
  the whole graph but does not name the reassessment work: which
  assessments are directly vs indirectly affected, which derived
  results move, which findings need re-review. Directive Phase 7,
  enhancement B. Built on `graph/` read-only; no graph file modified.
- **Evidence.** Real-data run on the EUR-Lex consolidated source:
  upstream 0; downstream 110 (18 requirements, 2 source versions, 90
  assessments); reassessment direct 90 / indirect 234 / affected
  324 / unaffected 63; derived results affected 19/19; findings 0;
  broken chains 12 issues (the 6 unmapped requirements, each listed
  twice). Baseline (algorithm 4, same node): 1,587 nodes reached
  (20 confirmed / 1,567 possible) — a different question, not a
  different count of the same thing.
- **Verification.** `tests/test_evidence_dependency.py`, 12 tests,
  all passing, including the hand-counted algorithm 4 baseline on
  the synthetic graph (12 total / 2 confirmed / 10 possible).
  Benchmark `bench_7B_evidence_dependency.json` (synthetic,
  hand-derived ground truth) passes.
- **Impact.** New capability only. DIRECT means the row's Source_URL
  is the changed source's URL; mirror URLs read INDIRECT (no
  canonical source registry exists). Missing edges make "no
  demonstrated impact" silent, not proven — `broken_chains` exists
  to surface that silence.

### 3. `algorithms/contradiction_resolution.py` — NEW

- **Reason.** The Pass 7 contradiction detector finds apparent
  contradictions; nothing resolved them. The naive reading (every
  apparent contradiction is genuine) is wrong on this data: all 6
  real Phase 1 findings are `none_strength_substantive_evidence`,
  LOW. Directive Phase 7, enhancement C. Builds on Phase 1 /
  Algorithm A findings and algorithm 6's duty features; duplicates
  neither.
- **Evidence.** Real-data run: algorithm 6 counts reproduced exactly
  (0 confirmed / 38 potential / 964 apparent / 569 no-conflict);
  1,002 pairs resolved to 394 scheduled / 272 different conduct /
  206 different actor / 130 parallel duties / **0 genuine** / 0
  unresolved; 6 Phase 1 findings all NOT_A_CONTRADICTION; 2 package
  supersession pairs RESOLVED_BY_SUPERSESSION. The 37 → 2 → 0
  false-positive episode during the build (documented in
  `ENHANCEMENTS_7A_D.md`) is the evidence the strict genuine-conflict
  test is strict enough to trust.
- **Verification.** `tests/test_contradiction_resolution.py`, 20
  tests, all passing. Benchmark `bench_7C_contradiction_resolution.json`
  (13 synthetic pairs + 4 findings, hand-derived ground truth)
  passes: naive 13 genuine → resolver 2 genuine (SYN-C9 modality,
  SYN-C12 numeric).
- **Impact.** New capability only. GENUINE_CONFLICT is a candidate
  for human legal confirmation, never a declaration that two laws
  are legally incompatible. UNRESOLVED is a refusal, not a result.
  One fix was made to this new file during testing: `_sentence_about`
  now joins the 15-word window and searches the whole noun phrase,
  so multi-word record nouns ("incident logs") can match; the
  proximity and whole-word guards are unchanged.

### 4. `algorithms/confidence_calibration.py` — NEW

- **Reason.** Nothing measured whether the package's confidence
  bands correspond to actual correctness, and nothing stopped the
  six confidence dimensions being averaged into a misleading single
  score. Directive Phase 7, enhancement D.
- **Evidence.** Real-data run: all six dimensions
  INSUFFICIENT_DATA (only 6 proxy-flagged items; calibration needs
  ≥10 incorrect). Mapping confidence flag rates High 3/238, Medium
  3/149. Detector agreement: Phase 1 flagged 6, all "skipped" by the
  heuristic; heuristic inconsistent total 300; algorithm D flagged
  93/101 requirements (High-band 62/64, Medium 31/31 — Confidence
  does not separate flagged from unflagged). Universal-mean baseline
  hides **12** failures (e.g. CA-FEHA-11016* at 0.5 with two
  dimensions at 0.0); `universal_score()` refuses, always.
- **Verification.** `tests/test_confidence_calibration.py`, 16
  tests, all passing. Benchmark `bench_7D_confidence_calibration.json`
  (154 hand-labelled items, hand-derived tables for every verdict)
  passes.
- **Impact.** New capability only. The headline real-data result is
  a refusal: the package's confidence is unmeasured, and the engine
  says so rather than manufacturing a verdict. ECE and Brier score
  are not computed (no numeric forecasts exist; inventing nominals
  would be arithmetic on a made-up prior).

### 5. `tests/test_temporal.py` — NEW

- **Reason.** Reproducible tests for engine 7A (unit + benchmark +
  real-data), per the directive.
- **Evidence.** 24 tests, all passing (run 2026-12-04).
- **Verification.** `python3 -m unittest tests.test_temporal`.
- **Impact.** Test-only addition.

### 6. `tests/test_evidence_dependency.py` — NEW

- **Reason.** Reproducible tests for engine 7B.
- **Evidence.** 12 tests, all passing.
- **Verification.** `python3 -m unittest tests.test_evidence_dependency`.
- **Impact.** Test-only addition.

### 7. `tests/test_contradiction_resolution.py` — NEW

- **Reason.** Reproducible tests for engine 7C.
- **Evidence.** 20 tests, all passing.
- **Verification.** `python3 -m unittest tests.test_contradiction_resolution`.
- **Impact.** Test-only addition.

### 8. `tests/test_confidence_calibration.py` — NEW

- **Reason.** Reproducible tests for engine 7D.
- **Evidence.** 16 tests, all passing.
- **Verification.** `python3 -m unittest tests.test_confidence_calibration`.
- **Impact.** Test-only addition.

### 9. `benchmarks/datasets/bench_7A_temporal.json` — NEW

- **Reason.** Synthetic benchmark dataset for engine 7A, following
  the D/E/F convention (standalone JSON loaded by tests via
  `benchmarks/benchutil.load_bench_dataset`).
- **Evidence.** 6 synthetic version chains + 4 events + 4 mapping
  rows; hand-derived ground truth (version states, timelines, two
  `as_of` reconstructions, diff + naive baseline, assessment
  impacts) in the file header. Ground truth derived by hand, never
  copied from engine output. Labelled synthetic.
- **Verification.** Asserted by `tests/test_temporal.py`.
- **Impact.** Benchmark-only addition. No existing dataset or
  expected value altered.

### 10. `benchmarks/datasets/bench_7B_evidence_dependency.json` — NEW

- **Reason.** Synthetic benchmark dataset for engine 7B.
- **Evidence.** Hand-built 13-node graph + 3 mapping rows;
  hand-derived ground truth (upstream chain total 7, downstream
  total 5, reassessment 2 direct / 1 indirect / 19 derived,
  1 broken chain, algorithm 4 baseline 12 / 2 / 10 hand-counted
  hop by hop). Labelled synthetic.
- **Verification.** Asserted by `tests/test_evidence_dependency.py`.
- **Impact.** Benchmark-only addition.

### 11. `benchmarks/datasets/bench_7C_contradiction_resolution.json` — NEW

- **Reason.** Synthetic benchmark dataset for engine 7C.
- **Evidence.** 13 synthetic norm pairs exercising every resolution
  rule + 4 Phase 1 findings; hand-derived ground truth (2 genuine:
  SYN-C9 modality, SYN-C12 numeric; naive baseline 13 genuine).
  Labelled synthetic.
- **Verification.** Asserted by `tests/test_contradiction_resolution.py`.
- **Impact.** Benchmark-only addition.

### 12. `benchmarks/datasets/bench_7D_confidence_calibration.json` — NEW

- **Reason.** Synthetic benchmark dataset for engine 7D.
- **Evidence.** 154 hand-labelled items across six dimensions;
  hand-derived reliability tables for every verdict (CALIBRATED /
  OVERCONFIDENT / UNDERCONFIDENT / INSUFFICIENT_DATA ×3) plus a
  universal-mean baseline with exactly one hidden failure (SYN-D4).
  Labelled synthetic.
- **Verification.** Asserted by `tests/test_confidence_calibration.py`.
- **Impact.** Benchmark-only addition.

### 13. `algorithms/ENHANCEMENTS_7A_D.md` — NEW

- **Reason.** The per-engine documentation the directive requires:
  originality assessment with prior-art check, technical spec,
  methodology, intended use, inputs/outputs, baseline comparison,
  failure conditions, benchmark methodology, reproducible tests,
  known limitations — per engine, with facts, hypotheses and
  predictions distinguished.
- **Evidence.** Prior-art searches run 2026-12-04 (LRMoo/FRBRoo,
  bitemporal modelling, Bohner & Arnold change-impact analysis,
  lex superior/specialis/posterior + DDIC, Brier/ECE/proper scoring
  rules). All four engines classified (c) adaptation, NOT novel.
  Includes the engine C 37 → 2 → 0 false-positive episode and the
  engine A as-of bug fix, honestly recorded.
- **Verification.** Read against the four engines and the four test
  files; every number in it is asserted by a test.
- **Impact.** Documentation-only addition.

### 14. `PASS72_CHANGES_PHASE7A.md` — NEW (this file)

- **Reason.** Change fragment for the Phase 7a additions, in the
  required new-file / reason / evidence / verification / impact
  format.
- **Evidence.** Enumerates the 14 new files above.
- **Verification.** File list cross-checked against the working
  copy.
- **Impact.** Documentation-only addition.

## Files NOT modified

- No existing algorithm file was modified (`algorithms/__init__.py`
  untouched — the new modules are imported as submodules and use
  `from . import common`, like the other modules).
- `benchmarks/harness.py` and `benchmarks/datasets.py` untouched:
  harness wiring for 7A–7D is the parent's integration job (the
  benchutil docstring convention: D/E/F-style standalone JSON
  datasets loaded by tests). The four new datasets follow that
  convention.
- `graph/` untouched (read-only input to engine 7B).
- No existing benchmark dataset or expected value altered.
- No ZIP, no Pass 7.1 file, no GitHub push/commit.

## Verification summary (2026-12-04)

| Check | Result |
|---|---|
| New tests (4 files) | **72/72 passing** (24 + 12 + 20 + 16) |
| Benchmark harness | **45 PASS / 0 FAIL / 1 INCONCLUSIVE** (baseline unchanged) |
| PQC validation (`pqc/validation/validate_pqc.py`) | **66/66 passing** (baseline was 59/59; extended by other work, still all passing) |
| `scripts/verify_pass4.py` | 151/153 — 2 failures are doc sweeps ("69-controls", "control-titles") tripped by other phases' files (`CHANGELOG.md`, `pqc/crosswalk/PASS72_PQC_REVIEW_REPORT.md`); none of the flagged text is in any Phase 7a file |
| Full unit suite (`python3 -m unittest discover -s tests`) | **Not stable during this session: the working copy is shared with other Phase 7 workers.** Counts moved between runs (964 → 960 tests) as other workers' files changed; the latest run showed 1 failure in `tests/test_source_verification.py` (a missing-record-file expectation, unrelated to 7A–7D); an earlier run showed 44 errors + 5 failures in `tests/test_algorithm_validation.py` and `test_source_verification.py`. **No failing or erroring test imports any Phase 7a module** (verified by grep); all 72 Phase 7a tests pass in the full run and in isolation. The full-suite numbers need a quiet-copy re-run by the coordinator to be meaningful. |
| Baseline re-check (coordinator's Dec 4 baseline) | verify 153/153 → now 151/153 (see the 2 sweep failures above, not Phase 7a); tests 588/588 → suite has since grown past 588 through other workers' additions and is unstable as above; benchmarks 45/0/1 → confirmed unchanged |

## Open items for the parent / coordinator

1. **Harness wiring for 7A–7D** is the integration job: the four
   datasets are standalone JSON + test-loaded (D/E/F convention);
   `benchmarks/harness.py` / `benchmarks/datasets.py` were
   deliberately not modified.
2. **Full-suite and verify numbers need a quiet-copy re-run.** The
   shared working copy changed under this session (test-file mtimes
   moved during the run; suite count 964 → 960 between runs). The
   Phase 7a contribution is 72/72 green in isolation and in the
   full run; the other failures are in files this phase never
   touched and import none of its modules.
3. **Engine C's genuine-conflict boundary** (whole-word noun within
   15 words of the modal) is the place a future real conflict could
   be missed — flagged in `ENHANCEMENTS_7A_D.md` for expert review.
4. **Engine D's headline is a refusal** (all six dimensions
   INSUFFICIENT_DATA on real data). Any claim that the package's
   confidence "is calibrated" remains unsupported until a correctness
   ground truth exists.
