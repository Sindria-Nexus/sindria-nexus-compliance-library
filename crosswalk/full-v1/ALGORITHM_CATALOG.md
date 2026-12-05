# Algorithm Catalog — Pass 6, Part 3 + Pass 7, Phase 2

> **NOT YET ATTORNEY-REVIEWED.** This is a public crosswalk, not legal advice.
> **Framework verification dates vary. See each framework directory and source manifest for the applicable verification date.** **Next check:** 18 February 2027.

Date: 4 December 2026. All ten Part 3 algorithms plus the claim-evidence
heuristic are implemented in `algorithms/` and runnable through one CLI,
together with the six Pass 7 algorithms A–F:

```bash
python3 -m algorithms.cli --list
python3 -m algorithms.cli <id> [--json out.json]
```

Algorithm 4 needs `--node <id>` and `--change-kind
source|provision|effective_date|interpretation`; Algorithm B needs the
same two flags. Every algorithm is deterministic, standard library
only, and reads the package data (the CSVs and the built graph) — none
fetches anything from the network. Reference date for every
date-relative verdict: **2026-12-04**.

**On novelty (read first).** None of the ten Pass 6 algorithms is a
novel algorithm. Two are established methods used as baselines (#2
Jaccard, #10 greedy set cover); four are adaptations of established
methods (#1, #4, #9, and the target method of #5); two are original
implementations of known ideas (#3, and the application half of #10);
four are original research hypotheses (#5, #6, #7, #8). The same holds
for the six Pass 7 algorithms: A extends the Phase 1 lexical detector
with cross-row checks and explainable reports; B is an adaptation of
change-impact analysis (Bohner & Arnold); C is an adaptation of
established methods (Jaccard, TF-IDF cosine retrieval, lexical
deontic-modality extraction) composed into an ordered-rule classifier;
D is an original implementation of a known idea (ISO 19011
evidence-based approach + OECD composite-indicator practice); E is an
original implementation of a known idea (coverage-gap set difference +
inter-rater disagreement flagging); F is an adaptation of mutation
testing (DeMillo et al. 1978) and adversarial benchmarking. What is
original work is applying these methods to this particular
four-framework crosswalk, the verified counts they are computed from,
and the audit trail. The literature comparison and the classification
scheme are in [RESEARCH_METHODOLOGY.md](RESEARCH_METHODOLOGY.md).

**Classifications used below.** The exact wording is the classification
from the research notes: (a) original research hypothesis; (b) original
implementation of a known idea; (c) adaptation of an established
algorithm; (d) established method used as a baseline.

**No probabilities anywhere.** No algorithm emits a probability, a
percentage likelihood, or a calibrated confidence figure. Ordinal bands
(LOW / ELEVATED / HIGH; ROBUST / MIXED / FRAGILE; VERIFIED / PARTIAL /
UNKNOWN) are work-queue priorities and descriptive labels, not
predictions.

---

## 1 — Obligation Dependency Engine

- **Purpose.** Find the structurally load-bearing requirements and ISO
  items in the requirement–control bipartite graph: which nodes sit on
  the most shortest paths (betweenness), which nodes split the graph if
  removed (articulation points), which requirements have exactly one
  Partial item (sole-Partial), and which requirements share open triage
  items (conditional dependencies).
- **Classification:** (c) adaptation of an established algorithm —
  change-impact analysis (Bohner & Arnold) and graph centrality (degree,
  Brandes betweenness, Tarjan articulation points) applied to the
  regulatory bipartite requirement–control graph.
- **Inputs:** the Partial-mapping bipartite graph (170 nodes, 326 edges),
  `graph/schema.py` `OPEN_ITEMS`, the built graph for cascading impact.
- **Outputs:** per-requirement and per-control betweenness rankings,
  articulation-point list, sole-Partial list, uncovered list, conditional
  dependency groups, per-hub explanations naming shared items and
  dependents.
- **Key numbers on real data (run 4 December 2026):** top requirements
  by betweenness — CA-SB53-22757-12 0.2554, EU-AIA-ART17 0.2014,
  CA-ADMT-7150 0.0934; top items — iso-9.1 0.0854, iso-6.1.2 0.0652,
  iso-A.8.5 0.0642. Articulation points: 20 (including iso-9.1,
  iso-6.1.2, iso-A.7.5, iso-A.8.2, CA-SB53-22757-12). Sole-Partial
  requirements: 15. Independent obligations: 0 — every requirement with
  a Partial shares at least one item. Uncovered requirements: 13.
  Conditional-dependency groups: 10 (including CO-U-05 → all 6 CO
  requirements, N-02 → all 37 NIST requirements, EU-U-01 → all 18 EU
  requirements). Degree-vs-betweenness benchmark (top 5): overlap 4/5
  for requirements and 4/5 for items, same top-1 in both
  (CA-SB53-22757-12; iso-9.1).
- **Limitations:** works on the Partial-mapping bipartite graph only; it
  does not read SUPERSEDES edges. Betweenness is labelled structural
  position, not legal importance, in code, CLI, and JSON.
- **What it does NOT do:** it does not rank legal priority, does not
  say which requirement matters most in law, and does not predict which
  requirement will change.

## 2 — Regulatory Divergence Intelligence

- **Purpose.** Compare two frameworks across seven dimensions (scope,
  terminology, deadline, responsible parties, enforcement, evidence
  expectations, substantive conflicts) and report where they diverge.
- **Classification:** (c) adaptation of an established algorithm —
  Jaccard / RDI_presence is (d) established baseline (Jaccard 1901);
  the TF-IDF cosine similarity layer is (c) adaptation of
  provision-level transposition retrieval (Nanda 2019); the
  equivalence-judgment layer is human-only and is NOT implemented.
- **Inputs:** the four frameworks' ISO-item sets and requirement texts
  from the CSVs.
- **Outputs:** six pairwise reports (one per framework pair), each with
  scope Jaccard (all mappings and Partial only), RDI_presence
  (1 − Jaccard), TF-IDF cosine statistics with top pairs and shared
  terms, median Effective_Date deltas, and an explicit
  `equivalence_verdict: null` on every pair.
- **Key numbers on real data (run 4 December 2026):** Jaccard (all
  mappings) — CA–NIST 0.942, CA–EU 0.681, EU–NIST 0.672, EU–CO 0.500,
  CA–CO 0.449, NIST–CO 0.433; these reproduce the values in
  [REGULATORY_INTELLIGENCE.md](REGULATORY_INTELLIGENCE.md) exactly.
  RDI_presence = 1 − Jaccard on every pair. TF-IDF cosine means
  0.012–0.052 per pair (CA–EU mean 0.031, max 0.172). **RDI_strength:
  NOT COMPUTED** on every pair — blocked, stated per pair.
- **Limitations:** RDI_strength has no determinate value until a
  per-(item, framework) strength aggregation is defined. Substantive
  conflicts are NOT ASSESSED (zero CONFLICTS_WITH edges, no conduct
  taxonomy). Median Effective_Date deltas compare dates, not duties —
  Effective_Date means something different per framework. The TF-IDF
  cosine layer is negation-blind: "not" is a stopword, so "must publish"
  vs "must not publish" scores cosine 1.0. No equivalence is ever claimed
  on cosine alone (`equivalence_verdict` is always null and the
  equivalence-judgment layer is human-only), but this failure mode is
  documented here so a reader does not mistake a high cosine for
  agreement.
- **What it does NOT do:** it never emits an automatic equivalence
  verdict. Similar wording is not equivalent obligation; dissimilar
  wording is not distinct obligation. Equivalence is a human legal
  judgment.

## 3 — Evidence Sufficiency Intelligence

- **Purpose.** Score each requirement on seven explicit evidence
  dimensions (existence, relevance, completeness, recency,
  authenticity, traceability, independent verification) and report a
  per-dimension verdict, with no aggregate score and no overall
  sufficiency verdict.
- **Classification:** (b) original implementation of a known idea —
  the ISO 19011 evidence-based approach (sufficiency + appropriateness)
  expressed as seven explicit per-dimension rules over this package's
  columns. Dempster–Shafer combination is NOT implemented.
- **Inputs:** mapping rows per requirement (`Evidence_Examples`,
  `Source_Type`, dates, `Reviewer`/`Last_Reviewed`), the graph for
  artifact counts.
- **Outputs:** seven dimension verdicts per requirement (SUPPORTED /
  PARTIAL / UNKNOWN / NOT SUPPORTED) with the rule and the evidence for
  each, plus a remains-unverified list.
- **Key numbers on real data (run 4 December 2026, 707 dimension
  verdicts over 101 requirements):** SUPPORTED 278, PARTIAL 210,
  UNKNOWN 103, NOT SUPPORTED 116. Per dimension: existence 88 SUPPORTED
  / 13 NOT SUPPORTED; relevance 1 SUPPORTED / 86 PARTIAL / 1 NOT
  SUPPORTED / 13 UNKNOWN; completeness 78 UNKNOWN / 20 PARTIAL / 3 NOT
  SUPPORTED; recency 95 SUPPORTED / 6 UNKNOWN; authenticity 94 SUPPORTED
  / 1 PARTIAL (CA-AB1405-11549-82, secondary) / 6 UNKNOWN; traceability
  95 PARTIAL (ceiling — link liveness not re-checked offline) / 6 NOT
  SUPPORTED; independent verification 93 NOT SUPPORTED / 8 PARTIAL
  (self-review by the author; no independent reviewer exists in the
  data).
- **Limitations:** relevance SUPPORTED is rare (1/101) because keyword
  sets drawn from long summaries are large; thresholds are stated
  conventions, not measurements, and were not re-tuned after seeing the
  results. Completeness is UNKNOWN for 78/101 requirements (their texts
  enumerate no aspects). Traceability caps at PARTIAL offline.
- **What it does NOT do:** it does not measure evidence sufficiency.
  The Evidence Burden Index measures mapping count plus character
  volume; ISO 19011 sufficiency is auditor judgment over sampled,
  corroborated evidence. The module docstring states sufficiency is not
  compliance.

## 4 — Regulatory Change Blast Radius

- **Purpose.** Given a changed node and a change kind (source,
  provision, effective_date, interpretation), report what the change
  reaches: CONFIRMED impacts (hop 1) versus POSSIBLE impacts (hop 2+),
  on the full graph and on the mapping subgraph separately.
- **Classification:** (c) adaptation of an established algorithm —
  change-impact analysis (Bohner & Arnold); blast radius as the
  reachable set over the dependency graph.
- **Inputs:** a node id, a change kind, the built graph. Delegates to
  `graph.propagate` (full graph) and `graph.impact` (mapping subgraph);
  never re-implements traversal.
- **Outputs:** the node-counting convention stated in every output,
  full-graph and mapping-subgraph results kept separate, downstream
  derived results named per run (Control Leverage, RCI, CCR, EBI,
  Exposure Momentum, Evidence Decay, SAS, REWS, impact, Dependency
  Concentration, check_links) with CONFIRMED only when the changed node
  is a direct input.
- **Key numbers on real data (run 4 December 2026,
  CA-SB53-22757-12, kind `provision`):** full graph — 1,144 affected
  nodes (90 CONFIRMED hop 1, 1,054 POSSIBLE hop 2+, max hop 5);
  mapping subgraph — 96 nodes (31 ISO items + 65 other requirements).
  Node-counting convention: distinct node ids, changed node hop 0
  excluded, CONFIRMED = hop 1, POSSIBLE = hop ≥ 2 with hop distance, the
  two traversals never mixed.
- **Limitations:** the full-graph traversal reaches all 1,588 nodes from
  almost any start node (the graph is fully connected through shared
  frameworks, sources, and artifacts) — the tight, actionable radius is
  the mapping-subgraph impact, and both are always reported separately.
  An `interpretation` change on a requirement co-changes its obligation
  node (documented in the output).
- **What it does NOT do:** a blast-radius number without its stated
  counting convention is meaningless — the Pass 5 audit's own 62/34
  figures were unreproducible for exactly that reason, and this
  algorithm never emits a count without the convention attached.

## 5 — Regulatory Uncertainty Propagation

- **Purpose.** Propagate uncertainty through the mapping chain
  (requirement → mapping → source → evidence → verification) as ordinal
  labels, weakest-link, with a stated raise exception.
- **Classification:** (a) original research hypothesis — Legal
  Uncertainty Gradient propagation mechanics (ordinal weakest-link with
  a stated raise exception); no calibration data exists, so NO
  percentages and NO probabilities are emitted.
- **Inputs:** mapping rows, open-item attributions, reviewer fields,
  algorithm 3 dimension verdicts for the evidence stage.
- **Outputs:** per-mapping labels VERIFIED / PARTIAL / UNKNOWN with the
  full propagation path (stage → level → reason → rule), plus derived
  analytics labels for the ten derived results.
- **Key numbers on real data (run 4 December 2026):** PARTIAL 325,
  UNKNOWN 62, VERIFIED 0. The 62 UNKNOWN decompose exactly: all 47 CO
  mappings (CO-U-05 litigation) + 12 CA-AB2013-3111 mappings (CA-U-05
  litigation) + 3 CA-SB947-1526 mappings (unverified Effective_Date).
  Derived analytics: 8 of 10 UNKNOWN (Control Leverage, RCI, CCR, EBI,
  REWS, impact, Dependency Concentration, Exposure Momentum); Evidence
  Decay and Source Authority Score PARTIAL. The raise-by-one rule never
  fires on real data (the only reviewer is the author; the rest are
  blank) and is tested on synthetic data only.
- **Limitations:** no VERIFIED mapping exists on this data by
  construction (no independent expert review exists). Stated caps:
  independent verification raises a mapping by one level (cap VERIFIED);
  interpretation caps at PARTIAL without independent expert review;
  EU-U-01 caps all EU source reliability at PARTIAL; CO-U-03 caps
  CO-SB26189-1706 rows at PARTIAL.
- **What it does NOT do:** it does not quantify uncertainty. There are
  no numeric scores, no percentages, no probabilities — verified by a
  unit test that no `%` appears in the JSON output.

## 6 — Obligation Collision Detection

- **Purpose.** Screen cross-framework requirement pairs for candidate
  conflicts, in four honesty classes: confirmed textual conflict /
  potential operational conflict / apparent conflict requiring legal
  interpretation / no identified conflict.
- **Classification:** (a) original research hypothesis — deontic
  conflict detection is an established research area, but it presupposes
  formalised norms (obligation / permission / prohibition over a defined
  conduct), and this dataset records requirement text, not a conduct
  taxonomy or a conflict rule.
- **Inputs:** requirement texts (retention periods and reporting
  deadlines by regex, including number words; documentation /
  data-handling / accountability-actor keyword sets), cross-framework
  pairs only.
- **Outputs:** counts by class over every candidate pair, the confirmed
  and potential findings in full, the top 50 apparent findings by
  shared-token count, 5 clear examples, and separate contradictory-date
  data-quality notes.
- **Key numbers on real data (run 4 December 2026, revised in Pass 7.2
  assembly after the Alg 6 unit/number-word fixes):** 0 confirmed
  textual conflicts, 52 potential operational conflicts, 953 apparent
  conflicts requiring legal interpretation, 568 screened clear — from
  1,573 candidate pairs out of 5,050 cross-framework pairs. No
  CONFLICTS_WITH graph edge is created. 3 contradictory-date
  data-quality notes recorded separately from collisions.
- **Limitations:** "same conduct" is approximated by shared duty type +
  vocabulary + actor. The class-3 queue (964) is a loose triage queue
  ordered by shared-token count, not a finding of anything. An early
  looser class-1 rule produced 12 false positives and was tightened
  (primary summary values only, exactly one value per side, same actor,
  the shared record noun inside the retention phrase itself) before the
  numbers above were produced.
- **What it does NOT do:** it does not find legal conflicts and does not
  declare two laws legally incompatible. Absence of a finding is absence
  of a *detected* candidate, not proof of no conflict.

## 7 — Regulatory Volatility Forecasting

- **Purpose.** Rank requirements by how likely their regulatory ground is
  to move soon, as ordinal bands from observable inputs only — a work
  queue, not a forecast.
- **Classification:** (a) original research hypothesis — rule-based
  prototype only. Ordinal bands, never probabilities, never a
  deterministic prediction. The RVS priors are NOT used.
- **Inputs:** open items (`graph/schema.py` OPEN_ITEMS), dated triggers
  (open-item trigger dates + framework triggers CO-EFF-2027 /
  EU-ANNEX-III-2027 / N-02), days since last verification, phase-in
  proximity.
- **Outputs:** LOW / ELEVATED / HIGH band per requirement with the
  contributing factors, plus a `backtest()` against the package's own
  Pass 3 → Pass 6 version history.
- **Key numbers on real data (run 4 December 2026):** LOW 34, ELEVATED
  59, HIGH 8. HIGH = all 6 Colorado requirements (litigation +
  PI-motion trigger 2026-12-17 + phase-in 2027-01-01) + CA-AB1405-11549-82
  and CA-SB813-8898 (CA-U-11 trigger 2027-01-01 + phase-in). All 37 NIST
  requirements are ELEVATED (N-02 revision watch on every row).
  **Backtest: NOT VALIDATED** — 0 genuine legal-amendment events in the
  history window (23 November – 4 December 2026), so precision and
  recall against legal change are undefined. The 2 December CPPA
  verification event (28 rows Medium → High) was correctly not flagged
  as legally volatile: 8 of the CPPA rows scored LOW and 2 ELEVATED the
  day before, and the change was verification, not law.
- **Limitations:** a quiet amendment with no open item and no trigger
  scores LOW. Data needed to validate: a multi-year series of dated
  requirement texts (2–3 snapshots minimum), dozens of observed
  amendment / phase-in / litigation events per framework, and
  consultation outcomes.
- **What it does NOT do:** it does not predict regulatory change. The
  RVS formula (priors 0.30 / 0.40 / 0.20 / 0.30) is unmeasured arithmetic
  on guesses with zero observed base-rate events, and Exposure Momentum
  is a descriptive growth ratio, not a forecast.

## 8 — Compliance Control Survivability

- **Purpose.** Describe how embedded each ISO item is in the current
  mapping set — obligations supported, stability, evidence reuse,
  dependency concentration, change sensitivity, framework coverage —
  as descriptive bands.
- **Classification:** (a) original research hypothesis — the CSS formula
  is invented, uncalibrated, and unvalidated; reliability theory is an
  analogy (an item "surviving" a regulatory change is not a component
  with a failure-time distribution), not a method applied.
- **Inputs:** Partial mappings per item, open-item exposure, days to
  nearest trigger, distinct evidence artifacts per item, sole-Partial
  requirements, mean two-hop impact via `graph.engine.impact`.
- **Outputs:** ROBUST / MIXED / FRAGILE band per item (67 items with at
  least one Partial), a reusable-but-fragile conjunction check, and the
  nearest cases.
- **Key numbers on real data (run 4 December 2026):** ROBUST 30, MIXED
  30, FRAGILE 7. FRAGILE: 4.2, 6.2, 6.3, 7.1, A.4.4, A.4.5, A.6.1.3 —
  all single-Partial items. **The RVS factor is OMITTED** (declared in
  the docstring and the output): the CSS design's third factor is RVS,
  which has no base rates, so no survival probability is produced —
  bands describe current embeddedness only. Reusable-but-fragile (strict
  conjunction: high reuse + at least 2 sole-Partial + single-framework
  share above 0.8): **0 on this data** — reported as a finding, not a
  failure. Nearest cases (2 of 3 conditions): A.7.5 and A.8.2 — both
  high-reuse (12 and 11 Partial requirements), 2 sole-Partial
  requirements each, stability 0 (open-item exposure 0.75 / 0.64,
  nearest trigger 13 days — the CO PI-motion date).
- **Limitations:** bands describe the current mapping set only. No
  survival probability exists and none is implied.
- **What it does NOT do:** it does not claim an item "survives"
  regulatory change.

## 9 — Regulatory Source Integrity Engine

- **Purpose.** Check whether the sources the crosswalk rests on are
  still what they were when read: link liveness classification, snapshot
  chains, and recorded substitution events.
- **Classification:** (c) adaptation of reference-rot / robust-link
  practice (Klein et al. 2014) — the missing piece, storing a content
  hash + archived snapshot per source at verification time and
  re-checking drift, is exactly the Klein / Van de Sompel "robust link"
  construction adapted to legal sources. The Source Authority Score's
  1–6 source-type rank order is a local convention (original
  implementation of the known primary-vs-secondary hierarchy idea), not
  an established scale.
- **Inputs:** `monitoring/config.json` (34 configured sources), the
  mapping CSVs (2 further CSV-only sources), `monitoring/snapshots/`.
  Reuses `scripts/check_links.py` classification (`classify_status` /
  `classify_error`) imported, not duplicated. `live_check()` is a
  separate opt-in network function, never called by `run()`.
- **Outputs:** per-source status, snapshot-chain state, issue counts,
  substitution events, and an explicit UNKNOWN note for every source
  without a snapshot.
- **Key numbers on real data (run 4 December 2026):** 36 sources
  examined (34 configured + 2 CSV-only), **0 snapshot chains**. Issue
  counts: broken 0, redirected 0, changed 0, **missing official source
  8**, outdated version 0, conflicting record 0. The 8 = 7 `not_seeded`
  config entries (EU-U-05 Commission deliverables, CA-U-10 Labor
  Commissioner guidance, CO-U-04 rules text, CO-U-01 eDocket, ISO
  source, mirrors/secondary general note, closed triage items note) + 1
  CSV row resting on a secondary source (Orrick PDF, AB 1405). **Every
  source reports `snapshot_status: UNKNOWN`** — `monitoring/snapshots/`
  holds no snapshots yet (first scheduled run 18 February 2027); UNKNOWN
  is reported, never assumed intact. Two documented substitution events
  are recorded (never silent): AB 1405 §11549.83.5 on the Orrick PDF
  (leginfo 403) and the Colorado $20,000 figure on the Justia mirror
  (CO-U-03, direct codified read outstanding). `propose_substitution()`
  refuses (raises `ValueError`) any substitution without a documented
  reason. Liveness was not re-checked offline; the last live run
  (4 December 2026: 64 URLs, 0 DEAD, 35 BLOCKED) is quoted as history
  only.
- **Limitations:** with no snapshots, content drift cannot be detected
  at all. Until the first scheduled monitoring run produces snapshots,
  this engine can only report what is missing.
- **What it does NOT do:** it does not verify that a source's content is
  unchanged, and it does not certify a source as intact.

## 10 — Cross-Jurisdictional Coverage Optimizer

- **Purpose.** Find a small set of ISO items whose Partial mappings
  cover as many requirements as possible — a coverage question, not a
  compliance question.
- **Classification:** (d) established baseline — greedy set cover
  (Chvátal 1979), ln n approximation bound, stated in the docstring.
  The greedy marginal set cover is the 1979 Chvátal / Johnson algorithm,
  unchanged except for a first-appearance tie-break. What is original to
  this package is only the application: the universe is Partial-covered
  requirements, the sets are ISO items, and the framework weights are a
  stated prior, not a measurement.
- **Inputs:** the 88 Partial-covered requirements (universe), the 13
  no-Partial requirements (excluded, listed as gaps), Evidence Burden
  Index as a cost weight, two-hop blast radius as the criticality proxy
  (stated as a proxy, not a legal criticality judgment), per-framework
  80% floors. All requirements are treated as mandatory (stated
  assumption).
- **Outputs:** plain greedy picks, cost-aware greedy picks, naive
  frequency ranking benchmark, coverage at k=5 and k=8, per-framework
  floor attainment, trade-off curve.
- **Key numbers on real data (run 4 December 2026):** plain greedy **22**
  items to full 88-requirement cover, cost-aware greedy **26**, naive
  frequency ranking **48**. Coverage at k=5: greedy 47, naive 46; at
  k=8: greedy 62, naive 51. The plain-greedy first eight reproduce the
  Pass 5 order exactly: 9.1, A.7.5, A.5.4, 6.1.2, A.6.2.4, A.8.2, A.9.2,
  A.8.4. Floor attainment (80%, plain greedy): CO k=2, EU k=9, NIST
  k=12, CA k=15 (per-framework Partial-covered totals CA 28 / EU 18 /
  NIST 37 / CO 5). Cost-aware greedy reaches the same floors later
  (CA k=19, EU k=14, NIST k=16, CO k=6).
- **Limitations:** greedy is an ln n approximation, not minimal — the
  catalog documents 22 items versus 20 under an alternative tie-break,
  and no multi-objective optimisation is performed. EBI, blast radius,
  and artifact count are all proxies that can mislead in the same
  direction (a thin, widely-cited Partial looks cheap and valuable).
  Dependency closure over graph DEPENDS_ON edges is empty on real data
  (0 item-to-item edges exist); the mechanism is cycle-safe and
  exercised synthetically.
- **What it does NOT do:** "optimized coverage" means Partial coverage
  only and must never be read as legal compliance. The "optimizer"
  framing overstates it: greedy does not find the minimum cover.

## Claim–Evidence Consistency Heuristic (supporting)

- **Purpose.** A cheap, labelled heuristic check: do a mapping row's
  evidence words overlap with its requirement's key terms?
- **Classification:** heuristic, NOT a proof. The full claim-registry
  engine (claims as predicates over the CSVs) remains blocked — no
  machine-readable claim registry exists.
- **Inputs:** per Partial row, key terms from `Plain_Summary` + `Theme`;
  overlap versus `Evidence_Examples` tokens. Thresholds: consistent
  at or above 0.50, weak 0.20–0.50, inconsistent below 0.20. None rows
  are skipped (no artifacts by construction).
- **Outputs:** per-row label + overlap + shared/missing terms, counts
  by label, a flagged-for-human-review list.
- **Key numbers on real data (run 4 December 2026, 387 rows):**
  consistent **1**, weak **25**, inconsistent **300**, skipped **61**.
  Median overlap **0.073** (computed from the 326 scored rows).
- **Limitations:** that distribution is itself the finding — the
  heuristic as specified is dominated by long summaries (the denominator
  is every content word in a 100+ word summary) while evidence text
  names short artifacts ("risk register", "incident log"). The method
  needs recalibration (for example, restricting key terms to theme +
  distinctive nouns) before its flags are discriminating.
- **What it does NOT do:** 300 "inconsistent" flags must NOT be read as
  300 wrong mappings. They are a review queue, and the benchmark on the
  `unsupported-mapping` dataset shows the heuristic passes a row whose
  Gap contradicts its Partial strength (keyword overlap 0.5) — see
  [BENCHMARKS.md](BENCHMARKS.md) §5. That row is now flagged by the
  Gap/Strength Contradiction Detector below, not by this heuristic.

## Gap/Strength Contradiction Detector (supporting; Pass 7 Phase 1)

- **Purpose.** Close benchmark F-3: flag mapping rows whose prose
  contradicts their verdict — the check no Pass 6 algorithm performed.
- **Classification:** lexical consistency check, NOT a proof. It reads
  Gap, Rationale, Evidence_Examples, and Source references against
  Match_Strength with deterministic phrase rules; it cannot judge
  whether a Gap's boundary statement is fair, and paraphrase defeats
  it. Every finding is a flag for human review.
- **Inputs:** mapping-row dicts (the four mappings CSVs, or injected
  rows as in the benchmarks).
- **Outputs:** findings with row id (`Req_ID x Control_ID`), kind,
  fields involved, verdict, and a reason quoting the offending
  sentence. Rules: Partial with a total-denial sentence; None with a
  (non-negated) partial-help claim; Evidence_Examples against the
  verdict (no-evidence wording on Partial; unqualified artifact-naming
  on None); Gap/Rationale disagreement; overstated equivalence claims;
  source-read claims contradicted by the prose. Negation is
  clause-scoped: "neither performs nor partly performs" is a denial,
  while "does not prohibit a practice, but it partly helps" keeps its
  help claim.
- **Key numbers on real data (run 4 December 2026, 387 rows):** 6
  findings, all `none_strength_substantive_evidence` — None rows whose
  Evidence_Examples name concrete artifacts with no disclaimer that
  they fail to evidence the requirement. The two preserved questionable
  mappings (CA-SB53-22757-12 × A.2.2; NIST-MEASURE-2-12-13 × A.5.5)
  are not flagged.
- **Limitations:** lexical only (see Classification). The None-row
  Evidence_Examples convention — name what *would* evidence the
  control, with a disclaimer — is taken as legitimate; only
  unqualified artifact-naming is flagged.
- **What it does NOT do:** a finding never proves a mapping wrong,
  and it says nothing about whether a mapping is legally correct —
  the ISO/IEC 42001 standard text was never read for any row.

---

## A — Contradiction Intelligence Engine (Pass 7, Phase 2)

Builds on the Phase 1 detector above: the same lexical rules, plus
cross-row contradiction checks and explainable contradiction reports
with source references.

- **Purpose.** Turn the detector's flags into reviewable reports: each
  finding names the row, the fields involved, the rule that fired, and
  the source reference, so a human can judge it without re-reading the
  whole row.
- **Classification:** (c) adaptation — the Phase 1 lexical detector
  extended with `check_row_extended`, `detect_cross_row_contradictions`,
  and `contradiction_report`. Lexical consistency check, NOT a proof.
- **Inputs:** mapping-row dicts (the four mappings CSVs, or injected
  rows as in the benchmarks).
- **Outputs:** findings with row id, kind, fields involved, verdict,
  and a reason quoting the offending sentence; cross-row findings where
  two rows contradict each other; a per-report summary.
- **Key numbers (run 4 December 2026).** Benchmark
  (`benchmarks/datasets/bench_A_contradiction.json`):
  precision/recall/F1 1/1/1, against the Phase 1 baseline F1 of 1/2.
  On the real CSVs: 6 findings, all `none_strength_substantive_evidence`,
  all LOW severity. The first version fired 48 false positives on
  scoping language ("does not cover X" read as a total denial); the
  rules were tightened and the false-positive episode is recorded in
  the benchmark report.
- **Limitations:** lexical only (see Classification). Paraphrase
  defeats it; it cannot judge whether a Gap's boundary statement is
  fair.
- **What it does NOT do:** a finding never proves a mapping wrong, and
  it says nothing about whether a mapping is legally correct.

---

## B — Change Propagation Engine (Pass 7, Phase 2)

- **Purpose.** Given a changed node and a change kind, classify every
  reachable item by how the change may reach it — direct, indirect,
  potential, no-demonstrated-impact, or unknown — from graph structure
  and row provenance as written.
- **Classification:** (c) adaptation of an established algorithm —
  change-impact analysis (Bohner & Arnold) by BFS reachability, with a
  per-item five-class classifier over a load-bearing / administrative
  edge split.
- **Inputs:** the built graph (or injected graph), a node id, a change
  kind (`source` | `provision` | `effective_date` | `interpretation`).
- **Outputs:** per-item classifications with the propagation path, a
  counts-by-class summary, and the prediction marker carried on every
  classified item and on the report itself.
- **Key numbers (run 4 December 2026).** Benchmark
  (`benchmarks/datasets/bench_B_change_propagation.json`): 11/11
  exact. On the real graph, change CA-SB53-22757-12 / provision:
  88 direct, 854 indirect, 635 potential, 0 no-demonstrated-impact,
  6 unknown; 1,583 candidates scored.
- **Limitations:** two-BFS reachability over the graph as built. A
  class is a structural prediction, not a legal conclusion; missing
  edges (unrecorded dependencies) make "no-demonstrated-impact" silent
  rather than proven.
- **What it does NOT do:** it does NOT say a change has a legal effect,
  and "no-demonstrated-impact" does NOT prove an item is unaffected in
  law. Every output carries: "PREDICTION, NOT A LEGAL CONCLUSION".

---

## C — Cross-Jurisdictional Divergence Engine (Pass 7, Phase 2)

- **Purpose.** Classify how two requirements from different frameworks
  relate — aligned, partial overlap, material difference, additional
  obligation, incompatible, different objectives, insufficient evidence
  — from textual AND substantive signals, with a traceable explanation
  per pair. Beyond semantic similarity alone.
- **Classification:** (c) adaptation of established methods — Jaccard
  (1901) over Partial control sets, TF-IDF cosine retrieval, and
  lexical deontic-modality extraction, composed into an ordered-rule
  classifier over requirement pairs; NOT a novel algorithm.
- **Inputs:** requirement rows and mapping rows (the CSVs, or injected
  rows); optionally one framework pair (e.g. `CA-EU`).
- **Outputs:** one classified pair per cross-framework requirement pair
  (3,436 pairs over 101 requirements), with the ordered rule that
  fired and the signals behind it; per-framework-pair rollups.
- **Key numbers (run 4 December 2026).** Benchmark
  (`benchmarks/datasets/bench_C_divergence.json`): 7/7 exact; binary
  aligned F1 1/1 against a naive cosine-similarity baseline at F1 2/5.
  On the real data: ZERO strict-rule classes fire (no aligned,
  material-difference, additional-obligation, or incompatible pair
  under the strict rules) — a calibration finding, not a bug: the
  strict rules require evidence the data does not carry. Maximum real
  cross-framework TF-IDF cosine is 0.2683, and no Theme is shared
  across frameworks.
- **Limitations:** TF-IDF cosine is one input only, never the verdict;
  the strict rules are deliberately conservative, so most real pairs
  land in the residual classes. Similarity is a ranking signal for
  human review, never an equivalence verdict.
- **What it does NOT do:** it emits NO equivalence verdict, ever.
  Equivalence and divergence are human legal judgements.

---

## D — Evidence Integrity and Confidence Engine (Pass 7, Phase 2)

- **Purpose.** Score the quality of the evidence behind each mapping —
  how strong the recorded evidence is, not whether the mapping is
  legally correct.
- **Classification:** (b) original implementation of a known idea —
  ISO 19011 evidence-based approach + OECD composite-indicator practice
  (explicit weights, exposed components, sensitivity note); weighted-mean
  aggregation is an established baseline method, NOT a novel algorithm;
  Dempster-Shafer combination NOT implemented.
- **Inputs:** the built graph, mapping rows, requirement rows (the
  package data, or injected rows); optionally one Req_ID.
- **Outputs:** eight component scores per requirement (source authority,
  evidence completeness, traceability, recency, directness, coverage,
  freedom from contradiction, verification status) with the weighting
  published, plus an evidence-quality composite per requirement and for
  the package. Component scores are always published alongside the
  composite.
- **Key numbers (run 4 December 2026).** Benchmark
  (`benchmarks/datasets/bench_D_evidence_integrity.json`): flag
  precision/recall/F1 1.000. On the real data: package composite 0.676;
  93 of 101 requirements flagged (driven by verification_status = 0
  and evidence completeness = 0 — most rows have no reviewer and thin
  evidence text, which the composite reports honestly).
- **Limitations:** the composite is a weighted mean of stated
  components — a summary, not a measurement of correctness. Flag
  rates are dominated by the two zero components; changing the weights
  moves the composite, which is why the weights and components are
  published.
- **What it does NOT do:** it NEVER produces a single compliance
  percentage or compliance score. Evidence quality ≠ legal compliance,
  and no output says whether any mapping is correct or any duty is
  satisfied.

---

## E — Blind Spot Discovery (Pass 7, Phase 2)

- **Purpose.** Find what the crosswalk does NOT cover: unmapped
  requirements, evidence-less mappings, orphan controls, inadequate
  coverage, inconsistent jurisdictional treatment, unresolved
  dependencies, missing responsibilities.
- **Classification:** (b) original implementation of a known idea —
  coverage-gap set difference (established baseline) + inter-rater
  disagreement flagging (adaptation), applied to this four-framework
  crosswalk with a CONFIRMED / HYPOTHESIS separation.
- **Inputs:** mapping rows, requirement rows, the built graph (the
  package data, or injected rows).
- **Outputs:** findings in seven categories, each marked CONFIRMED
  (derivable from the data as loaded) or HYPOTHESIS (an inferred
  pattern that must not be presented as a confirmed gap), with the
  evidence for each.
- **Key numbers (run 4 December 2026).** Benchmark
  (`benchmarks/datasets/bench_E_blind_spot.json`): precision/recall/F1
  1.000. On the real data: 447 CONFIRMED + 10 HYPOTHESIS findings,
  including 2 controls with no supporting requirements (7.5.2, 9.3.3)
  and 122 unresolved dependencies.
- **Limitations:** CONFIRMED means "derivable from the data as loaded",
  not "true in law". HYPOTHESIS findings are a research queue, not
  gaps. Coverage is measured against the package's own scope, not
  against the law as a whole.
- **What it does NOT do:** no finding proves a mapping wrong or a duty
  unfulfilled in law.

---

## F — Adversarial Crosswalk Validation (Pass 7, Phase 2)

- **Purpose.** Attack the platform's own detectors with adversarial
  cases — poisoned rows, contradictory prose, misleading evidence,
  edge cases — and measure whether the detectors catch them.
- **Classification:** (c) adaptation of an established algorithm —
  mutation testing (DeMillo et al. 1978) for the generator half,
  adversarial benchmarking for the fixture half, applied to this
  crosswalk's detectors; NOT a novel algorithm.
- **Inputs:** fixture files (`benchmarks/datasets/bench_F_*.json`), or
  mutation-generated cases (`--generated`).
- **Outputs:** per-case verdicts (caught / missed) against the real
  detectors, a confusion summary (precision/recall/F1), and per-type
  results. The fixtures are independent test cases: the system never
  validates its own conclusions.
- **Key numbers (run 4 December 2026).** Benchmark: 18/18 fixtures
  match expectations; precision/recall/F1 1.000. Three known misses
  by design: keyword similarity, jurisdictional attribution, and
  ambiguous terminology — the detectors genuinely cannot catch these,
  and the misses are recorded, not tuned away.
- **Limitations:** the fixtures test the detectors as built, not the
  law. A "caught" verdict means the detector flagged the case, not
  that the underlying mapping is wrong.
- **What it does NOT do:** it does not certify the detectors, and it
  does not validate the platform's conclusions — it tests them
  adversarially, from independent cases.

---

## Designed but not fully implemented (reconciliation)

`REGULATORY_INTELLIGENCE.md` §"Designed, not implemented" specified
nine concepts with their formulas and the exact missing inputs. Pass 6
disposition per concept:

| Designed concept | Disposition in Pass 6 | What is still unimplemented, and the blocking reason |
|---|---|---|
| Compliance Friction (CFS) | **Folded into Algorithm 10** as the effort term of the cost model. CFS(req) = ln(1+n_partial) + n_none + n_open_items + n_future_phase_dates is now computable because the blocker (`n_open_items` per requirement) is resolved by the Pass 6 graph's OPEN_ITEMS attribution table. | CFS is not computed as a standalone score; the per-requirement open-item term is still hand-derived via the graph's OPEN_ITEMS, not stored per requirement in the CSVs. |
| Claim-Evidence Consistency Engine | **Honest subset implemented** as the claim-evidence heuristic above (keyword overlap; consistent / weak / inconsistent per row). | The full engine (claim registry + predicate evaluation) is still blocked: no machine-readable claim registry exists, and mapping-correctness claims remain blocked by the ISO/IEC 42001 standard text never having been read. |
| Dependency Graph | **Covered by Algorithm 1**, not duplicated. Algorithms 8 and 10 consume the graph's traversal (`graph.engine.impact`) rather than rebuilding dependency analysis. | The source half is still blocked on the canonical source registry: `Source_URL` values must be normalised to source identities (several URLs point at the same document) and that mapping exists only as prose in `sources.md`. |
| Requirement Volatility (RVS) | **Rule-based prototype only**, in Algorithm 7 (ordinal bands from observable inputs). The RVS priors are NOT used. | The RVS formula itself is not implemented: its priors are unmeasured, there is no version history to validate against, and the backtest is NOT VALIDATED (0 genuine amendment events). |
| Control Survivability (CSS) | **Honest subset in Algorithm 8**: descriptive ROBUST / MIXED / FRAGILE bands from observable factors only. | The CSS formula itself is NOT computed — its RVS factor is omitted (see Algorithm 7), and no survival probability is emitted. |
| Obligation Collision Detector | **Implemented in Algorithm 6** as a rule-based candidate screen with four honesty classes (0 confirmed textual conflicts on real data). | It does NOT declare two laws legally incompatible; classes 2–3 are review queues. A conduct taxonomy and a conflict rule still do not exist. |
| Blast-Radius (source-level) | **Requirement/item half in Algorithm 4** with a stated node-counting convention (CONFIRMED = hop 1, POSSIBLE = hop ≥ 2). | The source-level half is still blocked on the canonical source registry (same blocker as the Dependency Graph source half). The audit's worked examples (NIST PDF → 229 nodes; EUR-Lex text → 135 nodes) used no consistent counting rule and are design figures only. |
| Divergence Index (RDI_strength) | **RDI_presence implemented in Algorithm 2** (1 − RCI); TF-IDF cosine layer implemented. | **RDI_strength is NOT COMPUTED** — blocked: no defined per-(item, framework) strength aggregation exists. No metric was defined for it in the benchmarks, and none is claimed. |
| Legal Uncertainty Gradient (LUG) | **Ordinal propagation in Algorithm 5** (VERIFIED / PARTIAL / UNKNOWN labels only, weakest-link with a stated raise exception). | The per-row uncertainty-bucket assignment designed in the intelligence document is NOT implemented — no per-row uncertainty-cause field exists in the CSVs. The per-row LUG buckets (129 Medium rows in the audit record) remain a manual judgment, not a computed field. |

## Running an algorithm

```bash
python3 -m algorithms.cli --list        # all 17 ids with classifications
python3 -m algorithms.cli 1 --json /tmp/alg1.json
python3 -m algorithms.cli 2 --pair CA-EU
python3 -m algorithms.cli 3 --requirement CA-SB53-22757-12
python3 -m algorithms.cli 4 --node CA-SB53-22757-12 --change-kind provision
python3 -m algorithms.cli 5 --requirement EU-AIA-ART17
python3 -m algorithms.cli 6
python3 -m algorithms.cli 7
python3 -m algorithms.cli 8
python3 -m algorithms.cli 9
python3 -m algorithms.cli 10
python3 -m algorithms.cli claim-evidence
python3 -m algorithms.cli A
python3 -m algorithms.cli B --node CA-SB53-22757-12 --change-kind provision
python3 -m algorithms.cli C --pair CA-EU
python3 -m algorithms.cli D --requirement CA-SB53-22757-12
python3 -m algorithms.cli E
python3 -m algorithms.cli F
```

Exit code 0 on success, 1 on a bad node / change kind, 2 on an unknown
algorithm id. Each module also runs standalone
(`python3 -m algorithms.<module>`, exit 0, valid JSON on stdout).
Tests: `tests/test_algorithms_a.py` (47 tests, algorithms 1–5),
`tests/test_algorithms_b.py` (39 tests, algorithms 6–10 + claim-evidence),
`tests/test_algorithms_c.py` (31 tests, algorithms A–C),
`tests/test_algorithms_def.py` (36 tests, algorithms D–F), and
`tests/test_contradiction.py` (30 tests, the Phase 1 detector).
