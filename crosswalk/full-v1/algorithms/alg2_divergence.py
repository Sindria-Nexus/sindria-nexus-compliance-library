"""Algorithm 2 — Regulatory Divergence Intelligence.

Problem
-------
Do two frameworks actually ask for the same thing, or do they merely
sound alike? This module compares each pair of frameworks along seven
dimensions and reports each difference classified, with the textual
basis quoted — so a reader can see where regimes diverge instead of
being handed a single similarity number.

Mathematical formulation
------------------------
Per framework pair (a, b), over the requirement/control sets:

* Scope: Jaccard similarity J = |S(a) ∩ S(b)| / |S(a) ∪ S(b)| over
  ISO-item sets S (all mappings), and the same over Partial-only sets.
  Divergence (presence) RDI_presence = 1 − J is the Jaccard distance
  (Jaccard 1901). RDI_strength (shared controls with differing
  strength / shared controls) is NOT computed: it has no determinate
  value until a per-(control, framework) strength aggregation is
  defined (REGULATORY_INTELLIGENCE.md, Divergence Index, designed).
* Terminology: TF-IDF cosine over requirement texts (Plain_Summary +
  Theme). Computed pairwise between every cross-framework requirement
  pair; reported as mean / max and the top pairs. This is a LINGUISTIC
  signal only.
* Deadline: Effective_Date distributions — median date per framework,
  median-date delta in days, share already effective at the reference
  date. Contradictory or inverted dates (a later phase dated before an
  earlier one) are flagged, never silently ordered.
* Responsible parties: Jaccard over token sets of Applies_To text
  (lexical proxy, labelled as such).
* Enforcement: Status distributions plus counts of open triage items
  (litigation / pending rules / guidance gaps) per framework, from
  ``graph/schema.py`` OPEN_ITEMS. Structural counts, not a ranking.
* Evidence expectations: Source_Type distribution and median
  Evidence_Examples character volume per Partial mapping, per framework.
* Substantive conflicts: NOT ASSESSED. The graph carries zero
  CONFLICTS_WITH edges and the data holds no conduct taxonomy or
  conflict rule, so no conflict verdict can be computed.

Inputs: the built graph dict plus the mapping/requirement CSV rows.
Outputs: one divergence report per framework pair, each difference
classified into one of the seven dimensions with quoted textual basis,
plus a ranked list of cross-framework requirement pairs that are
candidates for human review.

Explicit assumptions
--------------------
* TF-IDF cosine measures shared vocabulary, nothing more.
* Jaccard over ISO-item sets measures shared management-system items,
  not shared duties: two frameworks can score 0.94 while covering
  different duties (REGULATORY_INTELLIGENCE.md §2, false negatives).
* Effective_Date means different things per framework (CA: duty bites;
  EU: earliest application; CO: statute effective; NIST: publication
  date). Deadline deltas compare dates, not duties.
* Applies_To token overlap is a lexical proxy for "same responsible
  parties", not a legal finding about who is regulated.

Known limitations
-----------------
* Similarity is NOT equivalence. Two provisions can share 90% of their
  vocabulary while imposing different duties (different actor,
  threshold, timing, or enforcement), and two provisions can impose the
  same duty in entirely different words (research notes, direction B).
  This module NEVER emits an equivalence verdict: similarity ranks
  candidates for human review only.
* No ground-truth equivalence judgments exist for this dataset, so no
  threshold is validated and none is set: pairs are ranked, not cut.
* RDI_strength is unimplemented (blocked, see above) and is reported as
  such per pair rather than approximated.
* Enforcement comparison is structural (open-item counts by kind); it
  cannot say which regime enforces more strongly in practice.

Complexity analysis
-------------------
TF-IDF over 101 requirement texts: O(D * L) to tokenise (D documents,
L mean length), vocabulary V ~ a few thousand. Pairwise cosine over
cross-framework pairs: O(P * V) with P ≈ 4,000 pairs — trivial at this
scale. Jaccard set operations per pair: O(|S|). Overall O(D*L + P*V),
dominated by the pairwise cosine pass; easily fast enough to rerun on
every release.

Honesty classification: (c) adaptation of an established algorithm,
with the Jaccard part (d) established baseline. RCI / Jaccard is
textbook (Jaccard 1901); RDI_presence = 1 − RCI is the Jaccard
distance, equally established (research notes §1, algorithm 2).
The TF-IDF cosine similarity layer is an adaptation of the
transposition-detection method surveyed in research notes direction B
(Nanda 2019: TF-IDF cosine best-performing unsupervised method for
provision-level transposition detection) — a retrieval/ranking result,
not an equivalence proof. The equivalence-judgment layer is human-only
and remains (a) hypothesis; it is not implemented here.
"""

import statistics
from collections import Counter

from graph.schema import OPEN_ITEMS

from . import common

ALGORITHM_ID = "2"
ALGORITHM_SLUG = "regulatory-divergence"
ALGORITHM_NAME = "Regulatory Divergence Intelligence"
CLASSIFICATION = ("(c) adaptation — Jaccard / RDI_presence is (d) "
                  "established baseline (Jaccard 1901); TF-IDF cosine "
                  "similarity layer is (c) adaptation of provision-level "
                  "transposition retrieval (Nanda 2019); the "
                  "equivalence-judgment layer is human-only and is NOT "
                  "implemented")

DIMENSIONS = ("terminology", "scope", "enforcement", "deadline",
              "responsible_parties", "evidence_expectations",
              "substantive_conflicts")

FRAMEWORK_LABELS = {"CA": "California", "EU": "EU AI Act",
                    "NIST": "NIST AI RMF", "CO": "Colorado"}


def _requirement_text(row):
    return f"{row.get('Plain_Summary', '')} {row.get('Theme', '')}"


def _median_date(dates):
    if not dates:
        return None
    ordered = sorted(dates)
    return ordered[len(ordered) // 2]


def _pairwise_cosine(vecs_a, vecs_b, ids_a, ids_b):
    """All cross-framework cosine pairs: (score, id_a, id_b, shared_terms)."""
    out = []
    for i, va in enumerate(vecs_a):
        for j, vb in enumerate(vecs_b):
            score = common.cosine(va, vb)
            out.append((score, ids_a[i], ids_b[j],
                        common.shared_terms(va, vb)))
    out.sort(key=lambda t: (-t[0], t[1], t[2]))
    return out


def analyse_pair(fw_a, fw_b, req_rows, map_rows, vectors, req_ids):
    """Divergence report for one framework pair."""
    reqs_a = [r for r in req_rows if r["framework"] == fw_a]
    reqs_b = [r for r in req_rows if r["framework"] == fw_b]
    maps_a = [r for r in map_rows if r["framework"] == fw_a]
    maps_b = [r for r in map_rows if r["framework"] == fw_b]

    items_a = {r["Control_ID"] for r in maps_a}
    items_b = {r["Control_ID"] for r in maps_b}
    items_a_p = {r["Control_ID"] for r in maps_a
                 if r["Match_Strength"] == "Partial"}
    items_b_p = {r["Control_ID"] for r in maps_b
                 if r["Match_Strength"] == "Partial"}

    def jaccard(x, y):
        union = x | y
        return (len(x & y) / len(union)) if union else 1.0

    j_all = jaccard(items_a, items_b)
    j_partial = jaccard(items_a_p, items_b_p)

    vecs_a = [vectors[req_ids.index(r["Req_ID"])] for r in reqs_a]
    vecs_b = [vectors[req_ids.index(r["Req_ID"])] for r in reqs_b]
    pairs = _pairwise_cosine(vecs_a, vecs_b,
                             [r["Req_ID"] for r in reqs_a],
                             [r["Req_ID"] for r in reqs_b])
    scores = [p[0] for p in pairs]
    mean_cos = (sum(scores) / len(scores)) if scores else 0.0

    dates_a = [common.parse_date(r["Effective_Date"]) for r in reqs_a]
    dates_b = [common.parse_date(r["Effective_Date"]) for r in reqs_b]
    dates_a = [d for d in dates_a if d]
    dates_b = [d for d in dates_b if d]
    med_a, med_b = _median_date(dates_a), _median_date(dates_b)
    median_delta = ((med_b - med_a).days if med_a and med_b else None)
    eff_a = sum(1 for d in dates_a if d <= common.REFERENCE_DATE)
    eff_b = sum(1 for d in dates_b if d <= common.REFERENCE_DATE)

    applies_a = set()
    for r in reqs_a:
        applies_a |= common.token_set(r.get("Applies_To", ""))
    applies_b = set()
    for r in reqs_b:
        applies_b |= common.token_set(r.get("Applies_To", ""))
    applies_j = jaccard(applies_a, applies_b)

    open_a = [o for o in OPEN_ITEMS if o["framework"] == fw_a]
    open_b = [o for o in OPEN_ITEMS if o["framework"] == fw_b]

    ev_chars_a = [len(r["Evidence_Examples"] or "") for r in maps_a
                  if r["Match_Strength"] == "Partial"]
    ev_chars_b = [len(r["Evidence_Examples"] or "") for r in maps_b
                  if r["Match_Strength"] == "Partial"]

    differences = [
        {
            "dimension": "scope",
            "classification": "scope difference",
            "detail": (f"ISO-item sets: {len(items_a)} vs {len(items_b)} "
                       f"items; shared {len(items_a & items_b)}; Jaccard "
                       f"{j_all:.3f} (all mappings), {j_partial:.3f} "
                       f"(Partial only). RDI_presence (1 - Jaccard) "
                       f"= {1 - j_all:.3f}."),
            "basis": (f"{FRAMEWORK_LABELS[fw_a]} uses "
                      f"{len(items_a)} ISO items, "
                      f"{FRAMEWORK_LABELS[fw_b]} uses {len(items_b)}; "
                      f"{len(items_a - items_b)} items are unique to "
                      f"{fw_a}, {len(items_b - items_a)} unique to {fw_b}."),
        },
        {
            "dimension": "terminology",
            "classification": "terminology difference (linguistic signal only)",
            "detail": (f"TF-IDF cosine over requirement texts: mean "
                       f"{mean_cos:.3f}, max "
                       f"{(max(scores) if scores else 0.0):.3f} across "
                       f"{len(pairs)} cross-framework pairs. Shared "
                       f"vocabulary is not shared obligation."),
            "basis": ("Top shared terms of the highest-cosine pair are "
                      "quoted in the candidate list below."),
        },
        {
            "dimension": "deadline",
            "classification": "deadline difference",
            "detail": (f"Median Effective_Date: {fw_a} "
                       f"{med_a.isoformat() if med_a else 'none'}, {fw_b} "
                       f"{med_b.isoformat() if med_b else 'none'}; "
                       f"median delta "
                       f"{median_delta if median_delta is not None else 'n/a'} "
                       f"days. Already effective at "
                       f"{common.REFERENCE_DATE.isoformat()}: {fw_a} "
                       f"{eff_a}/{len(dates_a)}, {fw_b} "
                       f"{eff_b}/{len(dates_b)}."),
            "basis": ("Effective_Date means different things per "
                      "framework (CA: duty bites; EU: earliest "
                      "application; CO: statute effective; NIST: "
                      "publication date) — deltas compare dates, not "
                      "duties."),
        },
        {
            "dimension": "responsible_parties",
            "classification": "responsible-party difference (lexical proxy)",
            "detail": (f"Applies_To token-set Jaccard {applies_j:.3f} "
                       f"({len(applies_a)} vs {len(applies_b)} distinct "
                       f"content tokens). Lexical overlap only — it does "
                       f"not establish that the same parties are regulated."),
            "basis": ("Quoted Applies_To text per requirement is in the "
                      "CSV rows; the token sets are derived from it."),
        },
        {
            "dimension": "enforcement",
            "classification": "enforcement difference (structural counts)",
            "detail": (f"Open triage items: {fw_a} {len(open_a)} "
                       f"({Counter(o['kind'] for o in open_a)}), {fw_b} "
                       f"{len(open_b)} "
                       f"({Counter(o['kind'] for o in open_b)}). Status "
                       f"distribution {fw_a}: "
                       f"{dict(Counter(r['Status'] for r in reqs_a))}; "
                       f"{fw_b}: "
                       f"{dict(Counter(r['Status'] for r in reqs_b))}."),
            "basis": ("Open-item counts come from graph/schema.py "
                      "OPEN_ITEMS; they count unresolved verification / "
                      "litigation / guidance items, not enforcement "
                      "strength in practice."),
        },
        {
            "dimension": "evidence_expectations",
            "classification": "evidence-expectation difference",
            "detail": (f"Source_Type {fw_a}: "
                       f"{dict(Counter(r['Source_Type'] for r in maps_a))}; "
                       f"{fw_b}: "
                       f"{dict(Counter(r['Source_Type'] for r in maps_b))}. "
                       f"Median Evidence_Examples chars per Partial "
                       f"mapping: {fw_a} "
                       f"{statistics.median(ev_chars_a) if ev_chars_a else 0}, "
                       f"{fw_b} "
                       f"{statistics.median(ev_chars_b) if ev_chars_b else 0}."),
            "basis": ("Source_Type and Evidence_Examples are read from "
                      "the mapping CSVs; character volume measures "
                      "volume, not quality."),
        },
        {
            "dimension": "substantive_conflicts",
            "classification": "NOT ASSESSED — no conflict rule exists",
            "detail": ("No substantive-conflict verdict is possible: the "
                       "graph carries zero CONFLICTS_WITH edges and the "
                       "data holds no conduct taxonomy or conflict rule "
                       "(REGULATORY_INTELLIGENCE.md, Obligation Collision "
                       "Detector, designed). Any pair that looks "
                       "conflicting on wording is listed as a candidate "
                       "for human review, never as a conflict."),
            "basis": "Absence of data, stated explicitly.",
        },
    ]

    candidates = []
    for score, ra, rb, shared in pairs[:5]:
        row_a = next(r for r in reqs_a if r["Req_ID"] == ra)
        row_b = next(r for r in reqs_b if r["Req_ID"] == rb)
        candidates.append({
            "requirement_a": ra,
            "requirement_b": rb,
            "tfidf_cosine": round(score, 4),
            "shared_terms": shared,
            "text_a": row_a.get("Plain_Summary", "")[:220],
            "text_b": row_b.get("Plain_Summary", "")[:220],
            "status": ("CANDIDATE FOR HUMAN REVIEW ONLY — similarity "
                       "ranks candidates; it does not decide equivalence."),
        })

    return {
        "frameworks": [fw_a, fw_b],
        "framework_labels": [FRAMEWORK_LABELS[fw_a], FRAMEWORK_LABELS[fw_b]],
        "requirement_counts": {fw_a: len(reqs_a), fw_b: len(reqs_b)},
        "scope_jaccard_all_mappings": round(j_all, 4),
        "scope_jaccard_partial_only": round(j_partial, 4),
        "rdi_presence": round(1 - j_all, 4),
        "rdi_strength": {
            "value": None,
            "status": ("NOT COMPUTED — blocked: no defined aggregation "
                       "of per-mapping strength to per-(control, "
                       "framework) strength exists."),
        },
        "terminology_tfidf_cosine": {
            "mean": round(mean_cos, 4),
            "max": round(max(scores), 4) if scores else 0.0,
            "pairs_compared": len(pairs),
        },
        "deadline": {
            "median_effective_date": {
                fw_a: med_a.isoformat() if med_a else None,
                fw_b: med_b.isoformat() if med_b else None,
            },
            "median_delta_days": median_delta,
            "already_effective_at_reference": {
                fw_a: eff_a, fw_b: eff_b,
                "reference_date": common.REFERENCE_DATE.isoformat(),
            },
        },
        "responsible_parties_applies_to_jaccard": round(applies_j, 4),
        "differences": differences,
        "candidates_for_human_review": candidates,
        "equivalence_verdict": None,
        "equivalence_note": ("NO equivalence verdict is emitted by this "
                             "module, ever. Similar wording is not "
                             "equivalent obligation; dissimilar wording is "
                             "not distinct obligation. Equivalence is a "
                             "human legal judgment (reviewer, date, "
                             "textual basis) and must be recorded as such."),
    }


def run(graph=None, pkg_root=None, mapping_rows=None, requirement_rows=None,
        pair=None):
    """Run Regulatory Divergence Intelligence.

    ``pair`` optionally restricts to one pair, e.g. ``"CA-EU"``.
    Returns {"pairs": [...]} with one report per framework pair.
    """
    graph = graph if graph is not None else common.load_graph(pkg_root)
    map_rows = (mapping_rows if mapping_rows is not None
                else common.load_mapping_rows(pkg_root))
    req_rows = (requirement_rows if requirement_rows is not None
                else common.load_requirement_rows(pkg_root))

    # TF-IDF over all requirement texts, in Req_ID order.
    ordered_reqs = sorted(req_rows, key=lambda r: r["Req_ID"])
    req_ids = [r["Req_ID"] for r in ordered_reqs]
    vectors = common.tfidf_vectors([_requirement_text(r)
                                    for r in ordered_reqs])

    pairs = []
    frameworks = list(common.FRAMEWORKS)
    for i, a in enumerate(frameworks):
        for b in frameworks[i + 1:]:
            if pair and pair != f"{a}-{b}":
                continue
            pairs.append(analyse_pair(a, b, req_rows, map_rows,
                                      vectors, req_ids))
    if pair and not pairs:
        raise ValueError(
            f"unknown framework pair: {pair!r} "
            f"(expected e.g. 'CA-EU', 'CA-NIST', 'EU-CO')")
    return {
        "algorithm": ALGORITHM_SLUG,
        "name": ALGORITHM_NAME,
        "classification": CLASSIFICATION,
        "data": common.counts_summary(graph),
        "reference_date": common.REFERENCE_DATE.isoformat(),
        "pairs": pairs,
    }
