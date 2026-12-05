#!/usr/bin/env python3
"""ISO/IEC 42001:2023 Control_ID resolution check (spec sections 3 and 5).

The package (this repository) contains NO ISO control
list file: no CSV or table enumerates the 69 ISO items. Resolution of every
Control_ID used in the mappings CSVs is therefore verified here against the
standard's published structure as recorded in independent public listings
of the ISO/IEC 42001:2023 table of contents / Annex A Table A.1:

  - Annex A 38 controls (9 groups A.2-A.10):
      https://iso42001toolkit.com/iso-42001-annex-a-controls.html
      https://www.tillerbridge.com/governance/iso-42001-checklist/
      https://www.tcsa.in/frameworks/iso-42001/controls
      https://docs.modulos.ai/frameworks/iso-42001/annexes-a-d
  - Clauses 4-10 structure (incl. 6.3 Planning of changes, 8.4 AI system
    impact assessment, 9.2.1/9.2.2, 9.3.1-9.3.3):
      https://atoro.io/iso-42001-requirements/  (from the published table of
        contents via Standards Australia and the official ISO preview PDF)
      https://advisera.com/articles/iso-42001-clauses-requirements/

The "31 clause/subclause" count uses the package's leaf convention: bare
6.1 / 7.5 / 9.3 are exploded into their subclauses (6.1.1-6.1.4, 7.5.1-7.5.3,
9.3.1-9.3.3) while bare 9.2 is kept as one item (not exploded into 9.2.1 /
9.2.2). A fully-exploded leaf count would be 32; a bare-clause count 24.
The convention is stated in ISO-42001-CONTROLS.md ('Counting convention').

READ-ONLY with respect to the repository; writes audit_iso_split.json next to this script.
"""
import csv
import json
import sys
from pathlib import Path

PKG = Path(__file__).resolve().parent.parent  # repository root

# ISO/IEC 42001:2023 Annex A, Table A.1 -- 38 reference controls.
ANNEX_A_38 = [
    "A.2.2", "A.2.3", "A.2.4",
    "A.3.2", "A.3.3",
    "A.4.2", "A.4.3", "A.4.4", "A.4.5", "A.4.6",
    "A.5.2", "A.5.3", "A.5.4", "A.5.5",
    "A.6.1.2", "A.6.1.3",
    "A.6.2.2", "A.6.2.3", "A.6.2.4", "A.6.2.5", "A.6.2.6", "A.6.2.7", "A.6.2.8",
    "A.7.2", "A.7.3", "A.7.4", "A.7.5", "A.7.6",
    "A.8.2", "A.8.3", "A.8.4", "A.8.5",
    "A.9.2", "A.9.3", "A.9.4",
    "A.10.2", "A.10.3", "A.10.4",
]

# Clauses 4-10 leaf items under the package's 31-count convention.
CLAUSES_31 = [
    "4.1", "4.2", "4.3", "4.4",
    "5.1", "5.2", "5.3",
    "6.1.1", "6.1.2", "6.1.3", "6.1.4", "6.2", "6.3",
    "7.1", "7.2", "7.3", "7.4", "7.5.1", "7.5.2", "7.5.3",
    "8.1", "8.2", "8.3", "8.4",
    "9.1", "9.2", "9.3.1", "9.3.2", "9.3.3",
    "10.1", "10.2",
]

assert len(ANNEX_A_38) == 38
assert len(CLAUSES_31) == 31


def main():
    used = set()
    per_fw = {}
    for fw, f in [("CA", "california-preview/data/ca_mappings.csv"),
                  ("EU", "eu-ai-act/data/eu_mappings.csv"),
                  ("NIST", "nist-ai-rmf/data/nist_mappings.csv"),
                  ("CO", "colorado/data/co_mappings.csv")]:
        s = {r["Control_ID"] for r in csv.DictReader(open(PKG / f))}
        per_fw[fw] = sorted(s)
        used |= s
    standard = set(ANNEX_A_38) | set(CLAUSES_31)
    report = {
        "used_distinct": len(used),
        "standard_set_size": len(standard),
        "used_not_in_standard": sorted(used - standard),
        "standard_never_used": sorted(standard - used),
        "annex_used": sorted(c for c in used if c.startswith("A.")),
        "annex_expected": len(ANNEX_A_38),
        "clause_used": sorted(c for c in used if not c.startswith("A.")),
        "clause_expected": len(CLAUSES_31),
        "split_matches_31_38_claim": (
            len([c for c in used if c.startswith("A.")]) == 38
            and len([c for c in used if not c.startswith("A.")]) == 31),
        "per_framework": per_fw,
        "annex_groups": {
            g: sorted(c for c in used if c.startswith(f"A.{g}."))
            for g in ["2", "3", "4", "5", "6", "7", "8", "9", "10"]
        },
    }
    out = Path(__file__).parent / "audit_iso_split.json"
    out.write_text(json.dumps(report, indent=2))
    print(f"wrote {out}")
    print(json.dumps({k: v for k, v in report.items()
                      if k not in ("per_framework", "annex_used", "clause_used")}, indent=2))
    failures = []
    if used != standard:
        failures.append(f"used set != standard set "
                        f"(used-not-in-standard: {sorted(used - standard)}; "
                        f"standard-never-used: {sorted(standard - used)})")
    if not report["split_matches_31_38_claim"]:
        failures.append("split is not 69 = 38 Annex A + 31 clause")
    if failures:
        print("FAILURES: " + "; ".join(failures))
        return 1
    print("AUDIT_ISO_SPLIT: all checks pass")
    return 0


if __name__ == "__main__":
    sys.exit(main())
