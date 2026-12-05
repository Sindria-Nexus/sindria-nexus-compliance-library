# Benchmarks — Pass 6, Part 6 + Pass 7, Phase 8

**Status: synthetic results only. No benchmark result in this document
is a claim about real-world accuracy.** See §6.

Run date: 2026-12-04. Python 3.12.3, standard library only, no
network. Reference date for every date-relative verdict: 2026-12-04.
Full run log: `/tmp/benchmark_run.log`; structured results:
`/tmp/benchmarks_full.json` (both outside the package, by design —
no runtime outputs live inside the package).

Reproduce from the package root:

```bash
python3 -m benchmarks.harness --all --json /tmp/benchmarks.json
```

Exit code is 1 when any benchmark fails or errors, 0 otherwise. The
recorded run exits 0: the single failure formerly in §5 was closed in
Pass 7 Phase 1 (see §5).

## 1. What was benchmarked

Twelve synthetic datasets (`benchmarks/datasets.py`), each with a
hand-derived known answer stated in its `ground_truth` (expected value
+ derivation + limits). The datasets are small in-memory graphs and
CSV-like rows; nothing here is real legal data and no dataset edits
the package's real CSVs or graph. Pass 7 adds six further datasets
(`benchmarks/datasets/bench_*.json`, one per Algorithm A–F) with the
same ground-truth discipline; they are measured in their test files
(see §7), not by the harness.

| Dataset | Scenario | Size | What it tests |
|---|---|---|---|
| `identical-frameworks` | (a) | 6 reqs, 10 mappings | Identical frameworks: divergence must be 0 |
| `overlapping-frameworks` | (b) | 6 reqs, 8 mappings | Partial overlap, hand-computed Jaccard |
| `conflicting-dates` | (c) | 2 reqs, 2 mappings | Same duty, two Effective_Dates (+ Notes disagreeing with one) |
| `outdated-source` | (d) | 1 req, 1 mapping | Snapshot 398 days old vs 365-day threshold |
| `superseded-provision` | (e) | 2 reqs, 3 mappings | SUPERSEDES edge must be followed |
| `circular-dependency` | (f) | 3 reqs, 3 mappings | 3-node SUPERSEDES cycle: detect + terminate |
| `missing-evidence` | (g) | 1 req, 1 mapping | Partial mapping, empty Evidence_Examples |
| `unsupported-mapping` | (h) | 1 req, 1 mapping | Gap/Rationale contradict Partial strength |
| `large-graph-1x` | (i) | 100 reqs, 1,906 edges | Runtime at ~1x the real graph's edges |
| `large-graph-3x` | (i) | 200 reqs, 5,606 edges | Runtime at ~3x |
| `large-graph-10x` | (i) | 400 reqs, 18,806 edges | Runtime at ~10x |
| `empty-graph` | adversarial | 0 reqs, 0 edges | Harness must never pass on empty input |

## 2. Method

* **Ground truth is derived by hand** from the dataset construction
  and each algorithm's documented rules — never by running the
  algorithm and copying its output. Where a value is computed (a
  Jaccard, a set-cover optimum), the derivation shows the sets and
  the arithmetic (`benchmarks/datasets.py`, per-dataset
  `ground_truth`).
* **The harness** (`benchmarks/harness.py`) runs a named algorithm
  over a named dataset with injected synthetic inputs (graph dict /
  row lists; a synthetic package root in a temp dir for algorithm 9)
  and compares each metric's observed value against the expected
  value. A dataset with missing/empty ground truth, an unknown
  metric, or an unknown algorithm raises `DatasetError` loudly; an
  algorithm that raises is reported as ERROR with the exception text;
  an empty dataset is INCONCLUSIVE for every metric — nothing may
  pass vacuously.
* **Metrics** (`benchmarks/metrics.py`) are only metrics with
  defensible ground truth: exact match, sorted-list / dict equality,
  subset inclusion, precision/recall as exact fractions over known
  sets, exact set-cover optimum by brute-force enumeration (refuses
  inputs too large to enumerate), the Chvatal harmonic bound for
  greedy set cover, and a wall-clock completion budget (120 s).
  No probabilities, no confidence percentages, no scores.
* **Counts.** 46 benchmark specs evaluated (12 datasets × their
  applicable algorithms): **45 PASS, 0 FAIL, 0 ERROR,
  1 INCONCLUSIVE**. 73 individual metrics: **73 PASS, 0 FAIL**.

## 3. Per-algorithm results (synthetic only)

"Result" is the harness status for that algorithm's benchmark(s) on
the listed dataset(s). Runtimes are wall-clock seconds on the
benchmark machine, this run.

| Algorithm | Dataset(s) | Key observed values (expected) | Result |
|---|---|---|---|
| 1 Obligation Dependency Engine | identical-frameworks | degrees {A1:2, A2:2, A3:1} ×2; sole-Partial {CA-SYN-A3, EU-SYN-A3}; uncovered []; articulation {iso-9.1, iso-A.5.1} | PASS |
| 1 | overlapping-frameworks | sole-Partial {CA-SYN-B2, EU-SYN-B1}; uncovered {CA-SYN-B3, EU-SYN-B3} | PASS |
| 1 | superseded-provision | sole-Partial {CA-SYN-E1}; articulation {CA-SYN-E2, iso-A.5.1} | PASS |
| 1 | circular-dependency | sole-Partial all three; terminates | PASS |
| 1 | large-graph 1x / 3x / 10x | Partial edges 1,400 / 4,600 / 16,800; runtime 0.208 s / 0.892 s / 5.136 s (budget 120 s) | PASS |
| 2 Regulatory Divergence Intelligence | identical-frameworks | Jaccard (all) 1.0, (Partial) 1.0, RDI_presence 0.0, max TF-IDF cosine 1.0 | PASS |
| 2 | overlapping-frameworks | Jaccard (all) 0.6 (3/5), (Partial) 0.5 (2/4), RDI_presence 0.4 | PASS |
| 2 | conflicting-dates | medians CA 2027-01-01 / EU 2026-01-01, delta −365 days | PASS |
| 3 Evidence Sufficiency Intelligence | missing-evidence | relevance UNKNOWN, overlap 0.0 | PASS |
| 3 | unsupported-mapping | relevance SUPPORTED (overlap 0.5) — passes the contradictory row | PASS* |
| 4 Regulatory Change Blast Radius | superseded-provision | CA-SYN-E2 in CONFIRMED (hop 1), via exactly [SUPERSEDES] | PASS |
| 4 | circular-dependency | F2, F3 CONFIRMED; terminates (no loop) | PASS |
| 4 | large-graph 1x / 3x / 10x | runtime 0.006 s / 0.016 s / 0.064 s (budget 120 s) | PASS |
| 5 Regulatory Uncertainty Propagation | missing-evidence | evidence label PARTIAL | PASS† |
| 5 | unsupported-mapping | mapping label PARTIAL | PASS* |
| 6 Obligation Collision Detection | conflicting-dates | 1 contradictory-dates note (CA-SYN-C1); 0 confirmed, 0 potential conflicts | PASS |
| 7 Regulatory Volatility Forecasting | conflicting-dates | points CA 1 (phase-in) vs EU 0 | PASS‡ |
| 7 | outdated-source | points 1; factor "last verification 398 days ago (>180d)" | PASS |
| 8 Compliance Control Survivability | identical-frameworks | controls scored 3 | PASS |
| 9 Regulatory Source Integrity Engine | outdated-source | `syn-old-statute` OUTDATED; 1 outdated_version issue | PASS |
| 10 Cross-Jurisdictional Coverage Optimizer | identical-frameworks | plain greedy 2, brute-force optimum 2, within harmonic bound (H_4 × 2 = 4.17) | PASS |
| 10 | overlapping-frameworks | plain greedy 2, brute-force optimum 2, within harmonic bound (H_2 × 2 = 3) | PASS |
| claim-evidence heuristic | missing-evidence | label "inconsistent" (empty evidence text) | PASS |
| claim-evidence heuristic | unsupported-mapping | label "consistent" (overlap 0.5) — passes the contradictory row | PASS* |
| graph.validate | all 11 non-empty datasets | 0 errors | PASS |
| graph.detect_cycles | superseded-provision; circular-dependency; large 1x/3x/10x | 0 cycles; 1 cycle {F1, F2, F3}; 0 / 0 / 0 cycles | PASS |

\* PASS means the algorithm behaved exactly as its documented rule
says it should — including passing a row that a human would flag.
On dataset (h) the three PASSes were, in Pass 6, themselves evidence
of the coverage failure in §5: the keyword-based checks cannot see a
Gap/strength contradiction. The contradiction detector added in Pass
7 Phase 1 (see §5) is the check that does see it.

† Algorithm 5's evidence label on dataset (g) is PARTIAL, unchanged
by the empty Evidence_Examples: its evidence stage reuses algorithm 3
existence/recency only and never reads evidence text. Recorded as a
limitation, not a detection (§5).

‡ Algorithm 7 on dataset (c) differentiates the two rows by
phase-in proximity (1 vs 0 points) but emits no conflict flag. Only
algorithm 6's date-quality note surfaces the date conflict (§5).

## 4. Runtime curve (scenario i)

| Graph | Total edges | Alg 1 (Brandes) | Alg 4 (propagate) | detect_cycles | validate |
|---|---|---|---|---|---|
| 1x (100 reqs) | 1,906 | 0.208 s | 0.006 s | 0.001 s | 0.004 s |
| 3x (200 reqs) | 5,606 | 0.892 s | 0.016 s | 0.003 s | 0.014 s |
| 10x (400 reqs) | 18,806 | 5.136 s | 0.064 s | 0.009 s | 0.087 s |

The Pass 6 (v1) graph has 1,887 edges, so the ladder is 1.01x / 2.97x /
9.96x its edge count (the schema-v2 graph has 2,841 edges; the ladder
was calibrated against v1 and is unchanged). Algorithm 1 grows 4.3x
then 5.8x while edges grow 2.9x then 3.4x — superlinear, consistent
with its documented O(VE) Brandes cost (both V and E grow here); the
other traversals
stay near-linear. All runs complete far inside the 120 s budget.
Caveats: the large graphs omit `EVIDENCED_BY` edges (they measure
traversal/centrality scaling, not a replica workload); seconds are
machine-dependent and vary run to run (repeat runs of algorithm 1
measured 0.194–0.208 s, 0.829–0.892 s, 5.054–5.144 s); the curve
across sizes is the signal, not any single number. Algorithms 8 and
10 were not run at 1x/3x/10x — they are O(R) row scans and were not
part of the scaling question.

## 5. Failed / inconclusive benchmarks — listed honestly

### CLOSED in Pass 7 Phase 1 — `unsupported-mapping` / `gap_contradiction_flagged`

This benchmark FAILED in Pass 6 and is now closed. The Pass 6 record
is kept here because the failure was honest, not tuned away.

* **Expected:** True (at least one algorithm flags a Partial row
  whose Gap/Rationale contradict its strength).
* **Observed in Pass 6:** False.
* **Exact reason (Pass 6):** no algorithm in the suite read
  `Gap`/`Rationale` against `Match_Strength`. The coverage check ran
  all 11 injectable algorithms over the dataset (algorithm 9 excluded
  with its reason: it reads package files, not injected rows); every
  one completed without emitting a contradiction flag. The row's
  Evidence_Examples shares keywords with the requirement on purpose,
  so the keyword-overlap checks pass it: claim-evidence "consistent"
  (overlap 0.5), algorithm 3 relevance SUPPORTED (overlap 0.5),
  algorithm 5 mapping label PARTIAL.
* **What it meant:** a mapping row could state, in its own Gap, that
  its control addresses nothing, while carrying Partial strength —
  and nothing in the suite would notice. This was a coverage gap in
  the algorithms as built, not a dataset error. Whether any real row
  actually contradicts its strength needs a human read of the real
  rows; this benchmark cannot say that.
* **Closure (Pass 7 Phase 1):** the Gap/Strength Contradiction
  Detector (`algorithms/contradiction.py`) now reads Gap, Rationale,
  Evidence_Examples, and Source references against Match_Strength
  with deterministic lexical rules, and the harness coverage check
  runs it. Observed is now True; the benchmark PASSES and the full
  run exits 0. The three keyword-based PASSes above are unchanged —
  they still cannot see a Gap/strength contradiction — so the
  detector is the only flagging path. On the real CSVs the detector
  reports 6 findings, all `none_strength_substantive_evidence`;
  findings are review items, not errors (see the module docstring).
* **Harness exit code reflects it:** the full run exits 0.

### INCONCLUSIVE — `empty-graph`

* The empty dataset (no rows, no graph nodes) is INCONCLUSIVE by
  harness rule: with no input there is no signal, so nothing may
  pass vacuously. This is the designed outcome, not a failure; it
  does not affect the exit code.

### Limitations recorded (not failures)

* **Algorithm 1 does not read `SUPERSEDES` edges.** It works on the
  Partial-mapping bipartite graph only, so dataset (e) has no
  supersession metric for algorithm 1. Documented coverage gap.
* **Algorithm 7 does not detect date conflicts** (dataset (c) ‡).
* **Algorithm 5 does not detect missing evidence** (dataset (g) †).
* **Algorithm 9 was not run inside the gap-contradiction check**
  (file-based inputs; see above).
* **Algorithm 2's `RDI_strength` is unimplemented** (blocked: no
  defined per-(control, framework) strength aggregation). No metric
  was defined for it, and none is claimed.
* **The (f) cycle uses `SUPERSEDES`, not `DEPENDS_ON`.** The schema's
  allowed triples permit no requirement → requirement `DEPENDS_ON`
  edge, so a `DEPENDS_ON` cycle between requirements would fail
  `graph.validate()` (asserted by a unit test). The benchmark tests
  cycle detection and termination, which is what the scenario
  requires.
* **Two hand derivations were corrected by the benchmark runs.** The
  first articulation-point derivations for datasets (a) and (e) each
  missed one cut: removing `iso-9.1` isolates the {CA-SYN-A2,
  EU-SYN-A2, iso-A.7.5} trio in (a), and removing `CA-SYN-E2`
  isolates `iso-A.7.5` in (e). The algorithm outputs exposed the
  errors; the derivations in `benchmarks/datasets.py` were corrected
  with the reasoning stated. The dataset constructions were not
  changed, and no algorithm was tuned.

## 6. What these results do NOT say

**No benchmark result in this document is a claim about real-world
accuracy.**

* A synthetic PASS means the algorithm implements its stated rule
  correctly on a known, hand-built input. It does not mean the rule
  is right about the law, about the real data, or about any real
  requirement, control, or source.
* The real data (101 requirements, 387 mappings) has **no ground
  truth** for any of these algorithms: there is no independent list
  of which requirements truly conflict, which controls truly survive
  a change, or which sources are truly outdated. Precision, recall,
  and exact-match figures here are over known synthetic sets only.
* The large-graph runtimes are measurements on this machine, of
  synthetic graphs whose edge mix differs from the real graph's.
  They show the algorithms terminate and how their runtimes grow
  with size; they say nothing about correctness at scale.
* The failed benchmark on dataset (h) is a statement about the
  algorithm suite as built. It does not say any real row contradicts
  its strength.
* The only real-world checks are the existing verification scripts
  (`scripts/verify_pass4.py`, the audit scripts, the monitoring
  checks) and human review — in particular attorney review before
  any compliance claim. Nothing in this document changes that, and
  nothing here should be quoted as evidence of legal compliance.

## 7. Pass 7 algorithm benchmarks (A–F) — synthetic and curated, not harness-run

Each Algorithm A–F ships a benchmark dataset
(`benchmarks/datasets/bench_*.json`) with hand-derived ground truth
and a measured result in its test file. They are NOT run by the
harness: each benchmark has a different API and ground-truth shape,
and forcing them through the harness case format would have required
rewriting the datasets. The harness still reports 45 PASS / 0 FAIL /
1 INCONCLUSIVE over its own 46 specs (§2); the figures below are
measured the same way (exact values against known answers, no tuning)
and are recorded in full in
[PASS7_BENCHMARK_REPORT.md](PASS7_BENCHMARK_REPORT.md). The
harness extension is proposed future work (ROADMAP F-16), not hidden.
Nothing here is a claim about real-world accuracy (§6 applies to this
section too).

| Algorithm | Dataset | Ground truth | Measured result | Baseline comparison |
|---|---|---|---|---|
| A Contradiction Intelligence | `bench_A_contradiction.json` | Hand-built rows with known contradiction kinds | P/R/F1 1/1/1 | Phase 1 baseline F1 1/2 |
| B Change Propagation | `bench_B_change_propagation.json` | Hand-built graph with known propagation classes | 11/11 exact | — (no prior engine) |
| C Cross-Jurisdictional Divergence | `bench_C_divergence.json` | Hand-built requirement pairs with known classes | 7/7 exact; binary aligned F1 1/1 | Naive cosine-similarity baseline F1 2/5 |
| D Evidence Integrity and Confidence | `bench_D_evidence_integrity.json` | Hand-built rows with known component scores and flag state | Flag P/R/F1 1.000 | — (no prior engine) |
| E Blind Spot Discovery | `bench_E_blind_spot.json` | Hand-built coverage gaps with known categories and CONFIRMED/HYPOTHESIS state | P/R/F1 1.000 | — (no prior engine) |
| F Adversarial Crosswalk Validation | `bench_F_adversarial.json` | 18 adversarial fixtures with expected caught/missed verdicts | 18/18 match; P/R/F1 1.000 | — (no prior engine) |

Real-data results (for context, not accuracy claims): A reports 6
findings on the 387 real rows (all LOW); B classifies 1,583 candidates
for the CA-SB53-22757-12 provision change; C finds zero strict-rule
classes across 3,436 real pairs (max real cross-framework cosine
0.2683); D gives a package evidence-quality composite of 0.676 with
93/101 requirements flagged; E reports 447 CONFIRMED + 10 HYPOTHESIS
findings; F matches 18/18 fixtures with 3 known misses by design
(keyword similarity, jurisdictional attribution, ambiguous
terminology). Execution times are wall-clock seconds on the benchmark
machine and vary run to run; the signal is that every benchmark
completes far inside the 120 s budget and terminates deterministically.
