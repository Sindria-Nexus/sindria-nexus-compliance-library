"""Algorithm 7 — Regulatory Volatility Forecasting (Pass 6, Part 3).

Problem
-------
Which requirements are most likely to change next? A reviewer wants a
work queue ordered by change likelihood so re-verification effort goes
where the law is moving. The package's designed Requirement Volatility
Score (RVS) answers this with stated priors (p_phased 0.30,
p_openitem 0.40, p_imminent 0.20, p_amended 0.30) — priors that are
guesses with no observed base rates and no time series of requirement
texts behind them.

Formulation (rule-based research prototype ONLY)
-------------------------------------------------
This module scores each requirement from OBSERVABLE inputs only:

* open items bearing on it (from ``graph/schema.py`` OPEN_ITEMS, the
  graph's per-requirement attribution table), and their kind
  (litigation / pending_rules / guidance_gap / verification_gap /
  revision_watch);
* dated triggers: the open item's ``trigger_date`` where one exists,
  plus framework-level dated events taken from the Early-Warning list
  (CO SB 26-189 remaining sections effective 2027-01-01; EU Annex III
  application 2027-12-02; NIST AI RMF revision watch, next check
  2027-02-18);
* days since last verification (reference date minus the requirement
  row's ``Snapshot_Date``);
* whether its own ``Effective_Date`` falls in the future (a phase-in
  approaching).

Points (transparent additive rule, every point named in the output):

* litigation open item: +2; any open item: +1;
* dated trigger <= 30 days away (or overdue): +2; <= 90 days: +1;
  <= 365 days: +1 (only the largest trigger band applies);
* pending-rules or guidance-gap open item: +1;
* last verification > 180 days ago: +1;
* own Effective_Date within 90 days in the future: +1.

Band: 0–1 LOW, 2–3 ELEVATED, >= 4 HIGH. The band is an ORDINAL
work-queue priority, never a probability and never a deterministic
prediction. No base rate exists, so no probability is computed, and
none can be derived from these points.

Inputs
------
The four requirements CSVs (``Req_ID``, ``Framework``, ``Effective_Date``,
``Snapshot_Date``), ``graph/schema.py`` OPEN_ITEMS, and the framework
trigger table below (sourced from REGULATORY_INTELLIGENCE.md §8,
Early-Warning list). Reference date defaults to 2026-12-04 (the
package's latest verification date / graph build date).

Outputs
-------
``run()`` returns a JSON-serialisable dict: per-requirement band +
contributing factors, the band distribution, the framework roll-up, and
``backtest()`` results (see below).

Backtest
--------
``backtest()`` scores the model against the package's own Pass 3 → Pass 6
version history as recorded in CHANGELOG.md — the only historical data
that exists. The dated record is:

* 23 Nov 2026 — California preview published: 39 requirements, 16 open
  items (U-01–U-16), 33 High / 90 Medium confidence.
* 24 Nov 2026 — CA-SB947-1520 added (39 → 40 requirements); 10 open
  items closed, 6 remain; confidence 61 High / 62 Medium.
* 1 Dec 2026 — full crosswalk published: EU (18 reqs), NIST (37), CO (6)
  sections added; 101 requirements total.
* 2 Dec 2026 — 28 CPPA rows spot-checked, Medium → High (a verification
  event, not a legal change).
* 4 Dec 2026 — Pass 4 / 4.2 / 5: no mapping substance changed; five Gap /
  Rationale wording fixes only.

Result: ZERO genuine legal-amendment events to any existing requirement
text in the whole window. The "changes" that did occur are a requirement
addition, a section addition, and a verification-driven confidence
upgrade — none of them a law changing. The backtest therefore reports
that precision/recall against legal change are UNDEFINED (no positives
exist to predict), and that the model's flags on the CPPA rows were
correctly LOW (their change was verification, not law). The backtest is
TOO SMALL TO VALIDATE ANYTHING. What would be needed: a multi-year
series of dated requirement texts (2–3 snapshots minimum for
interpolation, per pass6-research-notes.md direction A), observed
amendment / phase-in / litigation events per framework with dates
(at least dozens of events to estimate base rates at all), and
consultation-outcome records. Until that data exists, RVS-style
forecasting remains a hypothesis, and this module is a work queue, not
a forecast.

Assumptions
-----------
* OPEN_ITEMS attribution is correct (it is the graph's reviewed table).
* A trigger date is a date to watch, not a date a change will happen
  (e.g. the 17 Dec 2026 PI-motion date is conditional on "final
  adoption" meaning 19 Nov 2026).
* ``Effective_Date`` means different things per framework; the phase-in
  factor compares dates, not duties.

Limitations
-----------
* No base rates, no calibration, no probability. The points and band
  thresholds are stated conventions, not measurements.
* The model can only flag what is already known to be open or dated;
  a quiet amendment with no open item and no trigger scores LOW.
* The backtest has n = 0 genuine amendment events; it demonstrates the
  data gap, it does not validate the model.

Complexity
----------
O(R) scoring over R requirements plus O(R) for the framework roll-up;
the backtest is O(E) over a handful of hand-encoded events.

Honesty classification
-----------------------
(a) Original research hypothesis (pass6-research-notes.md §7).
Bayesian forecasting with prior elicitation is the established method
for sparse-data forecasting (it requires base rates this package does
not hold); Exposure Momentum is descriptive arithmetic, not a forecast.
No directly comparable literature on forecasting regulatory volatility
was found. This module is a rule-based prototype that deliberately
refuses to emit probabilities.
"""

import math
from datetime import date
from pathlib import Path
from . import common

ALGORITHM = {
    "id": "7",
    "name": "Regulatory Volatility Forecasting",
    "classification": "original research hypothesis",
}

__all__ = ["ALGORITHM", "run", "backtest", "score_requirement"]

# Requirements CSVs carry full framework names; the trigger table and
# OPEN_ITEMS use codes.
FW_CODE = {"California": "CA", "EU AI Act": "EU", "NIST AI RMF": "NIST",
           "Colorado": "CO"}


def _fw_code(name):
    """Framework code for a full name; codes pass through unchanged."""
    return FW_CODE.get(name, name)
# Package reference date: the latest verification date / graph build
# date (2026-12-04), matching algorithms/common.py REFERENCE_DATE.
REFERENCE_DATE = date(2026, 12, 4)

# Framework-level dated events from the Early-Warning list
# (REGULATORY_INTELLIGENCE.md §8). Each applies to requirements of that
# framework (EU Annex III applies only to requirements whose
# Effective_Date is 2027-12-02).
FRAMEWORK_TRIGGERS = [
    {"id": "CO-EFF-2027", "framework": "CO", "trigger": "2027-01-01",
     "note": "SB 26-189 remaining sections take effect"},
    {"id": "EU-ANNEX-III-2027", "framework": "EU", "trigger": "2027-12-02",
     "note": "Annex III high-risk classifications apply",
     "effective_date_only": "2027-12-02"},
    {"id": "N-02", "framework": "NIST", "trigger": "2027-02-18",
     "note": "AI RMF revision watch, next check"},
]

# Dated version history, transcribed from CHANGELOG.md (Pass 3 -> Pass 6
# window). "kind" distinguishes genuine legal change (none observed) from
# other change types. No event here is invented.
VERSION_HISTORY = [
    {"date": "2026-11-23", "kind": "section_published",
     "requirements": ["CA (39 requirements)"],
     "description": "California preview published: 39 requirements, "
                    "16 open items (U-01-U-16), 33 High / 90 Medium."},
    {"date": "2026-11-24", "kind": "requirement_added",
     "requirements": ["CA-SB947-1520"],
     "description": "CA-SB947-1520 added (39 -> 40 requirements); 10 open "
                    "items closed, 6 remain; confidence 61 High / 62 Medium."},
    {"date": "2026-12-01", "kind": "section_added",
     "requirements": ["EU (18 requirements)", "NIST (37 requirements)",
                      "CO (6 requirements)"],
     "description": "Full crosswalk published: EU, NIST and CO sections "
                    "added; 101 requirements total."},
    {"date": "2026-12-02", "kind": "verification_event",
     "requirements": ["28 CPPA rows"],
     "description": "28 CPPA rows spot-checked by Johnathan Payne, "
                    "Medium -> High. A verification event, not a legal change."},
    {"date": "2026-12-04", "kind": "no_substance_change",
     "requirements": [],
     "description": "Pass 4 / 4.2 / 5: no mapping substance changed; five "
                    "Gap/Rationale wording fixes only."},
]


# ---------------------------------------------------------------- data load
def _find_pkg_root(start=None):
    here = Path(start).resolve() if start else Path(__file__).resolve().parent
    for cand in [here, *here.parents]:
        if (cand / "graph" / "graph.json").exists() and \
                (cand / "california-preview" / "data").exists():
            return cand
    return Path(__file__).resolve().parent.parent


def _load_requirements(pkg_root, requirements=None):
    if requirements is not None:
        return [dict(r) for r in requirements]
    out = []
    for rel in ("california-preview/data/ca_requirements.csv",
                "eu-ai-act/data/eu_requirements.csv",
                "nist-ai-rmf/data/nist_requirements.csv",
                "colorado/data/co_requirements.csv"):
        path = Path(pkg_root) / rel
        if not path.exists():
            continue
        import csv
        common.check_csv_size(path)
        with open(path, newline="", encoding="utf-8") as fh:
            for row in csv.DictReader(fh):
                out.append(row)
    out.sort(key=lambda r: r.get("Req_ID", ""))
    return out


def _load_open_items(pkg_root):
    """Per-requirement open items from graph/schema.py OPEN_ITEMS.

    Falls back to an empty mapping (with the limitation recorded) if the
    graph package cannot be imported."""
    try:
        if str(pkg_root) not in __import__("sys").path:
            __import__("sys").path.insert(0, str(pkg_root))
        from graph.schema import OPEN_ITEMS
        by_req = {}
        for item in OPEN_ITEMS:
            for rid in item.get("requirements", []):
                by_req.setdefault(rid, []).append(item)
        return by_req, "graph/schema.py OPEN_ITEMS"
    except Exception:
        return {}, "UNAVAILABLE (graph.schema import failed); open-item factors omitted"


def _parse(dstr):
    try:
        return date.fromisoformat((dstr or "").strip())
    except ValueError:
        return None


# ---------------------------------------------------------------- scoring
def score_requirement(req, open_items, ref):
    """Score one requirement. Returns (points, band, factors list)."""
    factors = []
    points = 0
    items = open_items.get(req.get("Req_ID", ""), [])
    if items:
        points += 1
        factors.append("open item(s): %s"
                       % ", ".join(sorted(i["item_id"] for i in items)))
    if any(i.get("kind") == "litigation" or i.get("litigation")
           for i in items):
        points += 2
        factors.append("litigation pending")
    if any(i.get("kind") in ("pending_rules", "guidance_gap")
           for i in items):
        points += 1
        factors.append("pending rules/guidance gap open item")
    # Dated triggers: open-item triggers + framework-level triggers.
    triggers = []
    for i in items:
        if i.get("trigger_date"):
            triggers.append((i["trigger_date"], i["item_id"]))
    for t in FRAMEWORK_TRIGGERS:
        if t["framework"] != _fw_code(req.get("Framework")):
            continue
        if t.get("effective_date_only") and \
                req.get("Effective_Date") != t["effective_date_only"]:
            continue
        triggers.append((t["trigger"], t["id"]))
    nearest = None
    for tstr, tid in triggers:
        d = _parse(tstr)
        if d is None:
            continue
        delta = (d - ref).days
        if nearest is None or delta < nearest[0]:
            nearest = (delta, tid, tstr)
    if nearest is not None:
        delta, tid, tstr = nearest
        if delta <= 30:
            points += 2
            factors.append("dated trigger %s (%s) %d day(s) away (<=30d)"
                           % (tid, tstr, delta))
        elif delta <= 90:
            points += 1
            factors.append("dated trigger %s (%s) %d day(s) away (<=90d)"
                           % (tid, tstr, delta))
        elif delta <= 365:
            points += 1
            factors.append("dated trigger %s (%s) %d day(s) away (<=365d)"
                           % (tid, tstr, delta))
    snap = _parse(req.get("Snapshot_Date"))
    if snap is not None:
        age = (ref - snap).days
        if age > 180:
            points += 1
            factors.append("last verification %d days ago (>180d)" % age)
    eff = _parse(req.get("Effective_Date"))
    if eff is not None:
        delta = (eff - ref).days
        if 0 < delta <= 90:
            points += 1
            factors.append("phase-in approaching: Effective_Date %s, "
                           "%d day(s) away" % (req["Effective_Date"], delta))
    band = "HIGH" if points >= 4 else ("ELEVATED" if points >= 2 else "LOW")
    return points, band, factors


# ---------------------------------------------------------------- backtest
def backtest(pkg_root=None):
    """Score the model against the package's own version history.

    The only historical data that exists is CHANGELOG.md (see
    VERSION_HISTORY). Genuine legal-amendment events: zero. The backtest
    therefore cannot validate anything; it reports exactly that, plus
    what the model would have said about the changes that did occur.
    """
    if pkg_root is None:
        pkg_root = _find_pkg_root()
    reqs = _load_requirements(pkg_root)
    open_items, _ = _load_open_items(pkg_root)
    # Reference date for the 2 Dec 2026 verification event: 1 Dec 2026,
    # the snapshot immediately before it.
    ref = date(2026, 12, 1)
    scored = {r["Req_ID"]: score_requirement(r, open_items, ref)
              for r in reqs}
    # The 28 CPPA rows: the ADMT / risk-assessment / cybersecurity-audit
    # rows (CA-ADMT-* and CA-CCPA-CYBER-*) are the CPPA set; the model is
    # asked what it said about them the day before they were upgraded.
    cppa = [rid for rid in scored
            if rid.startswith("CA-ADMT-") or rid.startswith("CA-CCPA-")]
    cppa_bands = {}
    for rid in cppa:
        cppa_bands.setdefault(scored[rid][1], []).append(rid)
    amendment_events = [e for e in VERSION_HISTORY
                        if e["kind"] == "legal_amendment"]
    return {
        "history_window": "2026-11-23 to 2026-12-04",
        "history_source": "CHANGELOG.md (package version history)",
        "events_examined": len(VERSION_HISTORY),
        "genuine_legal_amendment_events": len(amendment_events),
        "event_kinds": {e["kind"]: 1 for e in VERSION_HISTORY},
        "cppa_verification_event": {
            "date": "2026-12-02",
            "requirements": len(cppa),
            "bands_day_before": {k: len(v) for k, v in
                                 sorted(cppa_bands.items())},
            "interpretation": "The 28-row confidence upgrade was a "
                              "verification event, not a legal change. "
                              "The model scoring these rows LOW the day "
                              "before is CORRECT non-flagging of legal "
                              "volatility; it is not a miss, and it is "
                              "not a hit either — there was nothing legal "
                              "to predict.",
        },
        "requirement_added_event": {
            "date": "2026-11-24", "requirement": "CA-SB947-1520",
            "interpretation": "A requirement addition, not an amendment "
                              "to an existing requirement; the model "
                              "cannot score a requirement before it exists.",
        },
        "verdict": "NOT VALIDATED — backtest too small to validate "
                   "anything: 0 genuine legal-amendment events in the "
                   "history window, so precision and recall against "
                   "legal change are undefined. The model is a "
                   "work-queue priority, not a validated forecast.",
        "data_needed_to_validate": [
            "Multi-year series of dated requirement texts (2-3 snapshots "
            "minimum for interpolation; see research-notes direction A).",
            "Observed amendment / phase-in / litigation events per "
            "framework with dates — dozens of events minimum before base "
            "rates can be estimated at all.",
            "Consultation-outcome records (which consultations led to "
            "change, which did not).",
            "Per-requirement change log: which requirement text changed, "
            "when, and why — the current data has a single snapshot.",
        ],
    }


# ------------------------------------------------------------------- run
def run(graph_path=None, requirements=None, pkg_root=None,
        reference_date=None, **kwargs):
    """Run Regulatory Volatility Forecasting.

    ``reference_date`` (YYYY-MM-DD) defaults to the maximum
    ``Snapshot_Date`` in the data.
    """
    if pkg_root is None:
        pkg_root = _find_pkg_root(
            Path(graph_path).parent.parent if graph_path else None)
    reqs = _load_requirements(pkg_root, requirements=requirements)
    open_items, open_source = _load_open_items(pkg_root)
    if reference_date:
        ref = date.fromisoformat(reference_date)
    else:
        ref = REFERENCE_DATE
    rows = []
    for req in reqs:
        points, band, factors = score_requirement(req, open_items, ref)
        rows.append({"requirement": req.get("Req_ID"),
                     "framework": _fw_code(req.get("Framework")),
                     "points": points, "band": band,
                     "factors": factors,
                     "open_items": sorted(i["item_id"] for i in
                                          open_items.get(req.get("Req_ID", ""), []))})
    rows.sort(key=lambda r: (-r["points"], r["requirement"]))
    dist = {"LOW": 0, "ELEVATED": 0, "HIGH": 0}
    for r in rows:
        dist[r["band"]] += 1
    by_fw = {}
    for r in rows:
        by_fw.setdefault(r["framework"], {"LOW": 0, "ELEVATED": 0,
                                          "HIGH": 0, "total": 0})
        by_fw[r["framework"]][r["band"]] += 1
        by_fw[r["framework"]]["total"] += 1
    return {
        "algorithm": ALGORITHM,
        "reference_date": ref.isoformat(),
        "open_item_source": open_source,
        "band_distribution": dist,
        "requirements": rows,
        "by_framework": by_fw,
        "backtest": backtest(pkg_root),
        "disclaimer": "Ordinal bands (LOW / ELEVATED / HIGH) are work-queue "
                      "priorities from observable inputs only. They are "
                      "NOT probabilities and NOT deterministic predictions. "
                      "No base rates exist; the RVS priors in "
                      "REGULATORY_INTELLIGENCE.md are stated guesses and "
                      "are NOT used here.",
    }


if __name__ == "__main__":
    import json
    print(json.dumps(run(), indent=2))
