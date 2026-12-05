# Pass 7.2 Release Notes — Master Remediation, Independent Verification & Intelligence Enhancement

Date: 4 December 2026 (assignment date, US Eastern). Baseline: Pass 7.1
(`sindria-nexus-crosswalk-pass7-1.zip`, 222 files; verify 153/153, PQC
validation 59/59, tests 588/588, benchmarks 45/0/1).
Deliverable: `Sindria-Nexus-Crosswalk-Pass7.2.zip`.
**Status: IMPLEMENTED AND INDEPENDENTLY VERIFIED — audit complete,
verdict PASS WITH CONDITIONS; both P3 documentation conditions were
resolved in the packaging step (see `PASS72_CHANGE_MANIFEST.md` A-14
and `PASS72_INDEPENDENT_AUDIT_REPORT.md`). No attorney or human-expert
review exists, and no PQC crosswalk row is VERIFIED — expert review of
all 100 rows is still open (see §8).**

## 1. What this pass is

Remediation, not a rewrite. Pass 7.2 fixes the defects Pass 7.1's
independent verification found, corrects every future-dated
verification claim against the Dec 4 assignment date, verifies the
PQC crosswalk row by row, validates every algorithm on real data,
re-checks graph integrity and security, and adds seven new
intelligence engines. Architecture, algorithms, mappings, research,
graph structures, PQC capabilities and methodologies are preserved
unless a demonstrable defect required correction. Nothing is pushed
or committed to GitHub in this pass.

## 2. What was fixed

- **Dec 5 vs Dec 4 dates (Phase 2 + assembly).** The Pass 7.1 build
  ran overnight; its completion timestamps landed Dec 5 UTC while the
  assignment date is Dec 4 EST. Every future-dated verification claim
  was corrected to Dec 4 with the original UTC date preserved in a
  correction note and the underlying reads re-confirmed live Dec 4 —
  except three records-file timestamps (NIST-HQC, US-EO-14412,
  KY-CIMA-RSOG), preserved by coordinator order with the UTC/Eastern
  equivalence noted. Genuine publication dates were never moved
  (FIPS 203/204/205 final Aug 13 2024; IR 8547 final Oct 27 2026;
  EO 14412 Jun 22 2026).
- **CRA number and DORA/CRA date kinds (assembly).** The Cyber
  Resilience Act is Regulation (EU) 2024/2847, not "2023/2847"; the
  catalogue now carries OJ publication dates (CRA 20 Nov 2024, DORA
  27 Dec 2022) instead of entry-into-force / application dates.
  Nine catalogue rows were aligned to the live-verified records file
  (official canonical URLs, primary-live / primary-search).
- **Ragged catalogue rows** (unquoted commas) repaired CSV-aware,
  CRLF preserved.
- **Source-verification engine false positives (assembly).** "dead"
  inside "deadline" no longer misclassifies EU-NIS2 as unverified;
  a date-qualified "not verified" no longer misclassifies the
  in-force CNSSP-15 policy as an unverified source.
- **Algorithm 6 false CONFIRMED conflict + missed deadlines
  (assembly).** 12 months now normalizes to 1 year; number-word
  deadlines are now extracted (map extended to ninety) with a guard
  so hyphenated compounds are missed, never misread. Real-data
  counts: 0 confirmed / 52 potential / 953 apparent / 568
  no-conflict (was 0 / 38 / 964 / 569).
- **RI 5 crash on a blank Effective_Date (assembly).** Such rows are
  now counted under `no_effective_date` instead of aborting the
  script. No real row is blank.
- **Control-survivability / coverage-optimizer dead graph branch +
  self-counting CSV fallback (Phase 6).** Impact counts now equal
  graph counts for all 101 requirements.
- **Adversarial known-miss check (Phase 6).** Now consults
  claim-evidence and algorithm 3 as its docstring promised.
- **Graph orphan (Phase 8 + coordinator D-2).** The combined graph's
  only orphan (`pqc-std-hqc-selection`) is resolved with a new
  proposed edge type `SELECTS`; combined graph 1,612 nodes /
  2,886 edges, zero orphans. The shipped combined-graph metadata
  previously carried base counts while holding the merged graph —
  fixed.
- **Security: 11 Low findings, all fixed (Phase 9).** Standouts: a
  silent mis-scoring in the PQC exposure engine (a harvest-exposed
  asset with a `nan` lifetime was reported LOW priority); path
  traversal in the PQC benchmark loader; credentialed URLs accepted
  by the URL validator with the password echoed in errors; a
  CSV-formula guard bypass; uncapped JSON reads. All fixed with
  regression tests.
- **I-1 schema adapter (assembly).** A schema-conformant inventory no
  longer reads as entirely `unassessed`: the new adapter
  (`pqc/algorithms/asset_inventory_adapter.py`, 15 tests) loads flat
  schema rows into the A/B prototype shape, fails loudly on malformed
  input, and never invents a 1..5 sensitivity (the schema has no such
  field).
- **Prose-sweep false positives (assembly).** Pass 7.2's own reports
  quoting check names tripped two doc sweeps; reworded (hyphenated)
  with no check weakened.
- **Combined test suite (Phase 4).** One reproducible clean command
  (`scripts/run_full_suite.py`); in-process combination made safe
  (isolated subprocesses per stage); monitoring date-rollover fix
  confirmed across the UTC boundary; 89.8% coverage measured (10,871/12,104 lines) on the post-fix pristine run
  (stdlib `trace`).

## 3. What was improved

- **Source verification engine (Phase 3, new).** `algorithms/source_verification.py`:
  four separate dimensions (authority, freshness, independence,
  completeness), no composite score; authority classes A–H;
  independence evaluated from provenance (different domains AND
  different passage fingerprints); disputes preserve both positions;
  missing record file handled gracefully. Re-run on the finished
  49-row records file: A 8 / B 11 / C 16 / E 10 / G 2 / H 2;
  freshness 44 fresh / 5 null; independence 0.50 throughout —
  the catalogue as recorded cannot demonstrate independent
  corroboration for any claim.
- **PQC crosswalk review (Phase 5).** Every one of the 100 rows now
  carries a machine-readable review status: 58 VERIFIED WITH
  LIMITATIONS / 42 REQUIRES EXPERT REVIEW / 0 VERIFIED. 32 cells
  corrected across 10 rows (IKEv2 draft-08 -> draft-09, SLH-DSA
  sizes, two stale flags cleared, date normalization). No mapping
  substance changed.
- **Seven new intelligence engines (Phases 7a/7b).** Temporal
  intelligence (version state machine, `as_of` reconstruction);
  evidence dependency (Sources -> Claims -> Requirements -> Controls
  -> Mappings -> Algorithms -> Assessments); contradiction resolution
  (11 ordered priority rules; 1,002 algorithm-6 pairs -> 0 genuine);
  confidence calibration (six separate reliability tables; all six
  read INSUFFICIENT_DATA on real data — the headline is a refusal);
  blind-spot prediction; cross-jurisdictional propagation; crypto
  migration (transitive chains, HNDL, IR 8547 2030/2035 gates). All
  seven are classified adaptation, NOT novel.
- **Benchmark datasets.** Seven new standalone JSON datasets (4 for
  7a, 3 for 7b), following the Pass 7 D/E/F precedent — loaded
  directly by their test files, deliberately not wired into the
  harness.

## 4. What was preserved

- All 101 requirements, 387 mappings (326 Partial / 61 None / 0 Full),
  238 High / 149 Medium. Per-framework: CA 40/123, EU 18/90,
  NIST 37/127, CO 6/47. ISO 69 = 31 + 38. NIST 72.
- All 8 framework CSVs byte-identical to Pass 6 (no mapping substance
  changed in this pass except the three source-backed Pass 6 changes,
  already in the baseline).
- Base graph byte-identical (1,588 nodes / 2,841 edges); combined
  graph 1,612 / 2,886 (base preserved, fragment + PQC merged).
- All 10 Pass 7 algorithms and the 6 Pass 7 A–F algorithms behave as
  documented except where §2 records a fix; no benchmark score was
  touched to make a test pass.
- Pass 7.1 package and ZIP untouched (0 diffs against the baseline
  hashes, re-verified at assembly and again by the Phase 12 verifier).
- Baseline-file preservation (Phase 12, reproduced by the coordinator):
  **174 of the 222 baseline files are byte-identical to Pass 7.1; 48
  differ, all documented intentional Pass 7.2 changes** (date
  restatements, 153->154, 24/44->24/45 edges, Alg 6, RI 5, security
  fixes, CRA 2024/2847, PQC review corrections, the SELECTS edge);
  all 8 framework CSVs and the base graph are byte-identical. An
  earlier draft of these notes overstated this as "222 byte-identical";
  the corrected split is the measured figure.

## 5. What was added (new files)

- `pqc/standards/source_verification_records.csv` (49 rows x 18
  columns) + `algorithms/source_verification.py` + methodology +
  39 tests (Phase 3).
- `pqc/crosswalk/review_status.csv` (100 rows) + review report +
  methodology §9 (Phase 5).
- 7 new engines + docs + 118 tests + 7 benchmark datasets
  (Phases 7a/7b).
- `scripts/run_full_suite.py`, `scripts/run_coverage.py`,
  `tests/__init__.py`, 2 repro tests (Phase 4).
- `tests/test_graph_integrity.py` (50 tests), `tests/test_security72.py`
  (48 tests), `tests/test_algorithm_validation.py` (119 tests),
  `tests/test_asset_inventory_adapter.py` (15 tests, assembly).
- `pqc/algorithms/asset_inventory_adapter.py` (assembly, I-1).
- 10 Phase 10 reports (this file included) + the merged change
  manifest. Total package: 281 files (222 baseline + 59 Pass 7.2
  additions, including the Phase 12 independent audit report).

## 6. Test, benchmark, and verification results (freeze run)

- Main verification: `python3 scripts/verify_pass4.py` 154/154
  passing (153 checks + the assembly self-count-guard extension).
  The self-count guard now also requires the current pass's CHANGELOG
  entry to state the verify total.
- PQC validation: `python3 pqc/validation/validate_pqc.py` 66/66.
- Full unit suite: 976 passed / 978 ran (2 skipped:
  frozen-baseline tests; the baseline copy is ephemeral and the
  baseline distribution was re-measured from a fresh Pass 7.1 ZIP
  extract instead), 0 failures.
- Benchmark harness: 45 PASS / 0 FAIL / 1 INCONCLUSIVE, exit 0
  (unchanged from baseline).
- Graph integrity: base 1,588/2,841 byte-identical; combined
  1,612/2,886; zero orphans.
- Security: 0 Critical / 0 High / 11 Low (all fixed); 88/88 security
  tests passing (Phase 9's 48 + the base 40).

## 7. Source verification coverage

- 82-source research catalogue, 0 not-live-checked. Records file:
  49 rows, Primary 37 / Secondary 11 / Not verified 1; Confidence
  High 30 / Medium 18 / Low 1.
- Still not verified: CISA PQC list
  (footnote-8 URL 403; watchlist PENDING). X-Wing resolved in A-16
  (5 Dec 2026): IETF Internet-Draft `draft-connolly-cfrg-xwing-kem-11`
  (rev. -11, September 2026, expires 27 March 2027) — a draft, not a
  standard and not an RFC. CNSA 2.0 FAQ v2.2 primary
  unfetched (contents corroborated by 3+ secondaries, labelled as
  such); FIPS 206 draft-publication unresolved; NCCoE start date
  still a placeholder.
- All 100 PQC crosswalk rows carry a review status (see §3); none is
  VERIFIED — expert review is the gating step, and automated
  validation is never presented as legal or expert approval.

## 8. Remaining expert-review requirements and limitations

- **Expert review of all 100 PQC crosswalk rows** (42 REQUIRE EXPERT
  REVIEW, 58 VERIFIED WITH LIMITATIONS). **Attorney review required
  before v1.0.** Nothing is attorney-reviewed.
- **Declined fixes (method choices, not oversights):** RI 8 / Alg 7
  no-decay triggers; Alg 3 None-row contamination; the claim-evidence
  heuristic (300/387 "inconsistent" is a method flaw, not 300 wrong
  mappings — never quote it as a count of wrong mappings).
- **Monitoring built but NOT operational:** 0 snapshots; no cron
  installed (operator step). First scheduled run 18 Feb 2027.
- **OECD / Council of Europe / UNESCO rows (139) are PROPOSALS ONLY,**
  none wired in.
- Full list: `PASS72_KNOWN_LIMITATIONS.md`. Change record:
  `PASS72_CHANGE_MANIFEST.md`. Build report and Phase 12 verification
  report: internal working files, not included in this repository.
  Independent verification report: `PASS72_INDEPENDENT_AUDIT_REPORT.md`
  (Phase 12; verdict PASS WITH CONDITIONS, both P3 documentation
  conditions resolved in A-14).

## 9. How to verify this package

From a fresh extraction of the ZIP (never the development working
copy):

```
python3 scripts/verify_pass4.py            # main verification
python3 pqc/validation/validate_pqc.py     # PQC validation
python3 scripts/run_full_suite.py --package-root <dir>   # full suite + benchmarks
```

Expected: verify 154/154, PQC 66/66, unit suite 976 passed /
978 ran (2 skipped), 0 failures, benchmarks 45/0/1.
The baseline inventory and hashes are in `PASS72_BASELINE_INVENTORY.md`
and `PASS72_BASELINE_HASHES.json`. The Pass 7.1 package itself must
match those hashes 222/222 (it does — verified at assembly and by the
Phase 12 verifier); in this Pass 7.2 tree, 174 of the 222 baseline
files are byte-identical to Pass 7.1 and 48 carry documented Pass 7.2
changes (see §4).
