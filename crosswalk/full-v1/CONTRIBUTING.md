# Contributing

> **NOT YET ATTORNEY-REVIEWED.** This is a public crosswalk, not legal advice.
> **Framework verification dates vary. See each framework directory and source manifest for the applicable verification date.** **Next check:** 18 February 2027.

## How to report an error

Open an issue at
[github.com/Sindria-Nexus/sindria-nexus-compliance-library/issues](https://github.com/Sindria-Nexus/sindria-nexus-compliance-library/issues).

Or email contact@sindrianexus.com.

## What a correction needs

A correction is actionable when it gives all four of these:

1. **The framework** — which of the four frameworks it concerns (EU AI Act,
   NIST AI Risk Management Framework, Colorado SB 26-189, or California AI
   laws).
2. **The section or citation** — the exact article, section, or requirement
   (e.g. EU AI Act Art. 50, NIST AI RMF GOVERN 1.1, CRS §6-1-1704,
   Civ. Code §3111).
3. **An official link** — a link to the official source (EUR-Lex, a NIST
   publication, leg.colorado.gov, leginfo, a government agency page, the
   Official Journal, a court filing). A secondary source alone is not enough
   to close an open item, though it can point the way to the official one.
4. **The date you checked it** — the date you read the source.

Corrections that name a section without an official link, or that rest on
a secondary source alone, are recorded as open items rather than applied.

## What happens next

Corrections are reviewed within a few business days. Accepted corrections
are applied in the next version and recorded in
[CHANGELOG.md](CHANGELOG.md). If a correction changes a screening result
or a mapping, the change is noted in the changelog entry.

## What not to send

- Do not send legal advice or ask for it in an issue — this crosswalk is not
  a legal service.
- Do not send text copied from ISO/IEC 42001 or any other paid standard.
- Do not send personal data.

## Contributing in Pass 6–7 (code, algorithms, benchmarks)

The Pass 6–7 package is a dataset plus a standard-library-only Python
engine. Python 3, no third-party dependencies, no network access except
the opt-in monitoring / link checks, no credentials anywhere. Every
contribution below is checked by `scripts/verify_pass4.py` (154 checks,
including the file inventory) and by the full unit suite
(`python3 -m unittest discover -s tests`, 536 tests).

### How to add an algorithm

1. Write one module in `algorithms/` (for example
   `algorithms/alg11_name.py`). The module docstring must state the
   problem, formulation, inputs, outputs, assumptions, limitations,
   complexity, and the honesty classification from
   [RESEARCH_METHODOLOGY.md](RESEARCH_METHODOLOGY.md) — (a) original
   research hypothesis, (b) original implementation of a known idea,
   (c) adaptation of an established algorithm, or (d) established method
   used as a baseline — with the literature comparison cited. Expose
   `run(...)` returning a JSON-serialisable dict and a module-level
   `ALGORITHM = {"id", "name", "classification"}`.
2. Register it in `algorithms/__init__.py` (`ALGORITHMS`, numeric id and
   slug) and add a printer in `algorithms/cli.py` (`_PRINTERS` plus a
   `_print_algN` function). Verify `python3 -m algorithms.cli --list`
   shows it and `python3 -m algorithms.cli <id>` exits 0 (with
   `--json` writing valid JSON).
3. Add tests in `tests/test_algorithms_*.py`: unit tests on synthetic
   inputs, at least one adversarial case (empty input, contradictory
   dates, circular input, missing id), and a determinism check (two
   runs, byte-identical output). No network in tests; build synthetic
   graphs/CSVs in memory or in `tempfile`.
4. Document it in [ALGORITHM_CATALOG.md](ALGORITHM_CATALOG.md) (purpose,
   classification, inputs, outputs, key numbers on real data,
   limitations, what it does NOT do) and, where it touches a designed
   concept, in the catalog's reconciliation table. Record the literature
   comparison in [RESEARCH_METHODOLOGY.md](RESEARCH_METHODOLOGY.md).
   Never claim the algorithm is novel, never emit a probability, and
   never present a heuristic flag as a finding.
5. If the algorithm changes a derived number, update
   [REGULATORY_INTELLIGENCE.md](REGULATORY_INTELLIGENCE.md) and the
   expected values in the scripts that track it — and record the change
   in [CHANGE_MANIFEST.md](CHANGE_MANIFEST.md).

### How to add a benchmark dataset + ground truth

1. Add the dataset to `benchmarks/datasets.py` with a scenario letter,
   a construction, and a `ground_truth` (expected value + derivation +
   limits). **Ground truth is derived by hand from the construction and
   the algorithm's documented rules — never by running the algorithm
   and copying its output.** Where a value is computed (a Jaccard, a
   set-cover optimum), show the sets and the arithmetic.
2. Add the spec to `benchmarks/harness.py` if it needs a new metric
   shape, and the metric to `benchmarks/metrics.py` if it needs a new
   comparison (only metrics with defensible ground truth: exact match,
   sorted-list / dict equality, subset inclusion, precision/recall as
   exact fractions over known sets, exact set-cover optimum by
   brute-force enumeration, the Chvátal harmonic bound, a wall-clock
   completion budget). No probabilities, no confidence percentages, no
   scores.
3. Add tests in `tests/test_benchmarks.py`, run the harness
   (`python3 -m benchmarks.harness --all --json /tmp/benchmarks.json`),
   and record the result in [BENCHMARKS.md](BENCHMARKS.md) — including
   any FAIL, honestly, with the exact reason. An empty dataset is
   INCONCLUSIVE by harness rule; nothing may pass vacuously. Datasets
   are synthetic and labelled as such; a synthetic PASS is never a claim
   about real-world accuracy.

### The no-silent-change rule

Nothing in this package is changed silently. Every data change, code
change, count-tracking update, documentation change, and bug fix gets a
row in [CHANGE_MANIFEST.md](CHANGE_MANIFEST.md) with the original value,
the new value, the reason, the supporting evidence, the verification,
and the impact on dependent calculations. Preserved items (reviewed and
deliberately not changed) are recorded too, so the preservation is
auditable.

### The manifest rule

`scripts/verify_pass4.py` holds `EXPECTED_FILES`, a tamper-detection
manifest of the exact file list the package ships. Any file you add,
remove, or rename must be added to (or removed from) that list
deliberately, in the same change, with the count check and its label
updated to match — never silently. The same applies to every expected
count in `scripts/verify_pass4.py`, `scripts/audit_main.py`,
`scripts/regulatory_intelligence.py`, and `graph/schema.py`: they track
the data, so a data change means updating them in the same pass and
re-running the suite until it is green.
