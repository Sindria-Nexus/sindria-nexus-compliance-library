# Known limitations — Sindria Nexus Crosswalk, Pass 6

> **NOT YET ATTORNEY-REVIEWED.** This is a public crosswalk, not legal advice.
> **Framework verification dates vary. See each framework directory and source manifest for the applicable verification date.** **Next check:** 18 February 2027.

> **Pass 7 status (4 December 2026):** this file is the Pass 6 record
> and is kept as such. The current register is
> [PASS7_KNOWN_LIMITATIONS.md](PASS7_KNOWN_LIMITATIONS.md), which
> carries every open item below forward with its Pass 7 status, plus
> the new Pass 7 limitations (Algorithms A–F limits, the F-3 closure,
> the monitoring-not-operational state, the research proposals'
> not-wired state, and the unreviewed security items).

Date: 4 December 2026. This file is the Part 12 deliverable: everything
still open, incomplete, or honestly unproven in this package. Nothing
here is a defect to be hidden — it is the list a reader or reviewer
needs before relying on anything in the package. Items are grouped by
where they come from; the Pass 5 audit's U-1..U-19 are carried forward
with their Pass 6 status, including the two the Pass 6 mapping review
resolved.

## 1. Pass 5 audit unresolved items (U-1..U-19) — Pass 6 status

| # | Item | Pass 6 status | What closes it |
|---|---|---|---|
| U-1 | CO-U-01 — AG rules (4 CCR 904-6) "Filing pending" status (eDocket 2026-00360) | PARTIALLY VERIFIED — unchanged | Fresh eDocket read before 1 January 2027 |
| U-2 | CO-U-02 — enforcement stay; whether the PI motion was filed | PARTIALLY VERIFIED / UNVERIFIED (PI-motion-filed) — unchanged; the Pass 6 mapping review re-fetched eDocket 2026-00360 on 4 Dec 2026 and it still shows only the proposed-rule filing; no PI motion filed as of that date | CourtListener docket read via live browser; PI motion due 17 December 2026 if 19 November 2026 counts as 'final adoption' — re-check on/after that date |
| U-3 | CO-U-03 — $20,000 civil-penalty figure; §6-1-112(1)(a) qualifier | PARTIALLY VERIFIED — unchanged (qualifier already in the triage row since Pass 5) | Direct read of official consolidated CRS text |
| U-4 | CO-U-05 — 14-day bar, 28-day PI clock | Open — unchanged | Docket check; best closed at the 18 February 2027 quarterly check |
| U-5 | AB 1405 §11549.83.5 official-text read | Open — unchanged | leginfo read (403 at last attempt) |
| U-6 | CA-SB947-1526 §22757.4.1 Effective_Date 2026-09-30 | UNVERIFIED — unchanged | Codified-text read |
| U-7 | CA-SB53-22757-12 × A.2.2 (Partial/High) | **Still open, preserved** — the Pass 6 mapping reviewer dissents from the Pass 5 audit (document-vs-document content overlap) and the mapping was NOT changed; the disagreement is documented in CHANGE_MANIFEST.md §2.5 | Expert review: does a frontier-model risk framework partly satisfy an org-wide AI policy? |
| U-8 | EU-AIA-ART5 × 6.1.4 (Partial/Medium) | **RESOLVED in Pass 6 (M-1)** — verdict changed to None: Art. 5 imposes no impact-assessment duty at all; it prohibits defined practices outright (EUR-Lex official text read, 4 Dec 2026) | — |
| U-9 | EU-AIA-ART17 under-mapping (13-aspect QMS → 4 Partial items) | **RESOLVED in Pass 6 (M-3)** — +20 Partial rows, each dual-grounded in direct Art. 17(1)(a)–(m) aspect text and the package's prior Partial for the same item on the incorporated standalone article; ART17 × 7.1 held for expert review (H-1) | H-1 (ART17 × 7.1) still needs expert review |
| U-10 | NIST-MEASURE-2-12-13 × A.5.5 (Partial/High) | **Still open, preserved** — verified against the source in the Pass 6 mapping review; not changed | Expert review: bundled environmental + TEVV requirement vs societal-impact control |
| U-11 | Attorney review (California module) | Not started — unchanged | California-licensed attorney review before v1.0 / before sale |
| U-12 | CA U-05 (Ninth Circuit No. 26-1591, SB 53) | Open — unchanged; Pass 6 re-check found no decision as of 28–30 Nov 2026; AB 2013 remains in force | Decision watch |
| U-13 | CA U-06 (§7157/§7124 submission portals) | Open — unchanged | Re-check before 1 April 2028 |
| U-14 | CA U-08 (AG §22757.3(c) report-receipt mechanism) | Open — unchanged | Re-check at next verification |
| U-15 | CA U-09 (Lab. Code §§1520–1526.7 display) | Open — unchanged | Re-check on/after 1 July 2027 |
| U-16 | CA U-10 (Labor Commissioner guidance on SB 947) | Open — unchanged | Re-check on/after 1 July 2027 |
| U-17 | CA U-11 (Gov. Code §§8898–8898.4 / §§11549.80–11549.86) | Open — unchanged | Re-check on/after 1 January 2027 |
| U-18 | EU-U-05 (Commission deliverables publication) | Open — unchanged; **new sub-item added in Pass 6**: Commission consultation on a draft addendum to the prohibited-practices guidelines opened 2 Dec 2026 and closes **8 Jan 2027** (added to the EU-U-05 watch) | Re-check at next verification; consultation closes 8 Jan 2027 |
| U-19 | N-02 (AI RMF revision, White House AI Action Plan) | Open — unchanged; Pass 6 re-check: NIST AI RMF 1.0 still current (one low-quality "2.0 released" claim contradicted and disregarded) | Watch; blast radius 37 requirements |

First quarterly re-check: **18 February 2027**.

## 2. Held mappings (expert review — NOT changed in Pass 6)

| # | Mapping / question | Why it is held |
|---|---|---|
| H-1 | EU-AIA-ART17 × 7.1 (Clause 7.1, resources) | The mapping reviewer flagged it explicitly: Art. 17(1)(m) names resources, but whether Clause 7.1 is the right ISO item needs the standard text, which was not reviewed. The +20 M-3 rows deliberately exclude it. |
| H-2 | Art. 16 obligations (A.6.2.7, A.6.2.8, 10.2 candidates) | Whether Art. 17's incorporation of Art. 16 duties reaches these items is a scope question for expert review, not a text-reading question. |
| H-3 | Aspect (a) / Clause 6.3 | Whether Art. 17(1)(a) (QMS scope) maps to Clause 6.3 (planning of changes) needs the standard text. |
| H-4 | A.8.3 direction (inbound vs outbound) | Whether the A.8.3 data flow is inbound (data in) or outbound (data out) relative to Art. 17 cannot be settled from public descriptions. |

## 3. The ISO/IEC 42001 standard text was NOT reviewed

This limitation applies to the whole package, not one row. Every ISO
mapping rests on the published titles of the ISO clauses and Annex A
controls and on public descriptions of ISO/IEC 42001, never on the
standard text itself. Do
not read any mapping as a claim that the standard's wording supports
it. This is why H-1, H-3, H-4 and U-7/U-10 are held, and why no
confidence value in the package means "mapping correctness" — High
confidence means source-reading diligence and open-item bookkeeping
only (see README.md and the audit report).

## 4. Algorithm limitations

- **No algorithm is novel.** The literature comparison in
  RESEARCH_METHODOLOGY.md classifies all 10: established baseline
  (#2 Jaccard, #10 greedy set cover), adaptation (#1, #4, #9),
  original implementation of a known idea (#3), original research
  hypothesis (#5, #6, #7, #8). The last four are prototypes blocked
  on missing data — see below.
- **F-3 — benchmark FAIL (closed in Pass 7 Phase 1).**
  `unsupported-mapping` / `gap_contradiction_flagged` (expected True,
  observed False in Pass 6): no algorithm read Gap/Rationale against
  Match_Strength, so a mapping whose Gap contradicts its Partial
  strength was not flagged. The Gap/Strength Contradiction Detector
  (`algorithms/contradiction.py`, Pass 7 Phase 1) now reads Gap,
  Rationale, Evidence_Examples, and Source references against
  Match_Strength; the benchmark passes and the harness exits 0. New
  limitation in its place: the detector is lexical, not semantic —
  paraphrase defeats it, and it cannot judge whether a Gap's boundary
  statement is fair; every finding is a flag for human review.
- **F-5 — recorded limitations (not failures).** Alg 1 doesn't read
  SUPERSEDES edges; Alg 7 differentiates dates but doesn't detect
  date conflicts; Alg 5 doesn't detect missing evidence; Alg 9 wasn't
  run inside the gap check (file-based inputs); Alg 2's RDI_strength
  is unimplemented.
- **Alg 5 (uncertainty propagation) — prototype only.** Ordinal
  VERIFIED/PARTIAL/UNKNOWN labels only; no probabilities (none are
  calibrated and no validation data exists). Labels: PARTIAL 325 /
  UNKNOWN 62 / VERIFIED 0. The 62 UNKNOWN rows decompose exactly as
  47 CO + 12 CA-AB2013-3111 + 3 CA-SB947-1526.
- **Alg 6 (collision detection) — never declares legal
  incompatibility.** Real data: 0 confirmed, 52 potential
  operational, 953 apparent, 568 clear. "Potential operational" is a
  screening flag, not a finding.
- **Alg 7 (volatility forecasting) — rule-based prototype only, no
  probabilities, backtest NOT VALIDATED** (0 genuine amendment events
  in the data). Bands: LOW 34 / ELEVATED 59 / HIGH 8 (HIGH = all 6 CO
  + 2 CA). Do not use it to predict anything.
- **Alg 8 (survivability) — observable factors only; the RVS factor
  is OMITTED and stated as such.** Bands: ROBUST 30 / MIXED 30 /
  FRAGILE 7 (of 67 controls). The strict reusable-but-fragile
  conjunction is empty on real data; nearest cases are A.7.5 and
  A.8.2.
- **Alg 9 (source integrity) — 0 snapshot chains exist**, so every
  source reports UNKNOWN until the monitor has run. 8
  missing-official-source issues recorded; 2 documented substitutions
  (Orrick/AB 1405, Justia/$20,000).
- **Alg 10 (coverage optimizer) — established baseline, not a
  compliance claim.** Greedy set cover (Chvátal 1979, ln n bound)
  with an EBI cost weight; centrality as a "criticality" proxy and
  artifact count as a "cost" proxy are stated as proxies. Optimized
  coverage is not compliance: universe 88 Partial-covered, 13 gaps;
  plain greedy 22 controls to full cover, cost-aware 26, naive
  frequency 48.
- **Claim-evidence heuristic — needs recalibration.** Consistent 1 /
  weak 25 / inconsistent 300 / skipped 61, median overlap 0.073.
  That is 300 rows flagged "inconsistent" by keyword overlap — a
  method needing recalibration, NOT 300 wrong mappings.
- **Alg 2 — RDI_strength NOT COMPUTED** (blocked, stated in the
  code); no equivalence verdict anywhere (similarity ranks
  candidates; a human records EQUIVALENT / OVERLAPPING / DISTINCT).
- **Alg 4 — CONFIRMED vs POSSIBLE.** Only hop-1 is CONFIRMED; hop ≥2
  is POSSIBLE. Every output states the node-counting convention.
- **Benchmarks are synthetic only.** 45 PASS / 0 FAIL / 1
  INCONCLUSIVE over 46 specs; 73/73 metrics pass. No benchmark result
  is a claim about real-world accuracy. Two of the benchmark
  engineer's own hand derivations were wrong and the benchmark caught
  them (articulation points for datasets (a) and (e) each missed one
  cut) — the derivations were corrected, the dataset constructions
  were unchanged, no algorithm was tuned.
- **Part 4 research — feasibility limits.** Temporal knowledge graph:
  forward-capture only (no version history exists — a bitemporal
  per-release snapshot table is the prototype). Semantic equivalence:
  two-layer system, never an automatic verdict. Regulatory network
  (C): a REWS queue + monitoring register, not a network. Artifact
  analysis (D): computable only on mappings, not artifacts (no
  artifact corpus). Structural importance (E): most feasible
  (betweenness + articulation points, computable today). Diachronic
  analysis (F): not feasible (no diachronic corpus —
  archive-and-collect only).

## 5. Monitoring — not yet operational

- **0 snapshots exist.** Every source reports UNKNOWN until the first
  scheduled run. First scheduled run: 18 February 2027 (quarterly
  per README.md); weekly until the 17 December 2026 PI-motion date
  passes, given the 7-day docket interval.
- **No cron is wired up.** `--scheduled` is ready; the scheduling
  decision belongs to the package owner.
- **Deliberately unseeded items** (recorded in `monitoring/README.md`
  with reasons): EU-U-05, CA-U-10, CO-U-04, CO-U-01 eDocket, ISO — no
  cited URL exists for them in the package.
- **The monitor never edits data.** A detected change goes to the
  human review queue; only a reviewer decides what, if anything,
  changes. No auto-apply path exists by design.
- **Smoke-test result (4 Dec 2026):** NIST page 200/baseline written;
  EUR-Lex + CO AG page returned empty 202s (bot mitigation) —
  recorded as no-baseline, not retried.

## 6. Graph — known discrepancies and limits

- **SUPERSEDES / CONFLICTS_WITH defined with zero edges.** No data
  exists to support either relation; inventing edges would invent
  legal facts. Alg 1 therefore doesn't read SUPERSEDES edges (see
  §4, F-5).
- **WATCH_ITEMS blast radii disagree with the data dictionaries**
  for CA-U-05 (says 7 SB 53 requirements; the dictionary attributes
  rows to CA-AB2013-3111) and CO-U-03 (says blast 6; the triage scopes
  the $20,000 figure to CO-SB26189-1706). The graph follows the
  dictionaries. 6 by-design orphans are flagged, not errors.
- **11 edge types defined, 9 present** in the shipped graph.
- **EVALUATED_NO_MAPPING edges are explicit** — None pairs are never
  dropped or relabelled.

## 7. Interface and CI

- **The interface is a local viewer, not a service.** Binds
  127.0.0.1 only; no analysis logic in the interface (numbers come
  from the graph and RI engines). The ROUTES registry is an extension
  point, not a plugin system.
- **CI workflows are configured, not yet run on GitHub.** No badge is
  claimed and none is shown. The benchmark harness step gates the
  build since Pass 7 Phase 1 (the `continue-on-error: true` carve-out
  for the known FAIL was removed when F-3 closed) — a failed harness
  run fails the build.
- **The interface was not live-browser tested** (`app.html` was code
  reviewed — `esc()` + JSON responses — only).

## 8. Security — residual notes

- The SSRF guard is a **denylist, not an allowlist**: a hostname
  resolving to an address outside the denied ranges is allowed, and a
  redirect chain is re-validated only after the fetch (the request
  itself cannot be undone — only its content is discarded). DNS
  re-validation inside the redirect handler is intentionally not done
  (blocking lookup in the redirect path).
- `198.18.0.0/15` (benchmarking range) is deliberately NOT denied:
  sandboxed resolvers answer every public name from it. It is not
  routable to the operator's LAN. See `monitoring/politeness.py`.
- `detect_cycles` enumeration is capped at 500 cycles (reported in
  the return value).
- Operator CLIs (`--pkg-root`, `--json`, `--export`) are
  trusted-input-only by design: code from the named tree is imported
  and executed. The operator chooses the tree.
- Full review record: SECURITY.md §6; report kept outside the
  package (internal working file, not included in this repository).

## 9. What this package is not

- Not legal advice, not a compliance determination, not a
  certification, and not a substitute for attorney review (required
  before v1.0, and California-licensed attorney review before the CA
  module is sold).
- Not a claim that ISO 42001 buys EU AI Act compliance: certification
  alone buys no presumption of conformity.
- Not a live regulatory feed: verification dates are 1–4 December
  2026 and the next check is 18 February 2027 (sooner for the dated
  items in §1: 17 December 2026 PI motion, 1 January 2027 CO-U-01
  and CA U-11, 8 January 2027 EU consultation close).
- The 359 unreviewed rows (387 − 28 CPPA rows reviewed by the author)
  have no reviewer. Only the 28 CPPA rows carry a filled Reviewer
  field.
