# Benchmarks — Pass 6, Part 6

Synthetic datasets with known answers, an evaluation harness, and
metrics with defensible ground truth, for the ten Part 3 algorithms
plus the claim-evidence heuristic. Standard library only, no network,
deterministic (fixed reference date 2026-12-04).

## What each dataset tests

| Dataset | Scenario | What it tests | Known answer (ground truth) |
|---|---|---|---|
| `identical-frameworks` | (a) | Two frameworks with identical requirement texts and identical ISO-item structure | Scope Jaccard (all) 1.0, (Partial) 1.0, RDI_presence 0.0, max TF-IDF cosine 1.0; degrees {A1:2, A2:2, A3:1} per framework; sole-Partial {CA-SYN-A3, EU-SYN-A3}; uncovered none; articulation points {iso-9.1, iso-A.5.1}; controls scored 3; plain greedy 2 = exact optimum 2 |
| `overlapping-frameworks` | (b) | Partial overlap with a hand-computed Jaccard | Jaccard (all) 0.6 (3/5), (Partial) 0.5 (2/4), RDI_presence 0.4; sole-Partial {CA-SYN-B2, EU-SYN-B1}; uncovered {CA-SYN-B3, EU-SYN-B3}; plain greedy 2 = optimum 2 |
| `conflicting-dates` | (c) | Same five-year retention duty, two different Effective_Dates; the CA row's Notes state 2026-01-01 against Effective_Date 2027-01-01 | Algorithm 6: exactly 1 contradictory-dates note (CA-SYN-C1), 0 confirmed and 0 potential conflicts; algorithm 2: medians 2027-01-01 vs 2026-01-01, delta −365 days; algorithm 7: points CA 1 (phase-in) vs EU 0 |
| `outdated-source` | (d) | A mapping snapshotted 2025-11-01, 398 days before the reference date | Algorithm 9: source `syn-old-statute` OUTDATED, 1 outdated_version issue (365-day statute threshold); algorithm 7: 1 point, factor "last verification 398 days ago (>180d)" |
| `superseded-provision` | (e) | CA-SYN-E2 SUPERSEDES CA-SYN-E1 | Algorithm 4 (change E1, provision): E2 in CONFIRMED hop-1 set via exactly [SUPERSEDES]; 0 cycles |
| `circular-dependency` | (f) | Three-node SUPERSEDES cycle F1 → F2 → F3 → F1 | `detect_cycles`: exactly 1 cycle, members {F1, F2, F3}; algorithm 4 from F1 terminates with F2, F3 CONFIRMED; algorithm 1 terminates (sole-Partial all three) |
| `missing-evidence` | (g) | A Partial mapping with empty Evidence_Examples | Algorithm 3: relevance UNKNOWN, overlap 0.0; claim-evidence: "inconsistent" (empty evidence text); algorithm 5: evidence label PARTIAL — unchanged by the missing evidence (recorded limitation, not a detection) |
| `unsupported-mapping` | (h) | A Partial mapping whose Gap/Rationale state the control addresses nothing | Claim-evidence: "consistent" (keyword overlap 0.5 meets the threshold); algorithm 3: relevance SUPPORTED; algorithm 5: label PARTIAL — and the Gap/Strength Contradiction Detector (Pass 7 Phase 1) flags the row, so **this benchmark PASSES** (it FAILED in Pass 6, when no algorithm read Gap/Rationale — see BENCHMARKS.md §5) |
| `large-graph-1x` / `3x` / `10x` | (i) | Synthetic graphs at ~1x / ~3x / ~10x the Pass 6 (v1) graph's edge count (1,906 / 5,606 / 18,806 edges vs 1,887 real in v1; the schema-v2 graph has 2,841 edges) | Ground truth is the runtime curve, not a correctness value: each run must complete within 120 s; algorithm 1 partial-edge counts 1,400 / 4,600 / 16,800; 0 cycles |
| `empty-graph` | adversarial | Empty graph, no rows | Harness rule: INCONCLUSIVE, never a pass — there is no signal |

### Design notes worth knowing

* **The (f) cycle uses SUPERSEDES, not DEPENDS_ON.** The schema's
  allowed triples (`graph/schema.py` `ALLOWED_EDGES`) permit no
  requirement → requirement `DEPENDS_ON` edge, so a `DEPENDS_ON`
  cycle between requirements would fail `graph.validate()`. The cycle
  is therefore expressed with `SUPERSEDES`, the schema's
  requirement → requirement succession edge. A unit test in
  `tests/test_benchmarks.py` asserts that `validate()` rejects a
  requirement → requirement `DEPENDS_ON` edge, so the choice is
  grounded, not a workaround. The benchmark tests cycle detection and
  termination, which is what the scenario requires.
* **Algorithm 1 does not read `SUPERSEDES` edges.** It works on the
  Partial-mapping bipartite graph only, so dataset (e) has no
  supersession metric for algorithm 1. That is a documented coverage
  gap, not a dataset error.
* **Only the contradiction detector reads `Gap`/`Rationale` against
  `Match_Strength`.** Dataset (h) proves the keyword-based checks
  cannot see a Gap/strength contradiction: the contradictory row
  passes every one of them. The Gap/Strength Contradiction Detector
  (`algorithms/contradiction.py`, Pass 7 Phase 1) flags the row, so
  the cross-algorithm coverage metric passes. In Pass 6 no algorithm
  read Gap/Rationale against Match_Strength and the metric failed.
  See `BENCHMARKS.md` §5.
* **Algorithm 7 differentiates dates; it does not detect date
  conflicts.** On dataset (c) it scores the two rows differently
  (phase-in proximity) but emits no conflict flag. Only algorithm 6's
  date-quality note surfaces the conflict.
* **Algorithm 5 does not detect missing evidence.** On dataset (g)
  its evidence label is PARTIAL, unchanged by the empty
  `Evidence_Examples`, because its evidence stage reuses algorithm 3
  existence/recency only.
* **Two hand derivations were corrected by the benchmark runs.**
  The first articulation-point derivations for datasets (a) and (e)
  each missed one cut (removing `iso-9.1` isolates the A2/A.7.5 trio
  in (a); removing `CA-SYN-E2` isolates `iso-A.7.5` in (e)). The
  algorithm outputs exposed the errors; the derivations in
  `datasets.py` were corrected with the reasoning stated. The dataset
  constructions were not changed.
* **The large graphs omit `EVIDENCED_BY` edges.** They measure
  traversal/centrality scaling, not a replica workload; the edge mix
  differs from the real graph's, and the runtime curve is the
  measurement.

## How to run the harness

From the package root:

```bash
python3 -m benchmarks.harness --list
python3 -m benchmarks.harness --dataset conflicting-dates
python3 -m benchmarks.harness --dataset identical-frameworks --algorithm 2
python3 -m benchmarks.harness --all --json /tmp/benchmarks.json
```

Exit code: 0 when no benchmark FAILs or ERRORs (INCONCLUSIVE and
NOT_APPLICABLE do not fail the run); 1 when at least one benchmark
fails or errors; 2 on a usage or dataset-configuration error
(unknown dataset/algorithm, missing or corrupt ground truth).

The harness never writes inside the package. `--json` writes only to
the path you give it (use `/tmp/`). Algorithm 9's synthetic package
roots are built in a temporary directory and deleted after the run.

## Metrics (`benchmarks/metrics.py`)

Only metrics with defensible ground truth on synthetic data:

* `exact_match` — a hand-derived number (Jaccard, count, day delta).
* `list_match` / `dict_match` — exact set/dict equality (flagged ids,
  per-requirement degrees/points/labels).
* `subset_contains` — required elements present (a superseded node
  must be in the blast-radius set; extra reached nodes are allowed
  because propagation is deliberately conservative).
* `precision_recall` — exact fractions over known sets (counts, not
  confidence).
* `brute_force_set_cover` — the exact optimum by exhaustive subset
  enumeration; refuses inputs too large to enumerate rather than
  approximating.
* `greedy_within_harmonic_bound` — the Chvatal bound
  (greedy ≤ H_n × optimum, n = largest set size).
* `within_budget` — wall-clock seconds against a stated 120 s
  completion budget (a measurement, not a performance claim).

No probabilities, no confidence percentages, no scores. Every metric
function's docstring states its ground truth and its limits.

## SYNTHETIC vs REAL-WORLD

**Synthetic scores do NOT transfer to real-world validity.**

* These datasets are tiny, hand-built, and chosen to make the answer
  computable. The real data (101 requirements, 387 mappings) has **no
  ground truth** for any of these algorithms: there is no independent
  list of which requirements truly conflict, which controls truly
  survive a change, or which sources are truly outdated. A synthetic
  PASS means the algorithm implements its stated rule correctly on a
  known input. It does not mean the rule is right about the law.
* The only real-world checks are the existing verification scripts
  (`scripts/verify_pass4.py`, the audit scripts, the monitoring
  checks) and human review — in particular attorney review before any
  compliance claim.
* The large-graph runtimes are measurements on this machine, of
  synthetic graphs whose edge mix differs from the real graph's. They
  show the algorithms terminate and how their runtimes grow with
  size; they say nothing about correctness at scale.
* The benchmark on dataset (h) is a statement about the algorithm
  suite as built: in Pass 6 nothing in it inspected `Gap`/`Rationale`
  against `Match_Strength`, and the benchmark failed honestly. Pass 7
  Phase 1 added the contradiction detector, which inspects them, so
  the benchmark now passes. That gap was real on synthetic data and
  would be real on the package data too — but the benchmark cannot
  say whether any real row actually contradicts its strength; that
  needs a human read of the real rows. (The detector reports 6
  findings on the real CSVs; they are review items, not errors.)
