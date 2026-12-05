# PQC Source Monitoring Framework (Pass 7.1, Workstream A)

> **NOT YET ATTORNEY-REVIEWED.** This is a public crosswalk, not legal advice.
> Reference date: 2026-12-04.

## 1. Purpose

The PQC standards and regulatory landscape moves on dated
schedules: FIPS 206 is a draft awaiting finalisation, HQC's standard
is projected for 2027, IR 8547's deprecation clock runs to 2030 and
2035, CNSA 2.0's acquisition gate opens 1 January 2027. A crosswalk
that cites these sources goes stale silently unless somebody watches
them. This framework is the watch: what is watched, how often, what
counts as a change, and — most importantly — what happens next.
It is config + process, not a running service: no snapshots exist
yet and no cron is installed, exactly as the Pass 7 monitoring
pipeline was delivered (built and tested, not operational).

## 2. The governing rule

**Every source change triggers a review of potentially affected
mappings. No verified mapping is ever changed automatically merely
because a new document appears.**

A detected change starts a review, it does not finish one. The
review requires three things before any mapping moves:

1. **Provenance** — the new document is identified (publisher,
   title, version, date, URL) and the old snapshot it replaces is
   named.
2. **Comparison** — the old and new texts are diffed (the Pass 7
   `monitoring/classify_change.py` classifier's classes apply:
   formatting / editorial / administrative / substantive / new /
   removed requirement / interpretation change / uncertain), and the
   affected requirement/category ids are listed.
3. **Review status** — a human records the decision (mapping
   unchanged / mapping updated / mapping held for expert review) in
   the review queue, with the reviewer and date. The queue is
   append-only, as in `monitoring/monitor.py`.

A change classified `formatting` or `editorial` never touches a
mapping. A change classified `uncertain` is treated as substantive
until a human says otherwise. The December 2026 lattice-cryptography
disclosures — which prompted the NSA's 2 December 2026 advisory
while the agencies simultaneously said they "do not present an
immediate and widespread threat" — are the standing example of why
this rule exists: a alarming-sounding event that does not, by
itself, change any algorithm's status or any mapping's verdict.

## 3. Coverage (the watchlist)

`watchlist.csv` (16 rows) covers every category the directive
requires. Columns: `source_id, source_name, source_url,
check_cadence, last_checked, change_trigger, review_workflow,
owner_role`.

| # | Category (directive §14) | Watchlist rows |
|---|---|---|
| 1 | New FIPS publications | `nist-fips-203-204-205`, `nist-fips-206-draft` |
| 2 | NIST IR revisions | `nist-ir-8547` |
| 3 | NIST SP revisions | `nist-sp-800-208` |
| 4 | Algorithm standardization changes | `nist-pqc-project`, `nist-hqc-selection` |
| 5 | NIST deprecation announcements | `nist-ir-8547` (2030/2035 schedule) |
| 6 | NSA CNSA updates | `nsa-cnsa-2-0`, `nsa-pqc-advisory-2026-12-02` |
| 7 | CISA guidance | `cisa-pqc-list` |
| 8 | European Commission roadmap updates | `ec-pqc-roadmap` |
| 9 | ENISA publications | `enisa-pqc` |
| 10 | ISO/IEC PQC developments | `iso-iec-pqc` |
| 11 | ETSI publications | `etsi-qsc` |
| 12 | IETF RFCs/drafts | `ietf-pqc` |
| 13 | Relevant jurisdictional regulatory changes | `uk-ncsc-pqc`, `omb-eo-pqc` |

Cadences follow the Pass 7 convention (check intervals inside the
Evidence Decay thresholds, shortened where a dated trigger is
near): 14 days for FIPS 206 (final expected late 2026 or early
2027 — the trigger is near), 30 days for live standardisation and
transition documents, 90 days for roadmaps and guidance, quarterly
manual checks for sources whose URL is not yet seeded. The NSA
advisory row is checked every 7 days *until its text is verified
on an NSA source* — secondary reporting (which is all this pass
has for PP-26-4956) is not a basis for action, and the row's
`review_workflow` is `verify-text-first` for exactly that reason.

## 4. Seeded vs unseeded rows (honest inventory)

Fifteen rows carry verified URLs (checked live 2026-12-04): the
NIST PQC project page, the FIPS 203/204/205 announcement, the HQC
selection announcement, IR 8547 final, the CNSA 2.0 FAQ PDF, the
IETF TLS ML-KEM datatracker page, and — seeded in the Pass 7.1
assembly — the CSRC stateful hash-based signatures project page
(SP 800-208), the NSA advisory PDF, the EUR-Lex page for
Commission Recommendation (EU) 2024/1101 (EU PQC roadmap),
ENISA's PQC publication page, the ISO/IEC JTC 1/SC 27 WG 2
committee page (no ISO/IEC PQC standard is published yet; the row
tracks committee work), the ETSI QSC launch page, the NCSC PQC
migration timeline PDF, and OMB memorandum M-26-15. One row is
`PENDING`: `cisa-pqc-list` (CISA's "Product Categories for
Technologies That Use Post-Quantum Cryptography Standards",
published 23 Jan 2026 per CISA). Its `source_url` is the literal
string `PENDING`, not a guessed URL: the document's existence and
content are corroborated by secondary sources and a full-text
mirror, but no canonical cisa.gov URL was located in two searches
(2026-12-04). Re-check by opening cisa.gov directly. This follows
the Pass 7 `monitoring/config.json` precedent, which carries an
explicit `not_seeded` list for sources with no cited URL (EU
Commission deliverables, Labor Commissioner guidance, 4 CCR 904-6
text) rather than inventing one.

A `PENDING` row is seeded by Workstream R (or the operator) when
the authoritative URL is confirmed by reading the source: the row's
`source_url` is filled in, `last_checked` is set to the check date,
and the seeding is recorded in the review queue. Until then the row
is a manual check, not a monitored source, and the framework says
so — a watchlist that pretends to watch a URL it does not have is
worse than an honest gap. Known seeding leads recorded here so the
work is not re-done: CISA's quantum landing page is named in
secondary reporting as `cisa.gov/quantum` (confirm live before
seeding); the EU roadmap, UK timelines, and EO 14412 / OMB M-26-15
leads from the original build are now resolved (see the seeded rows
above).

## 5. Reuse of the Pass 7 monitoring pipeline

Where reuse was feasible, this framework reuses the Pass 7
conventions exactly:

* **Config shape.** `watchlist.csv` mirrors `monitoring/config.json`'s
  source records (`source_id`, `source_url`, check interval,
  classification, triage linkage) in CSV form, because a watchlist
  is edited by humans and CSV diffs cleanly. The `change_trigger`
  column plays the role of config.json's `notes` + `triage_item`.
* **Politeness and safety.** Any future fetcher must go through
  `monitoring/politeness.py` (timeouts, byte caps, SSRF validation,
  backoff) — the Pass 7 limits are not re-litigated here.
* **Change classification.** The `monitoring/classify_change.py`
  eight-class classifier (formatting / editorial / administrative /
  substantive / new / removed requirement / interpretation change /
  uncertain) is the classifier for PQC source changes too; no second
  classifier is invented.
* **Impact and review.** `monitoring/impact.py`'s identifier
  matching and `monitoring/monitor.py`'s append-only review queue
  are the impact and review mechanisms; a PQC change appends a
  queue record carrying the classification and the impact leads,
  exactly as the pipeline does.
* **Provenance and reporting.** `monitoring/pipeline.py`'s report
  shape (run id, config SHA-256, schema versions, per-source
  outcomes, queue depth) is the report shape for a PQC monitoring
  run.

Where reuse was NOT feasible, and why:

* **No PQC adapter exists.** The Pass 7 adapters
  (`monitoring/adapters.py`: California, Colorado, EU AI Act, NIST
  AI RMF, ISO public) are framework-specific parsers: each knows
  how to extract provision identifiers from its own source's HTML.
  No adapter knows how to read a FIPS PDF, a NIST project page, or
  an NSA FAQ, and writing one is a Workstream R + implementation
  task, not a config task. Until a `PQCAdapter` exists, PQC source
  checks are manual (read the page, diff against the snapshot) and
  the pipeline's retrieval stage is not invoked for PQC sources.
  This framework therefore ships as config + process, and the
  adapter is recorded as an open item (§7), not silently assumed.
* **No snapshots exist.** The Pass 7 pipeline's snapshot store is
  empty (0 snapshots) and this framework adds none: a snapshot is
  only meaningful once its source is seeded and its adapter (or
  manual procedure) exists. The first real PQC snapshot is an
  operator step, as the Pass 7 pipeline's first snapshot was.
* **No cron is installed.** Scheduling is cron-based by design
  (Pass 7 README); the cadences in `watchlist.csv` are the schedule
  specification, and installing the cron is an operator step.

## 6. Change triggers, per source (summary)

* **FIPS 203/204/205:** amendment, errata, or a FIPS 140
  validation change that alters what "final" means in practice.
* **FIPS 206:** initial public draft release; final publication
  (reclassifies FN-DSA from `draft` to `final` in the fragment and
  in capability G — a mapping-affecting event, not a formality).
* **HQC:** draft FIPS publication; FIPS number assignment; final
  publication (2027 projection).
* **IR 8547:** revision, successor document (e.g. the SP 800-131A
  revision), or any change to the 2030/2035 schedule.
* **SP 800-208:** revision affecting LMS/XMSS parameter sets.
* **CNSA 2.0:** new FAQ version; any change to approved algorithms,
  parameter sets (ML-KEM-1024 / ML-DSA-87), or dates (1 Jan 2027
  acquisition gate, 31 Dec 2030 phase-out, 31 Dec 2031 mandate).
* **NSA advisory (2 Dec 2026):** text verification first; then any
  algorithm or timeline change it contains.
* **CISA list:** publication or update of the product-category list
  (feeds capability H when supplier data exists).
* **EC roadmap / ENISA / ISO/IEC / ETSI / IETF / UK NCSC / EO-OMB:**
  as listed in `watchlist.csv`'s `change_trigger` column.

## 7. Open items

1. **PQC adapter.** No `monitoring/adapters.py` adapter reads PQC
   sources. Manual checks until one is written (Workstream R +
   implementation).
2. **Nine unseeded rows.** Seed each URL by reading the source
   (§4); do not guess URLs.
3. **No snapshots, no cron.** First snapshot + cron installation
   are operator steps, as in Pass 7.
4. **NSA advisory verification.** PP-26-4956 (2 Dec 2026) rests on
   secondary reporting in this pass; verify the text on an NSA
   source before acting on it, and record the verification.
5. **CNSA 2.0 FAQ v2.2 vs v2.1.** The fragment cites v2.2 (October
   2026); if a v2.3 appears, the CNSA node and the APPROVES/EXCLUDES
   edges need a review, not a silent update.
