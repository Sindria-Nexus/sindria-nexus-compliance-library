#!/usr/bin/env python3
"""Row-level diff between two crosswalk package directories.

Usage:
    python3 scripts/diff_report.py <old_pkg_dir> <new_pkg_dir>
    python3 scripts/diff_report.py --self-test

Compares the 8 data CSVs row by row — keyed by (Control_ID, Req_ID) for
mappings files and by Req_ID for requirements files — and prints added /
removed / changed rows with field-level diffs, plus a summary. This is the
"changes since last release" defense against spurious or missing mappings:
a release diff should show ONLY the intended changes.

Exit code: 0 when the diff completes (differences are expected output);
1 on a data error (duplicate keys inside one file); 2 on usage errors or
missing directories/files.
"""

import csv
import sys
import tempfile
from pathlib import Path

CSV_PATHS = (
    "california-preview/data/ca_mappings.csv",
    "california-preview/data/ca_requirements.csv",
    "eu-ai-act/data/eu_mappings.csv",
    "eu-ai-act/data/eu_requirements.csv",
    "nist-ai-rmf/data/nist_mappings.csv",
    "nist-ai-rmf/data/nist_requirements.csv",
    "colorado/data/co_mappings.csv",
    "colorado/data/co_requirements.csv",
)


def _key(row, is_mapping):
    return (row["Control_ID"], row["Req_ID"]) if is_mapping else row["Req_ID"]


def read_csv_keyed(path, is_mapping):
    """Read a CSV into {key: row}; raises ValueError on duplicate keys."""
    rows = {}
    with open(path, newline="", encoding="utf-8") as fh:
        for row in csv.DictReader(fh):
            k = _key(row, is_mapping)
            if k in rows:
                raise ValueError(f"duplicate key {k!r} in {path}")
            rows[k] = row
    return rows


def diff_file(old_dir, new_dir, rel):
    """Diff one CSV. Returns (added, removed, changed) where changed is a
    list of (key, {field: (old_value, new_value)})."""
    is_mapping = rel.endswith("_mappings.csv")
    old = read_csv_keyed(Path(old_dir) / rel, is_mapping)
    new = read_csv_keyed(Path(new_dir) / rel, is_mapping)
    added = sorted(set(new) - set(old), key=str)
    removed = sorted(set(old) - set(new), key=str)
    changed = []
    for k in sorted(set(old) & set(new), key=str):
        diffs = {f: (old[k][f], new[k][f]) for f in old[k]
                 if old[k][f] != new[k].get(f)}
        if diffs:
            changed.append((k, diffs))
    return added, removed, changed


def diff_packages(old_dir, new_dir):
    """Diff all 8 CSVs. Returns {rel: (added, removed, changed)}."""
    old_dir, new_dir = Path(old_dir), Path(new_dir)
    for d in (old_dir, new_dir):
        if not d.is_dir():
            raise FileNotFoundError(f"not a directory: {d}")
    results = {}
    for rel in CSV_PATHS:
        for d in (old_dir, new_dir):
            if not (d / rel).is_file():
                raise FileNotFoundError(f"missing file: {d / rel}")
        results[rel] = diff_file(old_dir, new_dir, rel)
    return results


def format_report(results):
    lines = []
    total_added = total_removed = total_changed = 0
    for rel, (added, removed, changed) in results.items():
        total_added += len(added)
        total_removed += len(removed)
        total_changed += len(changed)
        lines.append(f"== {rel}: +{len(added)} added, -{len(removed)} removed, "
                     f"~{len(changed)} changed")
        for k in added:
            lines.append(f"  ADDED   {k}")
        for k in removed:
            lines.append(f"  REMOVED {k}")
        for k, diffs in changed:
            lines.append(f"  CHANGED {k}")
            for field, (old_v, new_v) in diffs.items():
                lines.append(f"    {field}: {old_v!r} -> {new_v!r}")
    lines.append(f"TOTAL: +{total_added} added, -{total_removed} removed, "
                 f"~{total_changed} changed rows across {len(results)} CSVs")
    return "\n".join(lines)


def main(argv=None):
    argv = list(sys.argv[1:] if argv is None else argv)
    if argv == ["--self-test"]:
        return 0 if self_test() else 1
    if len(argv) != 2:
        print(__doc__.strip().splitlines()[3], file=sys.stderr)
        print("usage: python3 scripts/diff_report.py <old_pkg_dir> <new_pkg_dir>",
              file=sys.stderr)
        return 2
    try:
        results = diff_packages(argv[0], argv[1])
    except (FileNotFoundError, ValueError) as exc:
        print(f"ERROR: {exc}", file=sys.stderr)
        return 1
    print(format_report(results))
    return 0


def self_test():
    """Toy diff in /tmp: one added row, one removed row, one changed cell,
    one unchanged row. Asserts the diff reports exactly those."""
    with tempfile.TemporaryDirectory() as tmp:
        old_dir, new_dir = Path(tmp) / "old", Path(tmp) / "new"
        for d in (old_dir, new_dir):
            (d / "california-preview/data").mkdir(parents=True)
            for rel in CSV_PATHS:
                if rel.startswith("california-preview/data/ca_mappings"):
                    continue
                (d / rel).parent.mkdir(parents=True, exist_ok=True)
                (d / rel).write_text("Req_ID\n", encoding="utf-8")
        header = "Control_ID,Req_ID,Match_Strength,Gap\n"
        (old_dir / "california-preview/data/ca_mappings.csv").write_text(
            header + "A.1,R1,Partial,gap one\n"
                     "A.2,R2,None,gap two\n"
                     "A.3,R3,Partial,gap three\n", encoding="utf-8")
        (new_dir / "california-preview/data/ca_mappings.csv").write_text(
            header + "A.1,R1,Partial,gap one CHANGED\n"
                     "A.2,R2,None,gap two\n"
                     "A.4,R4,Partial,gap four\n", encoding="utf-8")
        results = diff_packages(str(old_dir), str(new_dir))
        added, removed, changed = results["california-preview/data/ca_mappings.csv"]
        assert added == [("A.4", "R4")], added
        assert removed == [("A.3", "R3")], removed
        assert len(changed) == 1 and changed[0][0] == ("A.1", "R1"), changed
        assert changed[0][1] == {"Gap": ("gap one", "gap one CHANGED")}, changed
        for rel, (a, r, c) in results.items():
            if rel != "california-preview/data/ca_mappings.csv":
                assert not a and not r and not c, (rel, a, r, c)
        print("diff_report self-test: OK "
              "(1 added, 1 removed, 1 changed, 5 unchanged files clean)")
        return True


if __name__ == "__main__":
    sys.exit(main())
