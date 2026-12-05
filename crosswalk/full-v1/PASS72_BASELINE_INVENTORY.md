# Pass 7.2 Baseline Inventory

Baseline: Pass 7.1 package, extracted from `~/workspace/your_files/sindria-nexus-crosswalk-pass7-1.zip` (222 files, 14,466,227 bytes, sha256 `b9ec396545614a5b4d73221ea1be4e942505643461b4c0912499281dc76a9b31`).
Working copy: `~/workspace/agents/crosswalk-pass7-2/pkg/` — verified byte-identical to the ZIP extract (0 diffs) before any modification.
Recorded: 2026-12-04 (EST, assignment date). Note: Pass 7.1 completion timestamps landed 2026-12-05 UTC because the build ran overnight; see Phase 2 for the date remediation.

## Environment

- Python 3.12.3 (`/usr/bin/python3`), standard library only; no third-party dependencies observed in the package (no requirements file).
- No network access used by the test suite (tests run offline; see Phase 4).

## File inventory by directory

- `.`: 27 files
- `.github/workflows`: 2 files
- `algorithms`: 20 files
- `benchmarks`: 6 files
- `benchmarks/datasets`: 6 files
- `california-preview`: 2 files
- `california-preview/data`: 3 files
- `california-preview/docs`: 4 files
- `colorado`: 1 files
- `colorado/data`: 3 files
- `colorado/docs`: 4 files
- `eu-ai-act`: 1 files
- `eu-ai-act/data`: 3 files
- `eu-ai-act/docs`: 4 files
- `graph`: 10 files
- `interface`: 7 files
- `monitoring`: 11 files
- `monitoring/snapshots`: 1 files
- `nist-ai-rmf`: 1 files
- `nist-ai-rmf/data`: 3 files
- `nist-ai-rmf/docs`: 4 files
- `pqc`: 1 files
- `pqc/algorithm_inventory`: 2 files
- `pqc/algorithms`: 6 files
- `pqc/asset_schema`: 3 files
- `pqc/benchmarks`: 2 files
- `pqc/benchmarks/datasets`: 3 files
- `pqc/control_taxonomy`: 2 files
- `pqc/crosswalk`: 3 files
- `pqc/evidence_catalogue`: 2 files
- `pqc/graph`: 6 files
- `pqc/hub`: 6 files
- `pqc/hybrid`: 1 files
- `pqc/migration_maturity`: 3 files
- `pqc/monitoring`: 3 files
- `pqc/regulatory_sources`: 10 files
- `pqc/risk_models`: 3 files
- `pqc/standards`: 2 files
- `pqc/validation`: 2 files
- `research`: 7 files
- `scripts`: 9 files
- `tests`: 15 files
- `tests/fixtures`: 8 files

## Key datasets (baseline claims, to be re-verified in Phases 5 and 8)

- Framework crosswalk: 101 requirements, 387 mappings (326 Partial / 61 None / 0 Full), confidence 238 High / 149 Medium.
- PQC crosswalk: 100 rows (9 Direct / 48 Indirect / 26 Interpretive / 10 technical dependency / 7 hypothesis), all Unreviewed.
- PQC source catalogue: 82 rows; algorithm inventory: 31 rows; control taxonomy: 32 categories (PQC-C01–C32).
- Knowledge graph: 1,612 nodes / 2,885 edges (Pass 7 base 1,588/2,841 + PQC fragment 24/44).
- Algorithms: 10 regulatory-intelligence algorithms + 6 Pass 7 algorithms A–F + PQC capabilities A/B/G prototyped, C/D/E/F/H specified only.
- GitHub Actions workflows: `.github/workflows/ci.yml`, `.github/workflows/security.yml` (both parse as valid YAML per Pass 6; not run on GitHub).

## Baseline test results (from a clean extraction at /tmp/pass72-baseline)

| Check | Command | Result |
|---|---|---|
| Main verification | `python3 scripts/verify_pass4.py` | 153/153 PASS, exit 0 |
| PQC validation | `python3 pqc/validation/validate_pqc.py` | 59/59 PASS, exit 0 |
| Full unit tests | `python3 -m unittest discover -s tests` | 588 tests, OK, exit 0 (35.1s) |
| Benchmarks | `python3 -m benchmarks.harness --all` | 45 PASS / 0 FAIL / 1 INCONCLUSIVE, exit 0 |

Note: the Pass 7.1 verification report recorded 587/588 with one pre-existing failure (`test_discovery_reports_due_state_and_next_due`, a UTC date-rollover); the coordinator fixed it test-file-only. The baseline re-run on 2026-12-04 passes 588/588, confirming the fix holds.

## Known limitations carried forward (from PASS7-1_KNOWN_LIMITATIONS.md — full text preserved in the baseline)

- CNSA 2.0 FAQ v2.2 primary document unfetched (secondary-corroborated only).
- FIPS 206 draft-publication unresolved; secondaries disagree; NIST page lists no draft.
- NCCoE project start date is a placeholder (2024-01-01) — must not be cited.
- NSA Dec 2 2026 advisory PDF returned HTTP 403 on re-check; primary-live verification from Workstream R stands, 7-day cadence open.
- Watchlist `cisa-pqc-list` PENDING (no canonical URL found).
- Risk-model weights are judgement, not calibration; maturity model unvalidated; all worked examples synthetic.
- All 100 PQC crosswalk rows unreviewed; ISO 27001/27002 destination text not read (paywalled).
- IKEv2 draft expires 2026-12-29; CBOM minimum elements ~Mar 2027; X-Wing claim UNVERIFIED.

## Claims of independent verification (baseline)

- Pass 7.1 independent verification (separate agent): PASS WITH CONDITIONS — 0 P1, 1 P2 + 5 P3, all fixed. Report: `PASS7_INDEPENDENT_AUDIT_REPORT.md` (Pass 7) and `~/workspace/agents/crosswalk-audit/findings/pass7-1-verification-report.md`.
- Pass 7.1 coordinator re-verified on a fresh extract: 153/153, 588/588, 45/0/1, 59/59. This Phase 1 baseline reproduces those numbers exactly.
