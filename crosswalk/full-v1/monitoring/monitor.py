"""Change detection, snapshots and the human review queue.

This module is the monitor's memory. It never touches the crosswalk
datasets: a detected change goes into the review queue, and only a
human reviewer — after reading the changed source — decides what, if
anything, changes in the CSVs or docs. There is no code path from a
snapshot or a queue record to a dataset edit.

Snapshots
---------
One JSON record per source per check, stored under
``monitoring/snapshots/<source_id>-<seq:04d>.json``:

    schema_version  snapshot format version (1)
    seq             per-source sequence number, 1-based, strictly
                    increasing — the versioning of the update record
    source_id, url, adapter, classification
    retrieved_at    ISO-8601 UTC timestamp of the fetch
    content_hash    SHA-256 hex of the raw bytes ("" when nothing was
                    retrieved)
    http_status     int, or null when no HTTP response arrived
    link_status     check_links classification: OK / REDIRECT /
                    BLOCKED / DEAD (reused, not re-implemented)
    change          "first" | "unchanged" | "changed" | null
    previous_hash   the hash this check was compared against
    final_url, detail, parsed (the adapter's structured record)

Change detection is a content-hash comparison against the latest
snapshot for that source: same hash -> "unchanged", no queue record;
different hash -> "changed", one queue record appended.

Review queue
------------
``monitoring/review_queue.json`` is append-only. A record is created
only on a detected change (or a first fetch, which is recorded as a
baseline, not a change). Records carry:

    id, created_at, source_id, url, classification, triage_item,
    previous_hash, new_hash, retrieved_at,
    status            pending | reviewed | dismissed
    reviewer_note     free text, filled in by the reviewer
    reviewed_at, reviewed_by

Status transitions are pending -> reviewed or pending -> dismissed;
reviewed/dismissed are terminal. Records are never deleted or
edited in place except for the status/note/reviewer fields — the
queue is the audit trail of what a human decided about each change.

Usage
-----
    python3 -m monitoring.monitor --scheduled
        Check every source whose last snapshot is older than its
        configured check_interval_days (or that has never been
        checked). This is the quarterly / scheduled run.
    python3 -m monitoring.monitor --pipeline [--report PATH]
        Run the full pipeline over every due source — retrieval,
        normalisation, version comparison, change classification and
        impact identification — and print a summary; with --report,
        also write the reproducible pipeline report JSON.
    python3 -m monitoring.monitor --history <source_id>
        Print the change history for one source (every snapshot, its
        outcome and its classification).
    python3 -m monitoring.monitor --check <source_id>
        Manual check of one source, regardless of interval.
    python3 -m monitoring.monitor --list-sources
        List the configured sources and their due state.
    python3 -m monitoring.monitor --review-queue
        Print pending review-queue records.

Standard library only. The only network access is the adapters'
fetch, which goes through politeness.fetch_url.
"""

import argparse
import hashlib
import json
import re
import sys
from datetime import datetime, timezone
from pathlib import Path

from . import politeness
from .adapters import CLASSIFICATIONS, build_adapter

PKG_ROOT = Path(__file__).resolve().parent.parent
MONITOR_DIR = Path(__file__).resolve().parent

SCHEMA_VERSION = 1
SNAPSHOT_DIRNAME = "snapshots"
REVIEW_QUEUE_FILENAME = "review_queue.json"
CONFIG_FILENAME = "config.json"

# A source_id is a filename stem: it must be safe to interpolate into
# ``<source_id>-<seq>.json`` and into a glob pattern. Anything else is
# a traversal / glob-injection attempt (M-3, Pass 6 security review).
SOURCE_ID_PATTERN = re.compile(r"^[A-Za-z0-9][A-Za-z0-9._-]{0,63}$")

# Local operator files are capped on read: a tampered or accidentally
# huge config / queue / snapshot must fail loudly instead of exhausting
# memory (L-5, Pass 6 security review).
MAX_LOCAL_JSON_BYTES = 5 * 1024 * 1024


def _read_json_capped(path, what):
    """Read a JSON file, refusing anything over the local size cap."""
    path = Path(path)
    if path.stat().st_size > MAX_LOCAL_JSON_BYTES:
        raise ValueError(
            f"{what} file {path} exceeds the "
            f"{MAX_LOCAL_JSON_BYTES}-byte local read cap; refusing to load it")
    with open(path, encoding="utf-8") as fh:
        return json.load(fh)


def validate_source_id(source_id):
    """Raise ValueError unless *source_id* is a safe filename stem."""
    if not isinstance(source_id, str) \
            or not SOURCE_ID_PATTERN.match(source_id):
        raise ValueError(
            f"bad source_id {source_id!r}: must match "
            f"{SOURCE_ID_PATTERN.pattern!r} (letters, digits, '.', '_' "
            f"and '-', no separators or glob characters)")


# ---------------------------------------------------------------- config

def load_config(config_path=None):
    """Load and validate ``config.json``.

    Validation failures raise ValueError with a specific message —
    a bad config must fail loudly at startup, never silently skip a
    source.
    """
    path = Path(config_path) if config_path else MONITOR_DIR / CONFIG_FILENAME
    config = _read_json_capped(path, "config")
    if config.get("version") != 1:
        raise ValueError(f"unsupported config version: {config.get('version')!r}")
    sources = config.get("sources")
    if not isinstance(sources, list) or not sources:
        raise ValueError("config has no 'sources' list")
    seen = set()
    for entry in sources:
        for key in ("source_id", "url", "adapter", "check_interval_days",
                    "classification"):
            if key not in entry:
                raise ValueError(f"source {entry.get('source_id')!r} "
                                 f"is missing {key!r}")
        # M-3: a source_id is interpolated into snapshot filenames and
        # glob patterns — it must be a safe stem before anything else.
        validate_source_id(entry["source_id"])
        if entry["source_id"] in seen:
            raise ValueError(f"duplicate source_id: {entry['source_id']!r}")
        seen.add(entry["source_id"])
        if entry["adapter"] not in ("EUAIActAdapter", "NISTAdapter",
                                    "CaliforniaAdapter", "ColoradoAdapter",
                                    "ISOPublicAdapter"):
            raise ValueError(f"unknown adapter {entry['adapter']!r} "
                             f"for source {entry['source_id']!r}")
        if entry["classification"] not in CLASSIFICATIONS:
            raise ValueError(f"unknown classification "
                             f"{entry['classification']!r} for source "
                             f"{entry['source_id']!r}")
        if not isinstance(entry["check_interval_days"], int) \
                or isinstance(entry["check_interval_days"], bool) \
                or entry["check_interval_days"] < 1:
            raise ValueError(f"bad check_interval_days for source "
                             f"{entry['source_id']!r}")
        url = entry["url"]
        if not (url.startswith("http://") or url.startswith("https://")):
            raise ValueError(f"bad url for source {entry['source_id']!r}: {url!r}")
        # M-1 (literal-only half): a private IP literal in a config URL
        # is rejected at load time. Hostnames are checked with DNS
        # resolution at fetch time (politeness.validate_public_url),
        # not here — config loading must not do network lookups.
        try:
            politeness.validate_public_url(url, resolve=False)
        except politeness.UnsafeHostError as exc:
            raise ValueError(
                f"bad url for source {entry['source_id']!r}: {exc}") from exc
    return config


def _utcnow():
    return datetime.now(timezone.utc).isoformat()


# ---------------------------------------------------------------- snapshots

class SnapshotStore:
    """Versioned snapshot records, one JSON file per source per check."""

    def __init__(self, snapshots_dir=None):
        self.dir = Path(snapshots_dir) if snapshots_dir \
            else MONITOR_DIR / SNAPSHOT_DIRNAME
        self.dir.mkdir(parents=True, exist_ok=True)

    def _files(self, source_id):
        validate_source_id(source_id)
        return sorted(self.dir.glob(f"{source_id}-*.json"))

    def latest(self, source_id):
        """Return the latest snapshot record for a source, or None."""
        files = self._files(source_id)
        if not files:
            return None
        return _read_json_capped(files[-1], "snapshot")

    def next_seq(self, source_id):
        latest = self.latest(source_id)
        return (latest["seq"] + 1) if latest else 1

    def save(self, record):
        # Belt and braces (M-3): validate again here, and resolve the
        # final path and assert it stays inside the snapshots dir —
        # a caller that bypasses load_config must not escape it.
        validate_source_id(record["source_id"])
        filename = f"{record['source_id']}-{record['seq']:04d}.json"
        path = (self.dir / filename).resolve()
        if path.parent != self.dir.resolve():
            raise ValueError(
                f"refusing to write snapshot outside {self.dir}: {path}")
        with open(path, "w", encoding="utf-8") as fh:
            json.dump(record, fh, indent=2, sort_keys=True)
            fh.write("\n")
        return path


# ---------------------------------------------------------------- review queue

class ReviewQueue:
    """Append-only human review queue (review_queue.json)."""

    def __init__(self, queue_path=None):
        self.path = Path(queue_path) if queue_path \
            else MONITOR_DIR / REVIEW_QUEUE_FILENAME
        if self.path.exists():
            data = _read_json_capped(self.path, "review queue")
        else:
            data = {"version": 1, "records": []}
        if data.get("version") != 1 or "records" not in data:
            raise ValueError(f"unrecognised review-queue file: {self.path}")
        self._data = data

    def records(self):
        return list(self._data["records"])

    def pending(self):
        return [r for r in self._data["records"] if r["status"] == "pending"]

    def append(self, record):
        """Append a record. IDs are sequential (RQ-0001, ...) and
        assigned here, never by the caller."""
        record = dict(record)
        record["id"] = f"RQ-{len(self._data['records']) + 1:04d}"
        record["status"] = "pending"
        record["reviewer_note"] = ""
        record["reviewed_at"] = None
        record["reviewed_by"] = None
        self._data["records"].append(record)
        self._save()
        return record

    def set_status(self, record_id, status, note="", reviewer=""):
        """pending -> reviewed | dismissed. Terminal states cannot
        change; anything else raises ValueError."""
        if status not in ("reviewed", "dismissed"):
            raise ValueError(f"invalid review status: {status!r}")
        for record in self._data["records"]:
            if record["id"] == record_id:
                if record["status"] != "pending":
                    raise ValueError(
                        f"record {record_id} is already "
                        f"{record['status']}; reviewed/dismissed are terminal")
                record["status"] = status
                record["reviewer_note"] = note
                record["reviewed_at"] = _utcnow()
                record["reviewed_by"] = reviewer
                self._save()
                return record
        raise KeyError(f"no review-queue record {record_id!r}")

    def _save(self):
        with open(self.path, "w", encoding="utf-8") as fh:
            json.dump(self._data, fh, indent=2, sort_keys=True)
            fh.write("\n")


# ---------------------------------------------------------------- checking

def check_source(entry, store, queue):
    """Check one configured source.

    Fetches via its adapter, hashes the content, compares against the
    latest snapshot, writes a new snapshot, and — only on a real
    content change — appends a review-queue record. Returns the
    snapshot record. Never raises for a fetch failure: failures are
    recorded as snapshots with ``change`` null and a ``detail`` note,
    so a failed check is visible instead of silent.
    """
    adapter = build_adapter(entry["adapter"], entry["source_id"],
                            entry["url"])
    previous = store.latest(entry["source_id"])
    previous_hash = previous["content_hash"] if previous else ""
    record = {
        "schema_version": SCHEMA_VERSION,
        "seq": store.next_seq(entry["source_id"]),
        "source_id": entry["source_id"],
        "url": entry["url"],
        "adapter": entry["adapter"],
        "classification": adapter.classify(),
        "retrieved_at": _utcnow(),
        "content_hash": "",
        "http_status": None,
        "link_status": "BLOCKED",
        "change": None,
        "previous_hash": previous_hash,
        "final_url": entry["url"],
        "detail": "",
        "parsed": None,
    }
    try:
        result = adapter.fetch()
    except politeness.RobotDenied as exc:
        record["detail"] = f"robots.txt disallows this fetch: {exc}"
        store.save(record)
        return record
    except politeness.SizeCapExceeded as exc:
        record["detail"] = f"size cap exceeded: {exc}"
        store.save(record)
        return record
    except Exception as exc:  # noqa: BLE001 - recorded, not raised
        record["detail"] = f"fetch failed before a response: {exc}"
        store.save(record)
        return record

    record["retrieved_at"] = result.retrieved_at
    record["http_status"] = result.http_status
    record["link_status"] = result.classification
    record["final_url"] = result.final_url
    record["detail"] = result.detail
    if result.raw:
        record["content_hash"] = hashlib.sha256(result.raw).hexdigest()
        try:
            record["parsed"] = adapter.parse(result.raw)
        except Exception as exc:  # noqa: BLE001 - parse failure is data
            record["detail"] = (record["detail"] + " | " if record["detail"] else "") \
                + f"parse failed: {exc}"
        # Pipeline stages 3-6 (Pass 7): normalise the retrieved
        # content, fingerprint it for the next comparison, and — on a
        # real content change — diff against the previous fingerprint,
        # classify the change, and name the requirements it may
        # affect. The fingerprint stores line hashes and tags, never
        # bulk copied text. Classification and impact are review
        # leads, not findings: a human reads the source before
        # anything changes in the datasets.
        from . import classify_change, impact, normalize
        normalized = normalize.normalize_content(
            result.raw, result.content_type)
        record["normalized_fingerprint"] = normalize.fingerprint(normalized)
        record["change_classification"] = None
        record["impact"] = []
        if previous is None:
            record["change"] = "first"
        elif record["content_hash"] == previous_hash:
            record["change"] = "unchanged"
        else:
            record["change"] = "changed"
            diff = classify_change.diff_fingerprints(
                previous.get("normalized_fingerprint"), normalized)
            # A diff whose normalised text is identical is the
            # "formatting" class (raw bytes moved, content did not);
            # anything else goes through the same classifier.
            record["change_classification"] = \
                classify_change.classify_change(diff)
            framework = impact.ADAPTER_FRAMEWORK.get(entry["adapter"])
            record["impact"] = impact.identify_impact(
                framework,
                diff.get("new_identifiers", {}),
                diff.get("removed_identifiers", {}))
            queue.append({
                "created_at": record["retrieved_at"],
                "source_id": entry["source_id"],
                "url": entry["url"],
                "classification": record["classification"],
                "triage_item": entry.get("triage_item", []),
                "previous_hash": previous_hash,
                "new_hash": record["content_hash"],
                "retrieved_at": record["retrieved_at"],
                "change_classification": record["change_classification"],
                "impact": record["impact"],
            })
    store.save(record)
    return record


def is_due(entry, store, now=None):
    """True if a source has never been checked, or its last snapshot
    is older than its configured check interval."""
    latest = store.latest(entry["source_id"])
    if latest is None:
        return True
    now = now or datetime.now(timezone.utc)
    last = datetime.fromisoformat(latest["retrieved_at"])
    age_days = (now - last).days
    return age_days >= entry["check_interval_days"]


def run_scheduled(config, store, queue):
    """Check every due source. Returns the list of snapshot records."""
    results = []
    for entry in config["sources"]:
        if is_due(entry, store):
            results.append(check_source(entry, store, queue))
    return results


def run_manual(config, source_id, store, queue):
    """Check one source by id, regardless of interval."""
    for entry in config["sources"]:
        if entry["source_id"] == source_id:
            return check_source(entry, store, queue)
    raise KeyError(f"no configured source {source_id!r}")


# ---------------------------------------------------------------- CLI

def main(argv=None):
    parser = argparse.ArgumentParser(
        description="Crosswalk source monitor: hash-based change "
                    "detection with a human review queue.")
    parser.add_argument("--config", default=None,
                        help="path to config.json (default: monitoring/config.json)")
    parser.add_argument("--scheduled", action="store_true",
                        help="check every source due under its check interval")
    parser.add_argument("--check", metavar="SOURCE_ID",
                        help="manually check one source, regardless of interval")
    parser.add_argument("--list-sources", action="store_true",
                        help="list configured sources and their due state")
    parser.add_argument("--review-queue", action="store_true",
                        help="print pending review-queue records")
    parser.add_argument("--pipeline", action="store_true",
                        help="run the full pipeline over every due source "
                             "(discovery, retrieval, normalisation, version "
                             "comparison, change classification, impact "
                             "identification) and print a summary")
    parser.add_argument("--report", metavar="PATH", default=None,
                        help="with --pipeline, also write the reproducible "
                             "pipeline report JSON to PATH")
    parser.add_argument("--history", metavar="SOURCE_ID", default=None,
                        help="print the change history for one source "
                             "(every snapshot, its outcome and its "
                             "classification)")
    args = parser.parse_args(argv)

    try:
        config = load_config(args.config)
    except (OSError, ValueError, json.JSONDecodeError) as exc:
        print(f"config error: {exc}", file=sys.stderr)
        return 2
    store = SnapshotStore()
    queue = ReviewQueue()

    if args.list_sources:
        for entry in config["sources"]:
            due = is_due(entry, store)
            print(f"{'DUE ' if due else '    '}{entry['source_id']:45s} "
                  f"{entry['adapter']:20s} every "
                  f"{entry['check_interval_days']:3d}d  "
                  f"{entry['classification']}")
        return 0

    if args.review_queue:
        pending = queue.pending()
        if not pending:
            print("review queue: no pending records")
            return 0
        for rec in pending:
            print(f"{rec['id']}  {rec['source_id']}  "
                  f"{rec['previous_hash'][:12]} -> {rec['new_hash'][:12]}  "
                  f"{rec['retrieved_at']}  triage: "
                  f"{', '.join(rec['triage_item'])}")
        return 0

    if args.history:
        from . import pipeline
        try:
            history = pipeline.source_history(store, args.history)
        except ValueError as exc:
            print(f"error: {exc}", file=sys.stderr)
            return 2
        if not history:
            print(f"{args.history}: no snapshots recorded")
            return 0
        for entry in history:
            cls = entry["classification"] or "-"
            conf = entry["classification_confidence"] or ""
            impact = ",".join(i["req_id"] for i in entry["impact"]) or "-"
            print(f"seq {entry['seq']:4d}  {entry['retrieved_at']}  "
                  f"{entry['link_status']:9s} "
                  f"{entry['change'] or '-':9s} {cls:22s} {conf:6s} "
                  f"impact: {impact}")
        return 0

    if args.pipeline:
        from . import pipeline
        run = pipeline.run_pipeline(config, store, queue)
        report = pipeline.build_report(run, config, store, queue,
                                       config_path=args.config)
        for outcome in run["outcomes"]:
            if not outcome["checked"]:
                print(f"{outcome['source_id']:45s} skipped (not due)")
                continue
            cls = (outcome.get("change_classification") or {}).get(
                "classification", "-")
            print(f"{outcome['source_id']:45s} "
                  f"{outcome['link_status']:9s} "
                  f"{outcome['change'] or '-':9s} {cls}")
        print(f"\npipeline run {report['run_id']}: "
              f"{run['sources_checked']} checked, "
              f"{run['sources_changed']} changed, "
              f"{run['sources_failed']} BLOCKED/DEAD; "
              f"classifications: {report['classifications'] or 'none'}; "
              f"review queue pending: "
              f"{report['review_queue']['pending']}")
        if run["sources_changed"]:
            print(f"{run['sources_changed']} change(s) appended to the "
                  f"review queue — a human must review them before any "
                  f"dataset changes.")
        if args.report:
            path = pipeline.write_report(report, args.report)
            print(f"report written to {path}")
        return 1 if run["sources_failed"] else 0

    if args.check:
        try:
            record = run_manual(config, args.check, store, queue)
        except KeyError as exc:
            print(f"error: {exc}", file=sys.stderr)
            return 2
        _print_record(record)
        return 0 if record["link_status"] in ("OK", "REDIRECT") else 1

    if args.scheduled:
        results = run_scheduled(config, store, queue)
        if not results:
            print("scheduled run: nothing due")
            return 0
        changed = [r for r in results if r["change"] == "changed"]
        failed = [r for r in results if r["link_status"] in ("BLOCKED", "DEAD")]
        for record in results:
            _print_record(record)
        print(f"\nscheduled run: {len(results)} checked, "
              f"{len(changed)} changed, {len(failed)} BLOCKED/DEAD")
        if changed:
            print(f"{len(changed)} change(s) appended to the review queue "
                  f"— a human must review them before any dataset changes.")
        return 1 if failed else 0

    parser.print_help()
    return 2


def _print_record(record):
    change = record["change"] or "-"
    print(f"{record['source_id']:45s} {record['link_status']:9s} "
          f"HTTP {record['http_status'] if record['http_status'] is not None else '-':>3}  "
          f"{change:9s} {record['content_hash'][:12] or '-':12s}"
          + (f"  {record['detail']}" if record["detail"] else ""))


if __name__ == "__main__":
    sys.exit(main())
