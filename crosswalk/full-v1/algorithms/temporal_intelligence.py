"""Algorithm 7A — Regulatory Temporal Intelligence (Pass 7.2, Phase 7a).

Problem
-------
Every other algorithm in this package reads the crosswalk as a single
snapshot: the requirements as they stand on the reference date
(2026-12-04). But requirements have a history and a future. The EU AI
Act the package maps is Regulation (EU) 2024/1689 *as amended by*
Regulation (EU) 2026/1744 (the Digital Omnibus, in force 27 July 2026):
Article 10(5) existed before that date and does not exist after it; new
prohibitions (Art. 5(1)(ba)-(bb)) and a new Article 4a exist after it
and did not exist before it. Colorado SB 24-205 never took effect — it
was repealed and replaced by SB 26-189 (signed 14 May 2026, remaining
sections effective 1 January 2027). NIST IR 8547 went from draft
(November 2024, deprecating only 112-bit sets after 2030) to final
(October 2026, deprecating all strengths after 2030 and disallowing
them after 2035). A snapshot-only crosswalk cannot answer "what was
required on 1 July 2026?", "what changes on 1 January 2027?", or "which
of our assessments were written against text that no longer exists?".
This engine answers those three questions from versioned requirement
records plus dated change events.

Formulation (deterministic, stdlib-only)
-----------------------------------------
A *version* is one dated state of one requirement (or, for standards,
one dated state of one instrument): ``req_id`` (stable identity across
versions), ``version_id``, ``text``, ``effective_from``,
``effective_to`` (None = open-ended), ``status`` and ``superseded_by``.
A *change event* is a dated, sourced transition: amendment,
repeal-and-replace, phase-in, draft-to-final, litigation stay,
withdrawal, or a new requirement. Given versions + events + a
reference date, the engine computes:

* ``classify_version`` — the state of one version at the reference
  date: CURRENTLY_REQUIRED / PREVIOUSLY_REQUIRED / SUPERSEDED /
  REPEALED / NOT_YET_EFFECTIVE / PROPOSED_NOT_EFFECTIVE / STAYED.
* ``requirement_timeline`` — the per-requirement aggregate: the
  version in force at the reference date, its predecessors, its
  dated successors, and whether a change is SCHEDULED (a successor
  version with a future effective date exists while the current
  version is still in force).
* ``as_of`` — point-in-time reconstruction: the version of every
  requirement in force on an arbitrary date, with the nearest past /
  future version named when none is in force on that date.
* ``diff_versions`` — what changed between two snapshots: added,
  removed, changed-text, changed-dates, unchanged — per requirement
  id, with the field that changed named.
* ``assessment_impact`` — for each change event, every mapping row
  (assessment) touching an affected requirement, classified REASSESS
  (text or instrument changed), REVIEW_DATES (only dates changed),
  MONITOR (change is scheduled in the future, or enforcement is
  stayed), with the reason per assessment.

The naive baseline this engine is compared against is set-difference
over requirement ids between two snapshots: it can see added and
removed requirements and nothing else. The baseline comparison in the
benchmarks (``bench_7A_temporal.json``) shows the baseline finding 0
changes across the Digital Omnibus boundary — the requirement ids are
unchanged — while this engine finds the three changed-text
requirements, the deleted Art. 10(5) duty, and the assessments that
touch them.

Prior art and originality
-------------------------
Classification: (c) adaptation of established methods. Point-in-time
reconstruction of legal text is established practice: EUR-Lex serves
consolidated versions with a "valid from / to" per version, Akoma
Ntoso models amendments as dated events, and the LRMoo / FRBRoo
temporal-version pattern (de Martim, arXiv:2506.07853, 2025) models a
norm's evolution as a chain of versioned works with event-centric
amendment records, enabling exact reconstruction of a legal text as
it existed on a specific date. Bitemporal (valid-time /
transaction-time) modelling goes back to Snodgrass & Ahn (1985). What
is original here is only the application: the version-chain +
as-of + assessment-impact construction applied to this package's own
dated data (the Omnibus amendment, the SB 26-189 repeal-and-replace,
the IR 8547 draft-to-final change), with the assessment-impact
classification (REASSESS / REVIEW_DATES / MONITOR) that ties a legal
change event to the mapping rows that must be re-checked. This is NOT
a novel algorithm in the research sense and is not claimed as one.

Inputs
------
Version dicts and change-event dicts (injected, or the package's own
timeline built by :func:`package_timeline` from the triage and
methodology documents), mapping-row dicts (the four mappings CSVs, or
injected rows), and a reference date (default 2026-12-04, the package
reference date). Version fields: ``req_id``, ``version_id``,
``framework``, ``text``, ``effective_from``, ``effective_to``,
``status``, ``superseded_by``, ``snapshot_date``, ``source_ref``,
``kind`` (``requirement`` or ``standard``). Event fields:
``event_id``, ``kind``, ``instrument``, ``date``, ``affected`` (list
of req ids), ``description``, ``source_ref``.

Outputs
-------
``run()`` returns a JSON-serialisable dict: per-requirement timeline
states at the reference date, as-of reconstructions at the two dates
either side of the Omnibus boundary (2026-07-01 and 2026-12-04), the
snapshot diff across that boundary, the assessment impact of each
package change event, and the naive-baseline comparison. Every
verdict names the version(s) and event(s) it rests on.

Assumptions and limits
-----------------------
* The package holds ONE snapshot of each requirement (the current
  consolidated text). Historical versions are reconstructed from the
  package's own dated prose (triage/methodology/source-verification
  documents), not from re-reading the pre-amendment texts: the
  pre-Omnibus versions carry the change note, not a full
  pre-amendment text. ``as_of`` before the Omnibus therefore returns
  the pre-amendment version *as described*, and says so.
* Effective dates are the dates the package records. For the EU rows
  the recorded Effective_Date is the earliest application date of
  the article, not the instrument's entry into force; the engine uses
  the event's own date (27 July 2026) for the amendment boundary,
  never the rows' application dates.
* A version with ``effective_from`` None and status ``proposed`` is
  PROPOSED_NOT_EFFECTIVE; a version with ``effective_from`` in the
  future and status ``in_effect``/``enacted`` is NOT_YET_EFFECTIVE.
  The distinction is the instrument's status, not the date.
* The engine classifies *what changed and what it touches*. It does
  not judge whether an assessment's verdict is still right after the
  change — that is a human re-read of the new text. REASSESS means
  "re-read this row", not "this row is now wrong".
* Deterministic, standard library only, no network. Output order is
  sorted by id, never input order.
"""

import csv
import json
from datetime import date
from pathlib import Path

ALGORITHM = {
    "id": "temporal-intelligence",
    "name": "Regulatory Temporal Intelligence",
    "classification": ("(c) adaptation of established methods — "
                       "LRMoo / FRBRoo temporal-version chains and "
                       "bitemporal valid-time modelling applied to this "
                       "package's own dated data; NOT a novel algorithm"),
}

# Package root is the parent of this ``algorithms/`` directory.
PKG_ROOT = Path(__file__).resolve().parent.parent

FRAMEWORK_DIRS = {"CA": "california-preview", "EU": "eu-ai-act",
                  "NIST": "nist-ai-rmf", "CO": "colorado"}
FRAMEWORK_PREFIX = {"CA": "ca", "EU": "eu", "NIST": "nist", "CO": "co"}
MAX_CSV_BYTES = 10 * 1024 * 1024

REFERENCE_DATE = date(2026, 12, 4)

# Version states (per version, at a reference date).
STATES = ("CURRENTLY_REQUIRED", "PREVIOUSLY_REQUIRED", "SUPERSEDED",
          "REPEALED", "NOT_YET_EFFECTIVE", "PROPOSED_NOT_EFFECTIVE",
          "STAYED")

# Change-event kinds.
EVENT_KINDS = ("amendment", "repeal_and_replace", "phase_in",
               "draft_to_final", "litigation_stay", "withdrawal",
               "new_requirement")

# Assessment-impact classes.
IMPACT_CLASSES = ("REASSESS", "REVIEW_DATES", "MONITOR", "NOT_AFFECTED")

# Event kinds that change requirement TEXT (re-read the row) versus
# kinds that only move dates (re-check the date) versus kinds that
# defer reassessment.
_TEXT_CHANGING_KINDS = ("amendment", "repeal_and_replace",
                        "draft_to_final", "withdrawal",
                        "new_requirement")
_DATE_ONLY_KINDS = ("phase_in",)
_DEFERRED_KINDS = ("litigation_stay",)


def parse_date(value):
    """Parse an ISO date string (or a date) to a date, or None.

    Empty strings, None and unparseable values return None — a loud
    None, never a guessed date. Callers treat None as "no date
    recorded".
    """
    if value is None:
        return None
    if isinstance(value, date):
        return value
    text = str(value).strip()
    if not text:
        return None
    try:
        year, month, day = (int(part) for part in text.split("-"))
        return date(year, month, day)
    except (ValueError, TypeError):
        return None


def classify_version(version, reference_date=None):
    """State of one version at ``reference_date`` (default 2026-12-04).

    Returns ``(state, reason)``. The state machine, in rule order:

    1. status ``stayed`` -> STAYED (a stay suspends enforcement
       regardless of dates; the stay event carries the detail).
    2. status ``repealed`` -> REPEALED (the version was repealed;
       whether it ever took effect is a separate fact in the note).
    3. status ``proposed`` / ``draft`` -> PROPOSED_NOT_EFFECTIVE
       (not law yet, whatever its dates say).
    4. ``effective_from`` in the future -> NOT_YET_EFFECTIVE
       (enacted, not yet in force).
    5. ``effective_to`` on or before the reference date ->
       SUPERSEDED when ``superseded_by`` names a successor, else
       PREVIOUSLY_REQUIRED (it was in force, its window closed).
    6. Otherwise -> CURRENTLY_REQUIRED.

    A version with no effective_from and no effective_to and status
    ``in_effect`` is CURRENTLY_REQUIRED: the package's NIST rows
    carry publication dates, not duty dates, and the engine does not
    invent an effective window for them.
    """
    ref = parse_date(reference_date) or REFERENCE_DATE
    status = (version.get("status") or "").strip().lower()
    effective_from = parse_date(version.get("effective_from"))
    effective_to = parse_date(version.get("effective_to"))
    superseded_by = (version.get("superseded_by") or "").strip()

    if status == "stayed":
        return ("STAYED",
                "status is 'stayed': enforcement is suspended "
                "regardless of the effective dates")
    if status == "repealed":
        return ("REPEALED",
                "status is 'repealed': the instrument was repealed "
                "and is no longer law")
    if status in ("proposed", "draft"):
        return ("PROPOSED_NOT_EFFECTIVE",
                "status is %r: a proposal or draft, not law yet"
                % status)
    if effective_from is not None and effective_from > ref:
        return ("NOT_YET_EFFECTIVE",
                "effective_from %s is after the reference date %s"
                % (effective_from.isoformat(), ref.isoformat()))
    if effective_to is not None and effective_to <= ref:
        if superseded_by:
            return ("SUPERSEDED",
                    "effective_to %s is on or before the reference "
                    "date and superseded_by names %s"
                    % (effective_to.isoformat(), superseded_by))
        return ("PREVIOUSLY_REQUIRED",
                "effective_to %s is on or before the reference date "
                "and no successor is named"
                % effective_to.isoformat())
    return ("CURRENTLY_REQUIRED",
            "in force at the reference date %s (effective_from %s, "
            "effective_to %s)"
            % (ref.isoformat(),
               effective_from.isoformat() if effective_from else "none",
               effective_to.isoformat() if effective_to else "none"))


def requirement_timeline(versions, req_id, reference_date=None):
    """Aggregate timeline for one requirement id at a reference date.

    Returns a dict: the requirement id, the version in force
    (``current`` — None when no version is in force), its state, the
    predecessor versions (in force earlier, now ended), the successor
    versions (dated in the future), and ``scheduled_change`` — True
    when a successor version exists with a future effective date
    while a current version is still in force. ``scheduled_change``
    is a requirement-level flag, not a version state: the duty is
    currently required AND scheduled to change.
    """
    ref = parse_date(reference_date) or REFERENCE_DATE
    mine = [v for v in (versions or []) if v.get("req_id") == req_id]
    current = None
    predecessors = []
    successors = []
    for version in mine:
        state, _ = classify_version(version, ref)
        if state == "CURRENTLY_REQUIRED":
            current = version
        elif state in ("PREVIOUSLY_REQUIRED", "SUPERSEDED", "REPEALED"):
            predecessors.append(version)
        elif state in ("NOT_YET_EFFECTIVE", "PROPOSED_NOT_EFFECTIVE"):
            successors.append(version)
        elif state == "STAYED":
            # A stayed version is in force but unenforceable: it is
            # the current version, flagged by its own state.
            current = version
    # Latest effective_from wins when several versions claim to be
    # current (defensive: the data should not do this).
    if current is None:
        currents = [v for v in mine
                    if classify_version(v, ref)[0]
                    == "CURRENTLY_REQUIRED"]
        if currents:
            current = sorted(
                currents,
                key=lambda v: (parse_date(v.get("effective_from"))
                               or date.min))[-1]
    if current is not None:
        state = classify_version(current, ref)[0]
    elif successors:
        # No version in force yet: the requirement's state is the
        # earliest successor's state (NOT_YET_EFFECTIVE or
        # PROPOSED_NOT_EFFECTIVE).
        earliest = sorted(
            successors,
            key=lambda v: (parse_date(v.get("effective_from"))
                           or date.max))[0]
        state = classify_version(earliest, ref)[0]
    elif predecessors:
        # No version in force and none coming: the requirement's
        # state is the latest predecessor's state (SUPERSEDED /
        # REPEALED / PREVIOUSLY_REQUIRED).
        latest = sorted(
            predecessors,
            key=lambda v: (parse_date(v.get("effective_to"))
                           or date.min))[-1]
        state = classify_version(latest, ref)[0]
    else:
        state = "NO_VERSIONS"
    scheduled = bool(current is not None and successors)
    return {
        "req_id": req_id,
        "state": state,
        "scheduled_change": scheduled,
        "current_version": (current or {}).get("version_id"),
        "predecessor_versions": sorted(
            v.get("version_id", "") for v in predecessors),
        "successor_versions": sorted(
            v.get("version_id", "") for v in successors),
        "version_count": len(mine),
    }


def as_of(versions, as_of_date):
    """Point-in-time reconstruction: the version of every requirement
    in force on ``as_of_date``.

    For each req id, the version whose [effective_from, effective_to)
    window contains the date wins (latest effective_from on ties).
    When no version is in force on that date, the result names the
    nearest past version (``nearest_past``) and the nearest future
    version (``nearest_future``) so the gap is explicit, never
    silently empty. A version with no effective_from is treated as
    in force from the beginning of time for this purpose; a version
    with no effective_to is open-ended. Proposed/draft versions are
    never "in force" on any date.
    """
    target = parse_date(as_of_date)
    if target is None:
        raise ValueError("as_of needs an ISO date, got %r" % (as_of_date,))
    by_req = {}
    for version in versions or []:
        by_req.setdefault(version.get("req_id"), []).append(version)
    out = {}
    for req_id in sorted(by_req):
        in_force = []
        past = []
        future = []
        for version in by_req[req_id]:
            status = (version.get("status") or "").strip().lower()
            if status in ("proposed", "draft", "repealed"):
                # A repealed version was in force only inside its
                # window; a proposal never is. Both are handled by
                # the window test below for repealed, skipped here
                # for proposed/draft.
                if status in ("proposed", "draft"):
                    future.append(version)
                    continue
            start = parse_date(version.get("effective_from")) or date.min
            end = parse_date(version.get("effective_to")) or date.max
            if start <= target < end:
                in_force.append(version)
            elif end <= target:
                past.append(version)
            else:
                future.append(version)
        if in_force:
            chosen = sorted(
                in_force,
                key=lambda v: (parse_date(v.get("effective_from"))
                               or date.min))[-1]
            out[req_id] = {
                "version_id": chosen.get("version_id"),
                "state": "IN_FORCE",
                "nearest_past": None,
                "nearest_future": None,
            }
        else:
            nearest_past = None
            if past:
                nearest_past = sorted(
                    past, key=lambda v: (parse_date(
                        v.get("effective_to")) or date.min))[-1].get(
                            "version_id")
            nearest_future = None
            if future:
                nearest_future = sorted(
                    future, key=lambda v: (parse_date(
                        v.get("effective_from")) or date.max))[0].get(
                            "version_id")
            out[req_id] = {
                "version_id": None,
                "state": "NOT_IN_FORCE",
                "nearest_past": nearest_past,
                "nearest_future": nearest_future,
            }
    return out


def diff_versions(old_versions, new_versions):
    """What changed between two snapshots (lists of version dicts).

    Compares per req id: ``added`` (id in new only), ``removed`` (id
    in old only), ``changed_text`` (same id, different ``text``),
    ``changed_dates`` (same id, same text, different effective
    window), ``unchanged`` (same id, same text, same window). A
    requirement whose text changed AND whose dates changed is listed
    under changed_text (the text change is the substantive one; the
    date change is recorded in its detail). Each entry names the
    version ids compared and the field that changed.
    """
    def by_req(versions):
        out = {}
        for version in versions or []:
            # One version per req id per snapshot: the version in
            # force at the snapshot's date, or the latest version
            # when several exist. Snapshots are single-version lists
            # in practice; this keeps the diff defined if not.
            rid = version.get("req_id")
            if rid not in out:
                out[rid] = version
            else:
                old_start = parse_date(out[rid].get("effective_from"))
                new_start = parse_date(version.get("effective_from"))
                if (new_start or date.min) > (old_start or date.min):
                    out[rid] = version
        return out

    old = by_req(old_versions)
    new = by_req(new_versions)
    added, removed, changed_text, changed_dates, unchanged = [], [], [], [], []
    for rid in sorted(set(old) | set(new)):
        if rid not in old:
            added.append({"req_id": rid,
                          "new_version": new[rid].get("version_id")})
        elif rid not in new:
            removed.append({"req_id": rid,
                            "old_version": old[rid].get("version_id")})
        else:
            o, n = old[rid], new[rid]
            if (o.get("text") or "") != (n.get("text") or ""):
                changed_text.append({
                    "req_id": rid,
                    "old_version": o.get("version_id"),
                    "new_version": n.get("version_id"),
                    "field": "text"})
            elif (parse_date(o.get("effective_from")),
                  parse_date(o.get("effective_to"))) != (
                      parse_date(n.get("effective_from")),
                      parse_date(n.get("effective_to"))):
                changed_dates.append({
                    "req_id": rid,
                    "old_version": o.get("version_id"),
                    "new_version": n.get("version_id"),
                    "field": "effective window"})
            else:
                unchanged.append({"req_id": rid,
                                  "version": n.get("version_id")})
    return {"added": added, "removed": removed,
            "changed_text": changed_text,
            "changed_dates": changed_dates, "unchanged": unchanged}


def naive_diff(old_req_ids, new_req_ids):
    """The baseline: set difference over requirement ids only.

    Returns ``{"added": [...], "removed": [...]}``. It cannot see a
    text change, a date change, or a supersession that keeps the same
    id — which is exactly the gap the temporal engine closes. Kept
    as a function (not inlined) so the baseline comparison in
    ``run()`` and in the benchmarks is computed, not asserted.
    """
    old = set(old_req_ids)
    new = set(new_req_ids)
    return {"added": sorted(new - old), "removed": sorted(old - new)}


def assessment_impact(events, mappings, reference_date=None):
    """For each change event, the assessments it touches.

    ``mappings`` are mapping-row dicts (Req_ID, Control_ID,
    Match_Strength, Date_Accessed). An assessment is affected when
    its Req_ID is in the event's ``affected`` list. Its class:

    * REASSESS — the event changes requirement text
      (amendment, repeal_and_replace, draft_to_final, withdrawal,
      new_requirement): the row must be re-read against the new
      text. The row's Date_Accessed is reported so a reader can see
      whether it predates the event.
    * REVIEW_DATES — the event only moves dates (phase_in): the
      verdict may stand, the dates must be re-checked.
    * MONITOR — the event is scheduled in the future, or enforcement
      is stayed (litigation_stay): no re-read yet, but the row is on
      a watch list with the trigger date named.
    * NOT_AFFECTED — the row's requirement is not in the event's
      affected list (reported as a count only, not per row).

    Events are reported even when they touch zero rows: a change
    with no assessments is a finding about coverage, not an error.
    """
    ref = parse_date(reference_date) or REFERENCE_DATE
    rows = list(mappings or [])
    out = []
    for event in events or []:
        kind = (event.get("kind") or "").strip()
        event_date = parse_date(event.get("date"))
        affected_ids = set(event.get("affected") or [])
        touched = []
        for row in rows:
            if row.get("Req_ID") not in affected_ids:
                continue
            if kind in _TEXT_CHANGING_KINDS:
                cls = "REASSESS"
                reason = ("event %s (%s) changes the requirement "
                          "text; row last accessed %s"
                          % (event.get("event_id"), kind,
                             row.get("Date_Accessed") or "unknown"))
            elif kind in _DATE_ONLY_KINDS:
                cls = "REVIEW_DATES"
                reason = ("event %s (%s) moves only dates; the "
                          "verdict may stand but the effective date "
                          "must be re-checked"
                          % (event.get("event_id"), kind))
            elif kind in _DEFERRED_KINDS:
                cls = "MONITOR"
                reason = ("event %s (%s): enforcement is stayed; "
                          "reassessment is deferred until the stay "
                          "lifts" % (event.get("event_id"), kind))
            else:
                cls = "MONITOR"
                reason = ("event %s (kind %s): unclassified event "
                          "kind, watch-listed rather than silently "
                          "ignored" % (event.get("event_id"), kind))
            if event_date is not None and event_date > ref \
                    and cls == "REASSESS":
                # A text change scheduled in the future is not a
                # re-read today: it is a scheduled change to watch.
                cls = "MONITOR"
                reason = ("event %s (%s) is scheduled for %s, after "
                          "the reference date: watch, do not re-read "
                          "yet" % (event.get("event_id"), kind,
                                   event_date.isoformat()))
            touched.append({
                "row_id": "%s x %s" % (row.get("Req_ID", ""),
                                       row.get("Control_ID", "")),
                "req_id": row.get("Req_ID", ""),
                "control_id": row.get("Control_ID", ""),
                "class": cls,
                "reason": reason,
            })
        touched.sort(key=lambda t: (t["req_id"], t["control_id"]))
        counts = {}
        for item in touched:
            counts[item["class"]] = counts.get(item["class"], 0) + 1
        out.append({
            "event_id": event.get("event_id"),
            "kind": kind,
            "instrument": event.get("instrument"),
            "date": event.get("date"),
            "affected_requirements": sorted(affected_ids),
            "assessments_touched": len(touched),
            "counts_by_class": counts,
            "assessments": touched,
        })
    return out


# ------------------------------------------------- package's own timeline
# The package's own dated data, transcribed from its documents
# (provenance in each entry's ``source_ref``). These are the three
# historical transitions the directive names. The pre-change versions
# carry the change note, not a full pre-change text: the package
# holds one snapshot per requirement (the current consolidated text),
# so a full pre-amendment text is not available to transcribe. The
# engine says so wherever a pre-change version is used.
#
# EU: Regulation (EU) 2024/1689 as amended by Regulation (EU)
# 2026/1744 (Digital Omnibus, OJ L 24 July 2026; entry into force
# 27 July 2026). Source: eu-ai-act/docs/sources.md (consolidated
# text CELEX 02024R1689-20260727; Omnibus OJ text) and
# eu-ai-act/docs/triage.md (ART10: "Former Art. 10(5) was deleted
# by the Omnibus — do not rely on pre-Omnibus summaries of it";
# Art. 4a inserted by the Omnibus; new Art. 5(1)(ba)-(bb)).
# CO: SB 24-205 repealed and replaced by SB 26-189 (signed
# 14 May 2026; remaining sections effective 1 January 2027; SB
# 24-205 never took effect). Source: colorado/README.md,
# colorado/docs/triage.md. Enforcement stayed: X. AI LLC v. Weiser,
# 27 April 2026 minute order (CO-U-05).
# PQC: NIST IR 8547 draft (Nov 2024) -> final (Oct 2026; day
# 27 Oct 2026 secondary-corroborated, primary page gives month
# only). Draft deprecated only 112-bit sets after 2030; final
# deprecates all strengths after 2030 and disallows after 2035.
# Source: pqc/standards/SOURCE_RESEARCH_CATALOGUE.md.

PACKAGE_EVENTS = [
    {
        "event_id": "EU-OMNIBUS-2026-1744",
        "kind": "amendment",
        "instrument": "Regulation (EU) 2026/1744 (Digital Omnibus)",
        "date": "2026-07-27",
        "affected": ["EU-AIA-ART5", "EU-AIA-ART6", "EU-AIA-ART10"],
        "description": ("Amends Regulation (EU) 2024/1689: new Art. "
                        "5(1)(ba)-(bb) prohibitions and Art. 5(1a)-(1b); "
                        "new Art. 6(1a)-(1c); new Art. 4a (special-"
                        "category processing for bias detection); "
                        "former Art. 10(5) deleted; Art. 113(3)(a) and "
                        "(c) dates changed."),
        "source_ref": ("eu-ai-act/docs/sources.md; "
                       "eu-ai-act/docs/triage.md"),
    },
    {
        "event_id": "CO-SB26189-REPEAL-REPLACE",
        "kind": "repeal_and_replace",
        "instrument": "Colorado SB 26-189",
        "date": "2026-05-14",
        "affected": ["CO-SB26189-1701", "CO-SB26189-1702",
                     "CO-SB26189-1703", "CO-SB26189-1704",
                     "CO-SB26189-1705", "CO-SB26189-1706"],
        "description": ("SB 26-189 repeals and reenacts part 17 of "
                        "article 1 of title 6, Colorado Revised "
                        "Statutes (SB 24-205), replacing it. SB 24-205 "
                        "never took effect."),
        "source_ref": ("colorado/README.md; "
                       "colorado/docs/triage.md"),
    },
    {
        "event_id": "CO-ENFORCEMENT-STAY",
        "kind": "litigation_stay",
        "instrument": "X. AI LLC v. Weiser, 27 Apr 2026 minute order",
        "date": "2026-04-27",
        "affected": ["CO-SB26189-1701", "CO-SB26189-1702",
                     "CO-SB26189-1703", "CO-SB26189-1704",
                     "CO-SB26189-1705", "CO-SB26189-1706"],
        "description": ("Court order bars enforcement of SB 24-205 or "
                        "any legislation amending SB 24-205 (including "
                        "SB 26-189 as replacement legislation) until "
                        "rulemaking completes and the court rules."),
        "source_ref": "colorado/docs/triage.md (CO-U-05)",
    },
    {
        "event_id": "NIST-IR8547-FINAL",
        "kind": "draft_to_final",
        "instrument": "NIST IR 8547",
        "date": "2026-10-27",
        "affected": ["IR-8547"],
        "description": ("Final IR 8547 (Oct 2026) broadens the draft "
                        "(Nov 2024): the draft deprecated only 112-bit "
                        "sets after 2030; the final deprecates "
                        "quantum-vulnerable public-key algorithms at "
                        "every approved security strength after 2030 "
                        "and disallows them after 2035. The day "
                        "(27 Oct 2026) is secondary-corroborated; the "
                        "primary CSRC page gives the month only."),
        "source_ref": ("pqc/standards/SOURCE_RESEARCH_CATALOGUE.md"),
    },
    {
        "event_id": "CO-EFF-2027",
        "kind": "phase_in",
        "instrument": "Colorado SB 26-189 remaining sections",
        "date": "2027-01-01",
        "affected": ["CO-SB26189-1701", "CO-SB26189-1702",
                     "CO-SB26189-1703", "CO-SB26189-1704",
                     "CO-SB26189-1705", "CO-SB26189-1706"],
        "description": ("Remaining sections of SB 26-189 take effect "
                        "1 January 2027 (the deployer-disclosure, "
                        "consumer-rights and AG-enforcement sections "
                        "took effect on signing, 14 May 2026)."),
        "source_ref": "colorado/README.md",
    },
    {
        "event_id": "EU-ANNEX-III-2027",
        "kind": "phase_in",
        "instrument": "EU AI Act Annex III application date",
        "date": "2027-12-02",
        "affected": ["EU-AIA-ART6", "EU-AIA-ART9", "EU-AIA-ART10",
                     "EU-AIA-ART11", "EU-AIA-ART12", "EU-AIA-ART13",
                     "EU-AIA-ART14", "EU-AIA-ART15", "EU-AIA-ART17",
                     "EU-AIA-ART20", "EU-AIA-ART26", "EU-AIA-ART27",
                     "EU-AIA-ART43", "EU-AIA-ART72"],
        "description": ("High-risk system duties (Arts. 9-15, 17, 20, "
                        "26-27, 43, 72 and the Art. 6 classification) "
                        "apply from 2 December 2027."),
        "source_ref": "eu-ai-act/data/eu_requirements.csv",
    },
]


def _version(req_id, version_id, framework, text, effective_from,
             effective_to, status, superseded_by, source_ref, kind,
             snapshot_date="2026-12-04", applies_from=None):
    version = {"req_id": req_id, "version_id": version_id,
               "framework": framework, "text": text,
               "effective_from": effective_from,
               "effective_to": effective_to, "status": status,
               "superseded_by": superseded_by,
               "snapshot_date": snapshot_date, "source_ref": source_ref,
               "kind": kind}
    if applies_from is not None:
        version["applies_from"] = applies_from
    return version


# The EU AI Act entered into force 1 August 2024; the Digital
# Omnibus amendments entered into force 27 July 2026.
EU_AIA_EIF = "2024-08-01"
EU_OMNIBUS_EIF = "2026-07-27"
# The three requirements the Omnibus textually amends (PACKAGE_EVENTS).
OMNIBUS_AFFECTED = ("EU-AIA-ART5", "EU-AIA-ART6", "EU-AIA-ART10")


def package_versions(requirement_rows=None):
    """The package's own version chain.

    ``requirement_rows``: the 101 requirement rows from the CSVs
    (loaded from disk when omitted). The current version of every
    requirement is the row as recorded. Three requirements carry a
    pre-Omnibus predecessor version (EU-AIA-ART5/ART6/ART10), the
    six Colorado requirements carry a repealed SB 24-205
    predecessor, and IR 8547 carries a draft predecessor. Pre-change
    versions carry the change note as their text, flagged in the
    source_ref — the package holds no full pre-change text.

    The current version's ``effective_from`` is the INSTRUMENT's
    entry into force, not the duty's application date: the CSV
    ``Effective_Date`` means something different per framework
    (REGULATORY_INTELLIGENCE.md §5 — for the EU it is the earliest
    application date of an article of a regulation already in
    force). So EU current versions start at the AI Act's entry into
    force (2024-08-01), or at the Omnibus entry into force
    (2026-07-27) for the three amended articles; every other
    framework's current version starts at its CSV Effective_Date,
    which for CA/CO/NIST is the duty's effective date. The CSV
    Effective_Date is preserved on every current version as
    ``applies_from`` so the duty-application date is never lost.
    A CSV Status of "Not yet in effect" (the six Colorado rows)
    maps to status ``not_yet_effective``; "Phased" and "Amended"
    are in-force instruments whose duties apply later, so they map
    to ``in_effect`` with the future application date in
    ``applies_from``.
    """
    if requirement_rows is None:
        requirement_rows = _load_real_requirements(PKG_ROOT)
    versions = []
    for row in requirement_rows:
        rid = row.get("Req_ID", "")
        fw = row.get("framework", "")
        csv_status = (row.get("Status") or "").strip()
        if csv_status == "Not yet in effect":
            status = "not_yet_effective"
        else:
            status = "in_effect"
        if fw == "EU":
            effective_from = (EU_OMNIBUS_EIF if rid in OMNIBUS_AFFECTED
                              else EU_AIA_EIF)
        else:
            effective_from = row.get("Effective_Date") or None
        versions.append(_version(
            rid, "%s@current" % rid, fw,
            row.get("Plain_Summary", ""),
            effective_from, None, status, "",
            "requirements CSV (current snapshot)",
            "requirement",
            snapshot_date=row.get("Snapshot_Date") or "2026-12-04",
            applies_from=row.get("Effective_Date") or None))
    # Pre-Omnibus predecessors (change notes, not full texts).
    versions.append(_version(
        "EU-AIA-ART5", "EU-AIA-ART5@v2024-pre-omnibus", "EU",
        "PRE-OMNIBUS NOTE: Art. 5 prohibitions before Regulation (EU) "
        "2026/1744 — no Art. 5(1)(ba)-(bb) prohibitions and no Art. "
        "5(1a)-(1b). Full pre-amendment text not held by the package.",
        "2024-08-01", "2026-07-27", "superseded",
        "EU-AIA-ART5@current",
        "eu-ai-act/docs/triage.md; eu-ai-act/docs/sources.md",
        "requirement"))
    versions.append(_version(
        "EU-AIA-ART6", "EU-AIA-ART6@v2024-pre-omnibus", "EU",
        "PRE-OMNIBUS NOTE: Art. 6 classification before Regulation "
        "(EU) 2026/1744 — no Art. 6(1a)-(1c). Full pre-amendment text "
        "not held by the package.",
        "2024-08-01", "2026-07-27", "superseded",
        "EU-AIA-ART6@current",
        "eu-ai-act/docs/triage.md; eu-ai-act/docs/sources.md",
        "requirement"))
    versions.append(_version(
        "EU-AIA-ART10", "EU-AIA-ART10@v2024-pre-omnibus", "EU",
        "PRE-OMNIBUS NOTE: Art. 10 before Regulation (EU) 2026/1744 "
        "— former Art. 10(5) in force, no Art. 4a legal basis for "
        "special-category processing for bias detection. Full "
        "pre-amendment text not held by the package.",
        "2024-08-01", "2026-07-27", "superseded",
        "EU-AIA-ART10@current",
        "eu-ai-act/docs/triage.md (ART10 row)",
        "requirement"))
    # SB 24-205 predecessors: repealed, never took effect.
    for rid in ("CO-SB26189-1701", "CO-SB26189-1702", "CO-SB26189-1703",
                "CO-SB26189-1704", "CO-SB26189-1705", "CO-SB26189-1706"):
        versions.append(_version(
            rid, "%s@sb24-205" % rid, "CO",
            "PRE-REPEAL NOTE: the SB 24-205 predecessor of this "
            "requirement. SB 24-205 never took effect; it was repealed "
            "and replaced by SB 26-189 (signed 14 May 2026). Full "
            "SB 24-205 text not held by the package.",
            None, "2026-05-14", "repealed", "%s@current" % rid,
            "colorado/README.md; colorado/docs/triage.md",
            "requirement"))
    # IR 8547 draft -> final (a standard, not a requirement).
    versions.append(_version(
        "IR-8547", "IR-8547@draft-2024-11", "NIST",
        "DRAFT NOTE (Nov 2024): IR 8547 draft deprecated only 112-bit "
        "sets after 2030.",
        "2024-11-01", "2026-10-27", "superseded", "IR-8547@final-2026-10",
        "pqc/standards/SOURCE_RESEARCH_CATALOGUE.md", "standard"))
    versions.append(_version(
        "IR-8547", "IR-8547@final-2026-10", "NIST",
        "FINAL (Oct 2026): IR 8547 deprecates quantum-vulnerable "
        "public-key algorithms at every approved security strength "
        "after 2030 and disallows them after 2035; names ML-KEM-768 "
        "as the recommended default parameter set.",
        "2026-10-27", None, "in_effect", "",
        "pqc/standards/SOURCE_RESEARCH_CATALOGUE.md", "standard"))
    return versions


def package_timeline():
    """(versions, events) for the package's own dated data."""
    return package_versions(), list(PACKAGE_EVENTS)


def _load_real_mappings(pkg_root):
    """All four mappings CSVs as row dicts (package data)."""
    rows = []
    for fw, directory in FRAMEWORK_DIRS.items():
        path = Path(pkg_root) / directory / "data" / (
            FRAMEWORK_PREFIX[fw] + "_mappings.csv")
        if path.stat().st_size > MAX_CSV_BYTES:
            raise ValueError(
                "%s: exceeds the %d-byte CSV size cap; refusing to load it"
                % (path, MAX_CSV_BYTES))
        with open(path, newline="", encoding="utf-8") as fh:
            for row in csv.DictReader(fh):
                row["framework"] = fw
                rows.append(row)
    return rows


def _load_real_requirements(pkg_root):
    """All four requirements CSVs as row dicts (package data)."""
    rows = []
    for fw, directory in FRAMEWORK_DIRS.items():
        path = Path(pkg_root) / directory / "data" / (
            FRAMEWORK_PREFIX[fw] + "_requirements.csv")
        if path.stat().st_size > MAX_CSV_BYTES:
            raise ValueError(
                "%s: exceeds the %d-byte CSV size cap; refusing to load it"
                % (path, MAX_CSV_BYTES))
        with open(path, newline="", encoding="utf-8") as fh:
            for row in csv.DictReader(fh):
                row["framework"] = fw
                rows.append(row)
    return rows


def run(versions=None, events=None, mappings=None, reference_date=None,
        pkg_root=None, **kwargs):
    """Run Temporal Intelligence.

    Injected ``versions`` / ``events`` / ``mappings`` override the
    package data (benchmarks / tests). When omitted, the package's
    own timeline (``package_timeline()``) and the four real mappings
    CSVs are used. Returns a JSON-serialisable dict: per-requirement
    timeline states at the reference date, as-of reconstructions at
    2026-07-01 (pre-Omnibus) and at the reference date, the snapshot
    diff across the Omnibus boundary, the assessment impact of every
    package change event, and the naive-baseline comparison.
    """
    ref = parse_date(reference_date) or REFERENCE_DATE
    root = Path(pkg_root) if pkg_root is not None else PKG_ROOT
    if versions is None or events is None:
        pkg_versions, pkg_events = package_timeline()
        versions = pkg_versions if versions is None else versions
        events = pkg_events if events is None else events
    else:
        versions = list(versions)
        events = list(events)
    if mappings is None:
        mappings = _load_real_mappings(root)
    else:
        mappings = list(mappings)

    req_ids = sorted({v.get("req_id") for v in versions})
    timelines = {rid: requirement_timeline(versions, rid, ref)
                 for rid in req_ids}
    states = {}
    for timeline in timelines.values():
        states[timeline["state"]] = states.get(timeline["state"], 0) + 1
    scheduled = sorted(rid for rid, t in timelines.items()
                       if t["scheduled_change"])

    # As-of either side of the Omnibus boundary (27 July 2026).
    as_of_pre = as_of(versions, date(2026, 7, 1))
    as_of_post = as_of(versions, ref)

    # Snapshot diff across the Omnibus boundary: pre-Omnibus versions
    # (effective_to 2026-07-27) versus current versions.
    pre_versions = [v for v in versions
                    if parse_date(v.get("effective_to")) == date(2026, 7, 27)
                    or (v.get("req_id") in
                        ("EU-AIA-ART5", "EU-AIA-ART6", "EU-AIA-ART10")
                        and v.get("version_id", "").endswith(
                            "pre-omnibus"))]
    pre_by_req = {}
    for version in pre_versions:
        pre_by_req[version["req_id"]] = version
    current_by_req = {}
    for version in versions:
        if version.get("version_id", "").endswith("@current"):
            current_by_req[version["req_id"]] = version
    # The diff is over the three Omnibus-affected requirements only:
    # the pre snapshot holds their pre-Omnibus versions, the post
    # snapshot their current versions. The naive baseline compares
    # the SAME two snapshots (same three ids), so its 0 is a genuine
    # miss, not a scope artefact.
    diff = diff_versions(
        [pre_by_req[r] for r in sorted(pre_by_req)],
        [current_by_req[r] for r in sorted(pre_by_req)
         if r in current_by_req])
    naive = naive_diff(sorted(pre_by_req),
                       sorted(r for r in pre_by_req
                              if r in current_by_req))

    impact = assessment_impact(events, mappings, ref)

    return {
        "algorithm": ALGORITHM["name"],
        "classification": ALGORITHM["classification"],
        "reference_date": ref.isoformat(),
        "requirements_scored": len(req_ids),
        "counts_by_state": states,
        "scheduled_change_requirements": scheduled,
        "timelines": timelines,
        "as_of_2026_07_01": as_of_pre,
        "as_of_reference_date": as_of_post,
        "omnibus_diff": diff,
        "naive_baseline_diff": naive,
        "baseline_comparison": {
            "naive_changes_found": (len(naive["added"])
                                    + len(naive["removed"])),
            "temporal_changes_found": (len(diff["changed_text"])
                                       + len(diff["changed_dates"])
                                       + len(diff["added"])
                                       + len(diff["removed"])),
            "note": ("The naive set-difference baseline finds 0 "
                     "changes across the Omnibus boundary (the "
                     "requirement ids are unchanged); the temporal "
                     "engine finds the changed-text requirements and "
                     "the deleted Art. 10(5) duty."),
        },
        "assessment_impact": impact,
        "note": ("Pre-change versions carry change notes, not full "
                 "pre-change texts: the package holds one snapshot "
                 "per requirement. REASSESS means 're-read this row "
                 "against the new text', not 'this row is now wrong'."),
    }


if __name__ == "__main__":
    import sys
    result = run(pkg_root=Path(sys.argv[1]) if len(sys.argv) > 1 else None)
    print(json.dumps(result, indent=2))
