# Pass 7.2 — Phase 8: Graph Integrity Report

> **Scope:** verification of the Sindria Nexus crosswalk knowledge graph
> in the Pass 7.2 working copy.
> All counts below were **recomputed from the files on disk** by the
> Phase 8 audit (Python 3.12.3, stdlib only); none were copied from the
> Pass 7.1 report. The Pass 7 base graph (`graph/graph.json`,
> `graph/graph.graphml`) was **not modified** and remains byte-identical
> to the Pass 7.1 baseline. The PQC fragment files were not modified.
> One demonstrated defect (D-1, metadata only) was fixed in the merge
> script and the combined graph was regenerated from it; one defect
> (D-2, orphan standard node) is reported open for a coordinator
> decision. Nothing was pushed or committed.
>
> Date: 2026-12-04. Auditor: Phase 8 worker.
> Reference: Pass 7.1 baseline (`PASS72_BASELINE_HASHES.json`,
> `PASS72_BASELINE_TEST_RESULTS.json`: verify 153/153, PQC validation
> 59/59, tests 588/588, benchmarks 45/0/1).

## 1. Recomputed counts

### 1.1 Base graph — `graph/graph.json` (schema v2, `GRAPH_VERSION 6.0.0`, `SCHEMA_VERSION "2"`)

| | Nodes | Edges |
|---|---|---|
| **Recomputed** | **1,588** | **2,841** |
| Baseline claim | 1,588 | 2,841 |
| `meta["counts"]` in file | 1,588 | 2,841 — agrees |

Nodes by type (recomputed; agrees with `meta["counts"]["nodes_by_type"]`):

| type | count | type | count |
|---|---|---|---|
| assessment | 387 | nist_subcategory | 72 |
| change_event | 9 | obligation | 101 |
| effective_date | 11 | requirement | 101 |
| enforcement_event | 15 | responsible_party | 41 |
| evidence_artifact | 741 | source | 13 |
| finding | 6 | source_version | 14 |
| framework | 4 | iso_item | 69 |
| jurisdiction | 4 | | |

Edges by type (recomputed; agrees with `meta["counts"]["edges_by_type"]`):

| type | count | type | count |
|---|---|---|---|
| AFFECTED_BY | 15 | EVIDENCED_BY | 811 |
| AFFECTS | 64 | HAS_FINDING | 6 |
| APPLIES_FROM | 101 | REQUIRES_REVIEW | 89 |
| APPLIES_TO | 101 | SATISFIES_PART | 326 |
| ASSESSMENT_OF | 774 | SUPPORTS | 97 |
| DEPENDS_ON | 99 | DERIVED_FROM | 297 |
| EVALUATED_NO_MAPPING | 61 | | |

Schema cross-checks (all agree with `graph/schema.py` `EXPECTED` /
`EXPECTED_V2`): 101 requirements (CA 40 / EU 18 / NIST 37 / CO 6);
387 mappings (326 Partial / 61 None / 0 Full); confidence High 238 /
Medium 149; 69 ISO items (31 clause / 38 Annex A); 72 NIST
subcategories (GOVERN 19 / MAP 18 / MEASURE 22 / MANAGE 13);
387 assessments; 41 responsible parties; 9 change events; 6 findings;
774 ASSESSMENT_OF (2 per assessment); 101 APPLIES_TO; 64 AFFECTS;
6 HAS_FINDING; 297 DERIVED_FROM (v1 288 + 9 change-event links).
`SUPERSEDES` and `CONFLICTS_WITH` have zero edges, as documented in
the schema (no supersession recorded; no conflict rule exists).

### 1.2 PQC fragment — `pqc/graph/pqc_nodes.json` + `pqc/graph/pqc_edges.json` (fragment version 7.1.0)

| | Nodes | Edges |
|---|---|---|
| **Recomputed** | **24** | **44** |
| Baseline claim | 24 | 44 |

Nodes by type: `pqc_algorithm` 14, `pqc_standard` 8, `pqc_category` 2.
Edges by type: STANDARDIZES 6, APPROVES 4, EXCLUDES 1, REPLACES 10,
BACKUP_FOR 2, IN_CATEGORY 14, DEPRECATES 7.

### 1.3 Combined graph — `pqc/graph/combined_graph.json`

| | Nodes | Edges |
|---|---|---|
| **Recomputed** | **1,612** | **2,885** |
| Baseline claim (1,588 + 24 / 2,841 + 44) | 1,612 | 2,885 |
| `meta["counts"]` in file | 1,612 | 2,885 — agrees (fixed in Phase 8, defect D-1) |

Combined `nodes_by_type` = base types + `pqc_algorithm` 14,
`pqc_category` 2, `pqc_standard` 8. Combined `edges_by_type` = base
types + APPROVES 4, BACKUP_FOR 2, DEPRECATES 7, EXCLUDES 1,
IN_CATEGORY 14, REPLACES 10, STANDARDIZES 6.

### 1.4 GraphML agreement

`graph/graph.graphml`: 1,588 nodes / 2,841 edges; node-id set and
edge-id set are exactly equal to `graph/graph.json`. PASS.

## 2. Per-check results (the eleven Phase 8 checks)

| # | Check | Result | Evidence |
|---|---|---|---|
| 1 | Unique identifiers | **PASS** | Base + combined: node ids unique (1,588 / 1,612), edge ids unique (2,841 / 2,885); node-id and edge-id sets disjoint in both files. |
| 2 | Referential integrity | **PASS** | Every edge endpoint exists in its file's node set: 0 dangling edges in base, 0 in combined. |
| 3 | Node-type consistency | **PASS** | All base nodes are one of the 15 schema-v2 `NODE_TYPES`; all combined nodes are schema-v2 or one of the three proposed PQC types (`pqc_algorithm`, `pqc_standard`, `pqc_category`). Every node carries all `REQUIRED_NODE_ATTRS` for its type (base) / the per-type attribute list in `pqc/graph/GRAPH_INTEGRATION.md` §2 (fragment). |
| 4 | Edge-type consistency | **PASS** | All base edges are one of the 15 schema-v2 `EDGE_TYPES`; all combined edges are schema-v2 or one of the seven proposed PQC types. Every edge carries `provenance` (`source_file` + `ref`) and `evidence`. |
| 5 | Directionality | **PASS** | All 2,841 base edges match an `ALLOWED_EDGES` (source type, edge type, target type) triple in `graph/schema.py` — 0 violations. All 44 fragment edges match the proposed direction table in `GRAPH_INTEGRATION.md` §3 (e.g. STANDARDIZES/APPROVES/EXCLUDES/DEPRECATES standard → algorithm; REPLACES/BACKUP_FOR algorithm → algorithm; IN_CATEGORY algorithm → category) — 0 violations. |
| 6 | Missing relationships | **PASS with one open defect (D-2)** | Structural invariants verified (see §3): every requirement has exactly one obligation, one APPLIES_TO, one APPLIES_FROM, one framework DERIVED_FROM; every mapped requirement has exactly one DEPENDS_ON to a source; every assessment has exactly two ASSESSMENT_OF edges (one requirement, one ISO item); every ISO item participates in ≥1 mapping edge; every evidence artifact has ≥1 incoming EVIDENCED_BY; every finding has exactly one incoming HAS_FINDING; every change event derives from exactly one enforcement event and AFFECTS ≥1 requirement; every framework DEPENDS_ON exactly one jurisdiction. **Exception: D-2** — the fragment standard node `pqc-std-hqc-selection` has no edges at all (see §4). |
| 7 | Duplicate edges | **PASS** | No duplicate (source, type, target) triples in base or combined; no self-loops in either file. |
| 8 | Orphan nodes | **PASS (base) / FAIL — 1 orphan (combined, D-2)** | Base: 0 degree-0 nodes. Combined: exactly 1 degree-0 node, `pqc-std-hqc-selection` (see §4). The six unmapped requirements are NOT orphans: they carry obligation / APPLIES_TO / APPLIES_FROM / framework edges; they lack only mapping and source edges, by design (see §5, observation O-2). |
| 9 | Invalid dependencies | **PASS** | Every `DEPENDS_ON` / `DERIVED_FROM` / `ASSESSMENT_OF` edge target exists (subsumed by check 2, re-verified separately over `DEPENDENCY_EDGE_TYPES`); no dependency edge points outside the graph. |
| 10 | Source provenance | **PASS** | Every node and every edge in both files carries `provenance` with non-empty `source_file` and `ref` (1,588 + 1,612 nodes; 2,841 + 2,885 edges — 0 missing). `meta["source_sha256"]` recomputes exactly over the eight CSVs listed in `meta["source_files"]` (`8e7eeda3…`), and the combined graph carries the same value. |
| 11 | Version consistency | **PASS** | `meta["version"]` = `6.0.0` = `schema.GRAPH_VERSION`; `meta["schema_version"]` = `"2"` = `schema.SCHEMA_VERSION`; combined version/schema version equal the base values; fragment version `7.1.0` agrees across `pqc_nodes.json`, `pqc_edges.json`, and `meta["pqc_fragment"]["fragment_version"]`. **Exception fixed in Phase 8 (D-1):** combined `meta["counts"]` previously carried the base counts; it now describes the combined file (see §4). |

## 3. Structural invariants (detail for check 6)

Verified programmatically over the base graph; all hold except the
two items noted, both explained (not defects):

- requirement → obligation via DERIVED_FROM: 101/101, exactly 1 each.
- requirement → APPLIES_TO: 101/101, exactly 1 each.
- requirement → APPLIES_FROM: 101/101, exactly 1 each.
- requirement → framework via DERIVED_FROM: 101/101, exactly 1 each.
- requirement → source via DEPENDS_ON: **95/101** — the 6 exceptions
  are exactly `schema.BY_DESIGN_ORPHANS` (see O-2). Every mapped
  requirement has exactly 1.
- assessment → ASSESSMENT_OF: 387/387, exactly 2 each, one to a
  requirement and one to an ISO item.
- mapping edges: SATISFIES_PART 326 + EVALUATED_NO_MAPPING 61 = 387
  = one per mapping CSV row.
- ISO items with ≥1 mapping edge: 69/69.
- evidence artifacts with ≥1 incoming EVIDENCED_BY: 741/741.
- findings with exactly one incoming HAS_FINDING: 6/6.
- change events with exactly one DERIVED_FROM to an enforcement
  event and ≥1 AFFECTS: 9/9.
- frameworks with exactly one DEPENDS_ON to a jurisdiction: 4/4.
- source versions with exactly one DERIVED_FROM to a source and ≥1
  SUPPORTS: 14/14. Sources with ≥1 incoming edge: 13/13.
- effective dates with ≥1 incoming APPLIES_FROM: 11/11.
- responsible parties with ≥1 incoming APPLIES_TO: 41/41.
- enforcement events with ≥1 incoming REQUIRES_REVIEW/AFFECTED_BY:
  15/15. NIST subcategories with ≥1 incoming DERIVED_FROM: 72/72.
- Unmapped requirements: exactly the six by-design rows
  (`CA-FEHA-11016`, `CA-FEHA-11016-1`, `CA-FEHA-11016-2`,
  `CA-FEHA-11017-1`, `CA-FEHA-11072`, `CA-SB947-1520`).

## 4. Defects

### D-1 — Combined graph `meta["counts"]` described the base graph, not the file (FIXED in Phase 8)

- **Severity:** P3 (metadata only; node/edge data was never wrong).
- **Evidence:** `pqc/graph/combined_graph.json` as shipped by Pass 7.1
  carried `meta["counts"] = {nodes: 1588, edges: 2841}` with the base
  `nodes_by_type` / `edges_by_type`, while the file itself held 1,612
  nodes / 2,885 edges. Root cause: `pqc/graph/merge_pqc_graph.py`
  copied base `meta` verbatim, computed the combined counts into a
  local variable, and never wrote them into `meta`. The merge script's
  docstring also claimed a clock-derived `merged` timestamp existed;
  no such field is written (confirmed: `meta` has no `merged` key) —
  the docstring was stale, contradicting `GRAPH_INTEGRATION.md` §4.
- **Fix applied:** `merge_pqc_graph.py` now writes the combined counts
  (`nodes`, `edges`, `nodes_by_type`, `edges_by_type`) into
  `meta["counts"]`, records the base counts in
  `meta["pqc_fragment"]["base_counts"]` for traceability, and the
  docstring was corrected. `combined_graph.json` was regenerated by
  running the script. Verified: the regenerated file differs from the
  Pass 7.1 file **only in `meta`** (nodes and edges byte-identical,
  attribute for attribute); a fresh merge reproduces the shipped file
  exactly; the merge remains deterministic.
- **Hashes:** `combined_graph.json`
  `51c846147fb1377e8d72e5eeca25b1cb91dce3a7e44eac37476599f737ef477f`
  → `6ce5b2d92457ada83214190a37e27cbb559bb8a961f885514b6b2366eabd9bb8`;
  `merge_pqc_graph.py`
  `f7d9c740325a21b0dfe7d8903fa77ff913928b5683e5188bc62cf7b422da0d2b`
  → `d56609954279081158b3d5fee0bb0cbb4b6689248ed471c9ef76147e061248dd`.
- **Regression test:** `tests/test_graph_integrity.py`
  `test_combined_meta_counts_agree_with_file` (also
  `test_combined_counts` / `test_combined_is_base_plus_fragment`).

### D-2 — Orphan standard node `pqc-std-hqc-selection`: no edges (OPEN — coordinator decision required)

- **Severity:** P3 (one dangling node in the combined graph; no data
  is wrong, one relationship is missing).
- **Evidence:** `pqc-std-hqc-selection` ("NIST Selects HQC as Fifth
  Algorithm for Post-Quantum Encryption", source URL
  `https://www.nist.gov/news-events/news/2025/03/nist-selects-hqc-fifth-algorithm-post-quantum-encryption`)
  is the only degree-0 node in the combined graph (base graph: 0
  orphans). Every other `pqc_standard` node has outgoing edges:
  FIPS 203/204/205/206 STANDARDIZES (4), SP 800-208 STANDARDIZES (2),
  CNSA 2.0 APPROVES (4) + EXCLUDES (1), IR 8547 DEPRECATES (7). The
  HQC algorithm node `ALG-PQ-07` exists in the fragment and is linked
  (BACKUP_FOR → `ALG-PQ-01`, IN_CATEGORY → key establishment), so the
  missing link is specifically standard → algorithm for the selection
  announcement.
- **Why not fixed in Phase 8:** the correct edge type is a judgement
  call, not a mechanical correction. The proposed `STANDARDIZES`
  means "the standard specifies the algorithm" (`GRAPH_INTEGRATION.md`
  §3); a selection announcement selects HQC for standardisation but
  does not yet specify it as a FIPS, so using STANDARDIZES would
  stretch the defined meaning. The honest alternatives are (a) a new
  proposed edge type (e.g. `SELECTS`, standard → algorithm) or
  (b) a documented decision that STANDARDIZES covers standardisation
  events. Either is a schema-v3 design decision, which
  `GRAPH_INTEGRATION.md` §6 explicitly reserves for the coordinator.
  Inventing the edge unilaterally would violate the package's own rule
  against inventing relationships. No graph file was changed for D-2.
- **Recommended resolution:** coordinator picks (a) or (b); the
  fragment then gains one edge
  (`pqc-std-hqc-selection` → `ALG-PQ-07`, with provenance citing the
  NIST March 2025 selection announcement) and the combined graph is
  regenerated. `tests/test_graph_integrity.py`
  `test_combined_orphans_are_only_the_known_defect` must then be
  updated to assert zero orphans.
- **Regression test:** `tests/test_graph_integrity.py`
  `test_combined_orphans_are_only_the_known_defect` (fails if any
  further node becomes orphaned).

### Orphan inventory

- Base graph: none.
- Combined graph: `pqc-std-hqc-selection` (D-2, above) — the complete
  inventory.
- By-design unmapped requirements (NOT orphans — they carry
  obligation/APPLIES_TO/APPLIES_FROM/framework edges): the six rows
  in §3. `graph.engine.find_orphans()` agrees (0 unexpected mapping
  orphans; existing `tests/test_graph.py` assertions still pass).

### Duplicate inventory

- Duplicate (source, type, target) triples: none in base, none in
  combined.
- Duplicate node ids / edge ids: none in either file.
- Self-loops: none in either file.

## 5. Observations (not defects — no action taken)

- **O-1 — Fragment display labels are abbreviations of inventory
  names.** Four fragment `pqc_algorithm` labels differ in form from
  `algorithm_inventory.csv` `algorithm_name`: `ALG-PQ-04` "LMS" vs
  "LMS / HSS"; `ALG-PQ-05` "XMSS" vs "XMSS / XMSS^MT"; `ALG-CL-08`
  "EdDSA" vs "EdDSA (Ed25519 / Ed448)"; `ALG-CL-05` "MQV" vs
  "MQV / ECMQV". The linkage the package guarantees is the **id**
  (`GRAPH_INTEGRATION.md` §1: "the fragment's algorithm ids are the
  inventory's `ALG-*` ids"), and all 14 fragment ids match inventory
  ids exactly. Short display labels are a naming-style difference,
  not an inconsistency; left unchanged.
- **O-2 — The six by-design unmapped requirements have no DEPENDS_ON
  edge.** They have no mapping rows, hence no cited `Source_URL` in
  any mapping row, hence no source node to depend on
  (`graph/build.py` mints DEPENDS_ON per (requirement, source) pair
  cited by mapping rows). Consistent with their by-design unmapped
  status; not a defect. The Phase 8 regression test asserts exactly
  this (95 mapped requirements, each with exactly one DEPENDS_ON).
- **O-3 — PQC fragment covers 14 of 31 inventory algorithms.**
  The fragment is a documented 14-algorithm subset (GRAPH_INTEGRATION.md
  §1); the 17 inventory rows not in the fragment (all `ALG-AS-*`,
  `ALG-HY-01`, `ALG-NQ-01`, `ALG-NS-*`, `ALG-REL-*`, `ALG-CL-06`) are
  outside the fragment's stated scope. Not a defect.
- **O-4 — No edges link the PQC fragment to base-graph nodes.**
  Deliberate and documented (`GRAPH_INTEGRATION.md` §5): such links
  would be crosswalk mapping judgements, which arrive with the
  Workstream X crosswalk rows. The fragment is self-contained: all 44
  fragment edges have both endpoints inside the fragment.

## 6. Algorithm-ID consistency check

- **Pass 7 algorithms (catalog vs modules):** `ALGORITHM_CATALOG.md`
  lists all 17 canonical ids — `1`–`10`, `claim-evidence`, `A`–`F`.
  `algorithms/ALGORITHMS` (registry in `algorithms/__init__.py`)
  contains exactly those 17 canonical ids plus 17 long-name aliases
  (e.g. `obligation-dependency`, `change-propagation`); every
  registry entry's `module` resolves to an existing file under
  `algorithms/`. `python3 -m algorithms.cli --list` prints all 17
  canonical ids with matching names/classifications. PASS.
- **Graph's algorithm nodes (PQC fragment vs inventory):** the
  fragment's 14 `pqc_algorithm` node ids are exactly the inventory
  ids `ALG-CL-01`, `ALG-CL-02`, `ALG-CL-03`, `ALG-CL-04`,
  `ALG-CL-05`, `ALG-CL-07`, `ALG-CL-08`, `ALG-PQ-01` … `ALG-PQ-07`
  — all 14 present in `pqc/algorithm_inventory/algorithm_inventory.csv`
  (31 rows), 0 ids outside the inventory. The two RSA rows are
  correctly split (`ALG-CL-01` digital signature, `ALG-CL-02` key
  encapsulation), matching the inventory. `quantum_resistant` flags
  agree with the inventory's `quantum_vulnerable` column for all 14
  (classical = vulnerable / not resistant; PQC = resistant). PASS
  (modulo observation O-1 on display labels).
- **PQC analytical algorithms:** `pqc/algorithms/CAPABILITY_SPECIFICATIONS.md`
  lists A (Cryptographic Dependency Intelligence), B (Quantum Exposure
  Prioritization), G (Algorithm Lifecycle Intelligence) as prototyped
  — modules `pqc_a_dependency.py`, `pqc_b_exposure.py`,
  `pqc_g_lifecycle.py` all exist; C–F are specified only (blocked on
  missing crosswalk/catalogue data) and are not presented as
  implemented. The PQC dependency algorithm validates asset
  `algorithm_id`s against fragment ids (`DependencyError` on unknown
  ids). PASS.

## 7. Base-graph preservation

- `graph/graph.json` sha256
  `50ae2979c3fc23d6d730a3cd6c6da45db801dff48e16a02610f04958356b1449`
  — matches `PASS72_BASELINE_HASHES.json`. **Byte-identical.**
- `graph/graph.graphml` sha256
  `4a5ddc95080b01bbbee7c4d4a4b527abf3229f3b0f89c594f14c24f619912cd9`
  — matches baseline. **Byte-identical.**
- Combined graph preserves every base node and edge attribute-for-
  attribute (verified independently in this audit and by
  `tests/test_pqc_graph.py`); the combined graph is exactly the union
  of base + fragment (no base node/edge added, removed, or altered;
  no fragment node/edge omitted). The only file whose bytes changed
  in Phase 8 is `pqc/graph/combined_graph.json`, and only in `meta`
  (defect D-1 fix); its nodes/edges are identical to the Pass 7.1
  file.

## 8. Test results

### 8.1 New regression tests — `tests/test_graph_integrity.py`

**50 tests, all pass** (`python3 -m unittest tests.test_graph_integrity`,
1.4 s). Coverage: counts (base/combined/fragment, by-type, schema
expected totals, meta-counts agreement incl. the D-1 regression
test); base-graph byte-identity vs `PASS72_BASELINE_HASHES.json`;
id uniqueness/disjointness; referential integrity; duplicate
triples; self-loops; node/edge type validity; required attributes;
provenance + evidence on every node/edge; `ALLOWED_EDGES` triples;
fragment directionality; dependency targets; orphans (base zero;
combined exactly the known D-2 orphan); all structural invariants
of §3; GraphML/JSON agreement; base preservation in the combined
graph; exact-union property; fragment self-containment; fragment ids
⊆ inventory ids; fragment version agreement; meta version/schema
version; `source_sha256` recomputation over the eight CSVs;
algorithm-ID consistency (catalog vs registry vs modules vs
fragment nodes vs inventory; PQC capability modules).

### 8.2 Full suite — `python3 -m unittest discover -s tests`

**673 tests run, 669 pass, 4 fail.** The 4 failures are **not
caused by Phase 8** — all four trace to files changed by other
concurrent Pass 7.2 phases (21 files in the working copy differ
from the Pass 7.1 baseline; Phase 8 changed exactly 2 of them):

| Failing test | Cause (file changed by another phase) |
|---|---|
| `test_pqc_schemas.TestValidationScript.test_validator_exits_zero_on_the_real_tree` | `pqc/standards/source_catalogue.csv` has ragged rows [34, 47, 75]; file differs from baseline, untouched by Phase 8 |
| `test_security.TestTreeHygiene.test_stdlib_only_imports` | `algorithms/crypto_migration.py` (new file from another phase) imports `pqc.*`; untouched by Phase 8 |
| `test_source_verification.TestRealCatalogue.test_catalogue_distribution_is_measured_not_fabricated` | New test file from another phase, over the changed catalogue |
| `test_source_verification.TestRealCatalogue.test_catalogue_shared_urls_detected` | Same as above |

All graph-related tests pass, including the pre-existing
`tests/test_graph.py` and `tests/test_pqc_graph.py` suites, and the
PQC validator's three combined-graph checks all PASS (base nodes
preserved, base edges preserved, counts = base + fragment).

### 8.3 Graph-related benchmarks — `python3 -m benchmarks.harness --all`

**45 PASS / 0 FAIL / 1 INCONCLUSIVE** — identical to the Pass 7.1
baseline. Graph-specific benchmarks pass, including `graph-cycles`
(0 cycles) and `graph-validate` (0 errors, 18,806 edges on the
10× dataset).

### 8.4 Full verification — `python3 scripts/verify_pass4.py` (informational)

**148/153 checks pass.** The 5 failures are not caused by Phase 8:

1. `sweep: 'control-titles' == 0` — tripped by another phase's new
   file `pqc/crosswalk/PASS72_PQC_REVIEW_REPORT.md:210`.
2. `package file inventory: 222 expected files` — 20 unexpected
   files: the coordinator's `PASS72_*` files, other phases' new
   files, and this phase's `tests/test_graph_integrity.py` (any new
   deliverable file trips a manifest frozen at the Pass 7.1 ZIP).
3. `package file count == 222` — now 242, same cause as (2).
4. `no .py/.json files outside [allowed dirs]` — tripped by the
   coordinator's `PASS72_BASELINE_HASHES.json` /
   `PASS72_BASELINE_TEST_RESULTS.json` at the package root.
5. `pqc validator exits 0` — the `source_catalogue.csv` ragged-rows
   issue (same as §8.2).

All graph checks inside `verify_pass4.py` pass, including "pqc merge:
runs in-process, combined 1612 nodes / 2885 edges" and "pqc combined
graph shipped and matches a fresh merge".

## 9. Deliverables

- `PASS72_GRAPH_INTEGRITY_REPORT.md` (this file).
- `tests/test_graph_integrity.py` — 50 regression tests (see §8.1).
- `PASS72_CHANGES_PHASE8.md` — change fragment for this phase.
- Modified: `pqc/graph/merge_pqc_graph.py` (D-1 fix),
  `pqc/graph/combined_graph.json` (regenerated; `meta` only).

## 10. Open items for the coordinator

1. **D-2** — decide the edge type for the HQC selection announcement
   (`STANDARDIZES` stretched vs a new `SELECTS` proposal), then add
   the one edge `pqc-std-hqc-selection` → `ALG-PQ-07`, regenerate the
   combined graph, and update
   `test_combined_orphans_are_only_the_known_defect` to assert zero
   orphans.
2. The 4 failing unit tests and 5 failing `verify_pass4` checks in
   §8.2/§8.4 belong to other phases / coordinator files; Phase 8
   makes no claim on them beyond the attribution above.
