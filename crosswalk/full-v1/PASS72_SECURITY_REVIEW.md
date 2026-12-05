# Pass 7.2 Phase 9 — Security and Reliability Review

Date: 4 December 2026 (EST). Reviewer: Phase 9 worker.
Working copy: the Pass 7.2 working copy (Pass 7.1 baseline:
222 files; verify 153/153, PQC validation 59/59, tests 588/588,
benchmarks 45/0/1; Python 3.12.3, stdlib-only).
Scope note: this review ran concurrently with other Pass 7.2 phases
landing files in the same working copy. The file count moved
222 → 254 during the review; the verify and full-suite failures
observed are traced to those concurrent landings in §7, not to
Phase 9 changes. No file outside this working copy was touched;
the Pass 7.1 working copy (including `pqc/hub/`)
was not touched, and nothing was pushed or committed.

**Verdict: 0 Critical, 0 High, 11 Low, 9 Informational.**
All 11 Low findings are fixed in this change, each with a
regression test in `tests/test_security72.py` (48/48). No finding
allows code execution, data modification across a trust boundary,
or credential exposure in the shipped code. No security
certification is claimed by this review or by the package.

## 1. Scope and method

### 1.1 Scope

Everything in the working copy, with emphasis on the new Pass 7.1
surface not covered by the Pass 7 review:

* `pqc/` — all 15 Python files: the A/B/G algorithm prototypes and
  their shared loaders (`pqc/algorithms/`), the risk model
  (`pqc/risk_models/pqc_risk.py`), the maturity rubric
  (`pqc/migration_maturity/maturity.py`), the hub self-check
  (`pqc/hub/self-check-scoring.py`), the graph merge
  (`pqc/graph/merge_pqc_graph.py`), the validator
  (`pqc/validation/validate_pqc.py`), and the asset schema
  (`pqc/asset_schema/asset_inventory_schema.json`, data-only).
* The interface API (`interface/server.py`, `interface/registry.py`,
  `interface/app.html`) — including the question of whether any PQC
  route exists (answer: none — see §3).
* The files the Pass 7 review explicitly left unreviewed:
  `algorithms/change_propagation.py`,
  `algorithms/divergence_engine.py`, `monitoring/classify_change.py`,
  `monitoring/impact.py`, `algorithms/adversarial.py`, the
  `/api/algorithms/<slug>` handler wiring, and the `--pipeline`
  CLI wiring (`monitoring/pipeline.py`).
* The Pass 6/7 controls re-checked live or by test (§6).
* The review dimensions in the directive: input validation, path
  traversal, injection, unsafe deserialization, file upload
  handling, authentication boundaries, authorization boundaries,
  secrets management, dependency vulnerabilities, API input limits,
  denial-of-service exposure, logging of sensitive information,
  data retention, temporary file handling, error handling.

### 1.2 Method

* Read every `pqc/*.py` file end to end, and the previously
  unreviewed files listed above, plus `monitoring/politeness.py`,
  `monitoring/monitor.py`, `monitoring/pipeline.py`,
  `interface/server.py` (full), `benchmarks/benchutil.py`,
  `scripts/check_links.py`, and the `interface/app.html` output
  sites.
* AST + grep scans over the whole tree (including `pqc/` and
  `research/`, which the existing scans missed — see P72-10):
  `eval` / `exec` / `pickle` / `marshal` / `yaml` / `subprocess` /
  `os.system` / `shell=True` / `__import__`; network call sites;
  `open()` / write sites; secret-like filename and content
  patterns (private-key headers, `AKIA…`, `ghp_…`, `sk-…`).
* Live probes against loopback servers only (never against real
  hosts, never exfiltrating, never touching real credentials):
  SSRF / redirect / userinfo behaviour of `validate_public_url`
  and `fetch_url`; whether urllib transmits URL userinfo
  (it does not in Python 3.12 — the request fails before
  reaching the server; the hazard was error-message echo, P72-8).
* Malformed-input probes with local fixtures only
  (`/tmp/probe72*.py`, kept out of the package): traversal names,
  wrong-typed inventory fields, `inf`/`nan`/bool/string numbers,
  oversized files (6 MB JSON, 21 MB CSV), credentialed URLs,
  schema-shaped inventories.
* Ran `tests/test_security.py` (40/40), the new
  `tests/test_security72.py` (48/48), the affected-module set
  (249/249), the full suite, `scripts/verify_pass4.py`, and
  `pqc/validation/validate_pqc.py` (§7).

## 2. Threat model and security boundaries

**Threat model (one paragraph).** The package is a static
regulatory dataset plus a stdlib-only, offline-by-default local
tool: there is no user-account system, no database, no hosted
deployment, and no multi-tenant service. The untrusted inputs are
(1) public regulatory source content fetched by the monitor
(hostile or malformed pages, oversized payloads, markup, path
segments), (2) human-authored CSV/JSON data in the package,
(3) operator-supplied file paths and CLI flags, and — new in
Pass 7.1 — (4) customer-supplied cryptographic inventories,
self-check answers, and evidence records fed to the PQC
prototypes. The threats are: code execution from retrieved or
supplied data; SSRF from a crafted fetch target; path traversal
from an identifier or filename; misleading output (a wrong score,
a silent misclassification, a stale verification presented as
current); and cross-customer exposure through shared processing,
caching, or workspace storage if the prototypes are ever wired
into a service. The controls are: never execute retrieved or
supplied content; never let it choose a filesystem path; cap
every read; validate every input at the boundary and fail loudly
with a typed input error instead of crashing or mis-scoring; keep
the interface on loopback only; and keep customer inputs
in-memory only, never persisted.

**Security boundaries.**

* **Network boundary:** the only network calls are the opt-in
  monitor fetches (`monitoring/politeness.py:fetch_url`,
  30 s timeout, 5 MB cap, 5 s per-host interval, robots.txt,
  SSRF guard, same-registrable-domain redirect guard) and the
  opt-in `scripts/check_links.py` (same guards since Pass 7).
  Everything else — all algorithms, the graph build, the
  benchmarks, the interface, the PQC prototypes — is offline.
  No code disables TLS verification.
* **Localhost boundary:** `interface/server.py:make_server`
  refuses any host other than `127.0.0.1`. There is no
  authentication or authorization layer: any local user (or
  local process) can query the API. That is the documented
  design for a single-operator viewer, not a service; do not
  bind it elsewhere and do not put it behind a reverse proxy
  without adding authentication first (see I-7).
* **Operator-trust boundary:** CLI flags (`--pkg-root`,
  `--json` / `--export` / `--out` paths, `--fixture`,
  inventory/catalogue file arguments) are trusted input by
  design (L-7): code from the named tree is imported and
  executed, and output paths are written wherever named. The
  operator chooses the tree. This is unchanged.
* **Human-review boundary:** the monitor never edits data. A
  detected change goes to `monitoring/review_queue.json`; only
  a reviewer who has read the changed source changes a CSV.
  The PQC watchlist (`pqc/monitoring/watchlist.csv`) is
  validated data only — no code fetches it; a watchlist URL
  reaches the network only if the operator seeds it into
  `monitoring/config.json`, where the SSRF guard applies.
* **Customer-data boundary (new in 7.1):** PQC prototype inputs
  (inventories, self-check answers, evidence records) are
  processed in-memory only. No PQC module writes customer data
  to disk, to a cache, or to shared workspace storage; no PQC
  route exists in the interface (§3); there is no shared cache
  anywhere in the package (the interface `Store` is per-process
  and holds package data only). Two customers' data therefore
  cannot meet through this package as shipped — there is no
  multi-tenant path. The gap is upstream of that boundary: the
  published asset-inventory schema is not enforced by any code
  (I-1), so a schema-conformant inventory is silently
  misread as "no crypto recorded" instead of being rejected.
* **What is not a boundary:** CSV/JSON files in the package
  are trusted after the human review that put them there, but
  are still treated as data (parsed, never executed; size-capped
  on load). The `pqc/hub/` website build (Lovable/Supabase) is
  a separate track and is **not** covered by this review.

## 3. New Pass 7.1 surface — what was checked

* **Interface PQC routes: none exist.** `grep -ri pqc
  interface/` returns nothing; the route table in
  `interface/server.py` has no PQC endpoint, and
  `interface/registry.py` registers only the six Pass 7
  algorithms. The `/api/algorithms/<slug>` handler wiring
  (unreviewed in Pass 7) was read: slugs are validated against
  the registry table, never used as import paths; parameters
  (`kind`, `node` + `change_kind`, `pair`, `status`,
  `category`) are allow-listed; pagination is bounded
  (limit 1–200, offset ≥ 0, integers only); a non-dict
  algorithm result is a 500; a `ValueError` from a module is a
  400. No defect found there.
* **Asset-schema import path: no code path exists.** Nothing
  reads `asset_inventory_schema.json` except the validator's
  shape check, and no loader reads
  `asset_inventory_template.csv`. The A/B prototypes accept a
  different shape (nested `crypto: [{algorithm_id, …}]`)
  from the schema's per-row shape (flat, one `algorithm_id`
  per row). A schema-conformant inventory fed to capability A
  is therefore reported entirely `unassessed` — demonstrated
  (§4, I-1). This is an integrity gap, not an injection or
  traversal hole.
* **Risk model (`pqc_risk.py`): verified strict.** Ordinal
  inputs must be ints 0–4 (bools rejected), years must be
  finite numbers ≥ 0 (`nan`/`inf` rejected), unknown fields
  and unknown evidence levels raise `ValueError`. This is the
  validation standard the B prototype failed to meet (P72-3).
* **Self-check (`self-check-scoring.py`):** answers are
  translated against the questionnaire's option ids (unknown
  ids raise `ValueError`); risk takes the most conservative
  value, maturity the least evidence; everything self-reported
  carries evidence `"reported"`. Gaps fixed in P72-4/P72-6.
* **Monitoring watchlist:** 16 rows, all URLs `https?` or
  `PENDING`; validated strictly by `validate_pqc.py`
  (unique ids, URL-or-PENDING, required fields non-empty).
  Not fetched by any code.
* **Graph merge (`merge_pqc_graph.py`):** base graph is
  read-only input; refuses to write over it; id collisions,
  duplicate ids, unknown edge endpoints, and non-proposal
  node/edge types all fail loudly; base nodes/edges are
  verified preserved attribute-for-attribute. No defect found.
* **Validator (`validate_pqc.py`):** CSV cap 10 MB, JSON cap
  50 MB, URL regex, ragged-row detection, cross-reference
  checks. No defect found. Minor: `_collect_ids` /
  `_file_refs` recurse over JSON structure (I-9).
* **`pqc/algorithms/common.py`:** fragment loaders cap JSON
  at 50 MB; `parse_date` never raises. Traversal in
  `load_benchmark_dataset` fixed (P72-1).
* **Previously unreviewed files:** `change_propagation.py`
  (BFS over a fixed graph, candidates capped at 25 in output
  lists, `ValueError` on unknown node/kind — no defect),
  `divergence_engine.py` (no file/network I/O — no defect),
  `classify_change.py` (quoted lines capped at 50 — no
  defect), `impact.py` (one uncapped CSV loader fixed, P72-9),
  `adversarial.py` (one uncapped fixture loader fixed, P72-9),
  `pipeline.py` (config SHA capped at 5 MB; report writing
  goes to an operator-chosen path; non-atomic write, I-4).

## 4. Findings

### Critical — none. High — none.

### Low (all fixed, regression-tested)

| ID | Finding | Fix |
|---|---|---|
| P72-1 | `pqc/algorithms/common.py:load_benchmark_dataset` joined a caller-supplied name onto the datasets dir unvalidated — `"../../../graph/graph"` loaded `graph.json` from outside the directory (D9 pattern). Demonstrated pre-fix. | Name must match `^[A-Za-z0-9_.-]+$`; resolved path must stay inside the datasets dir (mirrors the D9 fix in `benchmarks/benchutil.py`). |
| P72-2 | `pqc/algorithms/pqc_a_dependency.py:_check_inventory` crashed with bare `AttributeError`/`TypeError` on malformed customer inventories: string `crypto`, non-dict crypto entry, unhashable `algorithm_id` (list), non-string `asset_id` (mixed-type sort crash), non-list inventory. | Strict shape validation; all cases now `DependencyError` before any assessment runs. |
| P72-3 | `pqc/algorithms/pqc_b_exposure.py` silently mis-scored malformed inputs: float sensitivity 4.9 truncated to 4, `True` became 1, `"3"` accepted, string lifetime crashed with bare `TypeError`, `inf`/`nan` lifetimes or horizons accepted — `nan` reported a harvest-exposed asset **LOW priority, score 0.36**. | Strict validation matching `pqc_risk.py`: sensitivity must be int 1–5 (bool rejected); years must be finite numbers ≥ 0; assets must be a list of dicts with string `asset_id`; horizon must be a finite number ≥ 0. All now `ExposureError`. |
| P72-4 | Uncapped JSON reads on operator-supplied files (D5/D6 class): PQC A/B/G `main()` inventory/catalogue loads, `self-check-scoring.py:load_questionnaire`, `maturity.py:load_criteria`. | 50 MB cap on inventory/catalogue loads (shared `pqc_common.load_json_capped`, same bound as `graph/export.py`); 5 MB cap on questionnaire/criteria (same bound class as the monitoring local-JSON cap). CLI entry points return exit 2 with an error line instead of crashing. |
| P72-5 | `pqc/algorithms/pqc_g_lifecycle.py` passed catalogue fields straight to `int()`/`date()`: `deprecated_after=True` silently became year 1 (transition effective 0002-01-01); year 999999 raised a bare `ValueError`; `review_interval_days="abc"` raised a bare `ValueError`; an explicit `0` was silently swallowed by `or DEFAULT` and treated as "unspecified". | `_coerce_year` / `_coerce_review_interval` helpers (bools rejected, digit strings accepted, range-checked, field named in the error); the default applies only when the key is absent/`None`. |
| P72-6 | `pqc/hub/self-check-scoring.py:score_answers` raised bare `AttributeError` (list answers), bare `TypeError` (`None`), and bare `StopIteration` (questionnaire whose result bands cover no level); `maturity.py:assess_maturity` accepted float `2.0` as a criterion score by equality (`2.0 == 2`). | Answers must be a dict (`ValueError`); missing band raises `ValueError`; criterion scores must be real ints 0–2. |
| P72-7 | `interface/server.py:_csv_cell` stripped only space/tab, so a `\r` / `\n` / `\x0b` / `\x0c` / NBSP prefix bypassed the D7 CSV-formula guard (`"\r=2+5…"` passed through verbatim). | `value.lstrip()` with no argument (all Unicode whitespace) for the check; the `'` prefix is still prepended to the original value. |
| P72-8 | `monitoring/politeness.py:validate_public_url` accepted URLs with embedded credentials (userinfo). The pre-fix error messages echo the full URL, so a `user:password@` URL in config had its password copied into the exception text (demonstrated: message contained the password). urllib itself does not transmit URL userinfo as an Authorization header in Python 3.12 (live probe: the request fails before reaching the server), so no live credential transmission was demonstrated — the echo was the real hazard. | Userinfo is refused first, before any other check, with a message naming only the host — so no later error can echo a credentialed URL. Covers `fetch_url`, `check_links.check_one`, and `load_config` (all go through this guard). |
| P72-9 | Three more uncapped loaders in the previously-unreviewed files (D5/D6 class), demonstrated with oversized local fixtures: `monitoring/impact.py:_load_requirements` read a 21 MB requirements CSV (400k rows); `algorithms/adversarial.py:load_fixtures` read a 6 MB fixture JSON; `benchmarks/benchutil.py:load_bench_dataset` read a 6 MB dataset JSON. | 10 MB cap on the requirements CSV (same bound as `graph/build.py`); 5 MB cap on fixture/dataset JSON (same bound class as the monitoring local-JSON cap). |
| P72-10 | The Pass 7 security scans missed the whole Pass 7.1 tree: `tests/test_security.py` `CODE_DIRS` and the `.github/workflows/security.yml` greps listed only the six original directories (`graph/ algorithms/ monitoring/ interface/ benchmarks/ scripts/`). An `eval()` in `pqc/` would not have been caught by either. No violation exists today (verified by scan); the gap was coverage, not a finding of bad code. | Both now cover `pqc/` and `research/`; `pqc` added to the stdlib-scan allow-list. |
| P72-11 | `monitoring/monitor.py:load_config` accepted `check_interval_days: true` — `isinstance(True, int)` is True, so a bool passed as an interval of 1 day. Same bool-hole family as P72-3/P72-5. | Bools explicitly rejected. |

### Informational (documented, no code change)

* **I-1 — Asset-schema import path is unenforced (integrity).**
  The published schema (`pqc/asset_schema/…`) and the A/B
  prototypes disagree on inventory shape (flat per-row vs
  nested `crypto` list), and no code validates an inventory
  against the schema or loads the template CSV. A
  schema-conformant inventory fed to capability A is reported
  entirely `unassessed` — demonstrated with a `CRY-0001`
  row carrying `ALG-CL-02` (RSA-2048). No fix in this phase:
  the correct fix is a schema-conformant adapter (or an
  explicit rejection of non-prototype shapes), which is a
  design decision for the owning workstream, not a security
  patch. Do not quote capability-A verdicts over
  schema-shaped inventories until it lands.
  **ASSEMBLY (2026-12-04): FIXED.** The schema-conformant adapter
  landed: `pqc/algorithms/asset_inventory_adapter.py`
  (`adapt_schema_rows` / `load_schema_csv`, 15 tests in
  `tests/test_asset_inventory_adapter.py`). Flat schema rows group
  by `asset_id` into the prototype shape; the Phase 9 demonstration
  case (`CRY-0001` / `ALG-CL-02`) now assesses as `vulnerable`,
  and the published template CSV adapts and assesses end to end.
  The adapter fails loudly on blank ids, non-integer lifetimes,
  conflicting per-asset values, and missing columns, and it does
  NOT invent a 1..5 `sensitivity` (the schema has no such field):
  capability B raises `ExposureError` naming the missing field
  instead of scoring on a default. The "do not quote" caution above
  is lifted for inventories passed through the adapter.
* **I-2 — No thread cap / rate limit on the interface.**
  `ThreadingHTTPServer` with daemon threads and a 60 s socket
  timeout (L-3) but no thread cap; algorithm endpoints
  recompute the full algorithm on every request with no
  caching. Impact is bounded by the localhost-only bind and
  the small fixed dataset; a local client could still pin CPU
  with repeated `/api/algorithms/*` requests. Acceptable for
  a local viewer; revisit if the interface is ever served
  beyond loopback.
* **I-3 — DNS time-of-check/time-of-use (residual, known).**
  `validate_public_url` resolves at check time; the fetch
  resolves again at request time, and redirect chains are
  re-validated only after the fetch (the request itself cannot
  be undone, only its content discarded). An attacker who
  controls a monitored hostname's DNS could flip its answer
  between check and fetch. Same residual as documented in
  SECURITY.md §6; fixing it needs IP pinning, which the
  monitor deliberately does not do.
* **I-4 — Non-atomic writes; unbounded snapshot retention.**
  `SnapshotStore.save`, `ReviewQueue._save`, and
  `pipeline.write_report` write directly with `open(path,
  "w")` — a crash mid-write leaves a torn JSON file, and two
  concurrent monitor runs can interleave. Snapshots and queue
  records are append-only and never pruned, so the snapshots
  directory grows without bound (slowly: quarterly checks).
  No data-loss event was demonstrated; atomic write
  (temp file + `os.replace`) and a retention policy are
  recommended follow-ups.
* **I-5 — `sys.path.insert(0, …)` in PQC modules.**
  `pqc_a/b/g` insert the package root at the front of
  `sys.path` at import time (same pattern as
  `algorithms/common.py`). A file in the package root can
  shadow a stdlib module for that process. The tree is
  operator-chosen (trusted-input boundary, L-7), so this is
  accepted; prefer import-by-path (as `self-check-scoring.py`
  does) for future modules.
* **I-6 — SECURITY.md is stale on subprocess (Phase 4).**
  SECURITY.md §3 still states "No subprocess … anywhere in
  the new code", but Phase 4's `scripts/run_full_suite.py`
  (landed during this review) imports `subprocess` and calls
  `subprocess.run` with hardcoded stage commands (no
  `shell=True`; the only operator-influenced addition is a
  `--json <path>` data argument). The use was reviewed here
  and is justified — hardcoded argv, no shell, no
  user-controlled command — and `test_security.py` now
  carries a sanctioned exception for that file only.
  The same pattern recurred after this review's test runs:
  Phase 4's `scripts/run_coverage.py` (landed 01:12:59 UTC,
  Dec 5) also imports `subprocess` and runs hardcoded
  `trace` stage commands (no `shell=True`; the only
  operator-influenced argv element is a `--coverdir <path>`
  data argument and an integer `--timeout`). It was reviewed
  here with the same verdict — justified use — but it is
  NOT covered by the sanctioned exception, so
  `test_no_dangerous_calls` fails at end state because of
  it. The exception update belongs to Phase 4 / the
  coordinator, not to this phase: extending a security-test
  exception to bless another phase's file is not a Phase 9
  call. SECURITY.md should be updated to record both
  exceptions; left for the coordinator since Phase 4 owns
  those files.
* **I-7 — No authentication on the interface (by design).**
  The only access control is the `127.0.0.1` bind. Any local
  user or process can read the API, including the monitoring
  queue and snapshot counts. Acceptable for a single-operator
  viewer on a personal machine; it must not be exposed
  beyond loopback without authentication.
* **I-8 — Error logging prints request paths.**
  `interface/server.py:Handler._handle` prints the request
  path to stderr on an internal error; the path includes the
  query string (search terms, ids). Low sensitivity today
  (no secrets travel in query strings), but do not add
  credential-bearing parameters to the API without revisiting.
* **I-9 — Recursive helpers in `validate_pqc.py`.**
  `_collect_ids` and `_file_refs` recurse over JSON
  structure; a deeply nested document could hit the
  recursion limit. In practice the JSON parser rejects
  pathological nesting first. No change.

### Verified clean (no finding)

* **Injection / deserialization / execution:** no `eval` /
  `exec` / `pickle` / `marshal` / `yaml` / `os.system` /
  `subprocess` (except the sanctioned Phase 4 runner, I-6) /
  `shell=True` anywhere in the tree including `pqc/` and
  `research/` (AST scan); the only `__import__` is
  `__import__("sys")` with a string literal. No `pickle.loads`,
  no `yaml.load`. Structured formats read are CSV, JSON
  (stdlib), and GraphML via `xml.etree` (XXE refused by
  ElementTree — re-verified in Pass 6/7).
* **File uploads:** there is no upload path. The interface
  accepts GET only (POST/PUT/DELETE → 405); no request body
  is ever read.
* **Secrets:** no secret-like files (`.pem` / `.key` / `.env` /
  `credentials*` / `*secret*` / `id_rsa*`) and no secret-like
  content (private-key headers, `AKIA…`, `ghp_…`, `sk-…`)
  anywhere in the tree, including `pqc/` (new
  `tests/test_security72.py` P72-10 secrets test).
  The package holds no passwords, API keys, tokens, or
  private keys, and no code path reads one.
* **Dependencies:** stdlib-only across the whole tree
  including `pqc/` (AST scan); there are no third-party
  dependencies to audit and no requirements file.
* **XSS / output escaping:** `interface/app.html` escapes
  every string-valued interpolation (re-verified by
  `test_security.py`, 40/40); source URLs render as links
  only for `http(s)` schemes (D8). The new `_csv_cell`
  whitespace gap is fixed (P72-7).
* **API input limits:** query strings capped (2,048 total /
  200 per parameter), ids matched against loaded data with a
  strict pattern, pagination bounded, search capped at 50
  requirement hits, graph traversal depth capped at 0–4,
  `detect_cycles` iterative with a 500-cycle cap (still holds).
* **Logging of sensitive information:** the only sensitive
  echo found was the credentialed-URL case (P72-8, fixed).
  Monitor logs carry public source URLs and HTTP statuses
  only; benchmark JSON output carries error strings, never
  tracebacks (L-9).

## 5. Customer-data handling (directive question)

Customer documents and uploaded evidence cannot be exposed to
other customers through shared processing, caching, or workspace
storage **in this package as shipped**, because none of those
sharing mechanisms exist: PQC prototype inputs are processed
in-memory only and never written to disk, to a cache, or to any
shared store; the interface has no PQC route and no customer-data
endpoint at all; the interface `Store` is per-process and holds
package data only; and the monitor's only writes are its own
snapshots and review queue (public-source data, not customer
data). The residual risk is not in this package but in how it is
used: the PQC prototypes are operator CLIs over local files, so
customer inventories live in operator-chosen files with
whatever permissions the operator sets — file permissions on
customer inventories are the operator's responsibility, and the
package gives no guidance on that today. The one in-package gap
is I-1: a schema-conformant inventory is silently misread rather
than validated, which is an integrity failure, not a leak.

## 6. Re-check of Pass 6 / Pass 7 residuals

All still hold (verified by the regression suites,
`tests/test_security.py` 40/40 at the time of widening —
39/40 at end state solely because Phase 4's
`scripts/run_coverage.py` landed after the runs, see §7
and I-6 — and `tests/test_security72.py` 48/48), plus the
code reads below):

* **M-1 SSRF guard:** `fetch_url("http://127.0.0.1:…/secret")`
  refused before any request (0 requests reach the server);
  denied ranges including obfuscated literals (`2130706433`,
  `0x7f000001`, `127.1`) refused via DNS resolution. Holds.
* **M-2 redirect guard:** `127.0.0.1 → 10.0.0.1` and
  `a.example.co.uk → b.other.co.uk` refused;
  `a.example.co.uk → b.example.co.uk` allowed. Holds.
* **M-3 snapshot traversal:** `source_id "../../evil-escape"`
  refused; no file escapes the snapshots directory. Holds.
* **D1–D9 (Pass 7):** all nine regression tests pass as
  ordinary tests (no `expectedFailure` decorators remain).
  The D7 fix had a residual gap (control-character prefixes)
  — fixed here as P72-7. The D9 pattern recurred in the PQC
  tree — fixed here as P72-1.
* **Documented residuals, unchanged:** SSRF guard is a
  denylist, not an allowlist; redirect chains re-validated
  only after the fetch (see also I-3); `198.18.0.0/15`
  deliberately not denied (sandbox DNS); `detect_cycles`
  capped at 500; operator CLIs trusted-input-only by design.
  One change to the residual set: L-7's "no subprocess"
  statement now has a sanctioned exception (Phase 4's suite
  runner, I-6).
* **Prior posture counts:** Pass 6 (0/0/3/10) and Pass 7
  (0/0/0/9) fixes all still in place; no regression in any
  of the 40 pre-existing security tests.

## 7. Test results and the concurrent-work caveat

* `tests/test_security72.py` (new): **48/48 OK**.
* `tests/test_security.py` (existing, widened to `pqc/` +
  `research/`): **40/40 OK at the time of widening; 39/40 at
  end state** — the one failure is `test_no_dangerous_calls`
  flagging Phase 4's `scripts/run_coverage.py` (`import
  subprocess`, landed 01:12:59 UTC Dec 5, after this review's
  test runs). Its subprocess use was reviewed here and is the
  same justified pattern as `run_full_suite.py` (hardcoded
  argv, no shell), but it is not covered by the sanctioned
  exception in the test; the exception update belongs to
  Phase 4 / the coordinator (see I-6). No Phase 9 change
  caused it, and this phase did not weaken the test.
* Affected-module set (`test_security`, `test_pqc_*`,
  `test_interface`, `test_monitoring`): **249/249 OK** (run
  before the `run_coverage.py` landing; the set itself is
  unaffected by that file).
* `tests/test_security72.py` + `tests/test_security.py`
  together: **88/88 OK at the time of widening** (before the
  `run_coverage.py` landing described above; at end state the
  pair is 87/88 for the same out-of-scope reason).
* `pqc/validation/validate_pqc.py`: **63/63 pass**
  (baseline 59/59; the +4 checks come from files landed by
  other phases during the review, all passing).
* Full suite (`python3 -m unittest discover -s tests`): the
  count moved during the review as other phases landed tests
  (784 → 813). Two runs are reported honestly:
  (a) 784 tests, 1 failure — `test_no_dangerous_calls`
  flagging `scripts/run_full_suite.py`'s `import subprocess`;
  that failure was a mid-edit artifact (Phase 4's sanctioned
  exception to the same test landed during the run; the test
  passes standalone before and after). (b) 813 tests,
  2 failures + 1 error — all three in the new
  `tests/test_algorithm_validation.py` (another phase's
  tests over `alg2_divergence` / `alg3_evidence` /
  `collision_detection` logic; a `KeyError: 'framework'` and
  two verdict mismatches). None of the modules I changed are
  involved, and none of the three failures is a security
  issue. The final-state targeted runs above (88/88, 249/249)
  are the clean signal for Phase 9's scope.
* `scripts/verify_pass4.py`: **148/153** at review time.
  All 5 failures trace to concurrent landings, none to Phase 9:
  (1) file inventory/count — 32 unexpected files, of which
  exactly 1 is mine (`tests/test_security72.py`, the required
  deliverable); the rest are other phases' files and the
  coordinator's `PASS72_BASELINE_*` records;
  (2) `.py`/`.json` outside allowed dirs — root-level
  `PASS72_*.json` coordinator files;
  (3) `pqc combined graph` mismatch — fresh merge yields
  1612 nodes / 2886 edges vs the shipped file (another phase
  rebuilt it; I never touched graph files);
  (4) prose sweep `'control-titles'` — tripped by other
  phases' `.md` files (`PASS72_PQC_REVIEW_REPORT.md`,
  `PASS72_GRAPH_INTEGRITY_REPORT.md`,
  `PASS72_CHANGES_PHASE3.md`) plus the pre-existing
  `AUDIT_REMEDIATION_REPORT.md`.
  The verify script is baseline-pinned, so any phase's new
  file trips it; the coordinator's inventory update will
  clear these.
* Benchmarks were not re-run in full (no benchmark code path
  changed except the `benchutil` size cap, whose shipped
  datasets are 8–32 KB against a 5 MB cap).

## 8. What was NOT tested

* No live probing against real hosts: all network tests used
  loopback servers or stubs. No SSRF test was run against a
  real internal service (none exists in this environment).
* No fuzzing beyond the targeted malformed-input probes in §1.2.
* No review of the Lovable/Supabase hub website build
  (separate track; `pqc/hub/` in Pass 7.1 untouched per the
  directive) and no review of the live website's auth,
  database, or Supabase configuration.
* No attorney or expert review of any mapping, score, or
  regulatory claim (out of scope for a code security review;
  the package itself is not attorney-reviewed).
* No penetration test, no hosted-deployment review (no hosted
  deployment exists), no review of other phases' in-flight
  files except where they intersect this review
  (`scripts/run_full_suite.py`'s subprocess use, I-6;
  `tests/test_security.py`'s Phase 4 exception).
* No cryptographic review of the PQC algorithms' maths or of
  the risk/maturity scoring weights (correctness questions,
  not security questions); the `nan`-score finding (P72-3)
  is about input handling, not about the scoring model.
* No check that the coordinator's baseline hashes still match
  the working copy — other phases were modifying it throughout
  the review, so a hash comparison would be meaningless until
  all phases land.

## 9. Files changed by this phase

Production code (11 findings fixed): `pqc/algorithms/common.py`,
`pqc/algorithms/pqc_a_dependency.py`,
`pqc/algorithms/pqc_b_exposure.py`,
`pqc/algorithms/pqc_g_lifecycle.py`,
`pqc/hub/self-check-scoring.py`,
`pqc/migration_maturity/maturity.py`, `interface/server.py`,
`monitoring/politeness.py`, `monitoring/impact.py`,
`algorithms/adversarial.py`, `benchmarks/benchutil.py`,
`monitoring/monitor.py`. Tests/CI: `tests/test_security72.py`
(new, 48 tests), `tests/test_security.py` (scan coverage only),
`.github/workflows/security.yml` (grep coverage only).
Full original/new/reason/evidence/verification/impact record:
`PASS72_CHANGES_PHASE9.md`. No existing security test was
weakened; no production behaviour changes except the documented
input rejections and size caps above.
