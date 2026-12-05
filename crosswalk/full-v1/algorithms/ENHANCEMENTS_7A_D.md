# Phase 7a — Enhancements 7A–7D

Four new engines, built 2026-12-04 against the Pass 7.2 working copy.
All four are **additions**: new files only, no existing algorithm file
was modified, no ZIP was touched, nothing was pushed or committed.

Conventions shared by all four (package law, not per-engine choice):

- Deterministic, stdlib-only Python 3.12.3. No probabilities anywhere
  in algorithm outputs; ordinal bands only.
- Reference date **2026-12-04**. Output sorted by id, never input order.
- Findings are REVIEW ITEMS, not errors. Each module runs standalone
  (`python3 -m algorithms.<module>`, valid JSON on stdout) and is
  imported by tests as `from algorithms import <module>`.
- **Fact / hypothesis / prediction discipline.** A *fact* is something
  verified against the package data or a cited primary source. A
  *hypothesis* is a design claim the data cannot yet confirm (labelled
  as such). A *prediction* is a statement about a future state (e.g.
  "this requirement will change on 2027-01-01") — it is a reading of a
  dated source, not a forecast of what a legislature will do. Synthetic
  benchmark fixtures are labelled synthetic in their file headers and
  prove the engine implements its rules, not that it judges real law.

---

## 7A — Regulatory Temporal Intelligence

`algorithms/temporal_intelligence.py` · tests `tests/test_temporal.py` ·
benchmark `benchmarks/datasets/bench_7A_temporal.json`

### What it does

Reconstructs requirements over time: what was previously required,
currently required, scheduled to change, superseded, proposed but not
effective, and what changes affect existing assessments. It classifies
one version (`classify_version`), aggregates a requirement's timeline
(`requirement_timeline`), reconstructs the law as of any date (`as_of`),
diffs two snapshots (`diff_versions`), and turns a change event into a
per-assessment work list (`assessment_impact`).

### Originality assessment — (c) adaptation, NOT novel

Prior art checked by web search, 2026-12-04:

- **LRMoo / FRBRoo temporal-version pattern** (de Martim,
  arXiv:2506.07853, 2025): component-level versioning, event-centric
  amendment records, point-in-time reconstruction of a legal text.
- **Bitemporal modelling** (Snodgrass & Ahn, 1985): valid time vs
  transaction time — the distinction this engine leans on when a
  version's effective window and its snapshot date disagree.
- **Akoma Ntoso** and **EUR-Lex consolidated versions**: the
  instrument-level versioning practice the package's EU data follows
  (the Omnibus amends the AI Act; EUR-Lex publishes a consolidated
  text).

What is new here is only the *application*: those patterns wired to
this package's own dated data (EU Omnibus, Colorado repeal-and-replace,
IR 8547 draft-to-final) and to its mapping rows, so a change event
produces a reassessment list. The state machine itself is textbook
versioning. No global novelty is claimed.

### Technical specification

- **Inputs.** Version dicts: `req_id`, `version_id`, `framework`,
  `text`, `effective_from`, `effective_to`, `status`,
  `superseded_by`, `snapshot_date`, `source_ref`, `kind`. Change
  events: `event_id`, `kind` (amendment / repeal_replace / phase_in /
  litigation_stay / draft_to_final), `instrument`, `date`, `affected`
  (req ids), `description`, `source_ref`. Mapping rows (CSV shape).
- **Outputs.** `classify_version` → `(state, reason)`; states
  CURRENTLY_REQUIRED / PREVIOUSLY_REQUIRED / SUPERSEDED / REPEALED /
  NOT_YET_EFFECTIVE / PROPOSED_NOT_EFFECTIVE / STAYED. `as_of` →
  per-req `{version_id, state: IN_FORCE | NOT_IN_FORCE,
  nearest_past, nearest_future}`. `diff_versions` → added / removed /
  changed_text / changed_dates / unchanged. `assessment_impact` →
  per-event `{assessments_touched, counts_by_class, assessments:
  [{row_id, class, reason}]}`, classes REASSESS / REVIEW_DATES /
  MONITOR.
- **The instrument-EIF rule (the load-bearing design decision).** A
  version's `effective_from` is the *instrument's* entry into force,
  not the CSV `Effective_Date`, which means different things per
  framework (REGULATORY_INTELLIGENCE.md §5): EU = AI Act entry into
  force 2024-08-01, or Omnibus entry into force 2026-07-27 for the
  three amended articles; CA/CO/NIST = CSV Effective_Date. The CSV
  Effective_Date is preserved as `applies_from`. CSV Status
  "Not yet in effect" → `not_yet_effective`; "Phased" / "Amended" /
  "Current — voluntary guidance" → `in_effect`.
- **Pre-change versions carry change notes, not full pre-change
  texts.** The package holds one snapshot per requirement; the engine
  does not invent pre-change wording. Stated in the module docstring
  and in `run()`'s note.

### Methodology (logical, not mathematical — no probabilities)

`classify_version` applies rules in fixed order: stayed → repealed →
proposed/draft → future `effective_from` → `effective_to` on/before
the reference date (SUPERSEDED if `superseded_by` names a successor,
else PREVIOUSLY_REQUIRED) → otherwise CURRENTLY_REQUIRED. A version
with no dates and status `in_effect` is CURRENTLY_REQUIRED (the
package's NIST rows carry publication dates, not duty dates; the
engine does not invent a window for them).

`as_of` is a window test: `[effective_from, effective_to)` contains
the target date. Proposed/draft versions are never in force. When no
version is in force, the result names `nearest_past` and
`nearest_future` so the gap is explicit, never silently empty.

`assessment_impact` maps event kind × timing to a class: a text
change already in force → REASSESS; a phase-in date → REVIEW_DATES;
a litigation stay → MONITOR; a future-dated text change → MONITOR
("scheduled for …", not REASSESS — the law has not changed yet). An
unknown event kind is watch-listed as MONITOR, never ignored.

### Baseline comparison

Naive baseline: set-difference of requirement ids between two
snapshots (`naive_diff`). On the Omnibus it finds **0 changes**
(the same three requirement ids exist before and after); the engine
finds **3 changed_text** (EU-AIA-ART5, ART6, ART10). The baseline is
blind to text changes by construction — that is the gap the engine
closes, and the comparison is the proof it closes it.

### Real-data results (fact, verified 2026-12-04)

- 102 versioned items (101 requirements + IR 8547): 83
  CURRENTLY_REQUIRED, 19 NOT_YET_EFFECTIVE (6 CO + 13 CA phased).
  `scheduled_change`: none.
- Omnibus diff: changed_text [ART5, ART6, ART10]; added / removed /
  changed_dates empty. Assessment impact: Omnibus REASSESS **12**
  (ART5 4 + ART6 3 + ART10 5); CO repeal REASSESS **47**; CO stay
  MONITOR **47**; CO-EFF-2027 REVIEW_DATES **47**; EU Annex III 2027
  REVIEW_DATES **76**; IR 8547 touches **0** mapping rows (it is a
  standard, not a mapped requirement).
- `as_of` 2026-07-01: ART10 → pre-Omnibus version IN_FORCE; CO-1701 →
  NOT_IN_FORCE with nearest_past SB 24-205, nearest_future current —
  a genuine gap: neither SB 24-205 (repealed 14 May 2026) nor SB
  26-189 (effective 1 Jan 2027) was in force on 1 July 2026. IR 8547:
  draft in force July 2026, final by December.

### Failure conditions (found during the build, honestly recorded)

1. **The naive baseline first compared different-scope snapshots**
   (all requirements vs three Omnibus ones). Fixed: the comparison
   now uses the same three requirements pre vs post.
2. **`as_of` first returned NOT_IN_FORCE for ART10 at the reference
   date**, because the CSV Effective_Date (2027-12-02, an application
   date) was used as `effective_from`. Fixed by the instrument-EIF
   rule above. This is the bug the rule exists to prevent; the test
   `test_as_of_either_side_of_the_omnibus` pins it.
3. **`requirement_timeline` first returned NO_VERSION_IN_FORCE for
   CO rows.** Fixed with the successor/predecessor fallback (no
   current version → earliest successor's state, else latest
   predecessor's state, else NO_VERSIONS).
4. **Repealed vs previously required are different states.**
   `status == "repealed"` → REPEALED whatever the dates say (rule 2);
   a closed window with no successor and no repeal →
   PREVIOUSLY_REQUIRED (rule 5). The benchmark fixture SYN-A4 was
   first written with status "repealed" and expected
   PREVIOUSLY_REQUIRED; the fixture was corrected, not the engine —
   the engine's rule is the documented one.

### Benchmark methodology

`bench_7A_temporal.json`: synthetic version chains (SYN-A1…A6:
supersession, scheduled change, proposed, repealed/closed-window,
not-yet-effective, draft→final) and four events, with hand-derived
ground truth in the file: version states, timelines, two `as_of`
reconstructions (2026-03-15, 2026-12-04), a diff (changed_text
[SYN-A1, SYN-A6]) and the naive baseline (0 changes), assessment
impacts (E1 REASSESS 2, E2 REVIEW_DATES 1, E3 MONITOR 1, E4 0
touched). Ground truth was derived by hand from the fixture
construction and the module docstring — never copied from engine
output. Synthetic only: it proves the state machine, not real-world
accuracy.

### Reproducible tests

`tests/test_temporal.py`, 24 tests: unit tests for every state, the
timeline fallbacks, `as_of` nearest-version naming, diff separation
of text vs date changes, impact classes (including the future-change
→ MONITOR rule and the unknown-kind watch-list); benchmark tests
asserting the hand-derived ground truth; real-data tests asserting
the numbers above. Run: `python3 -m unittest tests.test_temporal`.

### Known limitations

- One snapshot per requirement: pre-change texts are notes, not
  versions; a diff can say *that* text changed, not always *how*.
- The instrument-EIF rule is a convention for this package's data,
  not a legal rule: a requirement whose CSV Effective_Date is its
  true entry into force in a framework the rule does not cover would
  be mis-dated. The rule is stated in the docstring so a reviewer
  can see exactly where it bites.
- `assessment_impact` reasons on event kind + date only; it does
  not read the amended text, so it cannot say *which* control a
  textual change touches — only that the requirement's rows need
  re-reading.
- STAYED versions are treated as current-but-unenforceable; the
  engine does not model stay scope (the Colorado stay bars
  enforcement of SB 24-205 *or amending legislation* until rulemaking
  completes — the stay event carries that detail, the state machine
  does not).

---

## 7B — Evidence Dependency Intelligence

`algorithms/evidence_dependency.py` · tests
`tests/test_evidence_dependency.py` · benchmark
`benchmarks/datasets/bench_7B_evidence_dependency.json`

### What it does

A typed dependency relation over the schema-v2 graph: Sources →
Claims → Requirements → Controls → Mappings → Algorithms →
Assessments. When an underlying source changes, it names every
downstream conclusion requiring reassessment, split DIRECT (the row
cites the changed source's URL) vs INDIRECT (affected requirement
with a different source, or a shared control with a directly
affected assessment), plus derived results affected and findings for
re-review. It also diagnoses broken chains (requirements with no
source or no mappings, sources with no version, unmodelled edge
types). The graph is read-only input; the module never modifies it.

### Originality assessment — (c) adaptation, NOT novel

Prior art checked by web search, 2026-12-04:

- **Change-impact analysis** (Bohner & Arnold): the standard
  technique of following dependency edges from a changed artefact to
  everything that rests on it.
- **Traceability chains** (requirement → control → evidence): standard
  practice in regulated engineering; the package's own graph schema
  already encodes them.
- **Vendor products** (Taiga Intelligence "New fact → Dependencies →
  Affected products → Reassess"; SentinelX "Bidirectional Regulatory
  Traceability and Dependency Intelligence") do the same job
  commercially.

What is new here is only the *typing*: the dependency rules are
derived from this package's edge types, and several rules REVERSE
the edge direction (a source version SUPPORTS a requirement, so the
requirement depends on the version; an ISO item SATISFIES_PART a
requirement, so the requirement depends on the control; a finding
HAS_FINDING sits on an assessment, so the finding depends on the
assessment). The engine is a reading of the package's own schema,
not a new graph algorithm. No global novelty is claimed.

### Technical specification

- **Inputs.** A graph dict (`nodes` with `id`/`type`/`url`,
  `edges` with `source`/`target`/`type`); mapping rows (CSV shape);
  a changed node id (default: the EUR-Lex consolidated EU AI Act
  source, `source-6602bc7c5c12`).
- **Outputs.** `upstream_chain(node)` → `{node, chain: {id: {hop,
  via, path, layer}}, layers, total}` (raises ValueError on an
  unknown node — a loud failure, never an empty chain for a typo).
  `downstream_impact(node)` → same shape over `depended_by`.
  `reassessment_list(graph, node, mappings)` → `{changed_node,
  changed_url, affected_requirements, direct_assessments,
  indirect_assessments, derived_results, findings_for_rereview,
  counts}`. `broken_chains(graph)` → list of `{kind, node, detail}`.
  `DERIVED_RESULTS`: 19 registered derived results with scopes
  `all_mappings` / `partial_mappings` / `requirement_dates` /
  `graph`.
- **DIRECT vs INDIRECT.** DIRECT means the mapping row's Source_URL
  is the changed source's URL. INDIRECT covers two cases: the
  requirement is affected but the row cites another source (several
  URLs can point at the same document and no canonical source
  registry exists, so a mirror URL reads INDIRECT, not DIRECT), and
  shared-control rows (an unaffected requirement's assessment sharing
  a control with a directly affected assessment — the control's scope
  may have moved). Derived-result affectedness is input-based: it
  says an input row moved, not that the output value moves.

### Methodology

Build a dependency index from the graph edges by the typed rules
(`_depends_on_edges`), then BFS closure over `depends_on`
(upstream) or `depended_by` (downstream), shortest-path hops, layers
by node type (iso_item → "control"). Reassessment resolves the
changed source to the requirements it supports (via its source
versions), then to their assessments, then splits DIRECT/INDIRECT
as above. No probabilities; hops and counts only.

### Baseline comparison

Algorithm 4 blast radius on the same node, change kind "source".
On the EUR-Lex source it reaches **1,587 nodes** (20 confirmed hop
1, 1,567 possible hop 2+) and 387 affected mapping edges. The
engine names **324 reassessment assessments** (90 direct, 234
indirect) + 19 derived results + 0 findings = **343 work items**.
The counts answer different questions and are not expected to
agree: algorithm 4 traverses undirected over all edge types (it
reaches everything through shared frameworks); the engine follows
directed dependency edges only and names the work with reasons.
That difference is the point of the engine, and the comparison is
the proof it is a different question, not a different count of the
same thing.

### Real-data results (fact, verified 2026-12-04)

Changed source: EUR-Lex consolidated text. Upstream total **0** (a
source rests on nothing). Downstream total **110**: 18 requirements,
2 source versions, 90 assessments. Reassessment: direct **90**,
indirect **234** (shared-control), affected total **324**,
unaffected **63**, derived results affected **19/19**, findings for
re-review **0**. Broken chains: **12 issues** — the 6 unmapped
requirements (CA-FEHA-11016, 11016-1, 11016-2, 11017-1, 11072,
CA-SB947-1520), each listed twice (requirement_without_mappings +
requirement_without_source).

### Failure conditions

- **"70 EU mappings" in two comments.** The stale Pass 5 prose
  figure (70) was written into the engine's comments; a direct CSV
  count gives 90. Corrected before the tests were written. The
  engine itself counted correctly — the comments were wrong, which
  is why the tests assert the count.
- **Missing edges make "no demonstrated impact" silent, not
  proven.** A requirement with no DEPENDS_ON edge simply does not
  appear in any downstream set. `broken_chains` exists to surface
  exactly that silence; a clean broken-chains list means the built
  graph's chains are complete by these checks, not that the
  underlying law is complete.
- **Unknown node raises ValueError.** Deliberate: a typo in a node
  id must fail loudly, not return an empty impact list that reads
  as "nothing affected".

### Benchmark methodology

`bench_7B_evidence_dependency.json`: a hand-built 13-node graph
(two sources, one with a version; two requirements; two ISO items;
three assessments; one evidence artifact; one finding) and three
mapping rows, with hand-derived ground truth: upstream chain of
asm-B1-9.1 (total 7 — note the chain includes iso-A.5.1 at hop 2
via the reversed SATISFIES_PART edge: the requirement depends on
every ISO item mapped to it, not only the assessed one);
downstream impact of source-S1 (total 5: 1 source_version, 1
requirement, 2 assessments, 1 finding); reassessment (direct 2,
indirect 1 via shared control 9.1, derived 19/19, findings [f-1],
unaffected 0); broken chains ([source_without_version S2] only);
algorithm 4 baseline hand-counted hop by hop (total 12, confirmed
2, possible 10). Ground truth derived by hand from the fixture
construction and the module docstring — never copied from engine
output. Synthetic only.

### Reproducible tests

`tests/test_evidence_dependency.py`, 12 tests: dependency-index
direction rules (including the three reversals), unknown-node
failure, DIRECT vs shared-control INDIRECT split, benchmark tests
asserting the hand-derived ground truth (including the alg4
hand-count), real-data tests asserting the numbers above. Run:
`python3 -m unittest tests.test_evidence_dependency`.

### Known limitations

- The engine trusts the graph. A wrong edge produces a wrong
  reassessment list with no warning except `broken_chains`, which
  checks structure, not correctness.
- DIRECT depends on URL equality; the package has no canonical
  source registry, so a mirror URL reads INDIRECT. That is honest
  but conservative: some INDIRECT rows are really direct.
- SUPERSEDES and CONFLICTS_WITH edges have zero instances in the
  built graph; if any ever appear, `broken_chains` lists them as
  unmodelled rather than silently ignoring them.
- Derived-result affectedness is input-based only; the engine does
  not recompute any derived result.

---

## 7C — Regulatory Contradiction Resolution

`algorithms/contradiction_resolution.py` · tests
`tests/test_contradiction_resolution.py` · benchmark
`benchmarks/datasets/bench_7C_contradiction_resolution.json`

### What it does

A structured mechanism for resolving apparent contradictions: it
evaluates authority, jurisdiction, scope, effective dates,
supersession and applicability, in a fixed rule order — and it does
NOT automatically treat all contradictions as genuine conflicts.
It builds on the Pass 7 contradiction detector (Phase 1 + Algorithm
A) and on algorithm 6's duty-feature extraction; it does not
duplicate either. It also disposes Phase 1 findings: the six
real-data findings are all `none_strength_substantive_evidence`,
LOW, and all six dispose as NOT_A_CONTRADICTION (a None row naming
what *would* evidence a control is a prose review item, not a
conflict between legal norms).

### Originality assessment — (c) adaptation, NOT novel

Prior art checked by web search, 2026-12-04:

- **lex superior / lex specialis / lex posterior** are established
  legal doctrine (see e.g. Suber, "The Paradox of Self-Amendment"
  §16). The engine applies them in that order; it does not invent
  them.
- **Sufficiency as axiomisation** is proven by Olson, Salas-Damian &
  Forbus, "A Defeasible Deontic Calculus for Resolving Norm
  Conflicts" (DDIC): a small set of priority rules can resolve norm
  conflicts defeasibly. This engine is a deliberately smaller,
  non-defeasible, deterministic version of that idea, scoped to the
  fields this package actually carries.

What is new here is only the *wiring*: the priority rules applied
to algorithm 6's extracted duty features (duty types, record nouns,
actors, modality, retention/deadline values with 80-char contexts)
and to this package's requirement rows, plus the explicit refusal
(UNRESOLVED) when no rule applies. No global novelty is claimed.

### Technical specification

- **Inputs.** Norm dicts: `req_id`, `framework`, `jurisdiction`,
  `authority` (binding_law / regulation / guidance / secondary),
  `effective_from`, `effective_to`, `status`, `scope`,
  `scope_contains`, `supersedes`, `superseded_by`, `conduct`,
  `record_nouns`, `actors`, `modality` (obligation / prohibition),
  `values` (days), `text`, `value_contexts`. Built from requirement
  rows by `norm_from_requirement(row, features)` — authority and
  jurisdiction come from the framework mapping, never from row text.
  Phase 1 findings for `resolve_detector_finding`.
- **Outputs.** `resolve_pair` → `{pair_id, outcome, rule, reason,
  prevailing, chain}`; the chain lists every rule considered with
  whether it fired. Outcomes: RESOLVED_BY_SUPERSESSION,
  NOT_A_CONFLICT_DIFFERENT_CONDUCT, NOT_A_CONFLICT_DIFFERENT_ACTOR,
  SUSPENDED_LITIGATION, SCHEDULED_NOT_CONFLICTING,
  RESOLVED_BY_AUTHORITY, RESOLVED_BY_SCOPE, RESOLVED_BY_RECENCY,
  GENUINE_CONFLICT, NOT_A_CONFLICT_PARALLEL_DUTIES, UNRESOLVED.
  Finding dispositions: NOT_A_CONTRADICTION,
  REVIEW_ITEM_NOT_NORM_CONFLICT, DATA_CONFLICT, NEEDS_ROWS, or a
  pair outcome for cross-row kinds when rows are supplied.
- **Rule order.** 1 supersession → 2 different conduct → 3 different
  actor → 4 stayed → 5 not-yet-effective → 6 authority (lex
  superior, same jurisdiction only) → 7 scope (lex specialis, only
  when `scope_contains` is stated) → 8 recency (lex posterior, same
  jurisdiction only) → 9 GENUINE_CONFLICT (cross-jurisdiction only,
  strict test) → 10 parallel duties → 11 UNRESOLVED (refusal).
- **The strict genuine-conflict test.** Two branches, both
  sentence-level: (a) modalities differ — genuine only when a shared
  record noun is governed by a prohibition sentence on one side AND
  an obligation sentence on the other, where "governs" means the
  noun appears as a whole word within 15 words either side of the
  modal verb; (b) same modality with different numeric values —
  genuine only when the shared noun appears in a value context on
  both sides. Anything else is compatible (cumulative duties).
- **GENUINE_CONFLICT is a candidate for human legal confirmation,
  never a declaration that two laws are legally incompatible.**
  UNRESOLVED means the engine refused to decide.

### Baseline comparison

Naive baseline: every apparent contradiction is a genuine conflict.
On the real data that is **1,002 genuine** (every algorithm 6
class-1/2/3 pair); the resolver finds **0 genuine**. On the
synthetic benchmark it is 13 → 2 (SYN-C9 modality, SYN-C12
numeric). The baseline is the thing the engine exists to replace;
the comparison is the proof it replaces it with something stricter
than a count.

### Real-data results (fact, verified 2026-12-04)

Algorithm 6 counts reproduced exactly: 0 confirmed / 52 potential /
953 apparent / 568 no-conflict. 1,005 pairs resolved:
SCHEDULED_NOT_CONFLICTING **394**, NOT_A_CONFLICT_DIFFERENT_CONDUCT
**273**, NOT_A_CONFLICT_DIFFERENT_ACTOR **208**,
NOT_A_CONFLICT_PARALLEL_DUTIES **130**, GENUINE_CONFLICT **0**,
UNRESOLVED **0**. Phase 1: 6 findings → all NOT_A_CONTRADICTION.
Package supersession pairs: 2 RESOLVED_BY_SUPERSESSION (SB 24-205
→ SB 26-189; pre-Omnibus ART10 → current ART10).

### Failure conditions (found during the build, honestly recorded)

**The 37 → 2 → 0 false-positive episode.** The first run of this
engine against the real data returned 37 GENUINE_CONFLICT — all
false positives. Cause 1: the `is_prohibition` regex fires on any
"may not" in a long summary, and the shared-noun test was loose
(e.g. CA-SB53-1107.1 whistleblower protection vs EU-AIA-ART50
transparency, sharing only the word "disclosure"). First fix:
sentence-level test (the prohibition sentence must name the shared
noun). That gave 2 genuine — still false positives ("material" in
"materially distort" vs "material modifications"; "report" in
unrelated clauses). Second fix: whole-word noun within a 15-word
window of the modal verb. That gave 0 — consistent with algorithm
6's 0 confirmed conflicts. The episode is recorded here because it
is the evidence the strict test is strict enough to trust, and the
boundary it draws (whole-word + proximity) is exactly the place a
future real conflict could be missed. A third failure mode was
found while writing the benchmark: `_sentence_about` searched each
window word separately against the noun regex, so a multi-word noun
("incident logs") could never match and a genuine modality conflict
was invisible. Fixed by joining the window and searching the whole
noun phrase (proximity and whole-word guards unchanged); the test
for SYN-C9 pins it.

### Benchmark methodology

`bench_7C_contradiction_resolution.json`: 13 synthetic norm pairs
P1–P13 exercising every rule in order (supersession, different
conduct, different actor, stayed, scheduled, authority, scope,
recency, genuine modality, parallel duties, unresolved, genuine
numeric, false-modal guard), plus four Phase 1 findings to dispose
(none_strength → NOT_A_CONTRADICTION; partial_strength_total_denial
→ REVIEW_ITEM_NOT_NORM_CONFLICT; duplicate_row → DATA_CONFLICT;
control_incompatible without rows → NEEDS_ROWS). Ground truth
derived by hand from the fixture construction and the ordered rules
— never copied from engine output. Synthetic only: the genuine
cases are constructed to pass the sentence-level test; a synthetic
pass does not prove the resolver judges real legal conflicts.

### Reproducible tests

`tests/test_contradiction_resolution.py`, 20 tests: rule-order
tests (supersession beats recency; authority/recency need the same
jurisdiction; stayed beats everything after supersession;
missing fields refuse rather than guess), genuine-test guards
(whole-word noun, numeric values needing the noun in both
contexts, equal values as parallel duties), finding dispositions,
benchmark tests asserting every pair outcome and the 13 → 2
baseline, real-data tests asserting the numbers above. Run:
`python3 -m unittest tests.test_contradiction_resolution`.

### Known limitations

- The engine reads algorithm 6's extracted features; where the
  extraction is wrong (a missed duty type, a misread actor), the
  resolution inherits the error silently.
- The sentence-level test is lexical, not semantic: "must not
  retain X for more than 3 years" vs "must retain X for 5 years"
  is a genuine conflict by construction, but two sentences can be
  legally incompatible without sharing a record noun, and two
  sentences sharing a noun can be compatible for reasons the text
  does not state (e.g. different purposes). The engine cannot see
  purpose.
- `scope_contains` must be stated: the engine never infers scope
  nesting from text, so a genuinely narrower norm without a stated
  containment link falls through to recency or refusal.
- Same-jurisdiction conflicts with no applicable priority rule
  return UNRESOLVED by design. That is a refusal, not a result;
  the count of UNRESOLVED on real data is 0, which is a property
  of this data (most pairs are cross-jurisdiction or scheduled),
  not a guarantee.
- GENUINE_CONFLICT is a candidate, never a declaration. Nothing in
  this engine is legal advice.

---

## 7D — Confidence Calibration

`algorithms/confidence_calibration.py` · tests
`tests/test_confidence_calibration.py` · benchmark
`benchmarks/datasets/bench_7D_confidence_calibration.json`

### What it does

Evaluates whether confidence scores correspond to actual
correctness, with SEPARATE measurements for six dimensions: source
reliability, mapping confidence, evidence completeness,
applicability confidence, temporal validity, algorithmic certainty.
It does NOT collapse these into a universal compliance score —
`universal_score()` raises ValueError, always, and the refusal is
implemented and tested (mirroring
`source_integrity.propose_substitution`). The universal-mean
baseline is computed only to demonstrate its defect (see below).

### Originality assessment — (c) adaptation, NOT novel

Prior art checked by web search, 2026-12-04:

- **Reliability diagrams, ECE, Brier score** (Brier, 1950) and the
  Murphy decomposition: the standard apparatus for asking whether
  stated confidence matches observed correctness.
- **Proper scoring rules** (Gneiting & Raftery, 2007) and the
  calibration literature's scaling methods (Platt / isotonic /
  temperature scaling): established ML practice for probabilistic
  forecasts.

What is new here is only the *refusal to use the standard apparatus
as-is*: the package has no numeric forecasts — its confidence is
ordinal bands (High / Medium / Low) — so ECE and Brier score are
NOT computed (inventing nominal probabilities for the bands would
be arithmetic on a made-up prior). Instead each dimension gets a
reliability table over labelled items with exact fractions, a
discrimination gap (observed High minus observed Low), and a verdict
(CALIBRATED / OVERCONFIDENT / UNDERCONFIDENT / INSUFFICIENT_DATA),
and a universal score is refused outright. The ordinal adaptation
and the refusal are the contribution; the calibration idea is
textbook. No global novelty is claimed.

### Technical specification

- **Inputs.** Labelled items `{item_id, dimension, band, correct}`
  (`correct` True/False = labelled, None = unlabelled, counted
  separately and never treated as correct or incorrect); mapping
  rows + requirement rows for the real-data measures.
- **Outputs.** `reliability_table(items, dimension)` → `{dimension,
  bands: {High/Medium/Low: {n, n_correct, observed_rate}},
  unlabelled_items, discrimination_gap_high_minus_low, verdict,
  verdict_reason}`. `calibration_report(items)` → one table per
  dimension, no aggregation. `measure_dimensions` → per-requirement
  dimension bands + cross-tabs. `detector_agreement` → agreement
  counts between independent detectors (see below).
  `baseline_universal_mean(per_requirement)` → per-requirement
  means + hidden-failure list (baseline only).
- **Verdict rules.** INSUFFICIENT_DATA when there are no labelled
  items, or fewer than 10 incorrect items in total
  (`MIN_N_PER_BAND = 10` — calibration is a claim about the
  incorrect items; with fewer than 10, no band rate can be
  estimated), or fewer than 10 labelled items in any labelled band.
  Otherwise: CALIBRATED when observed rates are monotone in band
  order; OVERCONFIDENT when the observed High rate is below the
  Medium rate; UNDERCONFIDENT when the observed Low rate is above
  the Medium rate. Rates are exact `Fraction`s, never floats.
- **The real-data labelled proxy.** No correctness ground truth
  exists for real mapping rows. The labelled items are the mapping
  rows with the Phase 1 flag proxy (flagged = incorrect). That is a
  proxy, not correctness — the engine says so in its docstring and
  in `run()`'s note, and the verdict it produces on real data is
  INSUFFICIENT_DATA on all six dimensions, which is the honest
  answer to "is the package's confidence calibrated?": unmeasured.

### Methodology

One reliability table per dimension; never a joint table, never a
mean. The discrimination gap is observed High rate minus observed
Low rate as an exact fraction (None when either band is empty).
`detector_agreement` compares independent detectors on the same
rows as counts only: Phase 1 flagged rows vs the claim-evidence
heuristic's labels, and algorithm D's flagged requirements vs
Confidence bands. Agreement proves two detectors see the same
thing; it does not prove correctness.

### Baseline comparison

The universal-score baseline maps each dimension to a 0–1 score
(source rank 1 → 1.0 stepping down 0.2 per rank; Confidence High →
1.0, Medium → 0.5, Mixed → 0.5; completeness COMPLETE → 1.0,
PARTIAL → 0.5, EMPTY/UNKNOWN → 0.0; applicability SPECIFIC → 1.0,
GENERIC → 0.0; temporal FRESH → 1.0, DUE → 0.5, STALE/UNKNOWN →
0.0) and averages the five scorable dimensions per requirement.
Algorithmic certainty has no per-requirement 0–1 form, so the
baseline omits it entirely — a sixth dimension the single number
cannot even represent. On real data the baseline hides **12**
failures: requirements whose mean sits in the middle band (0.4–0.7)
while at least one dimension is at its worst value (0.0) — e.g.
CA-FEHA-11016* at 0.5 with evidence_completeness and
source_reliability both 0.0; CA-ADMT-7157 and CA-CCPA-CYBER-7124
at 0.7 with applicability 0.0. A single score cannot say which
dimension failed, so it cannot say what to fix. The hidden-failure
count is the baseline's defect, as a number — and the reason the
engine refuses to ship the score.

### Real-data results (fact, verified 2026-12-04)

- All six dimensions **INSUFFICIENT_DATA** (only 6 proxy-flagged
  items; calibration needs ≥10 incorrect). Mapping confidence flag
  rates: High 3/238, Medium 3/149. The monotone appearance (235/238
  vs 146/149) is not a calibration result — the table refuses, and
  the test `test_calibration_is_about_incorrect_items` pins the
  refusal.
- Evidence completeness: COMPLETE for all 88 Partial-covered
  requirements, UNKNOWN for 13 (no Partial rows); no PARTIAL/EMPTY
  on real data (every Partial row has non-empty Evidence_Examples
  — presence only, not sufficiency).
- Temporal validity: all 101 FRESH. Applicability: High band
  GENERIC 10 / SPECIFIC 54; Medium GENERIC 3 / SPECIFIC 28; the 6
  unmapped read SPECIFIC. Source rank: High all rank 1 (64); Medium
  rank 1 (30) + rank 5 (1, CA-AB1405-11549-82, secondary).
- Detector agreement: Phase 1 flagged 6, all "skipped" by the
  heuristic (None rows carry no evidence artifacts — the heuristic
  cannot judge them); heuristic inconsistent total 300; algorithm D
  flagged **93/101** requirements (High-band 62/64, Medium 31/31 —
  Confidence does not separate flagged from unflagged).

### Failure conditions

- **The first reliability_table said CALIBRATED for mapping
  confidence on 235/238 vs 146/149** — monotone but only 6 flagged
  items. Fixed: the table now returns INSUFFICIENT_DATA when total
  incorrect items < 10, because calibration is a claim about
  incorrect items. The fix is the engine's most important behaviour
  on real data, and the test pins it.
- **The underconfident benchmark fixture first used 10 items per
  band** (High 10/10, Medium 5/10, Low 9/10 — 6 incorrect items)
  and correctly returned INSUFFICIENT_DATA. The fixture was rebuilt
  with 20 per band (High 20/20, Medium 10/20, Low 18/20 — 12
  incorrect) so the verdict rules are actually reached. The engine
  was right both times; the fixture was under-powered.
- **A wrong flag field.** `detector_agreement` first read `flagged`
  on algorithm D's output; the field is `low_integrity_flag`
  (composite below the 0.50 threshold). Corrected.
- **ECE and Brier score are not computed, on purpose.** There are
  no numeric forecasts to score. Any ECE/Brier number for this
  package would be an artefact of invented nominal probabilities,
  not a measurement.

### Benchmark methodology

`bench_7D_confidence_calibration.json`: 154 hand-labelled items
across six dimensions, with hand-derived reliability tables for
every verdict — mapping_confidence CALIBRATED (High 9/10, Medium
6/10, Low 2/10, gap 7/10); source_reliability OVERCONFIDENT (High
3/10, Medium 6/10, Low 8/10, gap −1/2); evidence_completeness
INSUFFICIENT_DATA (small bands, 1 incorrect); temporal_validity
INSUFFICIENT_DATA (0 incorrect); applicability_confidence
INSUFFICIENT_DATA (5 unlabelled items only); algorithmic_certainty
UNDERCONFIDENT (High 20/20, Medium 10/20, Low 18/20, gap 1/10) —
plus a per-requirement baseline (SYN-D1…D5, means 1.0 / 0.8 / 0.74 /
0.5 / 0.8) with exactly one hidden failure (SYN-D4, mean 0.5 with
two 0.0 dimensions). All expected values derived by hand from the
fixture construction and the module docstring — never copied from
engine output. Synthetic only: labelled correctness is invented for
the benchmark. A synthetic pass does not prove the package's
confidence is (or is not) calibrated — on real data it is
unmeasured.

### Reproducible tests

`tests/test_confidence_calibration.py`, 16 tests: exact-fraction
rates, unlabelled items never counting as correct, unknown bands
ignored, the incorrect-items refusal, over/underconfident verdicts,
the universal-score refusal (ValueError, always), the baseline
hidden-failure naming, benchmark tests asserting every table and
the baseline means, real-data tests asserting the numbers above.
Run: `python3 -m unittest tests.test_confidence_calibration`.

### Known limitations

- On real data, calibration is unmeasured. The engine's headline
  result is a refusal, and that refusal is the deliverable: any
  claim that the package's confidence "is calibrated" would be
  unsupported.
- The Phase 1 flag proxy is not correctness. A flagged row is a
  row the detector found odd; an unflagged row is not a correct
  row. The tables built on the proxy inherit that weakness, which
  is why the verdict is INSUFFICIENT_DATA rather than a verdict
  built on the proxy.
- `MIN_N_PER_BAND = 10` is a stated convention, not a statistical
  result. With 10 incorrect items the band rates are still noisy;
  the threshold buys honesty about the current data (6 flags), not
  precision at 10.
- The six dimensions are measured separately by design; the engine
  offers no way to say "overall confidence is X", because no such
  statement is supported. If a consumer needs one number, they
  need a different engine and a correctness ground truth first.
- ECE / Brier / proper scoring rules are inapplicable until the
  package carries numeric forecasts. Do not add them by inventing
  nominals for the bands.

---

## Cross-engine notes

- **Shared real-data anchors.** The same package facts anchor all
  four engines: 387 mappings (326 Partial / 61 None), 101
  requirements, Confidence High 238 / Medium 149, the 6 Phase 1
  findings (all None rows), the 6 unmapped requirements, the EUR-Lex
  consolidated source, the Omnibus, SB 26-189, IR 8547. Where two
  engines touch the same fact they agree because they read the same
  CSVs (e.g. engine C reproduces algorithm 6's counts exactly;
  engine B's broken chains are the same 6 requirements engine D
  reports as UNKNOWN completeness).
- **Harness wiring is the parent's integration job.** The four
  benchmark datasets are standalone JSON files loaded by the tests
  via `benchmarks/benchutil.load_bench_dataset`, following the
  D/E/F convention (benchutil docstring). `benchmarks/harness.py`
  and `benchmarks/datasets.py` were not modified; wiring 7A–7D
  into the harness belongs to the integration pass.
- **What was corrected during the build (all in new files).**
  Engine A: naive-baseline scope, the instrument-EIF rule, the
  timeline fallback. Engine B: the "70 EU mappings" comments.
  Engine C: the sentence-level genuine test (twice) and the
  multi-word-noun window search. Engine D: the incorrect-items
  floor, the `low_integrity_flag` field, the underconfident
  fixture size. None of these touched an existing algorithm file.
- **Verification (2026-12-04).** New tests: 72 (24 + 12 + 20 +
  16), all passing. Benchmark harness: 45 PASS / 0 FAIL / 1
  INCONCLUSIVE (baseline unchanged). PQC validation: 66/66 passing.
  Full unit suite and `scripts/verify_pass4.py` were run; see
  `PASS72_CHANGES_PHASE7A.md` for the concurrent-work caveats on
  those two (the working copy is shared with other Phase 7 workers
  and the suite count moves between runs; the failures observed
  are in files this phase never touched).
