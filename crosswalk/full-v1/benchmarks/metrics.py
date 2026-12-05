"""Benchmark metrics — ONLY metrics with defensible ground truth.

Every metric in this module is a comparison between an observed value
(extracted from an algorithm's output by ``benchmarks.harness``) and an
expected value stated by hand in the dataset's ``ground_truth``. Each
function's docstring states the ground truth it compares against and
its limits. No metric is defined whose ground truth cannot be stated.

Rules:

* No probabilities, no confidence percentages, no scores. A metric
  returns ``(passed, detail)`` where ``detail`` is a plain-language
  account of what was compared.
* Floats compare with an absolute tolerance of 1e-9 unless the metric
  says otherwise (algorithm 2 rounds its Jaccard values to 4 decimals;
  the expected values in the datasets are stated at that same
  precision, so the tolerance never hides a real difference).
* Precision/recall are reported as exact fractions (``3/3``) over known
  sets — counts, not confidence.
* ``brute_force_set_cover`` computes the EXACT optimum by enumerating
  subsets; it refuses universes/controls too large to enumerate and
  says so, rather than silently approximating.
"""

import itertools
import math
from fractions import Fraction

FLOAT_TOL = 1e-9

# Brute force is exponential: refuse inputs whose enumeration would be
# unreasonable rather than silently approximating an "optimum".
BRUTE_FORCE_MAX_CONTROLS = 20
BRUTE_FORCE_MAX_UNIVERSE = 25


def exact_match(observed, expected, tol=FLOAT_TOL):
    """Exact equality (floats within ``tol``).

    Ground truth: the expected value is a hand-derived number (a
    Jaccard, a count, a day delta). Limits: only meaningful where the
    expected value was derived from the dataset construction and the
    algorithm's documented rules — never from the algorithm's own
    output.
    """
    if isinstance(expected, float) or isinstance(observed, float):
        try:
            passed = abs(float(observed) - float(expected)) <= tol
        except (TypeError, ValueError):
            passed = False
        return passed, "observed %r, expected %r" % (observed, expected)
    passed = observed == expected
    return passed, "observed %r, expected %r" % (observed, expected)


def list_match(observed, expected):
    """Sorted-list equality (order-insensitive).

    Ground truth: the expected list is a hand-derived set of ids (e.g.
    the requirements a rule must flag). Limits: membership only — it
    says nothing about ordering or about ids outside the list.
    """
    obs = sorted(observed or [])
    exp = sorted(expected or [])
    passed = obs == exp
    detail = "observed %r, expected %r" % (obs, exp)
    if not passed:
        detail += ("; missing %r, extra %r"
                   % (sorted(set(exp) - set(obs)),
                      sorted(set(obs) - set(exp))))
    return passed, detail


def dict_match(observed, expected, tol=FLOAT_TOL):
    """Dict equality, key by key (float values within ``tol``).

    Ground truth: the expected dict is hand-derived per key (e.g.
    per-requirement degrees, per-requirement volatility points).
    Limits: a key missing on either side fails the metric; extra
    observed keys also fail it — the comparison is exact, not a subset.
    """
    obs = observed or {}
    exp = expected or {}
    if set(obs) != set(exp):
        return False, ("keys differ: observed %r, expected %r"
                       % (sorted(obs), sorted(exp)))
    bad = {}
    for key in exp:
        ok, _ = exact_match(obs[key], exp[key], tol=tol)
        if not ok:
            bad[key] = (obs[key], exp[key])
    if bad:
        return False, "mismatched keys: %r" % (bad,)
    return True, "all %d keys match: %r" % (len(exp), exp)


def subset_contains(observed, expected):
    """Every expected element is present in the observed collection.

    Ground truth: the expected elements MUST be present (e.g. a
    superseded requirement must be in the blast-radius confirmed set).
    Limits: extra observed elements do not fail the metric — the
    traversal is deliberately conservative, so the ground truth is
    inclusion, not equality. Use :func:`list_match` where equality is
    the claim.
    """
    obs = set(observed or [])
    exp = set(expected or [])
    missing = sorted(exp - obs)
    passed = not missing
    detail = ("all %d expected present in %d observed"
              % (len(exp), len(obs))) if passed else \
        "missing from observed: %r (observed %r)" % (missing, sorted(obs))
    return passed, detail


def dict_subset_match(observed, expected, tol=FLOAT_TOL):
    """Every expected (key -> value) pair is present with equal value.

    Ground truth: the expected pairs must hold (e.g. a confirmed node's
    via-edge list must be exactly [SUPERSEDES]). Limits: extra observed
    keys do not fail the metric.
    """
    obs = observed or {}
    for key, value in (expected or {}).items():
        if key not in obs:
            return False, "key %r missing from observed %r" % (key, sorted(obs))
        ok, _ = exact_match(obs[key], value, tol=tol)
        if not ok:
            return False, ("key %r: observed %r, expected %r"
                           % (key, obs[key], value))
    return True, "all %d expected pairs present" % len(expected or {})


def within_budget(observed_seconds, max_seconds):
    """Runtime completion check: observed seconds <= budget.

    Ground truth: the budget is a stated completion expectation (120 s
    for the large-graph datasets), not a performance claim. Limits:
    wall-clock seconds are machine-dependent; the number is a
    measurement of this run on this machine, and only the curve across
    sizes carries meaning.
    """
    try:
        seconds = float(observed_seconds)
    except (TypeError, ValueError):
        return False, "unparseable runtime %r" % (observed_seconds,)
    passed = seconds <= float(max_seconds)
    return passed, "%.3f seconds (budget %.0f s)" % (seconds, max_seconds)


def precision_recall(observed_set, expected_set):
    """Precision and recall over known sets, as exact fractions.

    Ground truth: ``expected_set`` is the known answer (e.g. the set of
    requirements a rule must flag); ``observed_set`` is what the
    algorithm flagged. Both are sets of ids, not samples. Limits:
    precision/recall measure set agreement only; they say nothing about
    why an element was flagged or missed.
    """
    obs = set(observed_set or [])
    exp = set(expected_set or [])
    true_pos = len(obs & exp)
    precision = Fraction(true_pos, len(obs)) if obs else Fraction(1, 1) \
        if not exp else Fraction(0, 1)
    recall = Fraction(true_pos, len(exp)) if exp else Fraction(1, 1)
    passed = precision == 1 and recall == 1
    detail = ("precision %s (%d/%d), recall %s (%d/%d)"
              % (precision, true_pos, len(obs),
                 recall, true_pos, len(exp)))
    if obs - exp:
        detail += "; false positives %r" % sorted(obs - exp)
    if exp - obs:
        detail += "; false negatives %r" % sorted(exp - obs)
    return passed, detail


def harmonic_number(n):
    """H_n = 1 + 1/2 + ... + 1/n (exact Fraction)."""
    return sum((Fraction(1, k) for k in range(1, n + 1)), Fraction(0, 1))


def greedy_within_harmonic_bound(greedy_size, optimum_size, max_set_size):
    """Chvatal bound check for greedy set cover.

    Ground truth: greedy set cover is within a factor H_n of optimal,
    where n is the largest set size and H_n the nth harmonic number
    (Chvatal 1979). The check is greedy_size <= H_n * optimum_size.
    Limits: the bound is a worst-case guarantee — passing it says the
    greedy result is within the proven factor, not that it is optimal
    or good. The exact gap (greedy - optimum) is reported alongside
    as a count.
    """
    bound = harmonic_number(max_set_size) * optimum_size
    passed = Fraction(greedy_size, 1) <= bound
    detail = ("greedy %d, optimum %d, H_%d = %s, bound %s, gap %d"
              % (greedy_size, optimum_size, max_set_size,
                 harmonic_number(max_set_size), bound,
                 greedy_size - optimum_size))
    return passed, detail


def brute_force_set_cover(coverage):
    """Exact minimum set cover by enumerating subsets.

    ``coverage`` maps control id -> set of universe elements. Returns
    ``(optimum_size, one_optimum_pick_list)``. Ground truth: the
    enumeration is exhaustive over subsets in increasing size, so the
    first covering subset found is optimal by construction. Limits:
    exponential — refuses inputs with more than
    ``BRUTE_FORCE_MAX_CONTROLS`` controls or a universe larger than
    ``BRUTE_FORCE_MAX_UNIVERSE`` elements, raising ValueError rather
    than approximating.
    """
    controls = sorted(coverage)
    universe = set().union(*coverage.values()) if coverage else set()
    if len(controls) > BRUTE_FORCE_MAX_CONTROLS:
        raise ValueError(
            "brute force refused: %d controls exceeds the %d cap"
            % (len(controls), BRUTE_FORCE_MAX_CONTROLS))
    if len(universe) > BRUTE_FORCE_MAX_UNIVERSE:
        raise ValueError(
            "brute force refused: universe of %d exceeds the %d cap"
            % (len(universe), BRUTE_FORCE_MAX_UNIVERSE))
    if not universe:
        return 0, []
    for size in range(1, len(controls) + 1):
        for combo in itertools.combinations(controls, size):
            covered = set()
            for ctrl in combo:
                covered |= coverage[ctrl]
            if covered >= universe:
                return size, list(combo)
    return len(controls), controls


def coverage_from_mapping_rows(mapping_rows):
    """Control -> {(framework, requirement)} for Partial rows.

    The same universe construction algorithm 10 uses (Partial-covered
    requirements only, keyed by (framework, requirement)).
    """
    coverage = {}
    for row in mapping_rows:
        if row.get("Match_Strength") != "Partial":
            continue
        fw = row.get("framework") or "?"
        coverage.setdefault(row["Control_ID"], set()).add(
            (fw, row["Req_ID"]))
    return coverage
