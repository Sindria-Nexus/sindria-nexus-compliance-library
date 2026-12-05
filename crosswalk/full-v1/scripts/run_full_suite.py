#!/usr/bin/env python3
"""Combined test-suite runner (Pass 7.2 Phase 4).

ONE reproducible clean command that runs the four Pass 7.1 suites in
isolated stages, each as its own subprocess with the package root as its
working directory:

    1. main verification   python3 scripts/verify_pass4.py
    2. PQC validation     python3 pqc/validation/validate_pqc.py
    3. full unit tests     python3 -m unittest discover -s tests -v
    4. benchmarks          python3 -m benchmarks.harness --all --json <tmp>

Why isolated subprocesses (the Phase 4 finding): the suites are NOT safe
to combine in a single Python process.

* ``tests/test_monitoring.py`` replaces ``socket.getaddrinfo`` process-wide
  in ``setUpModule`` (restored only by ``tearDownModule``). While that stub
  is live, no other code in the same process can resolve a public hostname
  (demonstrated by ``tests/repro_getaddrinfo_stub.py``).
* ``tests/test_interface.py`` starts a local HTTP server on a background
  thread in ``setUpClass``; ``tests/test_check_links.py`` exercises
  ``argparse`` paths that raise ``SystemExit``.
* ``tests/`` has no ``__init__.py`` in the distributed package, so
  ``unittest discover`` only works with the package root as the working
  directory (or with ``tests/__init__.py`` added — see that file).

Running each stage as a fresh subprocess with cwd=pkg root removes every
one of those interactions: no shared interpreter state, no import-order
dependence, no leftover threads, no cwd dependence. Verified by running
the unit suite twice in a row and in reverse module order (588/588 both
ways) and by re-running all four stages from a fresh ZIP extraction.

Usage (from anywhere; the package root is derived from this file)::

    python3 scripts/run_full_suite.py [--json-out PATH] [--md-out PATH]
                                      [--log-dir PATH] [--timeout SECONDS]
                                      [--skip-benchmarks]

Outputs (defaults are paths under the package root):
* ``PASS72_TEST_RESULTS_FULL.json`` — machine-readable report: environment,
  per-stage command/exit/duration, parsed counts, per-test-file counts,
  per-benchmark results, and status per stage.
* ``PASS72_TEST_RESULTS.md`` — human-readable summary (also printed).
* ``test-results/logs/<stage>.log`` — full stdout+stderr of each stage.

Status vocabulary per stage: passed / failed / skipped / inconclusive /
not-executed / timeout / requires-external-services. None of the four
stages requires network access; a stage is marked
``requires-external-services`` only if it fails for a network reason
(e.g. DNS/connection error in its output).

Exit code: 0 only when every executed stage passed (an INCONCLUSIVE
benchmark result does not fail the run); 1 otherwise. A stage that was
not executed (e.g. --skip-benchmarks) is reported as not-executed and
does not fail the run.

Stdlib only. No network access is required by any stage.
"""

import argparse
import json
import platform
import re
import subprocess
import sys
import tempfile
import time
from datetime import datetime, timezone
from pathlib import Path

try:
    from zoneinfo import ZoneInfo
except ImportError:  # pragma: no cover - Python < 3.9
    ZoneInfo = None

PKG_ROOT = Path(__file__).resolve().parent.parent
PY = sys.executable or "python3"

# Stage timeouts (seconds). Observed runtimes on this VM: verify ~1s,
# PQC validation <1s, unit tests 57-86s, benchmarks ~10s. The unit-test
# timeout is deliberately generous; a timeout is reported, never hidden.
DEFAULT_TIMEOUTS = {
    "main-verification": 300,
    "pqc-validation": 300,
    "unit-tests": 600,
    "benchmarks": 600,
}

STAGES = [
    {
        "id": "main-verification",
        "name": "Main verification (Pass 4)",
        "cmd": [PY, "scripts/verify_pass4.py"],
        "count_re": re.compile(r"(\d+)/(\d+) checks pass"),
        "count_kind": "checks",
    },
    {
        "id": "pqc-validation",
        "name": "PQC validation",
        "cmd": [PY, "pqc/validation/validate_pqc.py"],
        "count_re": re.compile(r"(\d+)/(\d+) PQC checks pass"),
        "count_kind": "checks",
    },
    {
        "id": "unit-tests",
        "name": "Full unit tests",
        "cmd": [PY, "-m", "unittest", "discover", "-s", "tests", "-v"],
        "count_re": re.compile(r"Ran (\d+) tests? in "),
        "count_kind": "tests",
    },
    {
        "id": "benchmarks",
        "name": "Benchmarks",
        "cmd": [PY, "-m", "benchmarks.harness", "--all"],
        "count_re": re.compile(
            r"Benchmarks: (\d+) PASS, (\d+) FAIL, (\d+) ERROR, "
            r"(\d+) INCONCLUSIVE"),
        "count_kind": "benchmarks",
    },
]

NETWORK_HINTS = re.compile(
    r"(socket\.gaierror|urllib\.error\.URLError|ConnectionError|"
    r"ConnectionRefusedError|Temporary failure in name resolution|"
    r"Network is unreachable|Name or service not known)")
# A network verdict requires BOTH a traceback and a network exception:
# bare words misfire (e.g. verify_pass4's inventory listing contains a
# filename, repro_getaddrinfo_stub.py, that mentions getaddrinfo).


def environment(pkg_root):
    """Environment block: interpreter, OS, timestamps in UTC and EST."""
    now_utc = datetime.now(timezone.utc)
    if ZoneInfo is not None:
        try:
            now_est = now_utc.astimezone(ZoneInfo("America/New_York"))
            est_label = now_est.strftime("%Y-%m-%d %H:%M:%S %Z")
        except Exception:
            now_est = None
            est_label = None
    else:
        now_est = None
        est_label = None
    if est_label is None:  # fixed EST offset fallback (no DST handling)
        from datetime import timedelta
        est_label = (now_utc + timedelta(hours=-5)).strftime(
            "%Y-%m-%d %H:%M:%S EST(fixed -05:00)")
    return {
        "python": sys.version.split()[0],
        "python_full": sys.version,
        "implementation": platform.python_implementation(),
        "os": f"{platform.system()} {platform.release()} "
              f"({platform.machine()})",
        "platform": platform.platform(),
        "date_utc": now_utc.strftime("%Y-%m-%d %H:%M:%S UTC"),
        "date_est": est_label,
        "cwd": str(Path.cwd()),
        "package_root": str(pkg_root),
    }


def parse_unit_verbose(text):
    """Per-test-file counts from `unittest -v` output.

    Verbose records look like:
        test_foo (test_bar.TestClass) ... ok
    BUT a test that writes to the shared stream between the "... " and
    the outcome word splits the record across lines, e.g. a module that
    prints "ERROR: ..." and then unittest prints "ok" on the next line:
        test_x (test_y.TestClass) ... ERROR: /tmp/...: refusing to load it
        ok
    And some tests print a description where the "... " would go, so
    the header carries no outcome marker at all:
        test_d1_... (test_security.TestPass7Defects.test_d1_...)
        D1 (LOW): scripts/check_links.py follows redirects ...
        ok
    So this is a small state machine: a header line opens a pending
    record for its module, and the outcome is the first following line
    that is EXACTLY one of ok / FAIL / ERROR / skipped /
    expected failure / unexpected success (whole line), or a rest that
    starts with "skipped" (unittest prints `skipped 'reason'`).
    Requiring an exact whole-line match is what keeps an interleaved
    "ERROR: ..." message from being misread as a failed test.

    Returns {test_file: {"passed": n, "failed": n, "errors": n,
    "skipped": n, "total": n}} plus an overall dict.
    """
    per_file = {}
    overall = {"passed": 0, "failed": 0, "errors": 0, "skipped": 0,
               "total": 0}
    header_re = re.compile(
        r"^test_\S+ \((?:tests\.)?(test_\w+)\.[^)]*\)(?: \.\.\. ?)?(.*)$")
    outcomes = {"ok": "passed", "FAIL": "failed", "ERROR": "errors",
                "skipped": "skipped",
                "expected failure": "skipped",
                "unexpected success": "failed"}
    # A bare outcome token, optionally with unittest's quoted reason for
    # a skip: `skipped 'needs network'`. The quote is load-bearing: a
    # test's own output such as `skipped 1 id(s) that failed
    # validation:` is NOT a unittest skip (that test passes — its
    # application skips an id), so it must not match.
    token_re = re.compile(
        r"^(ok|FAIL|ERROR|skipped|expected failure|unexpected success)"
        r"( '[^']*')?$")

    def outcome_of(line):
        """Outcome carried by a line, or None.

        Exact whole-line tokens, plus a token after the literal "... "
        separator when a test's own print shares the line with the
        outcome (e.g. ``D1 (LOW): ... ... ok``). The "... " qualifier
        is what keeps prose ending in "ok"/"FAIL" from mis-tallying.
        """
        m = token_re.match(line)
        if m:
            return outcomes[m.group(1)]
        m = re.search(
            r" \.\.\. (ok|FAIL|ERROR|skipped|expected failure|"
            r"unexpected success)( '[^']*')?$", line)
        if m:
            return outcomes[m.group(1)]
        return None

    pending = None
    for raw in text.splitlines():
        line = raw.strip()
        m = header_re.match(line)
        if m:
            if pending is not None:
                # Unclosed record (no parseable outcome line before the
                # next test): count it as unparsed, never drop it.
                _tally(per_file, overall, pending, None)
            pending = m.group(1)
            rest = m.group(2).strip()
            got = outcome_of(rest)
            if got is not None:
                _tally(per_file, overall, pending, got)
                pending = None
            continue
        if pending is not None:
            got = outcome_of(line)
            if got is not None:
                _tally(per_file, overall, pending, got)
                pending = None
    if pending is not None:  # unclosed record: count it, unknown outcome
        _tally(per_file, overall, pending, None)
    return per_file, overall


def _tally(per_file, overall, module, bucket_name):
    bucket = per_file.setdefault(
        module, {"passed": 0, "failed": 0, "errors": 0, "skipped": 0,
                 "total": 0, "unparsed": 0})
    bucket["total"] += 1
    overall["total"] += 1
    if bucket_name is None:
        bucket["unparsed"] += 1
        return
    bucket[bucket_name] += 1
    overall[bucket_name] += 1


def run_stage(stage, pkg_root, log_dir, timeout, bench_json_path=None):
    """Run one stage as an isolated subprocess; return its result dict."""
    cmd = list(stage["cmd"])
    if stage["id"] == "benchmarks" and bench_json_path is not None:
        cmd += ["--json", str(bench_json_path)]
    started = time.monotonic()
    result = {
        "id": stage["id"],
        "name": stage["name"],
        "command": " ".join(cmd),
        "cwd": str(pkg_root),
        "status": "not-executed",
        "exit_code": None,
        "duration_s": None,
        "counts": {},
        "log": str(log_dir / f"{stage['id']}.log"),
    }
    try:
        proc = subprocess.run(
            cmd, cwd=pkg_root, capture_output=True, text=True,
            timeout=timeout)
        output = proc.stdout + proc.stderr
        result["exit_code"] = proc.returncode
        result["duration_s"] = round(time.monotonic() - started, 1)
        (log_dir / f"{stage['id']}.log").write_text(output, encoding="utf-8")
    except subprocess.TimeoutExpired as exc:
        output = (exc.stdout or b"").decode("utf-8", "replace") \
            + (exc.stderr or b"").decode("utf-8", "replace") \
            if isinstance(exc.stdout, bytes) else (exc.stdout or "")
        result["duration_s"] = round(time.monotonic() - started, 1)
        result["status"] = "timeout"
        result["detail"] = (f"stage exceeded the {timeout}s timeout and "
                            "was killed; no result")
        (log_dir / f"{stage['id']}.log").write_text(output, encoding="utf-8")
        return result
    except OSError as exc:  # interpreter / spawn failure
        result["duration_s"] = round(time.monotonic() - started, 1)
        result["status"] = "not-executed"
        result["detail"] = f"could not start stage: {exc}"
        return result

    # --- parse counts -------------------------------------------------
    m = stage["count_re"].search(output)
    if stage["id"] == "unit-tests":
        per_file, overall = parse_unit_verbose(output)
        result["per_test_file"] = per_file
        ran = re.search(r"Ran (\d+) tests? in ([\d.]+)s", output)
        ran_n = int(ran.group(1)) if ran else overall["total"]
        result["counts"] = {
            "ran": ran_n,
            "passed": overall["passed"],
            "failed": overall["failed"],
            "errors": overall["errors"],
            "skipped": overall["skipped"],
            "unparsed": overall["total"] - overall["passed"]
            - overall["failed"] - overall["errors"]
            - overall["skipped"],
        }
        if overall["total"] != ran_n:
            result["detail"] = (
                f"parsed {overall['total']} verbose records but unittest "
                f"reports Ran {ran_n}; the gap is tests whose verbose "
                "record carries no parseable outcome line")
        if re.search(r"^OK$", output, re.M):
            result["status"] = "passed"
        elif re.search(r"^FAILED", output, re.M):
            result["status"] = "failed"
        else:
            result["status"] = "failed" if proc.returncode else "passed"
    elif stage["id"] == "benchmarks":
        if m:
            p, f, e, i = (int(x) for x in m.groups())
            result["counts"] = {"passed": p, "failed": f, "errors": e,
                                "inconclusive": i,
                                "total": p + f + e + i}
        if bench_json_path is not None and bench_json_path.exists():
            try:
                result["benchmark_detail"] = json.loads(
                    bench_json_path.read_text(encoding="utf-8"))
            except (OSError, ValueError):
                pass
        result["status"] = ("passed" if proc.returncode == 0
                            and result["counts"].get("failed", 1) == 0
                            and result["counts"].get("errors", 1) == 0
                            else "failed")
        if result["counts"].get("inconclusive", 0):
            result["detail"] = (
                f"{result['counts']['inconclusive']} benchmark(s) "
                "INCONCLUSIVE (empty dataset: no rows and no graph nodes, "
                "so there is no signal; nothing may pass vacuously)")
    else:
        if m:
            passed, total = (int(x) for x in m.groups())
            result["counts"] = {"passed": passed, "failed": total - passed,
                                "total": total}
        result["status"] = "passed" if proc.returncode == 0 else "failed"

    # Network-caused failure is a different verdict from a real failure:
    # it needs a traceback AND a network exception, so that descriptive
    # text (e.g. a filename mentioning getaddrinfo) cannot misfire it.
    if result["status"] == "failed" and "Traceback" in output \
            and NETWORK_HINTS.search(output):
        result["status"] = "requires-external-services"
        result["detail"] = ("failed with a network/DNS error signature; "
                            "no stage requires network access, so this "
                            "indicates an environment problem, not a "
                            "package defect")
    return result


def render_markdown(report):
    lines = [
        "# Pass 7.2 Phase 4 — Combined Test Suite Results",
        "",
        f"Run: {report['environment']['date_est']} / "
        f"{report['environment']['date_utc']}",
        f"Python: {report['environment']['python']} "
        f"({report['environment']['implementation']})",
        f"OS: {report['environment']['os']}",
        f"Package root: `{report['environment']['package_root']}`",
        "",
        "| Stage | Command | Result | Status | Duration |",
        "|---|---|---|---|---|",
    ]
    for s in report["stages"]:
        c = s["counts"]
        if s["id"] == "unit-tests":
            res = (f"{c.get('passed', 0)} passed, "
                   f"{c.get('failed', 0)} failed, "
                   f"{c.get('errors', 0)} errors, "
                   f"{c.get('skipped', 0)} skipped "
                   f"(ran {c.get('ran', 0)})")
        elif s["id"] == "benchmarks":
            res = (f"{c.get('passed', 0)} PASS, {c.get('failed', 0)} FAIL, "
                   f"{c.get('errors', 0)} ERROR, "
                   f"{c.get('inconclusive', 0)} INCONCLUSIVE")
        elif c:
            res = f"{c.get('passed', 0)}/{c.get('total', 0)}"
        else:
            res = s.get("detail", "—")
        dur = f"{s['duration_s']}s" if s["duration_s"] is not None else "—"
        lines.append(f"| {s['name']} | `{s['command']}` | {res} | "
                     f"**{s['status']}** | {dur} |")
    lines += ["",
              f"**Overall: {report['overall_status'].upper()}**",
              ""]
    unit = next((s for s in report["stages"] if s["id"] == "unit-tests"),
                None)
    if unit and unit.get("per_test_file"):
        lines += ["## Per-test-file counts (unit tests)", "",
                  "| Test file | Passed | Failed | Errors | Skipped | Total |",
                  "|---|---|---|---|---|---|"]
        for mod in sorted(unit["per_test_file"]):
            b = unit["per_test_file"][mod]
            lines.append(f"| `{mod}` | {b['passed']} | {b['failed']} | "
                         f"{b['errors']} | {b['skipped']} | {b['total']} |")
        lines.append("")
    lines += ["## Notes",
              "",
              "- Each stage ran as an isolated subprocess with the package "
              "root as its working directory (see the runner docstring for "
              "why in-process combination is unsafe).",
              "- No stage requires network access. The unit tests stub DNS "
              "(`tests/test_monitoring.py` replaces `socket.getaddrinfo` "
              "for its own module only) and serve HTTP only on 127.0.0.1.",
              "- Stage logs: `test-results/logs/<stage>.log` under the "
              "package root (or `--log-dir`).",
              ""]
    return "\n".join(lines)


def main(argv=None):
    ap = argparse.ArgumentParser(
        description="Run all four Pass 7.1 suites in isolated stages.")
    ap.add_argument("--json-out", default=None,
                    help="machine-readable report path (default: "
                         "<pkg>/PASS72_TEST_RESULTS_FULL.json)")
    ap.add_argument("--md-out", default=None,
                    help="human-readable report path (default: "
                         "<pkg>/PASS72_TEST_RESULTS.md)")
    ap.add_argument("--log-dir", default=None,
                    help="per-stage log directory (default: "
                         "<pkg>/test-results/logs)")
    ap.add_argument("--timeout", type=int, default=None,
                    help="per-stage timeout in seconds (default: per-stage "
                         "defaults, unit tests 600s)")
    ap.add_argument("--package-root", default=None,
                    help="package root to test (default: the directory "
                         "containing this script's parent, i.e. the "
                         "working copy). Use it to run the suites against "
                         "a fresh ZIP extraction without copying the "
                         "runner into it — the extraction stays pristine.")
    ap.add_argument("--skip-benchmarks", action="store_true",
                    help="do not run the benchmark stage (reported as "
                         "not-executed)")
    args = ap.parse_args(argv)

    pkg_root = Path(args.package_root).resolve() if args.package_root \
        else PKG_ROOT
    if not (pkg_root / "scripts" / "verify_pass4.py").exists():
        ap.error(f"not a package root (no scripts/verify_pass4.py): "
                 f"{pkg_root}")

    json_out = Path(args.json_out) if args.json_out else \
        pkg_root / "PASS72_TEST_RESULTS_FULL.json"
    md_out = Path(args.md_out) if args.md_out else \
        pkg_root / "PASS72_TEST_RESULTS.md"
    log_dir = Path(args.log_dir) if args.log_dir else \
        pkg_root / "test-results" / "logs"
    log_dir.mkdir(parents=True, exist_ok=True)

    report = {
        "suite": "Sindria Nexus Crosswalk Pass 7.2 Phase 4 — combined run",
        "runner": "scripts/run_full_suite.py",
        "environment": environment(pkg_root),
        "stages": [],
    }
    with tempfile.TemporaryDirectory() as tmp:
        bench_json = Path(tmp) / "benchmarks.json"
        for stage in STAGES:
            if stage["id"] == "benchmarks" and args.skip_benchmarks:
                report["stages"].append({
                    "id": "benchmarks", "name": stage["name"],
                    "command": " ".join(stage["cmd"]),
                    "cwd": str(pkg_root), "status": "not-executed",
                    "exit_code": None, "duration_s": None, "counts": {},
                    "detail": "skipped by --skip-benchmarks",
                    "log": None,
                })
                continue
            timeout = args.timeout or DEFAULT_TIMEOUTS[stage["id"]]
            report["stages"].append(run_stage(
                stage, pkg_root, log_dir, timeout,
                bench_json_path=bench_json
                if stage["id"] == "benchmarks" else None))

    statuses = [s["status"] for s in report["stages"]]
    if all(s == "passed" for s in statuses):
        report["overall_status"] = "passed"
    elif any(s in ("failed", "timeout") for s in statuses):
        report["overall_status"] = "failed"
    elif any(s == "requires-external-services" for s in statuses):
        report["overall_status"] = "requires-external-services"
    else:
        report["overall_status"] = "passed-with-not-executed"

    json_out.write_text(json.dumps(report, indent=1), encoding="utf-8")
    md_out.write_text(render_markdown(report), encoding="utf-8")

    print(render_markdown(report))
    print(f"Full JSON report: {json_out}")
    print(f"Markdown report:  {md_out}")
    print(f"Stage logs:       {log_dir}")
    return 0 if report["overall_status"] in (
        "passed", "passed-with-not-executed") else 1


if __name__ == "__main__":
    sys.exit(main())
