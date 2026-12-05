# Roadmap — what Pass 6 and Pass 7 did, what they did not do, and what is next

> **NOT YET ATTORNEY-REVIEWED.** This is a public crosswalk, not legal advice.
> **Framework verification dates vary. See each framework directory and source manifest for the applicable verification date.** **Next check:** 18 February 2027.

Date: 4 December 2026. This document states what is done in Pass 6 and
Pass 7, what is explicitly not done, and what future work is proposed.
**No dates are promised and no commitments are made here** — every future
item names the blocking input it waits on, and dated items below are
dates that already exist in the data (a filing deadline, a consultation
close, a scheduled re-check), not promises of delivery.

## 1. What is done in Pass 6

Package state after Pass 6 (verified 4 December 2026): 101 requirements,
387 mappings (326 Partial / 61 None / 0 Full), 238 High / 149 Medium;
CA 40/123, EU 18/90, NIST 37/127, CO 6/47; ISO 69 = 31 + 38; NIST 72.

- **Mapping review (Part 7).** M-1 (EU-AIA-ART5 × 6.1.4 Partial→None),
  M-2 (EU-AIA-ART5 × A.5.4 Partial→None), M-3 (EU-AIA-ART17 +20 Partial
  rows), M-4 (ART17 × A.7.5 Gap reword only). Snapshot convention S-1
  (EU 67 rows 2026-12-01, 23 rows 2026-12-04). Full record:
  [CHANGE_MANIFEST.md](CHANGE_MANIFEST.md) §2.
- **Knowledge graph (Part 2).** `graph/`: 1,145 nodes / 1,887 edges,
  DAG, 0 cycles, 11 node types, 11 defined edge types (9 present in this
  build). Deterministic byte-identical rebuilds. 45 tests.
- **Algorithms (Part 3).** `algorithms/`: 10 algorithms + the
  claim-evidence heuristic, one CLI, all 11 ids working. 86 tests.
  See [ALGORITHM_CATALOG.md](ALGORITHM_CATALOG.md).
- **Monitoring (Part 5).** `monitoring/`: 5 source adapters, SHA-256
  change detection, human review queue, 34 configured sources, enforced
  politeness (robots.txt, 5 s rate limit, 30 s timeout, 5 MB cap).
  41 tests. No snapshots exist yet.
- **Benchmarks (Part 6).** `benchmarks/`: 12 synthetic datasets with
  hand-derived ground truth, harness, metrics. 46 specs: 45 PASS / 0
  FAIL / 1 INCONCLUSIVE; 73 metrics: 73 PASS / 0 FAIL. See
  [BENCHMARKS.md](BENCHMARKS.md).
- **Interface (Part 9).** `interface/`: stdlib HTTP server on
  127.0.0.1:8765, 13 routes, single-file app, 11 views, static export.
  38 tests.
- **Documentation + CI (Part 8, this pass).** The six documents at the
  package root (this file, [ARCHITECTURE.md](ARCHITECTURE.md),
  [ALGORITHM_CATALOG.md](ALGORITHM_CATALOG.md),
  [RESEARCH_METHODOLOGY.md](RESEARCH_METHODOLOGY.md),
  [DATA_PROVENANCE.md](DATA_PROVENANCE.md),
  [SECURITY.md](SECURITY.md)), the Pass 6 [CHANGELOG.md](CHANGELOG.md)
  entry, the Pass 6 [CONTRIBUTING.md](CONTRIBUTING.md) section, and
  `.github/workflows/ci.yml` + `security.yml`.
- **Verification status.** `scripts/verify_pass4.py` 154/154 passing
  (exit 0). Full unit suite 536/536 passing (exit 0), including with
  external network disabled. Audit scripts (`audit_main.py`,
  `audit_nist72.py`, `audit_iso_split.py`,
  `regulatory_intelligence.py`) all exit 0. Benchmark harness exits 0
  — the one FAIL in §2.1 is closed (Pass 7 Phase 1).

## 1b. What is done in Pass 7

Package state after Pass 7 (verified 4 December 2026): the counts are
unchanged (101 requirements, 387 mappings, 238 High / 149 Medium) — no
mapping substance changed. Full record:
[PASS7_CHANGE_MANIFEST.md](PASS7_CHANGE_MANIFEST.md).

- **Phase 1 repairs.** Verify self-count check (the total is computed
  from the CHECKS list, never hard-coded); DNS isolation in tests
  (the full suite passes with external network disabled); the F-3
  benchmark FAIL closed by the Gap/Strength Contradiction Detector
  (`algorithms/contradiction.py`), harness 45 PASS / 0 FAIL /
  1 INCONCLUSIVE, CI harness step blocking.
- **Algorithms A–F (Phase 2).** Six new algorithms (contradiction
  intelligence, change propagation, cross-jurisdictional divergence,
  evidence integrity and confidence, blind spot discovery, adversarial
  validation), all registered in the CLI (17 ids total) and exposed at
  `/api/algorithms`. 97 new algorithm tests (31 + 36 + 30). None is
  claimed novel. See [ALGORITHM_CATALOG.md](ALGORITHM_CATALOG.md) and
  [PASS7_BENCHMARK_REPORT.md](PASS7_BENCHMARK_REPORT.md).
- **Graph schema v2 (Phase 3).** `graph/`: 1,588 nodes / 2,841 edges,
  15 node types, 13 edge types present, DAG, 0 cycles. Every v1 node
  and edge preserved. 102 graph tests. See
  [graph/MIGRATION.md](graph/MIGRATION.md).
- **Intelligence expansion (Phase 4) — proposals, not implemented.**
  `research/` holds mapping proposals for OECD AI Principles, the
  Council of Europe Framework Convention on AI, and the UNESCO
  Recommendation on the Ethics of AI (139 proposal rows). None is
  wired into the data, the graph, or any algorithm; wiring needs a
  decision on whether non-binding / soft-law / not-yet-in-force
  instruments belong in the same strength vocabulary as binding
  requirements. See
  [PASS7_ALGORITHM_RESEARCH_REPORT.md](PASS7_ALGORITHM_RESEARCH_REPORT.md).
- **Monitoring pipeline (Phase 5).** Full pipeline (discovery,
  retrieval, normalisation, version comparison, substantive-change
  classification with 8 classes, requirement-level impact, human
  review, history, provenance, reproducible reports). Monitoring is
  built but NOT operational: 0 snapshots exist, scheduling is
  cron-based by design (no daemon or cron installed — an operator
  step), first scheduled run 18 February 2027. 93 monitoring tests.
- **API (Phase 6).** Algorithm endpoints live
  (`/api/algorithms`, `/api/algorithms/<slug>`,
  `/api/monitoring/status`); 15 routes total (was 13). 64 interface
  tests.
- **Security re-review (Phase 7).** 0 CRITICAL / 0 HIGH / 0 MEDIUM /
  9 LOW (D1–D9), all fixed in the Pass 7 integration with regression
  tests; the three Pass 6 live demonstrations still fail closed.
  See [SECURITY.md](SECURITY.md) §7.
- **Benchmarks (Phase 8).** Harness still 45 PASS / 0 FAIL /
  1 INCONCLUSIVE, exit 0. Per-algorithm A–F benchmarks measured in
  their test files against six `benchmarks/datasets/bench_*.json`
  datasets; the harness itself was not extended to A–F (proposed
  future work, F-16 below).
- **Documentation (Phase 9).** This file, [ARCHITECTURE.md](ARCHITECTURE.md),
  [ALGORITHM_CATALOG.md](ALGORITHM_CATALOG.md),
  [BENCHMARKS.md](BENCHMARKS.md), [SECURITY.md](SECURITY.md) §7,
  [DATA_PROVENANCE.md](DATA_PROVENANCE.md),
  [CONTRIBUTING.md](CONTRIBUTING.md), the Pass 7
  [CHANGELOG.md](CHANGELOG.md) entry, and the four new Pass 7
  documents ([PASS7_CHANGE_MANIFEST.md](PASS7_CHANGE_MANIFEST.md),
  [PASS7_KNOWN_LIMITATIONS.md](PASS7_KNOWN_LIMITATIONS.md),
  [PASS7_ALGORITHM_RESEARCH_REPORT.md](PASS7_ALGORITHM_RESEARCH_REPORT.md),
  [PASS7_BENCHMARK_REPORT.md](PASS7_BENCHMARK_REPORT.md)).

## 2. What is explicitly NOT done

### 2.1 The benchmark FAIL — gap-contradiction coverage (CLOSED in Pass 7 Phase 1)

Benchmark `unsupported-mapping` / `gap_contradiction_flagged` FAILED in
Pass 6: no algorithm read Gap/Rationale against Match_Strength, so a
mapping whose Gap contradicts its Partial strength was not flagged. This
was a coverage gap in the algorithms as built, reported honestly in
[BENCHMARKS.md](BENCHMARKS.md) §5 — not hidden, not tuned away.
**Closed:** Pass 7 Phase 1 defined the contradiction rule
(deterministic lexical rules over Gap, Rationale, Evidence_Examples,
and Source references against Match_Strength) and gave it an owner —
the Gap/Strength Contradiction Detector
(`algorithms/contradiction.py`, the core of Phase 2 Algorithm A). The
harness now runs it, the benchmark passes, and the harness exits 0;
the CI harness step is blocking (see `.github/workflows/ci.yml`).
Whether any real row actually contradicts its strength needs a human
read of the real rows; the benchmark cannot say that. The detector
reports 6 findings on the real CSVs (all
`none_strength_substantive_evidence`); findings are review items, not
errors.

### 2.2 Held mappings (expert review)

Four items from the Pass 6 mapping review were held for expert review and
NOT changed. They are recorded in [CHANGE_MANIFEST.md](CHANGE_MANIFEST.md)
§2.2 and in [KNOWN_LIMITATIONS.md](KNOWN_LIMITATIONS.md) §2.

- **H-1** — EU-AIA-ART17 × 7.1 (proposed addition #20 in the review).
  Weakest addition: no EU precedent, aspect text only, security-of-supply
  limb entirely outside. **Blocking input:** expert review.
- **H-2** — EU-AIA-ART17 Art. 16 obligations (A.6.2.7, A.6.2.8, 10.2
  candidates). Separate under-mapping question, not decided in the
  review. **Blocking input:** expert review + a decision on whether Art.
  16 obligations belong in the ART17 row set.
- **H-3** — EU-AIA-ART17 aspect (a) / Clause 6.3 candidate. Clause 6.3
  concerns management-system change, not system modification; needs the
  standard text to settle. **Blocking input:** the ISO/IEC 42001
  standard text.
- **H-4** — A.8.3 direction (inbound vs outbound). The package construes
  outbound; one public gloss reads inbound. Needs the standard text.
  **Blocking input:** the ISO/IEC 42001 standard text.

### 2.3 Dated items already in the data (not promises)

- **PI-motion re-check, 17 December 2026.** CO-U-05: if 19 November 2026
  (the 'final adoption' date) counts, a PI motion would be due this day.
  The re-check is to look for whether any PI motion has been filed, and
  for the 14-day bar and the 28-day PI-motion clock. **Blocking input:**
  the CourtListener docket (monitored on a 7-day interval in
  `monitoring/config.json`).
- **EU consultation closes, 8 January 2027.** The Commission
  consultation on the draft addendum to the prohibited-practices
  guidelines (EU-U-05) closes this day. **Blocking input:** the
  consultation outcome as published by the Commission.
- **First quarterly re-check, 18 February 2027.** The quarterly re-check
  (February, May, August, November) runs, and the first scheduled
  monitoring run produces the first snapshots — which is also what
  unblocks Algorithm 9's drift detection. **Blocking input:** the
  scheduled monitoring run itself.
- **Attorney review before v1.0.** The package is not yet
  attorney-reviewed, and v1.0 must not ship without it. **Blocking
  input:** a California-licensed attorney review (required before selling
  the CA module in particular). No reviewer is engaged at the time of
  writing.

### 2.4 Unverified items carried forward

- **AB 1405 §11549.83.5 official-text read.** The advertising claim
  still rests on the Orrick law-firm PDF (leginfo returned 403 when
  opened 24 November 2026). **Blocking input:** a successful official
  leginfo read of the chaptered text.
- **§22757.4.1 Effective_Date unverified** (CA-SB947-1526).
  **Blocking input:** a verified reading of the effective-date provision.
- **CO-U-05 three limbs.** The 14-day bar, the 28-day PI-motion clock,
  and whether any PI motion has been filed. **Blocking input:** the
  CourtListener docket (see §2.3).
- **EU-U-01** (no article-by-article spot-check of the EUR-Lex
  consolidated text against the OJ PDFs) — bears on every EU row, which
  is why all 90 EU rows are Medium. **Blocking input:** the OJ PDFs and
  the spot-check itself.
- **The ISO/IEC 42001 standard text** has not been reviewed for any row.
  This bounds H-3, H-4, the LUG per-row buckets, the claim-evidence
  engine's mapping-correctness claims, and every High-confidence reading
  of the ISO side. **Blocking input:** licensed access to the standard
  text and a reviewer.

## 3. Proposed future work (with the blocking input named)

No item below is scheduled, dated, or committed. Each names what must
exist before it can start.

| # | Proposal | Blocking input |
|---|---|---|
| F-1 | Gap/strength contradiction check (closes the benchmark FAIL in §2.1) | **Closed in Pass 7 Phase 1** — the Gap/Strength Contradiction Detector (`algorithms/contradiction.py`) implements the rule; harness exits 0 (see §2.1). |
| F-2 | RDI_strength computation (Algorithm 2) | A defined per-(item, framework) strength aggregation |
| F-3 | Per-row LUG buckets (Algorithm 5 design) | A per-row uncertainty-cause field in the CSVs |
| F-4 | CSS formula with the RVS factor (Algorithm 8 design) | Calibrated RVS base rates (multi-year dated requirement texts + dozens of observed events) — see F-6 |
| F-5 | Source-level blast radius + Dependency Graph source half (Algorithms 1/4 design) | A canonical source registry normalising `Source_URL` values to source identities |
| F-6 | Temporal capture (Part 4 direction A): per-release snapshot table with valid time + transaction time | 2–3 dated snapshots; only the forward-capture discipline can be built now (no history before Nov 2026 exists) |
| F-7 | Semantic similarity layer (Part 4 direction B): TF-IDF cosine + embedding cosine as a candidate-ranking layer only | **Partly built in Pass 7 (Algorithm C):** TF-IDF cosine is one input to an ordered-rule classifier over requirement pairs; embedding cosine is NOT implemented and no embedding dependency is wanted (stdlib-only). The equivalence layer stays human-only by design and needs a reviewer, date, and textual basis per judgment |
| F-16 | Benchmark-harness wiring for Algorithms A–F (Pass 7 Phase 8 follow-up) | A harness case format that fits six different benchmark APIs and ground-truth shapes without rewriting the `bench_*.json` datasets; until then the A–F benchmarks live in their test files and are recorded in [PASS7_BENCHMARK_REPORT.md](PASS7_BENCHMARK_REPORT.md) |
| F-17 | Monitoring scheduling (Phase 5 follow-up): install the cron that runs the pipeline | An operator decision on cadence — proposed weekly until the 17 December 2026 PI-motion date passes, then quarterly from 18 February 2027 — and a host to run it on |
| F-18 | Line-by-line security read of the Pass 7 items the §7 review could not reach (the `/api/algorithms/<slug>` handler wiring, the `--pipeline` CLI wiring, `change_propagation.py`, `divergence_engine.py`, `classify_change.py`, `impact.py`, `adversarial.py`) | A reviewer with time for the line-by-line read; automated scans cover these files today |
| F-19 | Wire the OECD / Council of Europe / UNESCO proposals into the data, graph, and algorithms — or decline them | Johnathan's decision on the substantive question: whether non-binding / soft-law / not-yet-in-force instruments belong in the same strength vocabulary as binding requirements; plus the shared-document edits wiring needs |
| F-20 | Claim-evidence heuristic recalibration (300/387 rows "inconsistent" is a method flaw, not 300 wrong mappings) | A defined recalibration (see [PASS7_KNOWN_LIMITATIONS.md](PASS7_KNOWN_LIMITATIONS.md)) |
| F-8 | Early-warning feed register (Part 4 direction C): per-watch-item feed, poll cadence, last-polled date | External feeds the package does not hold (docket polling, legislative trackers, regulator consultation feeds) |
| F-9 | Evidence-artifact corpus (Part 4 direction D): artifacts as files with IDs, mappings linked to artifact IDs | Collected artifacts (none exist today — only `Evidence_Examples` prose) |
| F-10 | Interpretation-drift corpus (Part 4 direction F) | Dated texts of the same provisions / dated interpretive texts over time; 2+ dated versions of the same provision before any drift check is meaningful |
| F-11 | Claim-registry engine (full claim-evidence engine) | A machine-readable claim registry + the ISO standard text (for mapping-correctness claims) |
| F-12 | First monitoring snapshots → drift detection (Algorithm 9) | The 18 February 2027 scheduled monitoring run (see §2.3) |
| F-13 | Expert review of H-1–H-4 + attorney review before v1.0 | An engaged expert reviewer and a California-licensed attorney (see §2.2, §2.3) |
| F-14 | Content-hash + archived snapshot per source at verification time (Algorithm 9 design, Klein / Van de Sompel robust link) | A snapshot store that holds hashes + archived copies (monitoring snapshots exist from F-12 onward) |
| F-15 | Multi-objective coverage optimisation (Part 4 / Algorithm 10 design; Chekuri et al. multi-constraint formulation) | A defined multi-objective formulation (which objectives, in what priority order) — greedy set cover is the current baseline and is not minimal |

## 4. What will NOT be added

- No probabilities or calibrated confidence figures anywhere, unless a
  calibrated base rate is first established and recorded (none exists
  today).
- No automatic legal-equivalence verdicts (Part 4 direction B stays
  human-only).
- No claim that any algorithm is novel, that greedy set cover is novel,
  or that Jaccard is novel (see [RESEARCH_METHODOLOGY.md](RESEARCH_METHODOLOGY.md)
  §4).
- No compliance claim, no certification guarantee, and no statement
  that ISO 42001 evidence equals legal compliance.
- No change to the data without a [CHANGE_MANIFEST.md](CHANGE_MANIFEST.md)
  row (see [CONTRIBUTING.md](CONTRIBUTING.md)).
