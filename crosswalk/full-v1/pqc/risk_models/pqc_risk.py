"""PQC risk prioritisation model (Pass 7.1, Workstream M).

Problem
-------
An organisation deciding *where to start* a post-quantum cryptography
(PQC) migration needs a prioritisation that separates three different
questions that are routinely collapsed into one number:

* How exposed is our cryptography to a future quantum break?
* How urgent is the data at stake (does it need to stay secret longer
  than a migration takes)?
* How ready / how hard is the migration itself, and how much of it
  depends on third parties?

A single opaque "PQC risk score" hides which of those questions is
driving the answer, so a high score can mean "urgent data, easy fix"
or "low urgency, impossible fix" and the reader cannot tell. This
module therefore produces **six separate scores** and refuses to
collapse them: the overall transition priority (F) is a *published,
labelled* weighted mean of the three risk-side scores only (A, B, E),
and it must always be presented alongside A-E, never alone.

What this module does NOT do
----------------------------
It does **not** predict the arrival date of a cryptanalytically
relevant quantum computer (CRQC). No estimate of that date appears
anywhere in this module, and no score depends on one. The
harvest-now-decrypt-later (HNDL) reasoning follows Mosca's inequality
(X + Y > Z, where X is the years data must stay confidential, Y the
years migration takes, and Z the years until a CRQC exists): this
module measures X and Y and reports their sum as the *harvest window*,
a plain arithmetic quantity. Comparing that window with any Z is the
assessor's judgement call, made outside this module, and any Z the
assessor uses must be stated as an assumption, never as a finding of
this model.

Scores are not compliance, certification, or proof of security. A
high readiness score (C) means the organisation reports the pieces
for migration are in place; it says nothing about whether any legal
duty is met. A low exposure score (A) means little quantum-vulnerable
cryptography was *reported*; it is not evidence that none exists.

Mathematical foundation
------------------------
Weighted multi-criteria scoring over ordinal and numeric inputs —
the established family that includes evidence-quality composites
(GRADE-style decomposed scoring) and ordinal vulnerability scoring
(CVSS-style). **Classification: original implementation of an
established idea, not a novel algorithm.** The factor set, the
grouping into six scores, and the weights are built for this
package's PQC problem; the technique (normalise each factor to
[0, 1], take a published weighted mean, band the result) is standard
and is not claimed as original.

Each input factor is normalised to [0, 1]:

* Ordinal factors (0-4 scales): ``value / 4``.
* Lifetime (years): ``min(years, LIFETIME_CAP_YEARS) / LIFETIME_CAP_YEARS``
  with the cap at 25 years (urgency saturates beyond a 25-year
  confidentiality horizon — a judgement call, stated here).
* Lead time (years): ``min(years, LEAD_TIME_CAP_YEARS) / LEAD_TIME_CAP_YEARS``
  with the cap at 10 years (a migration longer than a decade is
  treated as maximally long — a judgement call, stated here).

Each score is the weighted mean of its normalised factors, scaled to
0-100. Weights are published in ``SCORE_WEIGHTS`` below and in
``RISK_MODEL.md``; where a weight is a judgement call rather than
derived from data, the documentation says so. No weight is calibrated
against incident data: no such calibration dataset exists for PQC
migration, and claiming one would be fabrication.

Missing data: an input whose value is ``None`` or whose evidence is
``"unknown"`` is excluded from the score and its weight is
renormalised over the answered inputs. A score needs at least 50% of
its nominal weight answered; otherwise the score is ``None``
("insufficient data") rather than a number. Missing inputs are always
named in the output.

Evidence vs estimate: every input carries an evidence level —
``"verified"`` (documented evidence seen: inventory extract, contract,
test report), ``"reported"`` (a stakeholder asserted it, no artifact
seen), ``"estimated"`` (analyst judgement, no source), or
``"unknown"`` (not answered). Each score carries a *basis* label:
``"evidence-based"`` (every answered input verified),
``"mixed"`` (verified and/or reported, no estimates),
``"estimated"`` (at least one estimated input). A score labelled
"estimated" is an estimate, not a finding; the output says so.
Confidence per score is the weight-averaged evidence strength
(verified 1.0, reported 0.7, estimated 0.4) over answered inputs.

Standard library only, no network, deterministic: no randomness, no
wall-clock dependence. Scoring depends only on the assessment dict
passed in.
"""

import math

__version__ = "1.0"

# ---------------------------------------------------------------------------
# Input schema
# ---------------------------------------------------------------------------
# Ordinal factors use a 0-4 scale. The scale points are defined in
# RISK_MODEL.md; the labels here are the short form used in outputs.
ORDINAL_FIELDS = (
    "data_sensitivity",
    "harvest_exposure",
    "crypto_dependency",
    "business_criticality",
    "regulatory_significance",
    "system_exposure",
    "third_party_dependency",
    "migration_complexity",
    "pqc_alternatives_available",
    "operational_disruption",
    "crypto_agility",
    "supplier_pqc_readiness",
)

# Numeric factors, in years.
YEARS_FIELDS = (
    "data_lifetime_years",
    "replacement_lead_time_years",
)

ALL_FIELDS = ORDINAL_FIELDS + YEARS_FIELDS

# Normalisation caps (judgement calls — see module docstring).
LIFETIME_CAP_YEARS = 25.0
LEAD_TIME_CAP_YEARS = 10.0

EVIDENCE_LEVELS = ("verified", "reported", "estimated", "unknown")
# Evidence strength used for the confidence computation.
EVIDENCE_STRENGTH = {"verified": 1.0, "reported": 0.7,
                     "estimated": 0.4, "unknown": 0.0}

# Minimum share of a score's nominal weight that must be answered
# before the score is computed at all. Below this, the score is None.
MIN_ANSWERED_WEIGHT = 0.5

# ---------------------------------------------------------------------------
# The six scores: (key, title, weights {field: weight}, inverted fields)
# ---------------------------------------------------------------------------
# "Inverted" fields are those where a larger raw value means a LOWER
# score: for readiness (C), available alternatives / agility / supplier
# readiness / a short lead time all raise readiness, so the lead-time
# factor is inverted (1 - normalised). For third-party risk (E), a
# supplier that is PQC-ready lowers the risk, so supplier readiness is
# inverted there.
SCORE_DEFS = {
    # A. Cryptographic quantum exposure: how much quantum-vulnerable
    # public-key cryptography is in use, and how reachable it is.
    "A": {
        "title": "Cryptographic quantum exposure",
        "weights": {"crypto_dependency": 0.45,
                    "system_exposure": 0.30,
                    "harvest_exposure": 0.25},
        "inverted": (),
        "bands": (("Low", 0, 25), ("Moderate", 25, 50),
                  ("High", 50, 75), ("Critical", 75, 101)),
    },
    # B. Data confidentiality urgency: how much is at stake if data
    # captured today is decrypted later (Mosca X and harvest exposure).
    "B": {
        "title": "Data confidentiality urgency",
        "weights": {"data_sensitivity": 0.35,
                    "data_lifetime_years": 0.35,
                    "harvest_exposure": 0.30},
        "inverted": (),
        "bands": (("Low", 0, 25), ("Moderate", 25, 50),
                  ("High", 50, 75), ("Critical", 75, 101)),
    },
    # C. Migration readiness: how far the pieces for migration are in
    # place. Higher is better. NOT a risk score; read it alongside D.
    "C": {
        "title": "Migration readiness",
        "weights": {"pqc_alternatives_available": 0.35,
                    "crypto_agility": 0.30,
                    "supplier_pqc_readiness": 0.20,
                    "replacement_lead_time_years": 0.15},
        "inverted": ("replacement_lead_time_years",),
        "bands": (("Not ready", 0, 25), ("Early", 25, 50),
                  ("Developing", 50, 75), ("Ready", 75, 101)),
    },
    # D. Migration complexity: how hard the migration will be.
    "D": {
        "title": "Migration complexity",
        "weights": {"migration_complexity": 0.45,
                    "replacement_lead_time_years": 0.30,
                    "operational_disruption": 0.25},
        "inverted": (),
        "bands": (("Low", 0, 25), ("Moderate", 25, 50),
                  ("High", 50, 75), ("Very high", 75, 101)),
    },
    # E. Third-party dependency risk: how much of the transition is
    # outside the organisation's direct control.
    "E": {
        "title": "Third-party dependency risk",
        "weights": {"third_party_dependency": 0.50,
                    "supplier_pqc_readiness": 0.30,
                    "operational_disruption": 0.20},
        "inverted": ("supplier_pqc_readiness",),
        "bands": (("Low", 0, 25), ("Moderate", 25, 50),
                  ("High", 50, 75), ("Critical", 75, 101)),
    },
    # F. Overall PQC transition priority: a PUBLISHED weighted mean of
    # the three risk-side scores only (A 0.40, B 0.40, E 0.20).
    # Readiness (C) and complexity (D) are deliberately NOT in the
    # arithmetic: they change sequencing (when / how), not whether the
    # risk matters. F must always be presented with A-E alongside;
    # on its own it is exactly the opaque single score this model
    # refuses to produce.
    "F": {
        "title": "Overall PQC transition priority",
        "weights": {"A": 0.40, "B": 0.40, "E": 0.20},
        "inverted": (),
        "bands": (("Low", 0, 25), ("Moderate", 25, 50),
                  ("High", 50, 75), ("Critical", 75, 101)),
        "composite_of": ("A", "B", "E"),
    },
}

# Publish the weights in one place for RISK_MODEL.md to quote.
SCORE_WEIGHTS = {k: dict(v["weights"]) for k, v in SCORE_DEFS.items()}

LIMITATION_NOTICES = (
    "This model does not predict the arrival date of a "
    "cryptanalytically relevant quantum computer (CRQC). No CRQC date "
    "is assumed, estimated, or implied by any score.",
    "Scores are prioritisation aids, not compliance, certification, "
    "or proof of security. A high readiness score (C) does not mean "
    "any legal duty is met; a low exposure score (A) does not prove "
    "no quantum-vulnerable cryptography exists.",
    "Weights are judgement calls published for challenge, not "
    "calibrated against incident data: no calibration dataset exists "
    "for PQC migration outcomes.",
    "Scores labelled 'estimated' rest on analyst judgement, not "
    "evidence, and must be treated as estimates.",
)


# ---------------------------------------------------------------------------
# Validation and normalisation
# ---------------------------------------------------------------------------
def _parse_input(field, raw):
    """Normalise one raw input to ``(value, evidence)``.

    Accepts a bare value (evidence defaults to ``"estimated"`` — the
    conservative default: an unattributed number is a judgement, not a
    finding) or a ``{"value": ..., "evidence": ...}`` dict. Returns
    ``(None, "unknown")`` for missing input. Raises ValueError on
    anything malformed.
    """
    if raw is None:
        return None, "unknown"
    if isinstance(raw, dict):
        if set(raw) - {"value", "evidence"}:
            raise ValueError(
                f"{field}: unexpected keys {sorted(set(raw) - {'value', 'evidence'})}")
        value = raw.get("value")
        evidence = raw.get("evidence", "estimated")
        if value is None:
            return None, "unknown"
    else:
        value, evidence = raw, "estimated"
    if evidence not in EVIDENCE_LEVELS:
        raise ValueError(f"{field}: unknown evidence level {evidence!r}")
    if evidence == "unknown":
        return None, "unknown"
    if field in ORDINAL_FIELDS:
        if isinstance(value, bool) or not isinstance(value, int):
            raise ValueError(f"{field}: ordinal value must be an int 0-4, got {value!r}")
        if not 0 <= value <= 4:
            raise ValueError(f"{field}: ordinal value out of range 0-4: {value}")
    elif field in YEARS_FIELDS:
        if isinstance(value, bool) or not isinstance(value, (int, float)):
            raise ValueError(f"{field}: years value must be a number, got {value!r}")
        if math.isnan(value) or math.isinf(value) or value < 0:
            raise ValueError(f"{field}: years value must be a finite number >= 0, got {value!r}")
        value = float(value)
    return value, evidence


def validate_assessment(assessment):
    """Validate an assessment dict; return ``{field: (value, evidence)}``.

    Unknown field names raise ValueError (a typo must not silently
    drop an input). Missing fields are ``(None, "unknown")``.
    """
    if not isinstance(assessment, dict):
        raise ValueError("assessment must be a dict")
    unknown = sorted(set(assessment) - set(ALL_FIELDS))
    if unknown:
        raise ValueError(f"unknown assessment fields: {unknown}")
    return {f: _parse_input(f, assessment.get(f)) for f in ALL_FIELDS}


def _normalise(field, value):
    """Map a raw input value to [0, 1]."""
    if field in ORDINAL_FIELDS:
        return value / 4.0
    if field == "data_lifetime_years":
        return min(value, LIFETIME_CAP_YEARS) / LIFETIME_CAP_YEARS
    if field == "replacement_lead_time_years":
        return min(value, LEAD_TIME_CAP_YEARS) / LEAD_TIME_CAP_YEARS
    raise ValueError(f"cannot normalise unknown field {field!r}")


def band_for(score_key, value):
    """Band label for a score value (0-100) under that score's bands."""
    if value is None:
        return "Insufficient data"
    for label, lo, hi in SCORE_DEFS[score_key]["bands"]:
        if lo <= value < hi:
            return label
    return SCORE_DEFS[score_key]["bands"][-1][0]


# ---------------------------------------------------------------------------
# Scoring
# ---------------------------------------------------------------------------
def _score_from_factors(parsed, weights, inverted):
    """Weighted mean over answered factors.

    Returns ``(value, confidence, basis, used, missing, weights_used)``
    or ``(None, None, "insufficient data", used, missing, {})`` when
    less than MIN_ANSWERED_WEIGHT of the nominal weight is answered.
    """
    used, missing, weights_used = [], [], {}
    weighted_sum = 0.0
    weight_total = 0.0
    conf_sum = 0.0
    evidence_seen = set()
    for field, weight in weights.items():
        value, evidence = parsed[field]
        if value is None:
            missing.append(field)
            continue
        norm = _normalise(field, value)
        if field in inverted:
            norm = 1.0 - norm
        weighted_sum += weight * norm
        weight_total += weight
        conf_sum += weight * EVIDENCE_STRENGTH[evidence]
        evidence_seen.add(evidence)
        used.append(field)
        weights_used[field] = weight
    if weight_total < MIN_ANSWERED_WEIGHT - 1e-9:
        return None, None, "insufficient data", used, missing, weights_used
    # Renormalise over answered inputs only.
    value = round(100.0 * weighted_sum / weight_total, 1)
    confidence = round(conf_sum / weight_total, 2)
    if evidence_seen == {"verified"}:
        basis = "evidence-based"
    elif "estimated" in evidence_seen:
        basis = "estimated"
    else:
        basis = "mixed"
    return value, confidence, basis, used, missing, weights_used


def mosca_window(parsed):
    """Harvest window X + Y in years (Mosca's inequality, left side).

    X = data confidentiality lifetime; Y = replacement lead time.
    Returns None if either is unknown. This is plain arithmetic on
    the assessor's own inputs. It is NOT a prediction: whether
    X + Y exceeds the time until a CRQC (Z) depends on Z, which this
    module never supplies. The assessor must state any Z they compare
    against as their own assumption.
    """
    lifetime, _ = parsed["data_lifetime_years"]
    lead, _ = parsed["replacement_lead_time_years"]
    if lifetime is None or lead is None:
        return None
    return round(lifetime + lead, 1)


def score_system(assessment):
    """Score one system/asset assessment. Returns a result dict.

    The result always carries all six scores (A-F), each with its
    value (0-100 or None), band, basis, confidence, the inputs used
    and missing, and the weights applied — plus the Mosca harvest
    window, the overall confidence, the limiting (lowest-confidence)
    score, and the standing limitation notices.
    """
    parsed = validate_assessment(assessment)
    scores = {}
    for key in ("A", "B", "C", "D", "E"):
        spec = SCORE_DEFS[key]
        value, confidence, basis, used, missing, weights_used = \
            _score_from_factors(parsed, spec["weights"], spec["inverted"])
        scores[key] = {
            "value": value,
            "band": band_for(key, value),
            "basis": basis,
            "confidence": confidence,
            "inputs_used": used,
            "inputs_missing": missing,
            "weights_applied": weights_used,
        }
    # F: published weighted mean of the risk-side scores A, B, E.
    # A component score that is None (insufficient data) is excluded
    # and the remaining weights renormalised; F itself is None unless
    # at least MIN_ANSWERED_WEIGHT of its nominal weight is present.
    f_weights = SCORE_DEFS["F"]["weights"]
    f_sum = 0.0
    f_total = 0.0
    f_conf_sum = 0.0
    f_used, f_missing = [], []
    f_basis_inputs = set()
    for comp, weight in f_weights.items():
        comp_score = scores[comp]
        if comp_score["value"] is None:
            f_missing.append(comp)
            continue
        f_sum += weight * comp_score["value"]
        f_total += weight
        f_conf_sum += weight * (comp_score["confidence"] or 0.0)
        f_basis_inputs.add(comp_score["basis"])
        f_used.append(comp)
    if f_total < MIN_ANSWERED_WEIGHT - 1e-9:
        f_value, f_conf, f_basis = None, None, "insufficient data"
    else:
        f_value = round(f_sum / f_total, 1)
        f_conf = round(f_conf_sum / f_total, 2)
        if f_basis_inputs == {"evidence-based"}:
            f_basis = "evidence-based"
        elif "estimated" in f_basis_inputs:
            f_basis = "estimated"
        else:
            f_basis = "mixed"
    scores["F"] = {
        "value": f_value,
        "band": band_for("F", f_value),
        "basis": f_basis,
        "confidence": f_conf,
        "inputs_used": f_used,
        "inputs_missing": f_missing,
        "weights_applied": {c: w for c, w in f_weights.items() if c in f_used},
        "formula": "0.40*A + 0.40*B + 0.20*E (renormalised over available "
                   "components; C and D deliberately excluded — see RISK_MODEL.md)",
    }
    answered = [s for s in scores.values() if s["confidence"] is not None]
    overall_conf = (round(sum(s["confidence"] for s in answered) / len(answered), 2)
                    if answered else None)
    limiting = None
    if answered:
        worst = min(scores, key=lambda k: scores[k]["confidence"]
                    if scores[k]["confidence"] is not None else 2.0)
        if scores[worst]["confidence"] is not None:
            limiting = worst
    return {
        "model_version": __version__,
        "scores": scores,
        "harvest_window_years": mosca_window(parsed),
        "overall_confidence": overall_conf,
        "limiting_score": limiting,
        "limitations": list(LIMITATION_NOTICES),
    }


def summarise(result):
    """One plain-English line per score, for reports and the hub."""
    lines = []
    for key in ("A", "B", "C", "D", "E", "F"):
        s = result["scores"][key]
        title = SCORE_DEFS[key]["title"]
        if s["value"] is None:
            lines.append(f"{key} {title}: insufficient data "
                         f"(missing: {', '.join(s['inputs_missing']) or 'none'})")
        else:
            lines.append(f"{key} {title}: {s['value']}/100 ({s['band']}; "
                         f"basis: {s['basis']}; confidence {s['confidence']})")
    window = result["harvest_window_years"]
    if window is None:
        lines.append("Harvest window (Mosca X + Y): unknown "
                     "(lifetime or lead time not answered)")
    else:
        lines.append(f"Harvest window (Mosca X + Y): {window} years — "
                     "compare with YOUR OWN assumed time-to-CRQC (Z); "
                     "this model supplies no Z.")
    return lines


if __name__ == "__main__":
    # Smoke check: a fully-answered synthetic assessment, run from the
    # package root with: python3 pqc/risk_models/pqc_risk.py
    demo = {
        "data_sensitivity": {"value": 3, "evidence": "reported"},
        "data_lifetime_years": {"value": 10, "evidence": "reported"},
        "harvest_exposure": {"value": 3, "evidence": "estimated"},
        "crypto_dependency": {"value": 3, "evidence": "reported"},
        "business_criticality": {"value": 3, "evidence": "reported"},
        "regulatory_significance": {"value": 2, "evidence": "estimated"},
        "system_exposure": {"value": 3, "evidence": "reported"},
        "third_party_dependency": {"value": 2, "evidence": "reported"},
        "migration_complexity": {"value": 2, "evidence": "estimated"},
        "replacement_lead_time_years": {"value": 3, "evidence": "estimated"},
        "pqc_alternatives_available": {"value": 3, "evidence": "reported"},
        "operational_disruption": {"value": 2, "evidence": "estimated"},
        "crypto_agility": {"value": 2, "evidence": "estimated"},
        "supplier_pqc_readiness": {"value": 2, "evidence": "reported"},
    }
    import json
    print(json.dumps(score_system(demo), indent=2))
