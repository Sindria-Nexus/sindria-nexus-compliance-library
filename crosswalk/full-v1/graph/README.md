# Knowledge graph — Sindria Nexus crosswalk (Pass 7, schema v2)

The foundation the other Pass 6 parts build on: the Pass 5 crosswalk
(101 requirements, 367 evaluated pairs, 69 ISO/IEC 42001 items, 72 NIST
AI RMF subcategories) as a formal, provenance-carrying directed graph.

Pass 7 (schema v2, see `graph/MIGRATION.md`) adds four node types and
four edge types — assessments, responsible parties, change events, and
contradiction-detector findings — all derived from data the package
already holds. No v1 node or edge changed meaning; every v1 node and
edge is byte-identical in the v2 build (verified programmatically; see
"Backward compatibility" below).

> **NOT YET ATTORNEY-REVIEWED.** This is a public crosswalk, not legal
> advice. The graph adds structure to the Pass 5 data; it adds no legal
> conclusions. Every edge traces to a CSV row or a named
> triage/methodology statement — see "Grounding rules" below.

## Build & use

```bash
# from the package root
python3 -m graph.build                  # build + validate + export
python3 scripts/build_graph.py          # same, thin wrapper
python3 -m graph.engine --impact CA-SB53-22757-12
python3 -m graph.engine --validate --cycles --orphans
python3 -m graph.engine --propagate iso-9.1 --json
python3 -m graph.engine --integrity --conflicts --uncertainty
python3 -m graph.engine --dependencies CA-SB53-22757-12 --direction downstream
python3 -m graph.engine --subrequirements NIST-GOVERN-1-3-4
python3 -m graph.engine --provenance-chain CA-SB53-22757-12
python3 -m unittest tests.test_graph -v  # 102 tests
```

Python 3, standard library only, no network. Outputs (deliberate
deliverables): `graph/graph.json` (node-link JSON) and
`graph/graph.graphml` (GraphML, string-typed attributes). Both round-trip
through `graph.load_graph()`.

## Graph version & determinism

`meta.graph_version` is `"6.0.0+<build_date>+<source_sha256>"`, e.g.
`6.0.0+2026-12-01+6c186f12…`. The build date is the **maximum
Snapshot_Date across the eight source CSVs** (2026-12-01), not the clock
date — chosen so the same input always produces byte-identical outputs
(two builds on different days are identical; verified by test). The
SHA-256 is over the concatenated bytes of the eight CSVs in fixed order
(CA, EU, NIST, CO; requirements then mappings). The actual run date is
printed to stdout only and never written into the outputs.

`meta.schema_version` is `"2"` (Pass 7). The package graph version
stays `6.0.0` because the underlying CSV data is unchanged — schema v2
is a schema change, not a re-release of the data. The graph version
string is therefore identical between the v1 and v2 builds
(`6.0.0+2026-12-04+8e7eeda3…`); see `graph/MIGRATION.md`.

## Schema

Node types (see `graph/schema.py` for required attributes per type):

| Node type | Count | Meaning / construction |
|---|---|---|
| `framework` | 4 | California, EU AI Act, NIST AI RMF, Colorado. |
| `jurisdiction` | 4 | California, Colorado, European Union, United States. |
| `requirement` | 101 | One per requirements-CSV row; id is the `Req_ID`. |
| `iso_item` | 69 | One per distinct `Control_ID` (31 `kind="clause"`, 38 `kind="annex_a"`). |
| `nist_subcategory` | 72 | One per AI RMF Core subcategory (GOVERN 19 / MAP 18 / MEASURE 22 / MANAGE 13), parsed from NIST `Req_ID` ranges exactly as `scripts/audit_nist72.py` does. |
| `source` | 13 | One per distinct `Source_URL`. Identity is the URL (see "Known limits"). |
| `source_version` | 14 | One per (`Source_URL`, `Snapshot_Date`) pair. The 14th is the EUR-Lex consolidated text as re-read 4 Dec 2026 (Pass 6, M-3). |
| `evidence_artifact` | 741 | Derived from `Evidence_Examples` text of Partial mappings only (rule `evidence_examples_split`: split on `;`, strip, dedupe by normalised text). `derived=true`. |
| `obligation` | 101 | The duty a requirement states (one per requirement row: `Plain_Summary` + `Theme` + `Applies_To`). The requirement node is the citable row; the obligation node is the duty content. |
| `enforcement_event` | 15 | One per open triage item (6 CA + 5 CO + 3 EU + 1 NIST). `kind`: litigation / pending_rules / verification_gap / guidance_gap / revision_watch. |
| `effective_date` | 11 | One per distinct `Effective_Date` value. |
| `assessment` *(v2)* | 387 | One per mapping row: the evaluated (requirement × ISO item) pair as a first-class node. Carries verdict, confidence, Gap, Rationale, Evidence_Examples, source, reviewer. The mapping edge remains the authoritative verdict carrier. |
| `responsible_party` *(v2)* | 41 | One per distinct `Applies_To` value: the organisational class a requirement's duty falls on, copied verbatim (no normalisation or merging). |
| `change_event` *(v2)* | 9 | One per triage open item with a `trigger_date`: a dated future regulatory event (court deadline, rules filing, guidance re-check). Derived from `schema.CHANGE_EVENTS`. |
| `finding` *(v2)* | 6 | One per Phase 1 contradiction-detector finding on the 387 mapping rows. REVIEW ITEMS, not errors: the node records detector, kind, quoted sentence, and its assessment. |
| **Total** | **1588** | |

Edge types — each with its defined meaning (the full one-sentence
definitions live in `graph/schema.py: EDGE_MEANINGS`):

| Edge type | Count | Meaning (A → B) | Grounded in |
|---|---|---|---|
| `SATISFIES_PART` | 326 | The ISO item partially satisfies the requirement; the Gap states what remains. | One per Partial mapping row. |
| `EVALUATED_NO_MAPPING` | 61 | The ISO item was evaluated against the requirement and does not help at all — an evaluated non-mapping, not missing data. | One per None mapping row. Never called `SATISFIES_PART`; never dropped. |
| `SUPPORTS` | 97 | The source version lends support to the requirement text as read on the snapshot date. | One per distinct (requirement, source version) pair. |
| `DEPENDS_ON` | 99 | The source node cannot be established without the target node. | 95 requirement → source + 4 framework → jurisdiction. |
| `DERIVED_FROM` | 297 | The source node was derived from the target node. | 101 req → obligation, 101 req → framework, 72 req → NIST subcategory, 14 source version → source, **9 change event → enforcement event (v2)**. |
| `SUPERSEDES` | 0 | The source node replaces the target node as the operative version/text. | None in this build: no supersession is recorded in the Pass 5 data. Defined for future passes (e.g. a revised AI RMF would supersede AI RMF 1.0). |
| `CONFLICTS_WITH` | 0 | The source node imposes a duty incompatible with the target node's duty. | None in this build: Algorithm 6 (Obligation Collision Detection) screened all cross-framework pairs and found 0 confirmed textual conflicts. The edge type is defined for future confirmed findings; classes 2–3 are review queues, not findings of law. **The 6 Phase 1 lexical contradiction findings are review items, not confirmed conflicts — they mint `finding` nodes, not `CONFLICTS_WITH` edges.** |
| `APPLIES_FROM` | 101 | The requirement's duty applies from the target date. | One per requirement row. |
| `EVIDENCED_BY` | 811 | The requirement's partial coverage is evidenced by the target artifact. | One per distinct (requirement, artifact) pair from Partial mappings (857 mentions → 811 distinct pairs). |
| `REQUIRES_REVIEW` | 89 | The requirement requires expert review because of the target open item. | Per the open-item attribution table below. |
| `AFFECTED_BY` | 15 | The framework is affected by the target open item. | One per open item → its framework. |
| `ASSESSMENT_OF` *(v2)* | 774 | The assessment evaluates the target: its requirement or its ISO item. | 2 per assessment (387 × 2). |
| `APPLIES_TO` *(v2)* | 101 | The requirement's duty applies to the target organisational class. | 1 per requirement → its `responsible_party` node. |
| `AFFECTS` *(v2)* | 64 | The change event affects the target requirement. | Per change event, its enforcement event's attributed requirements (2+4+4+2+3+1+6+5+37). |
| `HAS_FINDING` *(v2)* | 6 | The assessment carries the target review finding. | 1 per finding node. |
| **Total** | **2841** | | |

**Counts reconciled in the build (fail loudly on mismatch):**
101 requirement nodes; 387 mapping edges (326 + 61); 69 iso_item nodes
(31 + 38); 72 nist_subcategory nodes (19/18/22/13); per-framework
40/123, 18/90, 37/127, 6/47; confidence 238 High / 149 Medium; zero
duplicate (`Control_ID`, `Req_ID`) pairs; every mapping `Req_ID` exists;
zero Full strengths (a Full in the source data fails the build — no
Partial→Full conversion is ever performed here). Schema v2 additions,
also reconciled: 387 assessment nodes (one per mapping row, each with
exactly 2 `ASSESSMENT_OF` edges); 41 responsible_party nodes (distinct
`Applies_To` values, one `APPLIES_TO` edge per requirement); 9
change_event nodes (triage items with a `trigger_date`, 64 `AFFECTS`
edges); 6 finding nodes (Phase 1 detector findings, one `HAS_FINDING`
edge each). Totals: 1588 nodes, 2841 edges.

## Grounding rules

1. **No invented legal facts.** Every edge traces to a CSV row or a
   named triage/methodology statement. `SUPERSEDES` and `CONFLICTS_WITH`
   have zero edges rather than invented ones.
2. **Provenance on everything.** Every node and edge carries
   `provenance: {source_file, ref}` (file + row/line reference); every
   edge also carries `evidence` (the mapping row id, or
   `derived: <rule name>` + grounding).
3. **None pairs are first-class.** The 59 None rows become
   `EVALUATED_NO_MAPPING` edges carrying the Gap text; they are never
   dropped and never relabelled.
4. **Artifacts only from Partial rows.** `Evidence_Examples` on None
   rows states that no artefact exists (or names only the control-side
   record), so no artifact nodes are minted from None rows. The 711
   artifact nodes come from the 308 Partial rows (822 `;`-separated
   mentions → 711 distinct texts).
5. **Triage docs are not parsed.** The open-item attribution table lives
   in `graph/schema.py` (`OPEN_ITEMS`) so the attribution is reviewable
   in one place; triage files are cited as provenance, not scraped.
6. **Assessments mirror mapping rows, they do not re-rate them.** An
   assessment node copies its row's verdict, confidence, Gap,
   Rationale, and Evidence_Examples verbatim; the mapping edge remains
   the authoritative verdict carrier. `reviewer` / `last_reviewed` are
   empty on the 359 unreviewed rows — empty means "not yet reviewed",
   never a hidden reviewer.
7. **Findings are review items, not verdicts.** A `finding` node records
   a lexical flag from the Phase 1 detector (all 6 current findings are
   `none_strength_substantive_evidence`). No finding changes a verdict,
   and no finding mints a `CONFLICTS_WITH` edge.
8. **Responsible parties are not normalised.** One node per distinct
   `Applies_To` string, copied verbatim; two differently-worded strings
   that describe the same class stay two nodes rather than being merged
   on a judgement call.

## Open-item attribution (REQUIRES_REVIEW, 89 edges)

Attribution rule: the framework data dictionary's explicit
per-requirement row counts where they exist, otherwise the triage row's
own scoping text. Where `REGULATORY_INTELLIGENCE.md`'s WATCH_ITEMS
blast radius disagrees with the data dictionary, the data dictionary
wins (see "Discrepancies" below).

| Event | Requirements | Edges |
|---|---|---|
| CA-U-05 (Ninth Circuit No. 26-1591) | CA-AB2013-3111 | 1 |
| CA-U-06 (§7157/§7124 portals) | CA-ADMT-7157, CA-CCPA-CYBER-7124 | 2 |
| CA-U-08 (AG §22757.3(c) mechanism) | CA-SB942-22757-3 | 1 |
| CA-U-09 (Lab. Code §§1520–1526.7 display) | all 4 SB 947 requirements (incl. unmapped CA-SB947-1520, which the item's own text covers) | 4 |
| CA-U-10 (Labor Commissioner guidance, SB 947) | all 4 SB 947 requirements | 4 |
| CA-U-11 (Gov. Code §§8898 / §§11549.80–86) | CA-SB813-8898, CA-AB1405-11549-82 | 2 |
| CO-U-01 (AG rules not final) | CO-1701, CO-1704, CO-1705 | 3 |
| CO-U-02 (enforcement stay / PI motion) | CO-1706 | 1 |
| CO-U-03 ($20,000 figure, codified read outstanding) | CO-1706 (the figure sits in that row's Notes) | 1 |
| CO-U-04 (adopted rules text not read) | CO-1701, CO-1704, CO-1705 | 3 |
| CO-U-05 (stay: 14-day bar / 28-day clock / PI filed) | all 6 CO requirements (the stay bars enforcement of the act as a whole) | 6 |
| EU-U-01 (consolidated text ≠ OJ text) | all 18 EU requirements | 18 |
| EU-U-02 (EN 18286 text not read) | EU-AIA-ART17 only — the only requirement row whose Notes name EN 18286 (Art. 40 presumption) | 1 |
| EU-U-05 (Commission deliverables) | EU-AIA-ART6, ART11, ART27, ART53, ART72 | 5 |
| N-02 (AI RMF revision watch) | all 37 NIST requirements | 37 |

Audit-only items from `INDEPENDENT_AUDIT_REPORT.md` §4 (AB 1405
§11549.83.5 read, CA-SB942-22757-4-1 Effective_Date, the three mapping
questions U-7/U-8/U-9) are **not** enforcement_event nodes: the spec
scopes that node type to triage open items.

## Engine semantics (for the algorithm agents)

* **The built graph is a DAG** — `detect_cycles()` returns 0 cycles.
  Cycles can only enter via future data (e.g. a `SUPERSEDES` pair or a
  `CONFLICTS_WITH` pair); the detector is exercised on synthetic cyclic
  graphs in the tests.
* **`impact(node, max_depth=2)` defaults to the mapping subgraph**
  (`SATISFIES_PART` + `EVALUATED_NO_MAPPING`) and reproduces
  `REGULATORY_INTELLIGENCE.md` §9 exactly: `impact(CA-SB53-22757-12)`
  gives 31 ISO items at hop 1 and 65 other requirements at hop 2 (66
  including itself — the script's figure; this report counts the node
  itself at hop 0, so hop-2 requirements are 65). Partial-only:
  26 controls, 60 other requirements (61 incl. self). Pass
  `edge_types=None` for the full graph (at depth 2 that reaches 188
  nodes for CA-SB53-22757-12, including 91 requirements via the shared
  framework/source/artifact links).
* **`propagate(changed_ids)`** is the conservative re-check set:
  undirected BFS over all edge types, unlimited depth, `{node: hop}`.
  Note it is deliberately broad — from `iso-9.1` it reaches all 1588
  nodes, because the graph is fully connected through shared frameworks,
  sources, and artifacts. Use `impact()` with mapping edge types for the
  tight blast radius, `propagate()` for the "what could possibly need a
  look" set.
* **Dependency analysis** (`dependency_analysis()`, `DEPENDENCY_EDGE_TYPES`
  = DEPENDS_ON, DERIVED_FROM, ASSESSMENT_OF): directed traversal.
  Upstream is what a node depends on; downstream is what depends on it.
  E.g. downstream of `CA-SB53-22757-12` is its 31 assessments; downstream
  of `iso-9.1` is its 15 assessments. The mapping subgraph is NOT a
  dependency relation, so `impact()` (not dependency analysis) is the
  tool for requirement↔ISO-item reachability.
* **Subrequirements** (`subrequirements()`): the NIST subcategory nodes
  a requirement groups via DERIVED_FROM (e.g. `NIST-GOVERN-1-3-4` →
  `nist-GOVERN-1.3`, `nist-GOVERN-1.4`). Non-NIST requirements return
  `[]` — no subrequirement nodes are invented where the data has no
  finer split.
* **Conflict detection** (`detect_conflicts()`): re-runs the Phase 1
  Gap/Strength Contradiction Detector read-only over the assessment
  nodes (no CSV access needed) and returns each finding with its
  assessment and finding-node ids. Current result: 6 findings, all
  `none_strength_substantive_evidence`. Findings are review items;
  `CONFLICTS_WITH` stays at 0 edges.
* **Provenance chain** (`provenance_chain()`): upstream walk over
  DERIVED_FROM / DEPENDS_ON / SUPPORTS / ASSESSMENT_OF from a node back
  to the sources its content rests on (e.g. `CA-SB53-22757-12` → 5
  nodes, 1 source). `provenance_summary()` gives per-source_file
  node/edge counts (0 missing in the built graph).
* **Uncertainty** (`uncertainty_summary()`, `impact_with_uncertainty()`):
  confidence distribution of mapping edges (238 High / 149 Medium;
  Medium share 0.385) and assessments; requirements partition into
  all-High (64), all-Medium (31), mixed (0), unmapped (6 by-design).
  `impact_with_uncertainty("CA-SB53-22757-12")` adds hop-1 Medium/High
  edge lists (0 / 31) and hop-2 all-Medium requirements (22). Confidence
  is a diligence marker, not a re-rating of correctness.
* **Integrity** (`check_integrity()`): one structured report over
  validation, cycles, orphans, provenance coverage, v2 counts, and the
  v2 structural rules (2 `ASSESSMENT_OF` per assessment, 1 `APPLIES_TO`
  per requirement, 1 `HAS_FINDING` per finding, detector recomputation
  matches). `ok` is True only when every check passes; the built graph
  reports OK (schema v2).
* **Orphans.** No node has degree 0. The six intentionally unmapped
  California requirements (five FEHA rows + CA-SB947-1520) have no
  mapping edges **by design**; `find_orphans()` reports them under
  `by_design`, never as errors. Any other requirement without a mapping
  edge is reported under `unexpected_mapping_orphans` and fails the
  build.
* **Validation** (`validate()`): unknown node/edge types, dangling
  references, duplicate nodes/edges, self-loops, missing required
  attributes, missing provenance/evidence, disallowed
  (source type, edge type, target type) triples.

## Interface for algorithm code

See `graph/INTERFACE.md` — the exact public API (`build_graph()`,
`load_graph()`, `validate()`, `impact()`, `propagate()`,
`detect_cycles()`, `find_orphans()`, `export_json()`,
`export_graphml()`) with signatures. Import from the package root:
`from graph import build_graph, impact, ...`.

## Discrepancies (data dictionary vs REGULATORY_INTELLIGENCE.md)

Two WATCH_ITEMS blast radii disagree with the data dictionaries, and the
graph follows the dictionaries:

* **CA-U-05**: WATCH_ITEMS says blast radius 7, "bears on the 7 SB 53
  requirements". The CA data dictionary attributes the 12 Medium rows to
  **CA-AB2013-3111** (one requirement; U-05 is the Ninth Circuit appeal
  against AB 2013, not SB 53). The graph links CA-U-05 to CA-AB2013-3111
  only.
* **CO-U-03**: WATCH_ITEMS says blast radius 6 (whole act). The CO
  triage scopes the $20,000 figure to the Notes of **CO-SB26189-1706**,
  and the CO data dictionary agrees. The graph links CO-U-03 to
  CO-SB26189-1706 only. (CO-U-05, the stay itself, does link to all 6.)

## Known limits

* **Source identity is the URL.** Several URLs point at the same
  document (e.g. the SB 53 bill-text URL serves many sections); there is
  no canonical source registry in the Pass 5 data (see
  REGULATORY_INTELLIGENCE.md, "Dependency Graph (source concentration)"),
  so one `source` node per distinct URL is the honest construction.
* **`Effective_Date` means different things per framework** (CA: duty
  bites; EU: earliest application; CO: statute effective; NIST:
  publication date). `APPLIES_FROM` edges compare dates, not duties;
  the `effective_date` node carries that caveat in `meaning_note`.
* **`obligation` is 1:1 with `requirement`.** Themes are also 1:1 with
  requirements in this package (101 distinct (framework, theme) pairs),
  so no coarser grouping exists in the data; the split exists so
  algorithm code can address "the duty" separately from "the citable
  row".
* **High confidence is diligence, not correctness** (README,
  INDEPENDENT_AUDIT_REPORT.md §7). The graph carries `confidence` on
  mapping edges but no algorithm here re-rates it.

## Backward compatibility (schema v2)

* **Node-link structure unchanged.** `graph.json` / `graph.graphml`
  keep the `{"nodes": [...], "edges": [...], "meta": {...}}` shape;
  every node still carries `id` / `type` / `label` / `provenance` and
  every edge `id` / `source` / `target` / `type` / `provenance` /
  `evidence`.
* **All v1 nodes and edges preserved byte-identically.** Verified
  programmatically against the v1 deliverables: all 1,145 v1 nodes and
  all 1,887 v1 edges (excluding the positional edge `id`) are identical
  in the v2 build. The only change to an existing edge type is
  `DERIVED_FROM` growing 288 → 297 (9 new change-event edges); no v1
  `DERIVED_FROM` edge changed.
* **Existing node/edge types keep their meanings.** No v1 type was
  renamed, re-typed, or re-scoped. New types are purely additive.
* **Edge ids are NOT stable across schema versions.** Edge `id`s
  (`eNNNNN`) are assigned after the deterministic sort, so inserting
  new edges renumbers later ones. Consumers must key on
  `(source, type, target)`, never on the edge id. Node ids ARE stable
  (all v1 node ids are unchanged; new node ids follow the documented
  patterns in `graph/INTERFACE.md`).
* **`meta.graph_version` is unchanged** (`6.0.0+2026-12-04+8e7eeda3…`):
  the CSV bytes are identical, so the version string is identical.
  Consumers that branch on the schema should read the new
  `meta.schema_version` (`"2"`).
* **Build dependency added.** `graph.build` now loads
  `algorithms/contradiction.py` read-only (by file path, to avoid the
  `algorithms` → `graph` import cycle) to mint `finding` nodes. A
  package without that file fails the build loudly instead of silently
  producing a graph without findings.

## Files

| File | What it is |
|---|---|
| `graph/__init__.py` | Lazy public-API exports. |
| `graph/schema.py` | Node/edge types, meanings, required attrs, allowed triples, expected counts, by-design orphans, open-item attribution table. |
| `graph/build.py` | CSV → graph construction, reconciliation, manifest, CLI (`python3 -m graph.build`). |
| `graph/engine.py` | Validation, traversal, impact, propagation, cycles, orphans, provenance, CLI (`python3 -m graph.engine …`). |
| `graph/export.py` | JSON + GraphML export and loading (round-trip). |
| `graph/graph.json` | Built graph (node-link JSON, deterministic). |
| `graph/graph.graphml` | Built graph (GraphML, string-typed attributes). |
| `graph/README.md` | This file. |
| `graph/INTERFACE.md` | Public API contract for algorithm agents. |
| `graph/MIGRATION.md` | Schema v1 → v2 change log and consumer migration guide. |
| `scripts/build_graph.py` | Thin wrapper for the package script layout. |
| `tests/test_graph.py` | 102 stdlib-unittest tests (see below). |

## Tests

102 tests, all passing (`python3 -m unittest tests.test_graph -v`,
exit 0): schema validation, traversal, impact (incl. exact reproduction
of the REGULATORY_INTELLIGENCE §9 figures), cycle detection (synthetic
cyclic graph), orphan detection (incl. the 6 by-design orphans),
provenance, JSON + GraphML round-trip, determinism (build twice →
identical bytes, and identical to the shipped deliverables), and
adversarial cases: missing requirement ID, duplicate mapping edge,
missing requirement-row ID, Full strength rejected, self-loop, dangling
edge reference, unknown types, missing attribute, disallowed triple.
Pass 7 adds 55 tests: v2 counts, assessment / responsible-party /
change-event / finding nodes and edges, conflict detection (detector
re-run matches the 6 finding nodes), dependency analysis (upstream /
downstream / depth limit), subrequirements, provenance chain and
summary, uncertainty summary and impact-with-uncertainty, integrity
checks (incl. four tamper cases that must fail), backward compatibility
(v1 node/edge types and counts, node-link structure, GraphML round-trip,
edge-id density), and CLI coverage for the new engine flags.
