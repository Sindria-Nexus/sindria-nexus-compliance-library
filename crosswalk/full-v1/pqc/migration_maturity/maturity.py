"""PQC migration maturity rubric (Pass 7.1, Workstream M).

Implements the rubric in ``maturity_criteria.json`` (same directory)
and documents it in ``MATURITY_MODEL.md``. The JSON is the single
source of truth for criteria, levels, and the scoring rules; this
module applies those rules and nothing else, so the self-check
(``pqc/hub/self-check-scoring.py``) reuses this rubric instead of
re-implementing it.

Rules (from the JSON ``scoring_rubric``):

* Each criterion scores 0 (no evidence), 1 (partial), 2 (met).
* The attained level is the highest level L such that every
  criterion at every level up to and including L scores 2. Levels
  are cumulative.
* The numeric maturity score is 100 * sum(scores) / (2 * criteria).
* "Approaching level L+1": attained level L and at least half of the
  criteria at level L+1 score >= 1. A progress note, not a level.
* A level produced from self-reported answers (no artifact
  verification) is an INDICATED level, not an attained one. Callers
  must pass ``verified=False`` for self-assessment input; the output
  labels the level accordingly. Nothing in this module verifies
  evidence — verification is a human step (see MATURITY_MODEL.md).

A maturity level is NOT proof of legal compliance, NOT a
certification, and NOT proof of cryptographic security. Every output
of this module carries that statement.

Standard library only, no network, deterministic.
"""

import json
from pathlib import Path

__version__ = "1.0"

# P72-4 (Phase 9): the criteria file is a small package file.
# Refuse an oversized file instead of reading unbounded input
# into memory — same bound class as the monitoring local-JSON
# cap (5 MB).
MAX_CRITERIA_BYTES = 5 * 1024 * 1024

CRITERIA_PATH = Path(__file__).resolve().parent / "maturity_criteria.json"

DISCLAIMER = (
    "A maturity level measures how organised and evidenced an "
    "organisation's PQC migration work is. It is NOT proof of legal "
    "compliance, NOT a certification, and NOT proof of cryptographic "
    "security."
)


def load_criteria(path=None):
    """Load the maturity criteria JSON (default: alongside this file)."""
    cpath = Path(path or CRITERIA_PATH)
    if cpath.stat().st_size > MAX_CRITERIA_BYTES:
        raise ValueError(
            f"{cpath}: exceeds the {MAX_CRITERIA_BYTES}-byte criteria "
            "size cap; refusing to load it")
    with open(cpath, encoding="utf-8") as fh:
        return json.load(fh)


def criteria_by_level(model):
    """{level: [criterion, ...]} sorted by criterion id."""
    out = {}
    for crit in model["criteria"]:
        out.setdefault(crit["level"], []).append(crit)
    for level in out:
        out[level] = sorted(out[level], key=lambda c: c["id"])
    return out


def assess_maturity(criteria_scores, model=None, verified=True):
    """Assess maturity from ``{criterion_id: 0|1|2}``.

    ``verified``: True when the scores rest on artifacts that were
    seen (an attained level); False for self-reported answers (an
    indicated level). Unknown criterion ids and scores outside 0-2
    raise ValueError. Unanswered criteria score 0 and are named in
    the output.
    """
    model = model or load_criteria()
    known = {c["id"] for c in model["criteria"]}
    unknown = sorted(set(criteria_scores) - known)
    if unknown:
        raise ValueError(f"unknown maturity criteria: {unknown}")
    scores = {}
    for crit in model["criteria"]:
        value = criteria_scores.get(crit["id"], 0)
        # P72-6 (Phase 9): require a real int 0-2. Before this fix a
        # float 2.0 passed the ``value not in (0, 1, 2)`` check by
        # equality (2.0 == 2) and was stored as 2.0; a bool was
        # already rejected. Non-int types now fail loudly.
        if isinstance(value, bool) or not isinstance(value, int) \
                or value not in (0, 1, 2):
            raise ValueError(
                f"{crit['id']}: criterion score must be 0, 1, or 2, got {value!r}")
        scores[crit["id"]] = value
    by_level = criteria_by_level(model)
    max_level = max(by_level)
    # Attained level: highest L with every criterion at levels <= L
    # scoring 2.
    attained = 0
    for level in range(1, max_level + 1):
        if all(scores[c["id"]] == 2
               for lvl in range(1, level + 1)
               for c in by_level[lvl]):
            attained = level
        else:
            break
    # Approaching the next level: at least half its criteria >= 1.
    approaching = None
    if attained < max_level:
        nxt = by_level[attained + 1]
        met_or_partial = sum(1 for c in nxt if scores[c["id"]] >= 1)
        if met_or_partial * 2 >= len(nxt):
            approaching = attained + 1
    total = sum(scores.values())
    numeric = round(100.0 * total / (2 * len(scores)), 1) if scores else 0.0
    level_name = next(
        (l["name"] for l in model["levels"] if l["level"] == attained),
        "Unknown")
    per_level = {}
    for level in sorted(by_level):
        crits = by_level[level]
        per_level[level] = {
            "criteria": len(crits),
            "met": sum(1 for c in crits if scores[c["id"]] == 2),
            "partial": sum(1 for c in crits if scores[c["id"]] == 1),
            "unmet": sum(1 for c in crits if scores[c["id"]] == 0),
            "complete": all(scores[c["id"]] == 2 for c in crits),
        }
    return {
        "model_version": __version__,
        "level": attained,
        "level_name": level_name,
        "level_kind": "attained" if verified else "indicated (self-reported, unverified)",
        "approaching_level": approaching,
        "maturity_score": numeric,
        "per_level": per_level,
        "criterion_scores": scores,
        "unanswered_criteria": sorted(
            c["id"] for c in model["criteria"]
            if c["id"] not in criteria_scores),
        "disclaimer": DISCLAIMER,
    }


def summarise(result):
    """One plain-English summary line plus the per-level state."""
    kind = result["level_kind"]
    lines = [
        f"Maturity level {result['level']} ({result['level_name']}) — {kind}; "
        f"numeric score {result['maturity_score']}/100."
    ]
    if result["approaching_level"] is not None:
        lines.append(f"Approaching level {result['approaching_level']}.")
    for level in sorted(result["per_level"]):
        st = result["per_level"][level]
        lines.append(
            f"  Level {level}: {st['met']}/{st['criteria']} criteria met, "
            f"{st['partial']} partial, {st['unmet']} unmet.")
    lines.append(result["disclaimer"])
    return lines


if __name__ == "__main__":
    # Smoke check: a synthetic assessment meeting levels 1-2 fully
    # and level 3 partially. Run from the package root with:
    # python3 pqc/migration_maturity/maturity.py
    demo = {"M1.1": 2, "M1.2": 2, "M1.3": 2,
            "M2.1": 2, "M2.2": 2, "M2.3": 2,
            "M3.1": 1, "M3.2": 1, "M3.3": 0,
            "M4.1": 0, "M4.2": 0, "M4.3": 0,
            "M5.1": 0, "M5.2": 0, "M5.3": 0, "M5.4": 0}
    print(json.dumps(assess_maturity(demo, verified=True), indent=2))
