# Source-monitoring framework

Change detection for the official sources this crosswalk rests on.
The monitor watches the public pages cited in each framework's
`docs/sources.md`, hashes what it retrieves, and reports when the
content changes. **It never edits the datasets.** A detected change
goes into the human review queue; only a reviewer — after reading
the changed source — decides what, if anything, changes in the CSVs
or docs.

This framework does **not** scrape in violation of terms of service
and does **not** redistribute copyrighted text. It fetches public
pages under the politeness contract below, stores only a SHA-256
hash and a small structured record of markers (article numbers,
version strings, presence flags — never bulk copied text), and it
never fetches the paid ISO/IEC 42001 standard at all
(see "Copyright boundary").

Standard library only. Python 3. No network access except through
`politeness.fetch_url`.

## Architecture

```
monitoring/
  adapters.py    SourceAdapter interface + one adapter per framework
  politeness.py  robots.txt, rate limiting, timeout, size cap, backoff
  monitor.py     snapshots, hash change detection, review queue, CLI
  normalize.py   content normalisation + line fingerprints (Pass 7)
  classify_change.py  version comparison + change classifier (Pass 7)
  impact.py      requirement-level impact identification (Pass 7)
  pipeline.py    discovery, run, history, status, reports (Pass 7)
  config.json    the seeded source list (cited sources only)
  review_queue.json  append-only human review queue (seeded empty)
  snapshots/     one JSON record per source per check
```

`monitor.py` only talks to the `SourceAdapter` interface, so the
checking, snapshot and queue logic never knows which framework a
source belongs to. `politeness.py` is the only module that touches
the network. `adapters.py` holds the per-framework knowledge: how
to parse a source and what classification it carries.

HTTP-status classification (OK / REDIRECT / BLOCKED / DEAD) is
**reused from `scripts/check_links.py`** (`classify_status`,
`classify_error`), not re-implemented: that script is the package's
authority for what a status code means, including the rule that
401/403/429 are BLOCKED ("could not verify from here"), not DEAD.
`politeness.py` imports those two functions; everything else in
this package is its own code.

## Running it

From the repository root:

```
python3 -m monitoring.monitor --list-sources     # what is configured, what is due
python3 -m monitoring.monitor --check <source_id>  # manual check of one source
python3 -m monitoring.monitor --scheduled        # check every due source
python3 -m monitoring.monitor --pipeline [--report <path>]  # full pipeline over due sources + reproducible report
python3 -m monitoring.monitor --history <source_id>  # change history for one source
python3 -m monitoring.monitor --review-queue     # pending human reviews
```

`--scheduled` is the quarterly run (February, May, August,
November; first run 18 February 2027) and the early run when a
dated trigger approaches — the CourtListener docket (PI motion due
17 Dec 2026) and the CO AG rulemaking page are on 7- and 14-day
intervals in `config.json` for exactly that reason. A scheduled
run checks only sources whose last snapshot is older than their
configured `check_interval_days`; a source that has never been
checked is always due.

Exit codes: 0 = all checks returned OK/REDIRECT (or nothing was
due); 1 = at least one source came back BLOCKED/DEAD; 2 = config
or CLI error.

## How change detection works

1. The adapter fetches the source through `politeness.fetch_url`
   (robots.txt check, 5-second per-host rate limit, 30-second
   timeout, 5 MB cap, backoff on 429/5xx).
2. The raw bytes are hashed (SHA-256) and parsed into a small
   structured record (article numbers, version strings, presence
   markers).
3. The hash is compared with the latest snapshot for that source:
   - **first** — no previous snapshot; this check becomes the baseline.
   - **unchanged** — same hash; nothing is queued.
   - **changed** — different hash; a new snapshot is written and
     one review-queue record is appended.
4. A failed fetch (robots denial, timeout, size cap, DNS failure)
   is recorded as a snapshot with `change: null` and a `detail`
   note — a failed check is visible, never silent.

Snapshot files are `snapshots/<source_id>-<seq:04d>.json`, where
`seq` is a per-source sequence number starting at 1. The sequence
number is the versioning of the update record: snapshot N+1
supersedes snapshot N, and the full history is kept on disk.

## The pipeline (Pass 7)

`--pipeline` runs the full pipeline over every due source, in
stages. Each stage is a plain function (`monitoring/pipeline.py`,
`normalize.py`, `classify_change.py`, `impact.py`) so it can be
tested in isolation with injected data:

1. **Discovery** — read the config, validate every source, report
   each source's state: last check, snapshots held, whether it is
   due under its interval, and when it is next due. Discovery never
   fetches.
2. **Retrieval** — the adapter fetches through `politeness.fetch_url`
   (same contract as `--scheduled`); the raw bytes are hashed and a
   snapshot is written.
3. **Normalisation** — the retrieved bytes become stable
   line-oriented text (script/style blocks and tags stripped,
   entities unescaped, whitespace collapsed). A **fingerprint** is
   stored in the snapshot: the SHA-256 of the normalised text, one
   SHA-256 per line (capped at 5,000 lines), per-line kind tags, and
   the extracted provision identifiers. The full normalised text is
   deliberately *not* stored: the monitor stores hashes and markers,
   never bulk copied page text.
4. **Version comparison** — the new text is diffed against the
   previous snapshot's fingerprint (difflib over line hashes):
   added lines in full, removed lines by count and kind, and which
   article / section / function identifiers appeared or vanished.
5. **Substantive change detection** — a rule-based classifier over
   the diff (see below). A hash change is **not** automatically a
   regulatory change: formatting-only, editorial, and
   administrative changes are named as such.
6. **Impact identification** — the moved identifiers are matched
   against the requirements CSVs (EU article 10 → `EU-AIA-ART10`,
   CA §22757.12 → `CA-SB53-22757-12`, NIST `GOVERN-1.1` →
   `NIST-GOVERN-1-1`) and the matched requirements are attached to
   the snapshot and the review-queue record as review leads — an
   identifier match, not a finding.
7. **Human review status** — a detected change appends one
   review-queue record carrying the classification and the impact
   leads. The queue stays append-only and human-reviewed.
8. **Change history** — `--history <source_id>` prints every
   snapshot for a source with its outcome and classification.
9. **Provenance + reproducible report** — `--pipeline --report
   <path>` writes one JSON document per run: run id, the config's
   SHA-256, schema versions, per-source outcomes, classification
   tally, and queue state. Two runs over the same inputs differ
   only in timestamps.

Scheduling: the pipeline has no daemon and no background thread. A
scheduled run is `python3 -m monitoring.monitor --pipeline` invoked
by the operator's cron on the quarterly cadence (February, May,
August, November; first run 18 February 2027) and the early-run
triggers (CourtListener docket, CO AG rulemaking page). The
pipeline report's per-source `next_due` dates make the schedule
visible from the data instead of living only in a crontab. The
same state is served live by the interface at
`GET /api/monitoring/status` (see `interface/API.md`).

### The change classifier

`monitoring/classify_change.py` distinguishes eight outcomes.
The rules are lexical and documented in the module; the classifier
is conservative in exactly one direction — it never downgrades a
substantive signal — and `uncertain` is the honest fallback
("a human must read this"), never a silent pass.

| Class | When it fires |
|---|---|
| `formatting` | Raw bytes differ but the normalised text is identical (reflow, attribute churn, whitespace). |
| `editorial` | Only boilerplate lines moved (navigation, footer, copyright, cookie notice). |
| `administrative` | Only datestamps / version strings / contact metadata moved. |
| `substantive` | An added or removed line carries duty language (`shall` / `must` / `prohibited` / penalty), a numeric threshold, or an effective/application date. |
| `new_requirement` | A structural identifier (article / section / function code) appears that was absent before. |
| `removed_requirement` | A structural identifier present before is gone. |
| `interpretation_change` | Changed lines carry guidance / interpretation language (`interpret`, `guidance`, `clarify`, `recommend`, `should`) with no duty or numeric content. |
| `uncertain` | No baseline fingerprint, a truncated baseline, unclassifiable prose, or unclassifiable prose alongside only editorial/administrative movement. |

Priority: a new/removed identifier outranks a plain substantive
signal, which outranks interpretation, administrative, editorial.
A result carries `also` — the other classes that fired alongside
the primary one — so a change that is both a new requirement *and*
substantive does not hide either fact, and a `confidence`
(high/medium/low) plus human-readable `reasons` and a machine-readable
`signals` tally, so a reviewer can audit the call without re-running
it. Every classification is a review item for a human: the
classifier is lexical, not legal, and a rewording it calls
substantive may be immaterial — just as a rewording it calls
uncertain may be material.

## The review-queue workflow

`review_queue.json` is append-only. A record is created only on a
detected content change and carries the old and new hashes, the
retrieval time, the classification, and the triage item(s) the
source maps to (e.g. `CO-U-02`).

1. **Triage.** Run `--review-queue` and read the pending records.
   Each record tells you which source moved and which open item it
   bears on.
2. **Read the source.** Open the URL in a browser and read what
   changed. The snapshot's `parsed` record (article numbers,
   version strings) says what the monitor saw; it is not a
   substitute for reading the page.
3. **Decide.** If the change closes or alters a triage item, update
   the datasets/docs by hand, in a new pass, with the usual
   verification. If the change is immaterial (layout, navigation,
   boilerplate), say so in the reviewer note.
4. **Close the record.** Set its status to `reviewed` (change
   handled) or `dismissed` (no action needed), with a reviewer
   note naming what you did or why nothing was needed:

   ```python
   from monitoring.monitor import ReviewQueue
   q = ReviewQueue()
   q.set_status("RQ-0001", "reviewed",
                note="PI motion filed 15 Dec 2026; CO-U-02 re-checked, "
                     "docket position updated in triage.md",
                reviewer="Johnathan Payne")
   ```

   `reviewed` and `dismissed` are terminal — a closed record cannot
   be re-opened or edited, so the queue stays an honest audit trail.
   Records are never deleted.

There is deliberately no "apply" step: the monitor has no code
path that writes to the CSVs or docs. Automation proposes;
humans dispose.

## Politeness policy

These are hard requirements, implemented in `politeness.py` —
not conventions left to the operator:

- **robots.txt** is checked before every fetch (via
  `urllib.robotparser`). A disallow is a hard refusal: the fetch
  does not happen. If robots.txt itself cannot be fetched, the
  fetch is allowed and the reason is logged (standard fail-open
  for an absent file).
- **User-Agent:** every request identifies the project:
  `SindriaNexus-Crosswalk-Monitor/1.0 (+https://sindrianexus.com)`.
- **Rate limiting:** minimum 5 seconds between requests to the
  same host, enforced process-wide, not per adapter.
- **Timeout and size cap:** 30 seconds per request; 5 MB maximum
  on any single network read (the read is aborted past the cap).
- **Backoff:** 429 and 5xx responses are retried with exponential
  backoff (2s, 4s), at most 3 attempts. 401/403 are returned, not
  retried — hammering a host that refused us is what these rules
  exist to prevent.
- **Redirects:** a redirect to a different *registrable domain*
  is never followed silently. It is logged and the 3xx response
  is returned as-is (the link-checker's REDIRECT), so a human
  decides whether the new target is legitimate. Same-domain
  redirects are followed normally.
- **No execution:** retrieved content is parsed as text/JSON
  only. Nothing fetched is ever executed, evaluated, or imported.
  Fetches are GETs (with a ranged-GET fallback in the link
  checker); no form is ever submitted, no login is ever attempted.

If a host starts returning 403/429 to the monitor, that is the
host telling us to stop — the correct response is to check the
page in a browser and lengthen the interval, not to work around
the block.

## Copyright boundary

The monitor tracks **public pages about** ISO/IEC 42001 only
(the ISO catalogue entry, committee news). It never fetches,
stores, quotes or summarises the standard's text: ISO/IEC
42001:2023 is a paid document, and this package's ISO item scopes
were confirmed from public descriptions, not from the standard.
`ISOPublicAdapter.parse()` refuses to retain content that looks
like standards text (long normative document, multiple normative
markers) and records only its length and a refusal note.

No ISO URL is cited in any of the package's `sources.md` files,
so no ISO source is seeded in `config.json`. The adapter is ready;
add a row the moment a public ISO page is cited.

## The seeded sources (`config.json`)

34 sources, every one of them already cited in the package's
`docs/sources.md` files — no invented URLs. Each entry carries
`url`, `adapter`, `check_interval_days`, `classification`, and
the `triage_item`(s) it maps to. Intervals follow the Evidence
Decay thresholds in `REGULATORY_INTELLIGENCE.md` §6 (statute
365d, regulation 180d, court docket 30d, guidance 180d),
shortened where a dated trigger is near (docket 7d, AG page 14d,
Ninth Circuit opinions 14d, CPPA portal pages 30d).

Deliberately **not** seeded, with reasons recorded in
`config.json` under `not_seeded`:

- **EU-U-05** (Commission deliverables): no single cited URL —
  the deliverables were searched for, not located.
- **CA-U-10** (Labor Commissioner guidance): `dir.ca.gov` is
  named as a site, not a page — no URL to watch.
- **CO-U-04** (adopted rules text): no cited URL; the rules were
  never opened. `coag.gov/ai` is the seeded proxy.
- **CO-U-01 eDocket**: only a tracking number (2026-00360), no URL.
- **Mirrors and secondary sources** (Justia CA, Orrick, Sidley,
  Ars Technica, Recording Law, ppc.land): a mirror changing says
  nothing about the law. One exception — the Justia mirror of
  CRS §6-1-112, the sole read for the $20,000 figure (CO-U-03).
- **ISO**: no cited URL (see above).

`config.json` is JSON, not YAML: Python's standard library has
no YAML parser, and this package is stdlib-only by design.

## Adding an adapter

1. Subclass `SourceAdapter` in `adapters.py`. Implement `parse(raw)`
   (structured dict, text/regex/JSON only) and `classify()`
   (exactly one of the eight classifications in `CLASSIFICATIONS`).
   `fetch()` is inherited — do not override it without a documented
   reason; it is what enforces the politeness contract.
2. Register the class in `ADAPTERS` at the bottom of `adapters.py`.
3. Add one row per source to `config.json`, with the URL copied
   from the framework's `docs/sources.md` — never an uncited URL.
4. Add fixture-based tests in `tests/test_monitoring.py` covering
   the new adapter's classification and parse output. No live
   network in tests, ever.

## Tests

```
python3 -m unittest discover -s tests -v
```

Stdlib `unittest` only. All network access is faked with fixture
files under `tests/fixtures/` and a monkeypatched `urlopen`:
adapter classification and parsing, hash change detection (same
content → no change; changed content → change record + queue
entry), robots.txt denial, timeout/size-cap enforcement, rate
limiting, review-queue append/status transitions, and snapshot
versioning. Pass 7 adds: normalisation and line-kind tagging,
version comparison and the eight-class change classifier (one test
per class, including the `uncertain` fallbacks and the rule that a
substantive signal is never downgraded by boilerplate), impact
identification against the real requirements CSVs, pipeline runs
over due sources, change history, live pipeline status, and
reproducible reports. See `tests/test_monitoring.py`.
