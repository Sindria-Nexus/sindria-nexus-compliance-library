# PQC Benchmarks (Pass 7.1, Workstream A)

> **NOT YET ATTORNEY-REVIEWED.** This is a public crosswalk, not legal advice.
> Reference date: 2026-12-04.

## What lives here

Three synthetic benchmark datasets for the three prototyped PQC
capabilities, each with hand-derived ground truth (the derivation is
recorded in the file's `ground_truth.derivation` — never copied from
an algorithm's output):

| Dataset | Capability | Contents |
|---|---|---|
| `datasets/bench_pqc_a.json` | A — Cryptographic Dependency Intelligence | 7 synthetic assets; verdict sets, blast radii, migration paths |
| `datasets/bench_pqc_b.json` | B — Quantum Exposure Prioritization | Same 7 assets; priorities/scores under Z=10 and Z=20; naive-baseline comparison |
| `datasets/bench_pqc_g.json` | G — Algorithm Lifecycle Intelligence | 8 synthetic catalogue rows (5 mirroring real standards, 3 invented); statuses, days-in-state, flags, transitions |

Every file is labelled `synthetic: true` and states its limits in
`ground_truth.limits`.

## How the benchmarks are measured

The Pass 7 benchmark harness (`benchmarks/harness.py`) was NOT
extended to the PQC capabilities — the same decision Pass 7 took for
algorithms A–F (ROADMAP F-16): each PQC benchmark has a different
API and ground-truth shape, and forcing it through the harness case
format would have required rewriting the datasets. Instead, the
benchmarks are measured in `tests/test_pqc_algorithms.py`, following
the `tests/test_algorithms_def.py` pattern: load the dataset, run
the prototype, compute precision/recall/F1 (exact fractions, via
`benchmarks/metrics.py`) against the hand-derived ground truth, and
assert the recorded baseline numbers.

Results (measured 2026-12-04; see the test file for the assertions):

| Capability | Metric | Result |
|---|---|---|
| A | verdict-set P/R/F1; blast-radius P/R/F1; migration-path exact match | 1/1/1 on all three |
| B | exposed-set P/R/F1 vs Mosca ground truth (Z=10 and Z=20); score/priority exact match | 1/1/1; naive baseline P/R/F1 2/4, 2/2, 2/3 (Z=10) |
| G | status-classification P/R/F1; days-in-state exact match; flag-set P/R/F1; transition exact match | 1/1/1 on all four |

## What these numbers do NOT mean

**No real-world accuracy is claimed from these datasets.** They are
synthetic: seven invented assets and eight catalogue rows, five of
which mirror real standards. A perfect score here means the
prototype implements its documented rules correctly on hand-built
cases — nothing more. Real inventories, real catalogues, and the
Workstream R source catalogue will exercise paths this data does not
cover (unknown algorithm ids are tested as error cases in the unit
tests, not in the datasets). Do not quote "P/R/F1 1.0" without the
word "synthetic" next to it.
