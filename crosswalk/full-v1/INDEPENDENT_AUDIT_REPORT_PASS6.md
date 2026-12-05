# Independent Audit Report — Sindria Nexus Pass 6 (Open-Source Regulatory Intelligence Engine)

**Package audited:** `sindria-nexus-crosswalk-pass6.zip` (119 files)
**Audit date:** 4 December 2026
**Auditor:** Independent verification pass (separate from the Pass 6 build team)
**Verdict: PASS WITH CONDITIONS** (see §1 and §13)

This report is the Part 11 independent verification of Pass 6. It was produced by a verifier who did not build the package, who re-ran the real code, read the actual legal texts, and tested adversarially. The build team's report is `pass6-implementation-report.md` (kept outside the package); this report verifies its claims and does not assume they are correct.

---

## 1. Executive verdict

**The package is sound and releasable as a public, open-source research platform — with conditions.**

This is a PASS WITH CONDITIONS, not a clean PASS, because five documentation defects were found (all fixed in this audit pass, §5) and because the platform's honest limitations are load-bearing: four of the ten new algorithms are prototypes blocked on missing data, the benchmark harness carries one real FAIL, monitoring is built but not operational, CI is configured but has never run on GitHub, and the ISO/IEC 42001 standard text still has never been reviewed.

What the verification did NOT find: no count discrepancies, no weakened verification checks, no fabricated legal facts, no invented citations, no hidden test failures, no secrets in the repository, no unsafe behavior on adversarial input. Every headline claim the builder made was reproduced independently or is flagged below.

**Headline numbers (verified, independently recomputed):**

| | Requirements | Mappings | Partial | None | Full | High | Medium |
|---|---|---|---|---|---|---|---|
| California AI laws | 40 | 123 | 88 | 35 | 0 | 89 | 34 |
| EU AI Act | 18 | 90 | 83 | 7 | 0 | 0 | 90 |
| NIST AI RMF | 37 | 127 | 121 | 6 | 0 | 127 | 0 |
| Colorado SB 26-189 | 6 | 47 | 34 | 13 | 0 | 22 | 25 |
| **Total** | **101** | **387** | **326** | **61** | **0** | **238** | **149** |

ISO/IEC 42001 split: 69 mapped items = 31 Clause 4–10 items + 38 Annex A controls. NIST AI RMF: 72 subcategories across 37 requirements. Knowledge graph: 1,145 nodes / 1,887 edges, DAG, 0 cycles. Test suite: 288/288. Benchmarks: 44 PASS / 1 FAIL / 1 INCONCLUSIVE.

---

## 2. Verification scorecard

All 11 items were verified by running the real code, not by trusting the builder's report.

| # | Check | Result | Evidence |
|---|---|---|---|
| 2.1 | Pass 5 invariants + counts recomputed (fresh code) | PASS | 101 / 387 / 326 / 61 / 0 / 238 / 149; ISO 69 = 31 + 38; NIST 72. `verify_pass4.py` 130/130 at audit time (before the V-6 audit-report check made it 131/131), exit 0. Only count change vs Pass 5 is EU 70→90 — no check weakened. `diff -rq` shows exactly the 12 files the builder lists as changed |
| 2.2 | Mapping changes M-1/M-2/M-3 | PASS | Art. 5 and Art. 17(1)(a)–(m) read verbatim on EUR-Lex: Art. 5 imposes no assessment duty, so M-1/M-2 (Partial→None) stand; all 20 new ART17 rows dual-grounded in a specific Art. 17(1) aspect and package precedent; H-1 (ART17 × 7.1) correctly held. Snapshot split exactly 67 × 2026-12-01 / 23 × 2026-12-04, no backdating |
| 2.3 | Knowledge graph | PASS | Rebuilt from scratch: 1,145 nodes / 1,887 edges, DAG, 0 cycles, byte-identical rebuild, valid JSON + GraphML. Synthetic cycle injected in /tmp was detected, not silently accepted |
| 2.4 | Algorithms | PASS | Full suite 288/288, exit 0. All 11 CLI ids exit 0. Greedy correction reproduced: step-1/2 cumulatives 14/26 (not Pass 5's 13/25). 5 of 38 literature URLs opened live and support the comparison; "none novel" verdict consistent with the catalog |
| 2.5 | Benchmarks | PASS | Harness re-run: 44 PASS / 1 FAIL / 1 INCONCLUSIVE, exit 1. The F-3 FAIL is real and visible in the output, not hidden. 73 metrics: 72 pass / 1 fail |
| 2.6 | Monitoring | PASS | 5 adapters, SHA-256 change detection tested live, review queue works, 0 snapshots, no cron — and the docs state that honestly |
| 2.7 | Interface | PASS | `--host 0.0.0.0` refused (exit 2); root/api 200, POST/HEAD 405 with `Content-Length: 0`, CSP + nosniff present; `--export` wrote 355 files, exit 0. Path traversal returns 404, identifier traversal 400 — both fail closed |
| 2.8 | Security | PASS | All 3 SECURITY.md §6 demonstrations re-run live: SSRF to 127.0.0.1:18799 refused before any request (0 hits on the listening server), redirect guard distinguishes 127.0.0.1 vs 10.0.0.1 and example.co.uk vs other.co.uk, snapshot traversal `../../evil-escape` refused with no file created. Zero credential hits in the repo; both workflows parse as valid YAML with no secrets |
| 2.9 | Adversarial (10 Part 11 cases) | PASS | All fail safely: contradictory dates, missing Req_ID, duplicate mappings, cycles, corrupted config, superseded legislation, empty evidence, negated semantic similarity, conflicting definitions, inferred equivalence — the last never emits a verdict (`equivalence_verdict` hard-coded None) |
| 2.10 | Packaging + honesty | PASS | 119 files, 0 `__pycache__`, no temp files, no badges. Claim-evidence heuristic reproduced exactly (1 consistent / 25 weak / 300 inconsistent / 61 skipped, median 0.073) and the docs correctly call it a method flaw, not 300 wrong mappings. The Pass 5 audit report is byte-identical; the Pass 6 addendum records corrections as corrections |
| 2.11 | Regression from a fresh extract | PASS | 130/130 at audit time (before the V-6 check), all four audit scripts + regulatory intelligence exit 0, 288/288 tests — identical results |

---

## 3. Verified facts

- **Mapping changes are source-backed.** M-1 and M-2 rest on a correct reading of EU AI Act Article 5 (prohibited practices impose no assessment duty; the assessment duties live in Articles 9, 27 and 43, not Article 5). M-3's 20 new Article 17 rows are each tied to a specific Article 17(1)(a)–(m) quality-management aspect and to an existing package precedent. The historical values are retained in `CHANGE_MANIFEST.md`.
- **The EU Snapshot_Date split is honest.** 67 rows carry 2026-12-01 and 23 Pass 6 rows carry 2026-12-04. Backdating was refused; the split is stated in the manifest and the data dictionary.
- **The graph is deterministic and honest.** Byte-identical rebuild; SUPERSEDES and CONFLICTS_WITH have zero edges because no data exists for them, and the schema says so rather than inventing edges.
- **The novelty verdict is honest.** None of the ten algorithms is novel: #2 and #10 are established baselines, #1/#4/#9 are adaptations, #3 is an original implementation, #5–#8 are original research hypotheses blocked on missing data. The literature review (38 URLs, 33 distinct) was spot-checked live.
- **The benchmark FAIL is real.** F-3 (`unsupported-mapping` / `gap_contradiction_flagged`) reflects a genuine coverage gap: no algorithm reads Gap/Rationale text against Match_Strength. The CI workflow runs the harness with `continue-on-error: true` and a comment explaining why — it must not fail the build and must not be marked as passing.
- **Monitoring is built, not operational.** Five adapters, SHA-256 change detection, versioned snapshots, human review queue — all tested. Zero snapshots exist and no schedule is wired. The docs say so. The scheduling decision (quarterly from 18 February 2027; weekly until the 17 December 2026 PI-motion date passes) belongs to the owner.
- **The interface is safe by construction.** Localhost-only (0.0.0.0 refused at startup), no framework dependency, CSP and nosniff headers, traversal fails closed, CLI works without the interface.
- **Security posture.** 0 CRITICAL / 0 HIGH / 3 MEDIUM / 10 LOW — all fixed or documented. Residuals are documented, not hidden: the SSRF guard is a denylist, not an allowlist; redirect chains are re-validated only after fetch; `detect_cycles` is capped at 500 cycles; operator CLIs are trusted-input-only by design.

---

## 4. Unresolved items

Carried from `KNOWN_LIMITATIONS.md`. Nothing here is marked resolved.

| # | Item | Status |
|---|---|---|
| U-7 | CA-SB53-22757-12 × A.2.2 (Partial/High) — semantically questionable | Open, expert review only |
| U-10 | NIST-MEASURE-2-12-13 × A.5.5 (Partial/High) — weak | Open, expert review only |
| U-11 | Attorney review (California module) | Not started |
| U-8, U-9 | EU-AIA-ART5 × 6.1.4 and EU-AIA-ART17 under-mapping | RESOLVED in Pass 6 (M-1/M-2/M-3) |
| F-3 | Benchmark FAIL — no algorithm reads Gap/Rationale against Match_Strength | Open, real gap |
| F-5 | Alg 1 no SUPERSEDES; alg 7 no date-conflict detection; alg 5 no missing-evidence detection; alg 9 not run in gap check; RDI_strength unimplemented | Open |
| P-1 | Algorithms 5–8 are prototypes blocked on missing data (uncertainty, volatility, survivability, source integrity) | Open, stated |
| P-2 | Volatility backtest NOT VALIDATED (0 amendment events in history) | Open, stated |
| P-3 | Source integrity: all sources UNKNOWN (0 snapshots) until monitoring runs | Open, stated |
| P-4 | Claim-evidence heuristic needs recalibration (300/387 "inconsistent" by keyword overlap — a method flaw) | Open, stated |
| P-5 | Monitoring not operational; CI configured, never run on GitHub; interface never live-browser tested | Open |
| P-6 | ISO/IEC 42001 standard text still never reviewed | Open, limitation retained |
| P-7 | 359 of 387 rows have no reviewer | Open |
| P-8 | EU consultation closes 8 January 2027 (EU-U-05 watch); PI-motion re-check 17 December 2026; first quarterly re-check 18 February 2027 | Dated triggers |

---

## 5. Defects found in verification and fixed in this audit pass

All five are documentation defects. No data, code, or test change was required.

1. **D-1 — Stale "258 tests" label.** `.github/workflows/ci.yml:59`, `ARCHITECTURE.md:46, 145, 193`, `CONTRIBUTING.md:51` said 258 tests; the suite is 288. Fixed in all five places. (CHANGELOG had already been corrected; these had not.)
2. **D-2 — Stale "117 files" inventory.** `AUDIT_REMEDIATION_REPORT.md:286` (Pass 6 addendum) said 117 files; the build finished at 118. Fixed to the final figure, 119, with the Pass 6 audit report included. The progression (117 at integration → 118 at build → 119 final) is recorded in `CHANGE_MANIFEST.md`.
3. **D-3 — README security sentence stale.** The README said "A security review runs in parallel with Pass 6; its findings are not yet available." The review is complete (0/0/3/10, all fixed or documented, SECURITY.md §6). Fixed.
4. **D-4 — README EU row stale.** The framework table said EU "Last verified 1 December 2026"; 23 EU rows were re-verified 4 December 2026. The row now says so.
5. **D-5 — Undocumented failure mode in Algorithm 2.** The TF-IDF cosine layer is negation-blind: "not" is a stopword, so "must publish" vs "must not publish" scores cosine 1.0. No equivalence is ever claimed on cosine alone, but the failure mode was undocumented. Documented in `ALGORITHM_CATALOG.md`.

---

## 6. False-positive tests

Things the verification suspected and cleared.

- **The benchmark harness exiting 1 is correct behavior, not a build failure.** It exits 1 because of the one honest FAIL (F-3). The CI workflow documents this and runs the step non-blocking.
- **The four failed exec results in the build handoff record** (exit 1s and SIGTERMs) were the benchmark FAIL and killed test servers, not build failures.
- **The claim-evidence heuristic's 300/387 "inconsistent" figure is a method flaw, not 300 wrong mappings.** Reproduced exactly (1 consistent / 25 weak / 300 inconsistent / 61 skipped, median 0.073). The docs say so; the verifier confirms the docs are right and the heuristic needs recalibration.
- **"258 tests" was a stale label, not 30 missing tests.** The suite is 288 and all pass.
- **The builder's "traversal 400" shorthand is imprecise** (path traversal returns 404, identifier traversal returns 400) — both fail closed, so this is a wording imprecision, not a security issue.

---

## 7. Quality assessment

**What is strong.** The counts are exact and independently reproducible. The mapping changes are the strongest part of Pass 6: each rests on a verifiable reading of the legal text, the historical values are retained, and the one mapping the builder's own reviewer disagreed with (CA-SB53-22757-12 × A.2.2) was preserved, not forced. The graph is deterministic. The test suite is real (288 tests, all passing, including adversarial cases). The security demonstrations were re-run live and fail closed. The honesty posture is the package's best feature: the novelty verdict, the benchmark FAIL, the prototype status of four algorithms, and the non-operational monitoring are all stated in the open.

**What is weak, stated plainly.**

- **Four of ten algorithms are prototypes.** Uncertainty propagation, volatility forecasting, control survivability and source integrity are blocked on missing data (no amendment history, no evidence-refresh cadence, no snapshots). They are research prototypes with stated limits, not production capabilities, and the docs must keep saying so.
- **The benchmark suite has a real gap.** F-3 means no algorithm checks whether Gap/Rationale text contradicts Match_Strength — the exact class of defect the Pass 5 audit found by hand (F-3 in the Pass 5 report). Until an algorithm reads that text, the gap is covered only by human review.
- **The claim-evidence heuristic is not yet trustworthy.** A keyword-overlap method that calls 300 of 387 mappings "inconsistent" is measuring its own overlap function, not the mappings. It must be recalibrated or replaced before anyone cites its output.
- **Monitoring and CI are unproven in operation.** The adapters work, the workflows parse, but no snapshot exists and no workflow has ever run on GitHub. The first real run will find things; that is expected, not a failure.
- **"Partial" still has no degree, and confidence still measures diligence, not correctness.** Both Pass 5 limitations survive into Pass 6, disclosed, unresolved.

**The honest headline.** "101 requirements, 387 evaluated pairs: 326 partial mappings, 61 evaluated non-mappings, 0 full mappings. A deterministic knowledge graph (1,145 nodes, 1,887 edges) and ten algorithms, four of which are prototypes. One honest benchmark FAIL. No attorney review. ISO/IEC 42001 standard text never reviewed."

---

## 8. Industry insights

Computed from the package data (all OBSERVED or DERIVED unless marked otherwise).

- **The Article 17 fix changes the EU picture materially.** EU mappings rise 70 → 90; EU Partial rises 65 → 83. The 13-aspect quality-management system was the package's largest under-mapping, and it is now the best-evidenced EU requirement. (OBSERVED)
- **The leverage order shifts with the new rows.** Greedy set-cover step-1/2 cumulatives move 13/25 → 14/26 on the Pass 6 data. The ordering is stable; the magnitudes move with the data, which is the correct behavior for a computed metric. (DERIVED)
- **Convergence is unchanged by the EU additions.** CA–NIST Jaccard remains 0.94; the mean remains 0.61. The Article 17 rows use ISO items already in the union, so convergence is stable while EU coverage grows — evidence that the additions are consistent with the existing mapping structure rather than a new island. (DERIVED)
- **Evidence burden concentrates further.** The heaviest requirements remain the California frontier-model duty and the Colorado disclosure duties; the EU additions spread burden across the quality-management items rather than concentrating it. (DERIVED)
- **The graph makes the orphan structure visible.** Six requirements are unmapped by design and appear as orphans in the graph — the same six the data dictionaries document. The graph does not hide them; it surfaces them. (OBSERVED)

---

## 9. Algorithm catalog summary

Ten algorithms implemented, one heuristic added, nine designed concepts reconciled. Full per-algorithm entries (formulation, inputs, outputs, assumptions, limitations, complexity, tests, literature comparison, classification) are in `ALGORITHM_CATALOG.md`.

| # | Algorithm | Classification | Status |
|---|---|---|---|
| 1 | Obligation Dependency Engine | Adaptation (graph centrality + dependency analysis) | Implemented, tested |
| 2 | Divergence Intelligence | Established baseline (Jaccard 1901) + adaptation (TF-IDF cosine) | Implemented, tested; negation-blindness documented (§5, D-5) |
| 3 | Evidence Sufficiency Intelligence | Original implementation | Implemented, tested |
| 4 | Change Blast Radius | Adaptation (dependency traversal) | Implemented, tested |
| 5 | Uncertainty Propagation | Original research hypothesis | Prototype — blocked on missing data |
| 6 | Obligation Collision Detection | Original research hypothesis | Prototype — blocked on missing data |
| 7 | Volatility Forecasting | Original research hypothesis | Prototype — backtest NOT VALIDATED (0 events) |
| 8 | Control Survivability | Original research hypothesis | Prototype — blocked on missing data |
| 9 | Source Integrity Engine | Adaptation (hash + provenance tracking) | Implemented, tested; 0 snapshots (monitoring not run) |
| 10 | Coverage Optimizer | Established baseline (set cover) + adaptation | Implemented, tested |

**Novelty verdict: none of the ten is novel.** That verdict is a strength of this package, not a weakness — it is stated in the catalog, consistent with the literature review, and independently confirmed.

---

## 10. Competitive differentiation

- **No standalone commercial crosswalk was found** in the market scan (21 November 2026). The closest rival, Alchemy Consulting (Leeds, David Viney), covers three frameworks in a free GitHub beta and has not launched. This package covers four frameworks, 101 requirements, 387 evaluated pairs, a deterministic knowledge graph, ten algorithms, a benchmark suite, and a local interface. That is the differentiation.
- **The audit tooling is the moat, not the mappings.** Any competitor can publish a spreadsheet. This package ships `verify_pass4.py`, `audit_main.py`, `audit_nist72.py`, `audit_iso_split.py`, `regulatory_intelligence.py`, `diff_report.py`, `check_links.py`, the graph engine, the algorithm suite, and 288 tests — all runnable from the repository root, standard library only, no network for the core checks. A buyer can re-run the audit. That is unusual in this market and it is verifiable.
- **The honesty posture is itself a differentiator.** A benchmark FAIL, four prototype algorithms, non-operational monitoring, and a "none novel" verdict are published in the open. A competitor claiming a clean record on the same data would have to explain the same gaps.
- **What this package does not claim:** it is not legal advice, not attorney-reviewed, not a certification, and ISO 42001 certification alone buys no EU AI Act presumption of conformity.

---

## 11. Implemented changes (Pass 6)

- **Knowledge graph:** `graph/` — construction engine, schema, validation, traversal, multi-hop impact, cycle detection, orphan detection, provenance, versioning, JSON + GraphML export. 1,145 nodes / 1,887 edges.
- **Algorithms:** `algorithms/` — ten algorithms plus the claim-evidence heuristic and CLI. 86 algorithm tests.
- **Monitoring:** `monitoring/` — five source adapters, SHA-256 change detection, versioned snapshots, human review queue. 34 sources. Not yet operational.
- **Benchmarks:** `benchmarks/` — 12 synthetic datasets, harness, metrics. 44 PASS / 1 FAIL / 1 INCONCLUSIVE.
- **Interface:** `interface/` — stdlib local server (127.0.0.1 only, 13 routes, 11 views) + CLI + `--export` (355 files).
- **Open-source engineering:** `ARCHITECTURE.md`, `ALGORITHM_CATALOG.md`, `RESEARCH_METHODOLOGY.md`, `BENCHMARKS.md`, `DATA_PROVENANCE.md`, `SECURITY.md`, `ROADMAP.md`, `CHANGELOG.md`, `CONTRIBUTING.md`, `README.md`, `.github/workflows/ci.yml` + `security.yml` (credential-free).
- **Mapping changes:** M-1, M-2 (Partial→None), M-3 (+20 Partial rows), M-4 (Gap reword). Net: +20 mappings, EU 70→90, Medium 129→149, High unchanged 238.
- **Documentation:** `CHANGE_MANIFEST.md` (every change with original/new/reason/evidence/verification), `KNOWN_LIMITATIONS.md`, Pass 6 addendum to `AUDIT_REMEDIATION_REPORT.md`, this report.
- **Verification corrections (this audit pass):** D-1–D-5 fixed (§5); inventory 118 → 119 with this report included.

---

## 12. Remaining recommendations

1. **Expert review of the two preserved questionable mappings** (CA-SB53-22757-12 × A.2.2; NIST-MEASURE-2-12-13 × A.5.5) and a fresh stratified strength sample. The Pass 5 sample said 9 of 29 Partial rows are weak-or-worse; that rate, not the headline count, is the number to improve.
2. **California-licensed attorney review before v1.0 and before sale.** Non-negotiable; this audit is not a legal opinion.
3. **Recalibrate or replace the claim-evidence heuristic** before anyone cites its output. A method that calls 300 of 387 mappings "inconsistent" is measuring itself.
4. **Close the F-3 gap.** Build the algorithm that reads Gap/Rationale text against Match_Strength — the one check the Pass 5 audit did by hand and no algorithm does.
5. **Wire up monitoring on the owner's schedule:** weekly until the 17 December 2026 PI-motion date passes, then quarterly from 18 February 2027. The first snapshot run will establish the source-integrity baseline that Algorithms 5–9 need.
6. **Run CI on GitHub and record the first real run.** The workflows parse and are credential-free; until they run, "CI configured" is the accurate claim and "CI passing" is not.
7. **Re-check the PI motion on/after 17 December 2026** and the EU consultation outcome after 8 January 2027.
8. **Do not push until the repository question is settled.** Staging is still blocked on the security-flagged clone; the owner's call (fresh copy vs check the flagged copy first) is outstanding.

---

## 13. Final release readiness + GitHub publication checklist

**Release checklist:**

| Item | Status |
|---|---|
| Counts verified (independent recount, zero discrepancies) | ✅ |
| All distributed scripts pass; exit codes correct | ✅ 130/130 checks at audit time (before the V-6 check), 288/288 tests |
| Graph deterministic, byte-identical rebuild | ✅ |
| Mapping changes source-backed, historical values retained | ✅ |
| Benchmarks run; the one FAIL reported honestly | ✅ 44/1/1 |
| Security demonstrations re-run live, fail closed | ✅ |
| Documentation defects D-1–D-5 fixed | ✅ |
| Monitoring built, not operational | ⚠️ Built; needs owner's schedule |
| CI configured, never run on GitHub | ⚠️ Configured; needs first run |
| Expert review of 2 preserved mappings | ⏳ Outstanding |
| Attorney review (California module) | ⏳ Not started |
| PI-motion re-check (17 Dec 2026) | ⏳ Dated trigger |
| Repository staging decision | ⏳ Owner's call outstanding |

**GitHub publication checklist:**

- [x] Repository contents complete (119 files, no temp files, no `__pycache__`, no runtime JSONs)
- [x] LICENSE (CC BY 4.0 folder-scoped for the crosswalk; root MIT untouched) and NOTICE present
- [x] README, CONTRIBUTING, SECURITY, ROADMAP present and accurate
- [x] No secrets, credentials, or private data in the repository (verified by grep + workflow inspection)
- [x] No fabricated badges; no workflow claimed as passing
- [x] `CHANGE_MANIFEST.md` records every change with evidence
- [x] `KNOWN_LIMITATIONS.md` records every open item
- [x] This audit report included in the package
- [ ] Owner's call on the security-flagged clone (fresh copy vs check flagged copy first)
- [ ] First CI run on GitHub recorded
- [ ] First monitoring snapshot run recorded

**Release statement.** This package is releasable as a public, open-source research platform with its limitations stated in the open. It is not releasable as a legal opinion, a certification, or a claim of full coverage — and it does not present itself as any of those. The verdict is PASS WITH CONDITIONS: the conditions are the five documentation fixes (done), expert review of two preserved mappings, attorney review before sale, and the dated re-checks in §4. Nothing in this report was invented, fabricated, or inflated; where the builder's claims could not be reproduced, this report says so — and in this pass, every claim reproduced.

*— Independent verification, 4 December 2026. Verification: `python3 scripts/verify_pass4.py` (130/130 at audit time; 131/131 after the V-6 audit-report check was added at integration), `python3 -m unittest discover -s tests` (288/288), `python3 -m benchmarks.harness --all` (44 PASS / 1 FAIL / 1 INCONCLUSIVE), graph rebuild byte-identical, EUR-Lex Art. 5 and Art. 17 read verbatim, interface smoke-tested live, security demonstrations re-run live.*
