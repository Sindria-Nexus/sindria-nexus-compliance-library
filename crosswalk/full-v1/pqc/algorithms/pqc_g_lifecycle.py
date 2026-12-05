"""Capability G prototype — Algorithm Lifecycle Intelligence.

Problem (see pqc/algorithms/CAPABILITY_SPECIFICATIONS.md §G): the
PQC standards landscape moves — drafts become finals, finals get
superseded, guidance deprecates whole algorithm families on dated
schedules. A crosswalk that cites a standard must know, for each
standard, what lifecycle state it is in, how long it has been there,
and what transitions are dated next. This capability is the
state machine over the source catalogue's status/date fields.

Method: a deterministic finite-state classification plus
date arithmetic. Canonical states, in lifecycle order::

    proposed -> selected -> draft -> final -> deprecated -> disallowed
                                          \\-> superseded

* ``classify_status(text)`` maps a free-text status string to a
  canonical state by ordered keyword rules (a decision list, not a
  model — cf. Pass 7 algorithm C's ordered-rule classifier).
* ``time_in_state`` is days from the status date to the reference
  date (2026-12-04), or None when the date is missing/unparseable.
* ``upcoming_transitions`` lists dated transitions from the
  catalogue: each standard may carry ``deprecated_after`` /
  ``disallowed_after`` years (IR 8547: deprecated after 2030,
  disallowed after 2035 — i.e. effective 2031-01-01 / 2036-01-01)
  and ``final_expected`` (a projection, labelled as one).
* ``stale_draft`` flags a draft with no status change in over a year;
  ``review_due`` flags a final standard whose last verification is
  older than its review interval (default 365 days).

Inputs: a standards catalogue — a list of dicts::

    {"standard_id": ..., "title": ..., "status": "final",
     "status_date": "2024-08-13", "source_url": ...,
     "deprecated_after": 2030, "disallowed_after": 2035,
     "final_expected": "2027", "review_interval_days": 365}

The default catalogue is built from the PQC fragment's standard
nodes (``pqc_std_*``), so the prototype runs on verified data with
no other input; a caller may pass a fuller catalogue (the Workstream
R source catalogue, when it lands) and the same code classifies it.

Classification: (c) ADAPTATION — lifecycle state machines and
date-based staleness flags are established practice (cf. Pass 6
algorithm 7 volatility forecasting and algorithm 9 source
integrity); adapted here to the PQC standardisation lifecycle.
Not original.

Standard library only, no network, deterministic.
"""

import json
import sys
from datetime import date, timedelta
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent.parent.parent))

from pqc.algorithms import common as pqc_common  # noqa: E402

ALGORITHM_NAME = "PQC Algorithm Lifecycle Intelligence (G)"
ALGORITHM_ID = "pqc-g"

# Ordered keyword rules: first match wins. Negations are handled
# BEFORE the positive rules, because real catalogue statuses say
# things like "Draft (not final)" (which contains "final") and
# "Selected (standard pending)" (which contains "standard") — a
# naive first-match list would misclassify both. Deliberately
# narrow: an unrecognised status is "unknown", never guessed.
_STATUS_RULES = (
    (("withdrawn", "superseded", "replaced", "obsolete"), "superseded"),
    (("disallow",), "disallowed"),
    (("deprecat",), "deprecated"),
    (("not a standard", "not an international standard"), None),
    (("not final",), "draft"),
    (("selected", "selection"), "selected"),
    (("draft", "initial public draft", "ipd"), "draft"),
    (("final", "published", "approved", "in force"), "final"),
    (("proposed", "proposal", "call for", "candidate"), "proposed"),
)


def classify_status(text):
    """Map a free-text status to a canonical lifecycle state.

    Returns one of: proposed / selected / draft / final /
    deprecated / disallowed / superseded / unknown. Ordered rules:
    the first matching rule wins. A rule mapped to None means "this
    text explicitly says it is not a standard" — it classifies as
    unknown, because no lifecycle state applies (e.g. "Announced
    (browser policy — not a standard)"). "In force" counts as final:
    an in-force instrument is in its operative, final state.
    """
    if not text or not str(text).strip():
        return "unknown"
    lowered = str(text).lower()
    for keywords, state in _STATUS_RULES:
        if any(k in lowered for k in keywords):
            return state if state is not None else "unknown"
    return "unknown"


STALE_DRAFT_DAYS = 365
DEFAULT_REVIEW_INTERVAL_DAYS = 365


def _coerce_year(value, field):
    """A transition year as an int in the ``datetime.date`` range.

    Accepts an int or a digit string (the fragment stores years as
    ints; a catalogue row may carry one as a string). Rejects bools
    — ``int(True)`` is 1, so an unguarded ``int()`` turned
    ``deprecated_after=True`` into the year 1 and silently emitted
    a transition effective 0002-01-01 (Phase 9, P72-5) — floats,
    and anything outside 1..9999, all as ValueError with the field
    named. ``date()`` itself would raise the same ValueError for
    an out-of-range year, but with no field context.
    """
    if isinstance(value, bool):
        raise ValueError(f"{field}: year must be an int, got {value!r}")
    try:
        year = int(value)
    except (TypeError, ValueError):
        raise ValueError(
            f"{field}: year must be an int, got {value!r}") from None
    if isinstance(value, float) or not 1 <= year <= 9999:
        raise ValueError(
            f"{field}: year out of range 1..9999: {value!r}")
    return year


def _coerce_review_interval(value):
    """A review interval in days: a positive int (bool rejected)."""
    if isinstance(value, bool):
        raise ValueError(
            f"review_interval_days must be a positive int, got {value!r}")
    try:
        days = int(value)
    except (TypeError, ValueError):
        raise ValueError(
            "review_interval_days must be a positive int, "
            f"got {value!r}") from None
    if isinstance(value, float) or days < 1:
        raise ValueError(
            "review_interval_days must be a positive int, "
            f"got {value!r}")
    return days


def _year_to_date(year):
    """A bare year becomes 1 January of that year (documented)."""
    try:
        return date(_coerce_year(year, "year"), 1, 1)
    except (TypeError, ValueError):
        return None


def time_in_state(status_date, reference_date=None):
    """Days from ``status_date`` to the reference date, or None.

    A future status date (a dated transition not yet reached) gives
    a negative count and is reported as such, not clamped: a
    negative "days in state" is the signal that the date is a
    projection, not history.
    """
    ref = reference_date or pqc_common.REFERENCE_DATE
    parsed = pqc_common.parse_date(status_date)
    if parsed is None:
        return None
    return (ref - parsed).days


def catalogue_from_fragment(pkg_root=None):
    """Build a standards catalogue from the fragment's pqc_standard
    nodes. Deprecation/disallowance years come from the DEPRECATES
    edges' source standard (IR 8547) applied to its target
    algorithms — recorded here per standard as the transition
    schedule the standard itself announces."""
    nodes, edges = pqc_common.load_fragment(pkg_root)
    standards = [n for n in nodes if n.get("type") == "pqc_standard"]
    out = []
    for node in sorted(standards, key=lambda n: n["id"]):
        row = {"standard_id": node["id"],
               "title": node.get("title", node.get("label", "")),
               "status": classify_status(node.get("status", "")),
               "status_date": node.get("status_date"),
               "source_url": node.get("source_url"),
               "review_interval_days": DEFAULT_REVIEW_INTERVAL_DAYS}
        if node["id"] == "pqc-std-nist-ir-8547":
            row["deprecated_after"] = 2030
            row["disallowed_after"] = 2035
        if node["id"] == "pqc-std-fips-206":
            # Projection as stated by NIST (late 2026 or early 2027),
            # kept verbatim — never converted into a fake exact date.
            row["final_expected"] = "late 2026 or early 2027 (projected)"
        if node["id"] == "pqc-std-hqc-selection":
            row["final_expected"] = "2027 (projected)"
        out.append(row)
    return out


def assess_standard(row, reference_date=None):
    """Lifecycle assessment for one catalogue row."""
    ref = reference_date or pqc_common.REFERENCE_DATE
    status = classify_status(row.get("status", ""))
    days = time_in_state(row.get("status_date"), ref)
    flags = []
    if status == "draft" and days is not None and days > STALE_DRAFT_DAYS:
        flags.append("stale-draft")
    if status == "final" and days is not None:
        # P72-5 (Phase 9): validate the interval instead of passing
        # it straight to int() — a non-numeric value raised a bare
        # ValueError with no field context, and True became 1 day.
        # The default applies only when the key is absent or None:
        # an explicit 0 (or "") is a bad value, not "unspecified"
        # — the old ``or DEFAULT`` swallowed it silently.
        raw_interval = row.get("review_interval_days")
        if raw_interval is None:
            raw_interval = DEFAULT_REVIEW_INTERVAL_DAYS
        interval = _coerce_review_interval(raw_interval)
        if days > interval:
            flags.append("review-due")
    if status == "unknown":
        flags.append("unclassified-status")
    if row.get("status_date") is None:
        flags.append("missing-status-date")
    transitions = []
    for field, label in (("deprecated_after", "classical-deprecated"),
                         ("disallowed_after", "classical-disallowed")):
        year = row.get(field)
        if year is not None:
            # P72-5 (Phase 9): coerce through _coerce_year — a bool
            # or an out-of-range year used to produce a bogus
            # transition (or a bare ValueError from date()).
            year = _coerce_year(year, field)
            # "deprecated after 2030" takes effect 2031-01-01. The
            # transition applies to the classical algorithms the
            # standard's schedule covers, not to the standard itself.
            try:
                effective = date(year + 1, 1, 1)
            except ValueError:
                raise ValueError(
                    f"{field}: year out of range 1..9998: "
                    f"{year!r}") from None
            transitions.append({
                "transition": label,
                "effective_date": effective.isoformat(),
                "days_until": (effective - ref).days,
                "basis": f"{field}={year} (IR 8547 schedule)"})
    projections = []
    expected = row.get("final_expected")
    if expected:
        eff = pqc_common.parse_date(expected)
        if eff is not None:
            transitions.append({
                "transition": "final-expected",
                "effective_date": eff.isoformat(),
                "days_until": (eff - ref).days,
                "basis": "projection, not a commitment"})
        else:
            # A projection stated as prose ("late 2026 or early 2027")
            # is carried verbatim; no days_until is computed from it.
            projections.append(str(expected))
    transitions.sort(key=lambda t: t["effective_date"])
    return {"standard_id": row.get("standard_id"),
            "title": row.get("title", ""),
            "status": status,
            "status_date": row.get("status_date"),
            "days_in_state": days,
            "flags": flags,
            "transitions": transitions,
            "projections": projections,
            "source_url": row.get("source_url")}


def run(catalogue=None, reference_date=None, pkg_root=None):
    """Run capability G over a standards catalogue.

    ``catalogue`` defaults to the fragment-derived catalogue (verified
    data, no other input needed). Returns per-standard assessments
    plus the upcoming-transition list sorted by date.
    """
    ref = reference_date or pqc_common.REFERENCE_DATE
    rows = catalogue if catalogue is not None \
        else catalogue_from_fragment(pkg_root)
    assessed = [assess_standard(r, ref) for r in rows]
    upcoming = []
    for item in assessed:
        for tr in item["transitions"]:
            if tr["days_until"] >= 0:
                upcoming.append({"standard_id": item["standard_id"],
                                 **tr})
    upcoming.sort(key=lambda t: (t["effective_date"], t["standard_id"]))
    return {
        "algorithm": ALGORITHM_ID,
        "algorithm_name": ALGORITHM_NAME,
        "reference_date": str(ref),
        "standards_assessed": len(assessed),
        "standards": assessed,
        "by_status": {
            state: sorted(s["standard_id"] for s in assessed
                          if s["status"] == state)
            for state in ("proposed", "selected", "draft", "final",
                          "deprecated", "disallowed", "superseded",
                          "unknown")
        },
        "flagged": sorted(s["standard_id"] for s in assessed
                          if s["flags"]),
        "upcoming_transitions": upcoming,
    }


def main(argv=None):
    import argparse
    ap = argparse.ArgumentParser(description=ALGORITHM_NAME)
    ap.add_argument("--catalogue", default=None,
                    help="JSON file: list of catalogue rows "
                         "(default: fragment-derived catalogue)")
    args = ap.parse_args(argv)
    catalogue = None
    if args.catalogue:
        try:
            # P72-4 (Phase 9): refuse an oversized catalogue file
            # instead of reading unbounded input into memory.
            catalogue = pqc_common.load_json_capped(
                args.catalogue, "catalogue")
        except ValueError as exc:
            print(f"ERROR: {exc}", file=sys.stderr)
            return 2
        except (OSError, json.JSONDecodeError) as exc:
            print(f"ERROR: cannot read catalogue {args.catalogue}: {exc}",
                  file=sys.stderr)
            return 2
    print(json.dumps(run(catalogue), indent=2, sort_keys=True))
    return 0


if __name__ == "__main__":
    sys.exit(main())
