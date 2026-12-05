# Security — threat model, controls, and reporting

> **NOT YET ATTORNEY-REVIEWED.** This is a public crosswalk, not legal advice.
> **Framework verification dates vary. See each framework directory and source manifest for the applicable verification date.** **Next check:** 18 February 2027.

Date: 4 December 2026.

## 1. What this package is (for security purposes)

A static dataset (CSV + Markdown), a standard-library-only Python
codebase that reads that dataset, a local read-only HTTP viewer, and a
monitoring framework that fetches public pages and hashes them. There is
no user account system, no database, no server-side state beyond the
review queue file, and no deployment target. The interface binds
`127.0.0.1` only and is a viewer, not a service.

## 2. Threat model

Regulatory source content is **untrusted input**. The package ingests
text from public web pages (EUR-Lex, leginfo, leg.colorado.gov, NIST,
court filings, law-firm PDFs), from CSV cells authored by humans, and
from monitoring fetch results. Any of those could contain hostile or
malformed content: oversized payloads, markup or script text, path
segments, unexpected encodings, or content designed to mislead a reader
into changing a mapping. The controls below are designed for that model:
never execute retrieved content, never trust its size or shape, never let
it choose a filesystem path, and never let it reach a mapping without a
human reading it first.

The second threat is **misleading output**: a number presented without
its caveat, a heuristic flag presented as a finding, or a stale
verification presented as current. That is a correctness threat, not a
code-execution threat, and it is handled by the honesty rules in the
documentation (no probabilities, no compliance claims, every derived
number labelled with its method and limits) and by the verification
scripts — not by code alone.

## 3. Controls in place

These are the controls as they exist in the code today (4 December
2026), verified by reading the code — not aspirations.

- **No `eval` / `exec` on retrieved content.** No module in `graph/`,
  `algorithms/`, `monitoring/`, `interface/`, `benchmarks/`, or
  `scripts/` calls `eval()` or `exec()` on any input. Retrieved text is
  parsed (CSV, JSON, HTML markers) or hashed, never executed.
- **No unsafe deserialization.** No `pickle.loads` / `pickle.load`,
  no `yaml.load`, no `marshal`, no deserialization of untrusted bytes
  anywhere in the new code. The only structured formats read are CSV
  (`csv` module), JSON (`json` module, from package files or from
  algorithm output), and GraphML (the package's own export format,
  read with `xml.etree` in `graph/export.py`).
- **`__import__` appears only as `__import__("sys")`.** Three
  Algorithm Engineer B modules (`algorithms/volatility_forecasting.py`,
  `algorithms/control_survivability.py`, `algorithms/coverage_optimizer.py`)
  use `__import__("sys")` to manipulate `sys.path` for their standalone
  entry points. The argument is a string literal, never derived from
  input, and no other `__import__` use exists in the package.
- **Subprocess only in the two sanctioned suite runners (Pass 7.2).**
  `subprocess` is used in exactly two files, both operator-run suite
  runners: `scripts/run_full_suite.py` (spawns the four verification
  stages as isolated subprocesses — that isolation is the Phase 4
  design, because the suites are not safe to combine in one
  interpreter) and `scripts/run_coverage.py` (spawns the same four
  stages under `trace` for coverage, for the same reason). In both,
  the argv is hardcoded in the file, `shell` is never used, and no
  user-controlled command input is accepted, so the ban's threat
  model (arbitrary command execution) does not apply. `os.system`
  and `shell=True` remain banned everywhere. The exception is
  enforced by `tests/test_security.py::test_no_dangerous_calls`,
  which allowlists `import subprocess` in those two files only; any
  other file importing `subprocess` fails the test. (The earlier
  "no subprocess" claim in this section was stale from Pass 7.1;
  corrected in Pass 7.2.)
- **Path validation in the interface.** Route segments captured from a
  URL (`<id>` in `/api/requirement/<id>` etc.) are matched against the
  loaded data inside the handler and are never used as a filesystem
  path. Path traversal (`../`), over-long queries, unknown ids, and
  malformed query strings are rejected with 400/404 and no traceback
  leak (verified by `tests/test_interface.py`). The static export writes
  only under the operator-supplied output directory.
- **Timeouts + size caps on network reads.** All network access goes
  through `monitoring/politeness.py`: a 30-second per-request timeout
  (`REQUEST_TIMEOUT_SECONDS`), a 5 MB cap on any single read
  (`MAX_BYTES`), a minimum 5-second interval between requests to the
  same host, robots.txt checked before every fetch (fail-open only when
  robots.txt itself cannot be fetched), and backoff on 429/5xx.
  `scripts/check_links.py` (opt-in link liveness check) uses the same
  classification rules; 401/403/429 are classed BLOCKED ("could not
  verify from here"), not DEAD.
- **No credentials anywhere.** The package holds no passwords, API keys,
  tokens, or private keys, and no code path reads one. CI runs
  credential-free (see `.github/workflows/`). Nothing in the package
  authenticates to any service: monitoring fetches public pages
  anonymously, and the interface serves local data only.
- **Monitoring never edits data.** A detected source change goes into
  the human review queue (`monitoring/review_queue.json`); only a
  reviewer — after reading the changed source — decides what, if
  anything, changes in the CSVs or docs. The monitor stores only a
  SHA-256 hash and a small structured record of markers (article
  numbers, version strings, presence flags — never bulk copied text),
  and it never fetches the paid ISO/IEC 42001 standard.
- **Deterministic, offline-by-default operation.** Every verification
  script, algorithm, benchmark, and graph build runs with no network
  access. The only network calls in the package are the opt-in
  monitoring checks and `scripts/check_links.py`, both of which the
  operator must invoke explicitly.
- **SSRF guard on every monitor fetch (fixed 4 Dec 2026, M-1).**
  `monitoring/politeness.py:validate_public_url()` rejects any fetch
  target whose host is an IP literal in a denied range (loopback, RFC
  1918, link-local, CGNAT, unspecified, multicast, IPv6 unique-local)
  or whose hostname resolves to one. It runs before the robots check
  in `fetch_url`, again on the final URL after redirects (content from
  a chain ending on a denied host is discarded), at config-load time
  for IP literals (`monitoring/monitor.py:load_config`), in
  `algorithms/source_integrity.py:live_check`, and (literal-only) in
  `scripts/check_links.py:check_one`. The check is an explicit
  denylist, not `ip.is_global`: sandboxed resolvers answer every
  public name from 198.18.0.0/15, and `is_global` is False there —
  using it would reject every legitimate fetch in such an environment
  (verified: the reviewer's live SSRF demonstration,
  `fetch_url('http://127.0.0.1:18799/secret')`, is now refused before
  any request is issued).
- **Redirect guard fixed (M-2).** `registrable_domain()` now returns
  IP literals unchanged (same-domain only on exact match) and uses
  three labels under a curated set of multi-label public suffixes
  (`co.uk`, `com.au`, `github.io`, …), so `127.0.0.1 → 10.0.0.1` and
  `a.example.co.uk → b.other.co.uk` are both refused. Two hosts under
  the same registrable domain (`a.example.co.uk` →
  `b.example.co.uk`) are correctly allowed.
- **Snapshot paths validated (M-3).** `source_id` must match
  `^[A-Za-z0-9][A-Za-z0-9._-]{0,63}$`, enforced in `load_config` and
  again in `SnapshotStore.save`/`_files`, which also resolves the
  final path and asserts it stays inside the snapshots directory. The
  reviewer's traversal (`source_id "../../evil-escape"` writing
  `/evil-escape-0001.json`) is now refused.
- **Security headers, socket timeout, daemon threads (L-2, L-3).**
  Every interface response carries `Content-Security-Policy:
  default-src 'self'` and `X-Content-Type-Options: nosniff`; the
  server sets `daemon_threads = True` and a 60-second per-connection
  socket timeout (idle keep-alive timeouts are silently closed, not
  logged as tracebacks).
- **Robots fetch hardened (L-4).** `check_robots` now fetches
  robots.txt through the same `SafeRedirectHandler` as a normal fetch,
  and `fetch_url` rate-limits before the robots check, so the robots
  fetch can neither bypass the redirect guard nor escape the limiter.
- **Local read caps (L-5).** `graph/export.py:load_json` (50 MB),
  `graph/build.py` CSV reads (10 MB/file), `monitoring/monitor.py`
  config/queue/snapshot reads and `interface/server.py`
  `_load_monitoring` (5 MB) all refuse oversize local files loudly.
- **Static export skips bad ids (L-6).** `export_all` catches
  `ApiError` per id, continues the export, records skipped ids in
  `index.json`, and the CLI exits 1 when any id was skipped.
- **No tracebacks in benchmark output (L-9).** ERROR results carry
  the error string only; the `traceback` field is removed.
- **CLI flag validation (L-10).** `check_links.py` rejects
  `--workers` outside 1–64 and `--timeout <= 0` with an argparse
  error.
- **Operator CLIs are trusted-input-only (L-7).** `--pkg-root` (and
  `--json`/`--export` output paths) are documented as trusted input:
  code from the named tree is imported and executed. This is by
  design, not a vulnerability — the operator chooses the tree.
- **CI checks.** `.github/workflows/security.yml` greps the new code for
  `eval(`, `exec(`, `pickle.loads`, `yaml.load`, `os.system`, and
  `subprocess` with `shell=True`, and checks that no file matches
  secret-like patterns (private keys, credential files, `.env`). It
  runs credential-free on every push and pull request. The greps are
  heuristic tripwires, not a secrets scanner — see §5. The
  `import subprocess` grep exempts exactly two files by exact path —
  `scripts/run_full_suite.py` and `scripts/run_coverage.py` — the
  same two files allowlisted in
  `tests/test_security.py::test_no_dangerous_calls`. Both are local
  test-runner scripts that run fixed in-repo commands as isolated
  stages, never use `shell=True`, and never pass user-derived input
  to subprocess (see the "Subprocess only" bullet above); any other
  file importing `subprocess` fails the step.

## 4. How to report a vulnerability

Open an issue at
[github.com/Sindria-Nexus/sindria-nexus-compliance-library/issues](https://github.com/Sindria-Nexus/sindria-nexus-compliance-library/issues)
with:

1. What you found and where (file + line, or route + request).
2. What an attacker could do with it, in concrete terms (what input,
   what effect).
3. Whether you have a fix or a suggested fix.

Do not send personal data, credentials, or text copied from ISO/IEC
42001 or any other paid standard. Reports are reviewed within a few
business days; accepted fixes are applied in the next version and
recorded in [CHANGELOG.md](CHANGELOG.md). You can also email the same
report to contact@sindrianexus.com.

## 5. What is explicitly OUT of scope / not yet reviewed

- **The Pass 6 security review is complete — see §6.** Its findings
  (0 CRITICAL, 0 HIGH, 3 MEDIUM, 10 LOW) are all fixed or documented
  in this package; the full report is kept outside the package
  (internal working file, not included in this repository).
- **Legal correctness is out of scope for this document.** Whether a
  mapping is legally correct, whether a source was read correctly, and
  whether any framework duty is described correctly are questions for
  the source-verification record and for expert / attorney review — not
  for a code security review. This package has not been attorney-reviewed.
- **Availability, denial of service, and hosting are out of scope.**
  The interface is a local viewer on loopback; there is no hosted
  deployment to protect, and no availability claim is made for it.
- **The heuristic greps in CI are not a substitute for review.** The
  `security.yml` pattern checks catch the named dangerous calls and
  obvious secret-like files. They do not catch logic errors, misleading
  output, or a mapping changed without a manifest row — those are caught
  by `scripts/verify_pass4.py` (file inventory, count checks, prose
  sweeps) and by human review of [CHANGE_MANIFEST.md](CHANGE_MANIFEST.md).
- **Third-party content is not reviewed here.** The package links to
  EUR-Lex, NIST, leginfo, leg.colorado.gov, justice.gov, and other
  official sources; the security posture of those sites is theirs, not
  this package's. The package never executes their content (see §3).
- **No bug-bounty or coordinated-disclosure programme exists.** Use the
  issue tracker in §4.

## 6. Pass 6 security review — findings and fixes (4 December 2026)

A dedicated security review of the Pass 6 package ran 4 December 2026
(full report kept outside the package, like all audit working
papers — internal working file, not included in this repository). Scope: all
45 new/changed Python files, `interface/app.html`,
`monitoring/config.json`, `monitoring/review_queue.json`; live probing
of the interface (traversal, method, oversized, malformed, XSS-reflection
attempts), hostile CLI arguments, and corrupt-input tests in `/tmp`
copies (never in place). **Verdict: 0 CRITICAL, 0 HIGH, 3 MEDIUM,
10 LOW.** All 3 MEDIUMs and all 10 LOWs are fixed in this package (see
§3 for the controls); the fixes are covered by 30 new tests
(`tests/test_monitoring.py`, `tests/test_graph.py`,
`tests/test_interface.py`, `tests/test_benchmarks.py`,
`tests/test_check_links.py`) and the reviewer's three live
demonstrations were re-run after the fixes and now fail closed:

| ID | Severity | Finding | Fix (file) | Status |
|---|---|---|---|---|
| M-1 | MEDIUM | No SSRF guard: the monitor fetched `http://127.0.0.1:18799/secret` (200) and accepted a `169.254.169.254` config URL | `validate_public_url()` denylist + pre/post-fetch checks (`monitoring/politeness.py`, `monitoring/monitor.py`, `algorithms/source_integrity.py`, `scripts/check_links.py`) | FIXED, re-demonstrated |
| M-2 | MEDIUM | Redirect guard bypass: last-two-labels heuristic collapsed unrelated hosts (`127.0.0.1 → 10.0.0.1` both mapped to `"0.1"`; `example.co.uk` and `other.co.uk` both mapped to `"co.uk"`) | IP literals exact-match; curated multi-label suffix set (`monitoring/politeness.py:registrable_domain`) | FIXED, re-demonstrated |
| M-3 | MEDIUM | Snapshot path traversal via unvalidated `source_id` (wrote `/evil-escape-0001.json`) | `SOURCE_ID_PATTERN` + path containment assert (`monitoring/monitor.py`) | FIXED, re-demonstrated |
| L-1 | LOW | `detect_cycles` unbounded recursion (`RecursionError` on a 3,000-node chain) | Rewritten iteratively (explicit stack); proven equivalent on 300 random graphs (`graph/engine.py`) | FIXED |
| L-2 | LOW | No security headers on interface responses | CSP + nosniff in `_send` (`interface/server.py`) | FIXED |
| L-3 | LOW | No thread cap / socket timeout on `ThreadingHTTPServer` | `daemon_threads = True`, 60 s socket timeout (`interface/server.py`) | FIXED |
| L-4 | LOW | `check_robots` bypassed the redirect guard and rate limiter | SafeRedirectHandler opener + pre-robots rate-limit wait (`monitoring/politeness.py`) | FIXED |
| L-5 | LOW | Unbounded local file reads | Size caps on graph JSON (50 MB), CSVs (10 MB/file), config/queue/snapshots (5 MB) | FIXED |
| L-6 | LOW | `export_all` aborted the whole export on one invalid id | Per-id skip + `index.json` record + non-zero CLI exit (`interface/server.py`) | FIXED |
| L-7 | LOW | Operator CLIs write anywhere / execute code from `--pkg-root` | Documented as trusted-input-only (CLI epilog); by design, no code change | DOCUMENTED |
| L-8 | LOW | HEAD got a 405 with `Content-Length` but no body (hangs naive clients) | Dedicated `do_HEAD`: 405, `Content-Length: 0`, no body (`interface/server.py`) | FIXED |
| L-9 | LOW | Benchmark harness embedded a traceback in `--json` output | Traceback field removed; error string kept (`benchmarks/harness.py`) | FIXED |
| L-10 | LOW | `check_links.py` `--workers`/`--timeout` unvalidated | Range validation, argparse error (`scripts/check_links.py`) | FIXED |

Positive controls the review verified live (not just documented):
localhost-only bind (`--host 0.0.0.0` refused); no traceback leak on
the interface; robots.txt hard refusal; 5 s rate limit (measured
5.0 s); 30 s timeout; 5 MB cap; 429 backoff (3 attempts); User-Agent
set; cross-domain redirects refused; TLS verification default (nothing
disables it); no network calls in `algorithms/`/`graph/`/`benchmarks/`/
`interface/`; all traversal/POST/oversized/malformed/XSS probes
rejected; corrupt graph input handled (malformed JSON, wrong types,
200k-node graph, XXE GraphML refused by `ElementTree`).

Residual limitations (not fixed — see also
[KNOWN_LIMITATIONS.md](KNOWN_LIMITATIONS.md)):
- The SSRF guard is a denylist, not an allowlist: a hostname resolving
  to an address outside the denied ranges is allowed, and a redirect
  chain is re-validated only after the fetch (the request itself cannot
  be undone — only its content is discarded). DNS re-validation inside
  the redirect handler is intentionally not done (blocking lookup in
  the redirect path).
- `198.18.0.0/15` (benchmarking range) is deliberately NOT denied:
  sandboxed resolvers answer every public name from it. It is not
  routable to the operator's LAN.
- `detect_cycles` on a hostile graph is now iterative, but cycle
  enumeration is still capped at 500 cycles (reported in the return
  value).

## 7. Pass 7 security review — findings and fixes (4 December 2026)

A dedicated security review of the Pass 7 working copy ran 4 December
2026 (full report kept outside the package, like all audit working
papers — internal working file, not included in this repository). Scope: the
whole tree as it stood during the review, including the Phase 1
`algorithms/contradiction.py`, the parallel-work modules that had
landed by then (`algorithms/blind_spot.py`,
`algorithms/evidence_integrity.py`, `monitoring/normalize.py`,
`monitoring/pipeline.py`, `monitoring/classify_change.py`,
`interface/registry.py`, the schema-v2 `graph/build.py`), and the
Pass 6 controls re-tested live. **Verdict: 0 CRITICAL, 0 HIGH,
0 MEDIUM, 9 LOW.** No defect found in this pass allows code
execution, data modification, or credential exposure; all 9 LOWs are
defense-in-depth gaps (a guard that does not cover one more case, a
size cap missing on one more loader). Each LOW had a regression test
in `tests/test_security.py` marked `@unittest.expectedFailure` when
the review was written — the test failed then for exactly the stated
reason and passed once the fix landed; the decorators were removed in
the same change as the fixes (see "Fixed in the Pass 7 integration"
below), so the tests now pass as ordinary regression tests.

The three Pass 6 live demonstrations were re-run and still fail
closed: `fetch_url('http://127.0.0.1:18799/secret')` is refused
before any request is issued (0 requests reached the local server);
`127.0.0.1 → 10.0.0.1` and `a.example.co.uk → b.other.co.uk`
redirects are refused while `a.example.co.uk → b.example.co.uk`
is allowed; `source_id "../../evil-escape"` is refused and no file
escapes the snapshots directory. Obfuscated loopback literals
(`2130706433`, `0x7f000001`, `127.1`) are refused by the monitor's
guard via DNS resolution. The full unit suite at review time was
536 tests with 1 unrelated failure (see below); the 30 Pass 6
security tests all pass.

| ID | Severity | Finding | Fix (proposed — file not owned by this review) | Status |
|---|---|---|---|---|
| D1 | LOW | `scripts/check_links.py:check_one` follows redirects with the default opener: a public URL 302ing to loopback gets an internal HEAD issued (demonstrated live: secret server hit, status 200, class OK) | Build the opener with `monitoring.politeness.SafeRedirectHandler` and re-validate the final URL, as `fetch_url` does | FIXED in the Pass 7 integration (4 Dec 2026) — test `test_d1_check_links_redirect_to_private_host` |
| D2 | LOW | `check_one` only refuses IP literals `ipaddress` parses: `http://2130706433:PORT/` is treated as a hostname and a request is attempted (in this sandbox an egress proxy blocks the attempt; the code has no guard) | Validate the URL with `politeness.validate_public_url()` before any request | FIXED in the Pass 7 integration (4 Dec 2026) — test `test_d2_check_links_obfuscated_literal_no_request` |
| D3 | LOW | `monitoring/politeness.py:_address_is_denied` does not cover the documentation ranges 192.0.2.0/24, 198.51.100.0/24, 203.0.113.0/24, 2001:db8::/32 (non-routable, so a fetch would fail anyway) | Add the four ranges to `_DENIED_NETWORKS` | FIXED in the Pass 7 integration (4 Dec 2026) — test `test_d3_documentation_ranges_denied` |
| D4 | LOW | `graph/export.py:load_graphml` has no size cap (a 56 MB GraphML loads); `load_json` caps at 50 MB (L-5) | Refuse files over `MAX_GRAPH_JSON_BYTES` | FIXED in the Pass 7 integration (4 Dec 2026) — test `test_d4_load_graphml_size_cap` |
| D5 | LOW | `algorithms/common.py:load_mapping_rows` (and the sibling CSV loaders in `claim_evidence`, `collision_detection`, `volatility_forecasting`, `control_survivability`, `coverage_optimizer`, `contradiction`, `source_integrity`) read CSVs with no cap; `graph/build.py` caps at 10 MB (L-5) | Refuse CSVs over 10 MB | FIXED in the Pass 7 integration (4 Dec 2026) — test `test_d5_algorithm_csv_loaders_size_cap` |
| D6 | LOW | `algorithms/source_integrity.py:_load_snapshots` (and its config read, and `monitoring/pipeline.py:_config_sha256`) read JSON with no cap; `monitoring/monitor.py` caps the same files at 5 MB (L-5) | Refuse JSON over 5 MB | FIXED in the Pass 7 integration (4 Dec 2026) — test `test_d6_source_integrity_snapshot_cap` |
| D7 | LOW | `interface/server.py:_export` writes CSV cells verbatim: a cell starting with `=`/`+`/`@` becomes a live formula in a spreadsheet. No such cell exists in the real data (0 found) | Prefix formula-leading cells in the CSV writer | FIXED in the Pass 7 integration (4 Dec 2026) — test `test_d7_csv_export_formula_injection` |
| D8 | LOW | `interface/app.html` renders source URLs as `<a href>` with `esc()` (blocks attribute breakout) but no scheme check, so a `javascript:` URL in config/CSV data would render as a clickable script link | Render the anchor only for `http(s)` URLs, else plain text | FIXED in the Pass 7 integration (4 Dec 2026) — test `test_d8_app_html_link_scheme_guard` |
| D9 | LOW | `benchmarks/benchutil.py:load_bench_dataset` joins a caller-supplied name onto `DATASETS_DIR` unvalidated: `"../secret"` escapes the directory and loads arbitrary JSON | Reject names outside `^[A-Za-z0-9_.-]+$` and assert the resolved path stays inside `DATASETS_DIR` | FIXED in the Pass 7 integration (4 Dec 2026) — test `test_d9_bench_dataset_path_traversal` |

Verified clean in this pass (evidence in the report): stdlib-only
imports across all six code directories (AST scan); no `eval` /
`exec` / `pickle` / `yaml` / `marshal` / `subprocess` / `os.system`
anywhere in the new code (the only `__import__` is
`__import__("sys")` with a string literal); no secret-like files and
no secret-like content patterns; no network calls outside
`monitoring/` and `scripts/check_links.py`; all network reads carry
a 30 s timeout and a 5 MB cap; `check_links.py` HEAD/GET never reads
a body; `interface/app.html` escapes every string-valued
interpolation (170 interpolations audited; the only unescaped ones
are counts and the server-side enums `FRESH`/`DUE`/`STALE` and
edge-type names); both CI workflows parse as valid YAML, run
credential-free, and pin `actions/checkout@v4` /
`actions/setup-python@v5` to major versions only (SHAs not verified
— already disclosed in the workflow headers); the graph build is
byte-deterministic run-to-run and committed == rebuilt after the
schema-v2 rebuild; benchmarks 45 PASS / 0 FAIL / 1 INCONCLUSIVE.

Not reviewed in this pass (parallel work still landing): the
`/api/algorithms/<slug>` endpoint handler in `interface/server.py`
(the registry exists, the routes are not wired yet — parameter
validation and pagination bounds are unreviewed); the
`monitoring/monitor.py --pipeline` CLI wiring; line-by-line reads
of `algorithms/change_propagation.py`,
`algorithms/divergence_engine.py`, `monitoring/classify_change.py`,
`monitoring/impact.py`, `algorithms/adversarial.py` (automated
scans cover them; manual read pending). One unrelated failure was
observed at review time and is NOT a security issue: the full suite
ran 536 tests with 1 failure —
`test_algorithms_a.TestAlg4BlastRadius.test_real_graph_convention_and_downstream`
expects the v1 graph total (1144) but the committed graph is now
schema v2 (1587); the test expectation is stale relative to the
parallel graph work. `verify_pass4.py` likewise reports 130/133,
its three failures being file-inventory/count mismatches from
parallel-work files landing after the Phase 1 inventory (23
unexpected files at review time, including this review's own
`tests/test_security.py` and a new `research/` directory) plus the
"no .py/.json outside the allowed directories" check tripped by
that `research/` directory.

### Fixed in the Pass 7 integration (4 December 2026)

All nine LOWs above are fixed, in the same change that removed the
`@unittest.expectedFailure` decorators from `tests/test_security.py`:
the nine tests now pass as ordinary regression tests (40/40 in
`tests/test_security.py`; full suite 536/536, including with external
network disabled). The fixes: D1/D2 — `scripts/check_links.py`
validates every URL with `monitoring.politeness.validate_public_url()`
before any request, follows redirects only through
`SafeRedirectHandler`, and re-validates the final URL; D3 — the four
documentation ranges join `_DENIED_NETWORKS`; D4 — `load_graphml`
refuses files over `MAX_GRAPH_JSON_BYTES` (50 MB); D5 — every
algorithm CSV loader refuses files over 10 MB
(`algorithms/common.py:check_csv_size`, reused by the sibling loaders;
`algorithms/contradiction.py` carries a local mirror of the bound
because graph/build.py and graph/engine.py load it by file path and it
must stay stdlib-only); D6 — snapshot/config JSON refused over 5 MB
(`MAX_LOCAL_JSON_BYTES`, in `algorithms/source_integrity.py` and
`monitoring/pipeline.py:_config_sha256`); D7 — the CSV export prefixes
formula-leading cells with a single quote; D8 — `interface/app.html`
renders a link only for http(s) URLs (the scheme is assembled from
parts so the served page carries no literal external-URL text); D9 —
`benchmarks/benchutil.py:load_bench_dataset` validates the name and
asserts the resolved path stays inside the datasets directory.

Resolved from the review-time notes above: the stale Algorithm 4 test
expectation (v1 total 1144 → v2 total 1587) is fixed, and
`scripts/verify_pass4.py` is updated (file inventory 155 files,
`research/` allowed, six new Pass 7 checks; 140/140 passing). Still
open from the review's "not reviewed" list: the line-by-line security
read of `algorithms/change_propagation.py`,
`algorithms/divergence_engine.py`, `monitoring/classify_change.py`,
`monitoring/impact.py`, and `algorithms/adversarial.py`, and of the
`/api/algorithms/<slug>` handler wiring and the `--pipeline` CLI
wiring (automated scans cover them; the manual read is pending —
ROADMAP F-18). The three Pass 6 live demonstrations were re-run after
the fixes and still fail closed.
