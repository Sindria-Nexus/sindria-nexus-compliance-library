# PQC Graph Integration (Pass 7.1, Workstream A)

> **NOT YET ATTORNEY-REVIEWED.** This is a public crosswalk, not legal advice.
> Reference date: 2026-12-04.

## 1. What this is

The PQC graph fragment (`pqc_nodes.json`, `pqc_edges.json`) is a
small, self-contained graph of post-quantum cryptography facts:
14 algorithm nodes, 8 standard nodes, 2 category nodes, 45 edges.
Every fact in it was verified live on 2026-12-04 against NIST
announcements, NIST IR 8547 (final, 27 October 2026), and the NSA
CNSA 2.0 FAQ (v2.2, October 2026) — or is explicitly marked as
unverified. The fragment's algorithm ids are the inventory's `ALG-*`
ids (`pqc/algorithm_inventory/algorithm_inventory.csv`), so the
fragment and the inventory name the same algorithms the same way;
RSA appears as two nodes, `ALG-CL-01` (digital signature) and
`ALG-CL-02` (key encapsulation / transport), matching the
inventory's two RSA rows. The fragment is merged with the Pass 7
base graph by `merge_pqc_graph.py`, which writes a COMBINED graph to
a NEW file (`pqc/graph/combined_graph.json`) and never touches
`graph/graph.json` or `graph/graph.graphml`.

## 2. Proposed node types (NOT schema v2)

Schema v2 (`graph/schema.py`, `SCHEMA_VERSION = "2"`) defines 15 node
types. None of them fits a cryptographic algorithm or a standard, and
reusing an existing type (e.g. stuffing an algorithm into
`evidence_artifact`) would be dishonest labelling. The fragment
therefore defines three NEW node types as **PROPOSALS for a future
schema v3**. They are proposals, not a schema change: no existing
schema file was edited, and the combined graph's `meta` says so
(`meta["pqc_fragment"]["schema_note"]`).

| Proposed type | Meaning | Required attributes |
|---|---|---|
| `pqc_algorithm` | One cryptographic algorithm (PQC or classical). `status` is one of `final` / `draft` / `selected` / `quantum-vulnerable`. `quantum_resistant` is a boolean. Classical nodes carry `deprecated_after` / `disallowed_after` from IR 8547 (2030 / 2035). | `id`, `type`, `label`, `provenance`, `function`, `status`, `quantum_resistant` |
| `pqc_standard` | One standard, suite, or standardisation event (FIPS 203/204/205/206, IR 8547, SP 800-208, CNSA 2.0, HQC selection announcement). `status_date` is a full date, a month (`2026-10`), or `null` where not verified. | `id`, `type`, `label`, `provenance`, `title`, `publisher`, `status`, `status_date` |
| `pqc_category` | One function class of algorithms: key establishment or digital signature. | `id`, `type`, `label`, `provenance`, `description` |

Every node carries `provenance` (`source_file` + `ref`, the same
convention as schema v2) and a `source_url` where a verified URL
exists (`null` where none was verified — SP 800-208).

## 3. Proposed edge types (NOT schema v2)

Schema v2 defines 15 edge types with an `ALLOWED_EDGES` triple
table. No v2 edge type honestly describes "this standard specifies
this algorithm" or "this algorithm replaces that one" — the closest,
`SUPERSEDES`, is restricted by `ALLOWED_EDGES` to
requirement/source_version pairs and carries the meaning "replaces
as the operative version or text", which is not what an algorithm
replacement is. The fragment therefore defines eight NEW edge types
as **PROPOSALS for a future schema v3**, each with a defined meaning
and direction. None is used anywhere else in the package.

| Proposed type | Direction | Meaning |
|---|---|---|
| `STANDARDIZES` | standard → algorithm | The standard specifies the algorithm (FIPS 203 specifies ML-KEM; SP 800-208 specifies LMS/XMSS). |
| `APPROVES` | standard → algorithm | The suite approves the algorithm (optionally at a named parameter set, e.g. CNSA 2.0 approves ML-KEM-1024). |
| `EXCLUDES` | standard → algorithm | The suite explicitly does NOT approve the algorithm (CNSA 2.0 excludes SLH-DSA from NSS use). |
| `REPLACES` | algorithm → algorithm | The source algorithm is the quantum-resistant replacement for the target classical algorithm (ML-KEM replaces RSA/ECDH/DH/MQV key establishment; ML-DSA and SLH-DSA replace RSA/ECDSA/EdDSA signatures). |
| `BACKUP_FOR` | algorithm → algorithm | The source is the deliberately-different-mathematics backup for the target (HQC backs up ML-KEM; SLH-DSA backs up ML-DSA). |
| `IN_CATEGORY` | algorithm → category | The algorithm belongs to the function class. Each RSA row has one edge (signature for `ALG-CL-01`, key establishment for `ALG-CL-02`); every other algorithm has one. |
| `DEPRECATES` | standard → algorithm | The transition guidance deprecates the target classical algorithm (IR 8547: RSA/ECDSA/EdDSA/ECDH/DH/MQV deprecated after 2030, disallowed after 2035). |
| `SELECTS` | standard → algorithm | The issuing authority selected the algorithm for standardisation (NIST selected HQC, 11 Mar 2025). The algorithm is not yet specified by a standard — that is why this is not `STANDARDIZES`. Added in Pass 7.2 (coordinator decision on Phase 8 defect D-2). |

Edge counts in this fragment: STANDARDIZES 6, APPROVES 4, EXCLUDES 1,
REPLACES 10, BACKUP_FOR 2, IN_CATEGORY 14, DEPRECATES 7, SELECTS 1 — 45 total.
Every edge carries `provenance` and an `evidence` string quoting
its grounding, per the schema-v2 edge convention.

## 4. Preservation proof

`merge_pqc_graph.py` proves preservation instead of asserting it:

* it refuses to run if any fragment node or edge id collides with a
  base id (fragment algorithm ids are the inventory's `ALG-*` ids,
  fragment standard/category ids are `pqc-*`, edge ids are `pqce*`;
  base ids never start with `ALG-` or `pqc-`, so a collision would
  mean a data error, not a naming accident);
* after merging it compares every base node and every base edge in
  the combined graph against the loaded base, attribute for
  attribute, and fails loudly on any difference;
* it refuses to write over `graph/graph.json` (the output path is
  resolved and compared before writing).

Verified on the Pass 7.1 build (2026-12-04): base 1,588 nodes /
2,841 edges + fragment 24 nodes / 44 edges → combined 1,612 nodes /
2,885 edges; all 1,588 base nodes and all 2,841 base edges present
with identical attributes (checked independently in
`tests/test_pqc_graph.py`). Re-running the merge reproduces the
combined file byte-identically (nodes/edges sorted by id; the only
clock-derived content is absent — no timestamps are written into the
combined graph).

## 5. What is NOT linked yet (and why)

The fragment has **no edges to base-graph nodes**. That is deliberate:

* A link from a PQC algorithm/category to an ISO item or a
  requirement is a crosswalk mapping judgement. Inventing one here
  would be inventing a mapping. Those links arrive with the
  Workstream X crosswalk rows (`pqc/crosswalk/`), which carry the
  source URL and rationale each mapping needs.
* The PQC control-taxonomy categories (Workstream I) now exist in
  this package (`pqc/control_taxonomy/`). The fragment's two
  categories are function classes from the FIPS descriptions, not
  control-taxonomy categories; `pqc/validation/validate_pqc.py`
  checks crosswalk category references against the taxonomy.

## 6. Schema v3 decision (open, for the coordinator)

Adopting the proposed types into schema v3 means: adding the three
node types and eight edge types to `graph/schema.py` (with
`REQUIRED_NODE_ATTRS` entries and `ALLOWED_EDGES` triples),
extending `graph/build.py` to build them, and re-running the
Pass 7 determinism proof. Until that decision is taken, the fragment
stays a clearly-labelled proposal and the base schema stays v2.

**Pass 7.2 decision on Phase 8 defect D-2 (2026-12-04, coordinator):**
option (a) — a new proposed edge type `SELECTS` (standard →
algorithm: the issuing authority selected the algorithm for
standardisation). The alternative, stretching `STANDARDIZES` to
cover standardisation events, was rejected: `STANDARDIZES` means
"the standard specifies the algorithm", and the HQC selection
announcement (11 Mar 2025) specifies nothing — HQC has no FIPS
yet. The fragment gained one edge (`pqce044`:
`pqc-std-hqc-selection` → `ALG-PQ-07`, provenance citing the NIST
announcement) and the combined graph is now 1,612 nodes / 2,886
edges with zero orphans. The Pass 7.1 verification figures in §4
(24/44 → 1,612/2,885) describe the Pass 7.1 build and are preserved
as history; the current figures are 24/45 → 1,612/2,886.
