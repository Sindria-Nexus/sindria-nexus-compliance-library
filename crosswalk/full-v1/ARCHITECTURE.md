# Architecture — Sindria Nexus crosswalk, Pass 6–7

> **NOT YET ATTORNEY-REVIEWED.** This is a public crosswalk, not legal advice.
> **Framework verification dates vary. See each framework directory and source manifest for the applicable verification date.** **Next check:** 18 February 2027.

Date: 4 December 2026. This document describes the package as it exists
today: the data, the graph, the algorithms, the monitoring framework, the
local interface, the benchmarks, and the verification scripts. Nothing in
it describes planned work — planned work lives in [ROADMAP.md](ROADMAP.md).

## 1. System diagram (text)

```
                    ┌─────────────────────────────────────────────┐
                    │  DATA — the crosswalk (CSV, hand-verified)  │
                    │  california-preview/data/  40 reqs, 123 maps│
                    │  eu-ai-act/data/           18 reqs,  90 maps│
                    │  nist-ai-rmf/data/         37 reqs, 127 maps│
                    │  colorado/data/             6 reqs,  47 maps│
                    │  101 requirements, 387 mappings total       │
                    │  (326 Partial / 61 None / 0 Full)           │
                    └──────────────────┬──────────────────────────┘
                                       │ read at build time
                                       ▼
                    ┌─────────────────────────────────────────────┐
                    │  GRAPH — the foundation (graph/)            │
                    │  build.py → graph.json + graph.graphml      │
                    │  1,588 nodes / 2,841 edges, DAG, 0 cycles   │
                    │  schema.py (types, rules, open items)       │
                    │  engine.py (traversal, impact, validation)  │
                    └──────┬───────────────┬───────────────┬──────┘
                           │               │               │
              ┌────────────▼──────┐ ┌──────▼────────┐ ┌────▼───────────┐
              │ algorithms/       │ │ scripts/      │ │ interface/     │
              │ 16 algorithms +   │ │ regulatory_   │ │ stdlib HTTP    │
              │ claim-evidence    │ │ intelligence  │ │ server,        │
              │ heuristic; CLI    │ │ .py (derived  │ │ 127.0.0.1:8765 │
              │ python3 -m        │ │ scores) +     │ │ 15 routes,     │
              │ algorithms.cli    │ │ audit scripts │ │ single-file    │
              └───────────────────┘ └───────────────┘ │ app.html       │
                                                      └───────┬────────┘
                                                              │
              ┌───────────────────────────────────────────────▼────────┐
              │ monitoring/ (watches the cited sources, never edits  │
              │ the data)  ·  benchmarks/ (synthetic datasets +       │
              │ harness, no real data)  ·  tests/ (536 unit tests)    │
              └────────────────────────────────────────────────────────┘
```

Data flows in one direction: the CSVs are the source of truth; the graph
is built from them; every algorithm, score, and interface view reads the
graph or the CSVs. Nothing writes back into the CSVs except a human
reviewer, and every such change is recorded in
[CHANGE_MANIFEST.md](CHANGE_MANIFEST.md) (see the no-silent-change rule in
[CONTRIBUTING.md](CONTRIBUTING.md)).

External input enters the package in exactly two places:

1. **At build/verification time, by a human reading a source** — a
   requirement's text is read in an official source and recorded in a CSV
   row with `Source_URL`, `Source_Type`, `Date_Accessed`, and
   `Snapshot_Date`. The package never fetches a source to build the data.
2. **At monitoring time, by `monitoring/`** — the monitor fetches the
   public pages cited in the package, hashes what it retrieves, and files
   a human review queue entry when the hash changes. It never edits a CSV
   or a document. See [monitoring/README.md](monitoring/README.md).

## 2. The graph as foundation

`graph/` is the foundation every other component stands on. The graph is
a directed acyclic graph built entirely from the CSVs and the triage
open items — no hand-written nodes, no external data.

- **Build:** `python3 -m graph.build` (or `python3 scripts/build_graph.py`).
  Reads the eight CSVs plus the open-item list in `graph/schema.py`,
  writes `graph/graph.json` and `graph/graph.graphml`. Build date is
  data-derived: the maximum `Snapshot_Date` in the data, currently
  **2026-12-04**. The graph version string is
  `6.0.0+2026-12-04+<sha>` where `<sha>` is the SHA-256 of the source
  files read.
- **Inventory (verified 4 December 2026, read from `graph/graph.json`):**
  1,588 nodes, 2,841 edges, 0 cycles, DAG. Schema v2 (see
  `graph/MIGRATION.md`): four node types and four edge types added in
  Pass 7; every v1 node and edge preserved.
  - Nodes by type: requirement 101, obligation 101, iso_item 69,
    nist_subcategory 72, evidence_artifact 741, source 13,
    source_version 14, framework 4, jurisdiction 4, enforcement_event 15,
    effective_date 11, assessment 387, responsible_party 41,
    change_event 9, finding 6. (15 node types.)
  - Edges by type: SATISFIES_PART 326, EVALUATED_NO_MAPPING 61,
    EVIDENCED_BY 811, DERIVED_FROM 297, DEPENDS_ON 99, SUPPORTS 97,
    REQUIRES_REVIEW 89, APPLIES_FROM 101, AFFECTED_BY 15,
    ASSESSMENT_OF 774, APPLIES_TO 101, AFFECTS 64, HAS_FINDING 6.
    (13 edge types present in this build. The schema defines 15 edge
    types; SUPERSEDES and CONFLICTS_WITH are defined with their meanings
    but have **zero** edges in this build — no supersession is recorded
    in the data and no conflict rule or conduct taxonomy exists. See
    `graph/schema.py` `EDGE_MEANINGS`.)
  - The 387 mapping edges (326 SATISFIES_PART + 61
    EVALUATED_NO_MAPPING) reconcile exactly with the CSV mapping rows.
- **Schema:** `graph/schema.py` defines the 15 node types, the 15 edge
  types with a one-sentence meaning each, the allowed
  (source type, edge type, target type) triples, the required attributes
  per node/edge type, the package's expected counts (`EXPECTED`), and the
  15 open triage items (`OPEN_ITEMS`) that become `enforcement_event`
  nodes. The schema is the contract: `graph/engine.py` `validate()`
  checks a built graph against it. Schema v2 (Pass 7) adds the
  `assessment`, `responsible_party`, `change_event`, and `finding`
  node types and the `ASSESSMENT_OF`, `APPLIES_TO`, `AFFECTS`, and
  `HAS_FINDING` edge types; see `graph/MIGRATION.md`.
- **Engine:** `graph/engine.py` provides `load_graph`, `node_index`,
  `adjacency`, `neighbors`, `bfs`, `validate`, `impact` (mapping-subgraph
  traversal, depth 2 by default), `propagate` (full-graph BFS, all edge
  types, unlimited depth), `detect_cycles`, `find_orphans`,
  `lookup_provenance`, and (Pass 7) `detect_conflicts`,
  `dependency_analysis`, `subrequirements`, `provenance_chain`,
  `provenance_summary`, `uncertainty_summary`,
  `impact_with_uncertainty`, and `check_integrity`. Every node and edge
  carries provenance (source file + reference), so any graph fact can
  be traced back to the CSV row or triage item it came from.
- **Exports:** `graph/export.py` writes the JSON and GraphML serialisations
  (sorted keys, deterministic ordering) and reads them back.
- **Docs:** `graph/README.md` (node/edge tables, counts, how to rebuild)
  and `graph/INTERFACE.md` (the engine's public functions and their
  contracts).

## 3. Core engine independent of interface

The analysis core — the graph engine (`graph/`), the derived-score engine
(`scripts/regulatory_intelligence.py`), and the algorithms
(`algorithms/`) — does not depend on the interface, and the interface
does not contain analysis logic.

- `interface/server.py` imports the graph engine and the regulatory
  intelligence engine with `importlib` / `sys.path` and calls them; it
  never re-implements a traversal, a score, or a mapping rule. Numbers
  shown in the app come from those imports.
- `interface/` reads monitoring state read-only (the review queue).
- The same core is exercised three ways with identical results: the
  algorithm CLI, the interface's API routes, and the unit tests. If a
  number differs between the CLI and the interface, one of them is
  reading a stale build — rebuild the graph and re-check.

## 4. Module map

| Component | Files | What it does |
|---|---|---|
| Data | `california-preview/data/`, `eu-ai-act/data/`, `nist-ai-rmf/data/`, `colorado/data/` (8 CSVs) + per-framework `docs/` | The crosswalk itself: requirements, mappings, methodology, source verification, triage. The only hand-authored content in the package. |
| Graph | `graph/schema.py`, `graph/build.py`, `graph/engine.py`, `graph/export.py`, `graph/__init__.py`, `graph/graph.json`, `graph/graph.graphml`, `graph/README.md`, `graph/INTERFACE.md` | Knowledge graph: build, validate, traverse, export. |
| Algorithms | `algorithms/__init__.py` (registry), `algorithms/common.py` (shared loaders), `algorithms/alg1_dependency.py` … `algorithms/alg5_uncertainty.py`, `algorithms/collision_detection.py`, `algorithms/volatility_forecasting.py`, `algorithms/control_survivability.py`, `algorithms/source_integrity.py`, `algorithms/coverage_optimizer.py`, `algorithms/claim_evidence.py`, `algorithms/contradiction.py`, `algorithms/change_propagation.py`, `algorithms/divergence_engine.py`, `algorithms/evidence_integrity.py`, `algorithms/blind_spot.py`, `algorithms/adversarial.py`, `algorithms/cli.py` | The 10 Part 3 algorithms + the claim-evidence heuristic + the 6 Pass 7 algorithms A–F. See [ALGORITHM_CATALOG.md](ALGORITHM_CATALOG.md). |
| Monitoring | `monitoring/adapters.py`, `monitoring/monitor.py`, `monitoring/politeness.py`, `monitoring/normalize.py`, `monitoring/classify_change.py`, `monitoring/impact.py`, `monitoring/pipeline.py`, `monitoring/config.json`, `monitoring/review_queue.json`, `monitoring/snapshots/.gitkeep`, `monitoring/README.md` | Change detection for the 34 configured cited sources: SHA-256 hashing, versioned snapshots, human review queue, plus the Pass 7 pipeline (normalisation, change classification, requirement-level impact, reproducible reports). No snapshots exist yet (first scheduled run 18 February 2027); every source reports UNKNOWN until then. Scheduling is cron-based by design — no daemon or cron is installed. |
| Interface | `interface/server.py`, `interface/app.html`, `interface/cli.py`, `interface/__init__.py`, `interface/registry.py`, `interface/API.md`, `interface/README.md` | Local stdlib HTTP server (see §5). |
| Benchmarks | `benchmarks/datasets.py`, `benchmarks/harness.py`, `benchmarks/metrics.py`, `benchmarks/benchutil.py`, `benchmarks/datasets/bench_*.json`, `benchmarks/__init__.py`, `benchmarks/README.md` | 12 synthetic datasets with hand-derived ground truth, harness, metrics, plus 6 Pass 7 algorithm datasets. See [BENCHMARKS.md](BENCHMARKS.md) and [PASS7_BENCHMARK_REPORT.md](PASS7_BENCHMARK_REPORT.md). |
| Scripts | `scripts/audit_main.py`, `scripts/audit_nist72.py`, `scripts/audit_iso_split.py`, `scripts/verify_pass4.py`, `scripts/regulatory_intelligence.py`, `scripts/check_links.py`, `scripts/diff_report.py`, `scripts/build_graph.py`, `scripts/test_regulatory_intelligence.py` | Verification + derived scores + link checking + diffing. `regulatory_intelligence.py` computes the derived scores documented in [REGULATORY_INTELLIGENCE.md](REGULATORY_INTELLIGENCE.md). |
| Tests | `tests/test_graph.py`, `tests/test_monitoring.py`, `tests/test_algorithms_a.py`, `tests/test_algorithms_b.py`, `tests/test_algorithms_c.py`, `tests/test_algorithms_def.py`, `tests/test_benchmarks.py`, `tests/test_interface.py`, `tests/test_contradiction.py`, `tests/test_check_links.py`, `tests/test_security.py`, `tests/fixtures/` (8 files) | 536 stdlib-unittest tests, no network. |
| Docs (root) | `README.md`, `CHANGELOG.md`, `CHANGE_MANIFEST.md`, `PASS7_CHANGE_MANIFEST.md`, `PASS7_KNOWN_LIMITATIONS.md`, `PASS7_ALGORITHM_RESEARCH_REPORT.md`, `PASS7_BENCHMARK_REPORT.md`, `CONTRIBUTING.md`, `REGULATORY_INTELLIGENCE.md`, `BENCHMARKS.md`, `ARCHITECTURE.md`, `ALGORITHM_CATALOG.md`, `RESEARCH_METHODOLOGY.md`, `DATA_PROVENANCE.md`, `SECURITY.md`, `ROADMAP.md`, `ISO-42001-CONTROLS.md`, `KNOWN_LIMITATIONS.md`, `AUDIT_REMEDIATION_REPORT.md`, `INDEPENDENT_AUDIT_REPORT.md`, `INDEPENDENT_AUDIT_REPORT_PASS6.md`, `NOTICE.md`, `LICENSE` | Package documentation. `CHANGE_MANIFEST.md` is the authoritative per-change record for Pass 6; `PASS7_CHANGE_MANIFEST.md` is the same for Pass 7. |

## 5. The interface

`interface/` is a local, read-only viewer. It is not a service and not a
deployment target.

- **Server:** `interface/server.py` — Python standard library
  `ThreadingHTTPServer`, binds `127.0.0.1` only, default port **8765**.
  Start it with `python3 -m interface.server [--port 8765]` or the thin
  wrapper `python3 -m interface.cli --port 8765`.
- **Routes (15):** `/` (serves `app.html`) plus 14 API routes in the
  `ROUTES` registry in `server.py`: `GET /api/frameworks`,
  `GET /api/search`, `GET /api/requirement/<id>`,
  `GET /api/control/<id>`, `GET /api/gaps`, `GET /api/compare`,
  `GET /api/sources`, `GET /api/neighbors`, `GET /api/impact`,
  `GET /api/intelligence`, `GET /api/monitoring/queue`,
  `GET /api/monitoring/status`, `GET /api/algorithms`,
  `GET /api/algorithms/<slug>`, `GET /api/export`. The `ROUTES` table
  is the extension point: a new endpoint is one table entry plus its
  handler.
- **App:** `interface/app.html`, 25,858 bytes, a single file with no
  external resources, 11 views (framework selector, obligation search,
  ISO 42001 mapping explorer, unresolved gaps, dependency explorer,
  framework comparison, source histories, impact analysis runner,
  intelligence dashboard, monitoring queue, export buttons). Every view
  shows the relevant honesty caveat next to the numbers it displays.
- **Safety:** path traversal returns 400, POST returns 405, unknown ids
  return 404, and no traceback is leaked to the client (verified by
  `tests/test_interface.py`, 64 tests).
- **Static export:** `python3 -m interface.server --export <outdir>`
  dumps every API response as static JSON/CSV files (355 files) so the
  interface is usable without running a server.

## 6. How to run everything

All commands run from the package root. Python 3, standard library only,
no network access except the opt-in monitoring / link checks. No
credentials are needed for any command.

```bash
# Verification (the checks that must pass before any release)
python3 scripts/verify_pass4.py            # full suite: 154 checks
python3 scripts/audit_main.py             # counts, duplicates, orphans, dates
python3 scripts/audit_nist72.py           # NIST: 72 AI RMF Core subcategories
python3 scripts/audit_iso_split.py        # ISO: 69 mapped items = 31 + 38
python3 scripts/regulatory_intelligence.py # derived scores (exit non-zero on failure)
python3 scripts/regulatory_intelligence.py --impact CA-SB53-22757-12

# Tests (536 tests, all passing as of 4 December 2026)
python3 -m unittest discover -s tests

# Graph
python3 -m graph.build                     # rebuild graph.json + graph.graphml
python3 scripts/build_graph.py            # thin wrapper for the same build

# Algorithms (all 17 ids work; algorithms 4 and B need --node and --change-kind)
python3 -m algorithms.cli --list
python3 -m algorithms.cli 1
python3 -m algorithms.cli 4 --node CA-SB53-22757-12 --change-kind provision
python3 -m algorithms.cli 6 --json /tmp/alg6.json
python3 -m algorithms.cli A
python3 -m algorithms.cli B --node CA-SB53-22757-12 --change-kind provision
python3 -m algorithms.cli C
python3 -m algorithms.cli D
python3 -m algorithms.cli E
python3 -m algorithms.cli F

# Monitoring (read-only until a check is requested; --check fetches live)
python3 -m monitoring.monitor --list-sources
python3 -m monitoring.monitor --check <source_id>
python3 -m monitoring.monitor --scheduled
python3 -m monitoring.monitor --review-queue

# Benchmarks (exits 0; F-3 closed in Pass 7 Phase 1 — see BENCHMARKS.md §5)
python3 -m benchmarks.harness --all --json /tmp/benchmarks.json

# Interface
python3 -m interface.server --port 8765   # http://127.0.0.1:8765
python3 -m interface.server --export <outdir>

# Link check (opt-in network; 401/403/429 are BLOCKED, not DEAD)
python3 scripts/check_links.py
```

## 7. Determinism notes

- **Build date is data-derived, not wall-clock.** `graph/build.py`
  takes the maximum `Snapshot_Date` across the data (currently
  2026-12-04). Rebuilding on a different day with unchanged data
  produces the same build date and the same version string.
- **Byte-identical rebuilds.** Exported JSON/GraphML use sorted keys and
  deterministic ordering. Verified 4 December 2026: building twice from
  the same data produces byte-identical `graph.json` and
  `graph.graphml` (compared with `cmp`). The CI workflow
  (`.github/workflows/ci.yml`) re-checks this on every push and pull
  request.
- **No timestamps in outputs.** No algorithm, script, or export embeds
  the current time; dates in outputs come from the data
  (`Snapshot_Date`, `Date_Accessed`, `Effective_Date`) or from the
  fixed reference date 2026-12-04 used by the algorithms and benchmarks.
- **No randomness in outputs.** The algorithms are deterministic
  (verified for algorithm 1: two runs produce byte-identical JSON).
  Where a tie-break exists it is a stated rule (for example, greedy set
  cover breaks ties by first appearance), not a random choice.
- **Generated files are not package files.** The audit scripts write
  `*.json` findings next to themselves when run, and the test runs
  create `__pycache__` directories; neither is part of the package
  inventory (`scripts/verify_pass4.py` excludes both), and neither is
  committed.
