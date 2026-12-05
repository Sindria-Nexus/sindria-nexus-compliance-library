# Schema migration: v1 (Pass 6) → v2 (Pass 7)

## Summary

Schema v2 is **additive only**. No v1 node type, edge type, attribute,
or meaning changed. The node-link JSON / GraphML structure is
unchanged, and every v1 node and edge is preserved byte-identically in
the v2 build (verified programmatically: all 1,145 v1 nodes and all
1,887 v1 edges, excluding the positional edge `id`, are identical).
The package graph version string is unchanged
(`6.0.0+2026-12-04+8e7eeda3…`) because the underlying CSV data is
unchanged; the schema version is carried separately in
`meta.schema_version` (`"1"` was implicit in v1; v2 writes `"2"`).

**Headline counts:** 1,145 nodes / 1,887 edges (v1) → **1,588 nodes /
2,841 edges (v2)**. Requirement / mapping / ISO / NIST counts are
unchanged (101 / 387 / 69 / 72).

## What changed

### New node types (4)

| Node type | Count | Id pattern | Grounded in |
|---|---|---|---|
| `assessment` | 387 | `assess-<sha256(Control_ID\|Req_ID)[:12]>` | One per mapping row. Copies the row's verdict, confidence, Gap, Rationale, Evidence_Examples, source, reviewer verbatim; the mapping edge remains the authoritative verdict carrier. `reviewer` / `last_reviewed` are empty on the 359 unreviewed rows — empty means "not yet reviewed". |
| `responsible_party` | 41 | `party-<sha256(normalised Applies_To)[:12]>` | One per distinct `Applies_To` value across the 101 requirement rows, copied verbatim. No normalisation or merging: two differently-worded strings stay two nodes. |
| `change_event` | 9 | `chg-<triage item id>` | One per `OPEN_ITEMS` row with a `trigger_date` (derived table `schema.CHANGE_EVENTS`): CA-U-06, CA-U-09, CA-U-10, CA-U-11, CO-U-01, CO-U-02, CO-U-05, EU-U-05, N-02. |
| `finding` | 6 | `finding-<sha256(row_id\|kind)[:12]>` | One per finding of the Phase 1 Gap/Strength Contradiction Detector (`algorithms/contradiction.py`, run read-only over the 387 mapping rows). All 6 are `none_strength_substantive_evidence`. REVIEW ITEMS, not errors and not legal conclusions. |

### New edge types (4, plus 9 edges on an existing type)

| Edge type | Count | Meaning (A → B) | Grounded in |
|---|---|---|---|
| `ASSESSMENT_OF` | 774 | The assessment evaluates the target: its requirement or its ISO item. | 2 per assessment (387 × 2). |
| `APPLIES_TO` | 101 | The requirement's duty applies to the target organisational class. | 1 per requirement → its `responsible_party`. |
| `AFFECTS` | 64 | The change event affects the target requirement. | Per change event, its enforcement event's attributed requirements (2+4+4+2+3+1+6+5+37). |
| `HAS_FINDING` | 6 | The assessment carries the target review finding. | 1 per finding node. |
| `DERIVED_FROM` (existing) | 297 (was 288) | The source node was derived from the target node. | +9 change event → enforcement event edges. No v1 `DERIVED_FROM` edge changed. |

### Subrequirements

No new node type was minted for subrequirements: the `nist_subcategory`
nodes (72) already ARE the graph's subrequirements — a NIST requirement
groups its subcategories via `DERIVED_FROM`. The new
`graph.engine.subrequirements(requirement_id)` helper exposes that
grouping directly (e.g. `NIST-GOVERN-1-3-4` → `nist-GOVERN-1.3`,
`nist-GOVERN-1.4`). Non-NIST requirements return `[]`: no
subrequirement nodes are invented where the source data has no finer
split.

### New engine functions

| Function | What it does |
|---|---|
| `detect_conflicts(graph)` | Re-runs the Phase 1 contradiction detector read-only over the assessment nodes (no CSV access); returns findings with assessment + finding-node ids. Mints no `CONFLICTS_WITH` edge. |
| `dependency_analysis(graph, node_id, direction, max_depth)` | Directed traversal over `DEPENDENCY_EDGE_TYPES` (DEPENDS_ON, DERIVED_FROM, ASSESSMENT_OF). Upstream = what the node depends on; downstream = what depends on it. |
| `subrequirements(graph, requirement_id)` | NIST subcategory nodes grouped under a requirement. |
| `provenance_chain(graph, node_id, max_depth)` | Upstream walk over DERIVED_FROM / DEPENDS_ON / SUPPORTS / ASSESSMENT_OF back to the sources a node's content rests on. |
| `provenance_summary(graph)` | Per-`source_file` node/edge counts + missing-provenance counts. |
| `uncertainty_summary(graph)` | Confidence distribution of mapping edges and assessments; requirement partition (all-High 64 / all-Medium 31 / mixed 0 / unmapped 6); findings by kind; Medium share 0.385. |
| `impact_with_uncertainty(graph, node_id, ...)` | `impact()` plus hop-1 Medium/High edge lists and hop-2 all-/any-Medium requirement lists. |
| `check_integrity(graph)` | One structured report: validation, cycles, orphans, provenance coverage, v2 counts, and the v2 structural rules. `ok` is True only when every check passes. |

### New constants (`graph/schema.py`)

* `SCHEMA_VERSION = "2"` (also exported from `graph` and written to
  `meta["schema_version"]`). `GRAPH_VERSION` stays `"6.0.0"`.
* `EXPECTED_V2` — v2 reconciliation counts (nodes 1588, edges 2841,
  per-type counts). Asserted by the build; any mismatch fails loudly.
* `CHANGE_EVENTS` — derived list of `OPEN_ITEMS` rows with a
  `trigger_date` (9 items). Not a second table: editing `OPEN_ITEMS`
  changes this list, and the build reconciles the count.
* `DEPENDENCY_EDGE_TYPES` (`DEPENDS_ON`, `DERIVED_FROM`,
  `ASSESSMENT_OF`) and `PROVENANCE_EDGE_TYPES` (`DERIVED_FROM`,
  `DEPENDS_ON`, `SUPPORTS`, `ASSESSMENT_OF`).

### New build dependency

`graph.build` now loads `algorithms/contradiction.py` **read-only, by
file path** (not as a package import — importing `algorithms` would
execute its `__init__`, which imports modules that themselves import
`graph`). The detector module is stdlib-only, so loading the single
file is equivalent and side-effect free. A package without that file
fails the build loudly instead of silently producing a graph without
findings. CSV-level reconciliation failures still raise first, so a
bad CSV reports as the CSV defect, not as a missing detector.

## What stayed compatible

* **Node-link shape.** `graph.json` / `graph.graphml` keep the
  `{"nodes": [...], "edges": [...], "meta": {...}}` shape. Every node
  still carries `id` / `type` / `label` / `provenance`; every edge
  `id` / `source` / `target` / `type` / `provenance` / `evidence`.
* **All v1 types keep their meanings.** No v1 node or edge type was
  renamed, re-typed, or re-scoped. `SUPERSEDES` and `CONFLICTS_WITH`
  remain at 0 edges.
* **All v1 node ids are unchanged.** New node ids follow the patterns
  in the table above and in `graph/INTERFACE.md`.
* **All v1 counts are unchanged.** Requirements 101, mappings 387
  (326 Partial / 61 None / 0 Full), confidence 238 High / 149 Medium,
  ISO 69 (31 + 38), NIST 72, per-framework 40/123, 18/90, 37/127, 6/47.
* **Deterministic rebuild.** Two rebuilds produce byte-identical
  `graph.json` and `graph.graphml`, identical to the shipped
  deliverables (verified by test).
* **Existing consumers keep working.** `interface/` reads
  `graph.json` generically; `algorithms/` use the v1 API
  (`build_graph`, `load_graph`, `validate`, `impact`, `propagate`,
  `detect_cycles`, `find_orphans`, `export_json`, `export_graphml`),
  all of which are unchanged. The full test suite was 318 tests at the
  Pass 7 Phase 1 baseline; at the end of Pass 7 it is 536 tests
  (102 in `tests/test_graph.py`, including the 55 new graph tests
  added here; the remainder is concurrent Phase 2 growth), all
  passing. One test in `tests/test_algorithms_a.py` asserted the v1
  total (1144) against the v2 graph (1587); the stale literal was
  fixed in the Pass 7 integration (1144 → 1587). `verify_pass4.py`
  passes 140/140 (see note below on its file-inventory check).

## What a consumer must do

* **Nothing, to keep working.** v1 code that reads the v1 node/edge
  types, or calls the v1 API, needs no change. Unknown node/edge types
  are additive: code that iterates all nodes/edges will now also see
  the four new types — filter by `type` if that matters.
* **To use the new types:** read `assessment` nodes for the evaluated
  pair (verdict, confidence, Gap, Rationale, Evidence_Examples) instead
  of parsing mapping edges; follow `ASSESSMENT_OF` to the requirement
  and ISO item; follow `HAS_FINDING` from an assessment to its review
  findings; follow `APPLIES_TO` from a requirement to the
  organisational class its duty falls on; follow `AFFECTS` from a
  `change_event` to the requirements a dated regulatory event bears on.
* **To branch on the schema:** read `meta.schema_version` (`"2"`).
  Do not branch on `meta.graph_version` — it is unchanged from v1.
* **Do NOT key on edge `id`s.** Edge ids (`eNNNNN`) are assigned after
  the deterministic sort, so inserting new edges renumbers later ones.
  Key on `(source, type, target)` instead. (This was already true in
  v1; v2 is the first release where it bites, because new edges were
  inserted.)
* **Do NOT treat `finding` nodes as verdicts.** They are lexical
  review flags from the Phase 1 detector. A finding never proves a
  mapping wrong, and `CONFLICTS_WITH` remains at 0 edges: a lexical
  flag is not a confirmed conflict.
* **Do NOT treat `responsible_party` nodes as a canonical taxonomy.**
  They are verbatim `Applies_To` strings; two nodes may describe the
  same class in different words.

## What did NOT change (explicitly)

* No framework CSV data, counts, or mappings changed. The 2 preserved
  questionable mappings stay preserved.
* No `algorithms/`, `monitoring/`, `interface/`, or `benchmarks/` code
  changed.
* `scripts/verify_pass4.py` was not edited by this pass (out of scope
  for the graph work). At the end of the graph pass, 130 of its 133
  checks passed; the 3 failures were all file-inventory checks,
  because the manifest still listed 121 files while the package then
  held 150: (1) the inventory check itself (29 unexpected files),
  (2) the file-count check (150, not 121), and (3) the "no .py/.json
  outside scripts/, graph/, monitoring/, tests/, algorithms/,
  interface/, benchmarks/" check, tripped by this pass's
  `research/build_proposals.py`. Of the 29 unexpected files, 21 were
  concurrent Phase 2 additions (algorithms / benchmarks / interface /
  monitoring / tests) and 8 were this pass's: `graph/MIGRATION.md`
  plus the 7 `research/` files. **Resolved in the Pass 7
  integration:** `EXPECTED_FILES` now lists the final 155 files, the
  `.py`/`.json` allowlist includes `research/` (the proposal builder
  lives there by design), and six new Pass 7 checks were added;
  `verify_pass4.py` passes 140/140.
