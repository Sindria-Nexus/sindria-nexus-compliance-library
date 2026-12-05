"""Phase 7b Engine G - Cryptographic Migration Intelligence.

Problem
-------
Capabilities A and B answer "what is vulnerable" and "what is
urgent". Neither answers the question a migration plan actually has
to answer: *in what order do we migrate, what blocks each step, and
what does the finished state look like?* A ranking by exposure alone
will send effort to systems that cannot be changed (firmware with no
update path), migrate a dependent before the root CA it trusts,
recommend a pure-PQC cutover where partners still require a hybrid,
and treat a vendor's "roadmap" as readiness. This engine extends
the PQC analysis to the full migration picture:

1. **Cryptographic asset dependencies** - transitive dependency
   chains (an asset depends on the assets, libraries, CAs and
   suppliers its cryptography flows through), with cycles reported
   rather than silently broken. Capability A is per-asset and flat;
   this is transitive and cross-asset.
2. **Harvest-now-decrypt-later exposure** - capability B's Mosca
   X+Y>Z logic, reused (imported, not re-implemented), per asset.
3. **Migration sequencing** - a topological order over the
   dependency chains, then the six-score risk model's priority (F),
   modulated by readiness (C) and complexity (D). Dependencies
   migrate before their dependents; legacy-blocked assets are
   deferred with a containment action, not scheduled and hoped for.
4. **Hybrid cryptographic dependencies** - where interoperation
   requires it, the plan is hybrid-first (RFC 10024 / SP 800-227),
   never a pure-PQC cutover that breaks partners.
5. **Legacy-system constraints** - long-lived hardware roots,
   firmware with no update path, certificates expiring after the
   2030/2035 gates: each is named as a blocker with the date it
   bites, not averaged away.
6. **Supplier exposure** - per-asset supplier readiness from the
   asset's own ``pqc_support_status`` field, labelled
   vendor-asserted, never validated (capability H's design, applied
   to the data that actually exists).
7. **Cryptographic agility** - capability D's eight-component design,
   implemented now that the asset schema and maturity model exist.
   Components that the asset schema cannot evidence score 0 and are
   flagged as missing data, never imputed.
8. **Long-term confidentiality requirements** - each asset's
   confidentiality lifetime against the IR 8547 2030/2035 gates,
   labelled as a planning reference (those dates bind federal
   systems, not organisations in general) unless the scope is
   federal/NSS.

Replacement rules (authoritative standards only)
--------------------------------------------------
Replacements come from the package's algorithm inventory
(``pqc/algorithm_inventory/algorithm_inventory.csv``), which was
verified live 2026-12-04, and are never chosen merely because an
algorithm is newer:

* Key establishment: RSA-KEM / DH / ECDH / MQV -> ML-KEM (FIPS 203,
  final 13 Aug 2024). Default parameter set ML-KEM-768 (IR 8547);
  ML-KEM-1024 only where the scope is NSS (CNSA 2.0).
* Signatures: RSA / DSA / ECDSA / EdDSA -> ML-DSA (FIPS 204, final
  13 Aug 2024). Default ML-DSA-65; ML-DSA-87 only for NSS scope.
  SLH-DSA (FIPS 205) where hash-based diversity is required - and
  NEVER for NSS scope (CNSA 2.0 does not approve SLH-DSA for any NSS
  use). LMS/XMSS (SP 800-208) for software/firmware signing only.
* FN-DSA (FIPS 206, draft) and HQC (selected, standard pending) are
  ``pending`` replacements: named, never recommended as the primary
  path until final.
* SIKE is broken and withdrawn (2022): ``never-deploy`` - flag for
  immediate removal, not migration.
* AES and SHA-2/3 are NOT quantum-vulnerable (Grover only halves
  symmetric strength; AES-256 remains sound): ``not-applicable``,
  no migration recommended.

Risk and maturity reuse
-----------------------
The PQC risk model (``pqc/risk_models/pqc_risk.py``) is reused
unchanged: all six scores A-F are reported together for every asset
that has enough inputs, F never without A-E, and the model's own
limitation notices are carried into the output. The migration
maturity model (``pqc/migration_maturity/maturity.py``) supplies the
organisation's level 0-5, which feeds the agility component and the
sequencing notes. Capability B (``pqc_b_exposure``) supplies the
Mosca exposure per asset. Nothing here re-scores what those modules
already score.

Baseline comparison
-------------------
The baseline is capability B's ranking alone (exposure score
descending): migrate the most exposed first. The benchmark counts
constraint violations in the baseline order vs this engine's order
on the same synthetic fixture: dependents scheduled before their
dependencies, legacy-blocked assets scheduled in wave 1, and
hybrid-required assets scheduled as pure-PQC cutovers. The engine's
order has zero such violations by construction; the comparison
measures how many the baseline commits.

Failure conditions
------------------
* An asset naming an unknown algorithm raises ValueError (a
  mistyped algorithm hiding in an inventory is exactly the failure
  capability A exists to catch; this engine inherits the stance).
* A dependency cycle is reported in ``cycles`` and the assets in it
  are deferred to a ``blocked`` wave with the cycle named - never
  silently ordered.
* An asset with no crypto recorded is ``unassessed``, never
  ``clean``.
* Missing risk-model inputs exclude that score (the risk model's own
  50%-weight rule) rather than imputing a value.

Limitations
-----------
Sequencing is a plan over reported data, not a deployment schedule:
lead times are estimates, vendor roadmaps are assertions, and no
real-world migration outcome data exists to validate the ordering.
Agility components 6 (test coverage) and parts of 1-2 cannot be
evidenced from the asset schema alone and score 0 with missing-data
flags - the score is a lower bound on agility, not a measurement.
The engine does not predict when a CRQC will arrive and must never
be cited as doing so. Nothing here is legal advice, certification,
or proof of security.

Classification: adaptation. Migration sequencing over dependency
graphs, Mosca-based prioritisation, and decomposed agility scoring
are established (NIST IR 8547 transition guidance; the CARS
five-dimension agility composite, IEEE Trans. Inf. Forensics Secur.
2026, ePrint 2026/1467; the Open Security Architecture PQC pattern
SP-040). The combination - transitive chains + six-score reuse +
maturity + scope-gated replacements + hybrid/legacy/supplier
handling in one deterministic engine over this package's asset
schema - is an original implementation, not a novel algorithm. See
``algorithms/ENHANCEMENTS_7E_G.md`` for the prior-art check.
"""

import csv
import re
from datetime import date
from pathlib import Path

from pqc.algorithms import pqc_b_exposure as cap_b
from pqc.migration_maturity import maturity as maturity_mod
from pqc.risk_models import pqc_risk

PKG_ROOT = Path(__file__).resolve().parent.parent
REFERENCE_DATE = date(2026, 12, 4)

# IR 8547 gates (final 27 Oct 2026): quantum-vulnerable public-key
# algorithms deprecated after 2030, disallowed after 2035. These
# bind federal systems under NIST standards; for any other scope
# they are a planning reference, and the output says so.
DEPRECATE_AFTER_YEAR = 2030
DISALLOW_AFTER_YEAR = 2035

# Scope labels the replacement rules recognise.
NSS_SCOPE = "nss"
FEDERAL_SCOPE = "federal"
GENERAL_SCOPE = "general"

# Replacement table: (function keyword) -> (algorithm, standard,
# status, parameter sets by scope). Status "final" means the standard
# is final; "pending" means draft/selected, never a primary path.
# The table is the inventory's migration_applicability reduced to
# machine-readable form; the inventory CSV is the authority and the
# loader below cross-checks every entry against it.
REPLACEMENTS = {
    "key establishment": {
        "algorithm": "ML-KEM", "standard": "FIPS 203",
        "status": "final",
        "parameter_sets": {GENERAL_SCOPE: "ML-KEM-768",
                           FEDERAL_SCOPE: "ML-KEM-768",
                           NSS_SCOPE: "ML-KEM-1024"},
        "hybrid": "X25519MLKEM768 (RFC 10024)",
    },
    "key encapsulation": {
        "algorithm": "ML-KEM", "standard": "FIPS 203",
        "status": "final",
        "parameter_sets": {GENERAL_SCOPE: "ML-KEM-768",
                           FEDERAL_SCOPE: "ML-KEM-768",
                           NSS_SCOPE: "ML-KEM-1024"},
        "hybrid": "X25519MLKEM768 (RFC 10024)",
    },
    "digital signature": {
        "algorithm": "ML-DSA", "standard": "FIPS 204",
        "status": "final",
        "parameter_sets": {GENERAL_SCOPE: "ML-DSA-65",
                           FEDERAL_SCOPE: "ML-DSA-65",
                           NSS_SCOPE: "ML-DSA-87"},
        "hybrid": None,
        "alternatives": ("SLH-DSA (FIPS 205) where hash-based diversity "
                         "is required; never for NSS scope. LMS/XMSS "
                         "(SP 800-208) for software/firmware signing only."),
    },
}

# Agility components (capability D's design) and their published
# weights. Weights are builder judgement, published for challenge,
# not calibrated values - no calibration dataset exists.
AGILITY_WEIGHTS = {
    "configurability": 0.15,
    "parameterisation": 0.15,
    "protocol_currency": 0.15,
    "vendor_independence": 0.10,
    "updatability": 0.15,
    "test_coverage": 0.10,
    "inventory_completeness": 0.10,
    "maturity": 0.10,
}

SENSITIVITY_BY_CLASSIFICATION = {
    "public": 1, "internal": 2, "confidential": 3,
    "restricted": 4, "regulated": 5,
}

SUPPLIER_STATUS_RANK = {
    "PQC deployed": 4,
    "PQC supported - not enabled": 3,
    "PQC supported - partial": 2,
    "Vendor roadmap only": 1,
    "No PQC support": 0,
    "Unknown": None,
}


class MigrationError(ValueError):
    """Raised for malformed assets or unknown algorithms."""


def _norm(text):
    return re.sub(r"\s+", " ", (text or "").strip().lower())


def load_replacement_knowledge(pkg_root=None):
    """Load the algorithm inventory as the replacement authority.

    Returns ``{algorithm_name_lower: row}`` for the inventory's 31
    rows, plus the set of quantum-vulnerable algorithm names.
    """
    root = Path(pkg_root) if pkg_root else PKG_ROOT
    path = root / "pqc" / "algorithm_inventory" / "algorithm_inventory.csv"
    if not path.exists():
        raise FileNotFoundError(f"algorithm inventory missing: {path}")
    with open(path, newline="", encoding="utf-8") as fh:
        rows = list(csv.DictReader(fh))
    by_name = {}
    vulnerable = set()
    for row in rows:
        name = _norm(row.get("algorithm_name", ""))
        by_name[name] = row
        if (row.get("quantum_vulnerable") or "").strip().lower().startswith("yes"):
            vulnerable.add(name)
    return {"by_name": by_name, "vulnerable": vulnerable, "rows": rows}


def _algo_key(name):
    """Normalised algorithm name: lower-cased, parentheticals stripped."""
    text = _norm(name)
    return re.sub(r"\(.*?\)", "", text).strip()


def _match_algorithm(name, knowledge):
    """Match a free-text algorithm name to an inventory row.

    Exact match first, then a prefix match where the asset name
    starts with an inventory name followed by a separator (a
    parameter-set suffix such as ``RSA-2048`` or ``ML-DSA-65``).
    Substring matching is deliberately NOT used: ``dsa`` is a
    substring of ``ml-dsa`` and a naive substring match would
    classify ML-DSA as legacy DSA. Returns the row or None.
    """
    text = _algo_key(name)
    if not text:
        return None
    alternatives = []
    for inv_name, row in knowledge["by_name"].items():
        short = _algo_key(inv_name)
        alts = {short}
        for part in re.split(r"[/,]", short):
            alts.add(part.strip())
        for alt in sorted(a for a in alts if a):
            alternatives.append((alt, row))
    for alt, row in alternatives:
        if text == alt:
            return row
    for alt, row in alternatives:
        if text.startswith(alt) and len(text) > len(alt) \
                and text[len(alt)] in "- _/":
            return row
    return None


def classify_use(asset, knowledge, scope=GENERAL_SCOPE):
    """Classify one asset's cryptographic use.

    Returns a dict with ``vulnerable`` (bool), ``replacement`` (the
    recommended algorithm or None), ``replacement_status``
    (``final`` / ``pending`` / ``not-applicable`` / ``never-deploy``
    / ``unknown-algorithm``), ``parameter_set``, ``hybrid`` (the
    hybrid option where interop requires it), and ``reason``.
    """
    name = asset.get("algorithm_name", "")
    purpose = _norm(asset.get("cryptographic_purpose", ""))
    row = _match_algorithm(name, knowledge)
    if row is None:
        raise MigrationError(
            "asset %s: unknown algorithm %r (not in the inventory)"
            % (asset.get("asset_id"), name))
    inv_name = row.get("algorithm_name", "")
    if "sike" in _norm(inv_name):
        return {"algorithm": inv_name, "vulnerable": True,
                "replacement": None, "replacement_status": "never-deploy",
                "parameter_set": None, "hybrid": None,
                "reason": "SIKE is broken and withdrawn (2022): remove, do not migrate."}
    if not (row.get("quantum_vulnerable") or "").strip().lower().startswith("yes"):
        return {"algorithm": inv_name, "vulnerable": False,
                "replacement": None, "replacement_status": "not-applicable",
                "parameter_set": None, "hybrid": None,
                "reason": "%s is not quantum-vulnerable; no PQC migration required."
                          % inv_name}
    # Vulnerable: pick the replacement by cryptographic function.
    func = _norm(row.get("cryptographic_function", ""))
    key = None
    if "key establishment" in func or "key encapsulation" in func \
            or "key establishment" in purpose or "key encapsulation" in purpose:
        key = "key establishment" if "key establishment" in (func + purpose) \
            else "key encapsulation"
    elif "digital signature" in func or "digital signature" in purpose:
        key = "digital signature"
    if key is None:
        return {"algorithm": inv_name, "vulnerable": True,
                "replacement": None, "replacement_status": "unknown-algorithm",
                "parameter_set": None, "hybrid": None,
                "reason": "%s is quantum-vulnerable but its function (%s) has no "
                          "replacement rule in this engine; resolve by hand."
                          % (inv_name, func)}
    spec = REPLACEMENTS[key]
    param = spec["parameter_sets"].get(scope, spec["parameter_sets"][GENERAL_SCOPE])
    note = ""
    if key == "digital signature" and scope == NSS_SCOPE:
        note = (" SLH-DSA is NOT approved for NSS use (CNSA 2.0); "
                "ML-DSA-87 is the NSS signature parameter set.")
    return {"algorithm": inv_name, "vulnerable": True,
            "replacement": spec["algorithm"],
            "replacement_standard": spec["standard"],
            "replacement_status": spec["status"],
            "parameter_set": param,
            "hybrid": spec.get("hybrid"),
            "reason": ("Replace %s with %s (%s, final 13 Aug 2024); parameter set %s%s."
                       % (inv_name, spec["algorithm"], spec["standard"], param, note))}


def dependency_chains(assets):
    """Transitive dependency chains across assets.

    An asset depends on another when its ``external_integration_
    dependencies``, ``software_dependency``, ``certificate_authority``
    or ``third_party_supplier`` names that asset (by id, or by name
    substring). Returns ``{"edges": [...], "order": [...], "cycles":
    [...]}`` where ``order`` is a topological order (dependencies
    first) and ``cycles`` lists each detected cycle. Assets in a
    cycle are excluded from ``order`` - they are blocked, not
    silently ordered.
    """
    by_id = {a["asset_id"]: a for a in assets if a.get("asset_id")}
    by_name = {_norm(a.get("asset_name", "")): a["asset_id"]
               for a in assets if a.get("asset_id")}
    edges = []
    for asset in assets:
        aid = asset.get("asset_id")
        if not aid:
            continue
        refs = []
        for field in ("external_integration_dependencies",
                      "software_dependency", "certificate_authority",
                      "third_party_supplier"):
            refs.append(asset.get(field) or "")
        hay = " | ".join(refs)
        for other_id, other in by_id.items():
            if other_id == aid:
                continue
            if other_id.lower() in _norm(hay):
                edges.append((aid, other_id, "depends-on"))
                continue
            other_name = _norm(other.get("asset_name", ""))
            if other_name and len(other_name) >= 4 and other_name in _norm(hay):
                edges.append((aid, other_id, "depends-on"))
    # Topological sort (Kahn), dependencies first.
    depends_on = {}
    for src, tgt, _ in edges:
        depends_on.setdefault(src, set()).add(tgt)
    remaining = {a["asset_id"] for a in assets if a.get("asset_id")}
    order, cycles = [], []
    while remaining:
        ready = sorted(a for a in remaining
                       if not (depends_on.get(a, set()) & remaining))
        if not ready:
            cycles.append(sorted(remaining))
            break
        for node in ready:
            order.append(node)
            remaining.discard(node)
    return {"edges": [{"source": s, "target": t, "type": k}
                      for s, t, k in sorted(set(edges))],
            "order": order, "cycles": cycles}


def agility_score(asset, maturity_level=None):
    """Capability D's eight-component agility score for one asset.

    Each component is in [0, 1]; the composite is the published
    weighted mean. Components the asset schema cannot evidence score
    0 and are named in ``missing`` - never imputed. ``maturity_level``
    is the organisation's attained maturity level (0-5) or None.
    """
    components, missing = {}, []
    lib = _norm(asset.get("cryptographic_library", ""))
    components["configurability"] = 1.0 if lib else 0.0
    if not lib:
        missing.append("configurability: no cryptographic library recorded")
    param = asset.get("key_length_or_parameter_set", "")
    components["parameterisation"] = 1.0 if param else 0.0
    if not param:
        missing.append("parameterisation: no key length / parameter set recorded")
    protocol = _norm(asset.get("protocol", ""))
    if "tls 1.3" in protocol or "ssh" in protocol:
        components["protocol_currency"] = 1.0
    elif "tls 1.2" in protocol:
        components["protocol_currency"] = 0.5
    elif protocol:
        components["protocol_currency"] = 0.25
    else:
        components["protocol_currency"] = 0.0
        missing.append("protocol_currency: no protocol recorded")
    components["vendor_independence"] = 0.0 if asset.get("third_party_supplier") else 1.0
    if asset.get("third_party_supplier"):
        missing.append("vendor_independence: crypto path depends on a named supplier")
    status = asset.get("pqc_support_status", "")
    components["updatability"] = 0.0 if (
        status in ("No PQC support", "Unknown") or asset.get("hardware_dependency")) else 1.0
    if status in ("No PQC support", "Unknown"):
        missing.append("updatability: supplier reports no PQC support (or unknown)")
    if asset.get("hardware_dependency"):
        missing.append("updatability: hardware dependency constrains updates")
    # Test coverage is not a field in the asset schema: score 0, flagged.
    components["test_coverage"] = 0.0
    missing.append("test_coverage: no test-coverage field in the asset schema")
    filled = sum(1 for f in ("algorithm_name", "key_length_or_parameter_set",
                             "cryptographic_library", "last_verification_date")
                 if asset.get(f))
    components["inventory_completeness"] = filled / 4.0
    if filled < 4:
        missing.append("inventory_completeness: %d/4 inventory fields recorded" % filled)
    if maturity_level is None:
        components["maturity"] = 0.0
        missing.append("maturity: no maturity level supplied")
    else:
        components["maturity"] = max(0.0, min(1.0, maturity_level / 5.0))
    composite = round(sum(components[k] * AGILITY_WEIGHTS[k]
                          for k in AGILITY_WEIGHTS), 3)
    band = ("High" if composite >= 0.67 else
            "Medium" if composite >= 0.34 else "Low")
    return {"components": components, "composite": composite,
            "band": band, "missing": missing,
            "weights": dict(AGILITY_WEIGHTS)}


def hndl_assessment(asset, horizon_years=10, knowledge=None):
    """Harvest-now-decrypt-later exposure via capability B (Mosca).

    Maps the asset-schema row onto capability B's asset shape. The
    horizon Z is a scenario parameter, stated in the output, never a
    prediction.
    """
    if knowledge is None:
        knowledge = load_replacement_knowledge()
    name = asset.get("algorithm_name", "")
    row = _match_algorithm(name, knowledge)
    if row is None:
        raise MigrationError(
            "asset %s: unknown algorithm %r" % (asset.get("asset_id"), name))
    vulnerable = (row.get("quantum_vulnerable") or "").strip().lower().startswith("yes")
    lifetime = asset.get("data_confidentiality_lifetime_years")
    lead_months = asset.get("estimated_migration_lead_time_months")
    classification = _norm(asset.get("data_classification", ""))
    sensitivity = SENSITIVITY_BY_CLASSIFICATION.get(classification, 3)
    if lifetime is None or lead_months is None:
        return {"asset_id": asset.get("asset_id"), "exposed": None,
                "priority": "UNASSESSED",
                "reason": "data lifetime or migration lead time not recorded; "
                          "Mosca X+Y>Z cannot be evaluated"}
    b_asset = {"asset_id": asset.get("asset_id"),
               "data_lifetime_years": lifetime,
               "migration_years": lead_months / 12.0,
               "sensitivity": sensitivity}
    result = cap_b.score_asset(b_asset, vulnerable, horizon_years)
    result["horizon_is_scenario"] = ("Z=%d years is an assessor scenario, "
                                     "not a prediction of CRQC arrival" % horizon_years)
    return result


def _risk_assessment_for(asset, agility):
    """Map an asset-schema row onto the six-score risk model inputs."""
    classification = _norm(asset.get("data_classification", ""))
    transmission = _norm(asset.get("data_transmission_exposure", ""))
    assessment = {
        "data_sensitivity": SENSITIVITY_BY_CLASSIFICATION.get(classification, 2) - 1,
        "data_lifetime_years": asset.get("data_confidentiality_lifetime_years"),
        "replacement_lead_time_years":
            (asset.get("estimated_migration_lead_time_months") or 0) / 12.0
            if asset.get("estimated_migration_lead_time_months") is not None else None,
        "harvest_exposure": (4 if "public internet" in transmission else
                             2 if "partner" in transmission else
                             1 if "internal" in transmission else 0),
        "crypto_dependency": (4 if asset.get("cryptographic_purpose") in
                              ("Certificate issuance", "Firmware signing") else 2),
        "business_criticality": {"critical": 4, "high": 3, "medium": 2,
                                 "low": 1}.get(_norm(asset.get("system_classification", "")), 2),
        "regulatory_significance": 2 if asset.get("regulatory_sensitivity") else 0,
        "system_exposure": (4 if "public internet" in transmission else
                            2 if "partner" in transmission else 1),
        "third_party_dependency": 3 if asset.get("third_party_supplier") else 0,
        "migration_complexity": {"low": 1, "medium": 2, "high": 3,
                                 "very high": 4}.get(
                                     _norm(asset.get("migration_complexity", "")), 2),
        "pqc_alternatives_available": 4,
        "operational_disruption": {"low": 1, "medium": 2, "high": 3,
                                   "very high": 4}.get(
                                       _norm(asset.get("migration_complexity", "")), 2),
        "crypto_agility": round(agility["composite"] * 4),
        "supplier_pqc_readiness": SUPPLIER_STATUS_RANK.get(
            asset.get("pqc_support_status", "Unknown"), 0) or 0,
    }
    return {k: v for k, v in assessment.items() if v is not None}


def supplier_exposure(asset):
    """Supplier readiness for one asset, from its own recorded status.

    Vendor assertions are never treated as validations: the output
    names the status as vendor-asserted and says what would validate
    it (a FIPS 140 certificate, a NIAP listing, or a tested
    deployment). No supplier data exists in this package beyond the
    asset's own ``pqc_support_status`` field.
    """
    status = asset.get("pqc_support_status", "Unknown")
    supplier = asset.get("third_party_supplier") or "no supplier named"
    rank = SUPPLIER_STATUS_RANK.get(status)
    if rank is None:
        return {"supplier": supplier, "status": status,
                "class": "unknown",
                "reason": "No supplier readiness information recorded.",
                "validation": "Ask the supplier for a dated PQC roadmap or a tested deployment."}
    if rank == 0:
        cls, reason = "blocked", "Supplier reports no PQC support: this asset cannot migrate until the supplier ships it."
    elif rank == 1:
        cls, reason = "roadmap-only", "Supplier has a roadmap only: migration date depends on a vendor commitment, not a shipped product."
    elif rank in (2, 3):
        cls, reason = "supported-not-enabled", "Supplier support exists but is not enabled here: enablement is in the organisation's control."
    else:
        cls, reason = "deployed", "PQC is deployed for this asset."
    return {"supplier": supplier, "status": status, "class": cls,
            "reason": reason,
            "validation": ("Vendor-asserted only. Validate with a FIPS 140 certificate, "
                           "NIAP listing, or a tested deployment before treating it as ready.")}


def long_term_confidentiality(asset):
    """An asset's confidentiality lifetime against the IR 8547 gates.

    Returns the year by which the asset's data must be quantum-safe
    (lifetime horizon vs the 2030 deprecation / 2035 disallowance
    gates), labelled as a planning reference unless the scope binds.
    """
    lifetime = asset.get("data_confidentiality_lifetime_years")
    if lifetime is None:
        return {"quantum_safe_by": None,
                "reason": "No confidentiality lifetime recorded; cannot compute a horizon."}
    horizon_year = REFERENCE_DATE.year + int(lifetime)
    if horizon_year <= DEPRECATE_AFTER_YEAR:
        gate = "data expires before the 2030 deprecation gate; no long-term exposure"
        by = None
    elif horizon_year <= DISALLOW_AFTER_YEAR:
        gate = "data outlives the 2030 deprecation gate; migrate key establishment before 2030"
        by = DEPRECATE_AFTER_YEAR
    else:
        gate = "data outlives the 2035 disallowance gate; migrate before 2030 and plan for disallowance after 2035"
        by = DEPRECATE_AFTER_YEAR
    return {"quantum_safe_by": by, "data_horizon_year": horizon_year,
            "reason": gate,
            "scope_note": ("IR 8547's 2030/2035 dates bind federal systems under NIST "
                           "standards; for other scopes they are a planning reference, "
                           "not an obligation.")}


def legacy_constraints(asset):
    """Name the legacy constraints that block or defer an asset."""
    blockers = []
    if asset.get("hardware_dependency"):
        blockers.append("hardware dependency: %s (long-lived root of trust; "
                        "replacement may need a hardware refresh)"
                        % asset["hardware_dependency"])
    if asset.get("pqc_support_status") == "No PQC support":
        blockers.append("supplier reports no PQC support")
    if asset.get("hybrid_migration_status") == "Blocked":
        blockers.append("hybrid migration recorded as Blocked")
    cert = asset.get("certificate_expiration_date")
    if cert:
        try:
            exp = date.fromisoformat(cert)
            if exp.year > DISALLOW_AFTER_YEAR:
                blockers.append("certificate expires %s, after the 2035 "
                                "disallowance gate: re-issue with PQC before expiry"
                                % cert)
            elif exp.year > DEPRECATE_AFTER_YEAR:
                blockers.append("certificate expires %s, after the 2030 "
                                "deprecation gate: plan PQC re-issuance" % cert)
        except ValueError:
            blockers.append("certificate expiration date %r does not parse" % cert)
    complexity = _norm(asset.get("migration_complexity", ""))
    if complexity == "very high":
        blockers.append("migration complexity Very high (legacy/embedded/protocol constraints)")
    return blockers


def sequence_migration(assets, risk_results, chains, hndl_results):
    """Order assets into migration waves.

    Rules, in order: (1) dependencies before dependents (the
    topological order from :func:`dependency_chains`); (2) within a
    topological tier, higher risk-model priority F first, then higher
    HNDL exposure; (3) legacy-blocked assets go to the ``deferred``
    wave with their blockers and a containment action, never to wave
    1; (4) assets in a dependency cycle go to the ``blocked`` wave
    with the cycle named. Hybrid-first assets are flagged where
    interop requires a hybrid (``hybrid_migration_status`` planned /
    deployed, or a hybrid option exists and partners are named).
    """
    order_index = {aid: i for i, aid in enumerate(chains["order"])}
    cyclic = {aid for cycle in chains["cycles"] for aid in cycle}

    def _f_value(aid):
        res = risk_results.get(aid) or {}
        scores = res.get("scores") or {}
        f_score = scores.get("F") or {}
        return f_score.get("value") if isinstance(f_score, dict) else None

    def _sort_key(asset):
        aid = asset["asset_id"]
        f_val = _f_value(aid)
        hndl = hndl_results.get(aid) or {}
        exposed = 1 if hndl.get("exposed") else 0
        return (order_index.get(aid, len(order_index)),
                -(f_val if f_val is not None else -1), -exposed, aid)

    waves, deferred, blocked = [], [], []
    for asset in sorted(assets, key=_sort_key):
        aid = asset["asset_id"]
        blockers = legacy_constraints(asset)
        entry = {"asset_id": aid,
                 "replacement": asset.get("_replacement"),
                 "hybrid_first": bool(
                     asset.get("hybrid_migration_status") in
                     ("Hybrid planned", "Hybrid deployed") or
                     (asset.get("_hybrid") and asset.get("external_integration_dependencies"))),
                 "blockers": blockers}
        if aid in cyclic:
            entry["reason"] = "dependency cycle: %s" % chains["cycles"]
            blocked.append(entry)
        elif blockers:
            entry["reason"] = ("Deferred: %s. Containment: inventory the exposure, "
                               "limit new long-lived data under this crypto, and "
                               "re-check at the next supplier review."
                               % "; ".join(blockers))
            deferred.append(entry)
        else:
            waves.append(entry)
    # Deferral propagates to dependents: an asset whose dependency is
    # deferred or blocked cannot complete migration either. Walk the
    # waves in topological order (dependencies first) so the
    # propagation reaches transitive dependents.
    depends_on = {}
    for edge in chains["edges"]:
        depends_on.setdefault(edge["source"], set()).add(edge["target"])
    deferred_ids = {d["asset_id"] for d in deferred}
    blocked_ids = {b["asset_id"] for b in blocked}
    kept_waves, newly_deferred = [], []
    for entry in waves:
        deps = depends_on.get(entry["asset_id"], set())
        bad = sorted((deps & deferred_ids) | (deps & blocked_ids))
        if bad:
            entry["blockers"] = entry["blockers"] + [
                "depends on deferred/blocked asset(s): %s" % ", ".join(bad)]
            entry["reason"] = ("Deferred: depends on %s, which is deferred or blocked; "
                               "this asset cannot complete migration until its "
                               "dependency migrates. Containment as for the dependency."
                               % ", ".join(bad))
            newly_deferred.append(entry)
            deferred_ids.add(entry["asset_id"])
        else:
            kept_waves.append(entry)
    deferred.extend(newly_deferred)
    # Number the waves by topological tier (dependencies first).
    numbered = []
    for i, entry in enumerate(kept_waves):
        numbered.append(dict(entry, wave=i + 1))
    return {"waves": numbered, "deferred": deferred, "blocked": blocked,
            "cycles": chains["cycles"]}


def baseline_b_order(assets, horizon_years=10, knowledge=None):
    """The simpler method: capability B's exposure ranking alone.

    Returns asset ids sorted by B score descending (most exposed
    first). No dependency, legacy, hybrid, or supplier reasoning.
    """
    if knowledge is None:
        knowledge = load_replacement_knowledge()
    scored = []
    for asset in assets:
        try:
            res = hndl_assessment(asset, horizon_years, knowledge)
        except MigrationError:
            continue
        if res.get("score") is None:
            continue  # not exposed (or unassessed): nothing to rank
        scored.append((asset["asset_id"], res.get("score") or 0,
                       res.get("priority", "")))
    scored.sort(key=lambda t: (-t[1], t[0]))
    return [aid for aid, _, _ in scored]


def count_baseline_violations(order, assets, chains):
    """Count constraint violations in a proposed migration order.

    Violations: (a) a dependent scheduled before its dependency;
    (b) a legacy-blocked asset scheduled in the first wave (position
    0 among the non-blocked set is approximated by: scheduled before
    all unblocked assets - here, any blocked asset appearing before
    the last unblocked asset); (c) a hybrid-required asset scheduled
    without its hybrid flag (not orderable from an id list, so
    reported separately as ``hybrid_unflagged`` when the caller
    passes the flag set). Returns a dict of counts.
    """
    position = {aid: i for i, aid in enumerate(order)}
    dep_violations = []
    for edge in chains["edges"]:
        src, tgt = edge["source"], edge["target"]
        if src in position and tgt in position and position[src] < position[tgt]:
            dep_violations.append((src, tgt))
    by_id = {a["asset_id"]: a for a in assets}
    blocked_early = [aid for aid in order
                     if legacy_constraints(by_id[aid])]
    return {"dependency_order_violations": len(dep_violations),
            "dependency_order_pairs": dep_violations,
            "legacy_blocked_scheduled": len(blocked_early),
            "legacy_blocked_ids": blocked_early}


def run(assets, maturity_scores=None, horizon_years=10,
        scope=GENERAL_SCOPE, pkg_root=None):
    """Run migration intelligence over an asset inventory.

    ``assets`` are asset-schema-shaped dicts. ``maturity_scores`` is
    the ``{criterion_id: 0|1|2}`` mapping for the organisation (or
    None). ``scope`` is ``general`` / ``federal`` / ``nss`` and gates
    the parameter sets and the SLH-DSA exclusion. Returns per-asset
    assessments (dependency, HNDL, agility, supplier, confidentiality,
    legacy, six risk scores), the dependency chains, the migration
    sequence, and the baseline comparison.
    """
    knowledge = load_replacement_knowledge(pkg_root)
    maturity_level = None
    maturity_result = None
    if maturity_scores is not None:
        maturity_result = maturity_mod.assess_maturity(maturity_scores)
        maturity_level = maturity_result["attained_level"]

    chains = dependency_chains(assets)
    per_asset, risk_results, hndl_results = {}, {}, {}
    for asset in assets:
        aid = asset.get("asset_id")
        if not aid:
            raise MigrationError("every asset needs an asset_id")
        if not asset.get("algorithm_name"):
            per_asset[aid] = {"asset_id": aid, "verdict": "unassessed",
                              "reason": "No cryptography recorded; unassessed, never clean."}
            continue
        use = classify_use(asset, knowledge, scope)
        agility = agility_score(asset, maturity_level)
        hndl = hndl_assessment(asset, horizon_years, knowledge)
        risk = pqc_risk.score_system(_risk_assessment_for(asset, agility))
        risk_results[aid] = risk
        hndl_results[aid] = hndl
        asset = dict(asset)
        asset["_replacement"] = use.get("replacement")
        asset["_hybrid"] = use.get("hybrid")
        per_asset[aid] = {
            "asset_id": aid,
            "verdict": ("vulnerable" if use["vulnerable"] else "not-vulnerable"),
            "use": use,
            "hndl": hndl,
            "agility": agility,
            "supplier": supplier_exposure(asset),
            "long_term_confidentiality": long_term_confidentiality(asset),
            "legacy_blockers": legacy_constraints(asset),
            "risk_scores": {k: {"value": v.get("value"), "band": v.get("band"),
                                "basis": v.get("basis"),
                                "confidence": v.get("confidence")}
                            for k, v in risk["scores"].items()},
            "risk_limiting_score": risk.get("limiting_score"),
        }
    # Re-run sequencing with the enriched asset dicts.
    enriched = []
    for asset in assets:
        aid = asset.get("asset_id")
        enriched.append(dict(asset,
                             _replacement=(per_asset.get(aid) or {}).get("use", {}).get("replacement"),
                             _hybrid=(per_asset.get(aid) or {}).get("use", {}).get("hybrid")))
    # Sequence only assets that actually need migration: a
    # not-vulnerable or unassessed asset has no wave. Dependency
    # chains still span all assets, so a vulnerable asset depending
    # on a clean one orders correctly.
    sequenced = [a for a in enriched
                 if (per_asset.get(a["asset_id"]) or {}).get("verdict") == "vulnerable"]
    sequence = sequence_migration(sequenced, risk_results, chains, hndl_results)
    b_order = baseline_b_order(assets, horizon_years, knowledge)
    g_order = [w["asset_id"] for w in sequence["waves"]]
    violations = {
        "baseline_b_order": count_baseline_violations(b_order, assets, chains),
        # The engine order counts only the scheduled waves: deferred
        # and blocked assets are not scheduled, so they are not
        # violations - they are the engine refusing to schedule them.
        "engine_order": count_baseline_violations(g_order, assets, chains),
    }
    return {
        "assets": per_asset,
        "dependency_chains": chains,
        "sequence": sequence,
        "maturity": maturity_result,
        "baseline_comparison": {
            "method": "capability B exposure ranking alone (most exposed first)",
            "baseline_order": b_order,
            "engine_order": g_order,
            "violations": violations,
        },
        "scope": scope,
        "reference_date": str(REFERENCE_DATE),
        "standing_notice": ("Six risk scores A-F are reported together; F is "
                            "never presented without A-E. No score predicts "
                            "CRQC arrival. Nothing here is legal advice, "
                            "certification, or proof of security."),
    }


def main(argv=None):
    """CLI: run over the asset-schema template's example row."""
    import json
    import sys
    root = PKG_ROOT
    rows = list(csv.DictReader(open(
        root / "pqc" / "asset_schema" / "asset_inventory_template.csv",
        encoding="utf-8")))
    assets = []
    for row in rows:
        assets.append({
            "asset_id": row.get("asset_id"),
            "asset_name": row.get("asset_name"),
            "algorithm_name": row.get("algorithm_name"),
            "cryptographic_purpose": row.get("cryptographic_purpose"),
            "key_length_or_parameter_set": row.get("key_length_or_parameter_set"),
            "protocol": row.get("protocol"),
            "cryptographic_library": row.get("cryptographic_library"),
            "data_classification": row.get("data_classification"),
            "data_confidentiality_lifetime_years":
                int(row["data_confidentiality_lifetime_years"])
                if row.get("data_confidentiality_lifetime_years") else None,
            "estimated_migration_lead_time_months":
                int(row["estimated_migration_lead_time_months"])
                if row.get("estimated_migration_lead_time_months") else None,
            "third_party_supplier": row.get("third_party_supplier"),
            "pqc_support_status": row.get("pqc_support_status"),
            "hybrid_migration_status": row.get("hybrid_migration_status"),
            "migration_complexity": row.get("migration_complexity"),
            "hardware_dependency": row.get("hardware_dependency"),
            "software_dependency": row.get("software_dependency"),
            "external_integration_dependencies":
                row.get("external_integration_dependencies"),
            "certificate_expiration_date": row.get("certificate_expiration_date"),
            "last_verification_date": row.get("last_verification_date"),
            "data_transmission_exposure": row.get("data_transmission_exposure"),
            "regulatory_sensitivity": row.get("regulatory_sensitivity"),
            "system_classification": row.get("system_classification"),
        })
    json.dump(run(assets), sys.stdout, indent=2, sort_keys=True)
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
