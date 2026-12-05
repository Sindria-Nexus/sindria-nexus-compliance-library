#!/usr/bin/env python3
"""Test coverage report (Pass 7.2 Phase 4) — stdlib `trace` only.

No third-party coverage tool is installed in this environment, so this
script drives the standard library ``trace`` module (``--count``) over
the same four stages ``scripts/run_full_suite.py`` runs, each in its own
cover directory, then merges the per-stage ``.cover`` files and reports
per-module line coverage for ``algorithms/``, ``pqc/algorithms/``,
``scripts/`` and ``monitoring/``.

Usage (from anywhere)::

    python3 scripts/run_coverage.py [--package-root PATH]
                                    [--out-md PATH] [--out-json PATH]
                                    [--coverdir PATH] [--timeout SECONDS]

Outputs (defaults under the package root):
* ``PASS72_COVERAGE.md`` / ``PASS72_COVERAGE.json`` — per-module
  executed / missed / total lines and coverage %, plus a list of modules
  in the four areas that were never executed at all.
* ``test-results/coverage/<stage>/`` — the raw ``trace`` coverdirs.

How the merge works: a ``.cover`` line is either a right-aligned count
(``    12:     x = 1`` — executed), ``>>>>>>`` (never executed, no colon)
or blank/comment (not executable, ignored). Counts are summed across
the four stages per (file, line). A ``.cover`` file is attributed to a
package file only when its dotted module name resolves to a real file
under the package root (``a.b`` -> ``a/b.py``, ``a.__init__`` ->
``a/__init__.py``); stdlib and third-party cover files are ignored.

Caveats, stated plainly:
* ``trace`` counts LINES, not branches: a line that ran counts as
  covered even if only one of its branches ran.
* Coverage is measured for the code the four suites actually execute.
  A module at 0% means no suite imports it, not that it is broken.
* ``trace`` slows execution considerably (the unit-test stage takes
  several minutes under it); per-stage timeouts default to 1800s.
* Line counts include docstrings and comments? No: only lines trace
  marks executable (count or ``>>>>>>``) are counted; blank and
  comment-only lines carry no marker and are ignored.
* ``trace`` swallows the traced program's exit code (``python -m
  trace`` exits 0 even when the traced program exits 1 — reproduced
  in Phase 12, D-2). Stage pass/fail is therefore taken from a DIRECT
  pre-run of each stage (same command without the ``trace`` prefix),
  never from the traced run's return code; the traced run supplies
  coverage data only. In ``--merge-only`` mode no stage is run, so
  stage statuses are reported as ``unknown``, never ``passed``.
"""

import argparse
import json
import re
import subprocess
import sys
import time
from pathlib import Path

PKG_ROOT = Path(__file__).resolve().parent.parent
PY = sys.executable or "python3"

STAGES = [
    ("main-verification", [PY, "-m", "trace", "--count", "--missing",
                           "scripts/verify_pass4.py"]),
    ("pqc-validation", [PY, "-m", "trace", "--count", "--missing",
                        "pqc/validation/validate_pqc.py"]),
    ("unit-tests", [PY, "-m", "trace", "--count", "--missing",
                    "--module", "unittest", "discover", "-s", "tests"]),
    ("benchmarks", [PY, "-m", "trace", "--count", "--missing",
                    "--module", "benchmarks.harness", "--all"]),
]

# Areas the Phase 4 directive asks about. Only .py files directly under
# these directories (recursively) are reported.
AREAS = ("algorithms", "pqc/algorithms", "scripts", "monitoring")

COVER_COUNT_RE = re.compile(r"^ *(\d+): (.*)$")
COVER_MISSED_RE = re.compile(r"^>>>>>> (.*)$")


def build_stem_index(pkg_root):
    """{file stem: package-relative path} for every .py in the package."""
    index = {}
    for path in pkg_root.rglob("*.py"):
        if "__pycache__" in path.parts:
            continue
        index.setdefault(path.stem, path.relative_to(pkg_root))
    return index


def resolve_module(pkg_root, cover_name, stem_index):
    """Map a .cover stem (dotted module name) to a package-relative path.

    Returns a Path relative to pkg_root, or None if it does not resolve
    to a file inside the package (stdlib / third-party / generated).
    """
    stem = cover_name[:-len(".cover")]
    parts = stem.split(".")
    candidates = []
    if parts[-1] == "__init__":
        candidates.append(Path(*parts[:-1]) / "__init__.py")
    else:
        candidates.append(Path(*parts).with_suffix(".py"))
        candidates.append(Path(*parts) / "__init__.py")
    for cand in candidates:
        if (pkg_root / cand).is_file():
            return cand
    # Script entry points run as files get the BARE stem as cover name
    # (e.g. validate_pqc.cover, verify_pass4.cover) — that is the only
    # case where a stem lookup is sound. A dotted name that does not
    # resolve to a package file is stdlib / third-party (e.g.
    # collections.__init__.cover) and must return None: falling back to
    # the stem index for those would misattribute every stdlib
    # __init__ cover to whichever package __init__.py rglob finds first.
    if len(parts) == 1:
        return stem_index.get(parts[0])
    return None


def merge_coverdirs(pkg_root, stage_dirs):
    """Merge .cover files from all stage dirs.

    Returns {rel_path_str: {lineno: executed_count}} where a count of 0
    means the line is executable but never ran in any stage.
    """
    merged = {}
    stem_index = build_stem_index(pkg_root)
    for stage_dir in stage_dirs:
        for cover_path in sorted(Path(stage_dir).glob("*.cover")):
            rel = resolve_module(pkg_root, cover_path.name, stem_index)
            if rel is None:
                continue
            per_line = merged.setdefault(str(rel), {})
            for lineno, raw in enumerate(
                    cover_path.read_text(encoding="utf-8",
                                         errors="replace").splitlines(), 1):
                # trace .cover format: counted lines are "%6d: <code>"
                # (count right-aligned), missed lines are ">>>>>> <code>"
                # (no colon), blank/comment lines carry no marker at all.
                m = COVER_COUNT_RE.match(raw)
                if m:
                    count = int(m.group(1))
                elif COVER_MISSED_RE.match(raw):
                    count = 0
                else:
                    continue  # blank / comment-only line: not executable
                per_line[lineno] = per_line.get(lineno, 0) + count
    return merged


def module_stats(pkg_root, merged):
    """Per-module stats for the four areas, including never-executed files."""
    stats = {}
    for area in AREAS:
        for path in sorted((pkg_root / area).rglob("*.py")):
            if "__pycache__" in path.parts:
                continue
            rel = str(path.relative_to(pkg_root))
            lines = merged.get(rel, {})
            executed = sum(1 for c in lines.values() if c > 0)
            missed = sum(1 for c in lines.values() if c == 0)
            total = executed + missed
            stats[rel] = {
                "executed": executed,
                "missed": missed,
                "total": total,
                "coverage_pct": round(100.0 * executed / total, 1)
                if total else None,
                "never_executed": total == 0,
            }
    return stats


def main(argv=None):
    ap = argparse.ArgumentParser(
        description="Line coverage of the four suites via stdlib trace.")
    ap.add_argument("--package-root", default=None)
    ap.add_argument("--out-md", default=None)
    ap.add_argument("--out-json", default=None)
    ap.add_argument("--coverdir", default=None,
                    help="raw trace coverdirs (default: "
                         "<pkg>/test-results/coverage)")
    ap.add_argument("--timeout", type=int, default=1800,
                    help="per-stage timeout in seconds (default 1800)")
    ap.add_argument("--merge-only", action="store_true",
                    help="skip the traced runs and re-merge the existing "
                         "coverdirs (useful after fixing the merge logic)")
    args = ap.parse_args(argv)
    pkg_root = Path(args.package_root).resolve() if args.package_root \
        else PKG_ROOT
    out_md = Path(args.out_md) if args.out_md else \
        pkg_root / "PASS72_COVERAGE.md"
    out_json = Path(args.out_json) if args.out_json else \
        pkg_root / "PASS72_COVERAGE.json"
    coverdir = Path(args.coverdir) if args.coverdir else \
        pkg_root / "test-results" / "coverage"

    stage_dirs = []
    stage_results = []
    if args.merge_only:
        for stage_id, _ in STAGES:
            stage_dir = coverdir / stage_id
            if not stage_dir.is_dir():
                print(f"[{stage_id}] no coverdir at {stage_dir}; "
                      "cannot --merge-only")
                return 1
            stage_dirs.append(stage_dir)
            stage_results.append({
                "id": stage_id, "command": "(re-merged from saved coverdir)",
                "status": "unknown", "duration_s": None,
                "detail": "not re-run; status unknown from saved coverdir",
                "exit_code": None,
            })
        print("merge-only: re-merging saved coverdirs, no traced runs; "
              "stage statuses are unknown, not passed")
    else:
        for stage_id, base_cmd in STAGES:
            stage_dir = coverdir / stage_id
            stage_dir.mkdir(parents=True, exist_ok=True)
            stage_dirs.append(stage_dir)
            # D-2 fix: `python -m trace` exits 0 even when the traced
            # program exits 1, so the traced run's return code cannot
            # attest pass/fail. Run the stage DIRECTLY first (same
            # command with the trace prefix stripped) and take the
            # stage status from that run's exit code; the traced run
            # that follows supplies coverage data only. The trace
            # prefix is [python, -m, trace, --count, --missing];
            # what follows is either a script path (run directly) or
            # `--module <name> <args>` (run as `python -m <name>
            # <args>` — a bare `--module` is not a python flag).
            if base_cmd[1:5] == ["-m", "trace", "--count", "--missing"]:
                _rest = base_cmd[5:]
                if _rest and _rest[0] == "--module":
                    direct_cmd = [base_cmd[0], "-m"] + _rest[1:]
                else:
                    direct_cmd = [base_cmd[0]] + _rest
            else:
                direct_cmd = base_cmd[:]
            try:
                direct = subprocess.run(direct_cmd, cwd=pkg_root,
                                        capture_output=True, text=True,
                                        timeout=args.timeout)
                status = "passed" if direct.returncode == 0 else "failed"
                detail = ""
                direct_rc = direct.returncode
            except subprocess.TimeoutExpired:
                direct = None
                status = "timeout"
                detail = f"direct pre-run exceeded the {args.timeout}s timeout"
                direct_rc = None
            cmd = base_cmd[:]
            # insert --coverdir right after "trace" options: the command is
            # [python, -m, trace, --count, --missing, ...]; put --coverdir
            # after --missing.
            idx = cmd.index("--missing") + 1
            cmd[idx:idx] = ["--coverdir", str(stage_dir)]
            started = time.monotonic()
            if status == "timeout":
                # A direct run that times out would time out under trace
                # too (trace is slower); skip the traced run for this stage.
                proc = None
            else:
                try:
                    proc = subprocess.run(cmd, cwd=pkg_root,
                                          capture_output=True,
                                          text=True, timeout=args.timeout)
                except subprocess.TimeoutExpired:
                    proc = None
                    # A traced run that times out is a measurement
                    # failure, not a stage result: the status stays
                    # whatever the direct run established, and the
                    # traced timeout is recorded in the detail (the
                    # coverage for this stage is then partial, which
                    # the totals reflect).
                    detail = (detail + "; " if detail else "") + \
                        f"traced run exceeded the {args.timeout}s timeout"
            stage_results.append({
                "id": stage_id,
                "command": " ".join(cmd),
                "direct_command": " ".join(direct_cmd),
                "direct_exit_code": direct_rc,
                "status": status,
                "duration_s": round(time.monotonic() - started, 1),
                "detail": detail,
                "exit_code": direct_rc,
            })
            print(f"[{stage_id}] {status} "
                  f"({stage_results[-1]['duration_s']}s)")

    merged = merge_coverdirs(pkg_root, stage_dirs)
    stats = module_stats(pkg_root, merged)
    covered = {k: v for k, v in stats.items() if v["total"] > 0}
    tot_exec = sum(v["executed"] for v in covered.values())
    tot_missed = sum(v["missed"] for v in covered.values())
    tot = tot_exec + tot_missed
    report = {
        "tool": "stdlib trace module (--count); no coverage tool installed",
        "package_root": str(pkg_root),
        "stages": stage_results,
        "areas": list(AREAS),
        "totals": {
            "modules": len(stats),
            "modules_with_coverage_data": len(covered),
            "modules_never_executed": sum(
                1 for v in stats.values() if v["never_executed"]),
            "executed_lines": tot_exec,
            "missed_lines": tot_missed,
            "total_executable_lines": tot,
            "coverage_pct": round(100.0 * tot_exec / tot, 1) if tot else None,
        },
        "modules": stats,
    }
    out_json.write_text(json.dumps(report, indent=1), encoding="utf-8")

    lines = ["# Pass 7.2 Phase 4 — Test Coverage Report",
             "",
             "Tool: **stdlib `trace` module (`--count`)** — no third-party "
             "coverage tool is installed in this environment. Line coverage "
             "only (not branch coverage).",
             "",
             f"Overall (four areas, modules with data): "
             f"**{report['totals']['coverage_pct']}%** "
             f"({tot_exec}/{tot} executable lines), "
             f"{len(covered)} of {len(stats)} modules executed at least once.",
             "",
             "| Module | Executed | Missed | Total | Coverage |",
             "|---|---|---|---|---|"]
    for rel in sorted(stats):
        s = stats[rel]
        pct = f"{s['coverage_pct']}%" if s["coverage_pct"] is not None \
            else "never executed"
        lines.append(f"| `{rel}` | {s['executed']} | {s['missed']} | "
                     f"{s['total']} | {pct} |")
    lines += ["",
              "## Notes",
              "",
              "- A module at 0% / 'never executed' means no suite imports "
              "it; it is not evidence of a defect.",
              "- Raw `trace` coverdirs: `test-results/coverage/<stage>/`.",
              ""]
    out_md.write_text("\n".join(lines), encoding="utf-8")
    print(f"Coverage: {report['totals']['coverage_pct']}% "
          f"({tot_exec}/{tot} lines)")
    print(f"JSON: {out_json}")
    print(f"Markdown: {out_md}")
    if args.merge_only:
        # Reporting only: no stage was run, so there is no pass/fail to
        # attest and the exit code must not claim one. Statuses are
        # "unknown" by design (see above).
        print("merge-only: coverage re-merged; stage statuses unknown")
        return 0
    return 0 if all(s["status"] == "passed" for s in stage_results) else 1


if __name__ == "__main__":
    sys.exit(main())
