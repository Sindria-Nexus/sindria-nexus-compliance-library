#!/usr/bin/env python3
"""Regulatory intelligence layer for the Sindria Nexus crosswalk (Pass 5).

Computes derived scores from this package's own CSVs and documents. Python 3,
standard library only, no network. Run from the repository root:

    python3 scripts/regulatory_intelligence.py [--json out.json]
    python3 scripts/regulatory_intelligence.py --impact CA-SB53-22757-12
    python3 scripts/regulatory_intelligence.py --reference-date 2026-12-01

What it computes (see REGULATORY_INTELLIGENCE.md for the full catalog):
  Control Leverage (naive Partial counts + greedy marginal set cover),
  Regulatory Convergence Index (Jaccard over ISO-item sets per framework),
  Compliance Compression Ratio, Evidence Burden Index, Exposure Momentum,
  Evidence Decay, Source Authority Score, a lexicographically ordered
  Early-Warning list, Change-Impact Propagation, and dependency concentration.

The scores are analytic summaries of this package's mappings and dates, not
legal conclusions. Exit code is 1 if any package invariant fails
(101 requirements / 387 mappings / 326 Partial / 61 None / 0 Full /
238 High / 149 Medium, per-framework counts), so the script is also a
regression gate on the data it reads.
"""

import argparse
import csv
import json
import math
import sys
from collections import Counter, defaultdict
from datetime import date
from pathlib import Path

PKG = Path(__file__).resolve().parent.parent  # repository root

# Frameworks in package order. The order matters: the greedy set-cover
# tie-break is first appearance in the mappings CSVs scanned in this order.
FRAMEWORKS = ("CA", "EU", "NIST", "CO")
FRAMEWORK_DIRS = {"CA": "california-preview", "EU": "eu-ai-act",
                  "NIST": "nist-ai-rmf", "CO": "colorado"}
# Binding law counts 1.0; voluntary guidance (NIST AI RMF) counts 0.5.
# The weight is a stated prior about enforceability, not a measurement.
FRAMEWORK_WEIGHTS = {"CA": 1.0, "EU": 1.0, "NIST": 0.5, "CO": 1.0}

# Package reference dates. Exposure Momentum is anchored to the package's
# latest verification date (4 Dec 2026) per the brief; Evidence Decay and the
# Early-Warning sort are anchored to the run date unless --reference-date
# pins all of them (that flag reproduces the audit's 1 Dec 2026 snapshot).
PACKAGE_REF_DATE = date(2026, 12, 4)

EXPECTED = {
    "requirements": 101, "mappings": 387,
    "strengths": {"Partial": 326, "None": 61, "Full": 0},
    "confidence": {"High": 238, "Medium": 149},
    "per_framework": {"CA": (40, 123), "EU": (18, 90),
                      "NIST": (37, 127), "CO": (6, 47)},
}


# ---------------------------------------------------------------- data load
def _read_csv(rel):
    with open(PKG / rel, newline="", encoding="utf-8") as fh:
        return list(csv.DictReader(fh))


def load():
    """Read the 8 data CSVs. Returns (mappings, requirements) keyed by framework."""
    mappings, requirements = {}, {}
    for fw in FRAMEWORKS:
        d = FRAMEWORK_DIRS[fw]
        mappings[fw] = _read_csv(f"{d}/data/{fw.lower()}_mappings.csv")
        requirements[fw] = _read_csv(f"{d}/data/{fw.lower()}_requirements.csv")
    return mappings, requirements


def check_invariants(mappings, requirements):
    """Package totals the intelligence layer depends on. Returns a list of failures."""
    failures = []
    n_req = sum(len(v) for v in requirements.values())
    n_map = sum(len(v) for v in mappings.values())
    if n_req != EXPECTED["requirements"]:
        failures.append(f"requirements {n_req} != {EXPECTED['requirements']}")
    if n_map != EXPECTED["mappings"]:
        failures.append(f"mappings {n_map} != {EXPECTED['mappings']}")
    strengths = Counter(r["Match_Strength"]
                        for rows in mappings.values() for r in rows)
    for k, v in EXPECTED["strengths"].items():
        if strengths.get(k, 0) != v:
            failures.append(f"strength {k}: {strengths.get(k, 0)} != {v}")
    conf = Counter(r["Confidence"] for rows in mappings.values() for r in rows)
    for k, v in EXPECTED["confidence"].items():
        if conf.get(k, 0) != v:
            failures.append(f"confidence {k}: {conf.get(k, 0)} != {v}")
    for fw in FRAMEWORKS:
        exp_req, exp_map = EXPECTED["per_framework"][fw]
        if len(requirements[fw]) != exp_req:
            failures.append(f"{fw} requirements {len(requirements[fw])} != {exp_req}")
        if len(mappings[fw]) != exp_map:
            failures.append(f"{fw} mappings {len(mappings[fw])} != {exp_map}")
    return failures


# ------------------------------------------------------- Control Leverage
def control_leverage(mappings):
    """Naive Partial-only counts per control (+ framework breakdown + CLS)
    and the greedy marginal set-cover ordering.

    Greedy tie-break: controls are scanned in first-appearance order in the
    mappings CSVs (CA, then EU, then NIST, then CO, in row order) and the
    first control with the strictly largest marginal gain wins. This is the
    tie-break that reproduces the audit's worked ordering exactly.
    """
    coverage = defaultdict(set)   # control -> {(framework, Req_ID)} Partial only
    first_seen = []               # control IDs in first-appearance order
    seen = set()
    for fw in FRAMEWORKS:
        for r in mappings[fw]:
            if r["Match_Strength"] != "Partial":
                continue
            cid = r["Control_ID"]
            coverage[cid].add((fw, r["Req_ID"]))
            if cid not in seen:
                seen.add(cid)
                first_seen.append(cid)
    all_covered = set().union(*coverage.values()) if coverage else set()

    naive = []
    for cid, reqs in coverage.items():
        by_fw = Counter(fw for fw, _ in reqs)
        cls = sum(FRAMEWORK_WEIGHTS[fw] for fw, _ in reqs)
        naive.append({"control": cid, "partial_requirements": len(reqs),
                      "framework_breakdown": {fw: by_fw.get(fw, 0) for fw in FRAMEWORKS},
                      "leverage_score": cls})
    naive.sort(key=lambda e: (-e["partial_requirements"], -e["leverage_score"], e["control"]))

    uncovered = set(all_covered)
    greedy = []
    remaining = list(first_seen)
    while uncovered:
        best, best_gain = None, -1
        for cid in remaining:
            gain = len(coverage[cid] & uncovered)
            if gain > best_gain:      # strict: first-seen wins ties
                best, best_gain = cid, gain
        uncovered -= coverage[best]
        remaining.remove(best)
        greedy.append({"control": best, "marginal_gain": best_gain,
                       "cumulative_covered": len(all_covered) - len(uncovered),
                       "cumulative_pct": round(100 * (len(all_covered) - len(uncovered))
                                               / len(all_covered), 1)})
    return {"partial_covered_requirements": len(all_covered),
            "controls_with_partial": len(coverage),
            "naive": naive, "greedy": greedy}


# ------------------------------------------- Regulatory Convergence Index
def convergence(mappings):
    """Jaccard similarity over the sets of ISO items used per framework.

    The sets are built from ALL mappings (any Match_Strength): a None row
    still records that the framework's authors considered the item against
    the requirement. Using Partial-only sets instead gives a different
    (lower) index; the all-mappings construction is the one that reproduces
    the audit's values.
    """
    sets = {fw: {r["Control_ID"] for r in mappings[fw]} for fw in FRAMEWORKS}
    pairs = {}
    for i, a in enumerate(FRAMEWORKS):
        for b in FRAMEWORKS[i + 1:]:
            inter = len(sets[a] & sets[b])
            union = len(sets[a] | sets[b])
            pairs[f"{a}-{b}"] = {"intersection": inter, "union": union,
                                 "jaccard": round(inter / union, 4) if union else 1.0}
    mean = round(sum(p["jaccard"] for p in pairs.values()) / len(pairs), 4)
    return {"sets": {fw: len(s) for fw, s in sets.items()},
            "pairs": pairs, "mean": mean}


# ------------------------------------------- Compliance Compression Ratio
def compression(mappings, requirements, leverage):
    """Requirements covered per control (effective version) + distributions.

    The gross per-framework ratio uses ALL requirements in the framework
    (including the 6 unmapped California requirements), matching the audit's
    construction: CA 40/69, EU 18/47, NIST 37/65, CO 6/31.
    """
    covered = leverage["partial_covered_requirements"]
    n_controls = leverage["controls_with_partial"]
    dist = Counter(e["partial_requirements"] for e in leverage["naive"])
    # Greedy marginal ratio at k controls: covered(k) / k.
    greedy = leverage["greedy"]
    gross = {}
    for fw in FRAMEWORKS:
        items = {r["Control_ID"] for r in mappings[fw]}
        n_reqs = len(requirements[fw])
        gross[fw] = {"requirements": n_reqs, "iso_items_used": len(items),
                     "ratio": round(n_reqs / len(items), 2) if items else None}
    return {"effective_ratio": round(covered / n_controls, 2) if n_controls else None,
            "covered_requirements": covered, "controls_with_partial": n_controls,
            "controls_with_zero_partial": 69 - n_controls,
            "per_control_distribution": {str(k): v for k, v in sorted(dist.items())},
            "greedy_ratio_k5": (round(greedy[4]["cumulative_covered"] / 5, 2)
                              if len(greedy) >= 5 else None),
            "greedy_ratio_k8": (round(greedy[7]["cumulative_covered"] / 8, 2)
                              if len(greedy) >= 8 else None),
            "gross_per_framework": gross}


# ----------------------------------------------------- Evidence Burden Index
def evidence_burden(mappings):
    """EBI(req) = n_partial + ceil(total Evidence_Examples chars over the
    requirement's Partial mappings / 500). Characters are counted as stored
    (including spaces); only Partial mappings count, because only they carry
    evidence artifacts.
    """
    by_req = defaultdict(list)
    for fw in FRAMEWORKS:
        for r in mappings[fw]:
            if r["Match_Strength"] == "Partial":
                by_req[(fw, r["Req_ID"])].append(r)
    scores = []
    for (fw, req), rows in by_req.items():
        chars = sum(len(r["Evidence_Examples"] or "") for r in rows)
        scores.append({"framework": fw, "requirement": req,
                       "partial_mappings": len(rows),
                       "evidence_chars": chars,
                       "ebi": len(rows) + math.ceil(chars / 500)})
    scores.sort(key=lambda e: (-e["ebi"], -e["partial_mappings"], e["requirement"]))
    dist = Counter(s["ebi"] for s in scores)
    return {"top10": scores[:10], "distribution": {str(k): v for k, v in sorted(dist.items())},
            "max": scores[0]["ebi"] if scores else 0,
            "median": sorted(s["ebi"] for s in scores)[len(scores) // 2] if scores else 0}


# --------------------------------------------------------- Exposure Momentum
def exposure_momentum(requirements, ref):
    """Requirements by Effective_Date bucket relative to `ref`.

    CAVEAT: Effective_Date means different things per framework (see the root
    README) — the date the duty first bites (California), the earliest
    application date (EU), the statute's effective date (Colorado), or the
    publication date where no duty takes effect (NIST). The buckets below
    compare dates, not duties; read them as "when the dated event falls",
    not "when compliance becomes harder".
    """
    def bucket(d):
        if d <= ref:
            return "already_effective"
        if d <= _add_months(ref, 12):
            return "within_12_months"
        if d <= _add_months(ref, 13):
            return "within_13_months"
        return "beyond_13_months"

    counts, per_fw = Counter(), {}
    for fw in FRAMEWORKS:
        c = Counter()
        for r in requirements[fw]:
            raw = (r["Effective_Date"] or "").strip()
            if not raw:
                # Blank date: the row carries no dated event, so it cannot
                # sit in any bucket. Count it separately and keep going
                # instead of aborting the whole script (Pass 7.2 assembly:
                # RI 5 crashed with ValueError on a blank Effective_Date).
                c["no_effective_date"] += 1
                counts["no_effective_date"] += 1
                continue
            try:
                d = date.fromisoformat(raw)
            except ValueError:
                c["no_effective_date"] += 1
                counts["no_effective_date"] += 1
                continue
            c[bucket(d)] += 1
            counts[bucket(d)] += 1
        per_fw[fw] = dict(c)
    stock = counts["already_effective"]
    # The 13-month figure is CUMULATIVE (everything effective within 13
    # months of the reference date), matching the audit's REM construction:
    # REM(13m) = (within_12m + within_13m) / already_effective.
    cum_13 = counts["within_12_months"] + counts["within_13_months"]
    return {"reference_date": ref.isoformat(),
            "already_effective": stock,
            "within_12_months": counts["within_12_months"],
            "within_13_months": counts["within_13_months"],
            "within_13_months_cumulative": cum_13,
            "beyond_13_months": counts["beyond_13_months"],
            "no_effective_date": counts["no_effective_date"],
            "momentum_12m": round(counts["within_12_months"] / stock, 2) if stock else None,
            "momentum_13m": round(cum_13 / stock, 2) if stock else None,
            "per_framework": per_fw}


def _add_months(d, months):
    m = d.month - 1 + months
    y = d.year + m // 12
    m = m % 12 + 1
    # Clamp the day (e.g. 31 Jan + 1 month -> 28 Feb).
    import calendar
    return date(y, m, min(d.day, calendar.monthrange(y, m)[1]))


# ------------------------------------------------------------- Evidence Decay
# Per-source-class freshness thresholds, in days. A framework's evidence is
# FRESH within its governing class's threshold, DUE within twice the
# threshold, STALE beyond that. The 2x DUE boundary is a stated convention
# of this script, not a legal rule.
DECAY_THRESHOLDS_DAYS = {
    "statute": 365, "regulation": 180, "court docket": 30,
    "guidance": 180, "standards documentation": 365,
    "secondary commentary": 90,
}
# Governing source class per framework (the class the framework's snapshot
# principally rests on).
DECAY_GOVERNING_CLASS = {"CA": "statute", "EU": "regulation",
                         "NIST": "standards documentation", "CO": "statute"}


def decay_status(age_days, threshold_days):
    if age_days <= threshold_days:
        return "FRESH"
    if age_days <= 2 * threshold_days:
        return "DUE"
    return "STALE"


def evidence_decay(mappings, requirements, ref):
    """Per-framework freshness from Snapshot_Date / Last_Reviewed."""
    out = {}
    for fw in FRAMEWORKS:
        dates = [r["Snapshot_Date"] for r in requirements[fw] if r.get("Snapshot_Date")]
        dates += [r["Snapshot_Date"] for r in mappings[fw] if r.get("Snapshot_Date")]
        dates += [r["Last_Reviewed"] for r in requirements[fw] if r.get("Last_Reviewed")]
        dates += [r["Last_Reviewed"] for r in mappings[fw] if r.get("Last_Reviewed")]
        last = max(date.fromisoformat(d) for d in dates)
        age = (ref - last).days
        cls = DECAY_GOVERNING_CLASS[fw]
        threshold = DECAY_THRESHOLDS_DAYS[cls]
        out[fw] = {"governing_class": cls, "threshold_days": threshold,
                   "last_checked": last.isoformat(), "age_days": age,
                   "status": decay_status(age, threshold)}
    # Colorado's docket-dependent items rest on court-docket evidence (30d),
    # not the statute threshold: report that class separately.
    docket_age = (ref - date(2026, 11, 16)).days  # last recorded docket position
    out["CO"]["docket_class"] = {"class": "court docket", "threshold_days": 30,
                                 "last_checked": "2026-11-16",
                                 "age_days": docket_age,
                                 "status": decay_status(docket_age, 30)}
    return out


# -------------------------------------------------------- Source Authority Score
# Lower rank = stronger authority. Ranks 3-4 (government document, court /
# docket record directly read) do not occur as Source_Type values in this
# package; they are listed so the ordering is complete if they appear.
SOURCE_AUTHORITY_RANK = {
    "Official text read": 1,
    "Official URL cited; direct read not confirmed": 2,
    "Secondary (law firm)": 5,
    "Mirror": 6,
}


def source_authority(mappings):
    """Per-framework Source_Type counts + per-requirement weakest rank."""
    per_fw = {}
    weakest = Counter()
    for fw in FRAMEWORKS:
        counts = Counter(r["Source_Type"] for r in mappings[fw])
        per_fw[fw] = dict(counts)
        by_req = defaultdict(list)
        for r in mappings[fw]:
            by_req[r["Req_ID"]].append(r["Source_Type"])
        for req, types in by_req.items():
            ranks = [SOURCE_AUTHORITY_RANK.get(t) for t in types]
            ranks = [x for x in ranks if x is not None]
            weakest[max(ranks) if ranks else "unranked"] += 1
    unranked = sorted({t for rows in mappings.values() for r in rows
                       for t in [r["Source_Type"]] if t not in SOURCE_AUTHORITY_RANK})
    n_mapped_reqs = sum(len({r["Req_ID"] for r in mappings[fw]}) for fw in FRAMEWORKS)
    n_all_reqs = 101  # invariant-checked in check_invariants()
    return {"rank_order": ["Official text read",
                           "Official URL cited; direct read not confirmed",
                           "Secondary (law firm)", "Mirror"],
            "per_framework_counts": per_fw,
            "weakest_rank_per_requirement": {str(k): v for k, v in sorted(weakest.items(), key=lambda kv: str(kv[0]))},
            "requirements_with_mappings": n_mapped_reqs,
            "requirements_without_mappings": n_all_reqs - n_mapped_reqs,
            "unranked_source_types": unranked}


# -------------------------------------------------------------- Early Warning
# Watch items encoded as data, drawn ONLY from the package's triage /
# methodology docs. Fields: id, trigger date (or None), litigation pending,
# blast radius (requirements affected), evidence_checked (last recorded
# check of the item's underlying evidence), source file ref, note.
WATCH_ITEMS = [
    {"id": "CO-U-05", "title": "PI motion / docket position (X. AI LLC v. Weiser)",
     "trigger": "2026-12-17", "litigation": True, "blast_radius": 6,
     "evidence_checked": "2026-11-16",
     "source": "colorado/docs/triage.md (CO-U-05 row)",
     "note": "14-day bar, 28-day PI-motion clock and PI-motion-filed all rest on secondary reporting; DOJ intervention verified 4 Dec 2026. Dated watch: if 19 Nov 2026 counts as 'final adoption', xAI's PI motion is due 17 Dec 2026."},
    {"id": "CO-U-02", "title": "Enforcement stay — 14-day bar / 28-day clock",
     "trigger": "2026-12-17", "litigation": True, "blast_radius": 6,
     "evidence_checked": "2026-11-23",
     "source": "colorado/docs/triage.md (CO-U-02 row)",
     "note": "Stay bars the AG from initiating enforcement for violations on/before 14 days after the court rules on the PI motion; motion due within 28 days after 'final adoption'."},
    {"id": "CO-EFF-2027", "title": "SB 26-189 remaining sections take effect",
     "trigger": "2027-01-01", "litigation": False, "blast_radius": 6,
     "evidence_checked": "2026-12-04",
     "source": "colorado/README.md; colorado/docs/triage.md",
     "note": "All six CO duties take effect 1 Jan 2027; deployer-disclosure, consumer-rights and AG-enforcement sections already in effect since signing (14 May 2026)."},
    {"id": "CO-U-01", "title": "AG rules (4 CCR 904-6) not final",
     "trigger": "2027-01-01", "litigation": False, "blast_radius": 3,
     "evidence_checked": "2026-11-23",
     "source": "colorado/docs/triage.md (CO-U-01 row)",
     "note": "Adopted 19 Nov 2026; eDocket 2026-00360 'Filing pending' as checked 23 Nov 2026. Bears on CO-1701, CO-1704, CO-1705."},
    {"id": "CA-U-11", "title": "Codified Gov. Code §§8898–8898.4 / §§11549.80–11549.86 re-check",
     "trigger": "2027-01-01", "litigation": False, "blast_radius": 2,
     "evidence_checked": "2026-11-24",
     "source": "california-preview/docs/triage.md (U-11 row)",
     "note": "Chapters take effect 1 Jan 2027 and are not yet codified as active law. Bears on CA-SB813-8898 and CA-AB1405-11549-82."},
    {"id": "CA-U-05", "title": "Ninth Circuit decision No. 26-1591 (SB 53)",
     "trigger": None, "litigation": True, "blast_radius": 7,
     "evidence_checked": "2026-11-21",
     "source": "california-preview/docs/triage.md (U-05 row)",
     "note": "Argued 18 Nov 2026; no decision found as of 21 Nov 2026. Bears on the 7 SB 53 requirements."},
    {"id": "N-02", "title": "AI RMF revision (White House AI Action Plan)",
     "trigger": "2027-02-18", "litigation": False, "blast_radius": 37,
     "evidence_checked": "2026-12-01",
     "source": "nist-ai-rmf/docs/triage.md (N-02 row)",
     "note": "No revised version, draft or publication date found as of 1 Dec 2026. A revision changes the requirement text itself; re-check at the next check (18 Feb 2027)."},
    {"id": "EU-ANNEX-III-2027", "title": "Annex III high-risk classifications apply",
     "trigger": "2027-12-02", "litigation": False, "blast_radius": 14,
     "evidence_checked": "2026-12-01",
     "source": "eu-ai-act/docs/triage.md; eu-ai-act/data/eu_requirements.csv",
     "note": "14 EU requirements carry Effective_Date 2027-12-02 (Annex III application)."},
    {"id": "CO-U-03", "title": "$20,000 penalty figure — direct codified read outstanding",
     "trigger": None, "litigation": False, "blast_radius": 6,
     "evidence_checked": "2026-12-03",
     "source": "colorado/docs/triage.md (CO-U-03 row)",
     "note": "General enforcement provision (CRS §6-1-112(1)(a)); the triage does not scope it to specific rows, so the blast radius is all 6 CO requirements. Corroborated by the Final Fiscal Note (8 Sep 2026, p. 5), checked 3 Dec 2026."},
    {"id": "EU-U-05", "title": "Commission deliverables publication status",
     "trigger": "2027-02-18", "litigation": False, "blast_radius": 5,
     "evidence_checked": "2026-12-01",
     "source": "eu-ai-act/docs/triage.md (EU-U-05 row)",
     "note": "Art. 6(5) guidelines (final unverified; due 2 Feb 2026), Art. 11(1) form, Art. 27(5) FRIA template, Art. 53(1)(d) template, Art. 72(3) PMM guidance (due 2 Sep 2027), Art. 73(7) guidance. Bears on ART6, ART11, ART27, ART53, ART72."},
    {"id": "CA-U-10", "title": "Labor Commissioner guidance on SB 947",
     "trigger": "2027-07-01", "litigation": False, "blast_radius": 4,
     "evidence_checked": "2026-11-21",
     "source": "california-preview/docs/triage.md (U-10 row)",
     "note": "No guidance found; re-checked 21 Nov 2026. Bears on the 4 SB 947 requirements."},
    {"id": "CA-U-08", "title": "AG §22757.3(c) report-receipt mechanism",
     "trigger": None, "litigation": False, "blast_radius": 4,
     "evidence_checked": "2026-11-21",
     "source": "california-preview/docs/triage.md (U-08 row)",
     "note": "Whether the mechanism exists is unverified; not found on oag.ca.gov as of 21 Nov 2026. Bears on the 4 §22757.3 requirements."},
    {"id": "CA-U-09", "title": "Codified Lab. Code §§1520–1526.7 display",
     "trigger": "2027-07-01", "litigation": False, "blast_radius": 4,
     "evidence_checked": "2026-11-24",
     "source": "california-preview/docs/triage.md (U-09 row)",
     "note": "Code pages opened 24 Nov 2026 but body text did not render; substance matches via the SB 947 chaptered text. Re-check on/after 1 Jul 2027, when the sections become operative."},
    {"id": "CO-U-04", "title": "Adopted rules text (4 CCR 904-6) not read",
     "trigger": None, "litigation": False, "blast_radius": 3,
     "evidence_checked": "2026-11-23",
     "source": "colorado/docs/triage.md (CO-U-04 row)",
     "note": "Text not read and rules not final, so no requirement rests on them. Bears on CO-1701, CO-1704, CO-1705."},
    {"id": "CA-U-06", "title": "§7157 / §7124 submission portals live",
     "trigger": "2028-04-01", "litigation": False, "blast_radius": 2,
     "evidence_checked": "2026-11-24",
     "source": "california-preview/docs/triage.md (U-06 row)",
     "note": "Searched cppa.ca.gov 24 Nov 2026, no live portal URLs found; first §7157 submissions and phased §7124 certifications from 1 Apr 2028. Bears on CA-ADMT-7157 and CA-CCPA-CYBER-7124."},
]


def early_warning(ref):
    """Lexicographic sort (NOT weighted) of the dated watch items.

    Sort key, in order: (1) dated trigger within 30 days of the reference
    date (overdue triggers count as within-window) first; (2) litigation
    pending; (3) blast radius (requirements affected) descending;
    (4) evidence freshness ascending (stalest evidence first).
    """
    def key(item):
        trigger = date.fromisoformat(item["trigger"]) if item["trigger"] else None
        due_soon = 0 if (trigger is not None and (trigger - ref).days <= 30) else 1
        litig = 0 if item["litigation"] else 1
        age = (ref - date.fromisoformat(item["evidence_checked"])).days
        return (due_soon, litig, -item["blast_radius"], -age)

    ordered = []
    for rank, item in enumerate(sorted(WATCH_ITEMS, key=key), start=1):
        trigger = date.fromisoformat(item["trigger"]) if item["trigger"] else None
        age = (ref - date.fromisoformat(item["evidence_checked"])).days
        reasons = []
        if trigger is not None and (trigger - ref).days <= 30:
            reasons.append(f"trigger {trigger.isoformat()} is "
                           f"{(trigger - ref).days}d from reference date (<=30d)")
        if item["litigation"]:
            reasons.append("litigation pending")
        reasons.append(f"blast radius {item['blast_radius']} requirements")
        reasons.append(f"evidence {age}d old")
        ordered.append({**item, "rank": rank, "evidence_age_days": age,
                        "sort_reasons": reasons})
    return ordered


# ------------------------------------------------- Change-Impact Propagation
def impact(mappings, requirement_id):
    """Graph traversal: requirement -> its mappings -> controls -> other
    requirements sharing those controls -> frameworks touched.

    Both the all-strength traversal and the Partial-only traversal are
    reported; the all-strength traversal is the primary result.
    """
    all_rows = [r for rows in mappings.values() for r in rows]
    if not any(r["Req_ID"] == requirement_id for r in all_rows):
        return None

    def traverse(rows):
        ctrls = {r["Control_ID"] for r in rows if r["Req_ID"] == requirement_id}
        others = {r["Req_ID"] for r in rows if r["Control_ID"] in ctrls}
        fws = sorted({fw for fw in FRAMEWORKS
                      for r in mappings[fw] if r["Req_ID"] in others})
        return {"controls": sorted(ctrls), "control_count": len(ctrls),
                "affected_requirements": sorted(others),
                "affected_count": len(others),
                "other_requirements": len(others) - 1,
                "frameworks_touched": fws}

    partial_rows = [r for r in all_rows if r["Match_Strength"] == "Partial"]
    return {"requirement": requirement_id,
            "all_strengths": traverse(all_rows),
            "partial_only": traverse(partial_rows)}


# ----------------------------------------------------- Dependency concentration
def dependency_concentration(mappings, leverage):
    """5 controls mapping to the most distinct requirements (Partial only)
    and 5 requirements with the largest control fan-out."""
    top_controls = [{"control": e["control"],
                     "partial_requirements": e["partial_requirements"],
                     "framework_breakdown": e["framework_breakdown"]}
                    for e in leverage["naive"][:5]]
    fan_all, fan_partial = defaultdict(set), defaultdict(set)
    for fw in FRAMEWORKS:
        for r in mappings[fw]:
            fan_all[(fw, r["Req_ID"])].add(r["Control_ID"])
            if r["Match_Strength"] == "Partial":
                fan_partial[(fw, r["Req_ID"])].add(r["Control_ID"])
    top_reqs = []
    for (fw, req), ctrls in sorted(fan_all.items(), key=lambda kv: -len(kv[1]))[:5]:
        top_reqs.append({"framework": fw, "requirement": req,
                         "controls_all_strengths": len(ctrls),
                         "controls_partial_only": len(fan_partial[(fw, req)])})
    return {"top_controls_by_partial_requirements": top_controls,
            "top_requirements_by_control_fanout": top_reqs}


# ------------------------------------------------------------------- main
def compute(ref, rem_ref):
    mappings, requirements = load()
    failures = check_invariants(mappings, requirements)
    lev = control_leverage(mappings)
    results = {
        "reference_date": ref.isoformat(),
        "package_reference_date": PACKAGE_REF_DATE.isoformat(),
        "invariants_ok": not failures,
        "invariant_failures": failures,
        "control_leverage": lev,
        "regulatory_convergence_index": convergence(mappings),
        "compliance_compression_ratio": compression(mappings, requirements, lev),
        "evidence_burden_index": evidence_burden(mappings),
        "exposure_momentum": exposure_momentum(requirements, rem_ref),
        "evidence_decay": evidence_decay(mappings, requirements, ref),
        "source_authority": source_authority(mappings),
        "early_warning": early_warning(ref),
        "dependency_concentration": dependency_concentration(mappings, lev),
    }
    return results, mappings


def _print(results):
    lev = results["control_leverage"]
    print("== Control Leverage (Partial only) ==")
    print(f"Partial-covered requirements: {lev['partial_covered_requirements']}; "
          f"controls with >=1 Partial: {lev['controls_with_partial']}")
    print("Naive top 5 (control: n Partial, framework CA/EU/NIST/CO, CLS):")
    for e in lev["naive"][:5]:
        b = e["framework_breakdown"]
        print(f"  {e['control']}: {e['partial_requirements']} "
              f"(CA {b['CA']}, EU {b['EU']}, NIST {b['NIST']}, CO {b['CO']}), "
              f"CLS {e['leverage_score']}")
    print("Greedy marginal set cover (control: +gain, cumulative):")
    for i, g in enumerate(lev["greedy"][:8], start=1):
        print(f"  {i}. {g['control']}: +{g['marginal_gain']} -> "
              f"{g['cumulative_covered']}/{lev['partial_covered_requirements']} "
              f"({g['cumulative_pct']}%)")
    print(f"  ... {len(lev['greedy'])} controls cover all "
          f"{lev['partial_covered_requirements']} Partial-covered requirements.")

    rci = results["regulatory_convergence_index"]
    print("\n== Regulatory Convergence Index (Jaccard, all mappings) ==")
    print(f"ISO-item sets: {rci['sets']}")
    for pair, v in rci["pairs"].items():
        print(f"  {pair}: {v['intersection']}/{v['union']} = {v['jaccard']}")
    print(f"  mean: {rci['mean']}")

    ccr = results["compliance_compression_ratio"]
    print("\n== Compliance Compression Ratio ==")
    print(f"Effective: {ccr['covered_requirements']} covered requirements / "
          f"{ccr['controls_with_partial']} controls with >=1 Partial = {ccr['effective_ratio']}")
    print(f"Greedy marginal: k=5 -> {ccr['greedy_ratio_k5']}, k=8 -> {ccr['greedy_ratio_k8']}")
    print(f"Gross per framework (requirements / ISO items used): "
          + ", ".join(f"{fw} {v['requirements']}/{v['iso_items_used']}={v['ratio']}"
                      for fw, v in ccr["gross_per_framework"].items()))
    print(f"Per-control Partial-requirement distribution: {ccr['per_control_distribution']}; "
          f"{ccr['controls_with_zero_partial']} controls have zero Partial.")

    ebi = results["evidence_burden_index"]
    print("\n== Evidence Burden Index (top 10) ==")
    for e in ebi["top10"]:
        print(f"  {e['requirement']}: EBI {e['ebi']} "
              f"({e['partial_mappings']} Partial, {e['evidence_chars']} evidence chars)")
    print(f"  distribution: {ebi['distribution']}; max {ebi['max']}, median {ebi['median']}")

    rem = results["exposure_momentum"]
    print(f"\n== Exposure Momentum (reference {rem['reference_date']}) ==")
    print(f"Already effective: {rem['already_effective']}; within 12 months: "
          f"+{rem['within_12_months']} (REM {rem['momentum_12m']}); within 13 months "
          f"(cumulative): +{rem['within_13_months_cumulative']} (REM {rem['momentum_13m']}); "
          f"beyond 13 months: {rem['beyond_13_months']}")
    print("  Caveat: Effective_Date means different things per framework "
          "(see root README); these buckets compare dates, not duties.")

    print(f"\n== Evidence Decay (as of {results['reference_date']}) ==")
    for fw, v in results["evidence_decay"].items():
        print(f"  {fw}: {v['status']} ({v['governing_class']}, threshold "
              f"{v['threshold_days']}d, last checked {v['last_checked']}, age {v['age_days']}d)")
    print(f"  CO docket class: {results['evidence_decay']['CO']['docket_class']['status']} "
          f"(court docket, threshold 30d, last checked "
          f"{results['evidence_decay']['CO']['docket_class']['last_checked']}, age "
          f"{results['evidence_decay']['CO']['docket_class']['age_days']}d)")

    sa = results["source_authority"]
    print("\n== Source Authority Score ==")
    print("Rank order: " + " > ".join(sa["rank_order"]))
    for fw, counts in sa["per_framework_counts"].items():
        print(f"  {fw}: {counts}")
    print(f"  weakest rank per requirement: {sa['weakest_rank_per_requirement']} "
          f"({sa['requirements_with_mappings']} requirements with mappings; "
          f"{sa['requirements_without_mappings']} without mappings carry no rank)")
    if sa["unranked_source_types"]:
        print(f"  UNRANKED Source_Type values present: {sa['unranked_source_types']}")

    print(f"\n== Early Warning (lexicographic, as of {results['reference_date']}) ==")
    for item in results["early_warning"]:
        trig = item["trigger"] or "no dated trigger"
        print(f"  {item['rank']:2d}. {item['id']} — {item['title']} "
              f"(trigger {trig}; blast {item['blast_radius']} reqs) — "
              + "; ".join(item["sort_reasons"]))

    dc = results["dependency_concentration"]
    print("\n== Dependency concentration ==")
    print("Top 5 controls by distinct Partial requirements:")
    for e in dc["top_controls_by_partial_requirements"]:
        print(f"  {e['control']}: {e['partial_requirements']}")
    print("Top 5 requirements by control fan-out (all strengths / Partial only):")
    for e in dc["top_requirements_by_control_fanout"]:
        print(f"  {e['requirement']}: {e['controls_all_strengths']} / {e['controls_partial_only']}")


def main(argv=None):
    ap = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    ap.add_argument("--json", metavar="PATH", default=None,
                    help="write the full results JSON to PATH")
    ap.add_argument("--impact", metavar="REQ_ID", default=None,
                    help="print the change-impact traversal for one requirement")
    ap.add_argument("--reference-date", metavar="YYYY-MM-DD", default=None,
                    help="reference date for decay / early-warning / momentum "
                         "(default: today; momentum otherwise uses 2026-12-04)")
    args = ap.parse_args(argv)

    ref = date.fromisoformat(args.reference_date) if args.reference_date else date.today()
    rem_ref = ref if args.reference_date else PACKAGE_REF_DATE

    results, mappings = compute(ref, rem_ref)
    if results["invariant_failures"]:
        print("INVARIANT FAILURES: " + "; ".join(results["invariant_failures"]),
              file=sys.stderr)
        return 1

    if args.impact:
        imp = impact(mappings, args.impact)
        if imp is None:
            print(f"unknown requirement: {args.impact}", file=sys.stderr)
            return 1
        print(json.dumps(imp, indent=2))
        a = imp["all_strengths"]
        print(f"\nImpact of {args.impact}: {a['control_count']} controls, "
              f"{a['affected_count']} requirements affected "
              f"({a['other_requirements']} others), frameworks: "
              f"{', '.join(a['frameworks_touched'])}")
        print(f"Partial-only: {imp['partial_only']['control_count']} controls, "
              f"{imp['partial_only']['affected_count']} requirements affected.")
        if args.json:
            Path(args.json).write_text(json.dumps({**results, "impact": imp}, indent=2))
            print(f"wrote {args.json}")
        return 0

    _print(results)
    if args.json:
        Path(args.json).write_text(json.dumps(results, indent=2))
        print(f"\nwrote {args.json}")
    return 0


if __name__ == "__main__":
    sys.exit(main())
