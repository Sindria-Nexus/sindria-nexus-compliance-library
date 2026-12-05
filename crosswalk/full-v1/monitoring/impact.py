"""Requirement-level impact identification for detected changes.

When the change classifier reports that a provision moved (a new or
removed article / section / function code, or a substantive edit),
this module names the crosswalk requirements that *may* be affected,
by matching the moved identifiers against the requirements CSVs.
The match is an identifier match, nothing more:

* EU article ``10`` matches ``EU-AIA-ART10`` (and ``ART10A``-style
  suffixed rows, which share the article).
* CA section ``22757.12`` matches ``CA-SB53-22757-12`` (dots and
  dashes normalised both ways).
* NIST code ``GOVERN-1.1`` matches ``NIST-GOVERN-1-1`` (dots and
  dashes normalised both ways).
* CO section ``6-1-112`` matches a Req_ID containing ``6-1-112``.

Every match carries its basis (``"identifier match: <id>"``) so a
reviewer can see exactly why a row was named. A match is a *lead
for human review*, not a finding: sharing an identifier does not
prove the requirement's mapping is wrong, and a requirement can be
affected by a change whose identifier does not appear in its own
citation (a definitions change, a cross-reference). The classifier
and this matcher are heuristics over identifiers; the legal
judgement stays with the reviewer.

Deterministic, standard library only, no network. Reads only the
package's own requirements CSVs; never writes.
"""

import csv
import re
from pathlib import Path

PKG_ROOT = Path(__file__).resolve().parent.parent

FRAMEWORK_DIRS = {"CA": "california-preview", "EU": "eu-ai-act",
                  "NIST": "nist-ai-rmf", "CO": "colorado"}
FRAMEWORK_PREFIX = {"CA": "ca", "EU": "eu", "NIST": "nist", "CO": "co"}

# Adapter class name -> framework code for the impact match. The ISO
# public adapter has no requirements CSV, so it maps to None: an ISO
# catalogue page moving cannot be matched to a requirement row.
ADAPTER_FRAMEWORK = {
    "EUAIActAdapter": "EU",
    "NISTAdapter": "NIST",
    "CaliforniaAdapter": "CA",
    "ColoradoAdapter": "CO",
    "ISOPublicAdapter": None,
}

# At most this many rows per change: an identifier that matches half
# the crosswalk is not identifying anything, and the queue record
# must stay readable.
MAX_IMPACT_ROWS = 50

# P72-9 (Phase 9): the requirements CSVs are read uncapped here,
# while the sibling loaders cap CSVs at 10 MB (D5, Pass 7 security
# review — graph/build.py MAX_CSV_BYTES, algorithms/common.py
# check_csv_size). Same bound, same failure mode (loud refusal).
MAX_CSV_BYTES = 10 * 1024 * 1024


def _normalise(identifier):
    """Collapse separators so '22757.12', '22757-12' and '22757_12'
    compare equal, and upper-case everything."""
    return re.sub(r"[^A-Z0-9]+", "-", str(identifier).strip().upper()
                  ).strip("-")


def _load_requirements(framework, pkg_root=None):
    """(Req_ID, Citation) pairs for one framework's requirements CSV."""
    root = Path(pkg_root) if pkg_root is not None else PKG_ROOT
    path = root / FRAMEWORK_DIRS[framework] / "data" / (
        FRAMEWORK_PREFIX[framework] + "_requirements.csv")
    if path.stat().st_size > MAX_CSV_BYTES:
        raise ValueError(
            f"{path}: exceeds the {MAX_CSV_BYTES}-byte CSV size cap; "
            "refusing to load it")
    with open(path, newline="", encoding="utf-8") as fh:
        return [(row["Req_ID"], row.get("Citation", ""))
                for row in csv.DictReader(fh)]


def _identifier_variants(framework, group, identifier):
    """All the forms one identifier can take in a Req_ID / Citation.

    EU articles are matched as ``ART<n>`` (so ``10`` matches
    ``EU-AIA-ART10``); CA sections as the dotted number itself
    (``22757.12``); NIST codes and CO sections as themselves.
    """
    variants = {_normalise(identifier)}
    if framework == "EU" and group == "articles":
        variants.add(_normalise("ART" + identifier))
    return variants


def identify_impact(framework, new_identifiers, removed_identifiers,
                    pkg_root=None):
    """Requirements possibly affected by a change.

    ``framework`` is a framework code (``CA`` / ``EU`` / ``NIST`` /
    ``CO``) or None (no requirements CSV — returns []). Identifier
    dicts are the classifier's ``{group: [ids]}`` shape. Returns a
    list of ``{"req_id", "framework", "basis", "identifier",
    "direction"}`` dicts, sorted by Req_ID, de-duplicated (one row
    per requirement, first direction wins: a requirement named by
    both a new and a removed identifier is listed once, as
    ``"changed"``). ``direction`` is ``"added"`` / ``"removed"`` /
    ``"changed"``.
    """
    if framework is None or framework not in FRAMEWORK_DIRS:
        return []
    try:
        requirements = _load_requirements(framework, pkg_root)
    except (OSError, KeyError):
        return []
    matches = {}

    def _match(identifier, group, direction):
        for variant in _identifier_variants(framework, group, identifier):
            var_tokens = variant.split("-")
            for req_id, citation in requirements:
                # Token-sequence match on the normalised Req_ID and
                # Citation: the identifier must appear as whole
                # tokens in order, so article "5" never matches
                # "ART50" and section "22757.12" never matches
                # "22757.11" — while a subsection row whose citation
                # names the parent section (e.g. §22757.12(d)) still
                # matches, because a change to the parent section
                # plausibly affects it.
                for hay in (_normalise(req_id), _normalise(citation)):
                    hay_tokens = hay.split("-")
                    n = len(var_tokens)
                    if any(hay_tokens[i:i + n] == var_tokens
                           for i in range(len(hay_tokens) - n + 1)):
                        if req_id not in matches:
                            matches[req_id] = {
                                "req_id": req_id,
                                "framework": framework,
                                "basis": "identifier match: %s" % identifier,
                                "identifier": identifier,
                                "direction": direction,
                            }
                        elif matches[req_id]["direction"] != direction:
                            matches[req_id]["direction"] = "changed"
                        break

    for group, ids in (new_identifiers or {}).items():
        for identifier in ids:
            _match(identifier, group, "added")
    for group, ids in (removed_identifiers or {}).items():
        for identifier in ids:
            _match(identifier, group, "removed")
    out = [matches[req_id] for req_id in sorted(matches)]
    return out[:MAX_IMPACT_ROWS]
