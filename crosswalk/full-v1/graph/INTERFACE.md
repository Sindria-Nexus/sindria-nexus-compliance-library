# Knowledge graph — public interface (Pass 7, schema v2)

For the algorithm agents in the next phase. Import from the package root
(`from graph import …`). Standard library only; no network. All functions
operate on the plain graph dict `{"nodes": [...], "edges": [...],
"meta": {...}}` — the same shape as `graph/graph.json` — so results are
JSON-serialisable and comparable by value.

Schema v2 (see `graph/MIGRATION.md`): 1,588 nodes / 2,841 edges. The v1
API below is unchanged; the new functions are listed under "Schema v2
additions".

## Building and loading

```python
build_graph(pkg_root) -> dict
```
Build the graph from the eight data CSVs under `pkg_root` (a package-root
path; default when run as `python3 -m graph.build` is the parent of
`graph/`). Reconciles counts (101 requirements / 387 mappings / 69 ISO
items / 72 NIST subcategories, per-framework counts, confidence
238/149, plus the schema-v2 counts: 387 assessments, 41 responsible
parties, 9 change events, 6 findings; totals 1588 nodes / 2841 edges);
raises `graph.build.BuildError` with the failures listed on
any mismatch. Also validates the result and checks orphans before
returning. Deterministic: same input → identical dict. The build loads
`algorithms/contradiction.py` read-only (by file path) to mint the
finding nodes; a package without that file fails loudly.

```python
load_graph(path) -> dict
```
Load `graph.json` (`.json`) or `graph.graphml` (`.graphml`), dispatched
on suffix. Raises `ValueError` on an unknown suffix or malformed file.

## Validation

```python
validate(graph) -> list[str]
```
List of error strings; empty means valid. Checks: unknown node/edge
types, dangling edge references, duplicate nodes, duplicate edges
(same source/type/target), self-loops, missing required attributes,
missing/incomplete provenance on any node/edge, missing evidence on any
edge, disallowed (source type, edge type, target type) triples.
See `graph/schema.py` for the type tables and required attributes.

```python
find_orphans(graph) -> {"orphans": [node_id, ...],
                        "by_design": [node_id, ...],
                        "unexpected_mapping_orphans": [node_id, ...]}
```
`orphans`: nodes with no edges at all (degree 0) — always an error in
the built graph. `by_design`: requirements with no mapping edge that are
in `schema.BY_DESIGN_ORPHANS` (the six intentionally unmapped California
requirements) — flagged, never errors. `unexpected_mapping_orphans`:
requirements with no mapping edge outside that set — errors.

## Traversal, impact, propagation

```python
neighbors(graph, node_id, edge_types=None, directed=False) -> [node_id, ...]
```
Direct neighbours (sorted). `edge_types` restricts to those edge types;
`directed=False` (default) follows edges in either direction.

```python
bfs(graph, start_ids, max_depth=None, edge_types=None, directed=False) -> {node_id: hop}
```
Breadth-first traversal; start nodes at hop 0. The visited set is the
cycle guard. Raises `ValueError` on an unknown start node.

```python
impact(graph, node_id, max_depth=2,
       edge_types=("SATISFIES_PART", "EVALUATED_NO_MAPPING"),
       directed=False) -> dict
```
Multi-hop impact analysis. Returns:
```python
{"node": node_id, "max_depth": 2, "edge_types": [...],
 "by_hop": {"0": {"requirement": [node_id]}, "1": {"iso_item": [...]}, ...},
 "by_type": {"iso_item": n, "requirement": n, ...},
 "total_affected": n}   # excluding the node itself
```
Default `edge_types` is the mapping subgraph, reproducing
`REGULATORY_INTELLIGENCE.md` §9 (`impact("CA-SB53-22757-12")`: 31 ISO
items at hop 1, 65 other requirements at hop 2). Pass
`edge_types=None` for the full graph. Raises `ValueError` on an unknown
node or a negative `max_depth`.

```python
propagate(graph, changed_node_ids, max_depth=None, edge_types=None,
          directed=False) -> {node_id: hop}
```
Change propagation: the conservative re-check set for the changed
nodes. Defaults to all edge types, undirected, unlimited depth — every
node linked to a changed node, at any distance, may need re-checking.
Hop is the shortest-path distance; changed nodes are hop 0. Raises
`ValueError` on an unknown node id.

```python
detect_cycles(graph, edge_types=None) -> {"cycles": [[node_id, ...], ...],
                                          "count": int, "capped": bool}
```
All directed cycles (each rotated so its smallest node id comes first,
deduplicated). Capped at 500 cycles for pathological inputs. The built
graph is a DAG (`count` 0).

## Provenance

```python
lookup_provenance(graph, entity_id) -> dict | None
```
`{"kind": "node"|"edge", "id": ..., "type": ..., "label"/"source"/"target": ...,
"provenance": {"source_file": ..., "ref": ...}, "evidence": ...}` — the
`evidence` key appears for edges only. Returns `None` if the id is
unknown. Every node and edge in the built graph carries provenance.

## Schema v2 additions (Pass 7)

```python
detect_conflicts(graph) -> {"findings": [...], "count": int,
                            "by_kind": {kind: int}}
```
Re-runs the Phase 1 Gap/Strength Contradiction Detector
(`algorithms/contradiction.py`, read-only, loaded by file path) over
the graph's assessment nodes — no CSV access. Each finding is the
detector's finding dict plus `"assessment"` (assessment node id) and
`"finding_node"` (finding node id). Findings are REVIEW ITEMS, not
errors and not legal conclusions; no `CONFLICTS_WITH` edge is minted.
Current result on the built graph: 6 findings, all
`none_strength_substantive_evidence`.

```python
dependency_analysis(graph, node_id, direction="upstream", max_depth=None)
    -> {"node": ..., "direction": ..., "max_depth": ..., "edge_types": [...],
        "by_hop": {"0": {"type": [id]}, ...}, "by_type": {type: n},
        "total": n}   # excluding the node itself
```
Directed traversal over `schema.DEPENDENCY_EDGE_TYPES` (DEPENDS_ON,
DERIVED_FROM, ASSESSMENT_OF). `"upstream"` follows edges forward (what
the node depends on); `"downstream"` follows them backward (what
depends on the node). E.g. downstream of `CA-SB53-22757-12` is its 31
assessments; downstream of `iso-9.1` is its 15 assessments. Raises
`ValueError` on an unknown node or direction.

```python
subrequirements(graph, requirement_id) -> [node_id, ...]
```
The NIST subcategory nodes a requirement groups via DERIVED_FROM
(its subrequirements), sorted. Non-NIST requirements return `[]`.
Raises `ValueError` on an unknown node or a non-requirement node.

```python
provenance_chain(graph, node_id, max_depth=None)
    -> {"node": ..., "chain": [{"id", "type", "hop", "provenance"}, ...],
        "sources_reached": [source node id, ...]}
```
Upstream walk over `schema.PROVENANCE_EDGE_TYPES` (DERIVED_FROM,
DEPENDS_ON, SUPPORTS, ASSESSMENT_OF) from a node back to the sources
its content rests on. Chain entries are sorted by (hop, id). Raises
`ValueError` on an unknown node.

```python
provenance_summary(graph)
    -> {"nodes_by_source_file": {file: n}, "edges_by_source_file": {file: n},
        "nodes_missing_provenance": n, "edges_missing_provenance": n}
```
Per-source_file provenance coverage (0 missing in the built graph).

```python
uncertainty_summary(graph)
    -> {"mapping_edges_by_confidence": {"High": 238, "Medium": 149},
        "assessments_by_confidence": {"High": 238, "Medium": 149},
        "requirements_all_high": [...64...],
        "requirements_all_medium": [...31...],
        "requirements_mixed": [...], "requirements_unmapped": [...6...],
        "findings_by_kind": {kind: n}, "medium_share": 0.385}
```
Confidence distribution and the requirement partition (mapped ones by
their mapping-edge confidence; unmapped ones are the six by-design
orphans). Confidence is a diligence marker, not a re-rating.

```python
impact_with_uncertainty(graph, node_id, max_depth=2,
    edge_types=("SATISFIES_PART", "EVALUATED_NO_MAPPING"), directed=False)
    -> dict
```
`impact()` plus an `"uncertainty"` key: `"hop1_medium"` /
`"hop1_high"` (iso_item ids by mapping-edge confidence) and
`"hop2_requirements_all_medium"` / `"hop2_requirements_any_medium"`.
For `CA-SB53-22757-12`: hop-1 0 Medium / 31 High, hop-2 22 all-Medium.

```python
check_integrity(graph) -> {"ok": bool, "schema_version": "2",
                           "checks": {...}}
```
Full integrity report: validation errors, cycles, orphans, provenance
coverage, v2 counts (nodes 1588 / edges 2841, per-type), and the v2
structural rules (2 `ASSESSMENT_OF` per assessment, 1 `APPLIES_TO`
per requirement, 1 `HAS_FINDING` per finding, detector recomputation
matches the finding nodes). Never raises on a bad graph — the report
is the result. `ok` is True only when every check passes.

## Export

```python
export_json(graph, path) -> Path    # node-link JSON, sorted keys, deterministic
export_graphml(graph, path) -> Path # GraphML, directed, string-typed attributes
load_json(path) -> dict             # inverse of export_json
load_graphml(path) -> dict          # inverse of export_graphml (meta is {})
```
GraphML stores every attribute value JSON-encoded, so the round-trip is
exact (strings stay strings, numbers stay numbers, lists stay lists).
Both exporters sort nodes by id and edges by id before writing.

## CLI

```bash
python3 -m graph.build [--pkg-root .] [--out-dir graph] [--no-export]
python3 scripts/build_graph.py [--pkg-root .] [--out-dir graph] [--no-export]
python3 -m graph.engine --impact <node_id> [--max-depth N] [--all-edges]
python3 -m graph.engine --propagate <id1,id2> [--json]
python3 -m graph.engine --validate --cycles --orphans
python3 -m graph.engine --provenance <entity_id>
python3 -m graph.engine --graph <path> --impact <node_id>   # non-default graph file
python3 -m graph.engine --integrity --conflicts --uncertainty
python3 -m graph.engine --dependencies <node_id> [--direction upstream|downstream]
python3 -m graph.engine --impact-uncertainty <node_id> [--max-depth N]
python3 -m graph.engine --provenance-chain <node_id>
python3 -m graph.engine --subrequirements <node_id>
```
`graph.build` exits non-zero on validation failure or count mismatch.
`graph.engine --impact` on an unknown node exits non-zero.

## Node / edge identifiers (stable)

* requirement: the `Req_ID` itself (`CA-SB53-22757-12`)
* iso_item: `iso-<Control_ID>` (`iso-9.1`, `iso-A.7.5`)
* nist_subcategory: `nist-<FUNC>-<cat>.<sub>` (`nist-GOVERN-1.1`)
* framework: `fw-ca`, `fw-eu`, `fw-nist`, `fw-co`
* jurisdiction: `jur-california`, `jur-colorado`, `jur-european-union`, `jur-united-states`
* source: `source-<sha256(url)[:12]>`; source_version: `<source-id>-<Snapshot_Date>`
* evidence_artifact: `artifact-<sha256(normalised text)[:12]>`
* obligation: `obl-<Req_ID>`; enforcement_event: the triage item id (`CA-U-05`, `CO-U-01`, `N-02`, …)
* effective_date: `date-<YYYY-MM-DD>`; edge: `e<NNNNN>` assigned after deterministic sort
* assessment (v2): `assess-<sha256(Control_ID|Req_ID)[:12]>`
* responsible_party (v2): `party-<sha256(normalised Applies_To)[:12]>`
* change_event (v2): `chg-<triage item id>` (`chg-CO-U-02`)
* finding (v2): `finding-<sha256(row_id|kind)[:12]>`

Edge ids (`eNNNNN`) are positional, not stable across schema versions:
key on `(source, type, target)`, never on the edge id. Node ids are
stable (all v1 node ids are unchanged in v2).

## Constants (graph/schema.py)

`GRAPH_VERSION` (`"6.0.0"`), `SCHEMA_VERSION` (`"2"`), `NODE_TYPES`,
`NODE_MEANINGS`, `EDGE_TYPES`, `EDGE_MEANINGS` (one sentence each),
`REQUIRED_NODE_ATTRS`, `ALLOWED_EDGES`, `DEFAULT_IMPACT_EDGE_TYPES`,
`DEPENDENCY_EDGE_TYPES`, `PROVENANCE_EDGE_TYPES`, `EXPECTED`
(reconciliation counts), `EXPECTED_V2` (schema-v2 counts),
`BY_DESIGN_ORPHANS`, `OPEN_ITEMS` (triage attribution table),
`CHANGE_EVENTS` (triage items with a trigger date), `FRAMEWORKS`.
