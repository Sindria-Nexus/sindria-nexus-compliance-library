"""Algorithm 7C — Regulatory Contradiction Resolution (Pass 7.2, Phase 7a).

Problem
-------
Algorithm 6 screens cross-framework requirement pairs for candidate
conflicts and reports 0 confirmed textual conflicts, 52 potential
operational conflicts and 953 apparent conflicts requiring legal
interpretation on the real data. The Phase 1 Gap/Strength
Contradiction Detector reports 6 findings on the real rows, all
``none_strength_substantive_evidence``, all LOW severity. Neither
result says what to DO with an apparent contradiction: is it a
genuine conflict between two live duties, a superseded text, two
duties that govern different conduct, parallel duties from different
jurisdictions that both apply, or a scheduled change that has not
bitten yet? Treating all 964 apparent pairs as genuine conflicts
would be wrong by construction — the detector matched them on shared
vocabulary, not on same conduct. This engine is the structured
disposition mechanism: it takes an apparent contradiction (a pair of
norms, or a detector finding) and applies an ordered set of
resolution rules — authority, jurisdiction, scope, effective dates,
supersession, applicability — and returns exactly one disposition
with the rule that fired and the reasoning chain. It never
automatically treats an apparent contradiction as a genuine
conflict: GENUINE_CONFLICT is the strictest outcome and requires
same conduct, same actor, both norms effective, incompatible
modalities, and no resolving rule.

Formulation (deterministic, stdlib-only)
-----------------------------------------
A *norm* is a dict: ``req_id``, ``framework``, ``jurisdiction``,
``authority`` (binding_law / guidance / secondary), ``effective_from``,
``effective_to``, ``status`` (in_effect / not_yet_effective / stayed /
repealed / superseded / proposed), ``scope`` (the Applies_To text),
``scope_contains`` (ids of scopes it strictly contains, when known),
``supersedes`` / ``superseded_by`` (req ids, when known), ``conduct``
(the duty type, e.g. "retention"), ``record_nouns`` (the shared
record noun, e.g. "assessment records"), ``actors`` (the duty's
actors), ``modality`` (obligation / prohibition), ``values`` (numeric
duty values in days, when the duty carries one).

``resolve_pair(a, b, reference_date)`` applies the rules in order
(first match wins; the order is part of the method and is stated in
the output):

1. ``RESOLVED_BY_SUPERSESSION`` (lex posterior, explicit) — one
   norm names the other in ``supersedes`` / ``superseded_by`` and
   the successor is in effect at the reference date. The superseded
   norm no longer governs.
2. ``NOT_A_CONFLICT_DIFFERENT_CONDUCT`` — the duty types differ, or
   the record-noun sets are disjoint: the detector matched shared
   vocabulary, not the same conduct.
3. ``NOT_A_CONFLICT_DIFFERENT_ACTOR`` — the actor sets are disjoint
   and both non-empty: different actors, both duties can stand.
4. ``SUSPENDED_LITIGATION`` — either norm is stayed: resolution is
   deferred until the stay lifts; neither norm prevails meanwhile.
5. ``SCHEDULED_NOT_CONFLICTING`` — either norm is not yet effective:
   no live conflict exists; re-check at the later effective date.
6. ``RESOLVED_BY_AUTHORITY`` (lex superior) — same jurisdiction,
   different authority ranks: the higher authority prevails.
7. ``RESOLVED_BY_SCOPE`` (lex specialis) — same jurisdiction and
   authority, one scope strictly contains the other: the narrower
   norm prevails. Fires only when scope nesting is stated
   (``scope_contains``); the package's rows do not record scope
   hierarchies, so this rule does not fire on real data.
8. ``RESOLVED_BY_RECENCY`` (lex posterior, implicit) — same
   jurisdiction, authority and scope, different effective dates:
   the later norm prevails.
9. ``GENUINE_CONFLICT`` — different jurisdictions, same conduct,
   same actor, both effective, incompatible modalities. The
   incompatibility test is sentence-level, not lexical: a prohibition
   counts only when the sentence carrying it names the shared
   record noun, and the obligation it conflicts with must be an
   obligation sentence about the same noun (or the same duty type
   with different numeric values attached to the same noun). A
   "may not" anywhere in a long summary does not conflict with an
   obligation elsewhere in another summary. The ONLY outcome that
   asserts a conflict, and it still carries "requires human legal
   judgment to confirm".
10. ``NOT_A_CONFLICT_PARALLEL_DUTIES`` — different jurisdictions,
    same conduct and actor, both effective, compatible modalities:
    cumulative duties; both apply.
11. ``UNRESOLVED`` — same jurisdiction, no resolving rule applies:
    the engine refuses to declare the outcome. A same-jurisdiction
    conflict with no applicable priority rule is for a court or a
    human lawyer, not for this engine.

``resolve_detector_finding(finding, rows)`` disposes Phase 1 /
Algorithm A findings: ``none_strength_substantive_evidence`` is
NOT_A_CONTRADICTION (the package convention lets None rows name
what *would* evidence the control; unqualified artifact-naming is
a prose review item, not a conflict between norms); the other
row-level kinds are REVIEW_ITEM_NOT_NORM_CONFLICT (internal
prose/verdict inconsistency, routed to human review, not to the
norm resolver); ``duplicate_row_conflicting_strength`` is
DATA_CONFLICT (two verdicts for one row — a data fix, not a legal
conflict); cross-row kinds are routed into ``resolve_pair`` when
the rows are supplied, else NEEDS_ROWS.

Prior art and originality
-------------------------
Classification: (c) adaptation of established methods. The three
priority principles — lex superior, lex specialis, lex posterior —
are established legal doctrine (see e.g. Suber, "Paradox of
Self-Amendment", §16: the later statute prevails over the earlier
where they are irreconcilable; the higher authority prevails even
when older; the specific prevails over the general at the same
level), and their sufficiency as an axiomatisation of norm-conflict
resolution is proven in the defeasible deontic calculus of Olson,
Salas-Damian & Forbus ("A Defeasible Deontic Calculus for
Resolving Norm Conflicts"). Deontic conflict detection over
formalised norms is established research; it presupposes formalised
norms, which this dataset does not have (the same blocker algorithm
6 records). What is original here is only the application: the
ordered rule procedure over this package's requirement rows and
algorithm 6's own duty features, with the strict genuine-conflict
test and the explicit UNRESOLVED refusal. This is NOT a novel
algorithm in the research sense and is not claimed as one.

Inputs
------
Norm-pair dicts (injected, or built from the requirement rows plus
algorithm 6's ``extract_duty_features`` / ``classify_pair``), Phase
1 finding dicts (from ``algorithms.contradiction``), and a reference
date (default 2026-12-04). Authority and jurisdiction are derived
from the framework by a stated mapping (CA/EU/CO = binding law;
NIST AI RMF = voluntary guidance), documented in
``FRAMEWORK_AUTHORITY`` / ``FRAMEWORK_JURISDICTION``.

Outputs
-------
``run()`` returns a JSON-serialisable dict: the disposition of every
algorithm 6 class-1/2/3 pair on the real data (all 1,002 of them,
uncapped), the disposition of the 6 Phase 1 findings, the two
package supersession pairs (SB 24-205 vs SB 26-189; pre/post-Omnibus
Art. 10(5)), counts by outcome, and the naive-baseline comparison
("every apparent pair is a genuine conflict" vs the resolver's
dispositions). Every disposition names the rule that fired and the
reasoning.

Assumptions and limits
-----------------------
* "Same conduct" is algorithm 6's approximation (same duty type +
  shared record noun + shared actor), not a legal finding. The
  resolver inherits that approximation and says so on every pair.
* Scope nesting is not recorded in the package's rows, so lex
  specialis cannot fire on real data; it is exercised on synthetic
  fixtures only, where nesting is stated.
* Authority is assigned by framework, not per row: a NIST row is
  guidance, a CA/EU/CO row is binding law. A binding-law row that
  rests on a secondary source does not change authority rank — the
  rank is about the instrument, not the source that was read.
* GENUINE_CONFLICT is a candidate for human confirmation, never a
  declaration that two laws are legally incompatible. Absence of a
  GENUINE_CONFLICT outcome is absence of a *detected* genuine
  conflict under the strict test, not proof of none.
* Deterministic, standard library only, no network. Output order
  is sorted by pair id, never input order.
"""

import json
import re
from datetime import date
from pathlib import Path

ALGORITHM = {
    "id": "contradiction-resolution",
    "name": "Regulatory Contradiction Resolution",
    "classification": ("(c) adaptation of established methods — lex "
                       "superior / lex specialis / lex posterior "
                       "(Olson, Salas-Damian & Forbus, defeasible "
                       "deontic calculus) applied to this package's "
                       "requirement rows and algorithm 6's duty "
                       "features; NOT a novel algorithm"),
}

# Package root is the parent of this ``algorithms/`` directory.
PKG_ROOT = Path(__file__).resolve().parent.parent

REFERENCE_DATE = date(2026, 12, 4)

# Stated framework -> authority / jurisdiction mapping. CA, EU and CO
# are binding law (statute / regulation); the NIST AI RMF is voluntary
# guidance (REGULATORY_INTELLIGENCE.md: binding law = 1.0, voluntary
# guidance = 0.5). Lower rank number = higher authority (lex superior).
FRAMEWORK_AUTHORITY = {"CA": "binding_law", "EU": "binding_law",
                       "CO": "binding_law", "NIST": "guidance"}
FRAMEWORK_JURISDICTION = {"CA": "California", "EU": "European Union",
                          "CO": "Colorado",
                          "NIST": "United States (federal)"}
AUTHORITY_RANK = {"binding_law": 1, "regulation": 1, "guidance": 2,
                  "standard": 2, "secondary": 3}

# Dispositions, in rule order (see the module docstring).
OUTCOMES = ("RESOLVED_BY_SUPERSESSION",
            "NOT_A_CONFLICT_DIFFERENT_CONDUCT",
            "NOT_A_CONFLICT_DIFFERENT_ACTOR",
            "SUSPENDED_LITIGATION",
            "SCHEDULED_NOT_CONFLICTING",
            "RESOLVED_BY_AUTHORITY",
            "RESOLVED_BY_SCOPE",
            "RESOLVED_BY_RECENCY",
            "GENUINE_CONFLICT",
            "NOT_A_CONFLICT_PARALLEL_DUTIES",
            "UNRESOLVED")

# Phase 1 / Algorithm A finding kinds and their dispositions when no
# norm pair is involved. Cross-row kinds route into resolve_pair
# when the rows are supplied (see resolve_detector_finding).
FINDING_DISPOSITIONS = {
    "none_strength_substantive_evidence": "NOT_A_CONTRADICTION",
    "partial_strength_total_denial": "REVIEW_ITEM_NOT_NORM_CONFLICT",
    "none_strength_partial_help": "REVIEW_ITEM_NOT_NORM_CONFLICT",
    "partial_strength_no_evidence": "REVIEW_ITEM_NOT_NORM_CONFLICT",
    "gap_rationale_disagreement": "REVIEW_ITEM_NOT_NORM_CONFLICT",
    "overstated_equivalence": "REVIEW_ITEM_NOT_NORM_CONFLICT",
    "source_claim_contradicted": "REVIEW_ITEM_NOT_NORM_CONFLICT",
    "full_strength_not_full": "REVIEW_ITEM_NOT_NORM_CONFLICT",
    "missing_evidence": "REVIEW_ITEM_NOT_NORM_CONFLICT",
    "unsupported_compliance_claim": "REVIEW_ITEM_NOT_NORM_CONFLICT",
    "evidence_gap_conflict": "REVIEW_ITEM_NOT_NORM_CONFLICT",
    "duplicate_row_conflicting_strength": "DATA_CONFLICT",
    "control_incompatible_requirements": "CANDIDATE_NORM_PAIR",
    "equivalent_classification_conflict": "CANDIDATE_NORM_PAIR",
}


def parse_date(value):
    """Parse an ISO date string (or a date) to a date, or None."""
    if value is None:
        return None
    if isinstance(value, date):
        return value
    text = str(value).strip()
    if not text:
        return None
    try:
        year, month, day = (int(part) for part in text.split("-"))
        return date(year, month, day)
    except (ValueError, TypeError):
        return None


def norm_from_requirement(row, features=None):
    """Build a norm dict from a requirement row (+ alg 6 features).

    ``features`` is the output of
    ``algorithms.collision_detection.extract_duty_features`` for the
    row; when omitted, conduct/actor/modality/values are empty and
    the pair rules that need them return "unknown" rather than
    guessing. Authority and jurisdiction come from the framework
    mapping, never from the row text.
    """
    fw = (row.get("framework") or "").strip()
    if not fw:
        # collision_detection's loader does not add a "framework"
        # key; derive it from the Req_ID prefix.
        fw = (row.get("Req_ID", "")[:2] or "").upper()
    features = features or {}
    return {
        "req_id": row.get("Req_ID", ""),
        "framework": fw,
        "jurisdiction": FRAMEWORK_JURISDICTION.get(fw, "unknown"),
        "authority": FRAMEWORK_AUTHORITY.get(fw, "secondary"),
        "effective_from": row.get("Effective_Date") or None,
        "effective_to": None,
        "status": (row.get("Status") or "").strip(),
        "scope": row.get("Applies_To") or "",
        "scope_contains": [],
        "supersedes": None,
        "superseded_by": None,
        "conduct": sorted(features.get("duty_types") or []),
        "record_nouns": sorted(features.get("record_nouns") or []),
        "actors": sorted(features.get("actors") or []),
        "modality": ("prohibition" if features.get("is_prohibition")
                     else "obligation"),
        "values": sorted({round(hit["days"], 2)
                          for hit in (features.get("retention") or [])
                          + (features.get("deadlines") or [])}),
        # Full duty text, for the sentence-level genuine-conflict
        # test. Value contexts (80 chars before each numeric hit)
        # tie numeric values to the words around them.
        "text": ((row.get("Plain_Summary") or "") + " "
                 + (row.get("Notes") or "")).strip(),
        "value_contexts": [hit.get("context", "")
                           for hit in (features.get("retention") or [])
                           + (features.get("deadlines") or [])],
    }


def _is_effective(norm, ref):
    """True when the norm is in effect at ``ref`` (dates + status)."""
    status = (norm.get("status") or "").strip().lower()
    if status in ("stayed",):
        return False
    if status in ("not yet in effect", "proposed", "draft"):
        return False
    start = parse_date(norm.get("effective_from"))
    if start is not None and start > ref:
        return False
    end = parse_date(norm.get("effective_to"))
    if end is not None and end <= ref:
        return False
    return True


def _is_stayed(norm):
    return (norm.get("status") or "").strip().lower() == "stayed"


def _is_not_yet_effective(norm, ref):
    status = (norm.get("status") or "").strip().lower()
    if status in ("not yet in effect", "proposed", "draft"):
        return True
    start = parse_date(norm.get("effective_from"))
    return start is not None and start > ref


def _same_conduct(a, b):
    """Same conduct under algorithm 6's approximation.

    Returns (same, reason, shared_nouns): same duty type AND a
    shared record noun. An empty conduct on either side means
    "unknown", never "same". The shared nouns are returned so the
    genuine-conflict test can demand that the conflicting sentences
    govern the same noun.
    """
    a_conduct = set(a.get("conduct") or [])
    b_conduct = set(b.get("conduct") or [])
    if not a_conduct or not b_conduct:
        return False, "conduct unknown on at least one side", []
    if not (a_conduct & b_conduct):
        return False, ("duty types differ (%s vs %s)"
                       % (sorted(a_conduct), sorted(b_conduct))), []
    a_nouns = set(a.get("record_nouns") or [])
    b_nouns = set(b.get("record_nouns") or [])
    shared = sorted(a_nouns & b_nouns)
    if a_nouns and b_nouns and not shared:
        return False, ("no shared record noun (%s vs %s)"
                       % (sorted(a_nouns), sorted(b_nouns))), []
    return True, ("same duty type %s with shared record noun %s"
                  % (sorted(a_conduct & b_conduct),
                     shared if shared else "unspecified")), shared


def _same_actor(a, b):
    """Same actor: overlapping actor sets, or unknown on a side."""
    a_actors = set(a.get("actors") or [])
    b_actors = set(b.get("actors") or [])
    if not a_actors or not b_actors:
        return None  # unknown, not "different"
    return bool(a_actors & b_actors)


# Sentence-level modality patterns. A prohibition counts only when
# its sentence names the shared record noun; an obligation counts
# only when its sentence names the same noun. This is the guard
# that keeps a "may not" in one part of a long summary from
# "conflicting" with an obligation in another summary about a
# different act (the failure mode that produced 37 false genuine
# conflicts on the first run of this engine against the real data).
_PROHIBITION_RE = re.compile(
    r"\b(must not|shall not|may not|prohibit\w*|forbidden|"
    r"is prohibited|are prohibited)\b", re.I)
_OBLIGATION_RE = re.compile(
    r"\b(must|shall|is required to|are required to|required to)\b",
    re.I)


def _sentences(text):
    return [s.strip() for s in re.split(r"[.;]\s+", text or "")
            if s.strip()]


def _sentence_about(text, pattern, noun):
    """First sentence where ``pattern`` (a modal verb) governs ``noun``.

    "Governs" is approximated lexically: the noun must appear as a
    whole word within 15 words either side of the modal-verb match.
    A whole-word, proximity test — not a substring test — so
    "materially" does not match the noun "material", and a noun
    mentioned in an unrelated clause of a long sentence does not
    count as governed by the modal. This is the guard that keeps
    coincidental shared words (e.g. "material" in "materially
    distort" vs "material modifications") from reading as a modal
    conflict. Returns the sentence, or None.
    """
    noun_re = re.compile(r"\b%s\b" % re.escape(noun.lower()), re.I)
    for sentence in _sentences(text):
        for match in pattern.finditer(sentence):
            words_before = sentence[:match.start()].split()
            words_after = sentence[match.end():].split()
            # Join the window and search the whole noun phrase: a
            # per-word search can never match a multi-word noun
            # ("incident logs"), which made genuine modality
            # conflicts invisible. The proximity guard is unchanged
            # — the noun must still sit within 15 words of the
            # modal — and \b keeps the whole-word guard.
            window_text = " ".join(words_before[-15:]
                                   + words_after[:15])
            if noun_re.search(window_text):
                return sentence
    return None


def _modalities_incompatible(a, b, shared_nouns):
    """Sentence-level incompatibility on the same conduct.

    Returns (incompatible, reason, evidence). Two branches:

    * Modalities differ (one prohibition, one obligation): genuine
      only when a shared record noun N exists such that the
      prohibiting norm has a prohibition sentence about N AND the
      obliging norm has an obligation sentence about N. A bare
      "may not" elsewhere in the summary does not conflict.
    * Same modality with different numeric values: genuine only
      when a shared noun appears in a numeric-value context on both
      sides (the value attaches to the same noun).

    Anything else is compatible (cumulative duties).
    """
    a_text = a.get("text") or ""
    b_text = b.get("text") or ""
    if a.get("modality") != b.get("modality"):
        prohibiting = a if a.get("modality") == "prohibition" else b
        obliging = b if prohibiting is a else a
        for noun in shared_nouns:
            pro_sentence = _sentence_about(
                prohibiting.get("text") or "", _PROHIBITION_RE, noun)
            obl_sentence = _sentence_about(
                obliging.get("text") or "", _OBLIGATION_RE, noun)
            if pro_sentence and obl_sentence:
                return True, ("prohibition and obligation sentences "
                              "about the same record noun %r"
                              % noun), {
                    "noun": noun,
                    "prohibition_sentence": pro_sentence[:300],
                    "obligation_sentence": obl_sentence[:300]}
        return False, ("modalities differ (%s vs %s) but no sentence "
                       "prohibits the act the other norm obliges "
                       "about a shared record noun"
                       % (a.get("modality"), b.get("modality"))), {}
    a_vals = set(a.get("values") or [])
    b_vals = set(b.get("values") or [])
    if a_vals and b_vals and a_vals != b_vals:
        for noun in shared_nouns:
            low_noun = noun.lower()
            a_ctx = any(low_noun in (c or "").lower()
                        for c in (a.get("value_contexts") or []))
            b_ctx = any(low_noun in (c or "").lower()
                        for c in (b.get("value_contexts") or []))
            if a_ctx and b_ctx:
                return True, ("same modality (%s) with different "
                              "duty values (%s vs %s days) attached "
                              "to the same record noun %r"
                              % (a.get("modality"), sorted(a_vals),
                                 sorted(b_vals), noun)), {
                    "noun": noun}
        return False, ("same modality with different numeric values "
                       "(%s vs %s days) but the values do not attach "
                       "to a shared record noun"
                       % (sorted(a_vals), sorted(b_vals))), {}
    return False, "modalities and values are compatible", {}


def resolve_pair(a, b, reference_date=None):
    """Resolve one apparent contradiction between norms ``a`` and ``b``.

    Returns ``{"pair_id", "outcome", "rule", "reason", "prevailing",
    "chain"}``. The ``chain`` lists every rule considered in order
    with whether it fired, so a reader can see why the outcome is
    what it is. ``prevailing`` names the norm that governs when a
    priority rule fires, else None. Never raises on missing fields:
    a missing field makes the rule that needs it "not applicable"
    and the resolution falls through to UNRESOLVED with the reason
    stated.
    """
    ref = parse_date(reference_date) or REFERENCE_DATE
    pair_id = "%s <> %s" % (a.get("req_id", "?"), b.get("req_id", "?"))
    chain = []

    def _step(rule, fired, reason):
        chain.append({"rule": rule, "fired": fired, "reason": reason})
        return fired

    # Rule 1: explicit supersession (lex posterior, explicit).
    if a.get("superseded_by") == b.get("req_id") or \
            b.get("supersedes") == a.get("req_id"):
        if _is_effective(b, ref):
            _step("supersession", True,
                  "%s supersedes %s and is in effect at %s"
                  % (b.get("req_id"), a.get("req_id"), ref.isoformat()))
            return {"pair_id": pair_id,
                    "outcome": "RESOLVED_BY_SUPERSESSION",
                    "rule": "lex posterior (explicit supersession)",
                    "reason": chain[-1]["reason"],
                    "prevailing": b.get("req_id"), "chain": chain}
        _step("supersession", False,
              "%s names %s as its successor but the successor is "
              "not in effect at %s"
              % (a.get("req_id"), b.get("req_id"), ref.isoformat()))
    elif b.get("superseded_by") == a.get("req_id") or \
            a.get("supersedes") == b.get("req_id"):
        if _is_effective(a, ref):
            _step("supersession", True,
                  "%s supersedes %s and is in effect at %s"
                  % (a.get("req_id"), b.get("req_id"), ref.isoformat()))
            return {"pair_id": pair_id,
                    "outcome": "RESOLVED_BY_SUPERSESSION",
                    "rule": "lex posterior (explicit supersession)",
                    "reason": chain[-1]["reason"],
                    "prevailing": a.get("req_id"), "chain": chain}
        _step("supersession", False,
              "%s names %s as its successor but the successor is "
              "not in effect at %s"
              % (b.get("req_id"), a.get("req_id"), ref.isoformat()))
    else:
        _step("supersession", False,
              "neither norm names the other as its successor")

    # Rule 2: different conduct — the detector matched vocabulary.
    same, conduct_reason, shared_nouns = _same_conduct(a, b)
    if not same:
        _step("conduct", True, conduct_reason)
        return {"pair_id": pair_id,
                "outcome": "NOT_A_CONFLICT_DIFFERENT_CONDUCT",
                "rule": "same-conduct test (algorithm 6 approximation)",
                "reason": ("No shared conduct: %s. The pair was "
                           "flagged on shared vocabulary, not on the "
                           "same duty." % conduct_reason),
                "prevailing": None, "chain": chain}
    _step("conduct", False, "same conduct: %s" % conduct_reason)

    # Rule 3: different actors.
    same_actor = _same_actor(a, b)
    if same_actor is False:
        _step("actor", True,
              "actor sets are disjoint (%s vs %s)"
              % (sorted(a.get("actors") or []),
                 sorted(b.get("actors") or [])))
        return {"pair_id": pair_id,
                "outcome": "NOT_A_CONFLICT_DIFFERENT_ACTOR",
                "rule": "same-actor test",
                "reason": ("The two duties fall on different actors; "
                           "both can stand."),
                "prevailing": None, "chain": chain}
    _step("actor", False,
          "same or unknown actor (%s)"
          % ("shared actor" if same_actor else "actor unknown on a side"))

    # Rule 4: litigation stay defers resolution.
    if _is_stayed(a) or _is_stayed(b):
        stayed = a.get("req_id") if _is_stayed(a) else b.get("req_id")
        _step("stay", True, "%s is stayed" % stayed)
        return {"pair_id": pair_id,
                "outcome": "SUSPENDED_LITIGATION",
                "rule": "litigation stay defers resolution",
                "reason": ("%s is stayed: neither norm prevails "
                           "while the stay is in force; re-resolve "
                           "when the stay lifts." % stayed),
                "prevailing": None, "chain": chain}
    _step("stay", False, "neither norm is stayed")

    # Rule 5: not yet effective — no live conflict.
    if _is_not_yet_effective(a, ref) or _is_not_yet_effective(b, ref):
        future = a.get("req_id") if _is_not_yet_effective(a, ref) \
            else b.get("req_id")
        _step("temporal", True,
              "%s is not yet effective at %s" % (future, ref.isoformat()))
        return {"pair_id": pair_id,
                "outcome": "SCHEDULED_NOT_CONFLICTING",
                "rule": "temporal: no live conflict before the "
                        "effective date",
                "reason": ("%s is not yet effective at %s; there is "
                           "no live conflict to resolve. Re-check at "
                           "its effective date."
                           % (future, ref.isoformat())),
                "prevailing": None, "chain": chain}
    _step("temporal", False, "both norms are in effect")

    # Rules 6-8: same jurisdiction only.
    same_jurisdiction = (a.get("jurisdiction") == b.get("jurisdiction")
                         and a.get("jurisdiction") != "unknown")
    if same_jurisdiction:
        rank_a = AUTHORITY_RANK.get(a.get("authority"), 99)
        rank_b = AUTHORITY_RANK.get(b.get("authority"), 99)
        if rank_a != rank_b:
            prevailing = a if rank_a < rank_b else b
            _step("authority", True,
                  "%s outranks %s (%s vs %s)"
                  % (prevailing.get("req_id"),
                     (b if prevailing is a else a).get("req_id"),
                     a.get("authority"), b.get("authority")))
            return {"pair_id": pair_id,
                    "outcome": "RESOLVED_BY_AUTHORITY",
                    "rule": "lex superior",
                    "reason": chain[-1]["reason"],
                    "prevailing": prevailing.get("req_id"),
                    "chain": chain}
        _step("authority", False,
              "same authority rank (%s)" % a.get("authority"))
        a_contains_b = b.get("req_id") in (a.get("scope_contains") or [])
        b_contains_a = a.get("req_id") in (b.get("scope_contains") or [])
        if a_contains_b or b_contains_a:
            prevailing = b if a_contains_b else a
            _step("scope", True,
                  "%s's scope is strictly narrower" % prevailing.get(
                      "req_id"))
            return {"pair_id": pair_id,
                    "outcome": "RESOLVED_BY_SCOPE",
                    "rule": "lex specialis",
                    "reason": chain[-1]["reason"],
                    "prevailing": prevailing.get("req_id"),
                    "chain": chain}
        _step("scope", False,
              "no scope nesting is stated for either norm")
        date_a = parse_date(a.get("effective_from"))
        date_b = parse_date(b.get("effective_from"))
        if date_a is not None and date_b is not None \
                and date_a != date_b:
            prevailing = a if date_a > date_b else b
            _step("recency", True,
                  "%s is later (%s vs %s)"
                  % (prevailing.get("req_id"),
                     date_a.isoformat() if date_a else None,
                     date_b.isoformat() if date_b else None))
            return {"pair_id": pair_id,
                    "outcome": "RESOLVED_BY_RECENCY",
                    "rule": "lex posterior (implicit)",
                    "reason": chain[-1]["reason"],
                    "prevailing": prevailing.get("req_id"),
                    "chain": chain}
        _step("recency", False,
              "same effective date or an undated norm")
        _step("genuine", False,
              "same jurisdiction with no applicable priority rule")
        return {"pair_id": pair_id,
                "outcome": "UNRESOLVED",
                "rule": "refusal: no priority rule applies",
                "reason": ("Same jurisdiction, same authority, no "
                           "scope nesting, no date difference. The "
                           "engine refuses to declare an outcome: a "
                           "same-jurisdiction conflict with no "
                           "applicable priority rule is for a court "
                           "or a human lawyer."),
                "prevailing": None, "chain": chain}

    # Different jurisdictions: the genuine-conflict test, then
    # parallel duties.
    _step("authority", False,
          "different jurisdictions (%s vs %s): lex superior does "
          "not apply across legal systems"
          % (a.get("jurisdiction"), b.get("jurisdiction")))
    _step("scope", False,
          "different jurisdictions: lex specialis does not apply "
          "across legal systems")
    _step("recency", False,
          "different jurisdictions: lex posterior does not apply "
          "across legal systems")
    incompatible, mod_reason, mod_evidence = _modalities_incompatible(
        a, b, shared_nouns)
    if incompatible:
        _step("genuine", True, mod_reason)
        outcome = {"pair_id": pair_id,
                   "outcome": "GENUINE_CONFLICT",
                   "rule": "strict genuine-conflict test",
                   "reason": ("Same conduct, same actor, both norms in "
                              "effect, different jurisdictions, and %s. "
                              "CANDIDATE for human legal confirmation — "
                              "this engine does not declare two laws "
                              "legally incompatible." % mod_reason),
                   "prevailing": None, "chain": chain}
        if mod_evidence:
            outcome["evidence"] = mod_evidence
        return outcome
    _step("genuine", False, mod_reason)
    return {"pair_id": pair_id,
            "outcome": "NOT_A_CONFLICT_PARALLEL_DUTIES",
            "rule": "parallel duties from different jurisdictions",
            "reason": ("Same conduct and actor, both norms in "
                       "effect, different jurisdictions, compatible "
                       "modalities (%s). Cumulative duties: both "
                       "apply." % mod_reason),
            "prevailing": None, "chain": chain}


def resolve_detector_finding(finding, rows=None, reference_date=None):
    """Dispose one Phase 1 / Algorithm A finding.

    Returns ``{"row_id", "kind", "disposition", "reason"}``.
    Row-level prose/verdict kinds are not conflicts between legal
    norms: ``none_strength_substantive_evidence`` is
    NOT_A_CONTRADICTION (the package convention lets None rows name
    what *would* evidence the control), the rest are
    REVIEW_ITEM_NOT_NORM_CONFLICT (routed to human review).
    ``duplicate_row_conflicting_strength`` is DATA_CONFLICT (two
    verdicts for one row — a data fix). Cross-row kinds
    (``control_incompatible_requirements``,
    ``equivalent_classification_conflict``) route into
    ``resolve_pair`` when ``rows`` (mapping rows) are supplied and
    both requirements can be found; without rows they return
    NEEDS_ROWS.
    """
    kind = finding.get("kind", "")
    row_id = finding.get("row_id", "")
    disposition = FINDING_DISPOSITIONS.get(
        kind, "REVIEW_ITEM_NOT_NORM_CONFLICT")
    if disposition == "NOT_A_CONTRADICTION":
        return {"row_id": row_id, "kind": kind,
                "disposition": disposition,
                "reason": ("None rows may name what *would* evidence "
                           "the control; unqualified artifact-naming "
                           "is a prose review item, not a conflict "
                           "between legal norms.")}
    if disposition == "DATA_CONFLICT":
        return {"row_id": row_id, "kind": kind,
                "disposition": disposition,
                "reason": ("The same requirement x control pair "
                           "carries two different verdicts. That is "
                           "a data conflict to fix, not a legal "
                           "conflict to resolve.")}
    if disposition == "CANDIDATE_NORM_PAIR":
        if not rows:
            return {"row_id": row_id, "kind": kind,
                    "disposition": "NEEDS_ROWS",
                    "reason": ("Cross-row finding: the two norms "
                               "must be resolved as a pair, which "
                               "needs the mapping rows.")}
        req_a = finding.get("req_id", "")
        req_b = finding.get("related_req_id", "")
        by_req = {}
        for row in rows:
            by_req.setdefault(row.get("Req_ID"), row)
        if req_a not in by_req or req_b not in by_req:
            return {"row_id": row_id, "kind": kind,
                    "disposition": "NEEDS_ROWS",
                    "reason": ("Cross-row finding, but one of the "
                               "requirements (%s / %s) has no row in "
                               "the supplied data." % (req_a, req_b))}
        result = resolve_pair(norm_from_requirement(by_req[req_a]),
                              norm_from_requirement(by_req[req_b]),
                              reference_date)
        result["row_id"] = row_id
        result["kind"] = kind
        result["disposition"] = result["outcome"]
        return result
    return {"row_id": row_id, "kind": kind,
            "disposition": disposition,
            "reason": ("Internal prose/verdict inconsistency in one "
                       "row, not a conflict between legal norms. "
                       "Routed to human review; the norm resolver "
                       "does not judge it.")}


def resolve_pairs(pairs, reference_date=None):
    """Resolve a list of (norm_a, norm_b) pairs; returns the report.

    ``pairs`` is a list of ``{"a": norm, "b": norm}`` dicts. The
    report carries per-pair dispositions and counts by outcome.
    """
    ref = parse_date(reference_date) or REFERENCE_DATE
    resolved = [resolve_pair(pair["a"], pair["b"], ref)
                for pair in pairs or []]
    resolved.sort(key=lambda r: r["pair_id"])
    counts = {}
    for item in resolved:
        counts[item["outcome"]] = counts.get(item["outcome"], 0) + 1
    return {"pairs_resolved": len(resolved),
            "counts_by_outcome": counts,
            "resolutions": resolved}


# ------------------------------------------------------- package pairs
# The two supersession pairs the package's own documents record
# (provenance in each norm's ``source_ref``). Built here rather than
# imported from engine 7A so the modules stay independent.
PACKAGE_SUPERSESSION_PAIRS = [
    {
        "a": {"req_id": "SB-24-205 (Colorado, repealed)",
              "framework": "CO", "jurisdiction": "Colorado",
              "authority": "binding_law", "effective_from": None,
              "effective_to": "2026-05-14", "status": "repealed",
              "scope": "developers and deployers of high-risk AI "
                       "systems in Colorado",
              "scope_contains": [], "supersedes": None,
              "superseded_by": "SB-26-189 (Colorado)",
              "conduct": ["ai_governance"], "record_nouns": [],
              "actors": ["developer", "deployer"],
              "modality": "obligation", "values": [],
              "source_ref": "colorado/README.md"},
        "b": {"req_id": "SB-26-189 (Colorado)",
              "framework": "CO", "jurisdiction": "Colorado",
              "authority": "binding_law", "effective_from": "2026-05-14",
              "effective_to": None, "status": "in_effect",
              "scope": "developers and deployers of high-risk AI "
                       "systems in Colorado",
              "scope_contains": [], "supersedes": "SB-24-205 (Colorado, "
                                                 "repealed)",
              "superseded_by": None,
              "conduct": ["ai_governance"], "record_nouns": [],
              "actors": ["developer", "deployer"],
              "modality": "obligation", "values": [],
              "source_ref": "colorado/README.md"},
    },
    {
        "a": {"req_id": "EU-AIA-ART10@v2024-pre-omnibus",
              "framework": "EU", "jurisdiction": "European Union",
              "authority": "binding_law", "effective_from": "2024-08-01",
              "effective_to": "2026-07-27", "status": "superseded",
              "scope": "providers of high-risk AI systems",
              "scope_contains": [], "supersedes": None,
              "superseded_by": "EU-AIA-ART10@current",
              "conduct": ["data_governance"], "record_nouns": [],
              "actors": ["provider"], "modality": "obligation",
              "values": [],
              "source_ref": "eu-ai-act/docs/triage.md"},
        "b": {"req_id": "EU-AIA-ART10@current",
              "framework": "EU", "jurisdiction": "European Union",
              "authority": "binding_law", "effective_from": "2026-07-27",
              "effective_to": None, "status": "in_effect",
              "scope": "providers of high-risk AI systems",
              "scope_contains": [], "supersedes": "EU-AIA-ART10@v2024-"
                                                 "pre-omnibus",
              "superseded_by": None,
              "conduct": ["data_governance"], "record_nouns": [],
              "actors": ["provider"], "modality": "obligation",
              "values": [],
              "source_ref": "eu-ai-act/docs/triage.md"},
    },
]


def _load_requirement_rows(pkg_root):
    from . import common
    return common.load_requirement_rows(pkg_root)


def _load_mapping_rows(pkg_root):
    from . import common
    return common.load_mapping_rows(pkg_root)


def run(requirements=None, mappings=None, pkg_root=None,
        reference_date=None, **kwargs):
    """Run Contradiction Resolution over the real data.

    Injected ``requirements`` / ``mappings`` override the package
    data (benchmarks / tests). When omitted, the four requirements
    CSVs and four mappings CSVs are read. Every algorithm 6
    class-1/2/3 pair is resolved (uncapped — ``classify_pair`` is
    called directly, not through the capped ``run()`` report), every
    Phase 1 finding is disposed, and the two package supersession
    pairs are resolved. Returns counts by outcome and the
    naive-baseline comparison.
    """
    ref = parse_date(reference_date) or REFERENCE_DATE
    root = Path(pkg_root) if pkg_root is not None else PKG_ROOT
    if requirements is None:
        requirements = _load_requirement_rows(root)
    else:
        requirements = list(requirements)
    if mappings is None:
        mappings = _load_mapping_rows(root)
    else:
        mappings = list(mappings)

    from . import collision_detection
    from . import contradiction

    # Algorithm 6 pair classification, uncapped.
    feats = {}
    for req in requirements:
        rid = req.get("Req_ID")
        if rid:
            feats[rid] = (req, collision_detection.extract_duty_features(
                req))
    ids = sorted(feats)
    alg6_pairs = []
    alg6_counts = {"confirmed_textual_conflict": 0,
                   "potential_operational_conflict": 0,
                   "apparent_conflict_requiring_legal_interpretation": 0,
                   "no_identified_conflict": 0}
    for i, a_id in enumerate(ids):
        a_req, a_feat = feats[a_id]
        for b_id in ids[i + 1:]:
            b_req, b_feat = feats[b_id]
            if (a_req.get("Framework") or "") == \
                    (b_req.get("Framework") or ""):
                continue
            result = collision_detection.classify_pair(
                a_id, a_feat, b_id, b_feat)
            if result is None:
                continue
            cls, duty, detail = result
            alg6_counts[cls] = alg6_counts.get(cls, 0) + 1
            if cls == "no_identified_conflict":
                continue
            alg6_pairs.append({
                "a": norm_from_requirement(a_req, a_feat),
                "b": norm_from_requirement(b_req, b_feat),
                "detector_class": cls, "duty_type": duty,
            })
    pair_report = resolve_pairs(alg6_pairs, ref)

    # Phase 1 findings, disposed.
    findings = contradiction.detect_contradictions(mappings)
    disposed = [resolve_detector_finding(f, rows=mappings, reference_date=ref)
                for f in findings]
    finding_counts = {}
    for item in disposed:
        finding_counts[item["disposition"]] = finding_counts.get(
            item["disposition"], 0) + 1

    # Package supersession pairs.
    supersession = resolve_pairs(PACKAGE_SUPERSESSION_PAIRS, ref)

    naive_genuine = len(alg6_pairs)
    resolved_genuine = pair_report["counts_by_outcome"].get(
        "GENUINE_CONFLICT", 0)
    return {
        "algorithm": ALGORITHM["name"],
        "classification": ALGORITHM["classification"],
        "reference_date": ref.isoformat(),
        "algorithm_6_counts": alg6_counts,
        "algorithm_6_pairs_resolved": pair_report["pairs_resolved"],
        "counts_by_outcome": pair_report["counts_by_outcome"],
        "resolutions": pair_report["resolutions"],
        "phase1_findings": len(findings),
        "phase1_dispositions": finding_counts,
        "phase1_disposed": disposed,
        "package_supersession_pairs": supersession,
        "baseline_comparison": {
            "naive_genuine_conflicts": naive_genuine,
            "resolver_genuine_conflicts": resolved_genuine,
            "note": ("The naive baseline treats every algorithm 6 "
                     "class-1/2/3 pair as a genuine conflict (%d). "
                     "The resolver finds %d genuine conflict(s) under "
                     "the strict test; the rest are disposed as "
                     "different conduct, different actor, scheduled, "
                     "parallel duties, or unresolved."
                     % (naive_genuine, resolved_genuine)),
        },
        "note": ("GENUINE_CONFLICT is a candidate for human legal "
                 "confirmation, never a declaration that two laws "
                 "are legally incompatible. UNRESOLVED means the "
                 "engine refused to decide."),
    }


if __name__ == "__main__":
    import sys
    result = run(pkg_root=Path(sys.argv[1]) if len(sys.argv) > 1 else None)
    print(json.dumps(result, indent=2))
