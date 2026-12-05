# Phase 7b Enhancements E–G — Per-Engine Documentation

> **Status:** Implemented 2026-12-04 (Pass 7.2, Phase 7b). **NOT YET
> ATTORNEY-REVIEWED. Not legal advice.** Reference date 2026-12-04.
> All three engines are deterministic, stdlib-only, and live in
> `algorithms/` as NEW files. No existing algorithm file was modified;
> no Pass 7.1 `pqc/` file was modified. The engines import from
> `pqc/` modules (`pqc_b_exposure`, `pqc_risk`, `maturity`,
> `algorithms/common.py`) but never modify them.
>
> Classification standard: the Pass 7 algorithm research report
> (`PASS7_ALGORITHM_RESEARCH_REPORT.md`) — do not claim an engine is
> original merely because its implementation is new. The honest
> classes are **established baseline**, **adaptation**, **original
> implementation**, and **prototype blocked on missing data**.

## Map

| Engine | Module | Tests | Benchmark dataset |
|---|---|---|---|
| E — Regulatory Blind-Spot Prediction | `algorithms/blindspot_prediction.py` | `tests/test_blindspot_prediction.py` (17 tests) | `benchmarks/datasets/bench_7b_blindspot.json` |
| F — Cross-Jurisdictional Change Propagation | `algorithms/xjuris_propagation.py` | `tests/test_xjuris_propagation.py` (15 tests) | `benchmarks/datasets/bench_7b_xjuris.json` |
| G — Cryptographic Migration Intelligence | `algorithms/crypto_migration.py` | `tests/test_crypto_migration.py` (14 tests) | `benchmarks/datasets/bench_7b_crypto.json` |

Benchmark wiring follows the Pass 7 D/E/F precedent: standalone JSON
datasets loaded via `benchmarks.benchutil`, with the tests as the
runnable harness. The three engines are NOT registered in
`benchmarks/harness.py` (which dispatches over in-memory `Dataset`
objects with graph/requirement rows); registering them there is left
to the coordinator, since it would require inventing `Dataset`
wrappers for inputs that are not graph datasets.

---

## E. Regulatory Blind-Spot Prediction

### What it does

Predicts requirements, technologies and jurisdictions that may be
missing from a customer's existing compliance structure — the things
the customer has not looked for yet. Algorithm E
(`algorithms/blind_spot.py`) finds gaps already CONFIRMED in the
package's own data; this engine predicts gaps in a *customer's*
structure, and every output is labelled `PREDICTION`, never a
confirmed gap, with the confidence band, the evidence for it, and the
evidence that would confirm or refute it.

### Originality assessment — adaptation

Prior art checked 2026-12-04 (web search, see below):

- **ComplianceNLP** (Guo, Wu & Yiu, arXiv:2604.23585): an end-to-end
  system that monitors regulatory changes, extracts obligations and
  identifies compliance gaps against institutional policies, using a
  knowledge-graph-augmented RAG pipeline over 12,847 provisions
  (SEC, MiFID II, Basel III); 87.7 F1 on gap detection. Gap
  detection against a policy set is **established**.
- **Procurize blog** ("AI Powered Real Time Compliance Gap
  Prediction", blog.procurize.ai): vendor marketing for an
  LLM + knowledge-graph gap-prediction engine. No peer review, no
  reproducible method; treated as a market signal, not prior art.
- **Comp-GapNet** (genomic data-sharing gap analysis): deep-learning
  gap scoring in a different domain; establishes that scored gap
  analysis is a known technique, not that this engine's method is.

What is established: gap detection against a known policy/requirement
set, and co-occurrence ("peer") reasoning. What this engine adds is
the combination, over this package's own data model: universe
complement over the four-framework crosswalk + jurisdiction/activity
applicability triggers + PQC taxonomy linkage through the algorithm
inventory, with predictions (not findings) carrying confirm/refute
tests. **Classification: adaptation.** Not a novel algorithm, and
nothing here claims otherwise.

### Technical specification

`run(customer, universe=None, pkg_root=None)`:

- **Inputs.** `customer`: `frameworks_covered` (CA/EU/NIST/CO),
  `jurisdictions`, `activities`, `controls_implemented`,
  `technologies`, `requirements_covered`, `taxonomy_covered`.
  `universe`: defaults to `load_universe()` (the four frameworks'
  requirement/mapping CSVs, the 32-category taxonomy, the 31-row
  inventory); a caller-supplied universe is accepted for tests.
- **Outputs.** `predictions` (each: `kind`, `subject`, `status`
  `PREDICTION`, `confidence`, `signals`, `evidence_for`,
  `confirm_test`, `refute_test`), `counts_by_kind`,
  `counts_by_confidence`, `baseline` (the confirmed-gap count),
  `universe_summary`, `reference_date`, standing notice.

### Methodology

Five deterministic set rules (see the module docstring for the full
statement):

1. `framework_gap` — an uncovered framework whose
   jurisdiction/activity trigger fires.
2. `requirement_gap` — a requirement in a covered framework whose
   Partial controls are all absent from the customer's implemented
   controls.
3. `taxonomy_gap` — a PQC category linked (via the inventory's
   `related_taxonomy_ids`) to a technology the customer uses, which
   the customer does not cover.
4. `technology_trigger` — a technology keyword (RSA, TLS, firmware
   signing, …) implying taxonomy categories the customer has not
   covered (covers technologies with no inventory row).
5. `peer_pattern` — an implemented control that partially evidences
   a requirement the customer does not cover.

Confidence (descriptive bands, NOT probabilities): **High** = ≥2
independent signals + trigger; **Medium** = 1 signal + trigger, or
≥2 signals without a trigger; **Low** = 1 signal, no trigger.

### Intended use

Pre-audit scoping: run against a customer's stated coverage before
an assessment, then work the confirm/refute test on each prediction.
A prediction is a prompt to go and look, not a finding to report.

### Baseline comparison

Baseline = the confirmed-gap rule (requirements in covered
frameworks with zero implemented Partial controls — algorithm E's
`no_partial_requirement` applied to the customer). On
`bench_7b_blindspot` (hand-derived ground truth, 22 predictions):

| Method | Precision | Recall | F1 |
|---|---|---|---|
| Engine E | 22/22 = 1.0 | 22/22 = 1.0 | 1.0 |
| Baseline (confirmed gaps only) | 2/2 = 1.0 | 2/22 ≈ 0.091 | 1/6 ≈ 0.167 |

The baseline is precise but nearly blind: it finds only the two
requirement gaps and cannot see frameworks never assessed, taxonomy
gaps, or peer patterns. (The engine's 1.0 is a validation of the
implementation against its own hand-derived ground truth, not a
measure of real-world accuracy — see Limitations.)

### Failure conditions

- Empty/trigger-less customer structure → Low-confidence framework
  predictions only; never upgraded to High without a trigger.
- Technology with no inventory row and no keyword rule → silence,
  not a guess.
- Unknown framework code / taxonomy id → `ValueError` (a typo must
  not silently drop a coverage claim).
- Missing package CSV → `FileNotFoundError`; the engine never
  invents universe rows.

### Benchmark methodology

Synthetic fixture (`bench_7b_blindspot.json`): a customer covering
only California, operating in California and Colorado, making
consequential decisions about Colorado residents, implementing
control 6.1.2, using RSA-2048 TLS and firmware signing, covering
requirement R-B1 and no PQC category. Universe: 8 synthetic
requirements (CA 3, EU 2, CO 2, NIST 1), 7 mappings, a 4-category
taxonomy slice, a 2-row inventory slice mirroring the real RSA/ECDH
rows. Ground truth derived BY HAND from the five rules; the test
asserts exact set equality on (kind, subject, confidence), plus the
baseline numbers above. Real-data tests run the engine over the
package universe (101 requirements, 32 taxonomy categories, 31
inventory rows): a CA+EU customer operating in Colorado gets the
Colorado framework predicted at Medium confidence (6 requirements),
and RSA technology predicts taxonomy categories PQC-C08/C09/C10/C15/
C16/C32.

### Known limitations

- Predictions are only as good as the universe: a framework the
  package has not built cannot be predicted.
- Applicability triggers are keyword-based; a near-match trigger is
  a false positive the confirm/refute tests exist to catch.
- Confidence bands are builder judgement, not calibrated values: no
  calibration dataset exists for "which requirements a customer has
  missed".
- Nothing here is legal advice; no prediction asserts a legal
  obligation.

---

## F. Cross-Jurisdictional Change Propagation

### What it does

Identifies when a change in one jurisdiction could affect
obligations or assessments in another — and explains the CONNECTION
(shared standard, referenced instrument, vendor/supplier chain,
equivalent provision, successor instrument, deadline coupling,
scope overlap) rather than reporting semantic similarity. Pass 7
Algorithm C (divergence) found ZERO strict-rule classes on real
data; this engine does better than similarity scores by never using
similarity as an input at all — similarity is the baseline it is
measured against.

### Originality assessment — adaptation

Prior art checked 2026-12-04:

- **"Regulatory Change Propagation"** (Inferensys glossary) and
  **"Change Propagation Model"** (same source): vendor-glossary
  descriptions of tracing an amendment through norm mappings and
  equivalence determinations to impacted obligations in other
  jurisdictions. The *concept* is named in vendor literature, but
  no peer-reviewed method, no public implementation, and no
  evaluation is cited — treated as a concept reference, not
  established method.
- **Signal.gi methodology**: cross-domain cascade tracking across
  regulatory monitors (convergence / divergence / cascade) over
  173 jurisdictions. Commercial practice; the cascade category is
  the nearest existing analogue to this engine's propagation.
- **Bohner & Arnold change-impact analysis** (established): the
  graph-traversal basis this engine shares with algorithm B.

What is established: change-impact analysis over dependency graphs,
and the concept of cross-jurisdictional propagation. What this
engine adds: the connection-type taxonomy (8 types, load-bearing vs
non-load-bearing), the scope guard, the proposal guard, and the
`superseded` class, over this package's crosswalk data.
**Classification: adaptation.** Not a novel algorithm.

### Technical specification

`run(change, obligations, connections, scope_guard=True)`:

- **Inputs.** `change`: `change_kind` (amendment / repeal /
  replacement / deadline_shift / guidance_update / proposal),
  `status` (in_force / adopted / proposed), `instrument`,
  `provision`, `obligation_id` (optional), `summary`, `scope`.
  `obligations`: id, jurisdiction, instrument, provision,
  citation, text, notes, scope. `connections`: typed links with
  `source_id`, `target_id`, `connection_type`, `evidence`
  (evidence is mandatory — a connection without evidence raises).
- **Outputs.** Per-obligation classification with hop, path,
  firing connection and reason; `counts_by_class`;
  `conditional_on_adoption`; `baseline_similarity` (TF-IDF cosine
  per obligation); standing notice.

Classes (algorithm B's five, reused deliberately, plus one):

| Class | Meaning |
|---|---|
| `direct` | One load-bearing connection from the change (hop 1, or the changed provision itself) |
| `indirect` | Reachable only through ≥2 load-bearing connections |
| `potential` | Reachable only through non-load-bearing connections (scope overlap, vendor/supplier chain) |
| `no-demonstrated-impact` | In the graph but unreachable from the change |
| `unknown` | In no connection in the graph — the propagation cannot be graded |
| `superseded` | The obligation's instrument was repealed/replaced by the change; duties now rest on the successor |

Load-bearing types: `successor_instrument`,
`referenced_instrument`, `shared_standard`, `equivalent_provision`,
`common_obligation_source`, `deadline_coupling`. Non-load-bearing:
`scope_overlap`, `vendor_supplier_chain`.

Two guards similarity engines lack:

1. **Scope guard.** A `shared_standard` link carries only the
   standard's content. If the change's scope does not cover the
   target's scope, the propagation is downgraded to `potential`
   with the mismatch quoted.
2. **Proposal guard.** A change with status `proposed` labels every
   impact `PREDICTION` and sets `conditional_on_adoption: true`.

`derive_connections(obligations)` builds only citation-based links
from obligation rows (section/article cross-references, and the
repeal-and-reenact recorded in the Colorado rows' Notes). No
similarity-based link is ever derived.

### Methodology

Breadth-first search over the connection graph, twice: once over
load-bearing edges only, once over all edges (the same two-BFS
structure as algorithm B). Classification follows from the pair
(load-bearing hop, all-edge hop), with `superseded` checked first
and `unknown` for obligations absent from the graph. The full
connection path is quoted for every `direct`/`indirect` result.

### Intended use

Impact assessment for a regulatory change: given a proposed or
adopted amendment in one jurisdiction, which obligations elsewhere
need re-checking, and by what mechanism? The output is a review
queue with reasons, not a legal conclusion.

### Baseline comparison

Baseline = TF-IDF cosine ≥ 0.30 between the change summary and each
obligation's text counts as "affected" (algorithm C's linguistic
signal used as a verdict). On `bench_7b_xjuris` (CNSA 2.0 ML-KEM-1024
amendment, six obligations, four jurisdictions):

| Method | Result |
|---|---|
| Engine F | Exact class set: US-NSS-1 `direct`; US-FED-1 `potential` (scope guard); EU-ART6/ART9, CO-1701/CO-1702 `no-demonstrated-impact` |
| Baseline (cosine ≥ 0.30) | Flags **nothing** (highest cosine 0.1633): precision 0, recall 0, F1 0 against the affected ground truth {US-NSS-1, US-FED-1} |

The baseline under-fires completely here: short obligation texts
share too little vocabulary with the change summary for cosine to
fire at all — the mirror image of algorithm C's real-data result
(zero strict classes). Similarity is the wrong signal in both
directions: it misses real connections (this fixture) and would
fire on same-vocabulary different-duty pairs (the EU/Colorado
clusters share "AI systems" vocabulary with nothing in the change,
but a looser threshold would catch them).

### Failure conditions

- A change with no connections classifies every obligation
  `unknown` — an empty graph, not a clean bill.
- A connection naming an unknown obligation id, an unknown
  connection type, or carrying no evidence raises `ValueError`.
- A `successor_instrument` connection pointing at an obligation
  whose instrument is still in force is reported as a data error,
  not silently applied.
- Scope labels outside the recognised vocabulary (`nss`, `federal`,
  `general`, `eu`, `state`) are treated as unknown scope, which
  downgrades the propagation to `potential` rather than guessing.

### Benchmark methodology

Synthetic fixture (`bench_7b_xjuris.json`): CNSA 2.0 amendment to
the ML-KEM-1024 parameter set, six obligations (US NSS, US federal,
EU Art. 6, EU Art. 9, Colorado §6-1-1701, §6-1-1702), four
connections. Ground truth derived BY HAND from the connection
rules; the test asserts the exact class set and reports the
baseline's P/R/F1 alongside. Real-data tests (package CSVs):

1. **Colorado §6-1-1701 amendment** (derived connections from the
   CO rows' own cross-references): direct to CO-SB26189-1702/1704/
   1705/1706, indirect to CO-SB26189-1703. The similarity baseline
   flags none of them.
2. **SB 24-205 repeal** (reconstructed from the CO rows' Notes,
   which record the repeal-and-reenact): the SB 24-205 obligation
   is `superseded` with SB 26-189 as successor; the SB 26-189 rows
   are not superseded.
3. **Digital Omnibus amendment to AI Act Art. 6 / Annex III**
   (Regulation (EU) 2026/1744, adopted — verified via European
   Parliament briefing EPRS BRI(2026)782651 and corroborated by
   Legal 500 and Usercentrics summaries, and recorded in the
   package memory): direct to EU-AIA-ART6 and the nine high-risk
   duties (Arts. 9–15, 17, 43); Arts. 4/5/50/53 are `unknown`
   (in no connection — the honest limitation, stated in the test).

### Known limitations

- Connections are hand-asserted with evidence; a missing connection
  hides a real propagation path (the same limitation as algorithm
  B's graph dependence).
- The engine does not read the changed text — it reads the
  connection graph.
- Scope comparison is keyword-based.
- Nothing here is legal advice; no classification asserts a legal
  obligation.

---

## G. Cryptographic Migration Intelligence

### What it does

Extends the PQC analysis to the full migration picture, over
asset-schema-shaped inventories:

1. **Cryptographic asset dependencies** — transitive chains (an
   asset depends on the assets, libraries, CAs and suppliers its
   cryptography flows through), with cycles reported, not silently
   broken. Capability A is per-asset and flat; this is transitive
   and cross-asset.
2. **Harvest-now-decrypt-later exposure** — capability B's Mosca
   X+Y>Z logic, reused by import, per asset.
3. **Migration sequencing** — topological order over the dependency
   chains, then risk-model priority (F), modulated by readiness (C)
   and complexity (D). Dependencies migrate before dependents;
   legacy-blocked assets are deferred with a containment action.
4. **Hybrid cryptographic dependencies** — hybrid-first (RFC 10024 /
   SP 800-227) where interoperation requires it, never a pure-PQC
   cutover that breaks partners.
5. **Legacy-system constraints** — long-lived hardware roots,
   firmware with no update path, certificates expiring after the
   2030/2035 gates: each named as a blocker with the date it bites.
6. **Supplier exposure** — per-asset readiness from the asset's own
   `pqc_support_status`, labelled vendor-asserted, never validated
   (capability H's design, applied to the data that actually exists).
7. **Cryptographic agility** — capability D's eight-component design,
   implemented now that the asset schema and maturity model exist.
   Components the schema cannot evidence score 0 and are flagged as
   missing data, never imputed.
8. **Long-term confidentiality requirements** — each asset's
   confidentiality lifetime against the IR 8547 2030/2035 gates,
   labelled as a planning reference (those dates bind federal
   systems, not organisations in general) unless the scope is
   federal/NSS.

### Originality assessment — adaptation

Prior art checked 2026-12-04:

- **CARS — Crypto-Agility Readiness Score** (IEEE Trans. Inf.
  Forensics Secur. 2026; ePrint 2026/1467): a five-dimension
  weighted composite (Inventory Completeness, Algorithm Compliance,
  Architectural Decoupling, Toolchain Readiness, Governance &
  Compliance) with Delphi-derived weights, evaluated on 43
  open-source repositories, plus a three-layer migration framework
  (Legacy Audit → Hybrid Bridge → PQC Native). Decomposed agility
  scoring and hybrid-bridge sequencing are **established**.
- **Open Security Architecture pattern SP-040** (Post-Quantum
  Cryptography and Quantum Readiness, updated 2026-12-03): CBOM,
  HNDL pacing, crypto agility as the prerequisite capability, IR
  8547 / NCSC / EU roadmap dates. Migration practice is
  **established**.
- **NIST IR 8547** (final 27 Oct 2026) and **CNSA 2.0**: the
  authoritative transition guidance this engine's replacement rules
  and gates rest on.
- **PQC Protection for AI Workloads** (Research Square, Sep 2026):
  a phased, performance-aware migration framework sequencing
  workloads by class — sequencing by workload class is established.

What is established: Mosca prioritisation, decomposed agility
scoring, hybrid-bridge sequencing, dependency-graph ordering. What
this engine adds: the combination — transitive chains + six-score
risk-model reuse + maturity + scope-gated replacements +
hybrid/legacy/supplier handling — in one deterministic engine over
this package's asset schema. **Classification: adaptation.** Not a
novel algorithm.

### Technical specification

`run(assets, maturity_scores=None, horizon_years=10, scope="general", pkg_root=None)`:

- **Inputs.** `assets`: asset-schema-shaped dicts (41-field schema;
  the engine reads algorithm, purpose, parameter set, protocol,
  library, lifetime, lead time, supplier, support status, hybrid
  status, complexity, hardware/software dependencies, certificate
  expiry, verification date, transmission exposure, classification).
  `maturity_scores`: `{criterion_id: 0|1|2}` for the organisation.
  `scope`: `general` / `federal` / `nss` (gates parameter sets and
  the SLH-DSA exclusion). `horizon_years` Z: a scenario parameter.
- **Outputs.** Per-asset assessments (dependency verdict, HNDL,
  agility, supplier, long-term confidentiality, legacy blockers,
  six risk scores A–F with bands/basis/confidence), dependency
  chains, migration sequence (waves / deferred / blocked), maturity
  result, baseline comparison.

### Replacement rules (authoritative standards only)

From the package's algorithm inventory (verified live 2026-12-04).
Nothing is recommended merely because it is newer:

| Function | Replacement | Standard | Parameter set |
|---|---|---|---|
| Key establishment / encapsulation | ML-KEM | FIPS 203 (final 13 Aug 2024) | ML-KEM-768 (ML-KEM-1024 for NSS) |
| Digital signature | ML-DSA | FIPS 204 (final 13 Aug 2024) | ML-DSA-65 (ML-DSA-87 for NSS) |
| Signature, hash-based diversity | SLH-DSA | FIPS 205 | — (never for NSS: CNSA 2.0 excludes it) |
| Software/firmware signing only | LMS/XMSS | SP 800-208 | — |
| FN-DSA (FIPS 206, draft), HQC (selected) | — | — | `pending`: named, never a primary path |
| SIKE | — | — | `never-deploy`: broken and withdrawn (2022), remove |
| AES, SHA-2/3 | — | — | `not-applicable`: not quantum-vulnerable |

### Methodology

- **Dependencies:** edges from `external_integration_dependencies`,
  `software_dependency`, `certificate_authority`,
  `third_party_supplier` (by asset id or name substring); Kahn
  topological sort, dependencies first; cycles listed and excluded
  from the order.
- **HNDL:** `pqc_b_exposure.score_asset` (Mosca X+Y>Z, Z=10 default
  scenario, sensitivity from `data_classification`).
- **Risk:** `pqc_risk.score_system` on a mapping from asset fields
  to the 14 risk-model factors; all six scores A–F reported
  together, F never without A–E, with the model's own limitation
  notices carried into the output.
- **Agility:** capability D's eight components with published
  weights (configurability .15, parameterisation .15, protocol
  currency .15, vendor independence .10, updatability .15, test
  coverage .10, inventory completeness .10, maturity .10). Test
  coverage has no asset-schema field and scores 0 with a
  missing-data flag — the score is a lower bound on agility.
- **Sequencing:** (1) dependencies before dependents; (2) within a
  tier, higher F first, then higher HNDL exposure; (3) legacy-blocked
  assets → `deferred` wave with blockers + containment action;
  (4) cycle members → `blocked` wave; (5) deferral propagates to
  dependents (an asset whose dependency is deferred cannot complete
  migration either); (6) hybrid-first flag where interop requires it.

### Intended use

Migration planning: which systems migrate in which wave, what blocks
each deferred asset, what the finished cryptographic state is, and
what to contain while waiting. The sequence is a plan over reported
data, not a deployment schedule.

### Baseline comparison

Baseline = capability B's ranking alone (exposure score descending).
On `bench_7b_crypto` (6 synthetic assets, Z=10):

| Method | Order | Violations |
|---|---|---|
| Baseline (B ranking) | G-A4, G-A1, G-A2, G-A5, G-A6 | 3: 1 dependency (VPN before the TLS service it depends on) + 2 legacy-blocked scheduled first (root CA, firmware signer) |
| Engine G | Waves: [G-A5]; deferred: G-A1, G-A6 (legacy), G-A2 (depends on deferred G-A1), G-A4 (depends on deferred G-A2) | 0 |

The baseline schedules the highest-exposure asset first even when it
depends on a system that cannot migrate — the failure mode the
engine exists to prevent. (Violation counts are measured on the
synthetic fixture; they validate the implementation against its
hand-derived ground truth, not real-world migration outcomes.)

### Failure conditions

- Unknown algorithm name → `ValueError` (a mistyped algorithm
  hiding in an inventory is exactly the failure capability A exists
  to catch).
- Dependency cycle → reported in `cycles`, members in the `blocked`
  wave, never silently ordered.
- Asset with no crypto recorded → `unassessed`, never `clean`.
- Missing risk-model inputs exclude that score (the risk model's own
  50%-weight rule) rather than imputing a value.
- Missing lifetime or lead time → HNDL `UNASSESSED` (Mosca cannot
  be evaluated).

### Benchmark methodology

Synthetic fixture (`bench_7b_crypto.json`): root CA (ECDSA,
hardware-locked, no PQC support, 25y lifetime), public TLS service
(RSA, depends on the CA), already-migrated internal signer (ML-DSA),
partner VPN (ECDH, depends on the TLS service, vendor roadmap
only), backup archive (RSA, 20y lifetime), legacy firmware signer
(ECDSA, no update path). Ground truth derived BY HAND (Mosca
margins/scores, replacements, topological order, engine sequence,
baseline order and violations); the test asserts each exactly.
Real-data tests: every classical algorithm in the 31-row inventory
receives a final-standard replacement (FIPS 203/204) or a documented
never-deploy / not-applicable verdict; the engine runs over the
asset-schema template's example row (labelled SYNTHETIC in the
package; verdict `vulnerable`).

### Known limitations

- Sequencing is a plan over reported data: lead times are estimates,
  vendor roadmaps are assertions, and no real-world migration
  outcome data exists to validate the ordering.
- Agility components 6 (test coverage) and parts of 1–2 cannot be
  evidenced from the asset schema alone and score 0 with
  missing-data flags.
- The engine does not predict when a CRQC will arrive and must never
  be cited as doing so.
- Signature-forgery risk ("trust now, forge later") is not
  separately scored (the risk model's own stated limitation, §4).
- Nothing here is legal advice, certification, or proof of security.

---

## Distinguishing predictions, hypotheses and facts

| Label | Meaning | Where it appears |
|---|---|---|
| `PREDICTION` | A forecast about a customer's structure or a proposed change, to be confirmed or refuted | Engine E (all outputs); Engine F when the change is `proposed` |
| `FACT` | Derived from data as loaded (a requirement with no mappings, a repeal recorded in the package's own Notes, a final standard's date) | Engine F `in_force`/`adopted` changes; Engine G replacement rules |
| Research hypothesis | An inferred pattern needing a human read before it can be called a gap | Engine E's `peer_pattern` (the shared control is a fact; whether the neighbouring requirement applies is a judgement) — carried as a `PREDICTION` with a confirm/refute test, never as a confirmed gap |

No synthetic dataset is presented as real-world evidence. All three
benchmark datasets are labelled SYNTHETIC in their files; scores on
them validate the implementation against hand-derived ground truth,
not real-world accuracy.

## Verification (this phase)

- New tests: 46, all pass (`tests/test_blindspot_prediction.py`,
  `tests/test_xjuris_propagation.py`, `tests/test_crypto_migration.py`).
- Full suite: `python3 -m unittest discover -s tests` — 813 tests,
  OK (latest run; earlier runs in the same session showed flaky
  failures in pre-existing tests, see the change fragment).
- Benchmarks harness: 45 PASS / 0 FAIL / 0 ERROR / 1 INCONCLUSIVE —
  unchanged from baseline.
- PQC validation: 63/63 pass.
- Verify script: 149/153; the 4 failures are the file-inventory and
  file-count checks, which fail because the working copy now holds
  260 files against the 222-file baseline inventory (concurrent
  multi-worker additions); `missing=[]` — no baseline file was
  removed.
