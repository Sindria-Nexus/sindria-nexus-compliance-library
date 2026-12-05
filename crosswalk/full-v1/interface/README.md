# Crosswalk interface (Pass 6, Part 9)

Read-only web interface over the Pass 5 crosswalk data: a single-page app
plus a JSON API. **Standard library only** — `http.server`, no framework,
no CDN, no third-party packages, no network beyond localhost.

> **NOT YET ATTORNEY-REVIEWED.** This is a public crosswalk, not legal
> advice. The interface displays the package's honesty caveats wherever
> a number appears (next to confidence, coverage, and leverage figures):
> High confidence measures source-reading diligence, not mapping
> correctness; Partial is not a pass; derived scores are analytic
> summaries, not legal conclusions.

## How to run

From the repository root:

```bash
python3 -m interface.server [--port 8765]   # serve on http://127.0.0.1:8765/
python3 -m interface.cli --port 8765        # same, thin wrapper
python3 -m interface.server --export <outdir>  # dump every API response
                                              # as static JSON files, no server
```

The server binds **127.0.0.1 only** (any other `--host` is rejected).
Only GET is served; other methods get 405. There is no write path:
the interface never edits the CSVs, the graph, or the monitoring queue.

## Route table

| Route | What it returns |
|---|---|
| `GET /` | The single-page app (`interface/app.html`) |
| `GET /api/frameworks` | Per-framework counts (requirements, mappings, Partial/None, confidence, ISO items used) + totals + caveats |
| `GET /api/search?q=` | Requirements matching text/citation/theme/id, plus controls matching by ID (max 50 requirement hits) |
| `GET /api/requirement/<id>` | One requirement row + all its mappings (Gap / Rationale / Evidence_Examples / confidence) + provenance |
| `GET /api/control/<id>` | One ISO/IEC 42001 item (`9.1`, `A.7.5`, or `iso-9.1`) + all its mappings across frameworks |
| `GET /api/gaps` | All 61 None mappings + the 6 intentionally unmapped requirements |
| `GET /api/compare?f1=&f2=` | RCI pair (Jaccard) + per-framework counts for two frameworks |
| `GET /api/sources` | 34 monitored sources (config) + 13 graph source URLs + not-seeded reasons + pending queue count |
| `GET /api/neighbors?node=&depth=` | Graph neighbours of a node + BFS reach within `depth` hops (0–4, default 2) |
| `GET /api/impact?node=&depth=` | Multi-hop impact report for a node (graph engine `impact()`, default depth 2, mapping subgraph) |
| `GET /api/intelligence` | Full RI engine summary (leverage, RCI, CCR, EBI, momentum, decay, authority, early warning, concentration) + caveats |
| `GET /api/monitoring/queue` | Review-queue records (all + pending) + snapshot counts |
| `GET /api/monitoring/status` | Live pipeline state (sources tracked, snapshots held, queue depth, due state, next due) — read fresh from `monitoring/` on every request |
| `GET /api/algorithms` | Pass 7 algorithm registry index (slug, name, description, live availability) |
| `GET /api/algorithms/<slug>` | Run one Pass 7 algorithm: `contradiction` (A), `change-propagation` (B, `?node=&change_kind=`), `cross-jurisdictional-divergence` (C, `?pair=`), `evidence-integrity` (D), `blind-spot` (E, `?status=&category=`), `adversarial` (F) — all paginated with `?limit=&offset=` |
| `GET /api/export?format=json\|csv` | Full JSON payload, or all 387 mappings as CSV (download) |

The Pass 7 algorithm endpoints and the monitoring-status endpoint
are documented in full in `interface/API.md` (schemas, parameters,
pagination, the 503 "algorithm not yet available" contract, and the
registry in `interface/registry.py`). An endpoint whose algorithm
module has not been built yet answers 503 with the missing module
named — never a fabricated result — and flips to live the moment
the module is importable, with no server change.

Every API response is JSON except `/` (HTML) and `format=csv`
(`text/csv`). Errors are JSON `{"error": ..., "status": ...}` with
400 (bad input), 404 (unknown route/id), or 405 (non-GET). No traceback
or internal detail is ever returned to the client.

## Input validation

* All ids are matched against the loaded data (requirements, controls,
  graph nodes) — never used as filesystem paths, never passed to
  `eval`/`exec`. Unknown ids → 404; malformed ids → 400.
* Query strings are length-capped (2048 total, 200 per value);
  over-long input → 400. `depth` must be an integer 0–4.
* `f1`/`f2` must be framework codes (`CA`, `EU`, `NIST`, `CO`) and
  different; `format` must be `json` or `csv`.

## Where the numbers come from (no analysis logic here)

The interface contains **no analysis logic of its own**. It loads data
and formats engine results:

* `graph` (package root) — `load_graph`, `neighbors`, `bfs`, `impact`
  for the dependency explorer and impact analysis.
* `scripts/regulatory_intelligence.py` (loaded by path with importlib)
  — `load()` for the CSV tables and `compute()` for the intelligence
  summary; `impact()` is available there too, but the API uses the
  graph engine's `impact()` (same traversal, graph-native).
* `monitoring/config.json`, `monitoring/review_queue.json`, and the
  `monitoring/snapshots/` directory listing — read-only, for the source
  histories and review queue.

Filtering loaded tables for display (search, gaps) is presentation,
not analysis. If a future view needs a computed number, the function
belongs in `graph/` or `scripts/` and the interface calls it — it must
not be implemented in `interface/`.

## Extension point: the `ROUTES` registry

`interface/server.py` holds a `ROUTES` dict mapping
`"METHOD /path/pattern"` → handler function, where a path segment
written as `<name>` captures one validated segment. The dispatcher
(`_match_route` / `dispatch`) is the only code that reads the table.

To register a new endpoint (e.g. wiring in a later Pass 6 algorithm
module), add **one entry plus one handler** — do not edit the server core:

```python
# in interface/server.py
def _my_algorithm(store, params, parts):
    # Validate inputs against the loaded data (see _validate_id etc.),
    # call the engine function, return a JSON-serialisable dict.
    result = my_engine_module.run(store.graph, ...)
    return {"result": result, "caveats": {...}}

ROUTES["GET /api/my-algorithm"] = _my_algorithm
```

Handler contract: `handler(store, params, parts) -> dict` for a JSON
200, or `(status, content_type, body_bytes, headers)` for a non-JSON
response; raise `ApiError(status, message)` for client errors. Query
parameters arrive as `params: {name: [values]}` (already length-capped
by `_parse_query`); validate them with `_validate_query`,
`_validate_id`, `_validate_framework` before use. Static export picks
up new routes only if they are added to `export_all()` as well.

## Static export

`python3 -m interface.server --export <outdir>` writes:

* `frameworks.json`, `gaps.json`, `sources.json`, `intelligence.json`,
  `monitoring-queue.json`, `export.json`, `export.csv`,
  `algorithms.json`, `algorithms-contradiction.json`,
  `monitoring-status.json` (Pass 7: registry index, the
  contradiction report, live pipeline state at export time),
  `search-ca-sb53.json` (one representative search),
* `requirement/<Req_ID>.json` (101), `control/<Control_ID>.json` (69),
* `impact/<Req_ID>.json` (101) and `impact/iso-<Control_ID>.json` (69),
* `compare/<F1>-<F2>.json` (6 pairs),
* `index.json` (manifest of files + route list + caveats).

## App views (`interface/app.html`, one file, no external resources)

Framework selector · obligation search (text or id) · ISO 42001 mapping
explorer (Gap / Rationale / Evidence_Examples per mapping) · unresolved
gaps (None mappings + unmapped requirements) · dependency explorer
(neighbours + multi-hop reach) · framework comparison (RCI + counts) ·
source histories (monitoring config + graph sources + not-seeded) ·
impact analysis runner · intelligence dashboard · monitoring queue ·
export buttons (JSON/CSV download). Every view shows the relevant
honesty caveat next to the numbers it displays.

## Tests

```bash
python3 -m unittest tests.test_interface -v   # from the package root
```

Starts the server on an ephemeral localhost port in a thread and checks
every route with urllib (200 + valid JSON, correct content for a known
requirement/control, search results, gaps, impact for
`CA-SB53-22757-12`, export files), plus adversarial cases (path
traversal `../`, over-long query, unknown id, malformed query string —
all fail safely with 400/404 and no traceback leak). See
`tests/test_interface.py`.
