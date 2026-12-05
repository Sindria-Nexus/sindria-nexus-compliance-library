# ISO/IEC 42001 × EU AI Act / NIST AI RMF / Colorado SB 26-189 / California

> **NOT YET ATTORNEY-REVIEWED.** This is a public crosswalk, not legal advice.
> It maps the 69 ISO/IEC 42001:2023 mapped items (31 clause/subclause
> requirements plus 38 Annex A reference controls) against the requirements of four
> AI-governance frameworks so you can see where they help and where
> they don't. It is not a compliance opinion, and it is not a substitute for
> advice from a licensed attorney.
>
> **Framework verification dates vary. See each framework directory and source manifest for the applicable verification date.** **Next check:** 18 February 2027.

**Version:** Draft v1.0
**License:** CC BY 4.0 (see [LICENSE](LICENSE))

The full crosswalk is published free under CC BY 4.0.

> **PQC status, plainly.** The PQC crosswalk in this package has 100
> rows. **None is VERIFIED. 58 are "verified with limitations" and 42
> are flagged "requires expert review" — and all 100 are unreviewed by
> a human expert.** No attorney review exists. Treat every PQC row as
> unchecked work, not as a finding.
>
> **Expert review goes to 9 rows first:** PQC-X041, PQC-X042,
> PQC-X043, PQC-X046, PQC-X047, PQC-X048 (NSA CNSA 2.0) and PQC-X050,
> PQC-X051, PQC-X053 (EO 14412 / OMB M-26-15). They are the only rows
> that say something is mandatory, so they carry the highest liability
> if misread — they go to a lawyer or expert before any other row.

## What this is

One crosswalk, four frameworks, one spine. The crosswalk maps the in-scope requirements selected and defined by the methodology for each framework to the 69 ISO/IEC 42001 mapped items — 31 management-system clause/subclause requirements (Clauses 4–10) plus 38 Annex A reference controls — that help meet them, or don't. The point is the opposite of a vendor's
compliance page: this is what an ISO 42001 management system already evidences
for each framework, what still needs a wrapper (a named owner, a retention
rule, a documented threshold), and what the controls never give you — the
framework-specific duties themselves.

**The structured data is the point.** This repository is the data, in CSV,
with a methodology and a source-verification record per framework.

## The four frameworks

| Framework | Directory | Requirements | Mappings | Confidence (High/Medium) | Status | Last verified |
|---|---|---|---|---|---|---|
| California AI laws | [california-preview](california-preview/) | 40 | 123 | 89/34 | Published v0.1-preview | 2 December 2026 |
| EU AI Act | [eu-ai-act](eu-ai-act/) | 18 | 90 | 0/90 | Draft v1.0 | 1 December 2026 (23 rows re-verified 4 December 2026) |
| NIST AI Risk Management Framework | [nist-ai-rmf](nist-ai-rmf/) | 37 | 127 | 127/0 | Draft v1.0 | 1 December 2026 |
| Colorado SB 26-189 | [colorado](colorado/) | 6 | 47 | 22/25 | Draft v1.0 | 4 December 2026 |

**Totals (this repository):** 101 requirements, 387 mappings (326 Partial /
61 None / 0 Full — zero Full is deliberate), 69 ISO/IEC 42001 mapped items (31 clause/subclause requirements + 38 Annex A controls; the union across all four frameworks — only California uses all 69). Confidence:
238 High / 149 Medium. See [ISO-42001-CONTROLS.md](ISO-42001-CONTROLS.md) for the 69-item list and the counting convention.

## How to read a mapping

Each mapping row links one ISO/IEC 42001 mapped item (a Clause 4–10 requirement or an Annex A control) to one framework
requirement, with a match strength:

- **Partial** — the mapped item helps with part of the requirement; the Gap
  column says what is left. A Partial is not a pass.
- **None** — the mapped item does not help at all.
- **Full** — the mapped item satisfies the requirement outright. There are no
  Full matches in this crosswalk, by design: no single ISO 42001 mapped item alone
  satisfies a statutory or framework duty in full.

Every mapping carries a Gap (what the control leaves uncovered), Evidence
examples (records an auditor would look for), a Rationale, and the Source
URL the requirement text rests on, plus a Confidence rating (High/Medium)
and a Last_Reviewed field that stays blank until an expert reviewer fills it (28 California CPPA rows were filled 2 December 2026).

**High** means the requirement's text was read directly in an official
source, the ISO/IEC 42001 item's scope was confirmed from a public description,
and no open item bears on that requirement. High reflects source reading
and scope confirmation, not expert review. **Medium** covers everything
else.

The `Effective_Date` column means something slightly different in each framework — the date the duty in the row first bites (California), the earliest application date (EU AI Act), the statute's effective date (Colorado), or the publication date where no duty takes effect (NIST AI RMF). Read each framework's data-dictionary definition before comparing dates across frameworks.

## What these are not

Readiness guidance, not a certification guarantee. ISO 42001 certification
alone buys **no** EU AI Act presumption of conformity. A vendor's own
ISO 42001 certification covers the vendor, not your deployment of it. An
auditor still needs your policies, your risk register, your impact
assessments, and your own processes — the controls are evidence inside that
system, not a substitute for it.

## Staying current

Frameworks change constantly — the EU AI Act was amended by the Digital
Omnibus Regulation (EU) 2026/1744; Colorado's AG rules are announced but not
final; six California items are still unverified (U-05, U-06, U-08, U-09, U-10, U-11). Each framework directory
carries its own `Last verified` date; the dates differ by framework — see the table above. Treat anything older than a few months as a
prompt to re-check, not as a fact. Pin a version when you rely on a page.

The quarterly re-check runs every February, May, August, and November; the
first run is 18 February 2027. It runs early if Colorado's AG rules finalize
or the enforcement stay lifts, or when new EU provisions apply (the Art. 5 additions apply from 2 December 2026, and the Art. 111(4) deadline to comply with the Art. 50(2) marking duty falls on 2 December 2026).

## Reproducibility — Audit Scripts

The `scripts/` directory at the repository root holds the audit scripts
used to verify this package. They need only Python 3 (standard library,
no network access) and run from the repository root:

```
python3 scripts/audit_main.py      # counts, duplicates, orphans, blank fields, URLs, dates
python3 scripts/audit_nist72.py    # NIST: 72 AI RMF Core subcategories, exactly once
python3 scripts/audit_iso_split.py # ISO: 69 mapped items = 31 Clause 4–10 + 38 Annex A
python3 scripts/verify_pass4.py    # full Pass 4 / 4.1 / 4.2 verification suite
```

Each script calculates its actuals from the CSVs and documents and compares
them against expected values hard-coded from the audit brief; the comparison
is the check, not the calculation. Each script prints concise human-readable
results and exits non-zero if any expected invariant fails. `audit_main.py`, `audit_nist72.py`, and
`audit_iso_split.py` write their findings JSON next to themselves
(`scripts/audit_main.json` etc.); those files are generated outputs, not
part of the package.

Two `audit_main.py` result labels need reading correctly. Its "duplicate
Source_URL for same Req_ID" count (88) is the normal structure of the data,
not an error: one source per requirement is shared across that
requirement's many control mappings. Its 6 "orphan requirements" are the
six intentionally unmapped California requirements (five FEHA rows and
CA-SB947-1520). Exact-duplicate rows, duplicate (Control_ID, Req_ID)
pairs, and duplicate requirement IDs are all zero. The CSV cell-level diff against the pre-Pass-4 backup
in `verify_pass4.py` runs only when that backup is present — it is a
historical Pass 4 build input and is not distributed.

The scripts validate repository consistency — counts, IDs, distributions,
terminology, dates, links, and file inventory. They do not provide legal
advice and do not verify the law itself; the sources in each framework's
`docs/sources.md` are the authority for that.

### What High confidence means

High records source-reading diligence and open-item bookkeeping: the cited
source was read directly and no open item bears on the row. It does **not**
measure mapping correctness — whether the ISO/IEC 42001 item really fits the
requirement was judged from public descriptions of the standard, because the
ISO/IEC 42001 standard text itself was never read for any row in this
package. Review is equally narrow: the only filled Reviewer in the package
is the author (Johnathan Payne) on the 28 California CPPA rows; the other
339 mapping rows have no reviewer, and there has been no independent expert
review. Treat High as "the source was read and nothing is known to be
open", not as "an expert checked this mapping".

## Regulatory intelligence

`REGULATORY_INTELLIGENCE.md` documents the derived scores computed from
this package's data by `scripts/regulatory_intelligence.py` (Python 3,
standard library only, no network; run from the repository root):

```
python3 scripts/regulatory_intelligence.py [--json out.json]
python3 scripts/regulatory_intelligence.py --impact CA-SB53-22757-12
```

It computes Control Leverage (greedy marginal set cover), the Regulatory
Convergence Index (Jaccard over the ISO-item sets used per framework), the
Compliance Compression Ratio, the Evidence Burden Index, Exposure Momentum,
Evidence Decay, the Source Authority Score, a lexicographically ordered
Early-Warning list, Change-Impact Propagation, and dependency concentration.
The scores are derived from this package's mappings and dates — they are
analytic summaries of the crosswalk, not legal conclusions.

## Pass 6–7 components — graph, algorithms, monitoring, interface, benchmarks

Pass 6 builds a regulatory-intelligence engine on top of the crosswalk;
Pass 7 extends it (six new algorithms, a schema-v2 graph, a full
monitoring pipeline, algorithm API endpoints, and a second security
review). The full map is [ARCHITECTURE.md](ARCHITECTURE.md); the
per-component documents are:

- **Knowledge graph** (`graph/`, 1,588 nodes / 2,841 edges, DAG, 0
  cycles, schema v2) — built from the CSVs by `python3 -m graph.build`,
  rebuilt byte-identically every time. Schema v2 adds four node types
  (assessment, responsible_party, change_event, finding) and four edge
  types (ASSESSMENT_OF, APPLIES_TO, AFFECTS, HAS_FINDING) on top of
  the v1 types; every v1 node and edge is preserved. See
  `graph/README.md` and `graph/MIGRATION.md`.
- **Algorithms** (`algorithms/`, 16 algorithms + the claim-evidence
  heuristic, one CLI: `python3 -m algorithms.cli <id>`, 17 ids) — the
  ten Pass 6 algorithms plus six Pass 7 algorithms: A Contradiction
  Intelligence (Gap/Strength Contradiction Detector), B Change
  Propagation, C Cross-Jurisdictional Divergence, D Evidence Integrity
  and Confidence, E Blind Spot Discovery, F Adversarial Crosswalk
  Validation. Every algorithm carries an honest classification
  (established baseline, adaptation, original implementation, or
  research hypothesis) and emits no probabilities. See
  [ALGORITHM_CATALOG.md](ALGORITHM_CATALOG.md) and
  [RESEARCH_METHODOLOGY.md](RESEARCH_METHODOLOGY.md) for the
  literature comparison and the claims the project must not make.
  Per-algorithm benchmark results are in
  [PASS7_BENCHMARK_REPORT.md](PASS7_BENCHMARK_REPORT.md).
- **Monitoring** (`monitoring/`, 34 configured sources) — SHA-256 change
  detection with a human review queue; it never edits the data. The
  Pass 7 pipeline adds retrieval, normalisation, version comparison,
  substantive-change classification (8 classes), requirement-level
  impact, and reproducible reports; scheduling is cron-based by design
  (no daemon is installed). No snapshots exist yet (first scheduled
  run 18 February 2027). See `monitoring/README.md`.
- **Interface** (`interface/`, stdlib HTTP server on 127.0.0.1:8765) —
  a local read-only viewer, 15 routes (including
  `/api/algorithms` and `/api/algorithms/<slug>` for the six Pass 7
  algorithms), single-file app. See `interface/README.md` and
  `interface/API.md`.
- **Benchmarks** (`benchmarks/`, 12 synthetic datasets + 6 Pass 7
  algorithm datasets) — harness 46 specs: 45 PASS / 0 FAIL /
  1 INCONCLUSIVE; 73 metrics: 73 PASS / 0 FAIL. The former FAIL
  (`unsupported-mapping` / `gap_contradiction_flagged`) is closed by
  the Gap/Strength Contradiction Detector
  (`algorithms/contradiction.py`, Pass 7 Phase 1), which reads
  Gap/Rationale against Match_Strength. See [BENCHMARKS.md](BENCHMARKS.md)
  and [PASS7_BENCHMARK_REPORT.md](PASS7_BENCHMARK_REPORT.md).
- **Intelligence expansion (proposals, not implemented).**
  `research/` holds mapping proposals for three further frameworks —
  OECD AI Principles, the Council of Europe Framework Convention on AI,
  and the UNESCO Recommendation on the Ethics of AI — built from
  authoritative public text. They are PROPOSALS: none is wired into
  the data, the graph, or any algorithm, and the verified counts
  (101 requirements / 387 mappings) are unchanged. See
  [PASS7_ALGORITHM_RESEARCH_REPORT.md](PASS7_ALGORITHM_RESEARCH_REPORT.md).
- **Data provenance** — origins, verification dates, and the mapping
  change record for every dataset: [DATA_PROVENANCE.md](DATA_PROVENANCE.md).
  The authoritative per-change record for Pass 6 is
  [CHANGE_MANIFEST.md](CHANGE_MANIFEST.md); for Pass 7 it is
  [PASS7_CHANGE_MANIFEST.md](PASS7_CHANGE_MANIFEST.md).
- **Security** — threat model (regulatory source content is untrusted
  input), controls, and how to report a vulnerability:
  [SECURITY.md](SECURITY.md). The Pass 6 review (4 December 2026)
  found 0 CRITICAL / 0 HIGH / 3 MEDIUM / 10 LOW, all fixed; the
  Pass 7 review found 0 CRITICAL / 0 HIGH / 0 MEDIUM / 9 LOW, all
  fixed in the Pass 7 integration, with regression tests; the live
  demonstrations in SECURITY.md §6 still fail closed.
- **Roadmap** — what Pass 6 and Pass 7 did, what they explicitly did
  not do, and proposed future work with the blocking input named for
  each item: [ROADMAP.md](ROADMAP.md).
- **Continuous integration** — `.github/workflows/ci.yml` (verification
  suite, audits, tests, graph determinism; the benchmarks harness step
  gates the build since Pass 7 Phase 1, when F-3 closed) and
  `.github/workflows/security.yml` (basic grep checks, credential-free).
  No workflow claims a passing badge: the workflows are configured, not
  yet run on GitHub.

## Pass 7.1 — PQC module (`pqc/`)

> **NOT YET ATTORNEY-REVIEWED.** The PQC module has had no attorney
> review, and all 100 crosswalk rows are unreviewed (expert review
> required). Do not present it as validated.

Pass 7.1 adds a post-quantum cryptography module on top of the
crosswalk, without changing any Pass 7 data (the 8 framework CSVs
and `graph/graph.json` + `graph/graph.graphml` are byte-identical).
What it is: an 82-row source catalogue with a verification method
per row; a 31-row algorithm inventory (`ALG-*` ids); a 32-category
control taxonomy; an asset schema (41 properties, 11 required); a
six-score risk model (F = 0.40·A + 0.40·B + 0.20·E) with worked
examples and a weight sensitivity analysis; a maturity model (16
criteria, 6 levels) and a 24-question self-check; a 100-row PQC
crosswalk (PQC-X001…PQC-X100, all unreviewed); a hybrid analysis;
a 22-row evidence catalogue; a graph fragment (24 nodes / 45 edges)
merged into a combined 1,612-node / 2,886-edge graph; capabilities
A–H specified with A, B and G prototyped (stdlib-only,
deterministic); a 59-check validator; a 16-row monitoring
watchlist (15 seeded, 1 PENDING); and a website-ready hub bundle
(guide, verified timeline, self-check).

- **Layout.** `pqc/standards/` (source catalogue),
  `pqc/algorithm_inventory/`, `pqc/control_taxonomy/`,
  `pqc/asset_schema/`, `pqc/risk_models/`,
  `pqc/migration_maturity/`, `pqc/hub/` (guide, timeline,
  self-check), `pqc/crosswalk/`, `pqc/hybrid/`,
  `pqc/evidence_catalogue/`, `pqc/graph/`, `pqc/algorithms/`,
  `pqc/benchmarks/`, `pqc/validation/`, `pqc/monitoring/`,
  `pqc/regulatory_sources/`.
- **Counts.** 82 catalogue rows (primary-live 17, primary-search
  28, secondary-corroborated 37, not-live-checked 0); 31 inventory
  rows; 100 crosswalk rows; 109 timeline rows; 222 files in the
  package (155 Pass 7 + 62 Pass 7.1 workstream + 5 assembly).
- **Run the validator.** `python3 pqc/validation/validate_pqc.py`
  — 59/59 checks, all passing. Full verification:
  `python3 scripts/verify_pass4.py` (153/153), full unit suite
  588/588, benchmark harness 45/0/1.
- **Hub contents.** `pqc/hub/pqc-hub-guide.md` (what PQC is and is
  not — PQC ≠ QKD, KEM ≠ encryption — standards at a glance,
  verified timeline, migration guidance, who must act by when, 12
  FAQs, disclaimers), `pqc/hub/pqc-timeline.md`,
  `self-check-questionnaire.json`, `self-check-scoring.py`,
  `self-check-examples.md`, and `pqc/hub/README.md` (manifest and
  how a site build consumes the files). Statuses as of 4 December
  2026; not legal advice; not certification.
- **Headline finding.** No general framework in scope explicitly
  requires PQC for the private sector; binding PQC duties are
  narrow (CNSA 2.0 for NSS; EO 14412 / OMB M-26-15 for federal
  high-value assets and high-impact systems).
- **Records.** [PASS7-1_CHANGE_MANIFEST.md](PASS7-1_CHANGE_MANIFEST.md),
  [PQC_INTEGRATION_REPORT.md](PQC_INTEGRATION_REPORT.md),
  [PASS7-1_KNOWN_LIMITATIONS.md](PASS7-1_KNOWN_LIMITATIONS.md).

## Contact

Questions about the crosswalk, corrections, or the Sindria Nexus services behind it: contact@sindrianexus.com.

## Disclaimer

This is a mapping aid, not legal advice or a compliance guarantee. ISO 42001
evidence does not equal legal compliance. Applicability of each
control is set in your Statement of Applicability and tested by your auditor.
