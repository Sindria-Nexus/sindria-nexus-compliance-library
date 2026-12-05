#!/usr/bin/env python3
"""Sindria Nexus crosswalk — read-only web interface (Pass 6, Part 9).

Serves the single-page app in ``app.html`` plus a JSON API over the
Pass 5 crosswalk data. Standard library only; no network beyond
localhost; binds 127.0.0.1 only.

Architecture (the interface contains NO analysis logic of its own):

* All counts, scores and traversals come from the engines:
  ``graph`` (knowledge graph: neighbours, impact, provenance) and
  ``scripts.regulatory_intelligence`` (RI: leverage, RCI, EBI, decay,
  early warning, ...). Both are imported from the package root with
  importlib / sys.path, never copied here.
* This module only loads data, validates request inputs against the
  loaded data, and formats engine results as JSON/CSV. Filtering a
  loaded table for display (search, gaps) is presentation, not
  analysis; any number that is *computed* comes from an engine call.
* Monitoring data (review queue, snapshots, config) is read from the
  on-disk JSON files; the interface never writes to them.

Usage (from the package root)::

    python3 -m interface.server [--port 8765] [--host 127.0.0.1]
    python3 -m interface.server --export <outdir>
    python3 -m interface.cli --port 8765        # same, thin wrapper

``--export`` dumps every API response as static JSON files so the
interface is usable without running a server (see export_all()).
"""

import argparse
import csv
import importlib.util
import inspect
import io
import json
import re
import socket
import sys
from datetime import date
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer
from pathlib import Path
from urllib.parse import parse_qsl, urlsplit

PKG_ROOT = Path(__file__).resolve().parent.parent
INTERFACE_DIR = Path(__file__).resolve().parent
APP_HTML = INTERFACE_DIR / "app.html"

# ---------------------------------------------------------------- constants
DEFAULT_PORT = 8765
MAX_QUERY_LEN = 2048          # total query-string length cap
MAX_PARAM_LEN = 200           # per-parameter value length cap
MAX_SEARCH_RESULTS = 50
# Identifiers are matched against the loaded data, never used as paths.
# This pattern only admits safe identifier characters; anything else is 400.
ID_PATTERN = re.compile(r"^[A-Za-z0-9][A-Za-z0-9._\-]{0,127}$")
FRAMEWORKS = ("CA", "EU", "NIST", "CO")
FRAMEWORK_NAMES = {"CA": "California", "EU": "EU AI Act",
                   "NIST": "NIST AI RMF", "CO": "Colorado SB 26-189"}
# Fixed reference date for the intelligence summary, so the API is
# reproducible: the package's latest verification date (RI default).
RI_REFERENCE_DATE = date(2026, 12, 4)

CAVEATS = {
    "confidence": ("High confidence measures source-reading diligence "
                   "(the cited source was read directly and no open item "
                   "bears on the row), not mapping correctness. The ISO/IEC "
                   "42001 standard text itself was never read for any row, "
                   "and there has been no independent expert review."),
    "partial": ("Partial is not a pass: the mapped item helps with part "
                "of the requirement; the Gap column says what is left. "
                "There are no Full matches in this crosswalk, by design."),
    "scores": ("Derived scores are analytic summaries of this package's "
               "mappings and dates, not legal conclusions. No score says "
               "whether a mapping is correct, a duty is satisfied, or an "
               "organisation is compliant."),
    "effective_date": ("Effective_Date means different things per "
                       "framework (California: the date the duty first "
                       "bites; EU: earliest application date; Colorado: "
                       "the statute's effective date; NIST: publication "
                       "date, where no duty takes effect). Date buckets "
                       "compare dates, not duties."),
    "attorney": ("NOT YET ATTORNEY-REVIEWED. This is a public crosswalk, "
                 "not legal advice."),
}

# ---------------------------------------------------------------- engine load
# Import the engines from the package root. `graph` is a package, so it
# needs PKG_ROOT on sys.path; the RI script is a standalone module file,
# loaded by path so it keeps its own PKG resolution.
if str(PKG_ROOT) not in sys.path:
    sys.path.insert(0, str(PKG_ROOT))

import graph as _graph_pkg  # noqa: E402  (package import, lazy API)
import graph.engine as _graph_engine  # noqa: E402  (neighbors/bfs live here;
# graph/__init__ only re-exports load_graph/impact/propagate/validate/etc.)

_ri_spec = importlib.util.spec_from_file_location(
    "regulatory_intelligence", PKG_ROOT / "scripts" / "regulatory_intelligence.py")
_ri = importlib.util.module_from_spec(_ri_spec)
_ri_spec.loader.exec_module(_ri)

# Pass 7 algorithm registry (interface/registry.py) and the monitoring
# pipeline (monitoring/pipeline.py): both are resolved lazily per
# request, never at import time, so a missing algorithm module cannot
# break server startup.
import interface.registry as _alg_registry  # noqa: E402
from monitoring import pipeline as _mon_pipeline  # noqa: E402


class ApiError(Exception):
    """An error that is safe to show to the client (status + message)."""

    def __init__(self, status, message):
        super().__init__(message)
        self.status = status
        self.message = message


# Local operator files are capped on read: a tampered or accidentally
# huge config / queue file must fail loudly instead of exhausting
# memory (L-5, Pass 6 security review).
MAX_LOCAL_JSON_BYTES = 5 * 1024 * 1024


def _read_json_capped(path):
    """Read a JSON file, refusing anything over the local size cap."""
    path = Path(path)
    if path.stat().st_size > MAX_LOCAL_JSON_BYTES:
        raise ValueError(
            f"{path} exceeds the {MAX_LOCAL_JSON_BYTES}-byte local read "
            f"cap; refusing to load it")
    return json.loads(path.read_text(encoding="utf-8"))


# ---------------------------------------------------------------- data store
class Store:
    """Everything the API serves, loaded once at startup.

    requirements: {Req_ID: {framework, ...row fields...}}
    mappings:     {Req_ID: [mapping row dicts, sorted by Control_ID]}
    controls:     {Control_ID: {kind, frameworks, mappings}}
    graph:        the loaded knowledge-graph dict (graph/graph.json)
    ri:           the RI summary dict, computed once via the RI engine
    monitoring:   config sources, review-queue records, snapshot counts
    """

    def __init__(self, pkg_root=PKG_ROOT):
        self.pkg_root = Path(pkg_root)
        mappings, requirements = _ri.load()
        self.mappings_by_fw = mappings
        self.requirements = {}
        for fw, rows in requirements.items():
            for row in rows:
                self.requirements[row["Req_ID"]] = {"framework": fw, **row}
        self.mappings_by_req = {}
        self.controls = {}
        for fw, rows in mappings.items():
            for row in rows:
                self.mappings_by_req.setdefault(row["Req_ID"], []).append(
                    {"framework": fw, **row})
                ctrl = self.controls.setdefault(
                    row["Control_ID"], {"control_id": row["Control_ID"],
                                        "frameworks": set(), "mappings": []})
                ctrl["frameworks"].add(fw)
                ctrl["mappings"].append({"framework": fw, **row})
        for rows in self.mappings_by_req.values():
            rows.sort(key=lambda r: (r["Control_ID"], r["framework"]))
        for ctrl in self.controls.values():
            ctrl["frameworks"] = sorted(ctrl["frameworks"])
            ctrl["mappings"].sort(key=lambda r: (r["Req_ID"], r["framework"]))

        # Graph engine: load the shipped graph; neighbours / impact /
        # provenance all come from here, never re-implemented.
        self.graph = _graph_pkg.load_graph(
            str(self.pkg_root / "graph" / "graph.json"))
        self.graph_nodes = {n["id"]: n for n in self.graph["nodes"]}
        self.graph_edges = self.graph["edges"]

        # RI engine: the full intelligence summary, computed once.
        self.ri, _ = _ri.compute(RI_REFERENCE_DATE, RI_REFERENCE_DATE)

        # Monitoring: read-only snapshots of config / queue / snapshots.
        self.monitoring = self._load_monitoring()

    def _load_monitoring(self):
        mon_dir = self.pkg_root / "monitoring"
        config = {}
        try:
            config = _read_json_capped(mon_dir / "config.json")
        except (OSError, ValueError, json.JSONDecodeError):
            config = {"sources": [], "not_seeded": []}
        queue = {"version": 1, "records": []}
        try:
            queue = _read_json_capped(mon_dir / "review_queue.json")
        except (OSError, ValueError, json.JSONDecodeError):
            pass
        snap_dir = mon_dir / "snapshots"
        snap_counts = {}
        if snap_dir.is_dir():
            for path in snap_dir.iterdir():
                if path.suffix == ".json" and "-" in path.stem:
                    snap_counts[path.stem.rsplit("-", 1)[0]] = \
                        snap_counts.get(path.stem.rsplit("-", 1)[0], 0) + 1
        return {"config": config, "queue": queue, "snapshot_counts": snap_counts}

    # -- lookups used by handlers (all validated against loaded data) --
    def requirement(self, req_id):
        row = self.requirements.get(req_id)
        if row is None:
            raise ApiError(404, f"unknown requirement: {req_id}")
        return row

    def control(self, control_id):
        ctrl = self.controls.get(control_id)
        if ctrl is None:
            raise ApiError(404, f"unknown ISO/IEC 42001 item: {control_id}")
        return ctrl


STORE = None  # set by main() / tests via get_store()


def get_store():
    global STORE
    if STORE is None:
        STORE = Store()
    return STORE


# ---------------------------------------------------------------- validation
def _validate_id(value, what="id"):
    """Reject anything that is not a plain identifier string."""
    if value is None or len(value) > 128 or not ID_PATTERN.match(value):
        raise ApiError(400, f"invalid {what}: {value!r}")
    return value


def _validate_framework(value):
    if value not in FRAMEWORKS:
        raise ApiError(400, f"unknown framework: {value!r} "
                            f"(expected one of {', '.join(FRAMEWORKS)})")
    return value


def _validate_query(params, name, required=True, max_len=MAX_PARAM_LEN):
    values = params.get(name)
    if not values:
        if required:
            raise ApiError(400, f"missing query parameter: {name}")
        return None
    value = values[0]
    if len(value) > max_len:
        raise ApiError(400, f"query parameter {name} too long "
                            f"(max {max_len} characters)")
    return value


def _parse_query(raw_query):
    if len(raw_query) > MAX_QUERY_LEN:
        raise ApiError(400, "query string too long")
    params = {}
    for key, value in parse_qsl(raw_query, keep_blank_values=True):
        if len(key) > 64 or len(value) > MAX_PARAM_LEN:
            raise ApiError(400, "query parameter too long")
        params.setdefault(key, []).append(value)
    return params


# ---------------------------------------------------------------- pagination
# Shared by the list endpoints: limit (default 50, 1-200) and offset
# (default 0, >= 0). Both must be plain non-negative integers; anything
# else is a 400, never silently coerced.
DEFAULT_PAGE_LIMIT = 50
MAX_PAGE_LIMIT = 200


def _validate_pagination(params):
    limit_raw = _validate_query(params, "limit", required=False)
    offset_raw = _validate_query(params, "offset", required=False)
    limit, offset = DEFAULT_PAGE_LIMIT, 0
    if limit_raw is not None:
        if not re.fullmatch(r"[0-9]+", limit_raw):
            raise ApiError(400, "limit must be a non-negative integer")
        limit = int(limit_raw)
        if limit < 1 or limit > MAX_PAGE_LIMIT:
            raise ApiError(400, f"limit must be 1-{MAX_PAGE_LIMIT}")
    if offset_raw is not None:
        if not re.fullmatch(r"[0-9]+", offset_raw):
            raise ApiError(400, "offset must be a non-negative integer")
        offset = int(offset_raw)
    return limit, offset


def _paginate(items, limit, offset):
    """Slice a list for one page and describe the page."""
    total = len(items)
    page = items[offset:offset + limit]
    return page, {"limit": limit, "offset": offset, "total": total,
                  "returned": len(page),
                  "has_more": offset + len(page) < total}


def _normalise_control_id(value):
    """Accept '9.1', 'A.7.5' or the graph form 'iso-9.1'."""
    _validate_id(value, "control id")
    if value.startswith("iso-"):
        value = value[4:]
        _validate_id(value, "control id")
    return value


def _normalise_node_id(value):
    """Accept a requirement id, a control id, or 'iso-<control>'."""
    _validate_id(value, "node id")
    if value.startswith("iso-"):
        return value  # graph node id, checked against the graph below
    return value


# ---------------------------------------------------------------- handlers
# Every handler takes (store, params, path_parts) and returns either a
# dict (JSON 200) or a (status, content_type, body_bytes) tuple for
# non-JSON responses. Handlers raise ApiError for client errors.
# New endpoints register here — see interface/README.md "Extension point".

def _frameworks(store, params, parts):
    out = []
    for fw in FRAMEWORKS:
        reqs = [r for r in store.requirements.values() if r["framework"] == fw]
        maps = store.mappings_by_fw[fw]
        fw_node = store.graph_nodes.get(
            {"CA": "fw-ca", "EU": "fw-eu", "NIST": "fw-nist", "CO": "fw-co"}[fw], {})
        partial = sum(1 for m in maps if m["Match_Strength"] == "Partial")
        none = sum(1 for m in maps if m["Match_Strength"] == "None")
        high = sum(1 for m in maps if m["Confidence"] == "High")
        out.append({
            "framework": fw, "name": FRAMEWORK_NAMES[fw],
            "directory": fw_node.get("directory", ""),
            "status": fw_node.get("status", ""),
            "verification_date": fw_node.get("verification_date", ""),
            "requirements": len(reqs), "mappings": len(maps),
            "partial": partial, "none": none, "full": 0,
            "confidence_high": high, "confidence_medium": len(maps) - high,
            "iso_items_used": len({m["Control_ID"] for m in maps}),
        })
    return {"frameworks": out,
            "totals": {"requirements": len(store.requirements),
                       "mappings": sum(len(v) for v in store.mappings_by_fw.values()),
                       "iso_items": len(store.controls)},
            "caveats": {"confidence": CAVEATS["confidence"],
                        "partial": CAVEATS["partial"],
                        "attorney": CAVEATS["attorney"]}}


def _search(store, params, parts):
    q = _validate_query(params, "q")
    if not q.strip():
        raise ApiError(400, "query parameter q must not be blank")
    needle = q.strip().lower()
    req_hits, ctrl_hits = [], []
    for req_id, row in store.requirements.items():
        hay = " ".join([req_id, row.get("Citation", ""), row.get("Plain_Summary", ""),
                        row.get("Theme", ""), row.get("Framework", "")]).lower()
        if needle in hay or needle in req_id.lower():
            req_hits.append({"req_id": req_id, "framework": row["framework"],
                             "citation": row.get("Citation", ""),
                             "theme": row.get("Theme", ""),
                             "plain_summary": row.get("Plain_Summary", "")[:300]})
        if len(req_hits) >= MAX_SEARCH_RESULTS:
            break
    for cid in sorted(store.controls):
        if needle in cid.lower():
            node = store.graph_nodes.get(f"iso-{cid}", {})
            ctrl_hits.append({"control_id": cid, "kind": node.get("kind", ""),
                              "frameworks": store.controls[cid]["frameworks"],
                              "mappings": len(store.controls[cid]["mappings"])})
    return {"query": q, "requirements": req_hits[:MAX_SEARCH_RESULTS],
            "controls": ctrl_hits,
            "caveats": {"partial": CAVEATS["partial"]}}


def _requirement(store, params, parts):
    req_id = _validate_id(parts[0], "requirement id")
    row = store.requirement(req_id)
    mappings = [{
        "control_id": m["Control_ID"], "match_strength": m["Match_Strength"],
        "gap": m.get("Gap", ""), "evidence_examples": m.get("Evidence_Examples", ""),
        "rationale": m.get("Rationale", ""), "source_url": m.get("Source_URL", ""),
        "source_type": m.get("Source_Type", ""), "confidence": m.get("Confidence", ""),
        "snapshot_date": m.get("Snapshot_Date", ""),
        "reviewer": m.get("Reviewer", ""), "last_reviewed": m.get("Last_Reviewed", ""),
    } for m in store.mappings_by_req.get(req_id, [])]
    node = store.graph_nodes.get(req_id, {})
    return {"req_id": req_id, "framework": row["framework"],
            "citation": row.get("Citation", ""), "plain_summary": row.get("Plain_Summary", ""),
            "theme": row.get("Theme", ""), "effective_date": row.get("Effective_Date", ""),
            "applies_to": row.get("Applies_To", ""), "status": row.get("Status", ""),
            "notes": row.get("Notes", ""), "snapshot_date": row.get("Snapshot_Date", ""),
            "provenance": node.get("provenance"),
            "mappings": mappings,
            "mapping_counts": {
                "partial": sum(1 for m in mappings if m["match_strength"] == "Partial"),
                "none": sum(1 for m in mappings if m["match_strength"] == "None"),
                "total": len(mappings)},
            "caveats": {"confidence": CAVEATS["confidence"],
                        "partial": CAVEATS["partial"],
                        "effective_date": CAVEATS["effective_date"]}}


def _control(store, params, parts):
    cid = _normalise_control_id(parts[0])
    ctrl = store.control(cid)
    node = store.graph_nodes.get(f"iso-{cid}", {})
    mappings = [{
        "req_id": m["Req_ID"], "framework": m["framework"],
        "match_strength": m["Match_Strength"], "gap": m.get("Gap", ""),
        "evidence_examples": m.get("Evidence_Examples", ""),
        "rationale": m.get("Rationale", ""), "source_url": m.get("Source_URL", ""),
        "source_type": m.get("Source_Type", ""), "confidence": m.get("Confidence", ""),
        "snapshot_date": m.get("Snapshot_Date", ""),
    } for m in ctrl["mappings"]]
    return {"control_id": cid, "kind": node.get("kind", ""),
            "label": node.get("label", cid), "frameworks": ctrl["frameworks"],
            "provenance": node.get("provenance"),
            "mappings": mappings,
            "mapping_counts": {
                "partial": sum(1 for m in mappings if m["match_strength"] == "Partial"),
                "none": sum(1 for m in mappings if m["match_strength"] == "None"),
                "total": len(mappings)},
            "caveats": {"confidence": CAVEATS["confidence"],
                        "partial": CAVEATS["partial"]}}


def _gaps(store, params, parts):
    none_rows = []
    for req_id, rows in store.mappings_by_req.items():
        for m in rows:
            if m["Match_Strength"] == "None":
                none_rows.append({
                    "control_id": m["Control_ID"], "req_id": req_id,
                    "framework": m["framework"], "gap": m.get("Gap", ""),
                    "rationale": m.get("Rationale", ""),
                    "confidence": m.get("Confidence", "")})
    none_rows.sort(key=lambda r: (r["framework"], r["req_id"], r["control_id"]))
    mapped_reqs = set(store.mappings_by_req)
    unmapped = [{"req_id": r, "framework": store.requirements[r]["framework"],
                 "citation": store.requirements[r].get("Citation", ""),
                 "plain_summary": store.requirements[r].get("Plain_Summary", ""),
                 "reason": "Intentionally unmapped by design (see graph/README.md): "
                           "no ISO/IEC 42001 mapped item was evaluated as "
                           "helping this requirement."}
                for r in sorted(set(store.requirements) - mapped_reqs)]
    return {"none_mappings": none_rows, "none_count": len(none_rows),
            "unmapped_requirements": unmapped,
            "unmapped_count": len(unmapped),
            "caveats": {"partial": CAVEATS["partial"],
                        "note": "A None mapping is an evaluated non-mapping, "
                                "not missing data: the item was evaluated "
                                "against the requirement and does not help "
                                "at all. The Gap states what remains."}}


def _compare(store, params, parts):
    f1 = _validate_framework(_validate_query(params, "f1"))
    f2 = _validate_framework(_validate_query(params, "f2"))
    if f1 == f2:
        raise ApiError(400, "f1 and f2 must be different frameworks")
    pair = store.ri["regulatory_convergence_index"]["pairs"].get(f"{f1}-{f2}") \
        or store.ri["regulatory_convergence_index"]["pairs"].get(f"{f2}-{f1}")
    if pair is None:
        raise ApiError(500, "convergence pair missing from engine output")
    per_fw = {}
    for fw in (f1, f2):
        maps = store.mappings_by_fw[fw]
        per_fw[fw] = {
            "name": FRAMEWORK_NAMES[fw],
            "requirements": len([r for r in store.requirements.values()
                                 if r["framework"] == fw]),
            "mappings": len(maps),
            "partial": sum(1 for m in maps if m["Match_Strength"] == "Partial"),
            "none": sum(1 for m in maps if m["Match_Strength"] == "None"),
            "iso_items_used": len({m["Control_ID"] for m in maps}),
            "confidence_high": sum(1 for m in maps if m["Confidence"] == "High"),
            "confidence_medium": sum(1 for m in maps if m["Confidence"] == "Medium"),
        }
    return {"frameworks": [f1, f2], "per_framework": per_fw,
            "regulatory_convergence_index": pair,
            "mean_rci_all_pairs": store.ri["regulatory_convergence_index"]["mean"],
            "caveats": {
                "rci": ("RCI is the Jaccard similarity of the ISO-item sets "
                        "each framework draws on (all mappings, including "
                        "None rows). A high RCI can hide strength "
                        "differences: two frameworks may use the same item "
                        "while one maps it Partial and the other None."),
                "confidence": CAVEATS["confidence"],
                "scores": CAVEATS["scores"]}}


def _sources(store, params, parts):
    cfg = store.monitoring["config"]
    sources = []
    for entry in cfg.get("sources", []):
        sid = entry.get("source_id", "")
        sources.append({
            "source_id": sid, "url": entry.get("url", ""),
            "adapter": entry.get("adapter", ""),
            "classification": entry.get("classification", ""),
            "check_interval_days": entry.get("check_interval_days"),
            "triage_item": entry.get("triage_item", []),
            "notes": entry.get("notes", ""),
            "source_ref": entry.get("source_ref", ""),
            "snapshots_recorded": store.monitoring["snapshot_counts"].get(sid, 0),
        })
    graph_sources = [{
        "source_id": n["id"], "url": n.get("url", ""),
        "frameworks": n.get("frameworks", []),
        "mapping_rows": n.get("mapping_rows", 0),
        "source_types": n.get("source_types", []),
    } for n in store.graph_nodes.values() if n.get("type") == "source"]
    graph_sources.sort(key=lambda s: s["source_id"])
    return {"monitored_sources": sources, "monitored_count": len(sources),
            "graph_sources": graph_sources,
            "graph_source_count": len(graph_sources),
            "not_seeded": cfg.get("not_seeded", []),
            "review_queue_pending": len(
                [r for r in store.monitoring["queue"].get("records", [])
                 if r.get("status") == "pending"]),
            "caveats": {"note": "Source identity in the graph is the URL: "
                                "several URLs point at the same document, "
                                "and there is no canonical source registry "
                                "in the Pass 5 data. The monitor watches "
                                "cited public pages only; it never fetches "
                                "the paid ISO/IEC 42001 standard."}}


def _neighbors(store, params, parts):
    node = _normalise_node_id(_validate_query(params, "node"))
    if node not in store.graph_nodes:
        raise ApiError(404, f"unknown node: {node}")
    depth_raw = _validate_query(params, "depth", required=False)
    depth = 2
    if depth_raw is not None:
        if not re.fullmatch(r"[0-4]", depth_raw):
            raise ApiError(400, "depth must be an integer 0-4")
        depth = int(depth_raw)
    nbrs = _graph_engine.neighbors(store.graph, node)
    reached = _graph_engine.bfs(store.graph, [node], max_depth=depth)
    by_hop = {}
    for nid, hop in reached.items():
        by_hop.setdefault(str(hop), []).append(
            {"id": nid, "type": store.graph_nodes.get(nid, {}).get("type", ""),
             "label": store.graph_nodes.get(nid, {}).get("label", nid)})
    for hop in by_hop:
        by_hop[hop].sort(key=lambda e: e["id"])
    return {"node": node, "type": store.graph_nodes[node].get("type", ""),
            "label": store.graph_nodes[node].get("label", node),
            "direct_neighbours": [
                {"id": nid, "type": store.graph_nodes.get(nid, {}).get("type", ""),
                 "label": store.graph_nodes.get(nid, {}).get("label", nid)}
                for nid in nbrs],
            "max_depth": depth, "by_hop": by_hop,
            "total_reached": len(reached),
            "caveats": {"note": "Neighbours come from the knowledge graph "
                                "(graph/engine.py). Sharing a control does "
                                "not mean two requirements impose the same "
                                "duty — the traversal is structural."}}


def _impact(store, params, parts):
    node = _normalise_node_id(_validate_query(params, "node"))
    if node not in store.graph_nodes:
        raise ApiError(404, f"unknown node: {node}")
    depth_raw = _validate_query(params, "depth", required=False)
    depth = 2
    if depth_raw is not None:
        if not re.fullmatch(r"[0-4]", depth_raw):
            raise ApiError(400, "depth must be an integer 0-4")
        depth = int(depth_raw)
    try:
        result = _graph_pkg.impact(store.graph, node, max_depth=depth)
    except ValueError as exc:
        raise ApiError(404, str(exc))
    # Enrich hop lists with labels/types for display; the counts come
    # from the engine result, untouched.
    enriched = {}
    for hop, by_type in result.get("by_hop", {}).items():
        enriched[hop] = {}
        for typ, ids in by_type.items():
            enriched[hop][typ] = [
                {"id": nid, "label": store.graph_nodes.get(nid, {}).get("label", nid)}
                for nid in ids]
    result = {**result, "by_hop": enriched,
              "caveats": {"note": "Impact is a structural traversal of the "
                                  "mapping subgraph (SATISFIES_PART + "
                                  "EVALUATED_NO_MAPPING, two hops by "
                                  "default). A shared thin Partial can "
                                  "inflate the affected set; two requirements "
                                  "can be substantively linked and still be "
                                  "missed. See REGULATORY_INTELLIGENCE.md §9."}}
    return result


def _intelligence(store, params, parts):
    return {**store.ri,
            "caveats": {"scores": CAVEATS["scores"],
                        "confidence": CAVEATS["confidence"],
                        "effective_date": CAVEATS["effective_date"],
                        "attorney": CAVEATS["attorney"]}}


def _monitoring_queue(store, params, parts):
    queue = store.monitoring["queue"]
    records = queue.get("records", [])
    return {"records": records,
            "total": len(records),
            "pending": [r for r in records if r.get("status") == "pending"],
            "pending_count": sum(1 for r in records if r.get("status") == "pending"),
            "snapshot_counts": store.monitoring["snapshot_counts"],
            "note": ("The review queue is append-only and human-reviewed: "
                     "a detected change goes into the queue, and only a "
                     "reviewer — after reading the changed source — decides "
                     "what, if anything, changes in the CSVs. The monitor "
                     "never edits the datasets.")}


# ---------------------------------------------------------------- Pass 7
# Algorithm endpoints (registry-driven) and monitoring status. The
# handlers validate inputs and format results; all analysis lives in
# algorithms/ and monitoring/, never here.

# Finding kinds the contradiction detector can produce (see
# algorithms/contradiction.py check_row). A ?kind= filter outside
# this set is a 400, not an empty page.
CONTRADICTION_KINDS = frozenset({
    "partial_strength_total_denial",
    "none_strength_partial_help",
    "partial_strength_no_evidence",
    "none_strength_substantive_evidence",
    "gap_rationale_disagreement",
    "overstated_equivalence",
    "source_claim_contradicted",
    "full_strength_not_full",
})


def _algorithms_index(store, params, parts):
    entries = _alg_registry.index()
    return {"algorithms": entries,
            "count": len(entries),
            "available_count": sum(1 for e in entries if e["available"]),
            "note": ("An endpoint whose algorithm is not yet available "
                     "answers 503, not a fabricated result: the module "
                     "is still being built. See interface/API.md and "
                     "interface/registry.py.")}


def _call_algorithm_entrypoint(fn, kwargs=None):
    """Call an algorithm's run() entry point.

    The registry contract is run() or run(pkg_root=...), plus the
    endpoint's own parameters passed through ``kwargs``. pkg_root
    is passed only when the function accepts it. A result that is
    not a dict is a builder error (500), not a client error. A
    ValueError raised by the module is an input error (unknown node
    / pair / kind that slipped past the handler's own validation)
    and is reported as a 400 with the module's message.
    """
    kwargs = dict(kwargs or {})
    try:
        params = inspect.signature(fn).parameters
    except (TypeError, ValueError):
        params = {}
    if "pkg_root" in params:
        kwargs.setdefault("pkg_root", PKG_ROOT)
    # Drop kwargs the entry point does not accept (a module built to
    # an older contract keeps working); unexpected-keyword TypeErrors
    # from the call itself are still builder errors.
    call_kwargs = {k: v for k, v in kwargs.items() if k in params}
    try:
        result = fn(**call_kwargs)
    except ValueError as exc:
        raise ApiError(400, str(exc))
    if not isinstance(result, dict):
        raise ApiError(500, "algorithm returned a non-dict result")
    return result


# The top-level list key each algorithm result paginates under.
# (Contradiction paginates "findings" too, but it has its own
# handler branch for the kind filter.)
_PAGINATED_LIST_KEYS = ("findings", "pairs", "requirements", "cases",
                        "items")


def _paginate_result_list(result):
    """(key, page, pagination) for the result's paginatable list, or
    (None, None, None) when the result carries no list to page."""
    for key in _PAGINATED_LIST_KEYS:
        value = result.get(key)
        if isinstance(value, list):
            return key, value
    return None, None


def _algorithm(store, params, parts):
    slug = _validate_id(parts[0], "algorithm")
    if slug not in _alg_registry.ALGORITHM_ENDPOINTS:
        raise ApiError(404, f"unknown algorithm: {slug}")
    entry = _alg_registry.ALGORITHM_ENDPOINTS[slug]
    try:
        module, fn = _alg_registry.resolve(slug)
    except _alg_registry.AlgorithmUnavailable as exc:
        raise ApiError(503, str(exc))
    limit, offset = _validate_pagination(params)
    if slug == "contradiction":
        kind = _validate_query(params, "kind", required=False)
        if kind is not None and kind not in CONTRADICTION_KINDS:
            raise ApiError(
                400, f"unknown contradiction kind: {kind!r} (expected one "
                     f"of {', '.join(sorted(CONTRADICTION_KINDS))})")
        result = _call_algorithm_entrypoint(fn)
        findings = result.get("findings", [])
        if kind is not None:
            findings = [f for f in findings if f.get("kind") == kind]
        page, pagination = _paginate(findings, limit, offset)
        return {
            "algorithm": entry["name"],
            "algorithm_id": slug,
            "rows_scored": result.get("rows_scored"),
            "findings_count": len(findings),
            "flagged_rows": result.get("flagged_rows", []),
            "counts_by_kind": result.get("counts_by_kind", {}),
            "kind_filter": kind,
            "findings": page,
            "pagination": pagination,
            "caveats": {
                "findings": ("Findings are REVIEW ITEMS, not errors: a "
                             "finding never proves a mapping wrong. The "
                             "detector is lexical, not semantic — "
                             "paraphrase defeats it, and only a human "
                             "read of the legal text can judge whether "
                             "a Gap's boundary statement is fair."),
                "confidence": CAVEATS["confidence"]},
        }
    if slug == "change-propagation":
        node = _normalise_node_id(_validate_query(params, "node"))
        if node not in store.graph_nodes:
            raise ApiError(404, f"unknown node: {node}")
        change_kinds = getattr(module, "CHANGE_KINDS",
                               ("source", "provision", "effective_date",
                                "interpretation"))
        change_kind = _validate_query(params, "change_kind")
        if change_kind not in change_kinds:
            raise ApiError(
                400, f"unknown change_kind: {change_kind!r} (expected one "
                     f"of {', '.join(change_kinds)})")
        result = _call_algorithm_entrypoint(
            fn, {"node_id": node, "change_kind": change_kind})
        out = {"algorithm": entry["name"], "algorithm_id": slug,
               "available": True, "node": node,
               "change_kind": change_kind, **result}
        _page_list_result(out, result, limit, offset)
        return out
    if slug == "cross-jurisdictional-divergence":
        pair = _validate_query(params, "pair", required=False)
        if pair is not None:
            halves = pair.split("-")
            if len(halves) != 2 or halves[0] not in FRAMEWORKS \
                    or halves[1] not in FRAMEWORKS or halves[0] == halves[1]:
                raise ApiError(
                    400, f"unknown framework pair: {pair!r} (expected "
                         f"two different framework codes joined by '-', "
                         f"e.g. 'CA-EU')")
        result = _call_algorithm_entrypoint(fn, {"pair": pair})
        out = {"algorithm": entry["name"], "algorithm_id": slug,
               "available": True, "pair_filter": pair, **result}
        _page_list_result(out, result, limit, offset)
        return out
    if slug == "blind-spot":
        status = _validate_query(params, "status", required=False)
        if status is not None and status not in ("CONFIRMED", "HYPOTHESIS"):
            raise ApiError(400, f"unknown status: {status!r} (expected "
                                f"'CONFIRMED' or 'HYPOTHESIS')")
        category = _validate_query(params, "category", required=False)
        result = _call_algorithm_entrypoint(fn)
        findings = result.get("findings", [])
        if category is not None:
            known = {f.get("category") for f in findings}
            if category not in known:
                raise ApiError(
                    400, f"unknown category: {category!r} (expected one "
                         f"of {', '.join(sorted(known))})")
            findings = [f for f in findings if f.get("category") == category]
        if status is not None:
            findings = [f for f in findings if f.get("status") == status]
        page, pagination = _paginate(findings, limit, offset)
        out = {"algorithm": entry["name"], "algorithm_id": slug,
               "available": True,
               "status_filter": status, "category_filter": category,
               "findings_count": len(findings),
               "counts_by_category": result.get("counts_by_category", {}),
               "counts_by_status": result.get("counts_by_status", {}),
               "data": result.get("data", {}),
               "by_design_unmapped": result.get("by_design_unmapped"),
               "not_assessable": result.get("not_assessable"),
               "findings": page, "pagination": pagination,
               "disclaimer": result.get("disclaimer", "")}
        return out
    result = _call_algorithm_entrypoint(fn)
    out = {"algorithm": entry["name"], "algorithm_id": slug,
           "available": True, **result}
    _page_list_result(out, result, limit, offset)
    return out


def _page_list_result(out, result, limit, offset):
    """Paginate a top-level list in a generic algorithm result, in
    place: replaces the list with its page and adds a pagination
    block. A result with no paginatable list is left untouched."""
    key, items = _paginate_result_list(result)
    if key is None:
        return
    page, pagination = _paginate(items, limit, offset)
    out[key] = page
    out["pagination"] = pagination


def _monitoring_status(store, params, parts):
    """Live pipeline state, read fresh from disk by the monitoring
    module (config, review queue, snapshot directory) — not the
    startup snapshot in the store."""
    status = _mon_pipeline.pipeline_status()
    return {**status,
            "caveats": {"note": "Snapshot and queue state is read live "
                                "from monitoring/ on every request; the "
                                "counts in /api/sources are the startup "
                                "snapshot and can lag behind this "
                                "endpoint after a monitor run."}}


def _csv_cell(value):
    """Neutralise CSV formula injection (D7, Pass 7 security review).

    A cell whose first non-space character is ``=``, ``+``, ``-`` or
    ``@`` becomes a live formula when the export is opened in a
    spreadsheet. Prefixing with a single quote forces text treatment
    (Excel does not display the quote). Non-string values pass through
    unchanged.

    P72-7 (Phase 9): the leading-whitespace strip must cover ALL
    whitespace, not just space/tab. Before this fix a cell starting
    with ``\\r``, ``\\n``, ``\\x0b`` or ``\\x0c`` followed by ``=``
    passed through verbatim (``str.lstrip(" \\t")`` left the control
    character in place), so the D7 guard could be bypassed with a
    carriage return or newline prefix. ``str.lstrip()`` with no
    argument strips every Unicode whitespace character.
    """
    if isinstance(value, str) and value.lstrip()[:1] in ("=", "+", "-", "@"):
        return "'" + value
    return value


def _export(store, params, parts):
    fmt = _validate_query(params, "format", required=False) or "json"
    if fmt not in ("json", "csv"):
        raise ApiError(400, "format must be json or csv")
    if fmt == "csv":
        buf = io.StringIO()
        writer = csv.writer(buf)
        writer.writerow(["Framework", "Control_ID", "Req_ID", "Match_Strength",
                         "Gap", "Evidence_Examples", "Rationale", "Source_URL",
                         "Source_Type", "Snapshot_Date", "Confidence",
                         "Reviewer", "Last_Reviewed"])
        for fw in FRAMEWORKS:
            for m in store.mappings_by_fw[fw]:
                writer.writerow([_csv_cell(v) for v in
                                 (fw, m.get("Control_ID", ""), m.get("Req_ID", ""),
                                  m.get("Match_Strength", ""), m.get("Gap", ""),
                                  m.get("Evidence_Examples", ""), m.get("Rationale", ""),
                                  m.get("Source_URL", ""), m.get("Source_Type", ""),
                                  m.get("Snapshot_Date", ""), m.get("Confidence", ""),
                                  m.get("Reviewer", ""), m.get("Last_Reviewed", ""))])
        return (200, "text/csv; charset=utf-8",
                buf.getvalue().encode("utf-8"),
                {"Content-Disposition": 'attachment; filename="crosswalk-mappings.csv"'})
    return export_payload(store)


def export_payload(store):
    """The full JSON export payload (also what /api/export?format=json returns)."""
    return {"frameworks": _frameworks(store, {}, [])["frameworks"],
            "requirements": [
                {"req_id": rid, "framework": row["framework"],
                 "citation": row.get("Citation", ""),
                 "plain_summary": row.get("Plain_Summary", ""),
                 "theme": row.get("Theme", ""),
                 "effective_date": row.get("Effective_Date", ""),
                 "applies_to": row.get("Applies_To", ""),
                 "status": row.get("Status", ""),
                 "snapshot_date": row.get("Snapshot_Date", "")}
                for rid, row in sorted(store.requirements.items())],
            "mappings": [
                {"framework": fw, **{k: v for k, v in m.items()}}
                for fw in FRAMEWORKS for m in store.mappings_by_fw[fw]],
            "gaps": _gaps(store, {}, []),
            "intelligence": store.ri,
            "caveats": CAVEATS}


# ---------------------------------------------------------------- ROUTES
# Extension point: a new algorithm endpoint registers here as
#   "METHOD /path/pattern": handler
# where a path segment written as <name> captures one validated segment
# (matched against the loaded data inside the handler, never used as a
# filesystem path). The dispatcher below is the only place that reads
# this table, so a later Pass 6 part can add a route by adding one entry
# plus its handler — without touching the server core.
ROUTES = {
    "GET /api/frameworks": _frameworks,
    "GET /api/search": _search,
    "GET /api/requirement/<id>": _requirement,
    "GET /api/control/<id>": _control,
    "GET /api/gaps": _gaps,
    "GET /api/compare": _compare,
    "GET /api/sources": _sources,
    "GET /api/neighbors": _neighbors,
    "GET /api/impact": _impact,
    "GET /api/intelligence": _intelligence,
    "GET /api/monitoring/queue": _monitoring_queue,
    "GET /api/monitoring/status": _monitoring_status,
    "GET /api/algorithms": _algorithms_index,
    "GET /api/algorithms/<slug>": _algorithm,
    "GET /api/export": _export,
}


def _match_route(method, path):
    """Return (handler, captured_parts) or raise ApiError(404)."""
    segments = [s for s in path.split("/") if s != ""]
    for key, handler in ROUTES.items():
        route_method, route_path = key.split(" ", 1)
        if route_method != method:
            continue
        route_segments = [s for s in route_path.split("/") if s != ""]
        if len(route_segments) != len(segments):
            continue
        captured = []
        ok = True
        for route_seg, seg in zip(route_segments, segments):
            if route_seg.startswith("<") and route_seg.endswith(">"):
                captured.append(seg)
            elif route_seg != seg:
                ok = False
                break
        if ok:
            return handler, captured
    raise ApiError(404, f"unknown route: {method} {path}")


def dispatch(method, raw_path, raw_query):
    """Route one request. Returns (status, content_type, body_bytes, headers)."""
    split = urlsplit(raw_path)
    path = split.path
    if path in ("/", "/index.html"):
        if method != "GET":
            raise ApiError(405, "method not allowed")
        return 200, "text/html; charset=utf-8", APP_HTML.read_bytes(), {}
    if not path.startswith("/api/"):
        raise ApiError(404, f"unknown route: {method} {path}")
    if method != "GET":
        raise ApiError(405, "method not allowed")
    params = _parse_query(raw_query)
    handler, captured = _match_route(method, path)
    result = handler(get_store(), params, captured)
    if isinstance(result, tuple):
        status, content_type, body, headers = result
        return status, content_type, body, headers
    body = json.dumps(result, indent=2, sort_keys=True).encode("utf-8")
    return 200, "application/json; charset=utf-8", body, {}


# ---------------------------------------------------------------- HTTP server
class Handler(BaseHTTPRequestHandler):
    protocol_version = "HTTP/1.1"

    # Idle keep-alive connections are closed after this long (L-3):
    # without a socket timeout, a local client could hold threads open
    # forever. 60 s is generous for a localhost tool; the value is a
    # class attribute so tests can lower it.
    SOCKET_TIMEOUT_SECONDS = 60

    def setup(self):
        super().setup()
        self.request.settimeout(self.SOCKET_TIMEOUT_SECONDS)

    def handle_error(self, request, client_address):
        # An idle keep-alive timeout or a client disconnect is not an
        # error worth a traceback on stderr.
        exc = sys.exc_info()[1]
        if isinstance(exc, (socket.timeout, ConnectionResetError,
                            BrokenPipeError)):
            return
        super().handle_error(request, client_address)

    def log_message(self, *args):  # keep stdout clean; errors go to stderr
        pass

    def _send(self, status, content_type, body, headers=None):
        self.send_response(status)
        self.send_header("Content-Type", content_type)
        # HEAD responses carry no body: advertise length 0, never the
        # length of a body that will not be sent (L-8 — a naive HEAD
        # client would otherwise hang waiting for it).
        self.send_header("Content-Length",
                         str(0 if self.command == "HEAD" else len(body)))
        # Security headers (L-2): cheap defense in depth for a
        # localhost-only server whose one HTML page escapes all data.
        self.send_header("Content-Security-Policy", "default-src 'self'")
        self.send_header("X-Content-Type-Options", "nosniff")
        for key, value in (headers or {}).items():
            self.send_header(key, value)
        self.end_headers()
        if self.command != "HEAD":
            self.wfile.write(body)

    def _handle(self):
        try:
            if len(self.path) > MAX_QUERY_LEN + 256:
                raise ApiError(400, "request path too long")
            status, content_type, body, headers = dispatch(
                self.command, self.path, urlsplit(self.path).query)
            self._send(status, content_type, body, headers)
        except ApiError as exc:
            body = json.dumps({"error": exc.message, "status": exc.status}).encode("utf-8")
            self._send(exc.status, "application/json; charset=utf-8", body)
        except Exception:  # never leak a traceback or internals to the client
            print(f"internal error handling {self.command} {self.path}",
                  file=sys.stderr)
            body = json.dumps({"error": "internal error", "status": 500}).encode("utf-8")
            self._send(500, "application/json; charset=utf-8", body)

    def do_HEAD(self):
        # HEAD is not a supported method: headers only, no body.
        body = json.dumps({"error": "method not allowed",
                           "status": 405}).encode("utf-8")
        self._send(405, "application/json; charset=utf-8", body)

    do_GET = _handle
    do_POST = _handle
    do_PUT = _handle
    do_DELETE = _handle


def make_server(port=DEFAULT_PORT, host="127.0.0.1"):
    if host != "127.0.0.1":
        raise ValueError("this server binds localhost only (127.0.0.1)")
    server = ThreadingHTTPServer((host, port), Handler)
    # Daemon threads (L-3): the process must be able to exit without
    # waiting on a client that holds a connection open.
    server.daemon_threads = True
    return server


# ---------------------------------------------------------------- static export
def export_all(store, outdir):
    """Dump every API response as static JSON files under outdir.

    Files: index.json (manifest) plus one file per route/response,
    including one requirement/<id>.json, control/<id>.json and
    impact/<id>.json per loaded id, and compare/<f1>-<f2>.json per pair.
    The CSV export is dumped as export.csv alongside export.json.
    Returns ``(written, skipped)``: the relative paths written, and
    the ids skipped because their payload failed validation (L-6 — one
    invalid CSV-derived id no longer aborts the whole export; skipped
    ids are recorded in index.json and the CLI exits non-zero).
    """
    out = Path(outdir)
    (out / "requirement").mkdir(parents=True, exist_ok=True)
    (out / "control").mkdir(parents=True, exist_ok=True)
    (out / "impact").mkdir(parents=True, exist_ok=True)
    (out / "compare").mkdir(parents=True, exist_ok=True)
    written = []
    skipped = []

    def write(rel, payload):
        path = out / rel
        path.parent.mkdir(parents=True, exist_ok=True)
        if isinstance(payload, (bytes, str)):
            data = payload if isinstance(payload, bytes) else payload.encode("utf-8")
        else:
            data = json.dumps(payload, indent=2, sort_keys=True).encode("utf-8")
        path.write_bytes(data)
        written.append(rel)

    write("frameworks.json", _frameworks(store, {}, []))
    write("gaps.json", _gaps(store, {}, []))
    write("sources.json", _sources(store, {}, []))
    write("intelligence.json", _intelligence(store, {}, []))
    write("monitoring-queue.json", _monitoring_queue(store, {}, []))
    write("monitoring-status.json", _monitoring_status(store, {}, []))
    write("algorithms.json", _algorithms_index(store, {}, []))
    write("algorithms-contradiction.json", _algorithm(store, {}, ["contradiction"]))
    write("export.json", export_payload(store))
    csv_result = _export(store, {"format": ["csv"]}, [])
    write("export.csv", csv_result[2])
    for req_id in sorted(store.requirements):
        try:
            write(f"requirement/{req_id}.json", _requirement(store, {}, [req_id]))
            write(f"impact/{req_id}.json",
                  _impact(store, {"node": [req_id]}, []))
        except ApiError as exc:
            skipped.append(f"requirement/{req_id}: {exc.message}")
    for cid in sorted(store.controls):
        try:
            write(f"control/{cid}.json", _control(store, {}, [cid]))
            write(f"impact/iso-{cid}.json",
                  _impact(store, {"node": [f"iso-{cid}"]}, []))
        except ApiError as exc:
            skipped.append(f"control/{cid}: {exc.message}")
    for i, f1 in enumerate(FRAMEWORKS):
        for f2 in FRAMEWORKS[i + 1:]:
            write(f"compare/{f1}-{f2}.json",
                  _compare(store, {"f1": [f1], "f2": [f2]}, []))
    # Search is parameterised; dump the empty-query error shape is not
    # useful, so dump one representative search instead.
    write("search-ca-sb53.json", _search(store, {"q": ["SB 53"]}, []))
    write("index.json", {"files": sorted(written + ["index.json"]),
                         "routes": sorted(ROUTES),
                         "caveats": CAVEATS,
                         "skipped": sorted(skipped),
                         "note": "Static dump of every API response. "
                                 "Generated by: python3 -m interface.server --export <outdir>"})
    return written, skipped


# ---------------------------------------------------------------- CLI
def main(argv=None):
    parser = argparse.ArgumentParser(
        description="Sindria Nexus crosswalk interface server (localhost only).")
    parser.add_argument("--port", type=int, default=DEFAULT_PORT,
                        help=f"localhost port to listen on (default {DEFAULT_PORT})")
    parser.add_argument("--host", default="127.0.0.1",
                        help="bind address; only 127.0.0.1 is accepted")
    parser.add_argument("--export", metavar="OUTDIR", default=None,
                        help="dump every API response as static JSON files "
                             "into OUTDIR and exit (no server started)")
    args = parser.parse_args(argv)
    if args.host != "127.0.0.1":
        print("error: this server binds localhost only (127.0.0.1)", file=sys.stderr)
        return 2
    if not (1 <= args.port <= 65535):
        print("error: --port must be 1-65535", file=sys.stderr)
        return 2
    store = get_store()
    if args.export:
        written, skipped = export_all(store, args.export)
        print(f"wrote {len(written)} files to {args.export}")
        if skipped:
            print(f"skipped {len(skipped)} id(s) that failed validation:",
                  file=sys.stderr)
            for entry in skipped:
                print(f"  {entry}", file=sys.stderr)
            return 1
        return 0
    server = make_server(args.port, args.host)
    print(f"Sindria Nexus crosswalk interface on http://127.0.0.1:{args.port}/ "
          f"(localhost only; Ctrl-C to stop)")
    try:
        server.serve_forever()
    except KeyboardInterrupt:
        pass
    finally:
        server.server_close()
    return 0


if __name__ == "__main__":
    sys.exit(main())
