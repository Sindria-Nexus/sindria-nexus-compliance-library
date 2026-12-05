"""Capability B prototype — Quantum Exposure Prioritization.

Problem (see pqc/algorithms/CAPABILITY_SPECIFICATIONS.md §B): not
every use of quantum-vulnerable cryptography is equally urgent.
Data that must stay secret for 25 years and takes 5 years to
re-migrate is exposed to "harvest now, decrypt later" collection
today; data that expires next year is not. This capability ranks
assets by exposure so migration effort goes where the risk is.

Method: Mosca's inequality (Mosca, 2018) — X + Y > Z, where X is
how long the data must remain secret, Y is how long migration takes,
and Z is how long until a cryptographically-relevant quantum
computer. The prototype takes Z as an explicit scenario parameter
(the honest statement: nobody knows Z, so the ranking is conditional
on the scenario, and the scenario is printed with every result).
Exposure is combined with data sensitivity in a published weighted
score; the weights are the builder's judgement, stated here and in
the specification, not calibrated against any external standard
(there is no ground truth to calibrate against).

Score (all inputs in years unless stated; sensitivity 1..5)::

    margin = Z - (X + Y)            # years of slack; negative = exposed
    urgency = 1.0            if margin <= 0
            = max(0, 1 - margin/10) otherwise   # 10-year glide to zero
    score = round(0.6 * sensitivity/5 + 0.4 * urgency, 3)

Priority bands (deterministic, from margin and sensitivity)::

    margin < 0 and sensitivity >= 4  -> CRITICAL
    margin < 0                       -> HIGH
    0 <= margin <= 5                 -> MEDIUM
    margin > 5                       -> LOW

Assets using only quantum-resistant algorithms are NOT EXPOSED
regardless of X/Y/Z (there is nothing to harvest-decrypt), and are
reported as such rather than scored: a score on a non-exposed asset
would be a number in search of a meaning. Assets with no crypto
recorded are UNASSESSED, not LOW: absence of inventory is not
evidence of safety.

Classification: (c) ADAPTATION — Mosca's X+Y>Z is established, and
weighted composite scoring is the standard evidence-quality pattern
(cf. Pass 7 algorithm D); the combination into a deterministic
prioritisation with published weights is an adaptation to this
package's asset model. Not original.

The Workstream M risk model (pqc/risk_models/) is the package's
authoritative risk engine when it lands; this prototype is the
Workstream A scoring approach the specification calls for, and it
must be reconciled with M's model before either is quoted as the
package's risk score (see CAPABILITY_SPECIFICATIONS.md §B).

Standard library only, no network, deterministic.
"""

import json
import math
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent.parent.parent))

from pqc.algorithms import common as pqc_common  # noqa: E402

ALGORITHM_NAME = "PQC Quantum Exposure Prioritization (B)"
ALGORITHM_ID = "pqc-b"

# Default scenario: Z = 10 years from the reference date (2036).
# A scenario parameter, not a prediction: the result is always
# reported with the Z it was computed under.
DEFAULT_QUANTUM_HORIZON_YEARS = 10

WEIGHT_SENSITIVITY = 0.6
WEIGHT_URGENCY = 0.4
URGENCY_GLIDE_YEARS = 10
MEDIUM_BAND_YEARS = 5
CRITICAL_SENSITIVITY = 4


class ExposureError(ValueError):
    """Raised when an asset row is malformed (missing lifetime,
    migration time, or sensitivity out of range)."""


def _validate_asset(asset):
    # P72-3 (Phase 9 security review): strict input validation.
    # Before this fix the checks were loose enough to mis-score
    # silently or crash with a bare TypeError:
    # * ``sensitivity`` went through ``int()`` — a float 4.9 was
    #   silently truncated to 4, ``True`` became 1, and ``"3"``
    #   was accepted — so the priority band could rest on a value
    #   the caller never meant;
    # * a string ``data_lifetime_years`` crashed with a bare
    #   TypeError on the ``< 0`` comparison;
    # * ``inf`` / ``nan`` lifetimes or horizons were accepted and
    #   produced nonsense scores — ``nan`` gave margin ``nan``,
    #   which compares False everywhere, so a harvest-exposed
    #   asset was reported LOW priority with score 0.36.
    # All of those are now ExposureError (a caller-visible input
    # error). ``pqc/risk_models/pqc_risk.py`` already validates
    # this strictly; this module now matches it.
    if not isinstance(asset, dict):
        raise ExposureError(f"asset is not an object: {asset!r}")
    asset_id = asset.get("asset_id")
    if not isinstance(asset_id, str) or not asset_id:
        raise ExposureError(f"asset without a string asset_id: {asset!r}")
    for field in ("data_lifetime_years", "migration_years", "sensitivity"):
        if field not in asset or asset[field] is None:
            raise ExposureError(
                f"asset {asset_id}: missing {field!r}")
    sensitivity = asset["sensitivity"]
    if isinstance(sensitivity, bool) or not isinstance(sensitivity, int):
        raise ExposureError(
            f"asset {asset_id}: sensitivity must be an int 1..5, "
            f"got {sensitivity!r}")
    if not 1 <= sensitivity <= 5:
        raise ExposureError(
            f"asset {asset_id}: sensitivity "
            f"{sensitivity!r} outside 1..5")
    for field in ("data_lifetime_years", "migration_years"):
        value = asset[field]
        if isinstance(value, bool) or not isinstance(value, (int, float)):
            raise ExposureError(
                f"asset {asset_id}: {field} must be a number, "
                f"got {value!r}")
        if not math.isfinite(value) or value < 0:
            raise ExposureError(
                f"asset {asset_id}: {field} must be a finite number "
                f">= 0, got {value!r}")


def urgency_from_margin(margin):
    """Urgency in [0, 1] from the Mosca margin (years of slack)."""
    if margin <= 0:
        return 1.0
    return max(0.0, 1.0 - margin / URGENCY_GLIDE_YEARS)


def priority_band(margin, sensitivity):
    """CRITICAL / HIGH / MEDIUM / LOW from margin and sensitivity."""
    if margin < 0:
        return "CRITICAL" if sensitivity >= CRITICAL_SENSITIVITY else "HIGH"
    if margin <= MEDIUM_BAND_YEARS:
        return "MEDIUM"
    return "LOW"


def score_asset(asset, vulnerable, horizon_years):
    """Mosca exposure + weighted score for one asset.

    ``vulnerable`` is True when the asset uses at least one
    quantum-vulnerable algorithm. Non-vulnerable assets return
    ``exposed: False`` with no score (``score`` is None).
    """
    _validate_asset(asset)
    x = asset["data_lifetime_years"]
    y = asset["migration_years"]
    sensitivity = int(asset["sensitivity"])
    if not vulnerable:
        return {"asset_id": asset["asset_id"],
                "exposed": False,
                "priority": "NOT EXPOSED",
                "score": None,
                "margin_years": None,
                "reason": "uses only quantum-resistant algorithms"}
    margin = horizon_years - (x + y)
    urgency = urgency_from_margin(margin)
    score = round(WEIGHT_SENSITIVITY * sensitivity / 5
                  + WEIGHT_URGENCY * urgency, 3)
    return {"asset_id": asset["asset_id"],
            "exposed": margin < 0,
            "priority": priority_band(margin, sensitivity),
            "score": score,
            "margin_years": margin,
            "secrecy_years_x": x,
            "migration_years_y": y,
            "horizon_years_z": horizon_years,
            "sensitivity": sensitivity,
            "reason": (f"X+Y={x + y} vs Z={horizon_years}: "
                       f"margin {margin} years")}


def naive_baseline_vulnerable(assets, vulnerable_ids):
    """Baseline for the benchmark comparison: flag every asset that
    uses a quantum-vulnerable algorithm, with no lifetime or horizon
    reasoning. (What a keyword-only inventory check would do.)"""
    flagged = set()
    for asset in assets:
        for use in asset.get("crypto") or []:
            if use.get("algorithm_id") in vulnerable_ids:
                flagged.add(asset["asset_id"])
    return flagged


def run(assets, horizon_years=DEFAULT_QUANTUM_HORIZON_YEARS,
        pkg_root=None):
    """Run capability B over an asset inventory.

    ``assets`` carry the same shape as capability A plus
    ``data_lifetime_years``, ``migration_years`` and ``sensitivity``.
    Vulnerability is read from the fragment (an asset is vulnerable
    when any of its crypto uses names a quantum-vulnerable algorithm);
    assets with no crypto recorded are UNASSESSED.
    """
    # P72-3 (Phase 9): the horizon is a scenario parameter, not a
    # prediction — but it must still be a finite number. A string
    # horizon crashed with a bare TypeError; ``inf`` silently
    # reported every asset LOW priority.
    if isinstance(horizon_years, bool) \
            or not isinstance(horizon_years, (int, float)) \
            or not math.isfinite(horizon_years) or horizon_years < 0:
        raise ExposureError(
            f"horizon_years must be a finite number >= 0, "
            f"got {horizon_years!r}")
    if not isinstance(assets, list):
        raise ExposureError("inventory must be a list of assets")
    nodes, _edges = pqc_common.load_fragment(pkg_root)
    algorithms = pqc_common.algorithm_nodes(nodes)
    vulnerable_ids = set(pqc_common.vulnerable_algorithms(nodes))

    ranked = []
    for asset in assets:
        if not isinstance(asset, dict):
            raise ExposureError(f"asset is not an object: {asset!r}")
        asset_id = asset.get("asset_id")
        if not isinstance(asset_id, str) or not asset_id:
            raise ExposureError(
                f"asset without a string asset_id: {asset!r}")
        uses = asset.get("crypto") or []
        if not isinstance(uses, list):
            raise ExposureError(
                f"asset {asset_id}: 'crypto' must be a list of objects, "
                f"got {type(uses).__name__}")
        if not uses:
            ranked.append({"asset_id": asset["asset_id"],
                           "exposed": None,
                           "priority": "UNASSESSED",
                           "score": None,
                           "margin_years": None,
                           "reason": "no crypto recorded for this asset"})
            continue
        for use in uses:
            if not isinstance(use, dict):
                raise ExposureError(
                    f"asset {asset_id}: crypto entry is not an object: "
                    f"{use!r}")
            if not isinstance(use.get("algorithm_id"), str) \
                    or use.get("algorithm_id") not in algorithms:
                raise ExposureError(
                    f"asset {asset['asset_id']}: unknown algorithm id "
                    f"{use.get('algorithm_id')!r}")
        vulnerable = any(u.get("algorithm_id") in vulnerable_ids
                         for u in uses)
        ranked.append(score_asset(asset, vulnerable, horizon_years))

    def _rank_key(row):
        order = {"CRITICAL": 0, "HIGH": 1, "MEDIUM": 2, "LOW": 3,
                 "NOT EXPOSED": 4, "UNASSESSED": 5}
        score = row["score"] if row["score"] is not None else -1.0
        return (order[row["priority"]], -score, row["asset_id"])

    ranked.sort(key=_rank_key)
    return {
        "algorithm": ALGORITHM_ID,
        "algorithm_name": ALGORITHM_NAME,
        "reference_date": str(pqc_common.REFERENCE_DATE),
        "scenario": {
            "quantum_horizon_years_z": horizon_years,
            "horizon_note": ("Scenario parameter, not a prediction: Z is "
                             "unknown. Re-run under other Z values before "
                             "quoting a ranking."),
            "weights": {"sensitivity": WEIGHT_SENSITIVITY,
                        "urgency": WEIGHT_URGENCY},
        },
        "assets_ranked": len(ranked),
        "ranking": ranked,
        "by_priority": {
            band: sorted(r["asset_id"] for r in ranked
                         if r["priority"] == band)
            for band in ("CRITICAL", "HIGH", "MEDIUM", "LOW",
                         "NOT EXPOSED", "UNASSESSED")
        },
    }


def main(argv=None):
    import argparse
    ap = argparse.ArgumentParser(description=ALGORITHM_NAME)
    ap.add_argument("inventory", help="JSON file: list of assets")
    ap.add_argument("--horizon", type=int,
                    default=DEFAULT_QUANTUM_HORIZON_YEARS,
                    help="quantum horizon Z in years (default 10)")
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
        result = run(assets, horizon_years=args.horizon)
    except ExposureError as exc:
        print(f"ERROR: {exc}", file=sys.stderr)
        return 2
    print(json.dumps(result, indent=2, sort_keys=True))
    return 0


if __name__ == "__main__":
    sys.exit(main())
