# Pass 7.2 Phase 9 — Change Fragment

Phase: 9 (Security and Reliability). Review: `PASS72_SECURITY_REVIEW.md`.
Tests: `tests/test_security72.py` (48 tests, all passing).
No existing security test was weakened. No production behaviour
changes except the documented input rejections and size caps below;
every change below is a demonstrated vulnerability fix (reproduction
steps + observed pre-fix behaviour in the review, §4) or a
scan-coverage widening. Nothing was pushed or committed.

## 1. `pqc/algorithms/common.py` — P72-1, P72-4

**Original:** `load_benchmark_dataset(name)` joined `name` onto
`pqc/benchmarks/datasets/` with no validation and no containment
check (`path = root / "pqc" / "benchmarks" / "datasets" / f"{name}.json"`).

**New:** the name must match `^[A-Za-z0-9_.-]+$` (same rule as the
D9 fix in `benchmarks/benchutil.py`); the resolved path must stay
inside the datasets directory; the 50 MB cap is kept. New shared
helper `load_json_capped(path, what)` (50 MB cap, `ValueError` on
oversize) for the PQC CLI entry points.

**Reason:** path traversal (D9 pattern). A caller-supplied name
could load arbitrary JSON from outside the datasets directory.

**Evidence:** pre-fix probe — `load_benchmark_dataset("../../../graph/graph")`
returned the base graph dict (`['edges', 'meta', 'nodes']`).

**Verification:** `tests/test_security72.py::TestP721BenchmarkDatasetTraversal`
(4 traversal names refused; valid stem `bench_pqc_a` still loads);
`TestP724CappedJsonLoads::test_load_json_capped_refuses_oversize`.

**Impact:** callers passing bare stems (the only in-tree caller is
`tests/test_pqc_algorithms.py`) are unaffected. Names containing `/`
now raise `ValueError` instead of loading outside files.

## 2. `pqc/algorithms/pqc_a_dependency.py` — P72-2, P72-4

**Original:** `_check_inventory` only checked that each asset was a
dict with an `asset_id` and that each `algorithm_id` was in the
fragment. `main()` read the inventory with an uncapped `json.load`.

**New:** strict shape validation — asset must be a dict; `asset_id`
must be a non-empty string; `crypto` must be a list of dicts (or
absent/`None`); each `algorithm_id` must be a string and known.
All violations raise `DependencyError` before any assessment.
`main()` loads via `pqc_common.load_json_capped` (50 MB) and
returns exit 2 with an error line on oversize/unreadable files
instead of a traceback.

**Reason:** malformed customer inventories crashed `run()` with
bare `AttributeError`/`TypeError` (untyped crashes, no
caller-visible input error).

**Evidence:** pre-fix probe — string `crypto` → `AttributeError:
'str' object has no attribute 'get'`; non-dict crypto entry →
`AttributeError`; list `algorithm_id` → `TypeError: unhashable
type: 'list'`; mixed int/str `asset_id` → `TypeError: '<' not
supported between instances of 'str' and 'int'`.

**Verification:** `TestP722InventoryValidation` (7 tests);
`TestP724CappedJsonLoads::test_pqc_a_main_refuses_oversize_inventory`;
valid inventory still scores (`by_verdict vulnerable == ["T1"]`).

**Impact:** well-formed inventories behave identically; malformed
ones now fail loudly as input errors.

## 3. `pqc/algorithms/pqc_b_exposure.py` — P72-3, P72-4

**Original:** `_validate_asset` used `int(asset["sensitivity"])`
for the range check and compared years with `< 0` directly;
`run()` did not validate that `assets` was a list, that assets
were dicts, or that `horizon_years` was a number. `main()` read
the inventory with an uncapped `json.load`.

**New:** strict validation — sensitivity must be an int 1–5
(bools rejected); years must be finite numbers ≥ 0 (bools,
strings, `inf`, `nan` rejected); assets must be a list of dicts
with string `asset_id`; `crypto` must be a list of dicts with
string `algorithm_id`; `horizon_years` must be a finite number
≥ 0. All violations raise `ExposureError`. `main()` loads via
`load_json_capped` (50 MB), exit 2 on failure.

**Reason:** silent mis-scoring — the most serious integrity
finding in this phase. A `nan` lifetime produced margin `nan`,
which compares False everywhere, so a harvest-exposed asset was
reported LOW priority with score 0.36; float sensitivity was
silently truncated; `True` became sensitivity 1.

**Evidence:** pre-fix probe — sensitivity 4.9 → score 0.88
CRITICAL (truncated to 4); sensitivity `True` → score 0.52;
lifetime `nan` → `exposed: False, priority: LOW, score: 0.36`;
horizon `inf` → margin `inf`, priority LOW; horizon `"10"` →
bare `TypeError`; dict assets → bare `AttributeError`.

**Verification:** `TestP723ExposureValidation` (10 tests);
`TestP724CappedJsonLoads::test_pqc_b_main_refuses_oversize_inventory`;
valid inventory still scores HIGH, margin −5, score 0.76.

**Impact:** well-formed inventories behave identically;
malformed ones fail loudly instead of producing wrong
priorities. Any caller that relied on float/string coercion
must now pass clean ints.

## 4. `pqc/algorithms/pqc_g_lifecycle.py` — P72-5, P72-4

**Original:** `assess_standard` did `int(row.get("review_interval_days")
or DEFAULT_REVIEW_INTERVAL_DAYS)` and `date(int(year) + 1, 1, 1)`
inline; `_year_to_date` did `date(int(year), 1, 1)` inline.
`main()` read an optional catalogue with an uncapped `json.load`.

**New:** `_coerce_year(value, field)` (int or digit string; bools,
floats, and years outside 1..9999 rejected with the field named)
and `_coerce_review_interval(value)` (positive int, bools
rejected); the review-interval default applies only when the key
is absent/`None` (an explicit `0` is now rejected instead of
being silently swallowed by `or DEFAULT`); the `date(year + 1, …)`
overflow at year 9999 raises a field-named `ValueError`.
`main()` loads via `load_json_capped` (50 MB), exit 2 on failure.

**Reason:** silent wrong output and bare crashes from catalogue
fields: `deprecated_after=True` became year 1 (transition
effective 0002-01-01).

**Evidence:** pre-fix probe — `deprecated_after=True` →
transition `effective_date 0002-01-01`; year 999999 → bare
`ValueError: year 1000000 is out of range`; interval `"abc"` →
bare `ValueError: invalid literal for int()`; interval `0` →
silently defaulted to 365.

**Verification:** `TestP725LifecycleValidation` (6 tests);
`TestP724CappedJsonLoads::test_pqc_g_main_refuses_oversize_catalogue`;
digit-string year `"2030"` still yields `2031-01-01`.

**Impact:** well-formed catalogues behave identically (the
fragment-derived catalogue uses ints); malformed rows fail loudly.

## 5. `pqc/hub/self-check-scoring.py` — P72-4, P72-6

**Original:** `load_questionnaire` read the file with an uncapped
`json.load`; `score_answers` assumed `answers` was a dict and
took the first matching result band with bare `next(...)`.

**New:** 5 MB cap on the questionnaire file (`MAX_QUESTIONNAIRE_BYTES`,
same bound class as the monitoring local-JSON cap); `score_answers`
raises `ValueError` when `answers` is not a dict; a questionnaire
whose result bands cover no level raises `ValueError` instead of
`StopIteration`.

**Reason:** bare `AttributeError` (list answers), bare `TypeError`
(`None` answers), bare `StopIteration` (band-less questionnaire);
uncapped read of an operator-supplied file.

**Evidence:** pre-fix probe — list answers → `AttributeError:
'list' object has no attribute 'items'`; `None` → `TypeError`;
band-less questionnaire → `StopIteration`.

**Verification:** `TestP726SelfCheckAndMaturity` (5 tests);
`TestP724CappedJsonLoads::test_questionnaire_loader_refuses_oversize`;
the shipped example answer sets still score.

**Impact:** valid submissions behave identically; malformed
submissions and tampered questionnaires fail loudly.

## 6. `pqc/migration_maturity/maturity.py` — P72-4, P72-6

**Original:** `load_criteria` read with an uncapped `json.load`;
`assess_maturity` accepted any value passing `value not in (0, 1, 2)`.

**New:** 5 MB cap on the criteria file (`MAX_CRITERIA_BYTES`);
criterion scores must be real ints 0–2 (bools already rejected;
floats now rejected too).

**Reason:** float `2.0` passed by equality (`2.0 == 2`) and was
stored as `2.0`; uncapped read of an operator-supplied file.

**Evidence:** pre-fix probe — `{"M1.1": 2.0}` assessed with
level 0 and stored score `2.0`.

**Verification:** `TestP726SelfCheckAndMaturity::test_float_criterion_score_rejected`
and `test_valid_maturity_still_assesses`;
`TestP724CappedJsonLoads::test_maturity_loader_refuses_oversize`.

**Impact:** integer scores behave identically; float scores now
raise `ValueError`.

## 7. `interface/server.py` — P72-7

**Original:** `_csv_cell` checked `value.lstrip(" \t")[:1]` for a
formula-leading character.

**New:** `value.lstrip()[:1]` — all Unicode whitespace stripped
for the check; the `'` prefix is still prepended to the original
value.

**Reason:** the D7 CSV-formula guard could be bypassed with a
`\r`, `\n`, `\x0b`, `\x0c`, or NBSP prefix (`"\r=2+5…"` passed
through verbatim).

**Evidence:** pre-fix probe — all five prefixes returned
unchanged; `" =2+5"` and `"\t=2+5"` were already neutralised.

**Verification:** `TestP727CsvCellWhitespace` (control-character
prefixes neutralised; plain cells, empty cells, and non-strings
unchanged).

**Impact:** the shipped data contains no formula-leading cells
(0 found, as in Pass 7), so exports are byte-identical for real
data; hostile cells are now neutralised regardless of prefix.

## 8. `monitoring/politeness.py` — P72-8

**Original:** `validate_public_url` checked the host (literal /
resolved) but not userinfo, and its error messages echo the full URL.

**New:** URLs containing a username or password are refused
first, before any other check, with `UnsafeHostError` naming
only the host — so no later message can echo a credentialed URL.

**Reason:** a `user:password@` URL in config had its password
copied into exception text (and from there into logs / records).
No live credential transmission was demonstrated (urllib does
not send URL userinfo as an Authorization header in Python
3.12 — the request fails before reaching the server); the echo
was the hazard.

**Evidence:** pre-fix probe — `validate_public_url("http://user:hunter2-pass@127.0.0.1/x")`
raised with the password in the message; `http://user:pass@93.184.216.34/x`
and `https://user:pass@example.com/x` were allowed.

**Verification:** `TestP728UserinfoRefused` (4 userinfo URLs
refused with no password in the message; plain public URLs still
allowed; a config carrying a userinfo URL is rejected by
`load_config`).

**Impact:** the package never needs authenticated fetches (all
monitored sources are public pages), so no legitimate use is
affected. Any config URL with embedded credentials now fails
loudly at load/fetch time.

## 9. `monitoring/impact.py` — P72-9

**Original:** `_load_requirements` read a framework requirements
CSV with no size cap (the one loader the D5 fix missed).

**New:** `MAX_CSV_BYTES = 10 * 1024 * 1024` (same bound as
`graph/build.py`); files over it raise `ValueError`.

**Reason:** unbounded local read (D5 class).

**Evidence:** pre-fix probe — a 21 MB requirements CSV
(400,000 rows) loaded without complaint.

**Verification:** `TestP729UncappedLoaders::test_impact_requirements_csv_capped`
(patched bound refuses; small file still loads).

**Impact:** shipped requirements CSVs are kilobytes; unaffected.

## 10. `algorithms/adversarial.py` — P72-9

**Original:** `load_fixtures` read fixture JSON with an uncapped
`json.load` (explicit `--fixture PATH` via `algorithms/cli.py`
or `run()`'s `fixture_path`).

**New:** `_load_fixture_json` helper with
`MAX_FIXTURE_JSON_BYTES = 5 * 1024 * 1024` (same bound class as
the monitoring local-JSON cap); used for both the explicit path
and the default `bench_F_*.json` glob.

**Reason:** unbounded local read (D6 class).

**Evidence:** pre-fix probe — a 6 MB fixture file loaded
(1 case returned).

**Verification:** `TestP729UncappedLoaders::test_adversarial_fixture_capped`
(patched bound refuses; small file still loads).

**Impact:** shipped fixtures are ~32 KB; unaffected.

## 11. `benchmarks/benchutil.py` — P72-9

**Original:** `load_bench_dataset` (D9 traversal fix in place)
read the dataset JSON with an uncapped `json.load`.

**New:** `MAX_DATASET_JSON_BYTES = 5 * 1024 * 1024`; files over
it raise `ValueError` after the containment check.

**Reason:** unbounded local read (D6 class).

**Evidence:** pre-fix probe — a 6 MB dataset file loaded
(6,291,456-character case string returned).

**Verification:** `TestP729UncappedLoaders::test_benchutil_dataset_capped`
(patched bound refuses; small file still loads).

**Impact:** shipped datasets are 8–32 KB; unaffected.

## 12. `monitoring/monitor.py` — P72-11

**Original:** `load_config` accepted any `isinstance(...,
int)` `check_interval_days`, and `isinstance(True, int)` is True.

**New:** bools explicitly rejected (`isinstance(...,
bool)` → `ValueError`).

**Reason:** `check_interval_days: true` was accepted as an
interval of 1 day.

**Evidence:** pre-fix probe — a config with `True` loaded and
reported the interval as `True`.

**Verification:** `TestMonitorBoolInterval::test_bool_interval_rejected`.

**Impact:** integer intervals behave identically; bool intervals
now fail loudly at config load.

## 13. `tests/test_security.py` — P72-10 (coverage only, no weakening)

**Original:** `CODE_DIRS = ("graph", "algorithms", "monitoring",
"interface", "benchmarks", "scripts")`; `allowed_extra` without
`"pqc"`.

**New:** `CODE_DIRS` adds `"pqc"` and `"research"`; `allowed_extra`
adds `"pqc"` (for `from pqc.algorithms import common`).

**Reason:** the Pass 7 scans never covered the Pass 7.1 `pqc/`
tree (15 Python files) or `research/`.

**Evidence:** the pre-change scan directories listed six entries
in both this file and `.github/workflows/security.yml`; the
`pqc/` tree contains the customer-inventory loaders.

**Verification:** `tests/test_security.py` 40/40 OK (including
the stdlib-only, dangerous-calls, and unsafe-deserialization
scans now running over `pqc/` + `research/`); `TestP7210ScanCoverage`
pins the coverage.

**Impact:** strictly more coverage. Note: a concurrent Phase 4
edit to the same file (sanctioned-subprocess exception for
`scripts/run_full_suite.py`) coexists with this change; both
edits are present in the file as delivered. Phase 4's exception
is recorded in the review (§4, I-6), not changed here. A second
Phase 4 file, `scripts/run_coverage.py` (landed 01:12:59 UTC
Dec 5, after this review's test runs), also imports `subprocess`
with the same justified pattern but is NOT covered by the
exception, so `test_no_dangerous_calls` fails at end state
because of it; the exception update belongs to Phase 4 / the
coordinator (review §4, I-6; §7).

## 14. `.github/workflows/security.yml` — P72-10 (coverage only)

**Original:** all six danger-call greps listed `graph/
algorithms/ monitoring/ interface/ benchmarks/ scripts/`.

**New:** all six greps list `graph/ algorithms/ monitoring/
interface/ benchmarks/ scripts/ pqc/ research/`; the header
comment records the widening.

**Reason:** same coverage gap as item 13, in CI.

**Evidence:** pre-change file listed six directories on all six
grep lines; a grep for the dangerous-call patterns over
`pqc/` + `research/` returned no hits (clean tree, gap was
coverage only).

**Verification:** `TestP7210ScanCoverage::test_ci_workflow_greps_cover_pqc_and_research`;
the workflow file still parses (the `test_security.py`
workflow test passes).

**Impact:** CI now trips on a future dangerous call in `pqc/`
or `research/`. No workflow behaviour change otherwise.

## 15. `tests/test_security72.py` — new file (48 tests)

**Original:** no file.

**New:** regression tests for P72-1–P72-11 plus a `pqc/`-scoped
secrets scan (private-key headers, `AKIA…`, `ghp_…`, `sk-…`,
secret-like filenames). Every test demonstrates its defect on
the pre-fix code (see the review §4 for the pre-fix behaviour
each test pins). No test touches the network; oversized
fixtures are built in `tempfile.TemporaryDirectory` or the
size bound is patched small so the suite stays fast.

**Verification:** 48/48 OK standalone; 88/88 together with
`tests/test_security.py`.

**Impact:** new coverage only; no production code touched by
this file itself.

## Explicitly NOT changed

* `SECURITY.md` was **not** updated: its §3 statement "No
  subprocess … anywhere in the new code" is now stale because
  Phase 4's `scripts/run_full_suite.py` uses `subprocess.run`
  (reviewed here, justified, hardcoded argv, no shell) — and
  Phase 4's later `scripts/run_coverage.py` does the same.
  The correction is recorded as I-6 in the review for the
  coordinator, since Phase 4 owns those files.
* The asset-schema mismatch (I-1) was **not** fixed with code:
  it needs a schema-conformant adapter or an explicit
  rejection, a design decision for the owning workstream.
* No file in `~/workspace/agents/crosswalk-pass7-1/pkg/`
  (including `pqc/hub/`) was touched; nothing was pushed or
  committed; no ZIP was modified.
* No existing security test was weakened; the only edits to
  `tests/test_security.py` widen its scan scope.
