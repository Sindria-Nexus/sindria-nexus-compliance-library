# Pass 7 Benchmark Report

> **NOT YET ATTORNEY-REVIEWED.** This is a public crosswalk, not legal advice.

Every benchmark result in Pass 7: the harness (Pass 6 algorithms, including the closed F-3), and the six new Algorithm A–F benchmarks with baselines, datasets, ground-truth methodology, precision/recall/F1/FP/FN, execution time, and limitations. **No benchmark result in this document is a claim about real-world accuracy.** A synthetic PASS means the algorithm implements its stated rule correctly on a known, hand-built input. It does not mean the rule is right about the law, about the real data, or about any real requirement, control, or source. The real data (101 requirements, 387 mappings) has **no ground truth** for any of these algorithms.

## 1. The harness — Pass 6 algorithms (F-3 closed)

- **Result:** 46 specs: **45 PASS / 0 FAIL / 1 INCONCLUSIVE**; 73 metrics: **73 PASS / 0 FAIL**. Exit code 0.
- **What changed in Pass 7:** nothing in the harness datasets or expected values changed. The one FAIL in Pass 6 (`unsupported-mapping` / `gap_contradiction_flagged`, F-3) now passes because the capability exists: `algorithms/contradiction.py` (Phase 1) reads Gap/Rationale against Match_Strength. The `continue-on-error` carve-out is removed from ci.yml, so the harness result is blocking in CI.
- **The INCONCLUSIVE** is `empty-graph`, by harness rule: with no input there is no signal, so nothing may pass vacuously. Designed outcome, not a failure; it does not affect the exit code.
- **Full detail** (datasets, derivations, per-spec results, the corrected articulation-point derivations, and the §6 "what these results do NOT say" statement): [BENCHMARKS.md](BENCHMARKS.md) and [benchmarks/README.md](benchmarks/README.md). The ladder figures there are labelled as calibrated against the Pass 6 (v1) graph (1,887 edges; the v2 graph has 2,841 edges) — the algorithms' rules did not change, so the ladder stands, but the calibration graph is the v1 graph and the label says so.

## 2. Why Algorithms A–F are not harness-run

Each A–F benchmark has a different API and ground-truth shape (per-row contradiction kinds; graph propagation classes; requirement-pair divergence classes; component scores with a flag threshold; seven-category gap inventories; adversarial caught/missed verdicts). Forcing them through the harness case format would have required rewriting the datasets. Instead each benchmark is measured in its test file against its dataset, with the same discipline: exact values against known answers, no tuning. The harness extension is proposed future work (ROADMAP F-16), not hidden. The figures below are the measured results.

## 3. Datasets — descriptions and provenance

All six datasets are **synthetic and hand-built** (`benchmarks/datasets/bench_*.json`). They are labelled synthetic in [BENCHMARKS.md](BENCHMARKS.md) §7, in `benchmarks/README.md`, and here. No dataset contains real legal data, and no dataset edits the package's real CSVs or graph. The loader is `benchmarks/benchutil.py` (with `load_bench_dataset`, `f1_score`, `classification_report`, `synthetic_graph`).

| Dataset | Size | Contents | Provenance |
|---|---|---|---|
| `bench_A_contradiction.json` | Hand-built rows | Mapping rows with known contradiction kinds (None with partial-help prose; Partial with total-denial prose; evidence against verdict; Gap/Rationale disagreement; overstated equivalence) | Curated by the Algorithm A builder; ground truth written before the detector was run |
| `bench_B_change_propagation.json` | Hand-built graph | Small graph with known propagation classes for a given change | Curated by the Algorithm B builder; expected classes derived by hand from the graph |
| `bench_C_divergence.json` | Hand-built requirement pairs | Requirement pairs with known divergence classes, plus a naive cosine-similarity baseline | Curated by the Algorithm C builder; classes assigned by the ordered rules, verified by hand |
| `bench_D_evidence_integrity.json` | Hand-built rows | Rows with known component scores and known flag state | Curated by the Algorithm D builder; component scores computed by hand from the stated weighting |
| `bench_E_blind_spot.json` | Hand-built coverage gaps | Gaps with known categories and known CONFIRMED / HYPOTHESIS state | Curated by the Algorithm E builder |
| `bench_F_adversarial.json` | 18 fixtures | Adversarial cases across the 9 case types, with expected caught/missed verdicts | Curated by the Algorithm F builder; expected verdicts written before the detectors were run |

**Ground-truth methodology.** For every dataset, the expected value was derived by hand from the dataset's own construction (the rule applied to the input, worked out on paper) and written into the dataset before the algorithm was run against it. Where a hand derivation was wrong, the algorithm output exposed it and the derivation was corrected with the reasoning stated (the Pass 6 precedent: the articulation-point derivations for datasets (a) and (e)). No dataset construction was changed and no algorithm was tuned to fit a dataset.

## 4. Results — baseline vs Pass 7

Precision (P), recall (R), and F1 are over the dataset's known answers. FP/FN are counts of false positives / false negatives against the ground truth. "Exact" means every expected value matched (FP = 0, FN = 0).

| Algorithm | Baseline | Pass 7 result | P | R | F1 | FP | FN |
|---|---|---|---|---|---|---|---|
| A Contradiction Intelligence | Phase 1 detector: F1 1/2 | Benchmark P/R/F1 **1/1/1** | 1 | 1 | 1 | 0 | 0 |
| B Change Propagation | None (no prior engine) | **11/11 exact** | 1 | 1 | 1 | 0 | 0 |
| C Cross-Jurisdictional Divergence | Naive cosine-similarity baseline: F1 2/5 | **7/7 exact**; binary aligned F1 **1/1** | 1 | 1 | 1 | 0 | 0 |
| D Evidence Integrity and Confidence | None (no prior engine) | Flag P/R/F1 **1.000** | 1.000 | 1.000 | 1.000 | 0 | 0 |
| E Blind Spot Discovery | None (no prior engine) | P/R/F1 **1.000** | 1.000 | 1.000 | 1.000 | 0 | 0 |
| F Adversarial Crosswalk Validation | None (no prior engine) | **18/18 fixtures match**; P/R/F1 **1.000** | 1.000 | 1.000 | 1.000 | 0 | 0 |

**How to read the baselines.** Algorithm A's baseline is the Phase 1 detector measured on the same dataset (F1 1/2): the extension (cross-row detection and the reporting layer) is what closes the gap. Algorithm C's baseline is the naive approach the engine replaces — TF-IDF cosine similarity alone, thresholded — which scores F1 2/5 on the same pairs: the measurement of why similarity alone is not alignment. Algorithms B, D, E, and F have no baseline because no prior engine existed in the package; their "baseline" is the absence of the capability, and the result is the capability working correctly on known inputs.

**Real-data results (for context, not accuracy claims).** A: 6 findings on 387 rows (all LOW). B: CA-SB53-22757-12 provision change → 88 direct / 854 indirect / 635 potential / 0 no-demonstrated / 6 unknown, 1,583 candidates. C: 3,436 pairs, zero strict-rule classes, max real cosine 0.2683. D: package composite 0.676, 93/101 flagged. E: 447 CONFIRMED + 10 HYPOTHESIS. F: 18/18 fixtures, 3 known misses by design. These are measurements of the algorithms running on the real data; they are not validated against any ground truth, because none exists.

## 5. Execution time

Wall-clock seconds on the benchmark machine (this VM, 4 December 2026), measured by running each test file once. The figures include the test-file overhead (imports, fixture setup, and the non-benchmark tests in the same file), so they are upper bounds on the benchmark itself. Runtimes vary run to run; the signal is that every benchmark completes far inside the 120 s budget and terminates deterministically.

| Test file | Tests | Wall time | What it covers |
|---|---|---|---|
| `tests/test_algorithms_a.py` | 47 | 1.99 s | Algorithm A benchmark + unit tests |
| `tests/test_algorithms_b.py` | 39 | 0.92 s | Algorithm B benchmark + unit tests |
| `tests/test_algorithms_c.py` | 31 | 2.43 s | Algorithms A (extension), B, and C benchmarks + unit tests |
| `tests/test_algorithms_def.py` | 36 | 2.03 s | Algorithms D, E, and F benchmarks + unit tests |
| `tests/test_contradiction.py` | 30 | 1.59 s | Phase 1 detector (F-3 fix) + unit tests |
| `tests/test_benchmarks.py` | 49 | 1.76 s | Harness (46 specs, 73 metrics) |
| Full suite (all 11 files) | 536 | 34.2 s | Everything, online run |

## 6. The Algorithm A false-positive episode (recorded, not hidden)

The first version of the extended detector fired **48 false positives** on the real data, almost all on scoping language — phrases such as "does not apply to…", "limited to…", and "only where…" that describe a requirement's scope, not a contradiction with its verdict. The rules were tightened (scoping phrases are now excluded from the contradiction patterns), and the real-data finding count fell to 6. The episode is recorded here because it is the honest calibration story: the detector is lexical, and lexical rules over legal prose will fire on scope language unless the patterns are written to exclude it. The tightened rules are the ones measured in §4.

## 7. What these results do NOT say

- A synthetic PASS means the algorithm implements its stated rule correctly on a known, hand-built input. It does not mean the rule is right about the law, about the real data, or about any real requirement, control, or source.
- The real data has no ground truth for any of these algorithms. The real-data figures in §4 are measurements, not validated accuracy.
- The runtimes in §5 are measurements on this machine. They show the algorithms terminate and how long they take on small inputs; they say nothing about correctness at scale.
- No synthetic data in this report is presented as real-world accuracy. The datasets are labelled synthetic in §3, in BENCHMARKS.md, and in benchmarks/README.md.
- The only real-world checks are the existing verification scripts (`scripts/verify_pass4.py`, the audit scripts, the monitoring checks) and human review — in particular attorney review before any compliance claim. Nothing in this document changes that, and nothing here should be quoted as evidence of legal compliance.

## 8. Limitations and open work

- **Harness extension (ROADMAP F-16).** The harness does not run the A–F benchmarks. Extending it means unifying six different ground-truth shapes into the harness case format without rewriting the datasets; until that is done, the A–F figures live in their test files.
- **Small datasets.** The A–F datasets are hand-built and small (the largest is the 18-fixture adversarial set). A perfect score on a small hand-built set is a correctness check on the rule, not evidence of robustness.
- **Algorithm C calibration.** Zero strict-rule classes fire on the real data (see §4). The engine is conservative by design, and the real data does not carry the structured input the strict rules need. That is a limitation of the data, recorded as a finding — not a verdict about the frameworks.
- **Algorithm D weights.** The eight component weights are the builder's judgement, published in the module, not calibrated against any external standard. The composite moves if the weights move.
- **Algorithm F coverage.** 18 fixtures across 9 types, once or twice each. The three known misses (keyword similarity, jurisdictional attribution, ambiguous terminology) are the honest boundary of the current detectors.
- **No incomparable comparisons.** The baselines in §4 are measured on the same datasets as the Pass 7 results. No figure in this report compares a Pass 7 algorithm against a number measured on different data.
