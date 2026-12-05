# Crosswalk API — Pass 7 endpoints

Read-only JSON API over the Pass 5 crosswalk data plus the Pass 7
algorithms and the monitoring pipeline. Standard library only;
binds **127.0.0.1 only**; only GET is served (other methods get
405). This document covers the endpoints added in Pass 7. The
Pass 6 routes (`/api/frameworks`, `/api/search`,
`/api/requirement/<id>`, `/api/control/<id>`, `/api/gaps`,
`/api/compare`, `/api/sources`, `/api/neighbors`, `/api/impact`,
`/api/intelligence`, `/api/monitoring/queue`, `/api/export`) are
documented in `interface/README.md` and unchanged.

## Response conventions

Success is the payload dict itself as JSON 200 — there is no
success envelope, matching the existing routes. Errors are JSON
`{"error": ..., "status": ...}`:

| Status | Meaning |
|---|---|
| 400 | Bad input: unknown id, malformed parameter, out-of-range pagination, unknown filter value. The message names the problem and the expected values. |
| 404 | Unknown route, unknown requirement / control / node / algorithm slug. |
| 405 | Non-GET method (or HEAD). |
| 503 | The endpoint is registered but its algorithm module has not been built yet. The message names the missing module. This is an honest "not yet available", never a fabricated result. |
| 500 | Internal error. No traceback or internals are returned. |

No traceback or internal detail is ever returned to the client.
Query strings are length-capped (2048 total, 200 per value);
over-long input is a 400.

## Pagination

List endpoints accept `?limit=` (default 50, 1–200) and
`?offset=` (default 0, ≥ 0). Both must be plain integers; anything
else is a 400. A paginated response carries:

```json
"pagination": {"limit": 50, "offset": 0, "total": 457,
               "returned": 50, "has_more": true}
```

`total` is the count after any filter, before paging. Results are
deterministic: algorithm outputs are sorted by the engine
(contradiction findings by Req_ID / Control_ID / kind; divergence
pairs by framework pair then requirement ids), so paging through a
list in order is reproducible.

## Algorithm endpoints

`GET /api/algorithms` — the registry index: one entry per Pass 7
algorithm with its slug, endpoint, name, description, and live
`available` flag (checked against the tree at request time, not
assumed from the registry file).

`GET /api/algorithms/<slug>` — run one algorithm. The handler
validates the inputs, calls the engine in `algorithms/`, and
formats the result. It contains **no analysis logic of its own**.

| Slug | Algorithm | Parameters | Paginated list |
|---|---|---|---|
| `contradiction` | A — Gap/Strength Contradiction Detector | `kind` (optional filter), `limit`, `offset` | `findings` |
| `change-propagation` | B — Change Propagation Engine | `node` (required), `change_kind` (required), `limit`, `offset` | `items` |
| `cross-jurisdictional-divergence` | C — Cross-Jurisdictional Divergence Engine | `pair` (optional, e.g. `CA-EU`), `limit`, `offset` | `pairs` |
| `evidence-integrity` | D — Evidence Integrity | `limit`, `offset` | `requirements` |
| `blind-spot` | E — Blind Spot Discovery | `status` (`CONFIRMED`/`HYPOTHESIS`), `category`, `limit`, `offset` | `findings` |
| `adversarial` | F — Adversarial Crosswalk Validation | `limit`, `offset` | `cases` |

### `GET /api/algorithms/contradiction`

Runs the detector over all 387 mapping rows (as of the current
data: 387 rows scored, 6 findings, all kind
`none_strength_substantive_evidence`, 6 flagged rows).

```json
{
  "algorithm": "Gap/Strength Contradiction Detector",
  "algorithm_id": "contradiction",
  "rows_scored": 387,
  "findings_count": 6,
  "flagged_rows": ["CA-... x 9.1", "..."],
  "counts_by_kind": {"none_strength_substantive_evidence": 6},
  "kind_filter": null,
  "findings": [{"row_id": "...", "req_id": "...", "control_id": "...",
                "kind": "none_strength_substantive_evidence",
                "fields": ["Match_Strength", "Evidence_Examples"],
                "strength": "None", "reason": "...", "evidence": "..."}],
  "pagination": {"limit": 50, "offset": 0, "total": 6,
                 "returned": 6, "has_more": false},
  "caveats": {"findings": "Findings are REVIEW ITEMS, not errors ...",
              "confidence": "High confidence measures ..."}
}
```

`kind` must be one of the eight detector kinds
(`partial_strength_total_denial`, `none_strength_partial_help`,
`partial_strength_no_evidence`, `none_strength_substantive_evidence`,
`gap_rationale_disagreement`, `overstated_equivalence`,
`source_claim_contradicted`, `full_strength_not_full`); anything
else is a 400. Findings are review items, not errors — a finding
never proves a mapping wrong, and the detector is lexical, not
semantic.

### `GET /api/algorithms/change-propagation?node=<id>&change_kind=<kind>`

`node` is required and must be a graph node (requirement id,
`iso-<control>`, or `source-<hash>` — the same ids
`/api/neighbors` accepts); unknown nodes are 404.
`change_kind` is required and must be one of `source`,
`provision`, `effective_date`, `interpretation`; anything else is
a 400. The result is the engine's report (1,583 items scored for
`CA-SB53-22757-12` + `provision`), with `items` paginated.
Classifications are predictions from graph structure and row
provenance, not legal conclusions — see the engine's
`prediction_marker` in the response.

### `GET /api/algorithms/cross-jurisdictional-divergence?pair=<F1>-<F2>`

Without `pair`, all cross-framework requirement pairs are compared
(3,436 pairs for the current data). With `pair`, one framework pair
only, e.g. `CA-EU` (720 pairs). `pair` must be two different
framework codes (`CA`, `EU`, `NIST`, `CO`) joined by `-`; anything
else is a 400. `pairs` is paginated. No equivalence verdict is ever
emitted: classifications are structured comparisons for human
review.

### `GET /api/algorithms/evidence-integrity`

One evidence-quality score per requirement (101 rows), with
component scores, the limiting component, and a low-integrity flag
per row, plus per-framework rollups. `requirements` is paginated.

### `GET /api/algorithms/blind-spot?status=&category=`

457 findings for the current data (447 CONFIRMED, 10 HYPOTHESIS).
`status` filters to `CONFIRMED` or `HYPOTHESIS`; `category`
filters to one of the seven categories
(`control_without_supporting_requirements`,
`inadequate_implementation_coverage`,
`inconsistent_jurisdictional_treatment`,
`mapping_without_adequate_evidence`, `no_partial_requirement`,
`unmapped_requirement`, `unresolved_dependency`); unknown values
are 400. The response carries `counts_by_category`,
`counts_by_status`, the paginated `findings`, and the engine's
disclaimer. HYPOTHESIS findings are inferred patterns that must
not be presented as confirmed gaps. (`per_requirement` is not
returned: it is derivable from the findings by subject.)

### `GET /api/algorithms/adversarial`

18 adversarial cases (benchmark fixtures) with expectation
matches/mismatches, a confusion summary (precision / recall / F1),
and per-type detection rates. `cases` is paginated. Detection
rates measure the platform's detectors against these cases, not
against the space of all possible bad mappings.

### When an algorithm is not yet available

If a module has not been built yet, its endpoint answers 503:

```json
{"error": "algorithm 'change-propagation' is not yet available: module 'algorithms.change_propagation' has not been built yet", "status": 503}
```

The endpoint, its validation and its schema are real; only the
engine is missing. The endpoint flips to live automatically the
moment the module is importable — no server change is needed. The
registry lives in `interface/registry.py`: endpoint slug →
(module path, entry-point function name, description, parameters).
The entry-point contract is `run()` or `run(pkg_root=...)` plus the
endpoint's own parameters; the result must be a JSON-serialisable
dict.

## Monitoring status

### `GET /api/monitoring/status`

Live pipeline state, read fresh from `monitoring/` on every
request by the monitoring module (config, review queue, snapshot
directory) — not the startup snapshot served by `/api/sources`,
which can lag after a monitor run.

```json
{
  "schema_version": 1,
  "checked_at": "2026-12-04T...",
  "sources_tracked": 34,
  "snapshots_total": 0,
  "review_queue": {"total": 0, "pending": 0,
                   "reviewed": 0, "dismissed": 0},
  "due_now": ["eu-ai-act-consolidated", "..."],
  "due_count": 34,
  "next_due": [["eu-ai-act-consolidated", "2026-12-04"], "..."],
  "sources": [{"source_id": "...", "url": "...", "adapter": "...",
               "classification": "final_regulation",
               "check_interval_days": 30, "triage_item": ["EU-U-01"],
               "snapshots": 0, "last_checked": null, "due": true,
               "next_due": "2026-12-04"}],
  "not_seeded": [{"triage_item": "EU-U-05", "reason": "..."}],
  "note": "The monitor never edits the datasets. ..."
}
```

## Static export

`python3 -m interface.server --export <outdir>` additionally writes
`algorithms.json` (registry index),
`algorithms-contradiction.json` (the contradiction report),
and `monitoring-status.json` (live pipeline state at export time).
Endpoints whose modules are unavailable are not exported as files
(their 503 is a live answer, not a static document).
