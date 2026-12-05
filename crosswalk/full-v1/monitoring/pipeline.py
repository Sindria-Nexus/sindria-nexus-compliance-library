"""The monitoring pipeline: discovery to reproducible report.

Stages, in order — each one is a plain function so it can be tested
in isolation with injected data:

1. **Discovery** (:func:`discover_sources`) — read the config,
   validate every source, and report each source's state: last
   check, snapshots held, whether it is due under its interval, and
   when it is next due. Discovery never fetches.
2. **Retrieval** — :func:`monitoring.monitor.check_source`, which
   fetches through the adapter under the politeness contract, hashes
   the raw bytes, and writes a snapshot. (Retrieval itself lives in
   ``monitor.py``; the pipeline calls it, it does not re-implement
   it.)
3. **Normalisation** (``normalize.py``) — stable line-oriented text
   from the retrieved bytes, plus a stored fingerprint.
4. **Version comparison** (``classify_change.diff_fingerprints``) —
   what lines moved between the previous fingerprint and the new
   text, and which provision identifiers appeared or vanished.
5. **Substantive change detection** (``classify_change``) — the
   rule-based classifier: formatting / editorial / administrative /
   substantive / new / removed requirement / interpretation change /
   uncertain.
6. **Impact identification** (``impact.py``) — the requirements
   whose identifiers moved, as review leads.
7. **Human review status** — a detected change appends one
   review-queue record (in ``monitor.py``) carrying the
   classification and the impact leads; the queue stays append-only
   and human-reviewed. :func:`review_status` summarises it.
8. **Change history** (:func:`source_history`) — the ordered
   snapshot record for one source: every check, its outcome, and
   its classification.
9. **Provenance + reproducible report** (:func:`build_report`,
   :func:`write_report`) — one JSON document per run: run id, the
   config's SHA-256, schema versions, per-source outcomes, queue
   depth, and the provenance of every number. Re-running the same
   inputs reproduces the same report except for the timestamps.

Scheduling: the pipeline has no daemon and no background thread.
A scheduled run is ``python3 -m monitoring.monitor --pipeline``
invoked by the operator's cron (see ``monitoring/README.md`` for
the quarterly cadence and the early-run triggers). :func:`next_due`
reports when each source is next due, so the schedule is visible
from the data instead of living only in a crontab.

Standard library only. No network except through ``check_source``
(which fetches via ``politeness.fetch_url``); every other function
here reads local files only. Deterministic: report contents are
sorted; only timestamps vary run to run.
"""

import hashlib
import json
from datetime import datetime, timedelta, timezone
from pathlib import Path

from . import monitor
from .impact import ADAPTER_FRAMEWORK

MONITOR_DIR = Path(__file__).resolve().parent
PKG_ROOT = Path(__file__).resolve().parent.parent

PIPELINE_SCHEMA_VERSION = 1


def _utcnow():
    return datetime.now(timezone.utc).isoformat()


def _config_sha256(config_path):
    path = Path(config_path)
    # D6 (Pass 7 security review): refuse an oversized config instead
    # of reading unbounded input into memory (same 5 MB bound as
    # monitoring/monitor.py MAX_LOCAL_JSON_BYTES, L-5).
    if path.stat().st_size > monitor.MAX_LOCAL_JSON_BYTES:
        raise ValueError(
            f"{path}: exceeds the {monitor.MAX_LOCAL_JSON_BYTES}-byte "
            "local JSON size cap; refusing to load it")
    return hashlib.sha256(path.read_bytes()).hexdigest()


# ---------------------------------------------------------------- discovery

def discover_sources(config, store, now=None):
    """Per-source discovery state for a loaded config.

    Returns a list of dicts, one per configured source, in config
    order: source_id, url, adapter, classification,
    check_interval_days, triage_item, snapshots (count held),
    last_checked (ISO timestamp or None), due (bool), next_due (ISO
    date). Discovery reads snapshots only — it never fetches.
    """
    now = now or datetime.now(timezone.utc)
    out = []
    for entry in config["sources"]:
        latest = store.latest(entry["source_id"])
        last_checked = latest["retrieved_at"] if latest else None
        due = monitor.is_due(entry, store, now=now)
        if latest is None:
            next_due = now.date().isoformat()
        else:
            last = datetime.fromisoformat(latest["retrieved_at"])
            next_due = (last + timedelta(
                days=entry["check_interval_days"])).date().isoformat()
        out.append({
            "source_id": entry["source_id"],
            "url": entry["url"],
            "adapter": entry["adapter"],
            "classification": entry["classification"],
            "check_interval_days": entry["check_interval_days"],
            "triage_item": entry.get("triage_item", []),
            "snapshots": len(store._files(entry["source_id"])),
            "last_checked": last_checked,
            "due": due,
            "next_due": next_due,
        })
    return out


def next_due(config, store, now=None):
    """(source_id, next_due_date) pairs, soonest first."""
    discovered = discover_sources(config, store, now=now)
    return sorted(((d["source_id"], d["next_due"]) for d in discovered),
                  key=lambda pair: (pair[1], pair[0]))


# ---------------------------------------------------------------- run

def run_pipeline(config, store, queue, now=None):
    """Run the pipeline over every due source.

    For each due source: fetch (``check_source`` — retrieval,
    normalisation, comparison, classification and impact all happen
    there, and a changed source appends one review-queue record),
    then summarise the outcome. Sources that are not due are
    reported as skipped, not checked. Returns a run dict (see
    :func:`build_report`); it does not write the report file — the
    caller decides where the report goes.
    """
    now = now or datetime.now(timezone.utc)
    outcomes = []
    for entry in config["sources"]:
        if not monitor.is_due(entry, store, now=now):
            outcomes.append({
                "source_id": entry["source_id"],
                "checked": False,
                "reason": "not due",
            })
            continue
        record = monitor.check_source(entry, store, queue)
        outcomes.append({
            "source_id": entry["source_id"],
            "checked": True,
            "seq": record["seq"],
            "link_status": record["link_status"],
            "http_status": record["http_status"],
            "change": record["change"],
            "change_classification": record.get("change_classification"),
            "impact": record.get("impact", []),
            "retrieved_at": record["retrieved_at"],
        })
    return {
        "schema_version": PIPELINE_SCHEMA_VERSION,
        "run_at": now.isoformat(),
        "sources_configured": len(config["sources"]),
        "sources_checked": sum(1 for o in outcomes if o["checked"]),
        "sources_changed": sum(
            1 for o in outcomes if o.get("change") == "changed"),
        "sources_failed": sum(
            1 for o in outcomes
            if o.get("link_status") in ("BLOCKED", "DEAD")),
        "outcomes": outcomes,
    }


# ---------------------------------------------------------------- history

def source_history(store, source_id):
    """Ordered change history for one source.

    One entry per snapshot, oldest first: seq, retrieved_at,
    link_status, http_status, change, content_hash, classification
    (the classifier's outcome, or None), impact (requirement leads,
    or []). Raises ValueError on a bad source_id (same guard as the
    snapshot store).
    """
    monitor.validate_source_id(source_id)
    history = []
    for path in store._files(source_id):
        record = monitor._read_json_capped(path, "snapshot")
        history.append({
            "seq": record["seq"],
            "retrieved_at": record["retrieved_at"],
            "link_status": record["link_status"],
            "http_status": record["http_status"],
            "change": record["change"],
            "content_hash": record["content_hash"],
            "classification": (record.get("change_classification") or {})
            .get("classification"),
            "classification_confidence": (record.get(
                "change_classification") or {}).get("confidence"),
            "impact": record.get("impact", []),
        })
    return history


# ---------------------------------------------------------------- status

def review_status(queue):
    """Human-review state: totals and pending depth."""
    records = queue.records()
    return {
        "total": len(records),
        "pending": sum(1 for r in records if r["status"] == "pending"),
        "reviewed": sum(1 for r in records if r["status"] == "reviewed"),
        "dismissed": sum(1 for r in records if r["status"] == "dismissed"),
    }


def pipeline_status(config_path=None, snapshots_dir=None,
                    queue_path=None, now=None):
    """Live pipeline state, for the monitoring-status API endpoint.

    Reads config, review queue and the snapshot directory fresh from
    disk (no caching): sources tracked, snapshots held, queue depth,
    per-source due state, and the next due date overall. Pure reads —
    calling it never checks a source.
    """
    config_path = Path(config_path) if config_path \
        else MONITOR_DIR / "config.json"
    config = monitor.load_config(config_path)
    store = monitor.SnapshotStore(snapshots_dir)
    queue = monitor.ReviewQueue(queue_path)
    discovered = discover_sources(config, store, now=now)
    total_snapshots = sum(d["snapshots"] for d in discovered)
    due_now = [d["source_id"] for d in discovered if d["due"]]
    return {
        "schema_version": PIPELINE_SCHEMA_VERSION,
        "checked_at": _utcnow(),
        "sources_tracked": len(discovered),
        "snapshots_total": total_snapshots,
        "review_queue": review_status(queue),
        "due_now": due_now,
        "due_count": len(due_now),
        "next_due": next_due(config, store, now=now),
        "sources": discovered,
        "not_seeded": config.get("not_seeded", []),
        "note": ("The monitor never edits the datasets. A detected "
                 "change goes into the human review queue; only a "
                 "reviewer — after reading the changed source — "
                 "decides what, if anything, changes."),
    }


# ---------------------------------------------------------------- report

def build_report(run, config, store, queue, config_path=None):
    """Reproducible report for one pipeline run.

    ``run`` is the dict from :func:`run_pipeline`. The report adds
    provenance (config SHA-256, schema versions, the framework each
    checked source maps to) and the review-queue state after the
    run, and sorts every list so the document is reproducible: two
    runs over the same inputs differ only in ``run_at`` /
    ``generated_at`` and in the per-source ``retrieved_at`` stamps.
    """
    config_path = Path(config_path) if config_path \
        else MONITOR_DIR / "config.json"
    run_id = hashlib.sha256(
        (run["run_at"] + _config_sha256(config_path)).encode("utf-8")
    ).hexdigest()[:16]
    outcomes = []
    for outcome in run["outcomes"]:
        entry = dict(outcome)
        if outcome.get("checked"):
            adapter = next(
                (s["adapter"] for s in config["sources"]
                 if s["source_id"] == outcome["source_id"]), "")
            entry["framework"] = ADAPTER_FRAMEWORK.get(adapter)
        outcomes.append(entry)
    return {
        "schema_version": PIPELINE_SCHEMA_VERSION,
        "report": "crosswalk source-monitoring pipeline run",
        "run_id": run_id,
        "run_at": run["run_at"],
        "generated_at": _utcnow(),
        "provenance": {
            "config_path": str(config_path),
            "config_sha256": _config_sha256(config_path),
            "snapshot_schema_version": monitor.SCHEMA_VERSION,
            "pipeline_schema_version": PIPELINE_SCHEMA_VERSION,
            "sources_configured": run["sources_configured"],
        },
        "summary": {
            "sources_checked": run["sources_checked"],
            "sources_changed": run["sources_changed"],
            "sources_failed": run["sources_failed"],
        },
        "outcomes": outcomes,
        "review_queue": review_status(queue),
        "classifications": _classification_tally(outcomes),
    }


def _classification_tally(outcomes):
    """{classification: count} over the checked outcomes."""
    tally = {}
    for outcome in outcomes:
        classification = (outcome.get("change_classification") or {}).get(
            "classification")
        if classification:
            tally[classification] = tally.get(classification, 0) + 1
    return dict(sorted(tally.items()))


def write_report(report, path):
    """Write a report dict as deterministic JSON (sorted keys)."""
    path = Path(path)
    path.parent.mkdir(parents=True, exist_ok=True)
    with open(path, "w", encoding="utf-8") as fh:
        json.dump(report, fh, indent=2, sort_keys=True)
        fh.write("\n")
    return path
