# Known limitations — Sindria Nexus Crosswalk, Pass 7

> **NOT YET ATTORNEY-REVIEWED.** This is a public crosswalk, not legal advice.
> **Framework verification dates vary. See each framework directory and source manifest for the applicable verification date.** **Next check:** 18 February 2027.

This is the current limitations register (4 December 2026). [KNOWN_LIMITATIONS.md](KNOWN_LIMITATIONS.md) is the Pass 6 record and is kept as such; every item below that was open in Pass 6 is carried forward here with its Pass 7 status. The full Pass 6 list is reproduced there — this file adds the Pass 7 status of each item and the new Pass 7 limitations. Nothing here is a claim that the listed items are resolved; an item leaves this register only when the evidence for it exists and is cited.

## 1. Items carried forward from Pass 6 (with Pass 7 status)

| # | Item | Pass 7 status |
|---|---|---|
| K-1 | No attorney review before v1.0; nothing attorney-reviewed. | **OPEN.** Unchanged. The Pass 7 additions (algorithms, graph, monitoring, API) are research tooling, not legal review. |
| K-2 | ISO/IEC 42001 standard text NOT reviewed (standard is paywalled). ISO column inferred from the official Annex A control names + Annex B/Clause 9 titles, which are public. | **OPEN.** Unchanged. No ISO standard text was read in Pass 7. Any ISO claim that depends on the standard's normative text is still unverified. |
| K-3 | CA-SB53-22757-12 × A.2.2 preserved questionable mapping (mapping reviewer dissents from the Pass 5 audit). | **OPEN — preserved.** No source-backed evidence was produced in Pass 7; the mapping stays as it is. Held for expert review. |
| K-4 | NIST-MEASURE-2-12-13 × A.5.5 preserved questionable mapping (U-10). | **OPEN — preserved.** Same as K-3. |
| K-5 | H-1–H-4 held mappings from the Pass 6 mapping review (ART17 × 7.1; Art. 16 obligations; aspect (a) / Clause 6.3; A.8.3 direction). | **OPEN — held for expert review.** Unchanged in Pass 7. |
| K-6 | AB 1405 §11549.83.5 official-text read (CA-U-04). | **OPEN.** Unchanged. |
| K-7 | §22757.4.1 Effective_Date 2026-09-30 unverified (CA-U-03). | **OPEN.** Unchanged. |
| K-8 | CO-U-05's three limbs (civil penalty / enforcement stay / eDocket status). | **OPEN.** PI-motion re-check 17 Dec 2026. |
| K-9 | EU consultation closes 8 Jan 2027 (EU-U-05). | **OPEN — date-gated.** |
| K-10 | First quarterly re-check 18 Feb 2027; U-09/U-10 1 Jul 2027; U-06 1 Apr 2028. | **OPEN — date-gated.** |
| K-11 | Algorithms #5–#8 (uncertainty propagation, collision detection, volatility forecasting, survivability) are prototypes blocked on missing data. | **OPEN.** Unchanged in Pass 7 — no new data appeared, so no new claims are made about them. |
| K-12 | Monitoring had 0 snapshots and no cron wired up. | **STILL OPEN — see §4.** The pipeline is built (Phase 5) but no snapshots exist and no cron is installed. |
| K-13 | CI workflows configured, not run on GitHub; no badge, no passing claim. | **OPEN.** Unchanged. |
| K-14 | The claim-evidence heuristic's "inconsistent" label fires on 300/387 rows — a method flaw, not a data finding. | **OPEN — proposed recalibration (ROADMAP F-20).** Unchanged in Pass 7. |
| K-15 | No independent expert review of the mapping (other than the builder's own reviewer) — the only reviewer is Johnathan on 28 CPPA rows. | **OPEN.** Unchanged. |
| K-16 | EU-AIA-ART17 × 7.1 held (reviewer's flag, H-1 — see K-5). | **OPEN.** |
| K-17 | Repository staging is blocked on the security-flagged clone; nothing pushed or committed. | **OPEN — operator decision.** Unchanged in Pass 7. |

## 2. Pass 7 closed items

| # | Item | Evidence |
|---|---|---|
| C-1 | **F-3 benchmark FAIL (gap-contradiction coverage gap).** | CLOSED in Phase 1: `algorithms/contradiction.py` is a real, tested detector (30 tests); the harness now exits 0 with 45 PASS / 0 FAIL / 1 INCONCLUSIVE; the `continue-on-error` carve-out is removed from ci.yml. |
| C-2 | **"130/130 vs 131/131" staleness.** | CLOSED in Phase 1: the self-counting verify check computes the total from the CHECKS list; final-state doc statements read 140/140 at the end of Pass 7 and the self-count check enforces agreement. |
| C-3 | **DNS isolation in tests.** | CLOSED in Phase 1: `tests/test_monitoring.py` stubs the resolver module-wide; the full suite passes with external network disabled (socket block + network namespace, both 536/536). |
| C-4 | **Security LOWs D1–D9.** | CLOSED in the Pass 7 integration: all nine fixed with regression tests; `tests/test_security.py` 40/40; the three Pass 6 live demonstrations still fail closed. |
| C-5 | **Stale Algorithm 4 test literal (1144 vs 1587).** | CLOSED in the integration: the literal now reads 1587 (v2 graph, 1,588 nodes). |

## 3. New limitations from the Pass 7 algorithms

| # | Item | Detail |
|---|---|---|
| N-1 | **Algorithm A is a lexical detector, not a semantic one.** It matches keyword/phrase patterns against Gap, Rationale, Evidence_Examples, and Source references. It cannot see contradiction that is expressed without the pattern vocabulary, and it fired 48 false positives on scoping language in its first version before the rules were tightened. A real-data finding is a review item, not an error. | See PASS7_ALGORITHM_RESEARCH_REPORT.md §A. |
| N-2 | **Algorithm B predictions are not legal conclusions.** Change-propagation classes (direct / indirect / potential / no-demonstrated-impact / unknown) are graph-reachability statements about the data as built. Every output carries the "PREDICTION, NOT A LEGAL CONCLUSION" marker; a human must confirm any propagation before it is used in advice. | See PASS7_ALGORITHM_RESEARCH_REPORT.md §B. |
| N-3 | **Algorithm C's strict-rule classes never fire on the real data.** Zero strict-rule classes across 3,436 real pairs; the maximum real cross-framework cosine is 0.2683. The rules require evidence the data does not carry (matching control sets, aligned deontic language, identified actors). That is a calibration finding, not a verdict that the frameworks are identical or that they diverge — the engine reports what it can and cannot distinguish. | See PASS7_BENCHMARK_REPORT.md §C. |
| N-4 | **Algorithm D flags 93/101 requirements.** The package evidence-quality composite is 0.676; the flag rate is driven by verification_status = 0 and completeness = 0 (most rows carry no verification_status field). The flags are an evidence-quality signal about the data, not a compliance judgment about any requirement, and the composite is never a compliance percentage. | See PASS7_ALGORITHM_RESEARCH_REPORT.md §D. |
| N-5 | **Algorithm E's 447 CONFIRMED findings are gaps in the data as built, not gaps in the law.** They include evidence-less mappings and orphan controls that follow from the crosswalk's own coverage choices (e.g. 2 uninvoked controls, 7.5.2 and 9.3.3). CONFIRMED vs HYPOTHESIS is a statement about the evidence on file, not about whether the underlying law has a hole. | See PASS7_ALGORITHM_RESEARCH_REPORT.md §E. |
| N-6 | **Algorithm F has 3 known misses by design.** Keyword similarity, jurisdictional attribution, and ambiguous terminology are not caught by the detectors. The 18/18 fixture result is over the fixture set, not a claim that the platform catches every adversarial case. | See PASS7_BENCHMARK_REPORT.md §F. |
| N-7 | **No algorithm is claimed novel.** Per the Pass 6 standard: A is a lexical extension; B and C are adaptations; D and E are original implementations; F is an adaptation. Comparative research is in PASS7_ALGORITHM_RESEARCH_REPORT.md. | |
| N-8 | **A–F benchmarks are not harness-run.** The harness still covers the Pass 6 algorithms only (45/0/1). A–F benchmarks are measured in their test files against hand-built datasets; the harness extension is proposed future work (ROADMAP F-16). | See PASS7_BENCHMARK_REPORT.md §8. |

## 4. New limitations from the Pass 7 infrastructure

| # | Item | Detail |
|---|---|---|
| N-9 | **Monitoring is built but NOT operational.** The full pipeline exists (discovery, retrieval, normalisation, version comparison, substantive-change detection, requirement-level impact, human review, history, provenance, reproducible reports). No snapshots exist, no cron is installed, and no monitoring run has ever produced a real report. Scheduling is a cron-based operator step; the proposed cadence is weekly until the 17 Dec 2026 PI-motion date passes, then quarterly from 18 Feb 2027 (ROADMAP F-17). Until the first real run, every monitoring claim is about the code, not about the law. | |
| N-10 | **The research proposals are not wired in.** OECD AI Principles, Council of Europe Framework Convention on AI, and UNESCO Recommendation on the Ethics of AI exist as 139 proposal rows in `research/` and nothing else — they do not appear in the data, the graph, the algorithms, or the counts (which stay 101/387). The wiring decision (including the soft-law character question) belongs to Johnathan (ROADMAP F-19). | |
| N-11 | **Line-by-line security reads are still pending.** The Pass 7 review could not review line-by-line: `algorithms/change_propagation.py`, `algorithms/divergence_engine.py`, `monitoring/classify_change.py`, `monitoring/impact.py`, `algorithms/adversarial.py`, the `/api/algorithms/<slug>` handler wiring, and the `--pipeline` CLI wiring. Automated scans pass; the manual read is proposed future work (ROADMAP F-18). | |
| N-12 | **Graph schema v2 adds node/edge types but no new legal substance.** The 387 assessment nodes, 41 responsible-party nodes, 9 change-event nodes, and 6 finding nodes are derived from the existing data and the new algorithms' outputs — they are provenance and analysis scaffolding, not new requirements or mappings. | |
| N-13 | **This pass has no independent verification yet.** Phase 10 runs separately with a different agent; until then, every Pass 7 claim rests on the builder's own tests and the self-checks in this package. The final ZIP is built by the parent after that verification. | |

## 5. What these limitations do NOT change

- The verified counts (101 requirements / 387 mappings, 326 Partial / 61 None / 0 Full, 238 High / 149 Medium) are unchanged by Pass 7.
- No mapping was added, removed, or re-verified in Pass 7.
- This platform remains an open-source research tool, not a certification authority. Nothing in it is a claim of legal compliance, certification, or regulatory equivalence. Attorney review is still required before v1.0 and before any compliance claim.
