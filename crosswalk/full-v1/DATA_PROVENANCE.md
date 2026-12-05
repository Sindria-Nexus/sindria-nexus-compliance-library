# Data Provenance — where every dataset came from

> **NOT YET ATTORNEY-REVIEWED.** This is a public crosswalk, not legal advice.
> **Framework verification dates vary. See each framework directory and source manifest for the applicable verification date.** **Next check:** 18 February 2027.

Date: 4 December 2026. This document records the origin of every dataset
in the package: the four framework CSVs, the mapping-change record, what
was not reviewed, the monitoring snapshot state, and the synthetic
benchmark datasets. If a number in this document disagrees with a CSV,
the CSV wins — and the disagreement should be reported as an error (see
[CONTRIBUTING.md](CONTRIBUTING.md)).

## 1. The four framework datasets

Each framework directory holds two CSVs (`*_requirements.csv`,
`*_mappings.csv`), a data dictionary, a methodology, a source-verification
record, a sources list, and a triage of open items. The requirements CSV
is the framework's requirements as selected and defined by that
framework's methodology; the mappings CSV links each requirement to the
ISO/IEC 42001 mapped items evaluated against it, with Match_Strength
(Partial / None / Full — zero Full by design), Gap, Rationale,
Evidence_Examples, Source_URL, Source_Type, Confidence, and dates.

| Framework | Directory | Requirements | Mappings | Partial / None / Full | Confidence High / Medium | Last verified |
|---|---|---|---|---|---|---|
| California AI laws | `california-preview/` | 40 | 123 | 88 / 35 / 0 | 89 / 34 | 2 December 2026 |
| EU AI Act | `eu-ai-act/` | 18 | 90 | 83 / 7 / 0 | 0 / 90 | 1 December 2026 (67 rows) + 4 December 2026 (23 rows) |
| NIST AI Risk Management Framework | `nist-ai-rmf/` | 37 | 127 | 121 / 6 / 0 | 127 / 0 | 1 December 2026 |
| Colorado SB 26-189 | `colorado/` | 6 | 47 | 34 / 13 / 0 | 22 / 25 | 4 December 2026 |

**Totals:** 101 requirements, 387 mappings (326 Partial / 61 None /
0 Full), 69 ISO/IEC 42001 mapped items (31 clause/subclause requirements
+ 38 Annex A controls; the union across all four frameworks — only
California uses all 69). Confidence: 238 High / 149 Medium. ISO 69 =
31 + 38; NIST 72 AI RMF Core subcategories covered exactly once by the
37 NIST requirements.

### California AI laws — 40 requirements, 123 mappings

- **Sources.** Seven California laws and regulations: AB 2013 (training
  data transparency), SB 942 (AI-generated content provenance), the CCPA
  ADMT / risk-assessment / cybersecurity-audit regulations, the FEHA
  employment automated-decision-system regulations, SB 947 (provenance
  and detection), SB 53 (frontier models), and SB 813 / AB 1405
  (companion bills). Each requirement row cites the official text
  (leginfo chaptered/bill text or the CPPA approved regulatory text) in
  `Source_URL`, except the two AB 1405 rows, which rest on the Orrick
  law-firm PDF and are classified "Secondary (law firm)" — CA
  Source_Type distribution: 121 "Official text read" / 2 "Secondary
  (law firm)".
- **Verification.** Sources read 21–24 November 2026. The 28 CPPA rows
  were compared by Johnathan Payne on 2 December 2026 and upgraded to
  High; that spot-check is the framework's latest verification date.
- **Open items.** 6 remain (U-05, U-06, U-08, U-09, U-10, U-11); 10
  were closed 24 November 2026. See `california-preview/docs/triage.md`.
- **Unmapped by design.** 6 requirements have no mappings at all
  (CA-FEHA-11016, CA-FEHA-11016-1, CA-FEHA-11016-2, CA-FEHA-11017-1,
  CA-FEHA-11072, CA-SB947-1520); each was verified verbatim against the
  CRD Final Text and preserved unmapped in the Pass 6 mapping review.

### EU AI Act — 18 requirements, 90 mappings

- **Sources.** Regulation (EU) 2024/1689 as amended by Regulation (EU)
  2026/1744 (the Digital Omnibus Regulation), read on EUR-Lex as the
  consolidated text CELEX 02024R1689-20260727. All 90 mapping rows cite
  that text as "Official text read".
- **Verification.** Built 1 December 2026. **Snapshot_Date convention
  (S-1):** 67 mapping rows carry Snapshot_Date 2026-12-01; the 23 rows
  added or re-verified in Pass 6 (20 new ART17 rows + 3 re-verified
  rows) carry 2026-12-04. Requirements rows are all 2026-12-01. The
  split is verified by `scripts/audit_main.py` (doc-claim
  {"2026-12-01": 67, "2026-12-04": 23}).
- **Why all EU rows are Medium.** The consolidated EUR-Lex text is a
  documentation tool, not the authentic Official Journal text, and no
  article-by-article spot-check against the OJ PDFs has been done
  (EU-U-01), so EU-U-01 bears on every row. 3 open items (EU-U-01,
  EU-U-02, EU-U-05). The Commission consultation on the draft addendum
  to the prohibited-practices guidelines opened 2 December 2026 and
  closes 8 January 2027 (EU-U-05).

### NIST AI Risk Management Framework — 37 requirements, 127 mappings

- **Sources.** NIST AI 100-1, *Artificial Intelligence Risk Management
  Framework (AI RMF 1.0)*. All 37 requirements carry Status "Current —
  voluntary guidance" (the AI RMF is voluntary; no duty takes effect on
  any date) and Effective_Date 2023-01-26 (the publication date).
- **Verification.** Built 1 December 2026. All 127 mappings High.
- **Counting rule.** The 37 requirements group the 72 AI RMF Core
  subcategories (GOVERN 19 / MAP 18 / MEASURE 22 / MANAGE 13) exactly
  once; the grouping is this build's derivation, recomputed inline by
  `scripts/verify_pass4.py` from Req_ID ↔ Citation agreement.
- **Open items.** 1 (N-02: NIST states AI RMF 1.0 is being revised as
  part of the White House AI Action Plan; no revised version was found
  as of 1 December 2026).

### Colorado SB 26-189 — 6 requirements, 47 mappings

- **Sources.** The signed act (SB 26-189) on leg.colorado.gov, plus the
  Legislative Council Staff Final Fiscal Note (8 September 2026,
  LLS 26-0974) for the $20,000 penalty figure (CO-U-03) and the United
  States' Complaint in Intervention (Doc. 12-2, filed 24 April 2026) on
  justice.gov for the DOJ intervention (CO-U-05).
- **Verification.** Sources verified 1–4 December 2026; latest check
  4 December 2026 (the DOJ verification). The data snapshot stays
  1 December 2026; CSV `Date_Accessed` values are untouched by the
  4 December checks.
- **Open items.** 5 (CO-U-01–CO-U-05). CO-U-05 is partly closed (DOJ
  intervention verified); three limbs remain open — the 14-day bar, the
  28-day PI-motion clock, and whether any PI motion has been filed.
  Dated watch: if 19 November 2026 (the 'final adoption' date) counts,
  a PI motion would be due 17 December 2026.

## 2. The mapping-change record (Pass 6)

Pass 6 changed exactly four mapping matters. The authoritative record is
[CHANGE_MANIFEST.md](CHANGE_MANIFEST.md) §2; the summary here is a
pointer, not a second record.

| # | Row | Change | Reason (one line) |
|---|---|---|---|
| M-1 | EU-AIA-ART5 × 6.1.4 | Partial → **None** | Art. 5 imposes no impact-assessment duty at all; it prohibits defined practices outright. An impact-assessment process neither performs nor partly performs a prohibition. |
| M-2 | EU-AIA-ART5 × A.5.4 | Partial → **None** | Same rule as M-1: A.5.4's own Rationale concedes the assessment "does not itself prohibit anything". |
| M-3 | EU-AIA-ART17 | **+20 Partial rows** (all Medium) | F-7 under-mapping confirmed as genuine: ART17's 13 aspects got only 4 Partial rows while the package maps composite requirements per-component elsewhere. Each addition is dual-grounded (direct Art. 17(1)(a)–(m) aspect-text match + the package's own prior Partial for the same item on the incorporated standalone article). |
| M-4 | EU-AIA-ART17 × A.7.5 | Gap reword only; Match_Strength stays **None** | Old Gap overstated: aspect (f) data management expressly includes data operations of which provenance is adjacent. Verdict unchanged. |

Net effect: EU 70 → 90 mappings (Partial 65 → 83, None 5 → 7);
package 367 → 387 mappings (Partial 308 → 326, None 59 → 61);
Medium 129 → 149. Held for expert review and NOT changed: H-1 (ART17 ×
7.1), H-2 (ART17 Art. 16 obligations), H-3 (ART17 aspect (a) / Clause
6.3), H-4 (A.8.3 direction) — see [CHANGE_MANIFEST.md](CHANGE_MANIFEST.md)
§2.2 and [ROADMAP.md](ROADMAP.md).

Every other Pass 6 change (new components, count-tracking updates,
documentation updates, bug fixes) is recorded row by row in
[CHANGE_MANIFEST.md](CHANGE_MANIFEST.md). Nothing in Pass 6 was changed
silently.

## 3. What was NOT reviewed

- **The ISO/IEC 42001 standard text was NOT reviewed for any row in
  this package.** The ISO side of every mapping was judged from public
  descriptions of the standard. This bounds every algorithm that reads
  the ISO side of a mapping, and it is why "High" confidence means
  source-reading diligence and open-item bookkeeping, not mapping
  correctness. The only filled Reviewer in the package is the author
  (Johnathan Payne) on the 28 California CPPA rows; the other 359
  mapping rows have no reviewer, and there has been no independent
  expert review.
- **The EU Official Journal PDFs were not spot-checked** against the
  EUR-Lex consolidated text (EU-U-01) — see §1, EU.
- **AB 1405 §11549.83.5** rests on the Orrick law-firm PDF, not an
  official-text read (leginfo returned 403 when opened 24 November
  2026). The official-text read is still outstanding.
- **CA-SB947-1526's Effective_Date (§22757.4.1)** is unverified.
- **The Colorado $20,000 penalty figure (CO-U-03)** is corroborated by
  the Final Fiscal Note but still open on a direct codified read.
- **The package has not been attorney-reviewed.** See the banner at the
  top of every document.

## 4. Derived data (computed, not hand-authored)

The following are computed from the CSVs by code in the package; they
are not separate datasets and must be rebuilt, not edited by hand.

- **The knowledge graph** (`graph/graph.json`, `graph/graph.graphml`):
  built by `python3 -m graph.build` from the eight CSVs + the open-item
  list. 1,588 nodes / 2,841 edges, build date 2026-12-04 (data-derived),
  schema v2. See [ARCHITECTURE.md](ARCHITECTURE.md) and
  [graph/MIGRATION.md](graph/MIGRATION.md).
- **Derived scores** (`scripts/regulatory_intelligence.py`): Control
  Leverage, Regulatory Convergence Index, Compliance Compression Ratio,
  Evidence Burden Index, Exposure Momentum, Evidence Decay, Source
  Authority Score, Early-Warning list, Change-Impact Propagation,
  dependency concentration. Documented in
  [REGULATORY_INTELLIGENCE.md](REGULATORY_INTELLIGENCE.md).
- **Algorithm outputs**: produced on demand by
  `python3 -m algorithms.cli <id>`; no algorithm output is stored in
  the package. See [ALGORITHM_CATALOG.md](ALGORITHM_CATALOG.md).
- **Monitoring snapshots** (`monitoring/snapshots/`): one JSON record
  per source per check. **State as of 4 December 2026: 0 snapshots
  exist.** The directory holds only `.gitkeep`. The first scheduled run
  is 18 February 2027. Until snapshots exist, every source's integrity
  status is UNKNOWN (Algorithm 9 reports this explicitly; it never
  assumes a source is intact). A smoke test on 4 December 2026 checked
  3 URLs (1 baseline established, 2 recorded as no-baseline — not
  retried as failures).

## 5. Synthetic benchmark datasets — NOT real data

`benchmarks/datasets.py` holds 12 synthetic datasets with hand-derived
known answers, used only by `benchmarks/harness.py` to test the
algorithms, plus 6 Pass 7 algorithm datasets
(`benchmarks/datasets/bench_*.json`, one per Algorithm A–F) measured in
their test files (see [BENCHMARKS.md](BENCHMARKS.md) §7 and
[PASS7_BENCHMARK_REPORT.md](PASS7_BENCHMARK_REPORT.md)). They are small
in-memory graphs and CSV-like rows; nothing in them is real legal data,
and no dataset edits the package's real CSVs or graph. The datasets are
labelled synthetic in [BENCHMARKS.md](BENCHMARKS.md) and in
`benchmarks/README.md`, and the benchmark results (45 PASS / 0 FAIL /
1 INCONCLUSIVE over 46 specs; 73 PASS / 0 FAIL over 73 metrics) are
statements about the algorithms on known synthetic inputs — not claims
about real-world accuracy. The real data (101 requirements, 387
mappings) has no ground truth for any of these algorithms.

## 6. Verification dates, per framework (summary)

| Framework | Last verified | What that date means |
|---|---|---|
| California | 2 December 2026 | CPPA spot-check by the author (28 rows → High). Sources read 21–24 November 2026. |
| EU AI Act | 1 December 2026; 23 rows 4 December 2026 | Built 1 December 2026; 23 Pass 6 rows added or re-verified 4 December 2026 (S-1). |
| NIST AI RMF | 1 December 2026 | Built from NIST AI 100-1. |
| Colorado | 4 December 2026 | Latest check (DOJ intervention verified on justice.gov). Sources verified 1–4 December 2026; data snapshot 1 December 2026. |

The quarterly re-check runs every February, May, August, and November;
the first run is 18 February 2027. It runs early if Colorado's AG rules
finalize or the enforcement stay lifts, or when new EU provisions apply.
