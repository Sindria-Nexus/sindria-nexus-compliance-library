"""Algorithm C — Cross-Jurisdictional Divergence Engine (Pass 7).

Problem
-------
Do two frameworks actually impose the same duty, or do they merely
sound alike — or sound different while imposing the same duty?
Algorithm 2 answers this at the framework level with aggregate
numbers: scope Jaccard over ISO-item sets and TF-IDF cosine over
requirement texts. Those aggregates cannot classify a single pair
of requirements, and cosine alone cannot tell textual similarity
apart from substantive regulatory alignment: two provisions can
share 90% of their vocabulary while imposing opposite duties
(different actor, threshold, timing, or a prohibition where the
other mandates), and two provisions can impose the same duty in
entirely different words. This engine classifies each
cross-framework requirement pair on the STRUCTURE of the
obligation — mapping structure, obligation modality, responsible
parties, effective dates, evidence expectations — with textual
similarity as ONE input among several, never the verdict.

Mathematical / computational foundation
----------------------------------------
For each cross-framework requirement pair (a, b):

* ``control_jaccard`` — Jaccard similarity J = |C(a) ∩ C(b)| /
  |C(a) ∪ C(b)| over the Partial control sets C (Jaccard 1901),
  plus the subset relation (one set ⊆ the other) and the
  symmetric difference (which controls are extra, and on which
  side). This is the mapping-structure signal: shared management-
  system items.
* ``tfidf_cosine`` — TF-IDF cosine over Plain_Summary + Theme
  (``algorithms/common.py`` tfidf_vectors / cosine), the same
  linguistic signal algorithm 2 uses. Used ONLY as a
  same-subject / different-subject input, never as an alignment
  verdict.
* ``modality`` — the deontic force of each requirement's text,
  extracted by literal patterns: ``prohibition`` ("must not",
  "shall not", "prohibits", "may not", "forbidden"), ``mandate``
  ("must", "shall", "requires", "required to"), ``recommendation``
  ("should", "recommends"), ``permission`` ("may", "permitted"),
  ``unspecified`` (none found). Prohibition is checked before
  mandate, because "must not" contains "must".
* ``actor_jaccard`` — Jaccard over the token sets of Applies_To
  text: a lexical proxy for "same responsible parties", labelled
  as such.
* ``date_delta_days`` — |Effective_Date(a) − Effective_Date(b)|
  in days, when both dates parse; None otherwise.
* ``evidence`` — per-requirement Source_Type and median
  Evidence_Examples volume, compared as a difference in kind
  (direct-read vs secondary) rather than a score.

Classification rules, in order (first match wins; the order is
part of the method and is stated in every output):

1. ``insufficient_signal`` — both control sets empty AND cosine
   < 0.05: there is nothing to compare. (Checked first so an
   empty pair cannot be misread as "different objectives".)
2. ``incompatible`` — cosine >= 0.40 (same subject) AND the
   modalities oppose (one prohibition, the other mandate /
   recommendation / permission) AND at least one shared content
   term. Same subject, opposite duties: the pair cannot both be
   satisfied by the same conduct as written.
3. ``aligned`` — control_jaccard >= 0.60 AND modalities equal
   AND actor_jaccard >= 0.50 AND date_delta <= 365 days (or
   either date missing). Shared structure, same force, same
   parties, near dates.
4. ``additional_obligation`` — one control set is a strict
   superset of the other with >= 2 extra controls AND cosine >=
   0.30. The superset side imposes additional obligations beyond
   the shared core; the direction is stated.
5. ``material_difference`` — (cosine >= 0.40 OR same Theme) AND
   (modalities differ OR actor_jaccard < 0.30 OR date_delta >
   365 days). Same subject, different force / parties / timing.
6. ``partial_overlap`` — control_jaccard >= 0.15, or (cosine >=
   0.30 AND control_jaccard > 0). Some shared structure, not
   enough for alignment.
7. ``different_objectives`` — control_jaccard == 0 AND cosine <
   0.20 AND different Themes. Nothing shared in structure,
   wording or theme.
8. Otherwise ``insufficient_signal`` — the pair does not meet
   any rule cleanly and needs a human read.

Thresholds (stated, not tuned to the data): COS_SAME_SUBJECT
0.40, CONTROL_ALIGNED 0.60, ACTOR_ALIGNED 0.50, DATE_CLOSE_DAYS
365, CONTROL_PARTIAL_MIN 0.15, COS_DIFFERENT 0.20, COS_SUPERSET
0.30. They are judgement calls about what "same subject" and
"shared structure" mean on this corpus; they are not validated
against ground-truth equivalence judgements, because none exist
for this dataset.

Every classified pair carries a traceable explanation: the two
requirement ids, the fields compared, the values that fired the
rule, and the rule's name. No pair is classified without its
explanation.

What existing approaches fail to accomplish
--------------------------------------------
Algorithm 2 ranks cross-framework pairs by cosine and reports
aggregate Jaccard per framework pair; it never classifies a
pair, never reads modality, actor or date structure per pair,
and explicitly does not assess substantive conflicts. Legal
transposition-detection literature (surveyed in the Pass 6
research notes, direction B) shows TF-IDF cosine is the
best-performing UNSUPERVISED retrieval method for finding
candidate transpositions — retrieval, not judgement. A cosine
rank cannot distinguish "same words, opposite duty" from "same
duty", and an aggregate Jaccard cannot say which pairs diverge.
This engine is the pair-level, structure-first classifier that
layer was missing.

Novel contribution and literature comparison
---------------------------------------------
Classification: (c) adaptation of established methods. Jaccard
(1901) and TF-IDF cosine are established baselines; deontic
modality extraction by modal-verb patterns is standard in legal
NLP (obligation / prohibition / permission classification of
normative sentences); rule-based classification over structured
features is an established technique. What is original here is
the composition — the ordered rule set combining mapping
structure, modality, actor, date and text for regulatory
requirement pairs, and the traceable per-pair explanation. That
composition is original implementation work on this crosswalk,
not a novel algorithm, and it is not claimed as one. The
equivalence judgement itself remains human-only: this engine
ranks and classifies CANDIDATES for human review, exactly as
algorithm 2 does; it never emits an equivalence verdict.

Inputs
------
Requirement rows + mapping rows (or a package root). Outputs:
one classified pair per cross-framework requirement pair, each
with features, classification, and a traceable explanation;
per-framework-pair rollups of class counts.

Assumptions and limits
-----------------------
* Modality extraction is lexical: "must" in a quoted exception
  or a definition reads as a mandate; negation scope beyond the
  "must not / shall not" patterns is not modelled. A human must
  read any pair classified ``incompatible`` before acting on it.
* Control-set Jaccard measures shared management-system items,
  not shared duties (algorithm 2's documented false-negative:
  two frameworks can share controls while covering different
  duties). The modality / actor / date features exist precisely
  to catch that case; they are proxies, not proofs.
* Effective_Date means different things per framework (CA: duty
  bites; EU: earliest application; CO: statute effective; NIST:
  publication date). Date deltas compare dates, not duties.
* Applies_To token overlap is a lexical proxy for "same
  responsible parties", not a legal finding about who is
  regulated.
* No ground-truth equivalence judgements exist for this
  dataset, so no threshold is validated and none is set as a
  pass/fail cut: pairs are classified by stated rules, and the
  benchmark validates the RULES on synthetic data with known
  answers, not the thresholds against the law.
* TF-IDF cosine is corpus-dependent: adding requirements
  changes every pair's cosine. Classifications are therefore
  reproducible only for a fixed input set (stated in the
  output via the input counts).
* Deterministic, standard library only, no network.

Complexity: TF-IDF over D requirement texts O(D * L); pairwise
feature computation over P cross-framework pairs O(P * (V + C))
with V vocabulary and C control-set size — trivial at this
scale (101 requirements, ~4,000 pairs).
"""

import re

from . import common

ALGORITHM_ID = "C"
ALGORITHM_SLUG = "cross-jurisdictional-divergence"
ALGORITHM_NAME = "Cross-Jurisdictional Divergence Engine"
CLASSIFICATION = ("(c) adaptation of established methods — Jaccard "
                  "(1901) over Partial control sets, TF-IDF cosine "
                  "retrieval, and lexical deontic-modality extraction, "
                  "composed into an ordered rule classifier over "
                  "requirement pairs; NOT a novel algorithm")

# Stated thresholds (see module docstring; judgement calls, not
# validated against ground-truth equivalence judgements).
COS_SAME_SUBJECT = 0.40
CONTROL_ALIGNED = 0.60
ACTOR_ALIGNED = 0.50
DATE_CLOSE_DAYS = 365
CONTROL_PARTIAL_MIN = 0.15
COS_DIFFERENT = 0.20
COS_SUPERSET = 0.30
COS_NO_SIGNAL = 0.05
SUPERSET_EXTRA_MIN = 2

CLASSES = ("aligned", "partial_overlap", "material_difference",
           "additional_obligation", "incompatible",
           "different_objectives", "insufficient_signal")

# Deontic modality patterns. Prohibition is checked BEFORE mandate:
# "must not" contains "must".
_PROHIBITION_RE = re.compile(
    r"\b(must not|shall not|may not|must never|shall never|"
    r"prohibit(s|ed|ing)?|forbidden|banned|must not be)\b", re.I)
_MANDATE_RE = re.compile(
    r"\b(must|shall|requires?|required to|obligat\w+|"
    r"has a duty to|duty to)\b", re.I)
_RECOMMEND_RE = re.compile(r"\b(should|recommend\w+|encouraged)\b", re.I)
_PERMISSION_RE = re.compile(r"\b(may|permitted|allowed)\b", re.I)

FRAMEWORK_LABELS = {"CA": "California", "EU": "EU AI Act",
                    "NIST": "NIST AI RMF", "CO": "Colorado"}


def modality(text):
    """Deontic modality of a requirement text, by literal patterns.

    Returns one of "prohibition", "mandate", "recommendation",
    "permission", "unspecified". Lexical only: no negation-scope
    modelling beyond the prohibition patterns.
    """
    text = text or ""
    if _PROHIBITION_RE.search(text):
        return "prohibition"
    if _MANDATE_RE.search(text):
        return "mandate"
    if _RECOMMEND_RE.search(text):
        return "recommendation"
    if _PERMISSION_RE.search(text):
        return "permission"
    return "unspecified"


def _jaccard(x, y):
    union = x | y
    return (len(x & y) / len(union)) if union else 0.0


def _requirement_text(row):
    return "%s %s" % (row.get("Plain_Summary", ""),
                      row.get("Theme", ""))


def _control_sets(map_rows):
    """{Req_ID: set of Partial Control_IDs} from mapping rows."""
    out = {}
    for row in map_rows or []:
        if (row.get("Match_Strength") or "").strip() != "Partial":
            continue
        out.setdefault(row.get("Req_ID", ""), set()).add(
            row.get("Control_ID", ""))
    return out


def _evidence_profile(req_id, map_rows):
    """(Source_Type values, median Evidence_Examples chars) for a req."""
    types = []
    chars = []
    for row in map_rows or []:
        if row.get("Req_ID", "") != req_id:
            continue
        types.append((row.get("Source_Type") or "").strip())
        chars.append(len(row.get("Evidence_Examples") or ""))
    chars.sort()
    median = chars[len(chars) // 2] if chars else 0
    return sorted(set(types)), median


def analyse_pair(row_a, row_b, controls_a, controls_b, cosine,
                 shared_terms):
    """Classify one cross-framework requirement pair.

    ``controls_a`` / ``controls_b`` are the Partial control sets;
    ``cosine`` is the TF-IDF cosine of the two requirement texts;
    ``shared_terms`` are the top shared TF-IDF terms (for the
    explanation). Returns a dict with features, classification,
    the rule that fired, and a traceable explanation naming the
    rows, fields and values.
    """
    req_a = row_a.get("Req_ID", "")
    req_b = row_b.get("Req_ID", "")
    text_a = _requirement_text(row_a)
    text_b = _requirement_text(row_b)

    mod_a = modality(text_a)
    mod_b = modality(text_b)
    actors_a = common.token_set(row_a.get("Applies_To", ""))
    actors_b = common.token_set(row_b.get("Applies_To", ""))
    actor_j = _jaccard(actors_a, actors_b)
    control_j = _jaccard(set(controls_a), set(controls_b))
    subset = (set(controls_a) <= set(controls_b)
              or set(controls_b) <= set(controls_a))
    extra_a = sorted(set(controls_a) - set(controls_b))
    extra_b = sorted(set(controls_b) - set(controls_a))
    superset_side = None
    if set(controls_a) > set(controls_b):
        superset_side = req_a
    elif set(controls_b) > set(controls_a):
        superset_side = req_b
    date_a = common.parse_date(row_a.get("Effective_Date", ""))
    date_b = common.parse_date(row_b.get("Effective_Date", ""))
    date_delta = (abs((date_b - date_a).days) if date_a and date_b
                  else None)
    same_theme = (row_a.get("Theme", "").strip()
                  and row_a.get("Theme", "").strip()
                  == row_b.get("Theme", "").strip())
    modalities_oppose = (
        (mod_a == "prohibition" and mod_b in ("mandate", "recommendation",
                                              "permission"))
        or (mod_b == "prohibition" and mod_a in ("mandate",
                                                 "recommendation",
                                                 "permission")))

    features = {
        "control_jaccard": round(control_j, 4),
        "controls_a": sorted(controls_a),
        "controls_b": sorted(controls_b),
        "controls_only_a": extra_a,
        "controls_only_b": extra_b,
        "one_control_set_subset": subset,
        "tfidf_cosine": round(cosine, 4),
        "shared_terms": list(shared_terms),
        "modality_a": mod_a,
        "modality_b": mod_b,
        "modalities_oppose": modalities_oppose,
        "actor_jaccard": round(actor_j, 4),
        "date_delta_days": date_delta,
        "same_theme": bool(same_theme),
        "theme_a": row_a.get("Theme", ""),
        "theme_b": row_b.get("Theme", ""),
    }

    # Ordered rules (first match wins; the order is part of the method).
    classification = None
    rule = None
    if not controls_a and not controls_b and cosine < COS_NO_SIGNAL:
        classification = "insufficient_signal"
        rule = ("no-signal: both Partial control sets are empty and "
                "TF-IDF cosine %.3f < %.2f — there is nothing to "
                "compare." % (cosine, COS_NO_SIGNAL))
    elif cosine >= COS_SAME_SUBJECT and modalities_oppose and shared_terms:
        classification = "incompatible"
        rule = ("same-subject opposite-duty: TF-IDF cosine %.3f >= "
                "%.2f with shared terms %s, but modalities oppose "
                "(%s vs %s) — the pair cannot both be satisfied by "
                "the same conduct as written."
                % (cosine, COS_SAME_SUBJECT, shared_terms, mod_a, mod_b))
    elif (control_j >= CONTROL_ALIGNED and mod_a == mod_b
          and actor_j >= ACTOR_ALIGNED
          and (date_delta is None or date_delta <= DATE_CLOSE_DAYS)):
        classification = "aligned"
        rule = ("shared structure: control Jaccard %.3f >= %.2f, "
                "same modality (%s), actor Jaccard %.3f >= %.2f, "
                "date delta %s within %d days."
                % (control_j, CONTROL_ALIGNED, mod_a, actor_j,
                   ACTOR_ALIGNED,
                   date_delta if date_delta is not None else "unknown",
                   DATE_CLOSE_DAYS))
    elif (superset_side is not None
          and max(len(extra_a), len(extra_b)) >= SUPERSET_EXTRA_MIN
          and cosine >= COS_SUPERSET):
        classification = "additional_obligation"
        extra = extra_b if superset_side == req_b else extra_a
        rule = ("superset: %s's Partial control set strictly "
                "contains the other's with %d extra control(s) %s, "
                "and TF-IDF cosine %.3f >= %.2f — the superset side "
                "imposes additional obligations beyond the shared "
                "core." % (superset_side, len(extra), extra, cosine,
                           COS_SUPERSET))
    elif (cosine >= COS_SAME_SUBJECT or same_theme) and (
            mod_a != mod_b or actor_j < 0.30
            or (date_delta is not None and date_delta > DATE_CLOSE_DAYS)):
        classification = "material_difference"
        reasons = []
        if mod_a != mod_b:
            reasons.append("modalities differ (%s vs %s)"
                           % (mod_a, mod_b))
        if actor_j < 0.30:
            reasons.append("actor Jaccard %.3f < 0.30" % actor_j)
        if date_delta is not None and date_delta > DATE_CLOSE_DAYS:
            reasons.append("date delta %d days > %d"
                           % (date_delta, DATE_CLOSE_DAYS))
        rule = ("same subject, different terms: TF-IDF cosine %.3f "
                "or same Theme, and %s."
                % (cosine, "; ".join(reasons)))
    elif control_j >= CONTROL_PARTIAL_MIN or (
            cosine >= COS_SUPERSET and control_j > 0):
        classification = "partial_overlap"
        rule = ("some shared structure: control Jaccard %.3f "
                "(shared %s) with TF-IDF cosine %.3f — overlap, "
                "not alignment." % (control_j,
                                    sorted(set(controls_a)
                                           & set(controls_b)),
                                    cosine))
    elif control_j == 0 and cosine < COS_DIFFERENT and not same_theme:
        classification = "different_objectives"
        rule = ("nothing shared: control Jaccard 0, TF-IDF cosine "
                "%.3f < %.2f, different Themes (%r vs %r) — the "
                "pair addresses different objectives."
                % (cosine, COS_DIFFERENT,
                   row_a.get("Theme", ""), row_b.get("Theme", "")))
    else:
        classification = "insufficient_signal"
        rule = ("no rule fires cleanly: control Jaccard %.3f, "
                "TF-IDF cosine %.3f, modalities %s vs %s — needs a "
                "human read." % (control_j, cosine, mod_a, mod_b))

    explanation = (
        "Pair %s (%s) x %s (%s). Fields compared: Partial control "
        "sets from the mapping rows (Jaccard %.3f; only-%s %s; "
        "only-%s %s); obligation modality from Plain_Summary "
        "(%s vs %s); responsible parties from Applies_To (token "
        "Jaccard %.3f); Effective_Date delta %s days; TF-IDF "
        "cosine %.3f over Plain_Summary + Theme (shared terms %s). "
        "Rule fired: %s"
        % (req_a, row_a.get("framework", "?"), req_b,
           row_b.get("framework", "?"), control_j,
           req_a, extra_a, req_b, extra_b, mod_a, mod_b, actor_j,
           date_delta if date_delta is not None else "unknown",
           cosine, shared_terms, rule))

    return {
        "requirement_a": req_a,
        "requirement_b": req_b,
        "frameworks": [row_a.get("framework", "?"),
                       row_b.get("framework", "?")],
        "classification": classification,
        "rule_fired": rule,
        "features": features,
        "explanation": explanation,
        "status": ("CANDIDATE FOR HUMAN REVIEW — this classification "
                   "is a structured comparison, not a legal "
                   "equivalence or divergence verdict. Similarity is "
                   "not alignment; dissimilarity is not difference."),
    }


def run(requirement_rows=None, mapping_rows=None, pkg_root=None,
        pair=None):
    """Run the Cross-Jurisdictional Divergence Engine.

    ``pair`` optionally restricts to one framework pair, e.g.
    ``"CA-EU"``. Returns one classified pair per cross-framework
    requirement pair, plus per-framework-pair class counts.
    """
    req_rows = (requirement_rows if requirement_rows is not None
                else common.load_requirement_rows(pkg_root))
    map_rows = (mapping_rows if mapping_rows is not None
                else common.load_mapping_rows(pkg_root))
    control_sets = _control_sets(map_rows)

    ordered = sorted(req_rows, key=lambda r: r["Req_ID"])
    req_ids = [r["Req_ID"] for r in ordered]
    vectors = common.tfidf_vectors([_requirement_text(r)
                                    for r in ordered])
    vec_by_id = dict(zip(req_ids, vectors))

    frameworks = sorted({r.get("framework", "?") for r in req_rows})
    pairs_out = []
    for i, fw_a in enumerate(frameworks):
        for fw_b in frameworks[i + 1:]:
            if pair and pair != "%s-%s" % (fw_a, fw_b):
                continue
            rows_a = [r for r in ordered
                      if r.get("framework") == fw_a]
            rows_b = [r for r in ordered
                      if r.get("framework") == fw_b]
            for row_a in rows_a:
                for row_b in rows_b:
                    cosine = common.cosine(vec_by_id[row_a["Req_ID"]],
                                           vec_by_id[row_b["Req_ID"]])
                    shared = common.shared_terms(
                        vec_by_id[row_a["Req_ID"]],
                        vec_by_id[row_b["Req_ID"]])
                    pairs_out.append(analyse_pair(
                        row_a, row_b,
                        control_sets.get(row_a["Req_ID"], set()),
                        control_sets.get(row_b["Req_ID"], set()),
                        cosine, shared))
    if pair and not pairs_out:
        raise ValueError(
            "unknown framework pair: %r (expected e.g. 'CA-EU')" % pair)

    rollup = {}
    for fw_a in frameworks:
        for fw_b in frameworks:
            if fw_a >= fw_b:
                continue
            key = "%s-%s" % (fw_a, fw_b)
            subset = [p for p in pairs_out
                      if p["frameworks"] == [fw_a, fw_b]]
            if not subset:
                continue
            counts = {c: sum(1 for p in subset
                             if p["classification"] == c)
                      for c in CLASSES}
            rollup[key] = {"pairs_compared": len(subset),
                           "counts_by_class": counts}
    return {
        "algorithm": ALGORITHM_SLUG,
        "name": ALGORITHM_NAME,
        "classification": CLASSIFICATION,
        "requirements_compared": len(ordered),
        "pairs_compared": len(pairs_out),
        "thresholds": {
            "cos_same_subject": COS_SAME_SUBJECT,
            "control_aligned": CONTROL_ALIGNED,
            "actor_aligned": ACTOR_ALIGNED,
            "date_close_days": DATE_CLOSE_DAYS,
            "control_partial_min": CONTROL_PARTIAL_MIN,
            "cos_different": COS_DIFFERENT,
            "cos_superset": COS_SUPERSET,
        },
        "rollup_by_framework_pair": rollup,
        "pairs": pairs_out,
        "equivalence_verdict": None,
        "equivalence_note": ("NO equivalence verdict is emitted by "
                             "this module, ever. Classifications are "
                             "structured comparisons for human review; "
                             "equivalence and divergence are human "
                             "legal judgements."),
    }


if __name__ == "__main__":
    import json
    import sys
    result = run(pair=sys.argv[1] if len(sys.argv) > 1 else None)
    print(json.dumps(result, indent=2))
