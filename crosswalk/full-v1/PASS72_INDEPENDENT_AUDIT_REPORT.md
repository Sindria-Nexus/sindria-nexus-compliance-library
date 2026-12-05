# Independent Audit Report — Sindria Nexus Crosswalk, Pass 7.2 (Phase 12 re-run)

**Package audited:** `Sindria-Nexus-Crosswalk-Pass7.2.zip` (280 files)
**ZIP sha256:** `0982582e1d0c157989ca3343ea038cc4c3ee9950bb990b9277fd86f0b4aae537`
**Audit date:** 4 December 2026 (US Eastern)
**Auditor:** Phase 12 independent verifier (re-run) — a separate agent from the coordinator who built the package. No part of this report takes the coordinator's word for anything; every number below comes from a command run or a file read in this audit, on a fresh extract.
**Extract:** `/tmp/pass72-phase12-rerun/` (fresh unzip of the ZIP above)
**Baseline for comparison:** Pass 7.1 package at `~/workspace/agents/crosswalk-pass7-1/pkg/` and ZIP `~/workspace/your_files/sindria-nexus-crosswalk-pass7-1.zip` (222 files; sha256 `b9ec396545614a5b4d73221ea1be4e942505643461b4c0912499281dc76a9b31`)

## Verdict: PASS WITH CONDITIONS

All four defects from the first Phase 12 run are verified fixed by independent reproduction. The pristine sequence passes end to end (verify 154/154, full suite Overall PASSED, coverage 89.8% with all four stages truthfully reported). Every preserved count, every sampled manifest entry, every assembly fix, both live source spot-checks, and the ZIP integrity check reproduce exactly.

Two P3 documentation discrepancies remain in `PASS72_CHANGE_MANIFEST.md` (wrong freshness counts in A-05; a stale ZIP hash in A-13). Neither affects data, code, or any verification outcome, but both are statements in the shipped record that do not match what an independent re-run measures, so the verdict is PASS WITH CONDITIONS rather than a clean PASS. The conditions are the two doc corrections in §11.

No attorney review, legal approval, or human expert approval exists for this package. The 100 PQC crosswalk rows remain unreviewed by any human expert; automated validation is not expert approval. Nothing in this report changes that.

---

## 1. History — first run FAIL, fixes, this re-run

The first Phase 12 verifier returned **FAIL** on the previous ZIP with four defects. The coordinator fixed all four; this report is the re-verification of the fixed package on a fresh extract of the rebuilt ZIP. The fixes were verified independently — none was assumed to work.

| Defect | Severity | What was wrong | Fix claimed | This re-run |
|---|---|---|---|---|
| D-1 | P1 | verify failed 153/154 on a pristine extract: `CHANGELOG.md` linked to generated `PASS72_TEST_RESULTS.md`, which the ZIP excludes, while the relative-links check required the target to exist | The four generated-output filenames are exempted from the relative-links check by exact filename only, defined once above the check in `scripts/verify_pass4.py` and shared with the inventory check; the CHANGELOG link is kept | **Verified fixed.** Exemption present at `scripts/verify_pass4.py:469-471`, exact-filename set, single definition shared with §8. Pristine verify: 154/154, exit 0. Negative test (scratch copy, genuinely broken link added): 153/154, exit 1, link named. (§5.1) |
| D-2 | P2 | `scripts/run_coverage.py` took stage statuses from `python -m trace`'s exit code, which is always 0 — it reported passes for failed stages | Each stage is run DIRECTLY first (trace prefix stripped; `--module <name>` runs as `python -m <name>`); status/exit code come from the direct run; the traced run supplies coverage data only; `--merge-only` reports "unknown" | **Verified fixed.** Code, recorded JSON fields, and a negative test all confirm it. (§5.2) |
| D-3 | P2 | Release notes overstated preservation as "222 baseline files byte-identical" | Notes now state the measured split: 174/222 byte-identical, 48 differ (all documented intentional Pass 7.2 changes), all 8 framework CSVs byte-identical | **Verified fixed.** Independent hash comparison reproduces 174/222 exactly; all 48 differing files are documented; all 8 framework CSVs byte-identical; release notes state the split and note the correction. (§5.3) |
| D-4 | P3 | Coverage claimed 89.8% (10,869/12,102); first verifier observed 89.9% (10,874/12,102) | Re-recorded from a post-fix pristine run as 89.8% (10,871/12,104 lines) | **Verified fixed.** This re-run's pristine coverage run measured exactly 89.8% (10,871/12,104 lines). (§3.3) |

---

## 2. Scope and method

Work was done ONLY in the fresh extract `/tmp/pass72-phase12-rerun/`, except read-only comparison against the Pass 7.1 baseline and scratch copies under `/tmp` for negative tests. Nothing in the extract was modified except this report file and the transient generated outputs the runners themselves write (removed afterwards; see §10). The Pass 7.1 package, the Pass 7.1 ZIP, the coordinator's working copy, and the separate PQC hub build were not touched. Nothing was pushed or committed to GitHub.

Method, in order:

1. **Pristine sequence first:** confirmed all four generated outputs absent from the fresh extract, then ran `python3 scripts/verify_pass4.py` FIRST, before any runner invocation; then `python3 scripts/run_full_suite.py --package-root /tmp/pass72-phase12-rerun`; then `python3 scripts/run_coverage.py --package-root /tmp/pass72-phase12-rerun`.
2. **Fix verification:** read the D-1 exemption and D-2 runner code; ran negative tests on scratch copies (never in the extract); reproduced the 174/222 split by independent hashing; re-ran the source-verification engine, the collision-detection algorithm, the regulatory-intelligence exposure function, and the PQC capability-A run over the adapter output.
3. **Counts:** recomputed every preserved count directly from the framework CSVs (requirements, mappings, Match_Strength, Confidence, NIST subcategory expansion).
4. **Manifest:** seeded random sample (seed 20261204) of A-01–A-14 plus the required A-13 entry; each sampled change checked against the extract.
5. **ZIP integrity:** entry list and per-file sha256 compared against the extract.
6. **Live spot-checks:** fetched the EUR-Lex CRA text and the cited NSA CNSA FAQ URL with the browser text fetcher and read what they serve.
7. **Cleanup:** removed all runner-generated outputs and re-verified the extract against the ZIP (set + sha256).

Terms used below: **OBSERVED** = a command I ran or a file I read in this audit; **DERIVED** = arithmetic over observed values; **INFERRED** = a conclusion drawn from observed evidence, labelled as such; **HYPOTHESIS** = an untested explanation, labelled as such.

---

## 3. Pristine sequence (the acceptance gate)

### 3.1 Stage 1 — verify FIRST

Pre-condition OBSERVED before any runner invocation: `PASS72_TEST_RESULTS.md`, `PASS72_TEST_RESULTS_FULL.json`, `PASS72_COVERAGE.md`, `PASS72_COVERAGE.json` all absent from the fresh extract; no `__pycache__`, no `test-results/`.

Command: `python3 scripts/verify_pass4.py` (working directory `/tmp/pass72-phase12-rerun`, Python 3.12.3).

Result: **154/154 checks pass — ALL VERIFICATION CHECKS PASS, exit 0.**

Tail of output (OBSERVED):

```
PASS pqc validator exits 0 (all PQC validation checks pass) — ALL PQC VALIDATION CHECKS PASS
PASS pqc watchlist: 16 rows, expected headers — 16 rows
PASS pqc benchmark datasets: 3 synthetic files with ground truth
PASS pqc capability A: verdicts on the synthetic inventory — {'vulnerable': ['SYN-A1', 'SYN-A3', 'SYN-A6', 'SYN-A7'], 'draft-only': ['SYN-A5'], 'clean': ['SYN-A2'], 'unassessed': ['SYN-A4']}
PASS pqc capability B: ranking on the synthetic inventory (Z=10)
PASS pqc capability G: fragment catalogue lifecycle states
PASS pqc capability specs: A-H specified, A/B/G prototyped
PASS pqc crosswalk: 100 rows, unique ids, URLs+rationales non-empty, categories in taxonomy — 100 rows
PASS pqc source catalogue: 82 rows, unique ids — 82 rows
PASS self-count: CHANGELOG Pass 7.2 entry states the verify total — total=154; Pass 7.2 entry missing or stale
PASS self-count: docs state the verify total this script reports — total=154; mismatched=[]

154/154 checks pass
ALL VERIFICATION CHECKS PASS
```

Notable individual checks OBSERVED in the full output: relative links 0 broken (111 files scanned); package file inventory 280 expected files, no unexpected files; graph schema v2 1,588 nodes / 2,841 edges; pqc fragment 24 nodes / 45 edges; pqc merge combined 1,612 nodes / 2,886 edges; contradiction detector 6 findings over 387 rows (findings are review items, not errors).

### 3.2 Stage 2 — full suite

Command: `python3 scripts/run_full_suite.py --package-root /tmp/pass72-phase12-rerun` (duration ~85 s).

Result: **Overall: PASSED, exit 0.**

| Stage | Command | Result | Status | Duration |
|---|---|---|---|---|
| Main verification (Pass 4) | `/usr/bin/python3 scripts/verify_pass4.py` | 154/154 | passed | 1.6 s |
| PQC validation | `/usr/bin/python3 pqc/validation/validate_pqc.py` | 66/66 | passed | 0.4 s |
| Full unit tests | `/usr/bin/python3 -m unittest discover -s tests -v` | 976 passed, 0 failed, 0 errors, 2 skipped (ran 978) | passed | 75.0 s |
| Benchmarks | `/usr/bin/python3 -m benchmarks.harness --all --json /tmp/tmp8asgx_52/benchmarks.json` | 45 PASS, 0 FAIL, 0 ERROR, 1 INCONCLUSIVE | passed | 8.2 s |

Run header OBSERVED: `2026-12-04 21:43:56 EST / 2026-12-05 02:43:56 UTC`, Python 3.12.3, Linux 7.0.0-44-generic (x86_64). Per-test-file counts OBSERVED (27 files, all 0 failed / 0 errors; the 2 skips are both in `test_source_verification`, 37 passed / 39 ran). The two skipped tests are the frozen-baseline tests, skipped because `/tmp/pass72-baseline` is absent in this environment — the same reason stated in the manifest (A-05).

Standalone PQC validator re-run (OBSERVED, separate command): `python3 pqc/validation/validate_pqc.py` → **66/66 PQC checks pass, ALL PQC VALIDATION CHECKS PASS, exit 0.**

### 3.3 Stage 3 — coverage

Command: `python3 scripts/run_coverage.py --package-root /tmp/pass72-phase12-rerun` (duration ~14 min; the traced unit-test stage dominates).

Result: **all four stages "passed", exit 0. Coverage 89.8% (10,871/12,104 lines).**

OBSERVED output:

```
[main-verification] passed (15.5s)
[pqc-validation] passed (2.3s)
[unit-tests] passed (660.6s)
[benchmarks] passed (75.4s)
Coverage: 89.8% (10871/12104 lines)
JSON: /tmp/pass72-phase12-rerun/PASS72_COVERAGE.json
Markdown: /tmp/pass72-phase12-rerun/PASS72_COVERAGE.md
```

`PASS72_COVERAGE.json` totals OBSERVED: 53 modules, 45 with coverage data, 8 never executed; executed lines 10,871; missed lines 1,233; total executable lines 12,104; coverage_pct 89.8. This reproduces the claimed D-4 figure **exactly** — no run-to-run variation on this run (the manifest notes a few lines' variation is expected; none occurred here).

Per-stage records OBSERVED in the JSON (D-2 fields):

| Stage | status | direct_command | direct_exit_code | exit_code | detail |
|---|---|---|---|---|---|
| main-verification | passed | `/usr/bin/python3 scripts/verify_pass4.py` | 0 | 0 | (empty) |
| pqc-validation | passed | `/usr/bin/python3 pqc/validation/validate_pqc.py` | 0 | 0 | (empty) |
| unit-tests | passed | `/usr/bin/python3 -m unittest discover -s tests` | 0 | 0 | (empty) |
| benchmarks | passed | `/usr/bin/python3 -m benchmarks.harness --all` | 0 | 0 | (empty) |

Both `--module` stages run as `python -m <name>` in their direct commands — the corrected derivation, not the bare `--module` form the first D-2 fix attempt produced.

`--merge-only` behaviour also checked (OBSERVED): re-merging the saved coverdirs reports all four stages `"unknown"` with detail `"not re-run; status unknown from saved coverdir"`, coverage unchanged at 89.8% (10,871/12,104), exit 0. The merge-only run overwrote `PASS72_COVERAGE.json` with the "unknown" statuses; that file is a generated output removed in cleanup (§10), and the full-run values above were recorded before the merge-only run.

---

## 4. Per-claim table

| # | Claim | How checked | Observed result | Pass/Fail |
|---|---|---|---|---|
| 1 | Pristine verify 154/154, exit 0 | Ran `scripts/verify_pass4.py` FIRST on the fresh extract, generated outputs confirmed absent beforehand | 154/154, ALL VERIFICATION CHECKS PASS, exit 0 | PASS |
| 2 | Full suite: 154/154, PQC 66/66, unit 976 passed / 978 ran (2 skipped), 0 failures, benchmarks 45 PASS / 0 FAIL / 1 INCONCLUSIVE, Overall PASSED, exit 0 | Ran `scripts/run_full_suite.py` | Exactly as claimed; run header 2026-12-04 21:43:56 EST | PASS |
| 3 | Coverage: all four stages "passed", exit 0, ~89.8% | Ran `scripts/run_coverage.py` | All passed, exit 0, 89.8% (10,871/12,104) — exact claimed lines | PASS |
| 4 | D-1: exemption by exact filename, defined once, shared with inventory check | Read `scripts/verify_pass4.py:459-471` and §8; negative test on scratch copy | Set `GENERATED_ROOT_OUTPUTS` = the four filenames, defined once above §7, used by both checks; CHANGELOG link kept | PASS |
| 5 | D-1 negative test: genuinely broken link still fails | Scratch copy `/tmp/pass72-d1-neg`: appended `[broken](nonexistent-file-xyz.md)` to CHANGELOG.md, ran verify | 153/154, exit 1, failure names `CHANGELOG.md: nonexistent-file-xyz.md (missing file)` | PASS |
| 6 | D-2: stages run directly first, status from direct run | Read `scripts/run_coverage.py:220-284`; inspected `PASS72_COVERAGE.json` stage records | Direct pre-run per stage; `direct_command` / `direct_exit_code` recorded; `--module` stages run as `python -m <name>` | PASS |
| 7 | D-2 negative test: broken verify → coverage reports [main-verification] failed, exit non-zero | Scratch copy `/tmp/pass72-d2-neg`: CHANGELOG `154/154` → `153/154`; ran coverage with `--timeout 120` | `[main-verification] failed`, runner exit 1; JSON: direct_exit_code 1, status failed, exit_code 1; unit-tests/benchmarks passed from their direct runs with traced-run timeouts recorded as measurement detail; coverage 32.3% (partial, expected under the 120 s timeout) | PASS |
| 8 | D-2 `--merge-only` reports "unknown" | Ran coverage `--merge-only` on the extract | All four stages "unknown", detail "not re-run; status unknown from saved coverdir", exit 0 | PASS |
| 9 | D-3: 174/222 byte-identical, 48 differ | Independent sha256 + byte-size comparison of all 222 baseline files against `PASS72_BASELINE_HASHES.json` | 174 identical, 48 differ — exactly the claimed split | PASS |
| 10 | D-3: all 48 differing files are documented intentional changes | Searched each differing path/basename across all `PASS72_*.md` docs | 48/48 documented (47 in manifest/phase docs; `algorithms/collision_detection.py` in `PASS72_ALGORITHM_VALIDATION_REPORT.md` §Alg 6) | PASS |
| 11 | D-3: all 8 framework CSVs byte-identical | Same hash comparison, restricted to the 8 framework CSVs | All 8 identical (CA/EU/NIST/CO requirements + mappings) | PASS |
| 12 | D-3: release notes state the split correctly | Read `PASS72_RELEASE_NOTES.md` §4 | States 174/222, 48 differ, all documented, 8 CSVs + base graph byte-identical; notes the earlier "222 byte-identical" draft was an overstatement and corrects it | PASS |
| 13 | Pass 7.1 package untouched: 222/222 hashes | Hashed all 222 baseline files in `~/workspace/agents/crosswalk-pass7-1/pkg/` against the same hash file | 222/222 match, 0 mismatches | PASS |
| 14 | Pass 7.1 ZIP untouched | sha256 of `~/workspace/your_files/sindria-nexus-crosswalk-pass7-1.zip` | `b9ec396545614a5b4d73221ea1be4e942505643461b4c0912499281dc76a9b31` — matches the recorded value | PASS |
| 15 | PQC validator 66/66 | Ran `pqc/validation/validate_pqc.py` standalone | 66/66, exit 0 | PASS |
| 16 | Engine distribution on the records file: A 8 / B 11 / C 16 / E 10 / G 2 / H 2; H only X-WING and CISA-PQC-LIST | Ran `algorithms/source_verification.py::run(pkg_root='.')` over `pqc/standards/source_verification_records.csv` (49 rows) | Distribution exactly A 8 / B 11 / C 16 / E 10 / G 2 / H 2; class H rows exactly ['X-WING', 'CISA-PQC-LIST']; EU-NIS2 class A, NSA-CNSSP-15 class E (the two fixed false positives); link status not_live_checked × 45 / broken_syntax × 4; claim groups single_source × 49; flagged 5; disputes 0; date conflicts 0; jurisdiction mismatches 0; superseded 1 (US-OMB-M-23-02); shared URLs 3 covering 6 records; independence 0.50 × 49; completeness 0.889 × 29 / 0.944 × 12 / 0.833 × 4 / others 1 each | PASS |
| 17 | Engine freshness: manifest A-05 says 43 × 1.00 / 6 × null | Same engine run, `dimensions.freshness` counted | **44 × 1.00 / 5 × null.** Null rows: US-EO-14412, NIST-HQC, KY-CIMA-RSOG (the 3 preserved Dec-5 rows) + X-WING, CISA-PQC-LIST (the 2 H rows) = 5, not 6. The manifest's "(the 3 preserved Dec 5 rows + the 3 H rows)" is internally inconsistent with its own H = 2 in the same sentence. | **FAIL (P3 doc)** — see §11, defect P3-1 |
| 18 | review_status.csv: 100 rows, 58 VERIFIED WITH LIMITATIONS / 42 REQUIRES EXPERT REVIEW / 0 VERIFIED | Counted `pqc/crosswalk/review_status.csv` by Review_Status | 100 rows; 58 / 42 / 0 exactly | PASS |
| 19 | Combined graph 1,612 nodes / 2,886 edges, zero orphans, base byte-identical | Counted `pqc/graph/combined_graph.json`; checked every edge endpoint against node ids; compared `graph/graph.json` byte-for-byte with the Pass 7.1 package copy | 1,612 / 2,886; 0 orphan edges; base graph byte-identical (3,303,005 bytes both sides) | PASS |
| 20 | SELECTS edge pqce044 documented as proposed | Read edge record; searched graph docs | Edge present in `pqc_edges.json` and `combined_graph.json` (standard → ALG-PQ-07, HQC selected 11 Mar 2025); `SELECTS` documented as a proposed edge type in `pqc/graph/GRAPH_INTEGRATION.md` §3 (line 66, 122) and `PASS72_GRAPH_INTEGRITY_REPORT.md` (lines 197, 387) | PASS |
| 21 | Alg 6 (a): "twelve months" vs "one year" no longer a CONFIRMED conflict | `extract_duty_features` + `classify_pair` on Plain_Summary inputs; `cd.run(pkg_root='.')` over the real requirements | "twelve months" → 365 days, "one year" → 365.0 days; pair classifies as `apparent_conflict_requiring_legal_interpretation`, NOT `confirmed_textual_conflict` | PASS |
| 22 | Alg 6 (a): "within thirty days" vs "within ninety days" extracts as a potential conflict | Same, with "within thirty days" / "within ninety days" inputs | Both extract (30.0 / 90.0 days); pair classifies as `potential_operational_conflict` with values [30.0] vs [90.0] | PASS |
| 23 | Alg 6 (a): real-data counts 0 / 52 / 953 / 568 | `cd.run(pkg_root='.')` | `confirmed_textual_conflict` 0, `potential_operational_conflict` 52, `apparent_conflict_requiring_legal_interpretation` 953, `no_identified_conflict` 568; 101 requirements, 1,573 candidate pairs | PASS |
| 24 | RI 5 (b): blank Effective_Date counted under `no_effective_date`, no crash | Called `scripts/regulatory_intelligence.py::exposure_momentum` with blank and null Effective_Date rows | No crash; `no_effective_date` 2, `already_effective` 1 (matches the manifest's stated expectation) | PASS |
| 25 | Adapter (c): template SYNTHETIC-EXAMPLE-001 → vulnerable; demo CRY-0001/ALG-CL-02 → vulnerable | `load_schema_csv` on the template + capability A `run()`; `adapt_schema_rows` on the demo row + capability A `run()` | SYNTHETIC-EXAMPLE-001 → vulnerable (ALG-CL-04 ECDH); CRY-0001 → vulnerable (ALG-CL-02 RSA-2048) | PASS |
| 26 | Self-count guard (d): CHANGELOG total 154→153 makes verify fail | Scratch copy: changed `154/154 passing` → `153/154 passing` in CHANGELOG.md line 20, ran verify | 152/154, exit 1; both self-count checks fail and name CHANGELOG.md (two checks trip, not one — the guard checks the entry and docs consistency) | PASS |
| 27 | Manifest spot-checks: 5 seeded entries + A-13 | Seeded sample (seed 20261204): A-12, A-08, A-01, A-06, A-02; plus A-13 D-1 | A-01: sweeps pass in the 154/154 run (the `69 controls` / `control titles` checks are among the passing checks). A-02: `tests.test_source_verification.TestMissingRecordFile.test_missing_file_reports_gap_never_crashes` runs OK. A-06: reproduced in rows 21–24. A-08: bench D/E/F JSONs have no `benchmarks` key; 7a/7b datasets likewise standalone; harness `DATASETS` holds exactly the 12 in-code datasets; 7a/7b tests load directly via `benchutil.load_bench_dataset`. A-12: freeze inventory 280 verified by the passing inventory check; correction note present and honest (see row 33). A-13 D-1: verified in rows 4–5. | PASS |
| 28 | ZIP integrity: 280 entries, set + sha256 match, no generated outputs, no `__pycache__`, no `test-results/` | Compared ZIP entry list and per-file sha256 against the extract (excluding runner-generated files) | 280 entries, 0 directories; set match exact; 0 hash mismatches; no generated outputs, `__pycache__`, or `test-results/` in the ZIP | PASS |
| 29 | Live spot-check: CRA = Regulation (EU) 2024/2847 | Fetched the catalogue's canonical URL `https://eur-lex.europa.eu/eli/reg/2024/2847/oj` | Page serves "REGULATION (EU) 2024/2847 OF THE EUROPEAN PARLIAMENT AND OF THE COUNCIL of 23 October 2024 … (Cyber Resilience Act)" — matches the corrected citation | PASS |
| 30 | Live spot-check: CNSA caveat — cited NSA URL serves FAQ v2.1, not v2.2 | Fetched the cited NSA URL from `PQC_CROSSWALK_METHODOLOGY.md` line 153 | PDF footer on every page read: "U/OO/194427-22 \| PP-24-4014 \| December 2024 Ver. 2.1" — v2.1, not v2.2. The package's caveat is accurate. (Crawled 2026-12-05 02:51 UTC.) | PASS |
| 31 | A-12 correction note honestly states the original freeze claim was wrong | Read `PASS72_CHANGE_MANIFEST.md` lines 2567–2588 | Original sentence preserved verbatim and explicitly corrected ("is WRONG as written and is corrected here, not silently edited away"), with the mechanism explained (suite runner writes the file during its run, so the freeze extract was not pristine) and the miss owned plainly | PASS |
| 32 | A-13 observation O-2: review_status.csv CNSA notes no longer say "fetched live 2026-12-05" | `grep -c` on `pqc/crosswalk/review_status.csv` | "2026-12-05" occurs 0 times; "2026-12-04" occurs 100 times. The manifest's rebuttal of the first verifier's observation is accurate. | PASS |
| 33 | A-13 observation O-1: records file holds adoption dates, catalogue holds OJ publication dates (CRA, DORA) | Compared `Publication_Date` in the records file vs `publication_date` in the catalogue | CRA: records 2024-10-23 / catalogue 2024-11-20. DORA: records 2022-12-14 / catalogue 2022-12-27. Divergence is real, deliberate, and documented as a future-pass item — an acknowledged observation, not a defect. | PASS (observation confirmed, no action required) |
| 34 | Preserved counts: 101 requirements, 387 mappings (326 Partial / 61 None / 0 Full), 238 High / 149 Medium; CA 40/123, EU 18/90, NIST 37/127, CO 6/47; ISO 69 = 31 + 38; NIST 72 | Recomputed directly from the four framework CSVs; ISO 69 from `ISO-42001-CONTROLS.md`; NIST 72 by expanding the 37 requirement citations to subcategories | CA 40/123, EU 18/90, NIST 37/127, CO 6/47; totals 101/387; Match_Strength Partial 326 / None 61 / Full 0; Confidence High 238 / Medium 149; ISO 69 (31 clause items + 38 Annex A controls); NIST 72 distinct subcategories (GOVERN 19, MAP 18, MEASURE 22, MANAGE 13) | PASS |
| 35 | Manifest A-13 records the coordinator's post-fix pristine ZIP sha256 | Compared the recorded hash against the delivered ZIP | Manifest line 2720 records `88a36417e6e056f43ad960602ebf018cbea2ea51c711c97c5644123ed0dc9b21`; the delivered ZIP sha256 is `0982582e1d0c157989ca3343ea038cc4c3ee9950bb990b9277fd86f0b4aae537`, which appears nowhere in the package. The recorded hash does not match the shipped artifact. | **FAIL (P3 doc)** — see §11, defect P3-2 |

---

## 5. The four D-fixes, verified in detail

### 5.1 D-1 (P1) — fixed

`scripts/verify_pass4.py` lines 459–471 (OBSERVED): the comment records the Pass 7.2 assembly fix, and the set is defined once:

```python
GENERATED_ROOT_OUTPUTS = {"PASS72_TEST_RESULTS.md",
                          "PASS72_TEST_RESULTS_FULL.json",
                          "PASS72_COVERAGE.md", "PASS72_COVERAGE.json"}
```

The §7 relative-links check skips a target only when `Path(target).name in GENERATED_ROOT_OUTPUTS` — exact filename only, so a link to any other missing file still fails. The §8 inventory check uses the same list (the comment at line 522 confirms the single definition). The CHANGELOG link to `PASS72_TEST_RESULTS.md` is kept (CHANGELOG.md line 8). The pristine verify passed 154/154 with the file absent, and the negative test (§4 row 5) proves the exemption weakens nothing else.

### 5.2 D-2 (P2) — fixed

`scripts/run_coverage.py` lines 220–284 (OBSERVED): each stage runs DIRECTLY first with the trace prefix stripped; status and exit code come from that direct run (`status = "passed" if direct.returncode == 0 else "failed"`); the traced run supplies coverage data only; a traced-run timeout is recorded in `detail` and does not override the direct-run status. The `--module` derivation re-adds `-m` (line 233: `direct_cmd = [base_cmd[0], "-m"] + _rest[1:]`). The recorded direct commands in the pristine run are all valid (`python -m unittest discover -s tests`, `python -m benchmarks.harness --all`). The negative test (§4 rows 6–8) proves the runner now reports a real failure and exits non-zero, and that `--merge-only` reports "unknown" instead of "passed".

Timeouts used in the negative test: `--timeout 120` (per-stage). The direct runs all completed inside it; the traced unit-tests and benchmarks runs hit the 120 s cap and were recorded as measurement timeouts, which is the documented behaviour. The main coverage run used the default 1800 s timeout.

### 5.3 D-3 (P2) — fixed

Independent hash comparison (OBSERVED): 174/222 byte-identical, 48 differ — the exact claimed split, with the same 48-file set the manifest describes. All 48 are documented as intentional Pass 7.2 changes across the manifest and phase docs (the one file my first grep missed, `algorithms/collision_detection.py`, is documented in `PASS72_ALGORITHM_VALIDATION_REPORT.md` §Alg 6 — the Alg 6 fix, reproduced in §4 rows 21–23). All 8 framework CSVs and the base graph are byte-identical. The Pass 7.1 package matches the baseline hashes 222/222 and its ZIP sha256 matches. `PASS72_RELEASE_NOTES.md` §4 states the split and explicitly corrects the earlier overstatement.

### 5.4 D-4 (P3) — fixed

The pristine coverage run measured exactly 89.8% (10,871/12,104 lines) — the re-recorded figure, not the first verifier's 10,874 or the original 10,869. The total moved 12,102 → 12,104 as the manifest states (+2 executable lines from the D-2 fix). No run-to-run variation occurred on this run.

---

## 6. PQC crosswalk and graph (check 5, detail)

- PQC validator 66/66 standalone and in the suite.
- Engine distribution reproduced exactly (see §4 row 16), including the two fixed false positives (EU-NIS2 → A, NSA-CNSSP-15 → E).
- `review_status.csv`: 100 rows, 58 VERIFIED WITH LIMITATIONS / 42 REQUIRES EXPERT REVIEW / 0 VERIFIED. No row claims VERIFIED without qualification, and no row claims human expert sign-off.
- Combined graph: 1,612 nodes / 2,886 edges, 0 orphan edges, base byte-identical to Pass 7.1.
- `pqce044` (SELECTS, standard → ALG-PQ-07 HQC) is present with provenance and evidence, and documented as a proposed edge type.
- PQC crosswalk: 100 rows (verified by the passing verify check); source catalogue: 82 rows.

---

## 7. Assembly fixes (check 6, detail)

All four reproduced from scratch with the module's own functions on the extract's real data (see §4 rows 21–26). Notes on method: the collision-detection extractor reads `Plain_Summary`/`Notes`, not `Requirement_Text` — my first synthetic attempt used the wrong field and extracted nothing; the reproduction used the correct fields and the module's own `run()` over the real requirements. The RI 5 reproduction used blank and null `Effective_Date` rows through the real `exposure_momentum` function. The adapter reproduction ran capability A over the adapter's own output.

---

## 8. Live spot-checks (check 9, detail)

- **CRA:** fetched `https://eur-lex.europa.eu/eli/reg/2024/2847/oj` (EUR-Lex page crawled 2026-12-04 01:59 UTC). It serves Regulation (EU) 2024/2847 of 23 October 2024, the Cyber Resilience Act. The package's corrected citation is right; the old "2023/2847" number does not exist.
- **CNSA:** fetched the NSA URL cited at `PQC_CROSSWALK_METHODOLOGY.md` line 153 (`https://www.nsa.gov/Portals/75/documents/CNSA Suite documents 09-2026/CSI_CNSA_2.0_FAQ_.pdf?ver=TpEt_3h8AhgZ-u21Jf6eZA%3d%3d`, crawled 2026-12-05 02:51 UTC). Every page footer reads "U/OO/194427-22 | PP-24-4014 | December 2024 Ver. 2.1". The cited URL serves v2.1, not v2.2 — the package's caveat is accurate, and v2.2 (Oct 2026, PP-26-3194) is confirmed only via secondary sources, as the package states.

---

## 9. Claims I could NOT reproduce

None. Every claim in the task list reproduced exactly, except the two documentation discrepancies in §11, which are reproduced values that differ from what the manifest states (i.e. the claims were checked and found wrong, not uncheckable).

---

## 10. Cleanup

After the runs, the extract contained 182 runner-generated files (test-results/ logs and coverage coverdirs, `PASS72_TEST_RESULTS.md` / `.json`, `PASS72_COVERAGE.md` / `.json`, `__pycache__` directories, and `scripts/*.json` findings). All were removed. Final state verified by set + sha256 comparison against the ZIP:

- Extract files: the 280 ZIP files, all sha256-identical to the ZIP entries, **plus this report** (`PASS72_INDEPENDENT_AUDIT_REPORT.md`), which is the one file I was instructed to write in the extract and which the A-14 packaging step copies into the rebuilt package (inventory 280 → 281, ZIP rebuilt).
- No generated outputs, no `__pycache__`, no `test-results/` remain in the extract.
- The Pass 7.1 package, Pass 7.1 ZIP, coordinator working copy, and PQC hub build were not modified at any point.

---

## 11. Defects and discrepancies found

Defect count: **0 P1, 0 P2, 2 P3, 0 observations left open.** Both P3s are documentation-only; neither changes data, code, or any verification outcome.

### P3-1 — Manifest A-05 freshness counts are wrong

- **File:** `PASS72_CHANGE_MANIFEST.md`, lines 2302–2304.
- **Expected (per the manifest's own sentence):** "freshness 43 x 1.00 / 6 x null (the 3 preserved Dec 5 rows + the 3 H rows)".
- **Observed:** engine re-run over the finished 49-row records file gives freshness **44 × 1.00 / 5 × null**. Null rows: US-EO-14412, NIST-HQC, KY-CIMA-RSOG (the 3 preserved Dec-5 rows) + X-WING, CISA-PQC-LIST (the 2 H rows). The sentence is internally inconsistent: it says "the 3 H rows" in the same breath as "H 2" — post-fix H is 2 rows, not 3 (pre-fix H was 4). 3 + 2 = 5, not 6.
- **Impact:** docs only. The engine output is correct and consistent; only the manifest's summary sentence misstates it. All other A-05 numbers in the same sentence reproduce exactly (authority distribution, independence 0.50 × 49, completeness 0.889 × 29 / 0.944 × 12 / 0.833 × 4 / others 1 each, flagged 5, disputes 0, date conflicts 0, jurisdiction mismatches 0, superseded 1, shared URLs 3 covering 6 records).
- **Fix:** correct the sentence to "freshness 44 x 1.00 / 5 x null (the 3 preserved Dec 5 rows + the 2 H rows)".

### P3-2 — Manifest A-13 records a ZIP hash that does not match the shipped ZIP

- **File:** `PASS72_CHANGE_MANIFEST.md`, line 2720.
- **Expected:** the recorded hash of the coordinator's post-fix pristine run should identify the ZIP being verified.
- **Observed:** A-13 records `88a36417e6e056f43ad960602ebf018cbea2ea51c711c97c5644123ed0dc9b21`. The delivered ZIP (`~/workspace/your_files/Sindria-Nexus-Crosswalk-Pass7.2.zip`) sha256 is `0982582e1d0c157989ca3343ea038cc4c3ee9950bb990b9277fd86f0b4aae537`, which appears nowhere in the package. The recorded hash is stale relative to the shipped artifact — INFERRED: the ZIP was rebuilt after A-13 was written (ZIP hashes change on rebuild even with identical content, e.g. timestamps), and the manifest was not updated; HYPOTHESIS only, the cause was not established.
- **Impact:** docs only. The ZIP's contents verified clean (280 entries, set + sha256 match against the extract, all stages pass), so this is a traceability gap in the record, not a content problem. But an auditor cannot match the manifest's recorded hash to the artifact as shipped.
- **Fix:** record the shipped ZIP's sha256 (`0982582e…`) in A-13 (and in the release notes / CHANGELOG if a hash is stated there), or note the rebuild that changed it.

---

## 12. Conditions for a PASS

Fix the two P3 documentation errors in `PASS72_CHANGE_MANIFEST.md` (P3-1: freshness 44/5; P3-2: shipped ZIP sha256 `0982582e…`), rebuild the ZIP if the manifest changes, and record the rebuilt ZIP's hash. No re-verification of data, code, or counts is required by these conditions — the substantive package already passes. If the coordinator prefers, the two corrections may be folded into the A-14 packaging step (which already rebuilds the ZIP to add this report, inventory 280 → 281), provided the rebuilt ZIP's hash is then recorded and the pristine sequence is re-run once on the rebuilt ZIP as the packaging verification.

---

## 13. What this audit did NOT do

- No attorney review, no legal opinion, no human expert review of the PQC crosswalk rows. The 100 PQC crosswalk rows are still unreviewed by any human expert; the 58 "VERIFIED WITH LIMITATIONS" rows say so in their own notes.
- No re-verification of the full Pass 7.1 baseline beyond the 222-file hash comparison and the counts recomputed from the framework CSVs.
- No live re-verification of source claims beyond the two spot-checks in §8.
- No check of the Pass 7.2 coordinator's working copy (`~/workspace/agents/crosswalk-pass7-2/pkg/`) — the audit ran only on the shipped ZIP's fresh extract, as instructed.

---

*End of report. Verdict: PASS WITH CONDITIONS (two P3 documentation corrections, §11–§12).*
