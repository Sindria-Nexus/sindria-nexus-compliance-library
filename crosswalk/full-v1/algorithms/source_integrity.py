"""Algorithm 9 — Regulatory Source Integrity Engine (Pass 6, Part 3).

Problem
-------
The crosswalk's mappings rest on cited sources. A source can rot
(broken link), move (redirect), change under its URL (content drift),
be superseded, go missing (no official source exists for a claim), or
become outdated (a newer version exists). The monitor framework
(``monitoring/``) already watches sources and hashes what it retrieves;
this engine turns those records — plus the CSVs and the monitoring
configuration — into a per-source integrity record and an issue list.

Formulation
-----------
Per source, the engine tracks: original URL, publisher (derived from
the URL's domain and labelled as derived, never asserted), publication
date, last checked date, retrieval timestamp, document identifier
(CELEX / OJ reference extracted from the URL where present, else
UNKNOWN), version (the ``Snapshot_Date`` of the read), content hash,
source type (``Source_Type`` + Source Authority Score rank), supersession
history, and verification status.

Detection rules (all offline — no network is used by ``run()``):

* broken links — live liveness is NOT run here; ``live_check()`` is a
  separate opt-in function that reuses ``scripts/check_links.py``
  classification (``classify_status`` / ``classify_error``) and is
  never called by ``run()``. ``run()`` reports live-check status as
  ``not_run_offline`` for every source.
* redirected sources — from the monitoring snapshot chain, where a
  snapshot record carries a REDIRECT classification.
* changed documents — content-hash change between consecutive snapshots
  in ``monitoring/snapshots/`` for the same source.
* missing official sources — the ``not_seeded`` entries of
  ``monitoring/config.json`` (claims with no citable URL at all, e.g.
  the EU-U-05 Commission deliverables, the 4 CCR 904-6 rules text)
  plus mapping rows whose ``Source_Type`` is Secondary/Mirror while the
  official text was not read.
* outdated versions — last-checked age beyond the per-class freshness
  threshold (statute 365d, regulation 180d, court docket 30d, guidance
  180d, standards documentation 365d, secondary commentary 90d, from
  REGULATORY_INTELLIGENCE.md §6).
* conflicting records — the same URL cited with different
  ``Source_Type`` values, or duplicate (``Control_ID``, ``Req_ID``)
  mapping rows with different ``Source_URL`` values.

Where no snapshot exists, the status is UNKNOWN — never assumed
intact. The snapshot directory in this package holds no snapshots yet
(first scheduled run 18 Feb 2027), so every source reports
``snapshot_status: UNKNOWN`` with the reason stated.

Substitution rule
-----------------
The engine NEVER replaces an official source with a secondary source
silently. ``propose_substitution()`` requires a non-empty documented
reason and raises ``ValueError`` without one; every substitution is
returned as a substitution event. Two substitutions already exist in
the data and are recorded as documented events (sourced from
CHANGELOG.md / the triage docs, not invented): the AB 1405 §11549.83.5
claim resting on the Orrick law-firm PDF (official leginfo text
returned 403), and the Colorado $20,000 figure resting on the Justia
mirror (direct codified read outstanding, CO-U-03).

Inputs
------
``monitoring/config.json`` (seeded source list + ``not_seeded``),
``monitoring/snapshots/*.json`` (snapshot chain, if any), the four
mappings CSVs (``Source_URL``, ``Source_Type``, ``Snapshot_Date``,
``Date_Accessed``), and ``scripts/check_links.py`` (classification
only, imported — not duplicated).

Outputs
-------
``run()`` returns a JSON-serialisable dict: the per-source integrity
records, issue counts by type, the missing-official-source list, the
conflicting-record list, the documented substitution events, and the
snapshot-chain summary.

Assumptions
-----------
* Source identity is the URL (graph README "Known limits": several URLs
  point at the same document; no canonical source registry exists).
* ``Snapshot_Date`` is the version of the source as read; a newer
  version is only known when a snapshot hash changes or a human
  re-verifies.
* The monitoring config's ``classification`` maps to a decay class
  (enacted_legislation -> statute; final/draft_regulation ->
  regulation; official_guidance -> guidance; court_decision -> court
  docket; enforcement_announcement -> secondary commentary 90d).

Limitations
-----------
* Without snapshots, content drift cannot be detected — UNKNOWN is the
  honest status, and the engine says so per source.
* Without network, link liveness cannot be checked in ``run()``; the
  last live ``check_links.py`` run (4 Dec 2026: 64 URLs, 0 DEAD,
  35 BLOCKED) is quoted as history, not re-verified.
* A hash change proves the bytes changed, not that the law changed;
  every change goes to the human review queue (monitoring README).
* Publisher is domain-derived; the authoritative publisher statement
  is the ``sources.md`` entry, cited per source.

Complexity
----------
O(S + M + K) for S configured sources, M mapping rows, K snapshot
files; all lookups are dict-based.

Honesty classification
-----------------------
(c) Adaptation of established reference-rot / robust-link practice
(pass6-research-notes.md §9): Klein et al. (2014) — 13–22% of web
references suffer link rot within ~2 years, ~75% lack an archived copy
representative of the cited content; the mitigation is the "robust
link" (original URI + archived copy + hash). The content-hash layer
this engine implements is exactly that construction, adapted to legal
sources. Link-liveness checking itself is standard reference-rot
monitoring. The SAS 1–6 source-type rank order is a local convention,
not an established scale.
"""

import hashlib
import importlib.util
import json
import re
import sys
from datetime import date
from pathlib import Path
from . import common
from urllib.parse import urlparse

ALGORITHM = {
    "id": "9",
    "name": "Regulatory Source Integrity Engine",
    "classification": "adaptation of reference-rot / robust-link practice",
}

__all__ = ["ALGORITHM", "run", "propose_substitution", "live_check",
           "classify_status", "classify_error"]

# Per-class freshness thresholds (days), REGULATORY_INTELLIGENCE.md §6.
DECAY_THRESHOLDS_DAYS = {
    "statute": 365, "regulation": 180, "court docket": 30,
    "guidance": 180, "standards documentation": 365,
    "secondary commentary": 90,
}
_CONFIG_CLASS_TO_DECAY = {
    "enacted_legislation": "statute",
    "final_regulation": "regulation",
    "draft_regulation": "regulation",
    "official_guidance": "guidance",
    "court_decision": "court docket",
    "enforcement_announcement": "secondary commentary",
}
SOURCE_AUTHORITY_RANK = {
    "Official text read": 1,
    "Official URL cited; direct read not confirmed": 2,
    "Secondary (law firm)": 5,
    "Mirror": 6,
}
_CELEX_RE = re.compile(r"CELEX[^A-Z0-9]*([0-9]{4}[A-Z][0-9]{4})", re.I)
_OJ_RE = re.compile(r"OJ:L_(\d{6})", re.I)

# D6 (Pass 7 security review): local JSON size cap, mirroring
# monitoring/monitor.py MAX_LOCAL_JSON_BYTES (L-5). Snapshot and config
# files in this package are a few KB; 5 MB is a generous bound.
MAX_LOCAL_JSON_BYTES = 5 * 1024 * 1024

# Substitutions already present in the data, documented in the package
# (not invented): CHANGELOG.md (Pass 4) and the Colorado triage CO-U-03.
DOCUMENTED_SUBSTITUTIONS = [
    {"original_url": "https://leginfo.legislature.ca.gov/faces/billTextClient.xhtml?bill_id=202520260AB1405",
     "replacement_url": "Orrick law-firm PDF (secondary source)",
     "replacement_type": "Secondary (law firm)",
     "requirement": "CA-AB1405-11549-82",
     "reason": "Official leginfo text for Gov. Code section 11549.83.5 "
               "returned 403; the advertising claim still rests on the "
               "Orrick PDF. Documented in CHANGELOG.md (Pass 4) and the "
               "California triage (U-16).",
     "source": "CHANGELOG.md (Pass 4, AB 1405 correction)"},
    {"original_url": "Official consolidated CRS text (section 6-1-112)",
     "replacement_url": "https://law.justia.com/codes/colorado/title-6/fair-trade-and-restraint-of-trade/article-1/part-1/section-6-1-112/",
     "replacement_type": "Mirror",
     "requirement": "CO-SB26189-1706",
     "reason": "Direct codified read of CRS section 6-1-112 outstanding "
               "(CO-U-03); the $20,000-per-violation figure rests on the "
               "Justia mirror, the sole read for the figure. Documented "
               "in monitoring/config.json (not_seeded exception) and the "
               "Colorado triage (CO-U-03).",
     "source": "colorado/docs/triage.md (CO-U-03)"},
]


# ------------------------------------------------------------------ imports
def _load_check_links(pkg_root):
    """Import classify_status / classify_error from scripts/check_links.py
    (reuse, do not duplicate). Raises if the script is unavailable."""
    path = Path(pkg_root) / "scripts" / "check_links.py"
    spec = importlib.util.spec_from_file_location(
        "_pass6_check_links", path)
    mod = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(mod)
    return mod.classify_status, mod.classify_error


def classify_status(status):
    """HTTP-status classification, reused from scripts/check_links.py.

    Falls back to locating the package root from this file if no
    package is on the path; raises if the script cannot be found rather
    than silently duplicating its table.
    """
    pkg_root = _find_pkg_root()
    fn, _ = _load_check_links(pkg_root)
    return fn(status)


def classify_error(exc):
    """Request-failure classification, reused from scripts/check_links.py."""
    pkg_root = _find_pkg_root()
    _, fn = _load_check_links(pkg_root)
    return fn(exc)


def live_check(url, timeout=15.0):
    """Opt-in live liveness check of one URL (NETWORK). Never called by
    ``run()``. Reuses the check_links.py classification and fetch logic
    via its ``check_one`` function.

    The URL is SSRF-guarded first (M-1, Pass 6 security review): a
    non-public host is refused before any request is issued.
    """
    pkg_root = _find_pkg_root()
    pol_spec = importlib.util.spec_from_file_location(
        "_pass6_politeness", Path(pkg_root) / "monitoring" / "politeness.py")
    pol = importlib.util.module_from_spec(pol_spec)
    pol_spec.loader.exec_module(pol)
    pol.validate_public_url(url)
    path = Path(pkg_root) / "scripts" / "check_links.py"
    spec = importlib.util.spec_from_file_location(
        "_pass6_check_links_live", path)
    mod = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(mod)
    return mod.check_one(url, timeout)


# ---------------------------------------------------------------- data load
def _find_pkg_root(start=None):
    here = Path(start).resolve() if start else Path(__file__).resolve().parent
    for cand in [here, *here.parents]:
        if (cand / "graph" / "graph.json").exists() and \
                (cand / "california-preview" / "data").exists():
            return cand
    return Path(__file__).resolve().parent.parent


def _parse(dstr):
    try:
        return date.fromisoformat((dstr or "").strip())
    except ValueError:
        return None


def _load_csv_sources(pkg_root):
    """Distinct Source_URLs from the mappings CSVs with their usage."""
    import csv
    by_url = {}
    dup_rows = {}
    seen_pairs = {}
    for rel in ("california-preview/data/ca_mappings.csv",
                "eu-ai-act/data/eu_mappings.csv",
                "nist-ai-rmf/data/nist_mappings.csv",
                "colorado/data/co_mappings.csv"):
        path = Path(pkg_root) / rel
        if not path.exists():
            continue
        common.check_csv_size(path)
        with open(path, newline="", encoding="utf-8") as fh:
            for row in csv.DictReader(fh):
                url = (row.get("Source_URL") or "").strip()
                if not url:
                    continue
                rec = by_url.setdefault(url, {
                    "url": url, "source_types": set(),
                    "snapshot_dates": set(), "date_accessed": set(),
                    "requirements": set(), "frameworks": set(),
                    "mapping_rows": 0})
                rec["source_types"].add(row.get("Source_Type", ""))
                if row.get("Snapshot_Date"):
                    rec["snapshot_dates"].add(row["Snapshot_Date"])
                if row.get("Date_Accessed"):
                    rec["date_accessed"].add(row["Date_Accessed"])
                rec["requirements"].add(row.get("Req_ID", ""))
                rec["mapping_rows"] += 1
                key = (row.get("Control_ID"), row.get("Req_ID"))
                if key in seen_pairs and seen_pairs[key] != url:
                    dup_rows.setdefault(key, set()).add(seen_pairs[key])
                    dup_rows[key].add(url)
                seen_pairs[key] = url
    return by_url, dup_rows


def _load_snapshots(pkg_root, snapshots_dir=None):
    """Read the monitoring snapshot chain. Returns {source_id: [records]}.

    Snapshot files are ``snapshots/<source_id>-<seq:04d>.json``; the
    sequence number is the versioning of the update record.
    """
    snap_dir = Path(snapshots_dir) if snapshots_dir else \
        Path(pkg_root) / "monitoring" / "snapshots"
    chains = {}
    if not snap_dir.exists():
        return chains
    for path in sorted(snap_dir.glob("*.json")):
        # D6 (Pass 7 security review): refuse an oversized snapshot
        # file instead of reading unbounded input into memory. The
        # record is skipped, like a malformed one, and the chain
        # simply lacks that version.
        if path.stat().st_size > MAX_LOCAL_JSON_BYTES:
            continue
        try:
            rec = json.loads(path.read_text(encoding="utf-8"))
        except (ValueError, OSError):
            continue
        sid = rec.get("source_id") or path.stem.rsplit("-", 1)[0]
        chains.setdefault(sid, []).append(rec)
    for sid in chains:
        chains[sid].sort(key=lambda r: r.get("seq", 0))
    return chains


def _document_identifier(url):
    m = _CELEX_RE.search(url)
    if m:
        return "CELEX:" + m.group(1).upper()
    m = _OJ_RE.search(url)
    if m:
        return "OJ:L_" + m.group(1)
    return "UNKNOWN"


# ------------------------------------------------------------- substitution
def propose_substitution(original_url, replacement_url, reason,
                         requirement=None):
    """Record a source substitution. REFUSES silently-undocumented
    substitution: an empty reason raises ValueError. Returns the
    substitution event dict (the caller persists it; this engine never
    rewrites a CSV itself)."""
    if not (reason or "").strip():
        raise ValueError(
            "Substitution refused: an official source may not be replaced "
            "by a secondary source without a documented reason. Supply "
            "`reason` naming why the official source is unavailable and "
            "where the substitution is recorded.")
    return {"event": "source_substitution",
            "original_url": original_url,
            "replacement_url": replacement_url,
            "replacement_type": "secondary (see reason)",
            "requirement": requirement,
            "reason": reason.strip(),
            "status": "documented — human review required before any "
                      "mapping relies on the replacement"}


# ------------------------------------------------------------------- run
def run(graph_path=None, pkg_root=None, snapshots_dir=None,
        reference_date=None, **kwargs):
    """Run the Regulatory Source Integrity Engine (offline).

    ``live_check()`` is never called here; liveness is reported as
    ``not_run_offline`` per source.
    """
    if pkg_root is None:
        pkg_root = _find_pkg_root(
            Path(graph_path).parent.parent if graph_path else None)
    if reference_date:
        ref = date.fromisoformat(reference_date)
    else:
        ref = date(2026, 12, 4)
    config_path = Path(pkg_root) / "monitoring" / "config.json"
    config = {}
    if config_path.exists():
        # D6 (Pass 7 security review): refuse an oversized config
        # instead of reading unbounded input into memory.
        if config_path.stat().st_size > MAX_LOCAL_JSON_BYTES:
            raise ValueError(
                f"{config_path}: exceeds the {MAX_LOCAL_JSON_BYTES}-byte "
                "local JSON size cap; refusing to load it")
        config = json.loads(config_path.read_text(encoding="utf-8"))
    configured = {s["source_id"]: s for s in config.get("sources", [])}
    csv_sources, dup_rows = _load_csv_sources(pkg_root)
    chains = _load_snapshots(pkg_root, snapshots_dir=snapshots_dir)
    # Snapshot lookup by URL as well as by source_id.
    chain_by_url = {}
    for sid, recs in chains.items():
        url = configured.get(sid, {}).get("url")
        if url:
            chain_by_url[url] = recs
    records = []
    issues = {"broken": [], "redirected": [], "changed": [],
              "missing_official_source": [], "outdated_version": [],
              "conflicting_record": []}
    # Snapshot chains: a hash change between consecutive snapshots for
    # the same source is a changed document, whether or not the source
    # is in the monitor config (test chains use unconfigured ids).
    for sid, chain in sorted(chains.items()):
        hashes = [r.get("content_hash") for r in chain]
        if len({h for h in hashes if h}) > 1:
            issues["changed"].append(
                {"source_id": sid,
                 "detail": "content hash changed across %d snapshot(s)"
                           % len(chain)})
    # Configured sources first (deterministic order by source_id).
    for sid in sorted(configured):
        entry = configured[sid]
        url = entry["url"]
        csv_rec = csv_sources.get(url)
        chain = chains.get(sid, [])
        decay_class = _CONFIG_CLASS_TO_DECAY.get(
            entry.get("classification", ""), "secondary commentary")
        threshold = DECAY_THRESHOLDS_DAYS[decay_class]
        last_checked = None
        if csv_rec and csv_rec["snapshot_dates"]:
            last_checked = max(csv_rec["snapshot_dates"])
        age = (ref - _parse(last_checked)).days \
            if last_checked and _parse(last_checked) else None
        if chain:
            hashes = [r.get("content_hash") for r in chain]
            changed = len(set(h for h in hashes if h)) > 1
            latest = chain[-1]
            snap_status = "changed" if changed else "unchanged"
        else:
            snap_status = "UNKNOWN"
            latest = None
        status = "UNKNOWN"
        if snap_status == "unchanged" and age is not None and age <= threshold:
            status = "VERIFIED"
        elif age is not None and age > threshold:
            status = "OUTDATED"
            issues["outdated_version"].append(
                {"source_id": sid, "url": url,
                 "detail": "last checked %s, %d days ago; %s threshold %dd"
                           % (last_checked, age, decay_class, threshold)})
        records.append({
            "source_id": sid,
            "original_url": url,
            "publisher": urlparse(url).netloc + " (derived from domain)",
            "publication_date": "UNKNOWN",
            "last_checked_date": last_checked or "UNKNOWN",
            "retrieval_timestamp": (latest or {}).get("retrieved_at",
                                                       "UNKNOWN"),
            "document_identifier": _document_identifier(url),
            "version": last_checked or "UNKNOWN",
            "content_hash": (latest or {}).get("content_hash", "UNKNOWN"),
            "source_type": sorted(csv_rec["source_types"])
                           if csv_rec else ["not cited in mappings CSVs"],
            "source_authority_rank": sorted(
                {SOURCE_AUTHORITY_RANK.get(t) for t in
                 (csv_rec["source_types"] if csv_rec else set())
                 if t in SOURCE_AUTHORITY_RANK}) or ["UNKNOWN"],
            "supersession_history": [
                "no SUPERSEDES edge in the graph; snapshot chain has %d "
                "record(s)" % len(chain)],
            "verification_status": status,
            "snapshot_status": snap_status,
            "snapshot_records": len(chain),
            "mapping_rows": csv_rec["mapping_rows"] if csv_rec else 0,
            "requirements_cited": sorted(csv_rec["requirements"])
                                   if csv_rec else [],
            "live_check": "not_run_offline",
            "check_interval_days": entry.get("check_interval_days"),
            "triage_items": entry.get("triage_item", []),
        })
    # CSV-only sources (cited in mappings but not in the monitor config).
    for url in sorted(csv_sources):
        if url in {e["url"] for e in configured.values()}:
            continue
        rec = csv_sources[url]
        last_checked = max(rec["snapshot_dates"]) if rec["snapshot_dates"] else None
        records.append({
            "source_id": "csv-only:" + hashlib.sha256(
                url.encode()).hexdigest()[:12],
            "original_url": url,
            "publisher": urlparse(url).netloc + " (derived from domain)",
            "publication_date": "UNKNOWN",
            "last_checked_date": last_checked or "UNKNOWN",
            "retrieval_timestamp": "UNKNOWN",
            "document_identifier": _document_identifier(url),
            "version": last_checked or "UNKNOWN",
            "content_hash": "UNKNOWN",
            "source_type": sorted(rec["source_types"]),
            "source_authority_rank": sorted(
                {SOURCE_AUTHORITY_RANK.get(t) for t in rec["source_types"]
                 if t in SOURCE_AUTHORITY_RANK}) or ["UNKNOWN"],
            "supersession_history": ["not in monitor config; no snapshot chain"],
            "verification_status": "UNKNOWN",
            "snapshot_status": "UNKNOWN",
            "snapshot_records": 0,
            "mapping_rows": rec["mapping_rows"],
            "requirements_cited": sorted(rec["requirements"]),
            "live_check": "not_run_offline",
            "check_interval_days": None,
            "triage_items": [],
        })
    records.sort(key=lambda r: r["source_id"])
    # Conflicting records: one URL, several Source_Types.
    for url, rec in sorted(csv_sources.items()):
        if len(rec["source_types"]) > 1:
            issues["conflicting_record"].append(
                {"url": url, "source_types": sorted(rec["source_types"]),
                 "detail": "Same URL cited with different Source_Type values."})
    for (ctrl, req), urls in sorted(dup_rows.items()):
        issues["conflicting_record"].append(
            {"control": ctrl, "requirement": req,
             "source_urls": sorted(urls),
             "detail": "Duplicate (Control_ID, Req_ID) pair cites different "
                       "Source_URLs."})
    # Missing official sources: config not_seeded + Secondary/Mirror rows.
    for entry in config.get("not_seeded", []):
        issues["missing_official_source"].append({
            "triage_item": entry.get("triage_item"),
            "reason": entry.get("reason"),
            "detail": "No citable URL exists; re-check remains a manual step."})
    for url, rec in sorted(csv_sources.items()):
        if rec["source_types"] & {"Secondary (law firm)", "Mirror"}:
            issues["missing_official_source"].append({
                "url": url, "source_types": sorted(rec["source_types"]),
                "requirements": sorted(rec["requirements"]),
                "detail": "Mapping rests on a secondary/mirror source; "
                          "official text not read (see substitution events)."})
    # Redirects / broken: only knowable from snapshots or a live run.
    for sid, chain in chains.items():
        for rec in chain:
            if (rec.get("classification") or "").upper() == "REDIRECT":
                issues["redirected"].append(
                    {"source_id": sid,
                     "detail": "snapshot %s classified REDIRECT"
                               % rec.get("seq")})
    return {
        "algorithm": ALGORITHM,
        "reference_date": ref.isoformat(),
        "sources_examined": len(records),
        "configured_sources": len(configured),
        "csv_only_sources": len(records) - len(configured),
        "snapshot_chains": len(chains),
        "snapshot_status_note": "No snapshots exist in "
                                "monitoring/snapshots/ yet (first scheduled "
                                "run 18 Feb 2027); every source reports "
                                "snapshot_status UNKNOWN rather than "
                                "assuming integrity." if not chains else
                                "%d snapshot chain(s) consumed." % len(chains),
        "sources": records,
        "issues": issues,
        "issue_counts": {k: len(v) for k, v in issues.items()},
        "substitution_events": DOCUMENTED_SUBSTITUTIONS,
        "live_check_note": "Link liveness was NOT checked in this run "
                           "(offline). Last live check_links.py run "
                           "4 Dec 2026: 64 URLs, 0 DEAD, 35 BLOCKED "
                           "(BLOCKED means could-not-verify, not dead). "
                           "Use live_check(url) for an opt-in single-URL "
                           "check; it reuses check_links.py classification.",
        "disclaimer": "UNKNOWN means unproven, not intact. A source is "
                      "VERIFIED only when a snapshot chain shows an "
                      "unchanged hash within its freshness threshold. "
                      "No official source is ever silently replaced by a "
                      "secondary source; substitutions are logged events.",
    }


if __name__ == "__main__":
    print(json.dumps(run(), indent=2))
