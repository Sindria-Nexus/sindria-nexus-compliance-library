# Research Methodology — how the literature comparison was done

> **NOT YET ATTORNEY-REVIEWED.** This is a public crosswalk, not legal advice.
> **Framework verification dates vary. See each framework directory and source manifest for the applicable verification date.** **Next check:** 18 February 2027.

Date: 4 December 2026. This document records how the literature
comparison behind the Part 3 algorithms was done, the classification
scheme it produced, the claims the project must not make, and the two
cases where no directly comparable literature was found. The working
notes are kept outside the package (internal working file, not
included in this repository); this document is the package's standing
record of what was done and what it concluded.

## 1. How the comparison was done

1. **Source material.** The comparison started from the package itself:
   `REGULATORY_INTELLIGENCE.md` (the 10 implemented algorithms + 9
   designed concepts) and `INDEPENDENT_AUDIT_REPORT.md` §8/§9. The
   dataset under comparison was 101 requirements and 367 mappings across
   4 frameworks, with no version history before November 2026 and no
   evidence-artifact corpus beyond the `Evidence_Examples` text column.
   (The package has since moved to 387 mappings; the literature
   conclusions are unaffected — they concern the methods, not the row
   count.)
2. **Literature search.** For each algorithm, established methods were
   located by web search on 4 December 2026. Every URL cited in the
   working notes was returned by that search; **no citation was
   invented**. The notes carry 38 URL citations (33 distinct URLs; five
   sources are cited in more than one section).
3. **Classification.** Each algorithm was classified against the scheme
   in §2, with the reasoning and the cited literature recorded per
   algorithm in the working notes (§Task 1, items 1–10) and summarised in
   §3 below.
4. **Research directions.** Six Part 4 directions (A–F) were assessed
   separately for feasibility on this dataset, with the literature, the
   blocking data gap, and a proposed method or prototype each
   (working notes §Task 2; summarised in §5 below).
5. **Claims audit.** The comparison closed with an explicit list of
   claims the project must not make (§4 below). That list is normative
   for every document in this package, including this one.

## 2. The classification scheme

Every algorithm is classified on one of four rungs. The rungs are about
the *method*, not the dataset — applying a textbook method to a new
dataset is the dataset's contribution, not the method's.

- **(a) Original research hypothesis.** The idea is stated as a
  hypothesis with its formula and assumptions, but the method it would
  need does not exist in applicable form for this dataset, or its
  inputs are unmeasured guesses. A hypothesis awaiting data, not a
  result.
- **(b) Original implementation of a known idea.** The underlying idea
  is established, but the arithmetic or procedure expressing it was
  invented for this package. It is not a validated measure of the thing
  it names.
- **(c) Adaptation of an established algorithm.** An established method
  is ported to this dataset, with a stated restriction or modification
  (for example, two hops instead of full transitive closure).
- **(d) Established method used as a baseline.** A textbook method is
  applied essentially unchanged. The dataset is the contribution, not
  the method.

## 3. Per-algorithm literature and classification

| # | Algorithm | Established methods consulted | Classification |
|---|---|---|---|
| 1 | Obligation Dependency Engine | Change impact analysis (Bohner & Arnold); blast radius as transitive closure over a dependency graph; graph centrality — degree, betweenness, articulation points | (c) adaptation — the two-hop requirement→item→requirement traversal is dependency impact analysis applied to a regulatory bipartite graph, deliberately restricted to two hops instead of full transitive closure |
| 2 | Regulatory Divergence Intelligence | Jaccard similarity coefficient (Jaccard 1901); Jaccard vs Overlap coefficient in graph similarity | (d) baseline for RCI (textbook Jaccard over ISO-item sets; RDI_presence = 1 − RCI is the Jaccard distance, equally established); (a) hypothesis for RDI_strength, which has no determinate value until a per-(item, framework) strength aggregation is defined |
| 3 | Evidence Sufficiency Intelligence | ISO 19011 evidence-based approach: sufficiency + appropriateness; Dempster–Shafer theory of evidence; combination and propagation of uncertainty with belief functions (Dubois & Prade, IJCAI 1985) | (b) original implementation of a known idea — EBI (mapping count + character volume) is a volume heuristic invented for this package, not a sufficiency measure; neither EBI nor SAS implements Dempster–Shafer, which is the established method a real sufficiency engine would build on |
| 4 | Regulatory Change Blast Radius | Same literature as #1 (change impact analysis; blast radius as reachable set) | (c) adaptation — software-engineering change-impact analysis ported to the requirement–control graph. The honest record that the audit's node counts could not be reproduced under any consistent counting rule is itself the finding: a blast-radius number is meaningless without a declared node-counting convention |
| 5 | Regulatory Uncertainty Propagation | Dempster–Shafer theory; Bayesian forecasting with prior elicitation; Bayesian methods for forecasting under sparse data | (a) original research hypothesis — LUG bucket assignment is a manual judgment per row with no per-row field in the data; RVS priors are stated guesses with no observed base rates and no time series of requirement texts. Dempster–Shafer and Bayesian updating are the established methods such a propagator would adapt, but no propagation is implemented and no base rate exists to calibrate one |
| 6 | Obligation Collision Detection | Deontic logic for conflicting legal obligations (Wright); normative conflict detection | (a) original research hypothesis — deontic conflict detection is an established research area, but it presupposes formalised norms (obligation / permission / prohibition over a defined conduct). This dataset records requirement text, not a conduct taxonomy or a conflict rule, so a detector cannot be built by adapting the literature — the formalisation step itself is the unsolved work |
| 7 | Regulatory Volatility Forecasting | Bayesian forecasting / prior elicitation; Bayesian forecasting under sparse data | (a) original research hypothesis for RVS; (d) baseline arithmetic for Exposure Momentum (a count ratio — descriptive arithmetic, not a forecast). **No directly comparable literature on forecasting regulatory volatility was found** — see §6 |
| 8 | Compliance Control Survivability | Reliability / survival analysis (survival function, hazard rate, series/parallel/k-out-of-n models); system reliability estimation | (a) original research hypothesis — **no directly comparable literature for "control survivability" in compliance was found**; reliability theory is an analogy, not a method applied. CSS's third factor is RVS, which is itself blocked, and its first two factors are counts. The formula is invented, uncalibrated, and unvalidated — see §6 |
| 9 | Regulatory Source Integrity Engine | Reference rot: link rot + content drift (Klein et al. 2014); content drift and Memento-based verification | (c) adaptation for the integrity layer; (b) for SAS — link-liveness checking is standard reference-rot monitoring; the missing piece (content hash + archived snapshot per source, re-checked for drift) is exactly the Klein / Van de Sompel "robust link" construction adapted to legal sources. SAS's 1–6 source-type rank order is a local convention, not an established scale |
| 10 | Cross-Jurisdictional Coverage Optimizer | Greedy set cover, approximation bounds (Johnson 1974; Lovász 1975; Chvátal 1979); greedy set cover lecture notes (MIT); covering multiple submodular constraints (Chekuri et al.); lexicographic multi-objective approach | (d) baseline for the core algorithm; (b) for the application — the greedy marginal set cover is the 1979 Chvátal / Johnson algorithm, unchanged except for a first-appearance tie-break. What is original is only the application: the universe is Partial-covered requirements, the sets are ISO items, and the framework weights are a stated prior, not a measurement |

**Novelty honesty — summary.** Genuinely original: none of the 10
algorithms is a novel algorithm. (d) established baseline: 2 (#2, #10).
(c) adaptation: 4 (#1, #4, #9, and #5's target method — unimplemented, so
#5 itself is (a)). (b) original implementation of a known idea: 2 (#3,
and the application half of #10). (a) original research hypothesis: 4,
counting the unimplemented core of #5 (#5, #6, #7, #8). What is
defensible as original work: applying these methods to this particular
four-framework crosswalk, the verified counts they are computed from, and
the audit trail showing where the audit's own hand-computed examples were
wrong. That is a real contribution. It is not a novel algorithm, and it
should never be described as one.

## 4. Claims the project must NOT make

The following list is normative. No document, interface view, algorithm
output, or public statement in this package may make any of these claims.
(The list is reproduced from the working notes; the numbering is the
notes' numbering.)

1. Do not claim the greedy set cover is novel — it is Chvátal (1979);
   the ln n approximation bound is 45+ years old and essentially
   optimal.
2. Do not claim Jaccard / the Convergence Index is novel — Jaccard
   (1901).
3. Do not claim semantic similarity equals legal equivalence — TF-IDF
   cosine and embedding similarity measure shared vocabulary;
   equivalence is a human legal judgment. Never emit an automatic
   equivalence verdict.
4. Do not claim volatility forecasts are predictions — RVS priors are
   invented (0.30/0.40/0.20/0.30) with zero observed base-rate events;
   Exposure Momentum is a descriptive growth ratio, not a forecast.
5. Do not claim EBI measures evidence sufficiency — it measures mapping
   count plus character volume; ISO 19011 sufficiency is auditor
   judgment over sampled, corroborated evidence.
6. Do not claim a blast-radius number without stating the
   node-counting convention — the audit's own 62/34 figures were
   unreproducible for exactly this reason.
7. Do not claim a control "survives" regulatory change — CSS is an
   uncalibrated invented formula whose third factor (RVS) is itself
   blocked.
8. Do not claim collision detection finds legal conflicts — without a
   conduct taxonomy and a conflict rule, any output would be a
   text-similarity heuristic mislabelled as a legal finding.
9. Do not claim the Early-Warning list is a risk ranking — it is a
   lexicographic work queue ("look at this first"), not a
   probability-ordered risk list.
10. Do not claim source authority equals mapping correctness — a rank-1
    source (official text directly read) can still carry a wrong
    mapping; the catalog and README already state this, and it must stay
    stated.
11. Do not present any Part 4 direction as implemented or validated —
    A is forward-capture only, B's equivalence layer is human-only, F is
    blocked on a diachronic corpus that does not exist.

## 5. Part 4 research directions (A–F) — feasibility on this dataset

| Direction | Literature | Feasibility on this dataset | Proposed method | Classification |
|---|---|---|---|---|
| A. Temporal Regulatory Knowledge Modeling | Temporal knowledge graphs (Cai et al. survey); bi-temporal versioning, valid vs transaction time (Bi-VAKs, RDF-star/SPARQL-star) | LOW for history, FEASIBLE for forward capture — no version history before Nov 2026: no prior text, no prior mapping set, no dated amendment events | Per-release snapshot table: (Req_ID, requirement text hash, Effective_Date, Snapshot_Date, mapping-set hash) with valid-time interval + transaction-time stamp; diff consecutive snapshots to produce the first genuine change events. Only after 2–3 dated snapshots does interpolation become meaningful; extrapolation remains out of scope until a multi-year series exists | (c) adaptation |
| B. Semantic Regulatory Equivalence | TF-IDF cosine for EU directive transposition (Nanda 2019 thesis, macro F-score 0.88/0.78/0.70); document-level embeddings for similar-case retrieval (AILA 2020); sentence-transformer encoders with cosine similarity | COMPUTABLE as similarity, NOT as equivalence — requirement texts exist, so TF-IDF cosine and embedding similarity can be computed today over 101 texts; but no ground-truth equivalence judgments exist, and the crosswalk's own mappings are Partial/None judgments, not equivalence labels | Two-layer design, never one score: (1) a similarity layer (TF-IDF cosine + sentence-embedding cosine, two numbers with shared terms listed) used only to rank candidate pairs for review; (2) an equivalence layer — a human-reviewed judgment per pair (EQUIVALENT / OVERLAPPING / DISTINCT, with reviewer, date, and textual basis). The system must never output an automatic equivalence verdict. Linguistic similarity is NOT legal equivalence | (c) adaptation for the similarity layer; (a) hypothesis for the equivalence-judgment schema |
| C. Regulatory Early-Warning Networks | Regulatory horizon scanning ("not prediction — structured monitoring and interpretation"); lexicographic ordering as the multi-criteria method behind the current REWS sort | PARTIAL — the Early-Warning list (REWS) already exists as a lexicographic sort over 15 hand-encoded watch items: a work queue, not a network. A network needs external feeds the package does not hold (docket polling, legislative trackers, regulator consultation feeds) | Keep REWS as the queue; add a source-monitoring register (feed, poll cadence, last-polled date per watch item); add watch-item → requirement edges so one feed event fans out automatically. No probabilistic "warning score" — the queue stays lexicographic and auditable | (b) original implementation of the known horizon-scanning idea (REWS as built); (c) adaptation for the feed register |
| D. Evidence Reuse Efficiency | Common controls frameworks ("design, operate and evidence a control once, and it counts toward SOC 2, ISO 27001, PCI DSS and NIST CSF at the same time"); documented failure mode: over-aggregation | COMPUTABLE on mappings, NOT on artifacts — there is no evidence-artifact corpus, only `Evidence_Examples` prose per mapping, so reuse can be measured as mapping reuse but true evidence reuse cannot be measured until artifacts are collected as files with IDs | Reuse ratio per control: (distinct requirements Partially covered) / (distinct evidence artifacts cited). Until artifacts exist, report the mapping-only numerator and label it as such — do not call it evidence reuse. When artifacts are collected, give each an ID, link mappings to artifact IDs, and flag any artifact cited for requirements whose Partial strengths rest on different control types | (c) adaptation |
| E. Regulatory Dependency Risk | Same centrality literature as algorithm 1 (degree, betweenness, articulation points; removing high-betweenness nodes first shrinks the largest connected component fastest) | HIGH — computable today. The bipartite requirement–control graph already exists in the CSVs; degree is already implemented as Dependency Concentration; betweenness on the one-mode projections and articulation-point detection are standard, implementable in stdlib Python at this scale (101 + 69 nodes) | Compute betweenness on both projections (top 5 brokers); compute articulation points; report a "sole-Partial" list (requirements whose only Partial is one item — the true single points of failure, which degree ranking hides). All three are counts over the graph; none is a risk probability | (c) adaptation |
| F. Regulatory Interpretation Drift | Diachronic word embeddings on 200,000+ German court decisions (Braun 2022); AETAS on the Old Bailey Corpus (1674–1913), skip-gram embeddings aligned via orthogonal Procrustes, with split-half baselines and seed-sensitivity checks | NOT FEASIBLE — blocked on data, not method. Drift detection needs a diachronic corpus: dated texts of the same provisions, or dated interpretations over time. This package holds one snapshot (Nov–Dec 2026), no prior text versions, no case-law corpus, no guidance corpus. There is nothing to compare against anything | Do not attempt drift measurement now. Start the corpus: (1) archive the full text of each source document at each verification (hash + date — see algorithm 9); (2) collect dated interpretive texts per framework as they appear; (3) only once 2+ dated versions of the same provision exist, run a minimal drift check (TF-IDF cosine between versions + a human note on what changed in substance). Embedding-based drift requires a corpus orders of magnitude larger than 101 short texts and should not be attempted on this dataset | (a) hypothesis — a research direction whose data-collection preconditions are unmet |

Direction E is the only one computable in full today, and its core
(betweenness, articulation points, sole-Partial list) is what Algorithm 1
implements. Directions A and F are data-collection programmes first and
methods second; B's equivalence layer is human-only by design; C's
network needs feeds the package does not hold; D needs an artifact corpus
that does not exist.

## 6. The two "no directly comparable literature found" records

These are recorded explicitly so that no later reader mistakes the
absence for an oversight.

### #7 — Regulatory Volatility Forecasting

No directly comparable literature on forecasting regulatory volatility
was found. The closest established methods are the Bayesian ones cited
for algorithm 5 (prior elicitation, arXiv:2307.07098; Bayesian methods
for forecasting under sparse data), which require base rates this package
does not hold. The implemented algorithm is therefore a rule-based
prototype over observable inputs (open items, dated triggers, days since
last verification, phase-in proximity), with ordinal bands only and a
backtest that is NOT VALIDATED (0 genuine amendment events in the
history window). Until a multi-year series of dated requirement texts
and dozens of observed amendment / phase-in / litigation events exist,
there is nothing to validate a volatility forecast against, and none is
claimed.

### #8 — Compliance Control Survivability

No directly comparable literature for "control survivability" in
compliance was found. Reliability / survival analysis was consulted
(survival function R(t) = P(T > t); hazard rate; series/parallel/
k-out-of-n system models; system reliability estimation via reliability
block diagrams and fault trees), but it is an analogy, not a method
applied: a control "surviving" a regulatory change is not a component
with a failure-time distribution. The CSS formula is invented,
uncalibrated, and unvalidated, and its third factor (RVS) is itself
blocked — which is why Algorithm 8 implements only the observable-factor
subset (descriptive ROBUST / MIXED / FRAGILE bands, RVS factor omitted
and declared) and emits no survival probability.

## 7. Limits of this comparison

- The search was a web search on one day (4 December 2026), not a
  systematic literature review. Absence of a found source is not proof
  that no source exists — except where §6 records the search as the
  basis for a design decision, in which case the record is what was
  found on that date, stated as such.
- The comparison covers the methods, not the legal content: whether a
  mapping is legally correct is a separate question, answered (where it
  is answered at all) by the source-verification record in each
  framework directory and by expert review — not by this comparison.
- The ISO/IEC 42001 standard text was NOT reviewed for any row in this
  package. That limitation bounds every algorithm that reads the ISO
  side of a mapping, and it is stated in [DATA_PROVENANCE.md](DATA_PROVENANCE.md)
  and in the README.
