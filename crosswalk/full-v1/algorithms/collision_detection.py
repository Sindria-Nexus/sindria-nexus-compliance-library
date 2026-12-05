"""Algorithm 6 — Obligation Collision Detection (Pass 6, Part 3).

Problem
-------
Two requirements from different frameworks can govern the same conduct and
impose duties that pull in different directions: conflicting retention
periods, inconsistent reporting deadlines, different documentation
obligations, conflicting data-handling expectations, or different
accountability structures. A human reviewer wants the *candidate* pairs
surfaced with the textual basis quoted, not a verdict that two laws are
legally incompatible — that verdict requires legal interpretation this
package cannot perform.

Formulation
-----------
Each requirement row contributes a duty text (``Plain_Summary`` + ``Notes``),
a theme, an ``Applies_To`` actor statement, and an ``Effective_Date``.
From the duty text we extract, by regular expression and keyword rules:

* retention periods (a number + a time unit attached to retain/retention,
  in either word order, with number words one..ten recognised);
* reporting deadlines (``within N days/hours/months``, ``N days after``,
  and cadence words: annually / quarterly / monthly / every three months);
* documentation duties (document / record / maintain / publish / disclose
  / report / notify / register / log);
* data-handling duties (delete / anonymise / minimise / encrypt /
  pseudonymise / share / transfer);
* accountability actors (developer / deployer / provider / operator /
  employer / business / controller / processor / auditor / agency).

Candidate pairs are generated only across frameworks (a collision, if it
exists, is a cross-jurisdictional problem; two rows of the same law are
the same legislator speaking) and only where the pair shares at least one
duty type and either >= 3 shared content words or a shared actor token.

Every candidate is classified into exactly one of four classes:

1. ``confirmed_textual_conflict`` — the same duty type (retention or
   reporting deadline), the same actor, the same record/report noun
   ADJACENT to the number on both sides, and exactly ONE primary
   (Plain_Summary) numeric value on each side, the two values
   differing. Numbers buried in ``Notes`` — which cross-reference other
   sections — never support a confirmed conflict, and a requirement
   carrying several numbers for one duty type (several sub-duties) is
   never reduced to a single comparable value. This is the only class
   that asserts a textual contradiction, and it requires all five
   conditions. On the real data the expected count is zero: an early
   looser version of this rule produced 12 false positives (e.g. a
   five-year retention in one requirement's Notes against a three-year
   retention of different records in another's summary), which is why
   the rule is this strict.
2. ``potential_operational_conflict`` — the same duty type with differing
   numeric values or cadences, but actor or scope not proven identical,
   so both duties could bind the same organisation in practice.
3. ``apparent_conflict_requiring_legal_interpretation`` — high lexical
   similarity (shared vocabulary) but duties that differ in actor,
   threshold, timing, or deontic force (one prohibits, the other
   requires). Lexical similarity is NOT legal equivalence: this class
   exists precisely to catch the misleading-similarity case.
4. ``no_identified_conflict`` — screened as a candidate, no conflicting
   duty found.

NEVER automatically declare two laws legally incompatible. The output is
a candidate list for human review with the textual basis quoted for each
finding. If the data contains no confirmed textual conflict, the output
says so explicitly; none is manufactured.

Inputs
------
The four requirements CSVs (``Plain_Summary``, ``Notes``, ``Theme``,
``Applies_To``, ``Effective_Date``) under the package root, or equivalent
requirement dicts passed via ``requirements=``. ``graph_path`` may point
at ``graph/graph.json`` (used only to locate the package root).

Outputs
-------
``run()`` returns a JSON-serialisable dict: per-class finding counts, the
finding list (each with the two requirement ids, class, duty type, the
extracted values, and quoted textual basis), the screened-but-clear
count, and the honesty statements. No ``CONFLICTS_WITH`` graph edge is
created: the graph schema defines that edge type with zero edges, and
inventing one would be inventing a legal fact.

Assumptions
-----------
* Requirement text as written is the duty; ``Gap``/``Rationale`` mapping
  commentary is NOT a duty and is never used as a textual basis.
* ``Effective_Date`` means different things per framework (see the root
  README); dates are compared only to flag contradictory-date *data
  quality* notes, never as duties.
* A retention/deadline value is only comparable when both sides state a
  number in the same unit; a cadence word is never treated as a number.

Limitations
-----------
* No conduct taxonomy exists in the data (see REGULATORY_INTELLIGENCE.md,
  "Obligation Collision Detector", and pass6-research-notes.md §6), so
  "same conduct" is approximated by shared duty type + shared vocabulary
  + shared actor — a heuristic screen, not a formalisation.
* No conflict rule exists in the data (what counts as incompatible is
  undefined in the package); the four classes above are the substitute,
  and classes 2–3 are explicitly review queues, not findings of law.
* Regex extraction misses duties phrased without numbers or keywords;
  absence of a finding is absence of a *detected* candidate, not proof
  that no conflict exists.
* Contradictory dates inside one requirement row (e.g. ``Effective_Date``
  disagreeing with a date stated in ``Notes``) are reported as a
  data-quality note, not as a collision.

Complexity
----------
Extraction is O(R * L) for R requirements of text length L. Candidate
generation is O(R^2) pairwise comparisons over 101 requirements
(5,050 pairs, trivial); each comparison is a set intersection over
small token sets.

Honesty classification
-----------------------
(a) Original research hypothesis (pass6-research-notes.md §6).
Deontic conflict detection is an established research area (Wright,
credulous non-monotonic deontic logic; normative conflict detection via
deontic-modality parsing and lex superior / lex specialis / lex
posterior resolution), but it presupposes formalised norms — obligation
/ permission / prohibition over a defined conduct — which this dataset
does not hold. This module does not adapt that literature; it
implements a rule-based candidate screen and labels every output with
the class that states exactly how much (or how little) it proves.
"""

import re
import sys
from pathlib import Path
from . import common

ALGORITHM = {
    "id": "6",
    "name": "Obligation Collision Detection",
    "classification": "original research hypothesis",
}

__all__ = ["ALGORITHM", "run", "extract_duty_features", "classify_pair",
           "detect_collisions"]

# ---------------------------------------------------------------- constants
_NUMBER_WORDS = {
    "one": 1, "two": 2, "three": 3, "four": 4, "five": 5, "six": 6,
    "seven": 7, "eight": 8, "nine": 9, "ten": 10, "eleven": 11,
    "twelve": 12, "thirteen": 13, "fourteen": 14, "fifteen": 15,
    "sixteen": 16, "seventeen": 17, "eighteen": 18, "nineteen": 19,
    "twenty": 20, "thirty": 30, "forty": 40, "fifty": 50, "sixty": 60,
    "seventy": 70, "eighty": 80, "ninety": 90,
}
_UNIT_DAYS = {"hour": 1 / 24, "day": 1, "week": 7, "month": 30,
              "year": 365}
_CADENCE_DAYS = {"annually": 365, "annual": 365, "yearly": 365,
                 "quarterly": 91, "every three months": 91,
                 "monthly": 30, "weekly": 7, "daily": 1}
_STOPWORDS = frozenset(
    "a an the and or of to in on for with by from as at is are was were be "
    "been being it its this that these those which who whom whose shall must "
    "may will would can could should not no nor if then than when where "
    "under over into per each any all both either neither such other same "
    "more most less least only also have has had do does did their there "
    "here after before between through during about against without within "
    "upon among towards toward upon".split())
_ACTORS = ("developer", "deployer", "provider", "operator", "employer",
           "business", "controller", "processor", "auditor", "agency",
           "government", "registrant", "frontier developer",
           "large frontier developer")
_DOC_KEYWORDS = ("document", "record", "maintain", "publish", "disclose",
                 "report", "notify", "register", "log", "filing", "attest")
_DATA_KEYWORDS = ("delete", "deletion", "anonymis", "minimis", "encrypt",
                  "pseudonym", "share", "transfer", "personal data",
                  "retain", "retention")
# Nouns that pin a retention/deadline value to a *specific* record or report.
_RECORD_NOUNS = ("assessment", "incident", "misconduct", "report",
                 "material", "record", "log", "documentation", "disclosure",
                 "summary", "transparency")

_RETENTION_RE = re.compile(
    r"(?:retain\w*|retention|kept|keep\w*)[^.;]{0,140}?"
    r"(?<![\w-])(\d+(?:\.\d+)?|" + "|".join(_NUMBER_WORDS) + r")\s*"
    r"(hour|day|week|month|year)s?", re.IGNORECASE)
_RETENTION_REV_RE = re.compile(
    r"(?<![\w-])(\d+(?:\.\d+)?|" + "|".join(_NUMBER_WORDS) + r")[\s\-]+"
    r"(hour|day|week|month|year)s?\s+(?:retention|retain\w*)", re.IGNORECASE)
_DEADLINE_RE = re.compile(
    r"within\s+(?<![\w-])(\d+(?:\.\d+)?|" + "|".join(_NUMBER_WORDS) +
    r")\s*(hour|day|week|month|year)s?", re.IGNORECASE)
_DEADLINE_AFTER_RE = re.compile(
    r"(?<![\w-])(\d+(?:\.\d+)?|" + "|".join(_NUMBER_WORDS) + r")\s*"
    r"(day|week|month|year)s?\s+(?:after|before|of)\b",
    re.IGNORECASE)
_DATE_RE = re.compile(r"\b(20\d{2})-(\d{2})-(\d{2})\b")


# ---------------------------------------------------------------- data load
def _find_pkg_root(start=None):
    """Walk up from ``start`` (or this file) to the package root: the dir
    containing the four framework directories and ``graph/graph.json``."""
    here = Path(start).resolve() if start else Path(__file__).resolve().parent
    for cand in [here, *here.parents]:
        if (cand / "graph" / "graph.json").exists() and \
                (cand / "california-preview" / "data").exists():
            return cand
    return Path(__file__).resolve().parent.parent


def _load_requirements(pkg_root, requirements=None):
    """Requirement dicts from the CSVs, or the caller's override (tests)."""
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


# ------------------------------------------------------------- extraction
def _to_number(tok):
    tok = tok.lower()
    if tok in _NUMBER_WORDS:
        return float(_NUMBER_WORDS[tok])
    try:
        return float(tok)
    except ValueError:
        return None


def _norm_days(value, unit):
    unit = unit.lower().rstrip("s")
    if unit == "month" and value == int(value) and int(value) % 12 == 0:
        # Twelve months is one year in ordinary legal usage; the 30-day
        # month is an approximation that breaks exactly at the year
        # boundary (12 x 30 = 360 != 365), turning agreement into a
        # CONFIRMED conflict. Normalize whole years expressed in months.
        # (Pass 7.2 assembly: Alg 6 false positive, "twelve months" vs
        # "one year".) Other month counts keep the 30-day approximation.
        return (int(value) // 12) * 365
    return value * _UNIT_DAYS.get(unit, 1)


def extract_duty_features(req):
    """Extract the structured duty features of one requirement row.

    Returns a dict with: retention (list of {"days", "raw"}), deadlines
    (list of {"days", "raw"}), cadences (list of {"days", "word"}),
    duty_types (set), actors (set), record_nouns (set), content_tokens
    (set), is_prohibition (bool), text (the duty text searched).
    """
    summary = req.get("Plain_Summary") or ""
    notes = req.get("Notes") or ""
    text = summary + " " + notes
    low = text.lower()
    low_summary = summary.lower()
    applies = (req.get("Applies_To") or "").lower()

    def _scan(patterns, source_text, primary):
        """Run the (pattern) list over source_text; each hit records its
        value in days, the raw match, the 80 characters before it (for
        the shared-noun adjacency check), and whether it comes from the
        Plain_Summary (primary) or the Notes."""
        hits = []
        for rx in patterns:
            for m in rx.finditer(source_text):
                val = _to_number(m.group(1))
                if val is None:
                    continue
                start = max(0, m.start() - 80)
                hits.append({"days": _norm_days(val, m.group(2)),
                             "raw": m.group(0).strip()[:120],
                             "context": source_text[start:m.end()],
                             "primary": primary})
        return hits

    retention = _scan([_RETENTION_RE, _RETENTION_REV_RE], low, False) \
        + _scan([_RETENTION_RE, _RETENTION_REV_RE], low_summary, True)
    # Deduplicate: the summary scan is a subset of the full-text scan;
    # keep the primary-tagged copy when a value appears in both.
    seen_vals = {}
    for hit in retention:
        key = (round(hit["days"], 2), hit["raw"][:40])
        if key not in seen_vals or hit["primary"]:
            seen_vals[key] = hit
    retention = list(seen_vals.values())
    deadlines = _scan([_DEADLINE_RE, _DEADLINE_AFTER_RE], low, False) \
        + _scan([_DEADLINE_RE, _DEADLINE_AFTER_RE], low_summary, True)
    seen_vals = {}
    for hit in deadlines:
        key = (round(hit["days"], 2), hit["raw"][:40])
        if key not in seen_vals or hit["primary"]:
            seen_vals[key] = hit
    deadlines = list(seen_vals.values())
    cadences = [{"days": d, "word": w} for w, d in _CADENCE_DAYS.items()
                if w in low]
    duty_types = set()
    if retention:
        duty_types.add("retention")
    if deadlines or cadences:
        duty_types.add("reporting_deadline")
    if any(k in low for k in _DOC_KEYWORDS):
        duty_types.add("documentation")
    if any(k in low for k in _DATA_KEYWORDS):
        duty_types.add("data_handling")
    actors = {a for a in _ACTORS if a in low or a in applies}
    # "frontier developer" contains "developer"; keep the longest match only.
    if "frontier developer" in actors and "developer" in actors:
        actors.discard("developer")
    if "large frontier developer" in actors:
        actors.discard("frontier developer")
    record_nouns = {n for n in _RECORD_NOUNS if n in low}
    tokens = {w for w in re.findall(r"[a-z][a-z\-]{3,}", low)
              if w not in _STOPWORDS}
    is_prohibition = bool(re.search(
        r"\b(must not|shall not|may not|no .* may|prohibit\w*|forbidden|"
        r"outright prohibition|is prohibited)\b", low))
    return {"retention": retention, "deadlines": deadlines,
            "cadences": cadences, "duty_types": duty_types,
            "actors": actors, "record_nouns": record_nouns,
            "content_tokens": tokens, "is_prohibition": is_prohibition,
            "text": text}


def _date_quality_notes(req):
    """Flag a row whose Effective_Date disagrees with a date stated in its
    Notes text (data-quality note, never a collision)."""
    notes = req.get("Notes") or ""
    eff = req.get("Effective_Date") or ""
    found = _DATE_RE.findall(notes)
    notes_dates = {"%s-%s-%s" % d for d in found}
    if eff and notes_dates and eff not in notes_dates:
        return [{"requirement": req.get("Req_ID"),
                 "note": "Effective_Date %s disagrees with date(s) %s "
                         "stated in Notes; data-quality note, not a "
                         "collision." % (eff, sorted(notes_dates)),
                 "kind": "contradictory_dates"}]
    return []


# ----------------------------------------------------------- classification
def classify_pair(a_id, a_feat, b_id, b_feat):
    """Classify one candidate pair. Returns (class, duty_type, detail) or
    None if the pair is not a candidate at all."""
    shared_duties = a_feat["duty_types"] & b_feat["duty_types"]
    shared_tokens = a_feat["content_tokens"] & b_feat["content_tokens"]
    shared_actors = a_feat["actors"] & b_feat["actors"]
    if not shared_duties:
        return None
    if len(shared_tokens) < 3 and not shared_actors:
        return None
    # --- Class 1: confirmed textual conflict (all five conditions) ---
    # Primary (Plain_Summary) values only, exactly one per side, the
    # shared record noun adjacent to the number on both sides. For
    # retention the noun must sit inside the retention phrase itself
    # (the retained object is between "retain" and the period — e.g.
    # "retain assessment records for five years"); for deadlines the
    # noun must appear as a whole word in the 80 characters before the
    # number on both sides. A noun matching only as a substring
    # ("material" inside "materially") never counts.
    for duty, key in (("retention", "retention"),
                      ("reporting_deadline", "deadlines")):
        if duty not in shared_duties:
            continue
        a_prim = [v for v in a_feat[key] if v["primary"]]
        b_prim = [v for v in b_feat[key] if v["primary"]]
        if len(a_prim) != 1 or len(b_prim) != 1:
            continue
        a_val = round(a_prim[0]["days"], 2)
        b_val = round(b_prim[0]["days"], 2)
        if a_val == b_val or not shared_actors:
            continue
        shared_nouns = a_feat["record_nouns"] & b_feat["record_nouns"]
        if duty == "retention":
            a_text = a_prim[0]["raw"].lower()
            b_text = b_prim[0]["raw"].lower()
        else:
            a_text = a_prim[0]["context"].lower()
            b_text = b_prim[0]["context"].lower()
        adjacent = {n for n in shared_nouns
                    if re.search(r"\b" + re.escape(n) + r"\b", a_text)
                    and re.search(r"\b" + re.escape(n) + r"\b", b_text)}
        if adjacent:
            return ("confirmed_textual_conflict", duty,
                    {"values_a_days": [a_val],
                     "values_b_days": [b_val],
                     "shared_actors": sorted(shared_actors),
                     "shared_record_nouns": sorted(adjacent)})
    # --- Class 2: potential operational conflict ---
    # Primary values only (a number buried in Notes belongs to another
    # section, not to this requirement's duty), and a single cadence per
    # side (several cadences mean several sub-duties, not one comparable
    # cadence).
    for duty, key in (("retention", "retention"),
                      ("reporting_deadline", "deadlines")):
        if duty not in shared_duties:
            continue
        a_vals = {round(v["days"], 2) for v in a_feat[key] if v["primary"]}
        b_vals = {round(v["days"], 2) for v in b_feat[key] if v["primary"]}
        if a_vals and b_vals and a_vals != b_vals:
            return ("potential_operational_conflict", duty,
                    {"values_a_days": sorted(a_vals),
                     "values_b_days": sorted(b_vals),
                     "shared_actors": sorted(shared_actors),
                     "reason": "Same duty type with different numeric "
                               "values, but actor or record scope not "
                               "proven identical; both duties could bind "
                               "the same organisation."})
    a_cad = {round(c["days"], 2) for c in a_feat["cadences"]}
    b_cad = {round(c["days"], 2) for c in b_feat["cadences"]}
    if "reporting_deadline" in shared_duties and len(a_cad) == 1 \
            and len(b_cad) == 1 and a_cad != b_cad:
        return ("potential_operational_conflict", "reporting_deadline",
                {"cadence_a_days": sorted(a_cad),
                 "cadence_b_days": sorted(b_cad),
                 "shared_actors": sorted(shared_actors),
                 "reason": "Different reporting cadences for the same "
                           "duty type; scope not proven identical."})
    if shared_duties & {"documentation", "data_handling"} \
            and a_feat["is_prohibition"] != b_feat["is_prohibition"] \
            and len(shared_tokens) >= 6:
        return ("apparent_conflict_requiring_legal_interpretation",
                sorted(shared_duties & {"documentation",
                                        "data_handling"})[0],
                {"shared_tokens": sorted(shared_tokens)[:12],
                 "reason": "High lexical overlap but opposite deontic "
                           "force (one side prohibits, the other "
                           "requires); a lawyer must decide whether the "
                           "duties actually collide."})
    # --- Class 3: apparent conflict (high similarity, divergent duties) ---
    union = a_feat["content_tokens"] | b_feat["content_tokens"]
    jaccard = len(shared_tokens) / len(union) if union else 0.0
    if len(shared_tokens) >= 6 or jaccard >= 0.25:
        return ("apparent_conflict_requiring_legal_interpretation",
                sorted(shared_duties)[0],
                {"shared_tokens": sorted(shared_tokens)[:12],
                 "shared_token_count": len(shared_tokens),
                 "jaccard": round(jaccard, 3),
                 "reason": "High lexical similarity with duties that "
                           "differ in actor, threshold, timing, or "
                           "scope; similarity is not equivalence and "
                           "this pair needs legal interpretation."})
    # --- Class 4: screened, nothing found ---
    return ("no_identified_conflict", sorted(shared_duties)[0],
            {"shared_tokens": sorted(shared_tokens)[:8],
             "shared_token_count": len(shared_tokens),
             "reason": "Candidate screened (shared duty type and "
                       "vocabulary/actor) with no conflicting duty found."})


def detect_collisions(requirements):
    """Run the screen over requirement dicts. Returns the findings dict."""
    feats = {}
    date_notes = []
    for req in requirements:
        rid = req.get("Req_ID")
        if not rid:
            date_notes.append({"requirement": None,
                               "note": "Requirement row with missing "
                                       "Req_ID skipped; cannot be cited.",
                               "kind": "missing_requirement_id"})
            continue
        feats[rid] = (req, extract_duty_features(req))
        date_notes.extend(_date_quality_notes(req))
    findings, screened_clear = [], 0
    ids = sorted(feats)
    for i, a_id in enumerate(ids):
        a_req, a_feat = feats[a_id]
        for b_id in ids[i + 1:]:
            b_req, b_feat = feats[b_id]
            if (a_req.get("Framework") or "") == (b_req.get("Framework") or ""):
                continue
            result = classify_pair(a_id, a_feat, b_id, b_feat)
            if result is None:
                continue
            cls, duty, detail = result
            entry = {
                "requirement_a": a_id, "requirement_b": b_id,
                "framework_a": a_req.get("Framework"),
                "framework_b": b_req.get("Framework"),
                "classification": cls, "duty_type": duty,
                "basis_a": (a_req.get("Plain_Summary") or "")[:200],
                "basis_b": (b_req.get("Plain_Summary") or "")[:200],
                "detail": detail,
            }
            if cls == "no_identified_conflict":
                screened_clear += 1
                if screened_clear <= 5:
                    findings.append(entry)
            else:
                findings.append(entry)
    findings.sort(key=lambda f: (f["classification"], f["requirement_a"],
                                 f["requirement_b"]))
    counts = {"confirmed_textual_conflict": 0,
              "potential_operational_conflict": 0,
              "apparent_conflict_requiring_legal_interpretation": 0,
              "no_identified_conflict": screened_clear}
    for f in findings:
        if f["classification"] != "no_identified_conflict":
            counts[f["classification"]] += 1
    # The class-3 queue is large by design (shared vocabulary is common);
    # keep the output usable by storing the top 50 by shared-token count
    # (counts above still cover every screened pair).
    class3 = [f for f in findings
              if f["classification"]
              == "apparent_conflict_requiring_legal_interpretation"]
    class3.sort(key=lambda f: (-f["detail"].get("shared_token_count", 0),
                               f["requirement_a"], f["requirement_b"]))
    keep_class3 = {id(f) for f in class3[:50]}
    findings = [f for f in findings
                if f["classification"]
                != "apparent_conflict_requiring_legal_interpretation"
                or id(f) in keep_class3]
    return {"findings": findings, "counts_by_class": counts,
            "date_quality_notes": date_notes,
            "findings_note": "All class 1 and class 2 findings are listed. "
                             "Class 3 is capped at the top 50 by shared-token "
                             "count; class 4 at 5 examples. Counts cover "
                             "every screened pair."}


# ------------------------------------------------------------------- run
def run(graph_path=None, requirements=None, pkg_root=None, **kwargs):
    """Run Obligation Collision Detection.

    ``graph_path`` (optional) points at ``graph/graph.json`` and is used
    only to locate the package root. ``requirements`` (optional) overrides
    the CSV load with caller-supplied rows (used by the tests).
    """
    if pkg_root is None:
        pkg_root = _find_pkg_root(
            Path(graph_path).parent.parent if graph_path else None)
    reqs = _load_requirements(pkg_root, requirements=requirements)
    result = detect_collisions(reqs)
    counts = result["counts_by_class"]
    return {
        "algorithm": ALGORITHM,
        "requirements_examined": len(reqs),
        "candidate_pairs_examined": sum(counts.values()),
        "counts_by_class": counts,
        "confirmed_textual_conflicts": counts["confirmed_textual_conflict"],
        "statement": (
            "No confirmed textual conflict was found in the data."
            if counts["confirmed_textual_conflict"] == 0 else
            "%d confirmed textual conflict(s) found; each requires "
            "human legal review before any claim of incompatibility."
            % counts["confirmed_textual_conflict"]),
        "findings": result["findings"],
        "findings_note": result.get("findings_note", ""),
        "date_quality_notes": result["date_quality_notes"],
        "disclaimer": "Candidate list for human review only. No finding "
                      "here declares two laws legally incompatible; "
                      "classes 2 and 3 are review queues, not findings "
                      "of law. Lexical similarity is not legal "
                      "equivalence.",
    }


if __name__ == "__main__":
    import json
    print(json.dumps(run(), indent=2))
