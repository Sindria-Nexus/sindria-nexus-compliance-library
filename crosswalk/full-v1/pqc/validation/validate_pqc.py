#!/usr/bin/env python3
"""Validate the Pass 7.1 PQC module (Workstream A).

Run from the package root::

    python3 pqc/validation/validate_pqc.py

Stdlib only, no network, deterministic. Validates:

* every pqc CSV parses, and known CSVs carry their expected headers
  (``watchlist.csv`` is strict; crosswalk CSVs are checked for the
  mapping columns the task requires when those columns exist);
* every pqc JSON file parses, and known JSONs match their schema
  (fragment nodes/edges, benchmark datasets, combined graph);
* crosswalk mapping ids are unique (when a crosswalk is present);
* PQC category ids referenced in the crosswalk exist in the control
  taxonomy (when both are present);
* algorithm ids referenced anywhere exist in the algorithm inventory
  (the inventory is the source of truth; the fragment uses the same
  ALG-* scheme, aligned in the Pass 7.1 assembly);
* every mapping has a non-empty source URL and rationale (when a
  crosswalk is present);
* no pqc file references a missing file (relative links in .md files;
  ``*file`` / ``*path`` values and provenance references in .json).

Sibling workstreams (R, I, M, X) land their files in parallel with
this one. Where a sibling input does not exist yet, the validator
prints NOTE (pending sibling workstream) and skips that check —
it does not fail the build for another workstream's absence, and it
does not invent the missing input. A check that CAN run and fails
exits non-zero. Exit code 0 means every runnable check passed.
"""

import csv
import json
import re
import sys
from pathlib import Path

PKG_ROOT = Path(__file__).resolve().parent.parent.parent
PQC_DIR = PKG_ROOT / "pqc"

MAX_JSON_BYTES = 50 * 1024 * 1024
MAX_CSV_BYTES = 10 * 1024 * 1024

CHECKS = []


def check(name, ok, detail=""):
    CHECKS.append((name, bool(ok), detail))
    print(("PASS " if ok else "FAIL ") + name
          + (f" — {detail}" if detail else ""))


def note(text):
    print("NOTE " + text)


_URL_RE = re.compile(r"^https?://[^/\s]+(?:/\S*)?$")


def is_valid_url(text):
    return bool(text) and bool(_URL_RE.match(str(text).strip()))


# ------------------------------------------------------------------- CSVs
KNOWN_CSV_HEADERS = {
    "monitoring/watchlist.csv": [
        "source_id", "source_name", "source_url", "check_cadence",
        "last_checked", "change_trigger", "review_workflow", "owner_role",
    ],
}


def _read_csv(path):
    if path.stat().st_size > MAX_CSV_BYTES:
        raise ValueError(f"{path}: exceeds the CSV size cap")
    with open(path, newline="", encoding="utf-8") as fh:
        reader = csv.DictReader(fh)
        rows = list(reader)
        return reader.fieldnames, rows


def validate_csvs():
    """Every pqc CSV parses; known headers exact; watchlist strict."""
    csv_files = sorted(PQC_DIR.rglob("*.csv"))
    check("pqc CSVs present", bool(csv_files),
          f"{len(csv_files)} CSV file(s) under pqc/")
    for path in csv_files:
        rel = str(path.relative_to(PKG_ROOT))
        try:
            headers, rows = _read_csv(path)
        except Exception as exc:  # noqa: BLE001 - reported, not hidden
            check(f"csv {rel}: parses", False, str(exc))
            continue
        check(f"csv {rel}: parses", True, f"{len(rows)} row(s)")
        check(f"csv {rel}: non-empty header", bool(headers))
        expected = KNOWN_CSV_HEADERS.get(rel)
        if expected is not None:
            check(f"csv {rel}: expected headers",
                  headers == expected, f"got {headers}")
        if rel == "pqc/monitoring/watchlist.csv":
            _validate_watchlist(rows)
        # Any CSV with a restkey (ragged rows) fails DictReader
        # silently into None keys; catch it explicitly.
        ragged = [i + 2 for i, r in enumerate(rows) if None in r]
        check(f"csv {rel}: no ragged rows", not ragged,
              f"rows {ragged[:5]}" if ragged else "")


def _validate_watchlist(rows):
    ids = [r.get("source_id", "") for r in rows]
    check("watchlist: source_id unique", len(set(ids)) == len(ids),
          f"{len(ids)} rows")
    bad_url = [r["source_id"] for r in rows
               if r.get("source_url") not in (None, "")
               and r["source_url"] != "PENDING"
               and not is_valid_url(r["source_url"])]
    check("watchlist: source_url is a valid URL or PENDING", not bad_url,
          "; ".join(bad_url))
    empty = [r["source_id"] for r in rows
             if not all((r.get(c) or "").strip() for c in
                        ("source_id", "source_name", "check_cadence",
                         "change_trigger", "review_workflow", "owner_role"))]
    check("watchlist: required fields non-empty", not empty,
          "; ".join(empty))
    pending = [r["source_id"] for r in rows
               if r.get("source_url") == "PENDING"]
    note(f"watchlist: {len(pending)} row(s) unseeded (PENDING URL): "
         f"{', '.join(pending)} — seed per MONITORING_FRAMEWORK.md §4")


# ------------------------------------------------------------------ JSONs
FRAGMENT_NODE_ATTRS = {
    "pqc_algorithm": ("function", "status", "quantum_resistant"),
    "pqc_standard": ("title", "publisher", "status", "status_date"),
    "pqc_category": ("description",),
}
FRAGMENT_EDGE_KEYS = ("id", "source", "target", "type", "provenance",
                      "evidence")


def _load_json(path):
    if path.stat().st_size > MAX_JSON_BYTES:
        raise ValueError(f"{path}: exceeds the JSON size cap")
    return json.loads(path.read_text(encoding="utf-8"))


def validate_jsons():
    """Every pqc JSON parses; known files match their schema."""
    json_files = sorted(PQC_DIR.rglob("*.json"))
    check("pqc JSONs present", bool(json_files),
          f"{len(json_files)} JSON file(s) under pqc/")
    parsed = {}
    for path in json_files:
        rel = str(path.relative_to(PKG_ROOT))
        try:
            parsed[rel] = _load_json(path)
        except Exception as exc:  # noqa: BLE001 - reported, not hidden
            check(f"json {rel}: parses", False, str(exc))
            continue
        check(f"json {rel}: parses", True)
    _validate_fragment(parsed)
    _validate_benchmark_datasets(parsed)
    _validate_combined_graph(parsed)
    return parsed


def _validate_fragment(parsed):
    nodes_doc = parsed.get("pqc/graph/pqc_nodes.json")
    edges_doc = parsed.get("pqc/graph/pqc_edges.json")
    if nodes_doc is None or edges_doc is None:
        check("fragment: nodes + edges files present", False)
        return
    nodes = nodes_doc.get("nodes", [])
    edges = edges_doc.get("edges", [])
    node_ids = [n.get("id") for n in nodes]
    check("fragment: node ids unique",
          len(set(node_ids)) == len(node_ids), f"{len(nodes)} nodes")
    bad_nodes = []
    for n in nodes:
        missing = [k for k in ("id", "type", "label", "provenance")
                   if k not in n]
        missing += [k for k in FRAGMENT_NODE_ATTRS.get(n.get("type"), ())
                    if k not in n]
        prov = n.get("provenance") or {}
        if not isinstance(prov, dict) or "source_file" not in prov \
                or "ref" not in prov:
            missing.append("provenance{source_file,ref}")
        if missing:
            bad_nodes.append(f"{n.get('id')}: missing {missing}")
    check("fragment: nodes carry required attributes", not bad_nodes,
          "; ".join(bad_nodes[:5]))
    edge_ids = [e.get("id") for e in edges]
    check("fragment: edge ids unique",
          len(set(edge_ids)) == len(edge_ids), f"{len(edges)} edges")
    node_id_set = set(node_ids)
    bad_edges = []
    for e in edges:
        missing = [k for k in FRAGMENT_EDGE_KEYS if k not in e]
        if e.get("source") not in node_id_set \
                or e.get("target") not in node_id_set:
            missing.append("endpoint-not-in-fragment")
        if missing:
            bad_edges.append(f"{e.get('id')}: {missing}")
    check("fragment: edges well-formed, endpoints exist", not bad_edges,
          "; ".join(bad_edges[:5]))
    # Counts are reported, not pinned, here: the pinned 24/45 lives in
    # tests/test_pqc_schemas.py and scripts/verify_pass4.py, so a
    # future fragment extension changes one place, not three.
    check("fragment: nodes and edges present",
          bool(nodes) and bool(edges),
          f"nodes={len(nodes)} edges={len(edges)}")


def _validate_benchmark_datasets(parsed):
    datasets = {k: v for k, v in parsed.items()
                if k.startswith("pqc/benchmarks/datasets/")}
    if not datasets:
        check("benchmark datasets present", False)
        return
    check("benchmark datasets present", True, f"{len(datasets)} file(s)")
    for rel, doc in sorted(datasets.items()):
        bad = []
        if doc.get("synthetic") is not True:
            bad.append("synthetic flag is not true")
        if not isinstance(doc.get("ground_truth"), dict) \
                or not doc["ground_truth"]:
            bad.append("ground_truth missing or empty")
        if "derivation" not in doc.get("ground_truth", {}):
            bad.append("ground_truth.derivation missing")
        if "limits" not in doc.get("ground_truth", {}):
            bad.append("ground_truth.limits missing")
        check(f"benchmark {rel}: synthetic + ground truth", not bad,
              "; ".join(bad))


def _validate_combined_graph(parsed):
    combined = parsed.get("pqc/graph/combined_graph.json")
    if combined is None:
        note("combined graph not present — run "
             "pqc/graph/merge_pqc_graph.py to build it")
        return
    base_path = PKG_ROOT / "graph" / "graph.json"
    base = _load_json(base_path)
    base_nodes = {n["id"]: n for n in base.get("nodes", [])}
    base_edges = {e["id"]: e for e in base.get("edges", [])}
    comb_nodes = {n["id"]: n for n in combined.get("nodes", [])}
    comb_edges = {e["id"]: e for e in combined.get("edges", [])}
    check("combined graph: base nodes preserved byte-identical",
          all(comb_nodes.get(k) == v for k, v in base_nodes.items()),
          f"{len(base_nodes)} base nodes")
    check("combined graph: base edges preserved byte-identical",
          all(comb_edges.get(k) == v for k, v in base_edges.items()),
          f"{len(base_edges)} base edges")
    check("combined graph: counts = base + fragment",
          len(comb_nodes) == len(base_nodes) + 24
          and len(comb_edges) == len(base_edges) + 45,
          f"nodes={len(comb_nodes)} edges={len(comb_edges)}")


# ------------------------------------------------------- crosswalk (if any)
def _crosswalk_csvs():
    xdir = PQC_DIR / "crosswalk"
    if not xdir.is_dir():
        return []
    return sorted(xdir.rglob("*.csv"))


def _pick_column(headers, candidates):
    """First header whose lower-cased name is in ``candidates``."""
    lowered = {h.lower(): h for h in (headers or [])}
    for cand in candidates:
        if cand in lowered:
            return lowered[cand]
    return None


def validate_crosswalk():
    """Mapping ids unique; source URL + rationale non-empty; category
    ids exist in the taxonomy. Skipped (NOTE) while Workstream X's
    crosswalk does not exist yet."""
    files = _crosswalk_csvs()
    if not files:
        note("pqc/crosswalk/ absent — mapping checks skipped "
             "(pending Workstream X)")
        return
    for path in files:
        rel = str(path.relative_to(PKG_ROOT))
        try:
            headers, rows = _read_csv(path)
        except Exception as exc:  # noqa: BLE001 - reported, not hidden
            check(f"crosswalk {rel}: parses", False, str(exc))
            continue
        id_col = _pick_column(headers, ("mapping_id", "id"))
        if id_col:
            ids = [r.get(id_col, "") for r in rows]
            check(f"crosswalk {rel}: mapping ids unique",
                  len(set(ids)) == len(ids) and all(ids),
                  f"{len(ids)} rows")
        else:
            note(f"crosswalk {rel}: no mapping_id/id column — "
                 "uniqueness check skipped")
        url_col = _pick_column(headers, ("source_url",))
        rat_col = _pick_column(headers, ("mapping_rationale", "rationale"))
        if url_col and rat_col:
            bad = [r.get(id_col, "?") for r in rows
                   if not (r.get(url_col) or "").strip()
                   or not (r.get(rat_col) or "").strip()]
            check(f"crosswalk {rel}: source URL + rationale non-empty",
                  not bad, f"rows: {bad[:5]}")
        else:
            note(f"crosswalk {rel}: no source_url/mapping_rationale "
                 "columns — non-empty check skipped")
        cat_col = _pick_column(headers, ("pqc_category", "category_id",
                                         "category"))
        if cat_col:
            _check_categories(rel, rows, cat_col)
        else:
            note(f"crosswalk {rel}: no category column — taxonomy "
                 "check skipped")


def _check_categories(rel, rows, cat_col):
    taxonomy_ids = _taxonomy_category_ids()
    if taxonomy_ids is None:
        note(f"crosswalk {rel}: control taxonomy absent — category "
             "check skipped (pending Workstream I)")
        return
    refs = sorted({r.get(cat_col, "") for r in rows if r.get(cat_col)})
    missing = [c for c in refs if c not in taxonomy_ids]
    check(f"crosswalk {rel}: category ids exist in the taxonomy",
          not missing, f"missing: {missing}")


def _taxonomy_category_ids():
    tdir = PQC_DIR / "control_taxonomy"
    if not tdir.is_dir():
        return None
    ids = set()
    for path in sorted(tdir.rglob("*.json")):
        try:
            doc = _load_json(path)
        except Exception:  # noqa: BLE001 - unparsable taxonomy file
            continue
        ids |= _collect_ids(doc, ("category_id", "id"))
    for path in sorted(tdir.rglob("*.csv")):
        try:
            headers, rows = _read_csv(path)
        except Exception:  # noqa: BLE001 - unparsable taxonomy file
            continue
        col = _pick_column(headers, ("taxonomy_id", "category_id", "id"))
        if col:
            ids |= {r[col] for r in rows if r.get(col)}
    return ids


def _collect_ids(doc, keys):
    out = set()
    if isinstance(doc, dict):
        for key, value in doc.items():
            if key in keys and isinstance(value, str):
                out.add(value)
            else:
                out |= _collect_ids(value, keys)
    elif isinstance(doc, list):
        for item in doc:
            out |= _collect_ids(item, keys)
    return out


# ------------------------------------------------- algorithm references
def _inventory_algorithm_ids():
    idir = PQC_DIR / "algorithm_inventory"
    if not idir.is_dir():
        return None
    ids = set()
    for path in sorted(idir.rglob("*.json")):
        try:
            doc = _load_json(path)
        except Exception:  # noqa: BLE001 - unparsable inventory file
            continue
        ids |= _collect_ids(doc, ("algorithm_id", "id"))
    for path in sorted(idir.rglob("*.csv")):
        try:
            headers, rows = _read_csv(path)
        except Exception:  # noqa: BLE001 - unparsable inventory file
            continue
        col = next((c for c in (headers or [])
                    if c.lower() in ("algorithm_id", "id")), None)
        if col:
            ids |= {r[col] for r in rows if r.get(col)}
    return ids


def validate_algorithm_references(parsed):
    """Every algorithm id referenced anywhere exists in the algorithm
    inventory — the inventory is the source of truth, and the fragment
    uses the same ALG-* scheme (aligned in the Pass 7.1 assembly)."""
    known = set()
    nodes_doc = parsed.get("pqc/graph/pqc_nodes.json")
    if nodes_doc:
        known |= {n["id"] for n in nodes_doc.get("nodes", [])
                  if n.get("type") == "pqc_algorithm"}
    inventory = _inventory_algorithm_ids()
    if inventory is None:
        note("pqc/algorithm_inventory/ absent — algorithm references "
             "checked against the fragment only (pending Workstream I)")
    else:
        known |= inventory
    refs = {}
    edges_doc = parsed.get("pqc/graph/pqc_edges.json")
    if edges_doc:
        for e in edges_doc.get("edges", []):
            for end in ("source", "target"):
                if str(e.get(end, "")).startswith(("ALG-", "pqc-alg-")):
                    refs.setdefault(e[end], []).append(
                        f"fragment edge {e['id']}")
    for rel, doc in parsed.items():
        if rel.startswith("pqc/benchmarks/datasets/"):
            for asset in doc.get("assets", []) or []:
                for use in asset.get("crypto", []) or []:
                    alg = use.get("algorithm_id")
                    if alg:
                        refs.setdefault(alg, []).append(
                            f"{rel} asset {asset.get('asset_id')}")
    for path in _crosswalk_csvs():
        try:
            headers, rows = _read_csv(path)
        except Exception:  # noqa: BLE001 - reported elsewhere
            continue
        col = next((c for c in (headers or [])
                    if c.lower() == "algorithm_id"), None)
        if col:
            for r in rows:
                if r.get(col):
                    refs.setdefault(r[col], []).append(str(path))
    missing = sorted(a for a in refs if a not in known)
    check("algorithm ids referenced anywhere exist in the inventory",
          not missing,
          f"{len(refs)} referenced, {len(known)} known; "
          f"missing: {missing}" if missing else
          f"{len(refs)} referenced, {len(known)} known")
    # Direct id check (Pass 7.1 assembly): the fragment and the
    # inventory now share the ALG-* scheme, so id equality CAN prove
    # the fragment's algorithms are inventoried. Every fragment
    # algorithm id must exist in the inventory.
    if inventory is None:
        note("algorithm inventory absent — fragment/inventory id "
             "cross-check skipped (pending Workstream I)")
        return
    frag_alg_ids = set()
    if nodes_doc:
        frag_alg_ids = {n["id"] for n in nodes_doc.get("nodes", [])
                        if n.get("type") == "pqc_algorithm"}
    missing_ids = sorted(frag_alg_ids - inventory)
    check("fragment algorithm ids exist in the inventory",
          not missing_ids,
          f"{len(frag_alg_ids)} fragment algorithms, "
          f"{len(inventory)} inventory rows; missing: {missing_ids}"
          if missing_ids else
          f"{len(frag_alg_ids)} fragment algorithms, all inventoried")
    # Name-based cross-check (retained as a belt-and-braces check):
    # every fragment algorithm label must appear in some inventory
    # row's algorithm_name.
    inv_names = []
    idir = PQC_DIR / "algorithm_inventory"
    for path in sorted(idir.rglob("*.csv")):
        try:
            headers, rows = _read_csv(path)
        except Exception:  # noqa: BLE001 - unparsable inventory file
            continue
        col = _pick_column(headers, ("algorithm_name", "full_name", "name"))
        if col:
            inv_names += [r[col] for r in rows if r.get(col)]
    if not inv_names:
        note("algorithm inventory has no algorithm_name column — "
             "name cross-check skipped")
        return
    joined = " | ".join(n.lower() for n in inv_names)
    missing_names = []
    if nodes_doc:
        for n in nodes_doc.get("nodes", []):
            if n.get("type") != "pqc_algorithm":
                continue
            label = (n.get("label") or "").lower()
            # Normalise "Diffie-Hellman (finite-field)" to its head
            # term; the inventory names the same algorithm.
            head = label.split("(")[0].strip()
            if head and head not in joined and label not in joined:
                missing_names.append(n.get("label"))
    check("fragment algorithms appear in the inventory by name",
          not missing_names, f"missing: {missing_names}")


# ------------------------------------------------- sibling inputs (R/I/M/X)
def validate_sibling_inputs(parsed):
    """Structural checks on the sibling workstreams' landed files:
    the Workstream R source catalogue, the Workstream X evidence
    catalogue, the Workstream I asset schema, and the Workstream M
    maturity criteria. Missing files are NOTEs (pending sibling),
    never failures; present-but-malformed files fail."""
    # --- source catalogue (Workstream R)
    cat_path = PQC_DIR / "standards" / "source_catalogue.csv"
    if not cat_path.exists():
        note("pqc/standards/source_catalogue.csv absent — catalogue "
             "checks skipped (pending Workstream R)")
    else:
        try:
            headers, rows = _read_csv(cat_path)
        except Exception as exc:  # noqa: BLE001 - reported, not hidden
            check("source catalogue: parses", False, str(exc))
            rows = []
        if rows:
            id_col = _pick_column(headers, ("source_id", "id"))
            ids = [r.get(id_col, "") for r in rows] if id_col else []
            check("source catalogue: source ids unique",
                  len(set(ids)) == len(ids) and all(ids),
                  f"{len(ids)} rows")
            empty_status = [r.get(id_col, "?") for r in rows
                            if not (r.get("status") or "").strip()]
            check("source catalogue: status non-empty", not empty_status,
                  f"rows: {empty_status[:5]}")
            no_url = [r.get(id_col, "?") for r in rows
                      if not (r.get("source_url") or "").strip()]
            note(f"source catalogue: {len(no_url)} row(s) without a "
                 f"source URL (data gap for Workstream R): "
                 f"{', '.join(no_url[:8])}")
            no_date = sum(1 for r in rows
                          if not (r.get("publication_date") or "").strip())
            if no_date:
                note(f"source catalogue: {no_date} row(s) without a "
                     "publication_date")
    # --- evidence catalogue (Workstream X): pqc_categories in taxonomy
    ev_path = PQC_DIR / "evidence_catalogue" / "evidence_catalogue.csv"
    taxonomy_ids = _taxonomy_category_ids()
    if not ev_path.exists():
        note("pqc/evidence_catalogue/evidence_catalogue.csv absent — "
             "evidence-category check skipped (pending Workstream X)")
    elif taxonomy_ids is None:
        note("control taxonomy absent — evidence-category check skipped "
             "(pending Workstream I)")
    else:
        try:
            headers, rows = _read_csv(ev_path)
            cat_col = _pick_column(headers, ("pqc_categories", "category",
                                             "category_id"))
            refs = set()
            for r in rows:
                raw = (r.get(cat_col) or "") if cat_col else ""
                refs |= {c.strip() for c in raw.replace(";", ",").split(",")
                         if c.strip()}
            missing = sorted(c for c in refs if c not in taxonomy_ids)
            check("evidence catalogue: pqc_categories exist in taxonomy",
                  not missing, f"missing: {missing}")
        except Exception as exc:  # noqa: BLE001 - reported, not hidden
            check("evidence catalogue: parses", False, str(exc))
    # --- asset schema (Workstream I): JSON Schema shape
    schema_path = PQC_DIR / "asset_schema" / "asset_inventory_schema.json"
    if not schema_path.exists():
        note("asset schema JSON absent — schema check skipped "
             "(pending Workstream I)")
    else:
        try:
            doc = _load_json(schema_path)
            check("asset schema: JSON Schema shape",
                  isinstance(doc.get("properties"), dict)
                  and isinstance(doc.get("required"), list)
                  and bool(doc["required"]),
                  f"{len(doc.get('properties', {}))} properties, "
                  f"{len(doc.get('required', []))} required")
        except Exception as exc:  # noqa: BLE001 - reported, not hidden
            check("asset schema: parses", False, str(exc))
    # --- maturity criteria (Workstream M): levels present
    mat_path = PQC_DIR / "migration_maturity" / "maturity_criteria.json"
    if not mat_path.exists():
        note("maturity criteria JSON absent — criteria check skipped "
             "(pending Workstream M)")
    else:
        try:
            doc = _load_json(mat_path)
            levels = doc.get("levels")
            check("maturity criteria: levels present",
                  isinstance(levels, (list, dict)) and bool(levels),
                  f"levels: {list(levels)[:6] if isinstance(levels, dict) else len(levels) if isinstance(levels, list) else levels}")
        except Exception as exc:  # noqa: BLE001 - reported, not hidden
            check("maturity criteria: parses", False, str(exc))


# ------------------------------------------------- missing-file references
_MD_LINK_RE = re.compile(r"\]\(([^)]+)\)")


def validate_references():
    """No pqc file references a missing file: relative links in .md
    files, and *file/*path values + provenance in .json files."""
    broken = []
    for path in sorted(PQC_DIR.rglob("*.md")):
        rel = str(path.relative_to(PKG_ROOT))
        text = path.read_text(encoding="utf-8")
        for href in _MD_LINK_RE.findall(text):
            if href.startswith(("http://", "https://", "mailto:", "#")):
                continue
            target, _, _anchor = href.partition("#")
            if not target:
                continue
            if not (path.parent / target).exists():
                broken.append(f"{rel}: {href}")
    for path in sorted(PQC_DIR.rglob("*.json")):
        rel = str(path.relative_to(PKG_ROOT))
        try:
            doc = _load_json(path)
        except Exception:  # noqa: BLE001 - reported elsewhere
            continue
        for ref in _file_refs(doc):
            if ref.startswith(("http://", "https://")):
                continue
            candidate = PKG_ROOT / ref
            if not candidate.exists() and not (PQC_DIR / ref).exists():
                broken.append(f"{rel}: {ref}")
    check("no pqc file references a missing file", not broken,
          "; ".join(broken[:10]))


def _file_refs(doc):
    """String values under keys mentioning file/path, plus provenance
    source_file values — candidate relative file references."""
    out = []
    if isinstance(doc, dict):
        for key, value in doc.items():
            if isinstance(value, str) and (
                    "file" in key.lower() or "path" in key.lower()):
                if value.endswith((".json", ".csv", ".md", ".py")):
                    out.append(value)
            out.extend(_file_refs(value))
    elif isinstance(doc, list):
        for item in doc:
            out.extend(_file_refs(item))
    return out


def main(argv=None):
    del argv
    print("PQC validation (Pass 7.1 Workstream A)")
    print(f"package root: {PKG_ROOT}")
    validate_csvs()
    parsed = validate_jsons()
    validate_crosswalk()
    validate_algorithm_references(parsed)
    validate_sibling_inputs(parsed)
    validate_references()
    fails = [c for c in CHECKS if not c[1]]
    print(f"\n{len(CHECKS) - len(fails)}/{len(CHECKS)} PQC checks pass")
    if fails:
        print("FAILURES:")
        for name, _, detail in fails:
            print(f"  !! {name} — {detail}")
        return 1
    print("ALL PQC VALIDATION CHECKS PASS")
    return 0


if __name__ == "__main__":
    sys.exit(main())
