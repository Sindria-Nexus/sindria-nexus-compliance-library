# PQC Analytical Capability Specifications (Pass 7.1, Workstream A)

> **NOT YET ATTORNEY-REVIEWED.** This is a public crosswalk, not legal advice.
> Reference date: 2026-12-04.
> Classification standard: the Pass 7 algorithm research report
> (`PASS7_ALGORITHM_RESEARCH_REPORT.md`) — do not claim an algorithm
> is original merely because its implementation is new. The four
> honest classes used here are: **established baseline** (a known
> technique applied as-is), **adaptation** (established techniques
> combined or adapted to this package's data model), **original
> implementation** (a component set / weighting / rule set built for
> this crosswalk on top of established ideas — not a novel
> algorithm), and **prototype blocked on missing data** (specified
> but not implemented, because the input data does not exist yet in
> this package).

## Summary

| Cap. | Name | Status in this pass | Classification |
|---|---|---|---|
| A | Cryptographic Dependency Intelligence | **Prototyped** (`pqc/algorithms/pqc_a_dependency.py`) | Adaptation |
| B | Quantum Exposure Prioritization | **Prototyped** (`pqc/algorithms/pqc_b_exposure.py`) | Adaptation |
| C | Migration Impact Propagation | Specified only — blocked: no PQC crosswalk rows yet (Workstream X) | Adaptation (of Pass 7 algorithm B) |
| D | Cryptographic Agility Assessment | Specified only — blocked: no asset schema / maturity model yet (Workstreams I, M) | Original implementation (design) |
| E | PQC Evidence Integrity | Specified only — blocked: no PQC evidence catalogue yet (Workstream X) | Original implementation (design) |
| F | Cross-Jurisdictional PQC Divergence | Specified only — blocked: no regulatory-source catalogue yet (Workstream R) + no crosswalk rows (X) | Adaptation (of Pass 7 algorithm C) |
| G | Algorithm Lifecycle Intelligence | **Prototyped** (`pqc/algorithms/pqc_g_lifecycle.py`) | Adaptation |
| H | PQC Supplier Readiness | Specified only — blocked: no supplier data exists anywhere in this package | Original implementation (design) |

The three prototypes run on data that exists today: the PQC graph
fragment (`pqc/graph/pqc_nodes.json` / `pqc_edges.json`, 24 nodes /
45 edges, every fact verified live 2026-12-04) and synthetic
benchmark datasets (`pqc/benchmarks/datasets/`, all labelled
SYNTHETIC). Nothing in this document claims real-world accuracy
from synthetic data.

---

## A. Cryptographic Dependency Intelligence

**Problem.** Before an organisation can migrate, it must know what
cryptography it depends on and where. The NSA's 2 December 2026
advisory ("Immediate Actions to Push Toward Post-Quantum",
PP-26-4956) and NIST IR 8547 (final, 27 October 2026) both put a
cryptographic inventory first; without one, every migration plan is
a guess about its own scope. The question is concrete: which assets
use quantum-vulnerable algorithms, through which dependency chains,
and what replaces each one?

**Differentiation.** Pass 6 algorithm 1 (dependency analysis) and
Pass 7 algorithm B (change propagation) answer dependency questions
over the regulatory graph (requirements ↔ ISO items). Neither knows
anything about cryptography: there was no algorithm inventory, no
replacement relation, and no notion of "this asset uses RSA". This
capability is the same dependency-graph idea applied to a different
graph — assets → algorithms → standards — with the fragment's
REPLACES / STANDARDIZES / DEPRECATES edges as the relation set.

**Inputs.** An asset inventory: a list of assets, each with an id,
name, owner, and a `crypto` list of `{algorithm_id, use, protocol}`.
`algorithm_id` must be a fragment algorithm id; an unknown id raises
`DependencyError` (a mistyped algorithm hiding in an inventory is
exactly the failure this capability exists to catch). The fragment
itself (nodes + edges) is the second input. An asset with no `crypto`
entries is `unassessed`, never `clean`.

**Methodology.** Deterministic traversal, no scoring:
1. For each asset, resolve each crypto use against the fragment.
   The algorithm node supplies status (`final` / `draft` /
   `selected` / `quantum-vulnerable`), `quantum_resistant`,
   standard, and IR 8547 deprecation/disallowance dates.
2. Verdict per asset: `vulnerable` (any quantum-vulnerable use),
   `draft-only` (only draft/selected PQC), `clean` (only final PQC),
   `unassessed` (no crypto recorded).
3. Blast radius per algorithm: the asset ids that name it.
4. Migration path per classical algorithm: the REPLACES targets,
   split into `final` (standard final: FIPS 203/204/205) and
   `pending` (draft/selected: FIPS 206, HQC). A classical algorithm
   with no REPLACES edge is reported with an empty path — a gap in
   the fragment, not a claim that no replacement exists.

**Outputs.** `run()` returns per-asset assessments (each use with
status, vulnerability, standard, replacements, dates), the four
verdict sets, per-algorithm blast radii, and migration paths for
every classical algorithm in the fragment. Every claim carries the
fragment node/edge it rests on via the algorithm ids.

**Confidence handling.** There is no confidence score: the output is
the dependency structure itself. Uncertainty is expressed as
`unassessed` (no data) and empty migration paths (no replacement on
file), never as a number. The fragment's own provenance (source + ref
per node/edge) is the confidence trail.

**Test datasets.** `bench_pqc_a.json`: 7 synthetic assets covering
every verdict, including a hybrid asset (HQC + RSA) and an
unassessed asset. Ground truth hand-derived; measured in
`tests/test_pqc_algorithms.py` (verdict-set, blast-radius, and
migration-path checks).

**Baseline comparison.** The simpler baseline is "grep the inventory
for RSA/ECDSA" — a keyword list with no replacement knowledge and no
verdict structure. It finds the same vulnerable assets on this
dataset (it cannot miss a named algorithm), but it cannot answer
"what replaces it, and is that replacement final or still a draft?"
or "which assets depend on this algorithm?" — those are the
capability's whole point. The benchmark therefore measures structure
(verdicts, radii, paths), not just detection.

**Limitations.** The prototype sees only what the inventory records:
undocumented crypto (hard-coded keys, vendored libraries, HSM
firmware) is invisible, and `unassessed` is not `clean`. The
fragment covers 14 algorithms; a real inventory will name more
(AES, SHA-2/3, and vendor-specific schemes are deliberately out of
this fragment's scope — see GRAPH_INTEGRATION.md). Migration paths
are algorithm-level, not deployment-level: replacing RSA with ML-KEM
in a protocol is a separate engineering question (hybrid vs pure,
key sizes, certificate chains) this capability does not answer.

**Classification: adaptation.** Dependency-graph traversal and
blast-radius analysis are established (Pass 6 algorithm 1, Pass 7
algorithm B); adapted here to a cryptographic inventory over the
PQC fragment. Not original.

---

## B. Quantum Exposure Prioritization

**Problem.** Not every use of quantum-vulnerable cryptography is
equally urgent. Data that must stay secret for 25 years and takes 5
years to re-migrate is exposed to "harvest now, decrypt later"
collection today; data that expires next year is not. Migration
budgets are finite, so the inventory needs a ranking — and the
ranking must say what it is conditional on, because nobody knows
when a cryptographically-relevant quantum computer will exist.

**Differentiation.** Capability A answers "what depends on vulnerable
crypto". It does not rank: a 25-year secret and a 2-year secret
both come out `vulnerable`. This capability adds the time dimension
(Mosca's inequality) and data sensitivity, and returns a ranked
list with a published, auditable score.

**Inputs.** The same asset inventory as A, plus per asset:
`data_lifetime_years` (X: how long the data must remain secret),
`migration_years` (Y: how long migration takes), `sensitivity`
(1–5). Plus a scenario parameter Z (quantum horizon in years;
default 10). Vulnerability is read from the fragment, not asserted
by the caller: an asset is exposed only if it uses a
quantum-vulnerable algorithm.

**Methodology.** Mosca's inequality (Mosca, 2018): X + Y > Z.
`margin = Z - (X + Y)` is the years of slack; negative means
exposed. The score is a published weighted composite:

```
urgency = 1.0                     if margin <= 0
        = max(0, 1 - margin/10)   otherwise   (10-year glide to zero)
score   = round(0.6 * sensitivity/5 + 0.4 * urgency, 3)
```

Priority bands: `CRITICAL` (margin < 0 and sensitivity ≥ 4),
`HIGH` (margin < 0), `MEDIUM` (0 ≤ margin ≤ 5), `LOW` (margin > 5).
Assets using only quantum-resistant algorithms are `NOT EXPOSED`
with no score — a score on a non-exposed asset would be a number in
search of a meaning. Assets with no crypto recorded are
`UNASSESSED`. The result always carries the scenario (Z and the
weights) it was computed under.

**Outputs.** `run()` returns the ranking (sorted by band, then
score, then asset id — deterministic), per-band asset sets, and the
scenario record. Scores are comparable only within one scenario.

**Confidence handling.** The honest statement is in the output:
Z is a scenario parameter, not a prediction. The ranking is
conditional ("under Z=10, these assets are exposed"), and the
specification requires re-running under other Z values before
quoting a ranking. The weights (0.6/0.4) are the builder's
judgement, published and therefore contestable — the same stance as
Pass 7 algorithm D's evidence composite. Sensitivity is caller
supplied; a wrong sensitivity propagates linearly into the score,
and the band (which depends on margin first) is robust to it.

**Test datasets.** `bench_pqc_b.json`: the same 7 assets as A, with
X/Y/sensitivity chosen to exercise every band under Z=10 and Z=20.
Ground truth hand-derived, including the naive baseline's
precision/recall/F1 (2/4, 2/2, 2/3 at Z=10) against the Mosca ground
truth. Measured in `tests/test_pqc_algorithms.py`.

**Baseline comparison.** The naive baseline — flag every asset using
a vulnerable algorithm — has recall 1.0 and precision 2/4 on this
dataset: it over-flags short-lived data (SYN-A3, 2-year lifetime;
SYN-A7 under Z=20) and cannot distinguish a CRITICAL 25-year secret
from a LOW 2-year one. The prototype's precision/recall/F1 are 1/1/1
against the Mosca ground truth at both Z values, by construction:
the ground truth IS Mosca's rule, so the measurement validates the
implementation, not the rule. The rule itself is established
literature, not something this benchmark could validate.

**Limitations.** The ranking inherits every weakness of its inputs:
X and Y are estimates (migration time especially is routinely
underestimated), sensitivity is a judgement, and Z is unknown — the
output is only as good as the scenario. The score is a
prioritisation aid, not a risk quantification: it must never be
quoted as a probability of compromise or a compliance percentage.
**Reconciliation (resolved in the Pass 7.1 assembly).** The
package's risk engine is the Workstream M six-score risk model
(`pqc/risk_models/RISK_MODEL.md`: scores A–F, F = 0.40·A + 0.40·B +
0.20·E, always reported together with A–E). This capability B
prototype is a *component* of that model, not a rival score: it
supplies the Mosca X+Y>Z exposure logic and the sensitivity-weighted
urgency that feed M's score B (data confidentiality urgency) and the
harvest window. The two must never be quoted as agreeing or as
alternative package scores — capability B is the exposure-ranking
prototype that M's model builds on, and M's six-score output is the
only risk score the package presents. Neither score is compliance,
certification, or proof of security.

**Classification: adaptation.** Mosca's X+Y>Z is established, and
weighted composite scoring is the standard evidence-quality pattern
(Pass 7 algorithm D); the combination into a deterministic
prioritisation with published weights is an adaptation to this
package's asset model. Not original.

---

## C. Migration Impact Propagation

**Problem.** When a standard changes — FIPS 206 finalises, IR 8547
is revised, CNSA 2.0 updates its FAQ — which mappings, requirements
and controls does the change reach? A PQC crosswalk is a graph, and
a change to one node propagates along its edges; the question is
which nodes it reaches and with what strength of evidence.

**Differentiation.** Pass 7 algorithm B (change propagation) already
answers this question over the regulatory graph, with five classes
(direct / indirect / potential / no-demonstrated-impact / unknown)
and a forward + reverse BFS. What it cannot do is propagate a PQC
change, because the PQC fragment has no edges to the regulatory
graph yet — there is nothing to propagate along.

**Inputs (when available).** A changed node (a PQC standard, an
algorithm, or a requirement), the combined graph
(`pqc/graph/combined_graph.json`), and the Workstream X crosswalk
rows that will supply the PQC↔ISO/requirement edges.

**Methodology (specified).** Reuse Pass 7 algorithm B's engine
unchanged: forward BFS from the changed node, reverse BFS, and the
same five-class scheme, with the PQC-specific reading of each class:
`direct` = the changed standard's algorithms and their immediate
mappings; `indirect` = reachable through one or more mapping edges;
`potential` = reachable only through an unmapped or None edge;
`no-demonstrated-impact` = reachable only through paths the data
shows do not carry the change; `unknown` = a path exists but the
evidence on file does not decide it. Every output is marked
"PREDICTION, NOT A LEGAL CONCLUSION", as in algorithm B. One
PQC-specific addition is specified but not implemented: a
`superseded-standard` class for mappings whose cited standard has
been superseded (detected via capability G's lifecycle state), so a
finalised FIPS 206 automatically surfaces the mappings that cited
its draft.

**Outputs (specified).** Per-class node sets with the BFS path that
put each node in its class, plus a count summary in algorithm B's
format so the two engines' outputs are comparable.

**Confidence handling.** Same as algorithm B: the classes carry the
epistemic load. A `potential` is not an impact, and an `unknown`
is not a clean bill. Confidence values on the underlying mappings
(High/Medium) are carried through, not recomputed.

**Test datasets.** None yet. The test dataset is specified, not
built: a synthetic combined graph with a PQC standard node, two
algorithms, three crosswalk mappings (one Partial, one None, one
absent), and a hand-derived five-class ground truth for a change to
the standard. It cannot be built until the crosswalk edge types
exist, because the ground truth depends on what those edges mean.

**Baseline comparison.** The baseline is Pass 7 algorithm B run on
the regulatory graph alone: it answers the same question for
non-PQC changes and is the engine this capability reuses. The
comparison to measure, once the dataset exists, is coverage: the
fraction of PQC-affected mappings algorithm B (regulatory-only)
misses that this capability catches. Expected direction: strictly
more coverage, same precision — the engine is identical, only the
graph is larger.

**Limitations.** The classes are only as good as the graph: a missing
crosswalk edge hides a real propagation path, and a None edge makes
a path `potential` even when the change is plainly irrelevant. The
engine does not read the changed text — it reads the graph.

**Classification: adaptation (of Pass 7 algorithm B).** Established
reachability + established change-impact classification, extended to
the PQC subgraph. Not original.
**Status: prototype blocked on missing data** — the Workstream X
crosswalk rows (PQC↔ISO/requirement edges) do not exist yet in this
package. The engine exists (algorithm B); the graph it needs does
not.

---

## D. Cryptographic Agility Assessment

**Problem.** "Crypto-agility" — the ability to swap one algorithm
for another without rebuilding the system — is what makes a
migration survivable when a standard changes or an algorithm breaks
(as the December 2026 lattice-cryptography disclosures reminded
everyone). An organisation needs a per-system agility score: how
hard is it to change this system's cryptography, and where are the
hard points (pinned curves, hard-coded key sizes, HSM firmware,
un-updatable roots of trust)?

**Differentiation.** Nothing in the package measures agility today.
Capability A finds vulnerable crypto; capability B ranks exposure;
neither says anything about how hard the fix is. Agility is the
third axis: exposure × sensitivity × change-cost. Without it, a
ranking by exposure alone will send effort to systems that cannot
be changed and starve systems that could be fixed cheaply.

**Inputs (when available).** The asset schema (Workstream I,
`pqc/asset_schema/`) extended with agility fields per crypto use:
algorithm location (config / code / firmware / hardware), key-size
or parameter hard-coding (boolean), protocol version pinning
(boolean), vendor dependency (boolean + vendor), update mechanism
(over-the-air / manual / none), and the migration maturity level
(Workstream M, `pqc/migration_maturity/`).

**Methodology (specified).** Eight components per asset, each in
[0, 1], published with its construction — the same decomposed
composite pattern as Pass 7 algorithm D (evidence integrity), which
is the deliberate precedent:
1. **configurability** — crypto choices live in configuration, not code;
2. **parameterisation** — key sizes / parameter sets are parameters, not literals;
3. **protocol currency** — the protocol version supports negotiation (TLS 1.3 vs pinned TLS 1.2);
4. **vendor independence** — no single-vendor lock on the crypto path;
5. **updatability** — an update mechanism exists and has been exercised;
6. **test coverage** — crypto changes are covered by tests (so a swap is verifiable);
7. **inventory completeness** — the asset's crypto is fully inventoried (capability A verdict `clean`/`vulnerable`, not `unassessed`);
8. **maturity** — the Workstream M migration-maturity level for the asset.
The composite is a labelled weighted mean with published weights
(weights to be set when the asset schema lands; the specification
does not invent them here). As with algorithm D, the composite is an
*agility* score and must never be presented as a compliance
percentage or a security rating.

**Outputs (specified).** Per-asset component scores + composite,
per-component system-wide weakest links (the lowest-scoring
components across assets — the systemic hard points), and a
"hardest to change" ranking to pair with capability B's exposure
ranking.

**Confidence handling.** Decomposed, like algorithm D: a weak
composite is diagnosable by component. Missing fields score 0 on
that component (the same stance as algorithm D's
verification_status handling) and are flagged as missing data, not
silently imputed. The composite's weights are builder judgement,
published and contestable.

**Test datasets.** None yet. Specified: a synthetic asset set with
hand-built agility fields covering the extremes (fully configurable
vs hard-coded firmware with no update path) and a hand-derived
composite ground truth — buildable only once the asset schema
defines the field names and value ranges.

**Baseline comparison.** The baseline is a binary "agile / not
agile" judgement (e.g. "uses a crypto library" vs "hard-coded").
It cannot distinguish a system that is configurable but untested
from one that is tested but vendor-locked — the decomposition is
the point. To measure once the dataset exists: agreement of the
composite's band (high/medium/low agility) with a hand-labelled
ground truth, plus the fraction of hand-labelled hard points the
weakest-link report recovers.

**Limitations.** The weights are uncalibrated judgement (no ground
truth exists for "how agile is agile enough"). Agility is a property
of systems, not of algorithms: two assets using the same algorithm
can score oppositely. The score measures changeability, not
security — a highly agile system running RSA is still exposed.

**Classification: original implementation (design).** The component
set and weighting are built for this package's asset model; the
underlying idea (decomposed quality scoring) is established (Pass 7
algorithm D, GRADE-style evidence scoring). "Original
implementation" per the Pass 7 standard, not a novel algorithm.
**Status: prototype blocked on missing data** — the asset schema
(Workstream I) and migration-maturity model (Workstream M) do not
exist yet in this package.

---

## E. PQC Evidence Integrity

**Problem.** A PQC crosswalk row asserts a mapping between a PQC
requirement/category and an ISO control, citing a source. Is the
evidence behind that row any good? The Pass 7 evidence-integrity
engine (algorithm D) answers this for the regulatory crosswalk with
eight components; the PQC crosswalk needs the same treatment, with
PQC-specific evidence (standard status at citation time, parameter
sets named, hybrid-vs-pure stated, vendor claims vs standard text).

**Differentiation.** Algorithm D's components assume the regulatory
data model (Source_Type, Date_Accessed, Evidence_Examples,
verification_status). A PQC mapping's evidence has different failure
modes: citing a draft standard as if final (FIPS 206), citing a
parameter set CNSA 2.0 does not approve (SLH-DSA for NSS), citing a
vendor's PQC claim instead of the standard, and citing a standard
that has since been superseded. This capability is algorithm D's
sibling, not its duplicate.

**Inputs (when available).** PQC crosswalk rows (Workstream X)
with: mapping id, requirement/category, control, match strength,
confidence, source URL, source type, date accessed, rationale,
evidence examples; plus capability G's lifecycle state for the cited
standard at the citation date.

**Methodology (specified).** Eight components per mapping, each in
[0, 1], in the algorithm D pattern:
1. **authority** — official standard text vs secondary/vendor source;
2. **currency** — the cited standard's lifecycle state at the citation date (final = 1.0; draft cited as final = 0.0; draft cited as draft = 0.5);
3. **parameter precision** — the row names the parameter set(s) it relies on (ML-KEM-768 vs bare "ML-KEM");
4. **suite alignment** — the row's claim is consistent with the applicable suite (no SLH-DSA-for-NSS claim);
5. **traceability** — every claim points at a citable source;
6. **completeness** — the evidence fields are populated;
7. **contradictions** — capability-A-style findings on the row's prose vs its verdict (reusing the Pass 7 contradiction detector's rules);
8. **verification** — a verification_status field exists and what it says.
Composite: labelled weighted mean, published weights (to be set when
the evidence catalogue lands). Evidence quality ≠ compliance, and
the module must say so in its docstring and every output — as
algorithm D does.

**Outputs (specified).** Per-mapping component scores + composite,
flagged mappings (composite below a stated threshold, with the
driving components named), and a package-level composite.

**Confidence handling.** Decomposed, like algorithm D. The currency
component is the PQC-specific one: it depends on capability G, so a
lifecycle-state error propagates here — the output must carry the
lifecycle assessment it used, so a re-run after a G correction is
traceable.

**Test datasets.** None yet. Specified: a synthetic crosswalk set
with hand-built rows covering each failure mode (draft-as-final,
wrong parameter set, suite misalignment, vendor-only source,
superseded citation) and hand-derived component ground truth —
buildable only once the crosswalk and evidence-catalogue schemas
exist.

**Baseline comparison.** The baseline is Pass 7 algorithm D run on
PQC rows as if they were regulatory rows: it would score authority,
completeness, traceability and verification, and miss currency,
parameter precision and suite alignment entirely (it has no
lifecycle input). To measure once the dataset exists: flag
precision/recall/F1 of this capability vs algorithm D on the same
synthetic rows, with the ground truth defined by the PQC-specific
failure modes. Expected direction: this capability catches the
PQC-specific failures algorithm D cannot see.

**Limitations.** Weights uncalibrated; the composite is sensitive to
missing fields (a row with no verification_status scores 0 there
regardless of its actual evidence). Currency depends on capability
G being right.

**Classification: original implementation (design).** The component
set is built for the PQC data model; the decomposed-scoring idea is
established (Pass 7 algorithm D). "Original implementation" per the
Pass 7 standard, not a novel algorithm.
**Status: prototype blocked on missing data** — the PQC crosswalk
and evidence catalogue (Workstream X) do not exist yet.

---

## F. Cross-Jurisdictional PQC Divergence

**Problem.** The US (CNSA 2.0 / IR 8547), the EU (Recommendation
(EU) 2024/1101 coordinated roadmap), and the UK (NCSC migration
timelines, March 2025) do not say the same thing about PQC: different
algorithms approved, different parameter sets, different dates
(2030/2035 US deprecation vs 2028 discovery + 2031 highest-priority
+ 2035 complete in the UK), different stances on hybrids (Germany
and France insist on hybrid deployment). An organisation operating
across jurisdictions needs to know where the regimes diverge, not
just what each one says.

**Differentiation.** Pass 7 algorithm C (cross-jurisdictional
divergence) already classifies requirement pairs with an ordered
rule list (control-set Jaccard, TF-IDF cosine, deontic modality,
actor Jaccard, date deltas). It works on the regulatory crosswalk's
requirement pairs. It has no PQC input: no algorithm sets, no
parameter sets, no suite membership, no transition dates. This
capability is algorithm C's decision-list approach with PQC
features substituted for the regulatory ones.

**Inputs (when available).** The regulatory-source catalogue
(Workstream R): per jurisdiction, the PQC regime's approved
algorithm set, mandated parameter sets, hybrid stance, and dated
milestones; plus the PQC crosswalk rows (Workstream X) that ground
each regime's claims.

**Methodology (specified).** An ordered-rule classifier over
jurisdiction pairs, in rule order (first matching rule classifies
the pair; no rule ever returns an equivalence verdict — the engine
reports divergence classes with the rule that fired):
1. **algorithm-set Jaccard** — which PQC algorithms each regime approves;
2. **parameter-set agreement** — do they mandate the same parameter sets (ML-KEM-1024 vs ML-KEM-768 default)?;
3. **suite exclusion** — does one regime exclude an algorithm the other approves (SLH-DSA: NIST standard but not CNSA-approved)?;
4. **hybrid stance** — mandatory hybrid vs hybrid-optional vs PQC-only;
5. **date deltas** — milestone dates compared (2030/2035 vs 2028/2031/2035).
Classes: `aligned` / `partial` / `divergent` / `incomparable`,
with the rule and evidence quoted — the same output shape as
algorithm C.

**Outputs (specified).** Per-pair divergence class + firing rule +
evidence; a jurisdiction-pair matrix; and the strict-rule classes
only (the conservative calibration algorithm C uses on real data:
on the regulatory data it fired zero strict classes across 3,436
pairs — this capability should expect the same conservatism until
the source catalogue carries richer structured input, and say so).

**Confidence handling.** Ordered rules with quoted evidence, no
scores. TF-IDF cosine over regime texts is a similarity input, not
a conclusion — the same stance as algorithm C. A pair with
insufficient structured input is `incomparable`, not forced into a
class.

**Test datasets.** None yet. Specified: a synthetic three-regime
set (US-like, EU-like, UK-like, built from the verified facts in
§F's problem statement above) with hand-derived pair classes, plus
a naive cosine-similarity baseline to beat — the same benchmark
design as algorithm C (which scored binary-aligned F1 1/1 vs the
naive baseline's 2/5).

**Baseline comparison.** The naive baseline is pure text similarity
(TF-IDF cosine) over the regime documents: it answers "do these
texts look alike" and says nothing about whether they require the
same algorithms by the same dates. To measure once the dataset
exists: binary aligned/not-aligned F1 of this capability vs the
naive baseline, in algorithm C's format.

**Limitations.** Conservative by design (see algorithm C's real-data
result: zero strict classes). The rules need richer structured input
than the current source catalogue carries. Regime texts are short
and share vocabulary while imposing different duties — the exact
failure mode the ordered rules exist to catch.

**Classification: adaptation (of Pass 7 algorithm C).** Decision-list
classification over established features, adapted to the PQC
jurisdiction-pair problem. Not original.
**Status: prototype blocked on missing data** — the
regulatory-source catalogue (Workstream R) and the PQC crosswalk
(Workstream X) do not exist yet.

---

## G. Algorithm Lifecycle Intelligence

**Problem.** The PQC standards landscape moves: drafts become
finals (FIPS 203/204/205, August 2024), selections await standards
(HQC, selected March 2025), drafts sit un-finalised for over a year
(FIPS 206), and guidance deprecates whole algorithm families on
dated schedules (IR 8547: deprecated after 2030, disallowed after
2035). A crosswalk that cites a standard must know, for each
standard, what lifecycle state it is in, how long it has been
there, and what transitions are dated next — otherwise it will cite
a draft as final, or miss that its cited standard's deprecation
clock has started.

**Differentiation.** Pass 6 algorithm 7 (volatility forecasting)
scores requirement-level change risk from dates, and algorithm 9
(source integrity) flags outdated source versions. Neither tracks a
standard's lifecycle state: neither knows "draft", "selected",
"final", "deprecated" as states, and neither computes a dated
transition schedule. This capability is the state machine over the
source catalogue's status/date fields.

**Inputs.** A standards catalogue: rows with `standard_id`, `title`,
`status` (free text), `status_date`, `source_url`,
`deprecated_after` / `disallowed_after` years, `final_expected`
(projection, prose), `review_interval_days`. The default catalogue
is built from the PQC fragment's standard nodes
(`catalogue_from_fragment`), so the prototype runs on verified data
with no other input; a fuller catalogue (the Workstream R source
catalogue, when it lands) is classified by the same code.

**Methodology.** Deterministic finite-state classification plus date
arithmetic:
1. `classify_status(text)`: an ordered keyword decision list
   (first match wins) mapping free-text status to a canonical state:
   `proposed` → `selected` → `draft` → `final` → `deprecated` →
   `disallowed`, with `superseded` as a terminal branch. Negations
   are handled BEFORE the positive rules, because real catalogue
   statuses say things like "Draft (not final)" (which contains
   "final") and "Selected (standard pending)" (which contains
   "standard") — a naive first-match list misclassifies both, and
   this was caught by running the classifier over Workstream R's
   real 82-row source catalogue. "In force" counts as final (an
   in-force instrument is in its operative state); text that
   explicitly says it is not a standard ("Announced (browser policy
   — not a standard)") classifies as `unknown`. Unrecognised
   text is `unknown`, never guessed.
2. `time_in_state`: days from the status date to the reference date
   (2026-12-04); a missing/unparseable date gives None, and a future
   date gives a negative count (the signal that the date is a
   projection, not history).
3. Flags: `stale-draft` (a draft with no status change in > 365
   days), `review-due` (a final standard older than its review
   interval, default 365 days), `unclassified-status`,
   `missing-status-date`.
4. Transitions: `deprecated_after` / `disallowed_after` years become
   effective dates of 1 January the following year ("deprecated
   after 2030" takes effect 2031-01-01); `final_expected` stated as
   prose ("late 2026 or early 2027") is carried verbatim in
   `projections` and never converted into a fake exact date.

**Outputs.** `run()` returns per-standard assessments (status,
days-in-state, flags, transitions, projections), the per-status
sets, the flagged set, and the upcoming-transition list sorted by
date.

**Confidence handling.** The output is a classification, not a
score. Uncertainty is expressed as `unknown` status,
`missing-status-date`, and prose projections — never as a number.
A `stale-draft` flag is a prompt to re-check the source, not a
claim that the draft is abandoned (FIPS 206's draft was submitted
for approval in August 2025 and may finalise at any time).

**Test datasets.** `bench_pqc_g.json`: 8 synthetic catalogue rows
(5 mirroring real standards with their real statuses/dates, 3
invented for the young-draft, superseded, and unclassified paths),
plus a `classify_status` case table. Ground truth hand-derived by
calendar arithmetic; measured in `tests/test_pqc_algorithms.py`.

**Baseline comparison.** The simpler baseline is "sort standards by
status date" — a recency list with no state semantics. It cannot
distinguish a 463-day-old draft (stale, needs a re-check) from a
463-day-old final (merely due its annual review), and it has no
notion of a dated transition. The benchmark measures classification
accuracy (P/R/F1 1/1/1 on the synthetic set) and exact date
arithmetic, which the baseline cannot express at all.

**Limitations.** The keyword rules are lexical, not semantic: a
status phrase outside the rule vocabulary classifies as `unknown`
(honest, but uninformative). The staleness threshold (365 days) and
review interval are builder choices, not standards. The prototype
runs on the fragment-derived catalogue (8 standards) until the
Workstream R source catalogue lands; a fuller catalogue may expose
status phrases the rules do not cover — those will surface as
`unknown`, which is the designed behaviour, not a failure.

**Classification: adaptation.** Lifecycle state machines and
date-based staleness flags are established practice (Pass 6
algorithm 7 volatility forecasting; algorithm 9 source integrity);
adapted here to the PQC standardisation lifecycle. Not original.

---

## H. PQC Supplier Readiness

**Problem.** An organisation's migration depends on its suppliers:
if a vendor's product does not support ML-KEM yet, the organisation
cannot migrate that system no matter how exposed it is. Supplier
readiness — which vendors support which PQC algorithms, in which
products, at which parameter sets, validated how (FIPS 140, NIAP,
CISA product-category list) — is the external dependency the
inventory cannot see. The CISA PQC product-category list (published
23 January 2026, per EO 14306's 1 December 2025 deadline) is the
nearest thing to an authoritative supplier-readiness source, and it
is a category list, not a vendor list.

**Differentiation.** Nothing in the package tracks suppliers at all.
Capabilities A and B are inward-looking (the organisation's own
assets); this one is outward-looking (the market's readiness). It
is also the capability with the weakest data foundation in this
pass, and the specification says so plainly rather than dressing a
survey design up as an algorithm.

**Inputs (when available).** Supplier records: vendor, product,
product category (CISA list tier: "widely available" vs
"transitioning"), supported PQC algorithms + parameter sets, hybrid
support, validation status (FIPS 140 certificate, NIAP protection
profile, none), and the source + date of each claim. No such records
exist in this package today; the input schema is specified so a
future collection effort has a target, not so this pass can pretend
to have data.

**Methodology (specified).** A deterministic scoring design, not an
implemented algorithm:
1. **Coverage** — the share of the organisation's crypto-using assets whose vendors offer a PQC-capable product in the needed category;
2. **Depth** — whether the offered support covers the needed function (key establishment and signatures) at the needed parameter sets;
3. **Validation** — the share of offered products with a FIPS 140 or NIAP validation (vs vendor assertion only);
4. **Timeliness** — the age of each supplier claim against the CISA list's update cadence (stale claims decay, per the Pass 7 evidence-decay thresholds).
The composite is a labelled weighted mean with published weights
(to be set when data exists). Vendor assertions are never treated as
equivalent to validations: the validation component exists precisely
to keep them apart.

**Outputs (specified).** Per-vendor readiness scores, per-category
readiness (which product categories are "widely available" vs
"transitioning" for the organisation's actual needs), and the
blocking-supplier list: the vendors whose unreadiness blocks the
highest-exposure assets (join with capability B's ranking).

**Confidence handling.** Decomposed, like algorithms D and E in
this specification. A vendor claim with no validation scores 0 on
validation regardless of how confidently it is marketed. Missing
supplier data is reported as a coverage gap, not imputed. The
composite must never be quoted as a vendor endorsement or a
procurement recommendation.

**Test datasets.** None — and none is specified as buildable yet.
A synthetic supplier set would test the scoring arithmetic but
would say nothing about the real question (which vendors are
actually ready), and inventing vendor readiness data, even labelled
synthetic, risks being quoted as fact. The test dataset is deferred
until real supplier records exist to ground it.

**Baseline comparison.** The baseline is the CISA product-category
list itself: a category-level "widely available / transitioning"
judgement. It answers "does this category have PQC-capable products"
and nothing about whether *your* vendor, *your* product, *your*
parameter set is covered. To measure once data exists: agreement of
the per-category readiness band with the CISA list's tiers (a
sanity check, not a validation — the CISA list is the input, not
the ground truth), and the fraction of hand-labelled blocking
suppliers the blocking-supplier list recovers.

**Limitations.** No data exists; the methodology is a design, not a
measurement. Supplier claims are self-reported and change without
notice; the CISA list is advisory, not a procurement mandate (EO
14306 removed the procurement trigger), so "widely available" does
not mean "procured". Any future implementation must re-verify each
supplier claim against its source before scoring it.

**Classification: original implementation (design).** The component
set is built for this package's supplier problem; the decomposed
scoring idea is established. "Original implementation" per the Pass
7 standard, not a novel algorithm.
**Status: prototype blocked on missing data** — no supplier data
exists anywhere in this package, and none is invented here.
