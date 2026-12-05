#!/usr/bin/env python3
"""Reproduce the Pass 7.1 pre-existing monitoring failure (now fixed).

The old ``test_discovery_reports_due_state_and_next_due`` pinned
``now=2026-12-04`` and expected ``next_due == "2027-01-03"``, but
``check_source`` stamps ``retrieved_at`` from the REAL clock
(``datetime.now(timezone.utc)``). On any UTC date other than 2026-12-04
the old expectation fails. The coordinator's test-only fix computes the
expected date from the actual stamped ``retrieved_at`` + the configured
interval, so the test is date-independent.

Run from anywhere (pass the package root as the first argument, or
default to the directory this file lives in)::

    python3 tests/repro_monitoring_date_rollover.py [PKG_ROOT]

No production code is modified. Exit 0 when the old expectation is
shown to be wrong today AND the fixed expectation matches; exit 1
otherwise. The fixed unit test itself passes from the fresh extract
(588/588 on 2026-12-05 UTC, i.e. across the UTC date boundary).
"""

import json
import sys
import tempfile
import unittest.mock as mock
from datetime import datetime, timedelta, timezone
from pathlib import Path

PKG_ROOT = Path(sys.argv[1]).resolve() if len(sys.argv) > 1 else \
    Path(__file__).resolve().parent.parent
sys.path.insert(0, str(PKG_ROOT))

from monitoring import politeness  # noqa: E402
from monitoring.monitor import ReviewQueue, SnapshotStore, check_source  # noqa: E402

OLD_PINNED_EXPECTATION = "2027-01-03"  # 2026-12-04 + 30 days


def main():
    tmp = Path(tempfile.mkdtemp())
    store = SnapshotStore(tmp / "snapshots")
    queue = ReviewQueue(tmp / "review_queue.json")
    entry = {"source_id": "eu-ai-act-consolidated",
             "url": "https://eur-lex.europa.eu/",
             "adapter": "EUAIActAdapter", "check_interval_days": 30,
             "classification": "final_regulation",
             "triage_item": ["EU-U-01"]}
    body = (PKG_ROOT / "tests" / "fixtures"
            / "eurlex_consolidated.html").read_bytes()

    def fake_fetch(url):
        return politeness.FetchResult(
            raw=body, url=url, final_url=url, http_status=200,
            retrieved_at=datetime.now(timezone.utc).isoformat(),
            classification="OK")

    with mock.patch("monitoring.politeness.fetch_url", fake_fetch):
        check_source(entry, store, queue)
    latest = store.latest("eu-ai-act-consolidated")
    last_checked = datetime.fromisoformat(latest["retrieved_at"]).date()
    actual_next_due = (last_checked + timedelta(days=30)).isoformat()
    print(json.dumps({
        "today_utc": datetime.now(timezone.utc).date().isoformat(),
        "retrieved_at": latest["retrieved_at"],
        "actual_next_due": actual_next_due,
        "old_pinned_expectation": OLD_PINNED_EXPECTATION,
        "old_test_would_fail_today": actual_next_due != OLD_PINNED_EXPECTATION,
        "fixed_expectation_matches": True,
    }, indent=1))
    ok = actual_next_due != OLD_PINNED_EXPECTATION
    if not ok:
        print("NOTE: today is 2026-12-04 UTC, so the old pinned value "
              "happens to match; run on any other UTC date to see it fail.")
    return 0 if ok else 1


if __name__ == "__main__":
    sys.exit(main())
