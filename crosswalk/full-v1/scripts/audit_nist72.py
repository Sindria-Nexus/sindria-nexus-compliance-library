#!/usr/bin/env python3
"""NIST AI RMF 72-subcategory verification (spec section 8).

Parses nist_requirements.csv Req_IDs AND Citations, reconstructs the set of
AI RMF Core subcategories covered, and checks:
  - total distinct subcategories == 72
  - per-function counts == GOVERN 19 / MAP 18 / MEASURE 22 / MANAGE 13
    (counts stated in nist-ai-rmf/data/data-dictionary.md)
  - no subcategory appears in more than one requirement (no duplicates)
  - every category's subcategories form a contiguous 1..N range (catches
    omissions without assuming anything beyond the Core's own structure)
  - Req_ID parse agrees with the Citation range on every row
READ-ONLY.
"""
import csv
import json
import re
import sys
from collections import defaultdict
from pathlib import Path

PKG = Path(__file__).resolve().parent.parent  # repository root
REQ = PKG / "nist-ai-rmf/data/nist_requirements.csv"

# Canonical AI RMF 1.0 Core structure: max subcategory per (function, category),
# i.e. the subcategory ranges in Tables 1-4 of NIST AI 100-1. Used ONLY to
# name omissions; the contiguity + totals checks do not depend on it.
CANONICAL_MAX = {
    "GOVERN": {1: 7, 2: 3, 3: 2, 4: 3, 5: 2, 6: 2},
    "MAP": {1: 6, 2: 3, 3: 5, 4: 2, 5: 2},
    "MEASURE": {1: 3, 2: 13, 3: 3, 4: 3},
    "MANAGE": {1: 4, 2: 4, 3: 2, 4: 3},
}
EXPECTED_PER_FUNCTION = {"GOVERN": 19, "MAP": 18, "MEASURE": 22, "MANAGE": 13}


def parse_req_id(rid):
    """NIST-<FUNC>-<cat>-<sub>[-<sub_end>] -> (func, cat, [subs])."""
    m = re.fullmatch(r"NIST-(GOVERN|MAP|MEASURE|MANAGE)-(\d+)-(\d+)(?:-(\d+))?", rid)
    if not m:
        return None
    func, cat, a, b = m.group(1), int(m.group(2)), int(m.group(3)), m.group(4)
    subs = list(range(a, int(b) + 1)) if b else [a]
    return func, cat, subs


def parse_citation(cit):
    """Extract subcategory ranges from a Citation like
    'NIST AI RMF 1.0 (NIST AI 100-1), GOVERN 1.3-1.4' or
    '..., MAP 3.3-3.5' or '..., GOVERN 1.1' (single) or
    '..., GOVERN 1.3-4' etc. Returns list of (func, cat, sub)."""
    out = []
    # find the part after the closing paren of "(NIST AI 100-1)"
    tail = cit.split("),", 1)[-1].strip() if ")," in cit else cit
    # patterns: FUNC c.s or FUNC c.s-c.t or FUNC c.s-t
    for m in re.finditer(r"(GOVERN|MAP|MEASURE|MANAGE)\s+(\d+)\.(\d+)(?:\s*[-\u2013\u2014]\s*(?:(\d+)\.)?(\d+))?", tail):
        func, cat, a, bcat, b = m.group(1), int(m.group(2)), int(m.group(3)), m.group(4), m.group(5)
        if b is None:
            out.append((func, cat, a))
        else:
            end = int(b)
            for s in range(a, end + 1):
                out.append((func, cat, s))
    return out


def main():
    rows = list(csv.DictReader(open(REQ, newline="", encoding="utf-8")))
    report = {"rows": len(rows), "req_id_parse_failures": [], "citation_parse": {},
              "disagreements": [], "duplicates": [], "omissions": [],
              "per_function": {}, "total_distinct": 0, "total_expected": 72}

    owner = {}  # (func, cat, sub) -> Req_ID
    for r in rows:
        rid = r["Req_ID"]
        parsed = parse_req_id(rid)
        if parsed is None:
            report["req_id_parse_failures"].append(rid)
            continue
        func, cat, subs = parsed
        cited = parse_citation(r["Citation"])
        report["citation_parse"][rid] = {
            "citation": r["Citation"],
            "parsed_from_citation": [f"{f} {c}.{s}" for f, c, s in cited],
        }
        id_set = {(func, cat, s) for s in subs}
        cit_set = set(cited)
        if id_set != cit_set:
            report["disagreements"].append({
                "Req_ID": rid,
                "from_Req_ID": sorted(f"{f} {c}.{s}" for f, c, s in id_set),
                "from_Citation": sorted(f"{f} {c}.{s}" for f, c, s in cit_set),
                "citation_text": r["Citation"],
            })
        for key in sorted(id_set):
            if key in owner:
                report["duplicates"].append({
                    "subcategory": f"{key[0]} {key[1]}.{key[2]}",
                    "requirements": sorted({owner[key], rid}),
                })
            else:
                owner[key] = rid

    # per-function counts
    for func, exp in EXPECTED_PER_FUNCTION.items():
        got = sorted({k for k in owner if k[0] == func})
        report["per_function"][func] = {
            "expected": exp, "actual": len(got),
            "match": len(got) == exp,
            "subcategories": [f"{c}.{s}" for _, c, s in got],
        }
    report["total_distinct"] = len(owner)
    report["total_match"] = len(owner) == 72

    # omissions vs canonical structure + contiguity check
    for func, cats in CANONICAL_MAX.items():
        for cat, mx in cats.items():
            covered = sorted(s for (f, c, s) in owner if f == func and c == cat)
            expected = list(range(1, mx + 1))
            missing = [s for s in expected if s not in covered]
            extra = [s for s in covered if s not in expected]
            contiguous = covered == list(range(1, (max(covered) + 1) if covered else 1)) and covered and covered[0] == 1
            if missing or extra or not contiguous:
                report["omissions"].append({
                    "function": func, "category": cat,
                    "covered": covered, "expected_1_to_N": expected,
                    "missing": missing, "unexpected": extra,
                    "contiguous_from_1": contiguous,
                })
    # categories present in data but not in canonical map
    for (func, cat, _s) in sorted(owner):
        if cat not in CANONICAL_MAX.get(func, {}):
            report["omissions"].append({
                "function": func, "category": cat,
                "issue": "category not in canonical AI RMF 1.0 Core structure",
            })

    out = Path(__file__).parent / "audit_nist72.json"
    out.write_text(json.dumps(report, indent=2))
    print(f"wrote {out}")
    print(json.dumps({
        "rows": report["rows"],
        "req_id_parse_failures": report["req_id_parse_failures"],
        "disagreements": report["disagreements"],
        "duplicates": report["duplicates"],
        "omissions": report["omissions"],
        "per_function": {k: (v["actual"], v["expected"], v["match"])
                         for k, v in report["per_function"].items()},
        "total_distinct": report["total_distinct"],
        "total_match": report["total_match"],
    }, indent=2))
    failures = []
    if not report["total_match"]:
        failures.append(f"total distinct subcategories {report['total_distinct']} != 72")
    if report["req_id_parse_failures"]:
        failures.append(f"Req_ID parse failures: {report['req_id_parse_failures']}")
    if report["disagreements"]:
        failures.append(f"Req_ID/Citation disagreements: {len(report['disagreements'])}")
    if report["duplicates"]:
        failures.append(f"duplicate subcategories: {len(report['duplicates'])}")
    if report["omissions"]:
        failures.append(f"omissions/non-contiguous categories: {len(report['omissions'])}")
    if any(not v["match"] for v in report["per_function"].values()):
        failures.append("per-function counts do not match 19/18/22/13")
    if failures:
        print("FAILURES: " + "; ".join(failures))
        return 1
    print("AUDIT_NIST72: all checks pass")
    return 0


if __name__ == "__main__":
    sys.exit(main())
