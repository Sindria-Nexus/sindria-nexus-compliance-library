#!/usr/bin/env python3
"""Pass 4 data-integrity audit for the Sindria Nexus compliance crosswalk package.

READ-ONLY: reads CSVs under the repository root, writes
findings JSON to stdout / a JSON file next to this script. Never edits pkg/.
"""
import csv
import json
import re
import sys
from collections import Counter, defaultdict
from pathlib import Path
from urllib.parse import urlparse

PKG = Path(__file__).resolve().parent.parent  # repository root

FRAMEWORKS = {
    "CA":   ("california-preview", "ca_requirements.csv", "ca_mappings.csv"),
    "EU":   ("eu-ai-act", "eu_requirements.csv", "eu_mappings.csv"),
    "NIST": ("nist-ai-rmf", "nist_requirements.csv", "nist_mappings.csv"),
    "CO":   ("colorado", "co_requirements.csv", "co_mappings.csv"),
}

# Expected values taken from the task brief + package READMEs / data dictionaries.
EXPECTED = {
    "CA":   {"reqs": 40, "maps": 123,
             "strength": {"Partial": 88, "None": 35, "Full": 0},
             "confidence": {"High": 89, "Medium": 34, "Low": 0}},
    "EU":   {"reqs": 18, "maps": 90,
             "strength": {"Partial": 83, "None": 7, "Full": 0},
             "confidence": {"High": 0, "Medium": 90, "Low": 0}},
    "NIST": {"reqs": 37, "maps": 127,
             "strength": {"Partial": 121, "None": 6, "Full": 0},
             "confidence": {"High": 127, "Medium": 0, "Low": 0}},
    "CO":   {"reqs": 6, "maps": 47,
             "strength": {"Partial": 34, "None": 13, "Full": 0},
             "confidence": {"High": 22, "Medium": 25, "Low": 0}},
    "TOTAL": {"reqs": 101, "maps": 387,
              "strength": {"Partial": 326, "None": 61, "Full": 0},
              "confidence": {"High": 238, "Medium": 149, "Low": 0}},
}

# Blank-by-design / blank-allowed columns per the data dictionaries.
# Mapping files: Reviewer + Last_Reviewed blank by design (expert reviewer only);
# Date_Accessed blank allowed where no real access date is established.
MAP_BLANK_OK = {"Reviewer", "Last_Reviewed", "Date_Accessed"}
REQ_BLANK_OK = set()

ALLOWED_SOURCE_TYPES = {
    "Official text read",
    "Official URL cited; direct read not confirmed",
    "Mirror",
    "Secondary (law firm)",
}

DATE_RE = re.compile(r"^\d{4}-\d{2}-\d{2}$")


def read_csv(path):
    with open(path, newline="", encoding="utf-8") as fh:
        reader = csv.DictReader(fh)
        rows = list(reader)
        return reader.fieldnames, rows


def valid_date(s):
    if not DATE_RE.match(s or ""):
        return False
    y, m, d = map(int, s.split("-"))
    if not (1 <= m <= 12 and 1 <= d <= 31):
        return False
    # real calendar check
    import datetime
    try:
        datetime.date(y, m, d)
        return True
    except ValueError:
        return False


def url_problems(url):
    """Return a list of syntactic problems with a URL (empty = looks fine)."""
    probs = []
    if not url:
        return ["blank URL"]
    if url != url.strip():
        probs.append("leading/trailing whitespace")
    if " " in url:
        probs.append("contains a space")
    p = urlparse(url)
    if p.scheme not in ("http", "https"):
        probs.append(f"unexpected scheme {p.scheme!r}")
    if not p.netloc:
        probs.append("missing host")
    if p.netloc and "." not in p.netloc and p.netloc != "localhost":
        probs.append("host has no dot")
    return probs


def main():
    out = {
        "counts": {},
        "headers": {},
        "duplicates": [],
        "referential": {"bad_req_refs": [], "orphan_requirements": [],
                        "orphan_controls_note": None},
        "blanks": [],
        "field_consistency": [],
        "url_problems": [],
        "date_problems": [],
        "doc_claim_checks": [],
        "control_ids": {},
    }

    all_maps = []
    all_reqs = {}
    union_controls = set()
    per_fw_controls = {}

    for fw, (d, req_file, map_file) in FRAMEWORKS.items():
        req_path = PKG / d / "data" / req_file
        map_path = PKG / d / "data" / map_file
        req_h, reqs = read_csv(req_path)
        map_h, maps = read_csv(map_path)
        out["headers"][f"{fw}_requirements:{req_file}"] = req_h
        out["headers"][f"{fw}_mappings:{map_file}"] = map_h

        req_ids = [r["Req_ID"] for r in reqs]
        req_id_set = set(req_ids)
        all_reqs[fw] = req_id_set

        # ---- counts ----
        strength = Counter(r["Match_Strength"] for r in maps)
        conf = Counter(r["Confidence"] for r in maps)
        out["counts"][fw] = {
            "requirements": len(reqs),
            "mappings": len(maps),
            "strength": dict(strength),
            "confidence": dict(conf),
            "status_dist": dict(Counter(r["Status"] for r in reqs)),
            "framework_values": sorted(set(r["Framework"] for r in reqs)),
            "snapshot_dates_req": dict(Counter(r["Snapshot_Date"] for r in reqs)),
            "snapshot_dates_map": dict(Counter(r["Snapshot_Date"] for r in maps)),
            "source_types": dict(Counter(r["Source_Type"] for r in maps)),
            "date_accessed_blank": sum(1 for r in maps if not (r.get("Date_Accessed") or "").strip()),
            "reviewer_filled": sum(1 for r in maps if (r.get("Reviewer") or "").strip()),
            "last_reviewed_filled": sum(1 for r in maps if (r.get("Last_Reviewed") or "").strip()),
            "last_reviewed_values": dict(Counter(r["Last_Reviewed"] for r in maps if (r.get("Last_Reviewed") or "").strip())),
            "reviewer_values": dict(Counter(r["Reviewer"] for r in maps if (r.get("Reviewer") or "").strip())),
            "distinct_controls": len(set(r["Control_ID"] for r in maps)),
            "distinct_req_ids_in_maps": len(set(r["Req_ID"] for r in maps)),
        }

        # ---- duplicates ----
        # exact duplicate mapping rows (all columns equal)
        seen = Counter(tuple(r[h] for h in map_h) for r in maps)
        for row, n in seen.items():
            if n > 1:
                out["duplicates"].append({
                    "file": str(map_path), "kind": "exact duplicate mapping row",
                    "count": n, "row": dict(zip(map_h, row))})
        # duplicate (Control_ID, Req_ID) pairs
        pair_counts = Counter((r["Control_ID"], r["Req_ID"]) for r in maps)
        for (c, q), n in sorted(pair_counts.items()):
            if n > 1:
                out["duplicates"].append({
                    "file": str(map_path), "kind": "duplicate Control_ID+Req_ID pair",
                    "count": n, "Control_ID": c, "Req_ID": q})
        # duplicate requirement IDs
        dup_reqs = [i for i, n in Counter(req_ids).items() if n > 1]
        for i in dup_reqs:
            out["duplicates"].append({
                "file": str(req_path), "kind": "duplicate Req_ID in requirements file",
                "count": Counter(req_ids)[i], "Req_ID": i})
        # duplicate (Source_URL, Req_ID) source records
        src_counts = Counter((r["Source_URL"], r["Req_ID"]) for r in maps)
        for (u, q), n in sorted(src_counts.items()):
            if n > 1:
                out["duplicates"].append({
                    "file": str(map_path), "kind": "duplicate Source_URL for same Req_ID",
                    "count": n, "Req_ID": q, "Source_URL": u})

        # ---- referential integrity: Req_ID refs ----
        for idx, r in enumerate(maps, start=2):
            if r["Req_ID"] not in req_id_set:
                out["referential"]["bad_req_refs"].append({
                    "file": str(map_path), "csv_row": idx,
                    "Control_ID": r["Control_ID"], "Req_ID": r["Req_ID"]})
        mapped_reqs = set(r["Req_ID"] for r in maps)
        for q in sorted(req_id_set - mapped_reqs):
            out["referential"]["orphan_requirements"].append(
                {"framework": fw, "Req_ID": q, "file": str(req_path)})

        # ---- blanks in mandatory fields ----
        for idx, r in enumerate(reqs, start=2):
            for h in req_h:
                if h in REQ_BLANK_OK:
                    continue
                if not (r.get(h) or "").strip():
                    out["blanks"].append({"file": str(req_path), "csv_row": idx,
                                          "Req_ID": r.get("Req_ID", ""), "column": h})
        for idx, r in enumerate(maps, start=2):
            for h in map_h:
                if h in MAP_BLANK_OK:
                    continue
                if not (r.get(h) or "").strip():
                    out["blanks"].append({"file": str(map_path), "csv_row": idx,
                                          "Req_ID": r.get("Req_ID", ""),
                                          "Control_ID": r.get("Control_ID", ""),
                                          "column": h})

        # ---- field consistency / vocab ----
        for idx, r in enumerate(maps, start=2):
            if r["Match_Strength"] not in ("Partial", "None", "Full"):
                out["field_consistency"].append(
                    {"file": str(map_path), "csv_row": idx, "field": "Match_Strength",
                     "value": r["Match_Strength"], "Req_ID": r["Req_ID"],
                     "Control_ID": r["Control_ID"]})
            if r["Confidence"] not in ("High", "Medium", "Low"):
                out["field_consistency"].append(
                    {"file": str(map_path), "csv_row": idx, "field": "Confidence",
                     "value": r["Confidence"], "Req_ID": r["Req_ID"],
                     "Control_ID": r["Control_ID"]})
            if r["Source_Type"] not in ALLOWED_SOURCE_TYPES:
                out["field_consistency"].append(
                    {"file": str(map_path), "csv_row": idx, "field": "Source_Type",
                     "value": r["Source_Type"], "Req_ID": r["Req_ID"],
                     "Control_ID": r["Control_ID"]})
            # whitespace / case anomalies in label fields
            for fld in ("Match_Strength", "Confidence", "Source_Type"):
                v = r[fld]
                if v != v.strip():
                    out["field_consistency"].append(
                        {"file": str(map_path), "csv_row": idx, "field": fld,
                         "value": repr(v), "issue": "leading/trailing whitespace"})
        for idx, r in enumerate(reqs, start=2):
            for fld in ("Framework", "Status"):
                v = r[fld]
                if v != v.strip():
                    out["field_consistency"].append(
                        {"file": str(req_path), "csv_row": idx, "field": fld,
                         "value": repr(v), "issue": "leading/trailing whitespace"})
            if not valid_date(r.get("Effective_Date", "")):
                out["date_problems"].append(
                    {"file": str(req_path), "csv_row": idx, "Req_ID": r["Req_ID"],
                     "field": "Effective_Date", "value": r.get("Effective_Date")})
            if not valid_date(r.get("Snapshot_Date", "")):
                out["date_problems"].append(
                    {"file": str(req_path), "csv_row": idx, "Req_ID": r["Req_ID"],
                     "field": "Snapshot_Date", "value": r.get("Snapshot_Date")})

        # ---- URLs ----
        seen_urls = set()
        for idx, r in enumerate(maps, start=2):
            u = r.get("Source_URL", "")
            probs = url_problems(u)
            if probs:
                out["url_problems"].append(
                    {"file": str(map_path), "csv_row": idx, "Req_ID": r["Req_ID"],
                     "Control_ID": r["Control_ID"], "url": u, "problems": probs})
            seen_urls.add(u)
        out["counts"][fw]["distinct_source_urls"] = len(seen_urls)

        # ---- dates in mappings ----
        for idx, r in enumerate(maps, start=2):
            for fld in ("Date_Accessed", "Snapshot_Date", "Last_Reviewed"):
                v = (r.get(fld) or "").strip()
                if v and not valid_date(v):
                    out["date_problems"].append(
                        {"file": str(map_path), "csv_row": idx, "Req_ID": r["Req_ID"],
                         "Control_ID": r["Control_ID"], "field": fld, "value": v})
            da, snap, lr = (r.get("Date_Accessed") or "").strip(), \
                           (r.get("Snapshot_Date") or "").strip(), \
                           (r.get("Last_Reviewed") or "").strip()
            if da and snap and da > snap:
                out["date_problems"].append(
                    {"file": str(map_path), "csv_row": idx, "Req_ID": r["Req_ID"],
                     "Control_ID": r["Control_ID"],
                     "issue": "Date_Accessed after Snapshot_Date",
                     "Date_Accessed": da, "Snapshot_Date": snap})
            if lr and snap and lr < snap:
                out["date_problems"].append(
                    {"file": str(map_path), "csv_row": idx, "Req_ID": r["Req_ID"],
                     "Control_ID": r["Control_ID"],
                     "issue": "Last_Reviewed before Snapshot_Date",
                     "Last_Reviewed": lr, "Snapshot_Date": snap})

        controls = set(r["Control_ID"] for r in maps)
        per_fw_controls[fw] = controls
        union_controls |= controls
        all_maps.extend(maps)

    # ---- overall totals ----
    tot_strength = Counter(r["Match_Strength"] for r in all_maps)
    tot_conf = Counter(r["Confidence"] for r in all_maps)
    out["counts"]["TOTAL"] = {
        "requirements": sum(out["counts"][f]["requirements"] for f in FRAMEWORKS),
        "mappings": sum(out["counts"][f]["mappings"] for f in FRAMEWORKS),
        "strength": dict(tot_strength),
        "confidence": dict(tot_conf),
    }

    # ---- ISO split ----
    annex = sorted(c for c in union_controls if c.startswith("A."))
    clause = sorted(c for c in union_controls if not c.startswith("A."))
    out["control_ids"] = {
        "union_count": len(union_controls),
        "annex_count": len(annex),
        "clause_count": len(clause),
        "annex": annex,
        "clause": clause,
        "per_framework": {f: sorted(s) for f, s in per_fw_controls.items()},
        "in_ca_only": sorted(per_fw_controls["CA"] -
                             (per_fw_controls["EU"] | per_fw_controls["NIST"] | per_fw_controls["CO"])),
    }
    # controls used by only one framework etc. (for orphan analysis)
    out["control_ids"]["used_by_all_four"] = sorted(
        per_fw_controls["CA"] & per_fw_controls["EU"] &
        per_fw_controls["NIST"] & per_fw_controls["CO"])

    # ---- expected vs actual ----
    exp_check = []
    for fw in list(FRAMEWORKS) + ["TOTAL"]:
        exp = EXPECTED[fw]
        act = out["counts"][fw]
        for key, exp_val in (("requirements", exp["reqs"]), ("mappings", exp["maps"])):
            exp_check.append({"framework": fw, "metric": key,
                              "expected": exp_val, "actual": act[key],
                              "match": exp_val == act[key]})
        for label in ("Partial", "None", "Full"):
            exp_check.append({"framework": fw, "metric": f"strength:{label}",
                              "expected": exp["strength"][label],
                              "actual": act["strength"].get(label, 0),
                              "match": exp["strength"][label] == act["strength"].get(label, 0)})
        for label in ("High", "Medium", "Low"):
            exp_check.append({"framework": fw, "metric": f"confidence:{label}",
                              "expected": exp["confidence"][label],
                              "actual": act["confidence"].get(label, 0),
                              "match": exp["confidence"][label] == act["confidence"].get(label, 0)})
    out["expected_vs_actual"] = exp_check

    # ---- doc-claim checks (dictionary stated counts) ----
    # Each entry carries the dictionary's stated value ("expected*") next to the
    # recomputed value ("actual*"); "match" is computed here and asserted via
    # the exit code below. NOTE: the EXPECTED counts above are a regression
    # anchor taken from the audit brief, not an independent verification of
    # the data itself — a systematic error present in both data and brief
    # would still pass.
    doc_claims = [
        {"doc": "ca data-dictionary: Status In effect 20 / Phased 19 / Amended 1",
         "actual": out["counts"]["CA"]["status_dist"],
         "expected": {"In effect": 20, "Phased": 19, "Amended": 1}},
        {"doc": "eu data-dictionary: Status In effect 3 / Phased 15",
         "actual": out["counts"]["EU"]["status_dist"],
         "expected": {"In effect": 3, "Phased": 15}},
        {"doc": "nist data-dictionary: Status Current — voluntary guidance 37",
         "actual": out["counts"]["NIST"]["status_dist"],
         "expected": {"Current — voluntary guidance": 37}},
        {"doc": "co data-dictionary: Status Not yet in effect 6",
         "actual": out["counts"]["CO"]["status_dist"],
         "expected": {"Not yet in effect": 6}},
        {"doc": "ca data-dictionary: Snapshot_Date 2026-11-24 on every row, both files",
         "actual_req": out["counts"]["CA"]["snapshot_dates_req"],
         "actual_map": out["counts"]["CA"]["snapshot_dates_map"],
         "expected_req": {"2026-11-24": 40},
         "expected_map": {"2026-11-24": 123}},
        {"doc": "co data-dictionary: Snapshot_Date 2026-12-01 on every row, both files",
         "actual_req": out["counts"]["CO"]["snapshot_dates_req"],
         "actual_map": out["counts"]["CO"]["snapshot_dates_map"],
         "expected_req": {"2026-12-01": 6},
         "expected_map": {"2026-12-01": 47}},
        {"doc": "eu data-dictionary: Snapshot_Date 2026-12-01 on 67 mapping rows, 2026-12-04 on the 23 Pass 6 rows; 2026-12-01 on every requirements row",
         "actual_req": out["counts"]["EU"]["snapshot_dates_req"],
         "actual_map": out["counts"]["EU"]["snapshot_dates_map"],
         "expected_req": {"2026-12-01": 18},
         "expected_map": {"2026-12-01": 67, "2026-12-04": 23}},
        {"doc": "nist data-dictionary: Snapshot_Date 2026-12-01 on every row, both files",
         "actual_req": out["counts"]["NIST"]["snapshot_dates_req"],
         "actual_map": out["counts"]["NIST"]["snapshot_dates_map"],
         "expected_req": {"2026-12-01": 37},
         "expected_map": {"2026-12-01": 127}},
        {"doc": "dictionaries: Date_Accessed filled on all mapping rows (CA 123, CO 47, EU 70, NIST 127), blank 0",
         "actual_blank": {f: out["counts"][f]["date_accessed_blank"] for f in FRAMEWORKS},
         "expected_blank": {f: 0 for f in FRAMEWORKS}},
        {"doc": "dictionaries: Source_Type 'Official text read' on all rows except CA (CA 121 Official / 2 Secondary (law firm); CO 47, EU 90, NIST 127 all Official)",
         "actual": {f: out["counts"][f]["source_types"] for f in FRAMEWORKS},
         "expected": {"CA": {"Official text read": 121, "Secondary (law firm)": 2},
                      "CO": {"Official text read": 47},
                      "EU": {"Official text read": 90},
                      "NIST": {"Official text read": 127}}},
    ]
    for _c in doc_claims:
        _pairs = [(_c[k], _c["expected" + k[len("actual"):]])
                  for k in list(_c) if k.startswith("actual")]
        _c["match"] = all(a == e for a, e in _pairs)
    out["doc_claim_checks"] = doc_claims

    # ---- failure conditions (exit code) ----
    # "duplicate Source_URL for same Req_ID" groups are structural (one source
    # per requirement shared across its mappings) and the 6 orphan requirements
    # are intentionally unmapped by design — neither is a failure.
    dup_kinds = Counter(d["kind"] for d in out["duplicates"])
    real_dupes = [d for d in out["duplicates"]
                  if d["kind"] != "duplicate Source_URL for same Req_ID"]
    doc_mismatches = [c for c in out["doc_claim_checks"] if not c["match"]]
    failures = []
    if any(not e["match"] for e in exp_check):
        failures.append("expected count mismatch")
    if doc_mismatches:
        failures.append("doc-claim mismatch: " + "; ".join(c["doc"] for c in doc_mismatches))
    if real_dupes:
        failures.append(f"real duplicates: {len(real_dupes)}")
    if out["referential"]["bad_req_refs"]:
        failures.append(f"bad Req_ID refs: {len(out['referential']['bad_req_refs'])}")
    if out["blanks"]:
        failures.append(f"blank mandatory fields: {len(out['blanks'])}")
    if out["field_consistency"]:
        failures.append(f"field-consistency problems: {len(out['field_consistency'])}")
    if out["url_problems"]:
        failures.append(f"URL problems: {len(out['url_problems'])}")
    if out["date_problems"]:
        failures.append(f"date problems: {len(out['date_problems'])}")

    out_path = Path(__file__).parent / "audit_main.json"
    out_path.write_text(json.dumps(out, indent=2))
    print(f"wrote {out_path}")
    print(json.dumps({
        "counts": out["counts"],
        "expected_mismatches": [e for e in exp_check if not e["match"]],
        "doc_claim_mismatches": [c["doc"] for c in doc_mismatches],
        "n_duplicates": len(out["duplicates"]),
        "n_duplicates_by_kind": dict(dup_kinds),
        "n_duplicates_real": len(real_dupes),
        "n_source_url_groups": dup_kinds.get("duplicate Source_URL for same Req_ID", 0),
        "n_bad_req_refs": len(out["referential"]["bad_req_refs"]),
        "n_orphan_reqs": len(out["referential"]["orphan_requirements"]),
        "n_blanks": len(out["blanks"]),
        "n_field_consistency": len(out["field_consistency"]),
        "n_url_problems": len(out["url_problems"]),
        "n_date_problems": len(out["date_problems"]),
        "iso_split": {"union": len(union_controls), "annex": len(annex), "clause": len(clause)},
        "failures": failures,
    }, indent=2))
    if failures:
        print("FAILURES: " + "; ".join(failures))
        return 1
    print("AUDIT_MAIN: all checks pass")
    return 0


if __name__ == "__main__":
    sys.exit(main())
