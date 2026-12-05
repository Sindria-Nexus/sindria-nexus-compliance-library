"""Phase 7b Engine E - Regulatory Blind-Spot Prediction.

Problem
-------
Algorithm E (``algorithms/blind_spot.py``) finds gaps that are already
CONFIRMED in the package's own data: a requirement with no mappings, a
control no requirement invokes, evidence that names nothing. It cannot
answer the question a customer actually asks before an audit: *what
might be missing from MY compliance structure that I have not looked
for yet?* A customer who covers California and the EU AI Act but
operates in Colorado, a customer whose technology stack uses RSA and
long-lived firmware signatures but whose control set never mentions
PQC, a customer who implements a control for one framework while the
same control is the evidence for a requirement in a framework they
never assessed - each of these is a blind spot that a coverage count
cannot see, because a coverage count only counts what the customer
already claims to cover.

This engine PREDICTS such blind spots. Every output is labelled
``PREDICTION`` - never a confirmed gap - and carries the confidence
band it was assigned under, the evidence that would CONFIRM it, and
the evidence that would REFUTE it. A prediction is a prompt to go and
look, not a finding.

Methodology (deterministic set reasoning, no statistics)
--------------------------------------------------------
The engine works over a *universe* (the package's own data by
default: the four frameworks' requirement rows, the 32-category PQC
control taxonomy, the 31-row algorithm inventory) and a *customer
structure* (frameworks covered, jurisdictions operated in,
activities, controls implemented, technologies in use, requirements
already covered). Five prediction rules, each a set operation:

1. ``framework_gap`` - a framework in the universe the customer does
   not cover at all, where a jurisdiction/activity trigger fires
   (e.g. Colorado framework + customer operates in Colorado or makes
   consequential decisions about Colorado residents; EU AI Act +
   customer places AI systems on the EU market). No trigger, no
   prediction: a voluntary framework (NIST AI RMF) with no trigger
   is reported only as ``unassessed_framework`` at Low confidence.
2. ``requirement_gap`` - a requirement in a framework the customer
   DOES cover whose Partial controls are all absent from the
   customer's implemented controls. This is the predictive analogue
   of algorithm E's confirmed ``no_partial_requirement``: the
   requirement is in scope, the evidence for it is not in the
   customer's structure.
3. ``taxonomy_gap`` - a PQC control-taxonomy category (PQC-C01..C32)
   whose related algorithms appear in the customer's technology list
   (via the inventory's ``related_taxonomy_ids``) while the customer
   covers none of the category's related controls. The technology
   implies the duty; the structure does not show the control.
4. ``technology_trigger`` - a technology keyword in use (``rsa``,
   ``ecdsa``, ``tls``, ``firmware signing``, ``long-lived
   signature``, ``hsm`` ...) that maps, through the algorithm
   inventory, to taxonomy categories the customer has not covered.
   Rule 3 is the set form of this; rule 4 is the keyword form, kept
   separate so a technology with no inventory row still predicts.
5. ``peer_pattern`` - a control the customer implements for one
   framework's requirement, where the same control is the Partial
   evidence for a requirement in another framework the customer
   covers (or a framework predicted by rule 1) that the customer
   does NOT cover. Co-occurrence in the package's mappings is the
   signal: the customer's own control set already evidences the
   neighbouring requirement.

Confidence (descriptive bands, NOT probabilities - the package emits
no probabilities anywhere):

* ``High`` - two or more independent signals point at the same
  subject AND a jurisdiction/activity trigger fires.
* ``Medium`` - one signal plus a trigger, or two signals without a
  trigger.
* ``Low`` - a single signal with no trigger.

Every prediction names its signals, so the band is auditable.

Inputs / outputs
----------------
``run(customer, universe=None, pkg_root=None)`` returns a dict with
``predictions`` (each: kind, subject, status ``PREDICTION``,
confidence, signals, evidence_for, confirm_test, refute_test),
``counts_by_kind``, ``counts_by_confidence``, the ``baseline``
(confirmed-gap count from the simpler method, see below), and the
``universe_summary``. ``load_universe(pkg_root)`` builds the universe
from the package's own CSVs; callers may pass their own universe
dict for tests (the benchmark datasets do exactly this, so the tests
do not depend on the live package files).

Baseline comparison
-------------------
The baseline is the confirmed-gap rule: requirements in covered
frameworks with zero implemented Partial controls (algorithm E's
``no_partial_requirement`` logic, applied to the customer's
structure). It finds only what is already demonstrably uncovered.
The benchmark measures how many additional subjects this engine
predicts beyond the baseline, and precision/recall/F1 of the
predicted set against a hand-derived ground truth on a synthetic
fixture - the baseline's precision/recall on the same fixture is
reported alongside, so the comparison is explicit, not implied.

Failure conditions
------------------
* An empty or trigger-less customer structure yields Low-confidence
  framework predictions only; the engine never upgrades a guess to
  High without a trigger.
* A technology keyword with no inventory row and no keyword rule
  yields no prediction (silence, not a guess).
* Unknown framework codes / taxonomy ids in the customer structure
  raise ``ValueError`` - a typo must not silently drop a coverage
  claim (the same stance as the PQC risk model's input validation).
* The universe loaders raise ``FileNotFoundError`` if a package CSV
  is missing; ``run`` never invents universe rows.

Limitations
-----------
Predictions are only as good as the universe: a framework the
package has not built (e.g. a state AI law outside CA/CO) cannot be
predicted. Applicability triggers are keyword-based (jurisdiction
names, activity phrases) - a trigger that fires on a near-match is a
false positive the confirm/refute tests exist to catch. Confidence
bands are builder judgement, published here and in
``algorithms/ENHANCEMENTS_7E_G.md``, not calibrated values: no
calibration dataset exists for "which requirements a customer has
missed", and claiming one would be fabrication. Nothing here is
legal advice and no prediction asserts a legal obligation.

Classification: adaptation. Coverage-set complement analysis and
co-occurrence (peer) prediction are established techniques (recommender
"people who covered X also covered Y" logic; gap analysis in
ComplianceNLP, arXiv:2604.23585, which does KG-grounded gap detection
against institutional policies). The combination - universe complement
+ jurisdiction/activity triggers + taxonomy linkage through the
package's own inventory - is an original implementation for this
package's data model, not a novel algorithm. See
``algorithms/ENHANCEMENTS_7E_G.md`` for the prior-art check.
"""

import csv
import re
from pathlib import Path

PKG_ROOT = Path(__file__).resolve().parent.parent
REFERENCE_DATE = "2026-12-04"

# Framework codes used across the package (graph.schema.FRAMEWORKS).
FRAMEWORKS = ("CA", "EU", "NIST", "CO")

# Jurisdiction / activity triggers: framework -> (jurisdiction
# keywords, activity keywords). A trigger fires when the customer's
# jurisdictions contain a jurisdiction keyword or its activities
# contain an activity keyword. These are applicability heuristics,
# not legal conclusions: the prediction they support still carries
# its confirm/refute tests.
FRAMEWORK_TRIGGERS = {
    "CA": (("california", "ca "), ("california", "ccpa", "california residents")),
    "EU": (("european union", "eu ", "europe"), ("eu market", "european customers", "eu users")),
    "NIST": ((), ("ai risk management", "nist ai rmf")),
    "CO": (("colorado", "co "), ("colorado residents", "consequential decision")),
}

# Technology keywords -> taxonomy categories they imply, for
# technologies with no algorithm-inventory row. Each entry is
# (keyword, {taxonomy ids}, reason). The inventory-driven rule (3)
# covers inventoried algorithms; this table covers the rest.
TECHNOLOGY_KEYWORDS = {
    "rsa": ({"PQC-C07", "PQC-C08", "PQC-C09", "PQC-C12"},
            "RSA is quantum-vulnerable public-key cryptography (Shor)"),
    "ecdsa": ({"PQC-C07", "PQC-C08", "PQC-C09", "PQC-C12"},
              "ECDSA is quantum-vulnerable public-key cryptography (Shor)"),
    "ecdh": ({"PQC-C07", "PQC-C12", "PQC-C13"},
             "ECDH is quantum-vulnerable key establishment (Shor)"),
    "diffie-hellman": ({"PQC-C07", "PQC-C12", "PQC-C13"},
                       "Finite-field Diffie-Hellman is quantum-vulnerable (Shor)"),
    "tls": ({"PQC-C12", "PQC-C07"},
            "TLS carries key establishment and signatures in every handshake"),
    "firmware signing": ({"PQC-C15", "PQC-C16", "PQC-C22", "PQC-C25"},
                         "Firmware signatures are long-lived and hard to re-issue"),
    "code signing": ({"PQC-C15", "PQC-C16"},
                     "Code-signing keys anchor trust in shipped software"),
    "long-lived signature": ({"PQC-C08", "PQC-C15", "PQC-C32"},
                             "Signatures that must verify for years outlive classical security"),
    "hsm": ({"PQC-C17", "PQC-C26"},
            "HSM firmware constrains which algorithms can be deployed"),
    "vpn": ({"PQC-C13", "PQC-C07"},
            "VPNs carry key establishment over untrusted networks"),
    "backup": ({"PQC-C20", "PQC-C05"},
               "Backups retain encrypted data for the whole retention period"),
    "iot": ({"PQC-C22", "PQC-C25"},
            "IoT/embedded devices have long lifecycles and constrained update paths"),
    "certificate": ({"PQC-C09", "PQC-C10"},
                    "Certificates bind keys to identities and expire on a schedule"),
    "cloud kms": ({"PQC-C19", "PQC-C24", "PQC-C26"},
                  "Cloud KMS is a third-party cryptographic dependency"),
}

# Taxonomy ids the engine knows about (PQC-C01..C32). A customer
# structure naming a taxonomy id outside this set is an error, not
# a silent drop.
KNOWN_TAXONOMY = {"PQC-C%02d" % n for n in range(1, 33)}


class BlindSpotPredictionError(ValueError):
    """Raised for malformed customer structures or universes."""


def _norm(text):
    return re.sub(r"\s+", " ", (text or "").strip().lower())


def _keyword_hit(needles, haystacks):
    """True when any needle appears (as a substring) in any haystack."""
    hay = " | ".join(_norm(h) for h in haystacks)
    return any(_norm(n) in hay for n in needles if _norm(n))


def load_universe(pkg_root=None):
    """Build the prediction universe from the package's own CSVs.

    Returns ``{"requirements": [...], "mappings": [...],
    "taxonomy": [...], "inventory": [...]}`` where each requirement
    row carries Req_ID/Framework/Citation/Plain_Summary/Theme and
    each mapping row carries Req_ID/Control_ID/Match_Strength.
    """
    root = Path(pkg_root) if pkg_root else PKG_ROOT
    req_files = {
        "CA": root / "california-preview" / "data" / "ca_requirements.csv",
        "EU": root / "eu-ai-act" / "data" / "eu_requirements.csv",
        "NIST": root / "nist-ai-rmf" / "data" / "nist_requirements.csv",
        "CO": root / "colorado" / "data" / "co_requirements.csv",
    }
    map_files = {
        "CA": root / "california-preview" / "data" / "ca_mappings.csv",
        "EU": root / "eu-ai-act" / "data" / "eu_mappings.csv",
        "NIST": root / "nist-ai-rmf" / "data" / "nist_mappings.csv",
        "CO": root / "colorado" / "data" / "co_mappings.csv",
    }
    requirements, mappings = [], []
    for code, path in req_files.items():
        if not path.exists():
            raise FileNotFoundError(f"universe requirement file missing: {path}")
        with open(path, newline="", encoding="utf-8") as fh:
            for row in csv.DictReader(fh):
                row = dict(row)
                row["framework"] = code
                requirements.append(row)
    for code, path in map_files.items():
        if not path.exists():
            raise FileNotFoundError(f"universe mapping file missing: {path}")
        with open(path, newline="", encoding="utf-8") as fh:
            for row in csv.DictReader(fh):
                row = dict(row)
                row["framework"] = code
                mappings.append(row)
    tax_path = root / "pqc" / "control_taxonomy" / "control_taxonomy.csv"
    inv_path = root / "pqc" / "algorithm_inventory" / "algorithm_inventory.csv"
    if not tax_path.exists():
        raise FileNotFoundError(f"taxonomy file missing: {tax_path}")
    if not inv_path.exists():
        raise FileNotFoundError(f"inventory file missing: {inv_path}")
    with open(tax_path, newline="", encoding="utf-8") as fh:
        taxonomy = list(csv.DictReader(fh))
    with open(inv_path, newline="", encoding="utf-8") as fh:
        inventory = list(csv.DictReader(fh))
    return {"requirements": requirements, "mappings": mappings,
            "taxonomy": taxonomy, "inventory": inventory}


def _validate_customer(customer):
    if not isinstance(customer, dict):
        raise BlindSpotPredictionError("customer must be a dict")
    frameworks = customer.get("frameworks_covered") or []
    unknown_fw = sorted(set(frameworks) - set(FRAMEWORKS))
    if unknown_fw:
        raise BlindSpotPredictionError(
            f"unknown framework code(s): {unknown_fw} (known: {list(FRAMEWORKS)})")
    taxonomy_covered = customer.get("taxonomy_covered") or []
    unknown_tax = sorted(set(taxonomy_covered) - KNOWN_TAXONOMY)
    if unknown_tax:
        raise BlindSpotPredictionError(
            f"unknown taxonomy id(s): {unknown_tax}")
    return {
        "frameworks_covered": list(frameworks),
        "jurisdictions": list(customer.get("jurisdictions") or []),
        "activities": list(customer.get("activities") or []),
        "controls_implemented": list(customer.get("controls_implemented") or []),
        "technologies": list(customer.get("technologies") or []),
        "requirements_covered": list(customer.get("requirements_covered") or []),
        "taxonomy_covered": list(taxonomy_covered),
    }


def _trigger_fires(framework, customer):
    """(fired, trigger_text) for a framework's applicability trigger."""
    jur_kw, act_kw = FRAMEWORK_TRIGGERS.get(framework, ((), ()))
    if _keyword_hit(jur_kw, customer["jurisdictions"]):
        return True, "jurisdiction: operates in %s" % framework
    if _keyword_hit(act_kw, customer["activities"]):
        return True, "activity: %s" % "; ".join(act_kw)
    return False, ""


def _confidence(n_signals, trigger):
    if n_signals >= 2 and trigger:
        return "High"
    if (n_signals == 1 and trigger) or (n_signals >= 2 and not trigger):
        return "Medium"
    return "Low"


def _prediction(kind, subject, confidence, signals, evidence_for,
                confirm_test, refute_test):
    return {
        "kind": kind,
        "subject": subject,
        "status": "PREDICTION",
        "confidence": confidence,
        "signals": sorted(set(signals)),
        "evidence_for": evidence_for,
        "confirm_test": confirm_test,
        "refute_test": refute_test,
    }


def _framework_of(req_id, universe):
    for req in universe["requirements"]:
        if req["Req_ID"] == req_id:
            return req.get("framework") or req.get("Framework", "")
    return ""


def baseline_uncovered(customer, universe):
    """The simpler method: confirmed uncovered requirements.

    A requirement in a covered framework is uncovered when none of
    its Partial controls is in the customer's implemented controls.
    This is algorithm E's confirmed ``no_partial_requirement`` rule
    applied to the customer's structure. It finds only what is
    already demonstrably uncovered - it cannot predict a framework
    the customer never assessed, a PQC category their stack implies,
    or a neighbouring requirement their own controls evidence.
    """
    cust = _validate_customer(customer)
    covered_fw = set(cust["frameworks_covered"])
    implemented = set(cust["controls_implemented"])
    partial_controls = {}
    for row in universe["mappings"]:
        if row.get("Match_Strength") == "Partial":
            partial_controls.setdefault(row["Req_ID"], set()).add(
                row["Control_ID"])
    uncovered = []
    for req in universe["requirements"]:
        fw = req.get("framework") or _framework_of(req["Req_ID"], universe)
        if fw not in covered_fw:
            continue
        if req["Req_ID"] in cust["requirements_covered"]:
            continue
        controls = partial_controls.get(req["Req_ID"], set())
        if not (controls & implemented):
            uncovered.append(req["Req_ID"])
    return sorted(uncovered)


def run(customer, universe=None, pkg_root=None):
    """Predict blind spots in a customer compliance structure.

    ``customer`` keys: frameworks_covered, jurisdictions, activities,
    controls_implemented, technologies, requirements_covered,
    taxonomy_covered. ``universe`` defaults to the package's own data
    via :func:`load_universe`.
    """
    cust = _validate_customer(customer)
    universe = universe if universe is not None else load_universe(pkg_root)
    requirements = universe["requirements"]
    mappings = universe["mappings"]
    taxonomy = universe.get("taxonomy") or []
    inventory = universe.get("inventory") or []

    covered_fw = set(cust["frameworks_covered"])
    implemented = set(cust["controls_implemented"])
    covered_reqs = set(cust["requirements_covered"])
    covered_tax = set(cust["taxonomy_covered"])
    # (original, normalised) technology pairs: matching uses the
    # normalised form, subjects quote the original.
    techs = [(t, _norm(t)) for t in cust["technologies"]]

    partial_controls = {}
    for row in mappings:
        if row.get("Match_Strength") == "Partial":
            partial_controls.setdefault(row["Req_ID"], set()).add(
                row["Control_ID"])
    req_by_id = {r["Req_ID"]: r for r in requirements}
    # control -> requirement ids it partially evidences (peer signal)
    control_to_reqs = {}
    for req_id, controls in partial_controls.items():
        for ctrl in controls:
            control_to_reqs.setdefault(ctrl, set()).add(req_id)

    predictions = {}

    def _add(pred):
        key = (pred["kind"], pred["subject"])
        if key in predictions:
            old = predictions[key]
            merged_signals = sorted(set(old["signals"]) | set(pred["signals"]))
            # Re-grade confidence from the merged signal count and
            # the trigger recorded in the first prediction's signals.
            trigger = any(s.startswith("trigger:") for s in merged_signals)
            old["signals"] = merged_signals
            old["confidence"] = _confidence(len(merged_signals), trigger)
            old["evidence_for"] += "; " + pred["evidence_for"]
        else:
            predictions[key] = pred

    # Rule 1 - framework_gap: an uncovered framework with a trigger.
    for fw in FRAMEWORKS:
        if fw in covered_fw:
            continue
        fired, trigger_text = _trigger_fires(fw, cust)
        signals = ["trigger:%s" % trigger_text] if fired else ["no trigger: framework not assessed"]
        reqs = [r for r in requirements
                if (r.get("framework") or "") == fw]
        subject = "framework:%s (%d requirements)" % (fw, len(reqs))
        _add(_prediction(
            "framework_gap", subject,
            _confidence(1, fired), signals,
            "Customer covers %s but not %s; %d %s requirements exist in the universe%s."
            % (sorted(covered_fw) or "nothing", fw, len(reqs), fw,
               ("; trigger: " + trigger_text) if fired else ""),
            "Check whether the customer is in scope of %s (jurisdiction, activity, customer contracts) and whether any of its %d requirements applies."
            % (fw, len(reqs)),
            "If the customer has no presence, customers, or regulated activity in %s's scope, drop this prediction and record the scope finding."
            % fw))

    # Rule 2 - requirement_gap: in-scope requirement, no implemented
    # Partial control. (The predictive form of the baseline rule: the
    # baseline counts these as confirmed-uncovered; here they are
    # predictions about the customer's structure, because the
    # customer's control list may simply be incomplete.)
    for req in requirements:
        fw = req.get("framework") or ""
        if fw not in covered_fw:
            continue
        req_id = req["Req_ID"]
        if req_id in covered_reqs:
            continue
        controls = partial_controls.get(req_id, set())
        if controls & implemented:
            continue
        fired, trigger_text = _trigger_fires(fw, cust)
        signals = ["no implemented Partial control for %s" % req_id]
        if fired:
            signals.append("trigger:%s" % trigger_text)
        _add(_prediction(
            "requirement_gap", req_id,
            _confidence(len(signals), fired), signals,
            "Requirement %s (%s, %s) has Partial controls %s, none of which the customer implements."
            % (req_id, fw, req.get("Citation", ""), sorted(controls) or "none recorded"),
            "Ask the requirement owner for the control or compensating measure that evidences %s; if none exists, the prediction is confirmed as a gap."
            % req_id,
            "If an implemented control evidences %s under a different control id, or the requirement is out of scope for this customer, drop the prediction and record why."
            % req_id))

    # Rule 3 - taxonomy_gap via the algorithm inventory: a technology
    # the customer uses maps to taxonomy categories they do not cover.
    # Matching strips parentheticals and matches on the short name
    # ("rsa" matches "RSA-2048 TLS"); a bare substring match would
    # misfire the way "dsa" matches "ml-dsa", so the short name must
    # appear as a leading token of the technology string.
    def _inventory_match(tech_norm):
        for row in inventory:
            short = _norm(row.get("algorithm_name", "")).split("(")[0].strip()
            if short and (tech_norm.startswith(short)
                          or short in tech_norm.split()):
                return row
        return None

    for tech_orig, tech in techs:
        matched = _inventory_match(tech)
        if matched is None:
            continue
        cats = [c.strip() for c in
                (matched.get("related_taxonomy_ids") or "").split(";") if c.strip()]
        vuln = matched.get("quantum_vulnerable", "")
        for cat in cats:
            if cat in covered_tax or cat not in KNOWN_TAXONOMY:
                continue
            _add(_prediction(
                "taxonomy_gap", cat,
                _confidence(1, False),
                ["technology %s uses %s" % (tech_orig, matched.get("algorithm_name", ""))],
                "Technology '%s' uses %s (%s); the inventory links it to taxonomy category %s, which the customer does not cover."
                % (tech_orig, matched.get("algorithm_name", ""), vuln, cat),
                "Check whether category %s is addressed (inventory, policy, or control) for the systems using %s."
                % (cat, tech_orig),
                "If %s is used only in a context the category does not reach (e.g. test-only, already migrated), drop the prediction and record the context."
                % tech_orig))

    # Rule 4 - technology_trigger via the keyword table (technologies
    # with no inventory row still predict).
    for tech_orig, tech in techs:
        for keyword, (cats, reason) in TECHNOLOGY_KEYWORDS.items():
            if keyword not in tech:
                continue
            for cat in sorted(cats):
                if cat in covered_tax:
                    continue
                _add(_prediction(
                    "technology_trigger", "%s <- %s" % (cat, tech_orig),
                    _confidence(1, False),
                    ["technology keyword '%s' in use" % keyword],
                    "%s. Technology '%s' implies taxonomy category %s."
                    % (reason, tech_orig, cat),
                    "Check whether category %s is addressed for the systems using %s."
                    % (cat, tech_orig),
                    "If %s is not actually deployed (retired, test-only), drop the prediction and record the deployment status."
                    % tech_orig))

    # Rule 5 - peer_pattern: an implemented control evidences a
    # requirement the customer does not cover.
    for ctrl in sorted(implemented):
        for req_id in sorted(control_to_reqs.get(ctrl, set())):
            if req_id in covered_reqs:
                continue
            req = req_by_id.get(req_id)
            if req is None:
                continue
            fw = req.get("framework") or ""
            fired, trigger_text = _trigger_fires(fw, cust)
            signals = ["control %s implemented and partially evidences %s" % (ctrl, req_id)]
            if fired:
                signals.append("trigger:%s" % trigger_text)
            _add(_prediction(
                "peer_pattern", req_id,
                _confidence(len(signals), fired), signals,
                "Control %s is implemented by the customer and is the Partial evidence for requirement %s (%s, %s), which the customer does not cover."
                % (ctrl, req_id, fw, req.get("Citation", "")),
                "Check whether requirement %s applies; the evidence for it may already exist in the implemented control %s."
                % (req_id, ctrl),
                "If %s is out of scope for this customer despite sharing control %s, drop the prediction and record the scope finding."
                % (req_id, ctrl)))

    preds = sorted(predictions.values(),
                   key=lambda p: ({"High": 0, "Medium": 1, "Low": 2}[p["confidence"]],
                                  p["kind"], p["subject"]))
    counts_by_kind, counts_by_conf = {}, {}
    for pred in preds:
        counts_by_kind[pred["kind"]] = counts_by_kind.get(pred["kind"], 0) + 1
        counts_by_conf[pred["confidence"]] = counts_by_conf.get(pred["confidence"], 0) + 1
    uncovered = baseline_uncovered(customer, universe)
    return {
        "predictions": preds,
        "total_predictions": len(preds),
        "counts_by_kind": counts_by_kind,
        "counts_by_confidence": counts_by_conf,
        "baseline": {
            "method": "confirmed uncovered requirements in covered frameworks (algorithm E rule)",
            "uncovered_requirements": uncovered,
            "count": len(uncovered),
        },
        "universe_summary": {
            "requirements": len(requirements),
            "mappings": len(mappings),
            "taxonomy_categories": len(taxonomy),
            "inventory_algorithms": len(inventory),
            "frameworks": sorted({r.get("framework") or "" for r in requirements}),
        },
        "reference_date": REFERENCE_DATE,
        "standing_notice": ("All outputs are PREDICTIONS, not confirmed gaps "
                            "and not legal advice. Confirm or refute each one "
                            "with the test named on it before acting on it."),
    }


def main(argv=None):
    """CLI: run over the package universe for a demo customer."""
    import json
    import sys
    demo = {
        "frameworks_covered": ["CA", "EU"],
        "jurisdictions": ["California", "Colorado", "European Union"],
        "activities": ["consequential decisions about Colorado residents",
                       "AI systems on the EU market"],
        "controls_implemented": ["4.3", "6.1.2"],
        "technologies": ["RSA-2048 TLS", "firmware signing"],
        "requirements_covered": [],
        "taxonomy_covered": [],
    }
    result = run(demo)
    json.dump(result, sys.stdout, indent=2, sort_keys=True)
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
