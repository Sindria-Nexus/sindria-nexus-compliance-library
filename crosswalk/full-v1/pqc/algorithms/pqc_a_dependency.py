"""Capability A prototype — Cryptographic Dependency Intelligence.

Problem (see pqc/algorithms/CAPABILITY_SPECIFICATIONS.md §A): given
an inventory of assets and the cryptography each one uses, answer
"what depends on quantum-vulnerable cryptography, through which
chains, and what replaces it?" — the inventory-first question the
NSA's 2 December 2026 advisory ("Immediate Actions to Push Toward
Post-Quantum", PP-26-4956) and NIST IR 8547 both put first.

Method: a deterministic traversal of the PQC graph fragment.
An asset's crypto use names an algorithm id; the fragment supplies
the algorithm's status (final / draft / selected /
quantum-vulnerable), its standard (STANDARDIZES), its replacements
(REPLACES, reversed), and its deprecation dates (DEPRECATES from
IR 8547). No scoring, no probabilities: the output is the dependency
structure itself, with each claim carrying the fragment edge or node
it rests on.

Classification: (c) ADAPTATION — dependency-graph traversal and
blast-radius analysis are established (cf. Pass 6 algorithm 1
dependency analysis and Pass 7 algorithm B change propagation);
adapted here to a cryptographic inventory over the PQC fragment.
Not original, not a baseline.

Inputs: an asset inventory — a list of dicts::

    {"asset_id": ..., "name": ..., "owner": ...,
     "crypto": [{"algorithm_id": "ALG-CL-02", "use": "TLS key exchange",
                 "protocol": "TLS 1.2"}],
     "data_lifetime_years": ..., "sensitivity": 1..5}

``algorithm_id`` must be a fragment algorithm id; an unknown id is
an error, never silently skipped (a mistyped algorithm hiding in an
inventory is exactly the failure this capability exists to catch).
An asset with no ``crypto`` entries is reported as
``unassessed``, not as clean: no crypto recorded is not evidence of
no crypto.

Outputs: per asset, the algorithms it uses with their vulnerability
and replacement options; the vulnerable-asset set; per-algorithm
blast radius (which assets depend on it); and migration paths
(classical algorithm -> final replacements, draft/selected
replacements, and any algorithm with no replacement on file).

Standard library only, no network, deterministic.
"""

import json
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent.parent.parent))

from pqc.algorithms import common as pqc_common  # noqa: E402

ALGORITHM_NAME = "PQC Cryptographic Dependency Intelligence (A)"
ALGORITHM_ID = "pqc-a"


class DependencyError(ValueError):
    """Raised when the inventory references something the fragment
    does not know (unknown algorithm id) or is malformed."""


def _check_inventory(assets, algorithms):
    # P72-2 (Phase 9 security review): validate the inventory's
    # shape, not just its algorithm ids. Before this fix a
    # ``crypto`` value of the wrong type (a string, or a list of
    # strings) crashed ``run()`` with a bare AttributeError, an
    # unhashable ``algorithm_id`` (e.g. a list) crashed it with a
    # bare TypeError, and a non-string ``asset_id`` crashed the
    # verdict sort with a bare TypeError. All of those are now
    # DependencyError (a caller-visible input error), raised
    # before any assessment runs.
    if not isinstance(assets, list):
        raise DependencyError("inventory must be a list of assets")
    for asset in assets:
        if not isinstance(asset, dict):
            raise DependencyError(f"asset is not an object: {asset!r}")
        asset_id = asset.get("asset_id")
        if not isinstance(asset_id, str) or not asset_id:
            raise DependencyError(f"asset without a string asset_id: {asset!r}")
        crypto = asset.get("crypto")
        if crypto is None:
            continue
        if not isinstance(crypto, list):
            raise DependencyError(
                f"asset {asset_id}: 'crypto' must be a list of objects, "
                f"got {type(crypto).__name__}")
        for use in crypto:
            if not isinstance(use, dict):
                raise DependencyError(
                    f"asset {asset_id}: crypto entry is not an object: "
                    f"{use!r}")
            alg = use.get("algorithm_id")
            if not isinstance(alg, str):
                raise DependencyError(
                    f"asset {asset_id}: algorithm_id must be a string, "
                    f"got {alg!r}")
            if alg not in algorithms:
                raise DependencyError(
                    f"asset {asset['asset_id']}: unknown algorithm id "
                    f"{alg!r} (not in the PQC fragment)")


def assess_asset(asset, algorithms, replacements, standards):
    """Dependency assessment for one asset.

    Returns a dict with the asset's algorithms (each with status,
    vulnerability, standard, replacements, deprecation dates) and a
    verdict: ``vulnerable`` (uses at least one quantum-vulnerable
    algorithm), ``draft-only`` (uses only draft/selected PQC, no
    final standard), ``clean`` (uses only final PQC algorithms), or
    ``unassessed`` (no crypto recorded).
    """
    uses = []
    for use in asset.get("crypto") or []:
        alg_id = use["algorithm_id"]
        node = algorithms[alg_id]
        replacements_for = replacements.get(alg_id, [])
        final_replacements = sorted(
            r for r in replacements_for
            if algorithms[r].get("status") == "final")
        uses.append({
            "algorithm_id": alg_id,
            "label": node.get("label"),
            "use": use.get("use", ""),
            "protocol": use.get("protocol", ""),
            "status": node.get("status"),
            "quantum_resistant": bool(node.get("quantum_resistant")),
            "standard": node.get("standard"),
            "standards": standards.get(alg_id, []),
            "deprecated_after": node.get("deprecated_after"),
            "disallowed_after": node.get("disallowed_after"),
            "replacements": replacements_for,
            "final_replacements": final_replacements,
        })
    if not uses:
        verdict = "unassessed"
    elif any(not u["quantum_resistant"] for u in uses):
        verdict = "vulnerable"
    elif any(u["status"] in ("draft", "selected") for u in uses):
        verdict = "draft-only"
    else:
        verdict = "clean"
    return {"asset_id": asset["asset_id"],
            "name": asset.get("name", ""),
            "owner": asset.get("owner", ""),
            "verdict": verdict,
            "uses": uses}


def blast_radius(algorithm_id, assessed):
    """Asset ids that depend (directly) on ``algorithm_id``."""
    return sorted(a["asset_id"] for a in assessed
                  if any(u["algorithm_id"] == algorithm_id
                         for u in a["uses"]))


def migration_paths(algorithms, replacements):
    """Per classical algorithm: final / draft-or-selected replacements,
    and whether any replacement exists at all.

    ``final`` means the replacement's standard is final (FIPS
    203/204/205); ``pending`` means draft or selected (FIPS 206,
    HQC). A classical algorithm with no REPLACES edge is reported
    with an empty path — a gap in the fragment, not a claim that no
    replacement exists.
    """
    paths = {}
    for alg_id in sorted(pqc_common.vulnerable_algorithms(
            list(algorithms.values()))):
        reps = replacements.get(alg_id, [])
        paths[alg_id] = {
            "label": algorithms[alg_id].get("label"),
            "final": sorted(r for r in reps
                            if algorithms[r].get("status") == "final"),
            "pending": sorted(r for r in reps
                              if algorithms[r].get("status")
                              in ("draft", "selected")),
            "has_replacement": bool(reps),
        }
    return paths


def run(assets, pkg_root=None):
    """Run capability A over an asset inventory.

    Returns a dict: per-asset assessments, the vulnerable / clean /
    draft-only / unassessed asset sets, per-algorithm blast radii,
    and migration paths for every classical algorithm in the
    fragment. Raises DependencyError on an unknown algorithm id.
    """
    nodes, edges = pqc_common.load_fragment(pkg_root)
    algorithms = pqc_common.algorithm_nodes(nodes)
    replacements = pqc_common.replacement_map(edges)
    standards = pqc_common.standardizing_map(edges)
    _check_inventory(assets, algorithms)

    assessed = [assess_asset(a, algorithms, replacements, standards)
                for a in assets]
    by_verdict = {}
    for verdict in ("vulnerable", "draft-only", "clean", "unassessed"):
        by_verdict[verdict] = sorted(a["asset_id"] for a in assessed
                                     if a["verdict"] == verdict)
    radii = {}
    for alg_id in sorted(algorithms):
        users = blast_radius(alg_id, assessed)
        if users:
            radii[alg_id] = users
    return {
        "algorithm": ALGORITHM_ID,
        "algorithm_name": ALGORITHM_NAME,
        "reference_date": str(pqc_common.REFERENCE_DATE),
        "assets_assessed": len(assessed),
        "assets": assessed,
        "by_verdict": by_verdict,
        "blast_radius": radii,
        "migration_paths": migration_paths(algorithms, replacements),
        "fragment_algorithms": len(algorithms),
    }


def main(argv=None):
    import argparse
    ap = argparse.ArgumentParser(description=ALGORITHM_NAME)
    ap.add_argument("inventory", help="JSON file: list of assets")
    args = ap.parse_args(argv)
    try:
        # P72-4 (Phase 9): refuse an oversized inventory file instead
        # of reading unbounded input into memory.
        assets = pqc_common.load_json_capped(args.inventory, "inventory")
    except ValueError as exc:
        print(f"ERROR: {exc}", file=sys.stderr)
        return 2
    except (OSError, json.JSONDecodeError) as exc:
        print(f"ERROR: cannot read inventory {args.inventory}: {exc}",
              file=sys.stderr)
        return 2
    try:
        result = run(assets)
    except DependencyError as exc:
        print(f"ERROR: {exc}", file=sys.stderr)
        return 2
    print(json.dumps(result, indent=2, sort_keys=True))
    return 0


if __name__ == "__main__":
    sys.exit(main())
