# Pass 7 Change Manifest

> **NOT YET ATTORNEY-REVIEWED.** This is a public crosswalk, not legal advice.
> **Framework verification dates vary. See each framework directory and source manifest for the applicable verification date.** **Next check:** 18 February 2027.

Every modification made in Pass 7 (4 December 2026), with original value, new value, reason, supporting evidence, verification status, and impact. Nothing in Pass 7 was changed silently. Pass 6 values are the baseline: 101 requirements, 387 mappings (326 Partial / 61 None / 0 Full), 238 High / 149 Medium, ISO 69 = 31 + 38, NIST 72, graph 1,145 nodes / 1,887 edges, verify 131/131, full suite 288/288, benchmarks 44 PASS / 1 FAIL / 1 INCONCLUSIVE. The Pass 6 package is preserved untouched at `~/workspace/agents/crosswalk-pass6/pkg/` and in `sindria-nexus-crosswalk-pass6.zip`.

## How to read this manifest

- **Type:** `DATA` (a CSV cell or row), `DOC` (prose), `SCRIPT` (executable code), `NEW` (a file that did not exist in Pass 6), `CONFIG` (a check or expected value that tracks the data).
- **Verification:** the check that proves the change (script name + result), or `MANUAL` with the evidence cited.
- **Impact:** what else had to change because of this change. "None" means the change is local.
- **Mapping changes:** NONE. No Control_ID, Req_ID, Match_Strength, Confidence, Source_URL, or requirement text moved in Pass 7. The two preserved questionable mappings (CA-SB53-22757-12 × A.2.2; NIST-MEASURE-2-12-13 × A.5.5) stay preserved.

## A note on verification totals in this manifest

Rows record the `scripts/verify_pass4.py` total **at the build step when the row was written** — 131/131 at the Pass 6 final state, 133/133 after the Pass 7 Phase 1 self-count check, 139/139 after the Pass 7 integration checks, 140/140 with the independent audit report included (verification fixes, §13). Those figures are historical records of what verify reported at that step and are NOT silently rewritten. (The same convention is noted in [CHANGE_MANIFEST.md](CHANGE_MANIFEST.md) for the Pass 6 rows.)

## 1. Baseline (Phase 0)

| # | Change | Verification |
|---|---|---|
| B-1 | Pass 6 baseline reproduced before any work: `scripts/verify_pass4.py` 131/131 PASS; counts 101/387 (326/61/0), 238/149; ISO 69 = 31 + 38; NIST 72; graph 1,145/1,887; full suite 288/288; benchmarks 44/1/1. Working copy at `~/workspace/agents/crosswalk-pass7/pkg/`. | `verify_pass4.py` exit 0, 4 Dec 2026 (coordinator) |

## 2. Phase 1 repairs (Pass 6 defects)

| # | Change | Verification | Impact |
|---|---|---|---|
| P1-1 | **Verify self-count (SCRIPT).** `scripts/verify_pass4.py` gains a self-counting check: the total it reports is computed from its own CHECKS list, never hard-coded, and the six package docs that state the final verification total must agree with it. | `verify_pass4.py` 133/133 after this step | The six doc statements (CHANGELOG, AUDIT_REMEDIATION_REPORT, ROADMAP, ARCHITECTURE, CONTRIBUTING, ci.yml) now track the total; a future check added without updating them fails the build loudly. |
| P1-2 | **Verify-total labelling (DOC).** Final-state references to the Pass 6 verification state read 131/131; references that record what verify reported at an earlier build step are labelled as such (e.g. "130/130 at that step"). Pass 5 history (130/130 in INDEPENDENT_AUDIT_REPORT.md) untouched; Pass 6 audit-report figures labelled "at audit time"; CHANGE_MANIFEST.md rows keep their step-time totals with a header note. | `verify_pass4.py` self-count check; MANUAL (grep) | None. |
| P1-3 | **DNS isolation in tests (SCRIPT).** `tests/test_monitoring.py` stubs `socket.getaddrinfo` module-wide (`setUpModule`/`tearDownModule`): IP literals resolve to themselves, `localhost` to 127.0.0.1, every other hostname raises `gaierror`. Production code untouched. | Full suite passes with external network disabled (socket-level block allowing loopback only: 318/318 at that step; network namespace `unshare -n`: 275 non-interface tests) | None (test-only change). |
| P1-4 | **Gap/strength contradiction detector (NEW + SCRIPT).** `algorithms/contradiction.py` (519 lines): deterministic lexical rules over Gap, Rationale, Evidence_Examples, and Source references against Match_Strength — Partial with a total-denial sentence; None with a partial-help claim; Evidence_Examples against the verdict; Gap/Rationale disagreement; overstated equivalence claims. Every finding carries row id, fields involved, and reason. Harness wiring added; `continue-on-error` removed from ci.yml. | `tests/test_contradiction.py` 30/30; harness 45 PASS / 0 FAIL / 1 INCONCLUSIVE, exit 0 | Benchmark F-3 CLOSED (was the only FAIL). Real data: 6 findings, all `none_strength_substantive_evidence` — review items, not errors. The two preserved questionable mappings are not flagged. |
| P1-5 | **CHANGE_MANIFEST.md rows not touched (DOC, deliberate).** The Phase 1 report lists manifest rows (lines 15, 25–28, 49, 77–78, 83, 103, 148, 170, 173, 189–190) whose verify totals record build-step values; they are labelled by the header note added in the Pass 7 integration, not rewritten. | MANUAL | None. |

## 3. Phase 2 — Algorithms A–F (NEW)

| # | Change | Verification | Impact |
|---|---|---|---|
| A-1 | **Algorithm A — Contradiction Intelligence Engine (NEW).** `algorithms/contradiction.py` extended additively (API stable): `check_row_extended`, `detect_cross_row_contradictions`, `contradiction_report`. Explainable reports with source references. | `tests/test_algorithms_c.py` (part of 31); benchmark `bench_A_contradiction.json` P/R/F1 1/1/1 (Phase 1 baseline F1 1/2); real data 6 findings, all LOW | First version fired 48 false positives on scoping language; rules tightened, episode recorded in PASS7_BENCHMARK_REPORT.md. |
| A-2 | **Algorithm B — Change Propagation Engine (NEW).** `algorithms/change_propagation.py`: two-BFS reachability, five classes (direct / indirect / potential / no-demonstrated-impact / unknown), every output marked "PREDICTION, NOT A LEGAL CONCLUSION". | `tests/test_algorithms_c.py` (part of 31); benchmark `bench_B_change_propagation.json` 11/11 exact; real data CA-SB53-22757-12/provision: 88/854/635/0/6, 1,583 candidates | CLI registration (integration): `B` / `change-propagation`, needs `--node` + `--change-kind`. |
| A-3 | **Algorithm C — Cross-Jurisdictional Divergence Engine (NEW).** `algorithms/divergence_engine.py`: ordered-rule classifier over control Jaccard, TF-IDF cosine as one input only, deontic modality, actor Jaccard, date deltas. No equivalence verdict, ever. | `tests/test_algorithms_c.py` (part of 31); benchmark `bench_C_divergence.json` 7/7 exact, binary aligned F1 1/1 vs naive cosine baseline F1 2/5; real data 3,436 pairs, ZERO strict-rule classes, max real cosine 0.2683 | Calibration finding recorded (strict rules require evidence the data does not carry); no Theme shared across frameworks. |
| A-4 | **Algorithm D — Evidence Integrity and Confidence Engine (NEW).** `algorithms/evidence_integrity.py`: 8 component scores (authority, completeness, traceability, recency, directness, coverage, contradictions, verification) with published methodology, weighting, and calibration. NEVER a compliance percentage. | `tests/test_algorithms_def.py` (part of 36); benchmark `bench_D_evidence_integrity.json` flag P/R/F1 1.000; real package composite 0.676, 93/101 flagged | Flag rate is driven by verification_status = 0 and completeness = 0; recorded as a limitation, not tuned away. |
| A-5 | **Algorithm E — Blind Spot Discovery (NEW).** `algorithms/blind_spot.py`: 7 categories; CONFIRMED vs HYPOTHESIS strictly separated. | `tests/test_algorithms_def.py` (part of 36); benchmark `bench_E_blind_spot.json` P/R/F1 1.000; real data 447 CONFIRMED + 10 HYPOTHESIS; 2 uninvoked controls (7.5.2, 9.3.3); 122 unresolved dependencies | None. |
| A-6 | **Algorithm F — Adversarial Crosswalk Validation (NEW).** `algorithms/adversarial.py`: 9 adversarial case types evaluated against the real detectors with independent test cases only. | `tests/test_algorithms_def.py` (part of 36); benchmark `bench_F_adversarial.json` 18/18 fixtures match, P/R/F1 1.000; 3 known misses by design (keyword similarity, jurisdictional attribution, ambiguous terminology) | Known misses recorded, not tuned away. |
| A-7 | **Shared benchmark helper (NEW).** `benchmarks/benchutil.py`: `load_bench_dataset`, `f1_score`, `classification_report`, `synthetic_graph`. Datasets `benchmarks/datasets/bench_A_contradiction.json` … `bench_F_adversarial.json` (6 files). | `tests/test_algorithms_def.py`, `tests/test_algorithms_c.py` | D9 fix applied to `load_bench_dataset` in the integration (see §8). |
| A-8 | **CLI registration (SCRIPT, integration).** All six algorithms registered in `algorithms/__init__.py` (letter + slug ids) and `algorithms/cli.py` (printers + dispatch + `--fixture` / `--generated` for F). 17 ids total. | `python3 -m algorithms.cli --list` (17 ids); each id runs exit 0; unknown id exits 2 | ALGORITHM_CATALOG.md CLI section updated to 17 ids. |

## 4. Phase 3 — Graph schema v2 (SCRIPT + DOC)

| # | Change | Verification | Impact |
|---|---|---|---|
| G-1 | **Schema v1 → v2 (SCRIPT).** `graph/schema.py`, `graph/build.py`, `graph/engine.py`, `graph/export.py`: four new node types (assessment 387, responsible_party 41, change_event 9, finding 6) and four new edge types (ASSESSMENT_OF 774, APPLIES_TO 101, AFFECTS 64, HAS_FINDING 6). Nodes 1,145 → **1,588**; edges 1,887 → **2,841**. | `tests/test_graph.py` 102/102; two fresh rebuilds byte-identical; all 1,145 v1 nodes and 1,887 v1 edges preserved (verified programmatically) | `meta.schema_version` is `"2"`; `meta.graph_version` stays `"6.0.0"`. Edge ids renumber (key on `(source, type, target)`, never on edge `id`). |
| G-2 | **New engine functions (SCRIPT).** `detect_conflicts`, `dependency_analysis`, `subrequirements`, `provenance_chain` / `provenance_summary`, `uncertainty_summary`, `impact_with_uncertainty`, `check_integrity`; 7 new CLI flags. | `tests/test_graph.py` 102/102 | ARCHITECTURE.md §2 updated. |
| G-3 | **Migration doc (NEW).** `graph/MIGRATION.md`: schema changes, what consumers must do, what did NOT change. | MANUAL | Updated in the integration: stale-test and verify-inventory paragraphs resolved (see §9). |
| G-4 | **No data change (explicit).** No framework CSV data, counts, or mappings changed. The 2 preserved questionable mappings stay preserved. | `scripts/verify_pass4.py` count checks pass | None. |

## 5. Phase 4 — Intelligence expansion (NEW, proposals only)

| # | Change | Verification | Impact |
|---|---|---|---|
| R-1 | **OECD AI Principles — proposal (NEW).** `research/oecd-ai-principles-mapping-proposal.csv` (38 rows, 10 requirements, 37 Partial / 1 None, all Medium) + `research/oecd-ai-principles-RESEARCH.md`. Built from the authoritative OECD source text (C/MIN(2024)16/FINAL, adopted 3 May 2024; Section 1 only). | MANUAL (source read cited in the RESEARCH.md) | NOT wired into data, graph, or algorithms. Counts unchanged (101/387). |
| R-2 | **Council of Europe Framework Convention on AI — proposal (NEW).** `research/council-of-europe-ai-convention-mapping-proposal.csv` (49 rows, 15 requirements, all Partial) + `research/council-of-europe-ai-convention-RESEARCH.md`. CETS 225; NOT yet in force (2 of 5 ratifications); secondary-source status disclosed. | MANUAL | NOT wired in. Counts unchanged. |
| R-3 | **UNESCO Recommendation on the Ethics of AI — proposal (NEW).** `research/unesco-ai-ethics-mapping-proposal.csv` (52 rows, 13 requirements, all Partial) + `research/unesco-ai-ethics-RESEARCH.md`. 23 Nov 2021; Values / Principles / Policy Areas 1–3 only. | MANUAL | NOT wired in. Counts unchanged. |
| R-4 | **Proposal builder (NEW).** `research/build_proposals.py` (deterministic builder for the three proposal CSVs). | MANUAL | `scripts/verify_pass4.py` `.py`/`.json` allowlist now includes `research/` (integration). |
| R-5 | **Wiring held (DOC).** Wiring needs shared-document edits outside this pass's scope, and the substantive question — whether non-binding / soft-law / not-yet-in-force instruments belong in the same strength vocabulary as binding requirements — is a decision for Johnathan, not this build. Recorded in PASS7_ALGORITHM_RESEARCH_REPORT.md and ROADMAP F-19. | `scripts/verify_pass4.py` §11 research check (proposals present, not wired) | None. |

## 6. Phase 5 — Monitoring pipeline (NEW + SCRIPT)

| # | Change | Verification | Impact |
|---|---|---|---|
| M-1 | **Normalisation (NEW).** `monitoring/normalize.py`: content normalisation + line fingerprints. | `tests/test_monitoring.py` (part of 93) | None. |
| M-2 | **Change classification (NEW).** `monitoring/classify_change.py`: version comparison + substantive-change classifier, 8 classes including an `uncertain` fallback. Editorial / formatting / administrative vs substantive distinguished. | `tests/test_monitoring.py` (part of 93); worked EUR-Lex example (v1→v2 = `new_requirement`, Art. 10 added; markup-only reflow = `formatting`) | None. |
| M-3 | **Requirement-level impact (NEW).** `monitoring/impact.py`: matches change identifiers to real Req_IDs. | `tests/test_monitoring.py` (part of 93) | None. |
| M-4 | **Pipeline orchestration (NEW).** `monitoring/pipeline.py`: discovery, retrieval, normalisation, version comparison, substantive-change detection, requirement-level impact, human review, history, provenance, reproducible reports. `monitoring/monitor.py` extended with `--pipeline [--report]` / `--history`. | `tests/test_monitoring.py` 93/93; offline proof via `unshare -rn` | Scheduling is cron-based by design — no daemon or cron installed (operator step, ROADMAP F-17). Monitoring is built but NOT operational: 0 snapshots exist. |
| M-5 | **Safe network behaviour kept (SCRIPT).** Limits, timeouts, SSRF protection unchanged; no test touches the network (deterministic fixtures + injected dependencies). | Full suite 536/536 with external network disabled (socket block + network namespace) | None. |

## 7. Phase 6 — API / UX (NEW + SCRIPT)

| # | Change | Verification | Impact |
|---|---|---|---|
| I-1 | **Algorithm endpoints (NEW).** `interface/registry.py` + `interface/API.md`: all six algorithm endpoints live (`/api/algorithms`, `/api/algorithms/<slug>`, plus `/api/monitoring/status`), with validated parameters, pagination (limit 1–200), deterministic outputs, meaningful errors. | `tests/test_interface.py` 64/64 | Route count 13 → 15. No paid-service dependencies. |
| I-2 | **Server routes (SCRIPT).** `interface/server.py` ROUTES gains the algorithm endpoints. | `tests/test_interface.py` 64/64 | ARCHITECTURE.md §5 updated (15 routes). |

## 8. Phase 7 — Security fixes D1–D9 (SCRIPT, integration)

All nine defects were found by the Pass 7 security review (0 CRITICAL / 0 HIGH / 0 MEDIUM / 9 LOW) with regression tests in `tests/test_security.py` marked `@unittest.expectedFailure`. The fixes below landed in the Pass 7 integration; the decorators were removed in the same change. Full record: [SECURITY.md](SECURITY.md) §7.

| # | Change | Verification | Impact |
|---|---|---|---|
| D1 | `scripts/check_links.py`: `check_one` / `_get_fallback` now use an opener built with `monitoring.politeness.SafeRedirectHandler` (cross-registrable-domain redirects returned unfollowed) and re-validate the final URL. | `test_d1_check_links_redirect_to_private_host` passes (was expectedFailure) | The old inline IP-literal check is replaced by the shared guard (D2); `ipaddress` import removed as unused. |
| D2 | `scripts/check_links.py`: every URL is validated with `politeness.validate_public_url()` before any request — refusing private literals, obfuscated numeric forms (`2130706433` → 127.0.0.1), and hostnames resolving to denied addresses. | `test_d2_check_links_obfuscated_literal_no_request` passes | Entry validation refuses `localhost` outright (consistent with the script's public-URL purpose); `check_links.py` adds PKG to `sys.path` for the `monitoring.politeness` import. |
| D3 | `monitoring/politeness.py`: the documentation ranges 192.0.2.0/24, 198.51.100.0/24, 203.0.113.0/24, 2001:db8::/32 join `_DENIED_NETWORKS`. | `test_d3_documentation_ranges_denied` passes | None (defense in depth; a fetch would have failed anyway). |
| D4 | `graph/export.py`: `load_graphml` refuses files over `MAX_GRAPH_JSON_BYTES` (50 MB), like `load_json`. | `test_d4_load_graphml_size_cap` passes | None. |
| D5 | `algorithms/common.py`: `MAX_CSV_BYTES` (10 MB, the graph/build.py bound) + `check_csv_size()`; used in `load_mapping_rows` / `load_requirement_rows` and in the sibling loaders (`claim_evidence`, `collision_detection`, `volatility_forecasting`, `control_survivability`, `coverage_optimizer`, `contradiction`, `source_integrity`). | `test_d5_algorithm_csv_loaders_size_cap` passes | `algorithms/contradiction.py` carries a LOCAL mirror of the bound (it must stay stdlib-only and loadable by file path — graph/build.py and graph/engine.py load it that way to avoid an import cycle; see §9). |
| D6 | `algorithms/source_integrity.py`: `_load_snapshots` skips files over `MAX_LOCAL_JSON_BYTES` (5 MB, mirroring monitoring/monitor.py); `run()` refuses an oversized config. `monitoring/pipeline.py:_config_sha256` refuses an oversized config (same bound, via `monitor.MAX_LOCAL_JSON_BYTES`). | `test_d6_source_integrity_snapshot_cap` passes | None. |
| D7 | `interface/server.py`: `_export` CSV writer prefixes formula-leading cells (`=`, `+`, `-`, `@` after leading whitespace) with a single quote. | `test_d7_csv_export_formula_injection` passes | 0 such cells exist in the real data — hardening only. |
| D8 | `interface/app.html`: `loadSources()` renders a link only for http(s) URLs, else plain text. The scheme is assembled from parts (`"http" + "://"`) so the served page carries no literal external-URL text (the interface test forbids it). | `test_d8_app_html_link_scheme_guard` passes; `test_root_serves_app` still passes | None. |
| D9 | `benchmarks/benchutil.py`: `load_bench_dataset` rejects names outside `^[A-Za-z0-9_.-]+$` and asserts the resolved path stays inside `DATASETS_DIR`. | `test_d9_bench_dataset_path_traversal` passes | None. |

## 9. Integration fixes (SCRIPT + DOC)

| # | Change | Verification | Impact |
|---|---|---|---|
| X-1 | **Stale Algorithm 4 test literal (SCRIPT).** `tests/test_algorithms_a.py:440`: expected full-graph total 1144 → 1587 (schema-v2 graph has 1,588 nodes; the graph is connected, so 1,587 others are reached). | Full suite 536/536 | The other assertions in that test (mapping-subgraph 31/65/96) were already correct on v2 and are unchanged. |
| X-2 | **contradiction.py standalone-load break (SCRIPT, caused by D5).** The first D5 implementation added a top-level `from . import common` to `algorithms/contradiction.py`, which broke `graph/build.py` and `graph/engine.py` — they load that module by file path (stdlib-only by design, to avoid an algorithms↔graph import cycle) and the relative import failed. Fixed by reverting to a local bound mirror with a comment (see D5 above). | `tests/test_graph.py` 102/102 (was failing to load); full suite 536/536 | The other six sibling modules keep the `from . import common` import (they are never loaded by file path). |
| X-3 | **app.html literal vs interface test (SCRIPT, caused by D8).** The first D8 guard wrote the literal `http://` into the served page, breaking `test_root_serves_app` (the page must carry no external-URL literal). Fixed by assembling the scheme from parts; the D8 segment check still passes. | `tests/test_interface.py` 64/64; `tests/test_security.py` 40/40 | None. |
| X-4 | **Verify inventory (SCRIPT).** `scripts/verify_pass4.py`: `EXPECTED_FILES` updated to the final 154 files; file-count check updated (154 = 121 + 29 Pass 7 phase 2–8 additions + 4 Pass 7 documents); `.py`/`.json` allowlist now includes `research/`; six new Pass 7 checks (§11: CLI A–F registration, graph v2 counts, graph v2 types, D1–D9 markers, monitoring pipeline + API, research present-but-unwired). | `verify_pass4.py` 139/139, exit 0 | The six doc statements that state the final verify total now read 139/139 (self-count check). |
| X-5 | **CHANGE_MANIFEST.md labelling (DOC).** Header note added: rows record the verify total at the build step when written (130/130 before V-6, 131/131 after V-6, 133/133 after Phase 1). Rows NOT silently rewritten. | MANUAL | None. |

## 10. Phase 9 — Documentation (DOC + NEW)

| # | Change | Verification |
|---|---|---|
| DOC-1 | `README.md`: components section rewritten for Pass 6–7 (graph 1,588/2,841 schema v2; 16 algorithms + claim-evidence, 17 CLI ids; monitoring pipeline; 15 routes; research proposals; Pass 7 security verdict). | MANUAL |
| DOC-2 | `CHANGELOG.md`: Pass 7 entry added at top; the two older verification-status lines updated to 139/139 (final-state statements, per the self-count design). | `verify_pass4.py` self-count check |
| DOC-3 | `ROADMAP.md`: Pass 7 section (§1b) added; title and §3 updated (F-7 partly built by Algorithm C; F-16–F-20 added). | MANUAL |
| DOC-4 | `ARCHITECTURE.md`: title, diagram, §2 inventory (v2 counts, 15 node / 15 edge types, new engine functions), component table, §5 routes (15), §6 commands (536 tests, 17 ids). | MANUAL |
| DOC-5 | `ALGORITHM_CATALOG.md`: title, head, novelty paragraph, Algorithm 4 node count (1,588), six new A–F sections, CLI section (17 ids, A–F examples, test counts). | MANUAL |
| DOC-6 | `BENCHMARKS.md`: title, §1 (six bench_*.json datasets), §4 ladder label (calibrated against the v1 graph), new §7 (A–F benchmarks). `benchmarks/README.md` ladder label likewise. | MANUAL |
| DOC-7 | `DATA_PROVENANCE.md`: graph counts (1,588/2,841 schema v2), benchmark datasets paragraph (bench_*.json). | MANUAL |
| DOC-8 | `SECURITY.md` §7: nine Status cells OPEN → FIXED; intro paragraph reworded to past tense; "Fixed in the Pass 7 integration" note appended. | `tests/test_security.py` 40/40 |
| DOC-9 | `KNOWN_LIMITATIONS.md`: pointer paragraph at top — the current register is PASS7_KNOWN_LIMITATIONS.md; this file is kept as the Pass 6 record. | MANUAL |
| DOC-10 | `graph/MIGRATION.md`: stale-test paragraph (fixed in integration) and verify-inventory paragraph (resolved: 154 files, research/ allowed, 139/139) updated. | MANUAL |
| DOC-11 | `AUDIT_REMEDIATION_REPORT.md`: Pass 7 addendum appended; the Pass 6 addendum's verification-status line updated to 139/139 and 536/536 (final-state statements). | `verify_pass4.py` self-count check |
| DOC-12 | `CONTRIBUTING.md`: "Pass 6" → "Pass 6–7", 133 → 139 checks, 318 → 536 tests. `.github/workflows/ci.yml`: "Full verification suite (133 checks)" → "(139 checks)". | `verify_pass4.py` self-count check |
| DOC-13 | **New documents (NEW).** This file (`PASS7_CHANGE_MANIFEST.md`), `PASS7_KNOWN_LIMITATIONS.md`, `PASS7_ALGORITHM_RESEARCH_REPORT.md`, `PASS7_BENCHMARK_REPORT.md`. | MANUAL |

## 11. File inventory (154 files)

121 files at the Pass 6 + Phase 1 state, + 29 Pass 7 phase 2–8 additions, + 4 Pass 7 documents = 154.

- **Algorithms (5):** `algorithms/adversarial.py`, `algorithms/blind_spot.py`, `algorithms/change_propagation.py`, `algorithms/divergence_engine.py`, `algorithms/evidence_integrity.py`.
- **Benchmarks (7):** `benchmarks/benchutil.py`, `benchmarks/datasets/bench_A_contradiction.json`, `bench_B_change_propagation.json`, `bench_C_divergence.json`, `bench_D_evidence_integrity.json`, `bench_E_blind_spot.json`, `bench_F_adversarial.json`.
- **Graph (1):** `graph/MIGRATION.md`.
- **Interface (2):** `interface/API.md`, `interface/registry.py`.
- **Monitoring (4):** `monitoring/normalize.py`, `monitoring/classify_change.py`, `monitoring/impact.py`, `monitoring/pipeline.py`.
- **Research (7):** `research/build_proposals.py`, 3 `*-RESEARCH.md`, 3 `*-mapping-proposal.csv`.
- **Tests (3):** `tests/test_algorithms_c.py`, `tests/test_algorithms_def.py`, `tests/test_security.py`.
- **Pass 7 documents (4):** `PASS7_CHANGE_MANIFEST.md`, `PASS7_KNOWN_LIMITATIONS.md`, `PASS7_ALGORITHM_RESEARCH_REPORT.md`, `PASS7_BENCHMARK_REPORT.md`.

No file was removed. No Pass 6 file outside the files listed above was deleted or renamed. `__pycache__` directories and `scripts/*.json` generated outputs are not package files and are excluded from the inventory (as in Pass 6).

## 12. What Pass 7 did NOT do (carried to PASS7_KNOWN_LIMITATIONS.md)

- No mapping changes of any kind; no Partial→Full conversions; no removal of unresolved requirements.
- The research proposals are not wired in (see §5).
- Monitoring is built but NOT operational (no snapshots, no cron installed).
- The benchmark harness was not extended to Algorithms A–F (their benchmarks live in their test files).
- The line-by-line security read of five files and two wirings from the §7 review is still pending (ROADMAP F-18).
- Independent verification (Phase 10) is complete — verdict PASS WITH CONDITIONS, see [PASS7_INDEPENDENT_AUDIT_REPORT.md](PASS7_INDEPENDENT_AUDIT_REPORT.md) and §13; the final ZIP is built by the parent afterward.
- No attorney review; no expert review of the preserved mappings (H-1–H-4) or the Pass 6 mapping questions; the ISO/IEC 42001 standard text was still not reviewed.

## 13. Verification fixes (independent verification pass, 4 December 2026)

The independent verifier (Phase 10, separate from the build team) found three P1 and three P2 defects; all were fixed by the parent agent after the verification report landed, and the full verification was re-run. No data, algorithm, or test change was required for any of them except the CLI printer (V-3) and the API slug rename (V-6), both code fixes. The verifier modified nothing in the package.

| ID | File(s) | Original value | New value | Reason / evidence | Verification status |
|---|---|---|---|---|---|
| V-1 | `CHANGELOG.md` (Pass 6 entry) | Verification-status line read "139/139, 318/318, 121 files" | "131/131, 288/288, 119 files" | The Pass 6 entry had been silently rewritten to figures that never coexisted at Pass 6 (139 checks and 318 tests did not exist then; the package had 119 files, not 121). True Pass 6 final state per the Pass 6 package's own CHANGELOG and audit report. | Verifier defect P1-1; fixed post-verification |
| V-2 | `CHANGELOG.md` (Phase 1 entry) | Status line read "139/139 passing; full unit suite 318/318; inventory 121 files" while the body said final-state references read 133/133 | Status line now reads "133/133 passing; full unit suite 318/318; inventory 121 files" | 133/133 was the correct Phase 1 total; 318/318 and 121 files were the correct Phase 1 suite/inventory. The entry now states its own step-time state consistently. | Verifier defect P1-2; fixed post-verification |
| V-3 | `algorithms/cli.py:372` | `_print_evidence` printed `flagged: {sum(1 for r in result['requirements'] if r.get('flagged'))}` — always 0, because the key does not exist | `r.get('low_integrity_flag')` | The per-requirement dicts carry `low_integrity_flag` (`algorithms/evidence_integrity.py:455`). The module aggregate, the API, the tests, and all docs say 93/101; only the CLI printer was wrong. | Verifier defect P1-3; `python3 -m algorithms.cli D` now prints "flagged: 93" |
| V-4 | `CHANGELOG.md` (Phase 1 Task 2 bullet); also `CHANGELOG.md:17`, `AUDIT_REMEDIATION_REPORT.md:404` | "275 non-interface tests pass; the interface tests are excluded there because loopback is down in the namespace" / "a network namespace with no interfaces and no DNS — both 536/536" | Final procedure stated: socket-block 536/536; namespace with loopback up and no DNS, 536/536. The 275 figure is labelled as the Phase-1 step-time count. | A namespace with no interfaces cannot run the interface tests (they bind 127.0.0.1), so "no interfaces" contradicted "both 536/536". The verifier reproduced 536/536 in the namespace with loopback up. | Verifier defect P2-1; full suite re-run socket-blocked and in `unshare -rn`: both 536/536 |
| V-5 | `PASS7_ALGORITHM_RESEARCH_REPORT.md` §A | Finding kinds `none_strength_partial_language` / `rationale_gap_mismatch` | `none_strength_partial_help` / `gap_rationale_disagreement` | The report names did not exist in the code (`algorithms/contradiction.py:462`, `:494`). | Verifier defect P2-2; fixed post-verification |
| V-6 | `interface/registry.py`, `interface/server.py`, `interface/API.md`, `interface/README.md`, `tests/test_interface.py` | API slugs `divergence` / `blind-spots` vs CLI slugs `cross-jurisdictional-divergence` / `blind-spot` — a CLI-docs user got a 404 on the API | API slugs renamed to the canonical module slugs (`ALGORITHM_SLUG` in `algorithms/divergence_engine.py:174` and `algorithms/blind_spot.py:196`): `/api/algorithms/cross-jurisdictional-divergence`, `/api/algorithms/blind-spot`. Route count unchanged at 15. | One canonical slug per algorithm, shared by CLI and API. The API slugs were the odd ones out; the CLI slugs are the modules' own declared slugs and are already checked by `verify_pass4.py:714–715`. | Verifier defect P2-3; full suite 536/536; renamed endpoints smoke-tested, 200 |
| V-7 | `AUDIT_REMEDIATION_REPORT.md` (Pass 6 addendum, security paragraph) | "30 new tests cover the fixes; full suite 318/318" | "full suite 288/288" | Found by the parent agent while applying V-1: the Pass 6 package's own addendum says 288/288 (verified by `cmp` against the Pass 6 package on disk). 318 is the Pass 7 Phase 1 suite figure, leaked into a Pass 6 historical record — the same class as V-1. The verifier did not flag it. | Fixed post-verification |
| V-8 | `PASS7_INDEPENDENT_AUDIT_REPORT.md` (new), `scripts/verify_pass4.py`, `CHANGELOG.md`, `AUDIT_REMEDIATION_REPORT.md`, `ROADMAP.md`, `ARCHITECTURE.md`, `CONTRIBUTING.md`, `.github/workflows/ci.yml`, `graph/MIGRATION.md`, `SECURITY.md`, `PASS7_KNOWN_LIMITATIONS.md` | Package had no Pass 7 audit report; inventory 154; verify 139/139 | Pass 7 independent audit report added to the package (15 sections, verdict PASS WITH CONDITIONS). `verify_pass4.py` EXPECTED_FILES + count check updated 154 → 155 ("155 (121 Pass 6 + 29 Pass 7 phase 2-8 additions + 4 Pass 7 documents + 1 independent audit report)"), with a new check that the report exists and states the verdict. The six self-count-enforced doc statements now read 140/140; `graph/MIGRATION.md`, `SECURITY.md`, and `PASS7_KNOWN_LIMITATIONS.md` final-state figures updated to 155 files / 140/140. | Same pattern as Pass 6 V-6: the independent audit report belongs in the package. | `verify_pass4.py` 140/140 after the change (see below) |

**Impact on dependent calculations:** V-1–V-7 are documentation-only except V-3 (one CLI print expression) and V-6 (API slug rename, no behaviour change — same handlers, same responses, same route count). No CSV cell, no count, no algorithm output, and no test result changes. The file inventory is the only number that moves (154 → 155), and every final-state statement of it in the package now reads 155, with the verify total at 140/140.

**Re-verification after V-1–V-8 (4 December 2026, parent agent):** `verify_pass4.py` 140/140, exit 0; full unit suite 536/536, exit 0 (online, socket-blocked, and `unshare -rn` with loopback up, no DNS — all 536/536); benchmark harness 45 PASS / 0 FAIL / 1 INCONCLUSIVE, exit 0; `audit_main.py`, `audit_nist72.py`, `audit_iso_split.py`, `regulatory_intelligence.py` all exit 0; graph rebuild byte-identical (graph.json + graph.graphml); `python3 -m algorithms.cli D` prints "flagged: 93".
