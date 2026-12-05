"""Version comparison and substantive-change classification.

Two jobs, kept separate:

1. :func:`diff_fingerprints` — compare a stored fingerprint (the
   previous snapshot) with freshly normalised text and report what
   moved: added lines (in full — the new text is in hand), removed
   lines (by count and kind — only their hashes and tags were
   stored), and which structural identifiers appeared or vanished.
   Implemented with :mod:`difflib` over line hashes, so the
   comparison is deterministic and order-sensitive: a reordered page
   is a change, not a no-op.

2. :func:`classify_change` — a rule-based classifier over that diff.
   It distinguishes eight outcomes:

   ``formatting``     raw bytes differ but the normalised text is
                      identical (reflow, attribute churn, whitespace).
   ``editorial``      only boilerplate lines moved (navigation,
                      footer, copyright, cookie notice).
   ``administrative`` only datestamps / version strings / contact
                      metadata moved (a "Last updated" line, a new
                      consolidated-version marker).
   ``substantive``    at least one added or removed line carries
                      duty language (shall / must / prohibited /
                      penalty) or a numeric threshold (money, %,
                      counts, years) or an effective/application date.
   ``new_requirement`` a structural identifier (article / section /
                      function code) appears that was absent before.
   ``removed_requirement`` a structural identifier present before
                      is gone.
   ``interpretation_change`` changed lines carry guidance /
                      interpretation language (interpret, guidance,
                      clarify, recommend, should) with no duty or
                      numeric content.
   ``uncertain``      the classifier cannot tell — the diff is
                      unclassifiable prose, the baseline fingerprint
                      is missing or truncated, or the signals are
                      mixed in a way no rule covers. Uncertain is
                      the honest fallback: it means "a human must
                      read this", never a silent pass.

Priority: ``formatting`` is decided before the diff (identical
normalised text). Otherwise a new/removed identifier outranks a
plain substantive signal (it names the provision that moved), which
outranks interpretation, which outranks administrative, which
outranks editorial. A result carries ``also`` — the other classes
that fired alongside the primary one — so a change that is both a
new requirement *and* substantive does not hide either fact.

The classifier is deliberately conservative in exactly one
direction: it never downgrades a substantive signal. A diff with
one duty line and ten boilerplate lines is ``substantive`` (with
``also: ["editorial"]``), not editorial. The reverse error —
calling a rewording substantive — is possible (the classifier is
lexical, not legal), which is why every classification is a review
item for a human, and why ``uncertain`` exists for the cases the
rules cannot decide.

Deterministic, standard library only, no network. Nothing here
reads the crosswalk CSVs; impact identification lives in
``impact.py`` and consumes the classifier's identifiers.
"""

import difflib

from .normalize import classify_line, extract_identifiers

# The eight outcomes, in priority order (highest first). ``formatting``
# is not produced by classify_change — it is decided by the caller
# when the normalised hashes match — but it belongs in the vocabulary.
CLASSES = (
    "formatting",
    "new_requirement",
    "removed_requirement",
    "substantive",
    "interpretation_change",
    "administrative",
    "editorial",
    "uncertain",
)

# How many added lines are quoted verbatim in a diff record. The
# monitor stores markers, not bulk text: a sample, not the page.
MAX_QUOTED_LINES = 50

# Kinds whose *removal* counts as a substantive signal even though
# the removed text itself is not stored: a duty line that vanished
# is a duty that vanished, whatever it said.
_SUBSTANTIVE_REMOVED_KINDS = frozenset({"duty", "provision"})


def diff_fingerprints(previous_fingerprint, normalized_text):
    """Diff a stored fingerprint against fresh normalised text.

    ``previous_fingerprint`` is the ``normalized`` record of the
    previous snapshot (or None). Returns a dict:

    ``identical``      True when the normalised texts match exactly.
    ``added_lines``    new lines (text), in order, capped at
                       ``MAX_QUOTED_LINES`` (+ ``added_truncated``).
    ``added_count``    total added lines (before the cap).
    ``removed_count``  total removed lines.
    ``removed_kinds``  {kind: count} for removed lines, from the
                       stored per-line tags.
    ``changed_lines``  added + removed (a replace counts both sides).
    ``new_identifiers`` / ``removed_identifiers``
                       {group: [ids]} that appeared / vanished.
    ``baseline_truncated`` True when the stored fingerprint was a
                       prefix (see normalize.MAX_FINGERPRINT_LINES).
    ``no_baseline``    True when there was no previous fingerprint.
    """
    if previous_fingerprint is None:
        return {
            "identical": False,
            "added_lines": [],
            "added_count": 0,
            "removed_count": 0,
            "removed_kinds": {},
            "changed_lines": 0,
            "new_identifiers": {},
            "removed_identifiers": {},
            "baseline_truncated": False,
            "no_baseline": True,
        }
    new_lines = normalized_text.split("\n") if normalized_text else []
    import hashlib
    new_hashes = [hashlib.sha256(line.encode("utf-8")).hexdigest()
                  for line in new_lines]
    old_hashes = previous_fingerprint.get("line_hashes", [])
    old_kinds = previous_fingerprint.get("line_kinds", [])
    matcher = difflib.SequenceMatcher(a=old_hashes, b=new_hashes,
                                      autojunk=False)
    added_lines, removed_kinds = [], {}
    added_count = removed_count = 0
    for tag, i1, i2, j1, j2 in matcher.get_opcodes():
        if tag == "equal":
            continue
        if tag in ("insert", "replace"):
            added_lines.extend(new_lines[j1:j2])
            added_count += j2 - j1
        if tag in ("delete", "replace"):
            removed_count += i2 - i1
            for kind in old_kinds[i1:i2]:
                removed_kinds[kind] = removed_kinds.get(kind, 0) + 1
    old_ids = previous_fingerprint.get("identifiers", {}) or {}
    new_ids = extract_identifiers(normalized_text)
    new_identifiers, removed_identifiers = {}, {}
    for group in ("articles", "annexes", "sections", "nist_codes"):
        old_set = set(old_ids.get(group, []))
        new_set = set(new_ids.get(group, []))
        if new_set - old_set:
            new_identifiers[group] = sorted(new_set - old_set)
        if old_set - new_set:
            removed_identifiers[group] = sorted(old_set - new_set)
    return {
        "identical": (previous_fingerprint.get("sha256")
                      == hashlib.sha256(
                          normalized_text.encode("utf-8")).hexdigest()),
        "added_lines": added_lines[:MAX_QUOTED_LINES],
        "added_count": added_count,
        "added_truncated": len(added_lines) > MAX_QUOTED_LINES,
        "removed_count": removed_count,
        "removed_kinds": removed_kinds,
        "changed_lines": added_count + removed_count,
        "new_identifiers": new_identifiers,
        "removed_identifiers": removed_identifiers,
        "baseline_truncated": bool(previous_fingerprint.get("truncated")),
        "no_baseline": False,
    }


def classify_change(diff):
    """Classify a diff dict from :func:`diff_fingerprints`.

    Returns ``{"classification": <one of CLASSES>, "confidence":
    "high" | "medium" | "low", "reasons": [...], "signals": {...}}``.
    ``reasons`` are human-readable sentences naming the evidence;
    ``signals`` is the machine-readable tally the rules used, so a
    reviewer can audit the call without re-running it.
    """
    signals = {
        "added_count": diff.get("added_count", 0),
        "removed_count": diff.get("removed_count", 0),
        "added_kinds": {},
        "removed_kinds": dict(diff.get("removed_kinds", {})),
        "new_identifiers": diff.get("new_identifiers", {}),
        "removed_identifiers": diff.get("removed_identifiers", {}),
        "no_baseline": bool(diff.get("no_baseline")),
        "baseline_truncated": bool(diff.get("baseline_truncated")),
    }
    reasons = []

    if diff.get("no_baseline"):
        return _result(
            "uncertain", "low", signals,
            ["No baseline fingerprint exists for this source, so the "
             "change cannot be compared against a previous version. "
             "A human must read the source."])
    if diff.get("identical"):
        return _result(
            "formatting", "high", signals,
            ["Normalised text is identical; only raw bytes changed "
             "(markup, attributes or whitespace)."])
    if diff.get("baseline_truncated"):
        return _result(
            "uncertain", "low", signals,
            ["The baseline fingerprint was truncated at the line cap, "
             "so the comparison covers only a prefix of the document. "
             "A human must read the source."])

    added_kinds = {}
    for line in diff.get("added_lines", []):
        kind = classify_line(line)
        added_kinds[kind] = added_kinds.get(kind, 0) + 1
    # Added lines beyond the quote cap are unclassified; say so
    # instead of pretending the tally is complete.
    if diff.get("added_truncated"):
        reasons.append(
            "Added lines beyond the %d-line quote cap were not "
            "individually classified; the tally below covers the "
            "quoted sample only." % MAX_QUOTED_LINES)
    signals["added_kinds"] = added_kinds

    fired = set()
    if diff.get("new_identifiers"):
        fired.add("new_requirement")
        reasons.append(
            "New structural identifier(s) appeared: %s."
            % _describe_identifiers(diff["new_identifiers"]))
    if diff.get("removed_identifiers"):
        fired.add("removed_requirement")
        reasons.append(
            "Structural identifier(s) present before are gone: %s."
            % _describe_identifiers(diff["removed_identifiers"]))
    substantive_removed = sum(
        count for kind, count in signals["removed_kinds"].items()
        if kind in _SUBSTANTIVE_REMOVED_KINDS)
    if added_kinds.get("duty", 0) or added_kinds.get("provision", 0) \
            or substantive_removed:
        fired.add("substantive")
        reasons.append(
            "Duty / threshold / provision language moved: %d added "
            "duty/provision line(s), %d removed duty/provision "
            "line(s)." % (added_kinds.get("duty", 0)
                          + added_kinds.get("provision", 0),
                          substantive_removed))
    if added_kinds.get("interpretation", 0):
        fired.add("interpretation_change")
        reasons.append(
            "%d added line(s) carry guidance / interpretation language."
            % added_kinds["interpretation"])
    if added_kinds.get("datestamp", 0) or signals["removed_kinds"].get(
            "datestamp", 0):
        fired.add("administrative")
        reasons.append(
            "%d datestamp / version line(s) moved."
            % (added_kinds.get("datestamp", 0)
               + signals["removed_kinds"].get("datestamp", 0)))
    if added_kinds.get("boilerplate", 0) or signals["removed_kinds"].get(
            "boilerplate", 0):
        fired.add("editorial")
        reasons.append(
            "%d boilerplate line(s) moved (navigation / footer / "
            "copyright / cookie notice)."
            % (added_kinds.get("boilerplate", 0)
               + signals["removed_kinds"].get("boilerplate", 0)))

    if not fired:
        # Something changed, but every changed line is unclassifiable
        # prose ("other") — a rewording the rules cannot judge. That
        # is exactly what "uncertain" is for: never guess.
        return _result(
            "uncertain", "low", signals,
            reasons + ["Changed lines carry no duty, numeric, "
                       "identifier, guidance, datestamp or boilerplate "
                       "signal the rules recognise; the rewording "
                       "cannot be judged lexically. A human must read "
                       "the source."])

    # Unclassifiable prose alongside only editorial/administrative
    # movement is NOT editorial: the rewording might matter and the
    # rules cannot say. Downgrade to uncertain and keep the weaker
    # signals visible in `also`.
    other_moved = added_kinds.get("other", 0) \
        + signals["removed_kinds"].get("other", 0)
    signals["other_lines_moved"] = other_moved
    if other_moved and fired <= {"editorial", "administrative"}:
        return _result(
            "uncertain", "low", signals,
            reasons + ["%d changed line(s) are unclassifiable prose "
                       "whose legal effect the rules cannot judge."
                       % other_moved],
            also=sorted(fired))

    # Primary = highest-priority fired class; the rest are reported
    # in `also` so nothing is hidden.
    priority = [c for c in CLASSES if c in fired]
    primary = priority[0]
    also = [c for c in priority[1:]]
    confidence = "high" if len(fired) == 1 else "medium"
    if primary in ("new_requirement", "removed_requirement") \
            and "substantive" in also:
        confidence = "medium"
    return _result(primary, confidence, signals, reasons, also=also)


def _describe_identifiers(identifiers):
    """'articles: 10; sections: 22757.12' — one compact phrase."""
    parts = []
    for group in ("articles", "annexes", "sections", "nist_codes"):
        ids = identifiers.get(group)
        if ids:
            parts.append("%s: %s" % (group, ", ".join(ids)))
    return "; ".join(parts)


def _result(classification, confidence, signals, reasons, also=None):
    return {
        "classification": classification,
        "confidence": confidence,
        "reasons": list(reasons),
        "signals": signals,
        "also": list(also or []),
    }
