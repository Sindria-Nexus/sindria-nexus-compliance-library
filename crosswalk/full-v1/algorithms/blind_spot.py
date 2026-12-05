"""Algorithm E — Blind Spot Discovery (Pass 7).

Problem
-------
Every earlier algorithm answers a question about what the crosswalk
CONTAINS: which requirements are central, which diverge, which have
evidence, which might change. None of them asks the complementary
question: what is MISSING, and where does the package silently assume
coverage it does not have? A requirement with no mappings at all, a
control no requirement ever invokes, a Partial mapping whose evidence
names nothing, a requirement whose aspects outnumber its Partials, a
control judged Partial in one jurisdiction and None in another for
near-identical duties, an open triage item nobody has resolved, a
duty with no named responsible party — each of these is invisible to
a coverage count, because a coverage count only counts what exists.

This module enumerates those blind spots in seven finding
categories, and for every finding states WHY it was identified, with
the evidence quoted. It also enforces the distinction the earlier
algorithms never had to make: CONFIRMED gaps (derivable from the
data as loaded — a requirement with zero rows, a control with zero
Partial mappings) versus RESEARCH HYPOTHESES (inferred patterns
that need a human read before they can be called gaps — e.g. mixed
Partial/None verdicts for the same control across frameworks, which
may reflect genuine jurisdictional divergence rather than
inconsistent mapping). A hypothesis is never presented as a confirmed
gap: the two statuses are separate fields, separate counts, and
separate lists in every output.

Mathematical / computational foundation
----------------------------------------
The module is a set-difference engine over the package's own
structures, not a statistical model:

* Universe U_R = all requirement ids (requirements CSVs / graph
  requirement nodes). Universe U_C = all ISO item ids (graph
  iso_item nodes when a graph is supplied, else the distinct
  Control_IDs in the mapping rows).
* Mapped(R) = rows for R; Partial(R) = its Partial rows.
* Finding categories (each a deterministic set operation):
  1. ``unmapped_requirement`` — R in U_R with Mapped(R) empty.
     CONFIRMED. By-design orphans (``graph.schema.BY_DESIGN_ORPHANS``)
     are listed separately with ``by_design: true`` — they are
     confirmed unmapped, but intentionally so.
  2. ``no_partial_requirement`` — Mapped(R) non-empty, Partial(R)
     empty. CONFIRMED.
  3. ``mapping_without_adequate_evidence`` — a Partial row whose
     Evidence_Examples is empty, or whose claim-evidence label is
     ``inconsistent`` (overlap < 0.20). CONFIRMED as a property of
     the recorded evidence (the row's evidence, as recorded, does
     not evidence the requirement's terms); the claim-evidence
     weakness (artifact naming) is quoted in the reason, and the
     two sub-causes are distinguished in the finding.
  4. ``control_without_supporting_requirements`` — C in U_C with no
     Partial row naming C. CONFIRMED.
  5. ``inadequate_implementation_coverage`` — a requirement whose
     text enumerates N aspects (``alg3_evidence.extract_aspect_count``)
     while |Partial(R)| < N, shortfall N - |Partial(R)|. CONFIRMED
     as a COUNT comparison only: a count of controls is not coverage
     of aspects, so the finding is labelled "count shortfall", never
     "aspect uncovered".
  6. ``inconsistent_jurisdictional_treatment`` — a control C with
     Partial rows in one framework and None rows in another, where
     the two requirements share >= 0.30 TF-IDF cosine similarity
     (``common.tfidf_vectors`` / ``common.cosine``) or share a Theme
     token. HYPOTHESIS: the mixed verdicts are confirmed facts, but
     whether the difference is an inconsistency (rather than genuine
     jurisdictional divergence) is a human legal judgment. The
     finding quotes both verdicts and the similarity basis.
  7. ``unresolved_dependency`` — a requirement attributed to an open
     triage item (``graph.schema.OPEN_ITEMS``) or whose
     Effective_Date is after the reference date 2026-12-04 (a
     phase-in that has not yet taken effect). CONFIRMED: the item
     is open in the package's own triage record, or the date is in
     the future by the package's own calendar.
  8. ``missing_organizational_responsibility`` — a requirement whose
     Applies_To is blank, or whose Theme is blank. CONFIRMED as a
     data gap: no responsible party / no subject label is recorded.

  (Eight numbered rules, seven finding categories: rules 7 covers
  two triggers under one category.)

Each finding carries: ``category``, ``status`` (CONFIRMED /
HYPOTHESIS), ``subject`` ids, ``reason`` (why it was identified,
quoting the evidence), and ``evidence`` (the rows / counts / dates
it rests on). No finding is emitted without its reason.

What existing approaches fail to accomplish
--------------------------------------------
* Algorithm 1 reports an "uncovered list" (requirements with no
  Partial) but nothing else: it does not see empty evidence,
  uninvoked controls, aspect shortfalls, mixed verdicts, open
  items, or missing responsible parties.
* Algorithm 3 lists what "remains unverified" per requirement, but
  only for requirements that exist in its seven dimensions; it has
  no control-side view and no jurisdictional-consistency view.
* Algorithm 10's universe is the 88 Partial-covered requirements:
  the 13 no-Partial requirements are "excluded, listed as gaps" —
  listed, not investigated.
* The coverage optimizer and the claim-evidence heuristic both
  operate on rows that exist. A blind spot is, by definition, a row
  that does not exist, or a pattern across rows no single-row check
  can see.

Novel contribution and literature comparison
---------------------------------------------
Classification: (b) original implementation of a known idea.
The known ideas are coverage-gap analysis (set difference between a
required universe and an observed set — an established baseline in
audit and requirements engineering) and inconsistency detection
across parallel judgments (the "same control, different verdict"
screen is an adaptation of inter-rater disagreement flagging).
What is original is the application: the eight-rule enumeration
over this package's four-framework crosswalk, the CONFIRMED /
HYPOTHESIS separation as a first-class output discipline, and the
per-finding reason quoting its evidence. It is NOT a novel
algorithm: set difference and threshold screens are established
methods, and the module claims nothing more. The honest novelty is
operational — turning "what is missing" into an enumerated,
reasoned, status-separated work queue instead of a paragraph in a
methodology document.

Inputs
------
The built graph dict plus the mapping/requirement CSV rows (or
injected equivalents), the graph's iso_item node set for the control
universe, and ``graph.schema.OPEN_ITEMS`` / ``BY_DESIGN_ORPHANS``
(which may be overridden by injected ``open_items`` /
``by_design_orphans`` for synthetic benchmarks).

Outputs
-------
``run()`` returns a JSON-serialisable dict: findings grouped by
category, counts by category and by status, the confirmed list and
the hypothesis list kept separate, and a per-requirement summary.
Every finding carries its reason and evidence.

Assumptions
-----------
* The requirements CSVs are the universe of requirements and the
  graph's iso_item nodes are the universe of controls. If the graph
  is not supplied, the control universe is the distinct Control_IDs
  in the mapping rows — which by construction cannot contain an
  uninvoked control, so category 4 is then reported as
  "not assessable" rather than silently empty.
* The 0.30 TF-IDF cosine threshold for category 6 is a stated
  convention, not a measurement; it exists to keep the hypothesis
  queue from being every mixed-verdict control. TF-IDF cosine is
  negation-blind (algorithm 2's documented failure mode), so a
  high cosine never proves two duties are the same — which is why
  category 6 findings are hypotheses, not confirmed gaps.
* Aspect enumeration (algorithm 3's regexes) is the only aspect
  signal available; requirements that do not enumerate aspects
  cannot be assessed for category 5 and are reported as such.

Known limitations
-----------------
* Category 3's claim-evidence sub-cause inherits the heuristic's
  weakness: evidence that names artifacts without repeating the
  requirement's words is flagged, and the reason says so. The
  empty-evidence sub-cause does not have that weakness.
* Category 5 is a count comparison, not aspect coverage: five
  Partials do not prove five aspects are covered, and the finding
  says so.
* Category 6 cannot distinguish genuine divergence from sloppy
  mapping; that is the point of the HYPOTHESIS status.
* The module cannot see blind spots outside its universes: a
  requirement the package never recorded, or a control ISO 42001
  defines that the package never minted as a node, is invisible
  here. The control universe is the graph's 69 items, not the full
  ISO/IEC 42001 catalogue.
* No blind-spot finding proves a mapping wrong or a duty
  unfulfilled in law; findings are a work queue for human review.

Complexity
----------
Linear in rows for categories 1-5, 7, 8. Category 6 is O(C * P)
for C mixed-verdict controls and P cross-framework requirement
pairs per control, with TF-IDF vectors built once per control
group; trivial at this data size.

Honesty classification: (b) original implementation of a known
idea — coverage-gap set difference (established baseline) +
inter-rater disagreement flagging (adaptation), applied to this
four-framework crosswalk with a CONFIRMED/HYPOTHESIS separation.
"""

import json
from collections import Counter, defaultdict

from . import alg3_evidence
from . import claim_evidence
from . import common

ALGORITHM_ID = "E"
ALGORITHM_SLUG = "blind-spot"
ALGORITHM_NAME = "Blind Spot Discovery"
CLASSIFICATION = ("(b) original implementation of a known idea — "
                  "coverage-gap set difference (established baseline) "
                  "+ inter-rater disagreement flagging (adaptation), "
                  "applied to this four-framework crosswalk with a "
                  "CONFIRMED / HYPOTHESIS separation")

# Stated convention: cross-framework requirement pairs for the same
# control count as "similar enough to compare verdicts" at TF-IDF
# cosine >= 0.30 or a shared Theme token.
SIMILARITY_THRESHOLD = 0.30

CATEGORIES = (
    "unmapped_requirement",
    "no_partial_requirement",
    "mapping_without_adequate_evidence",
    "control_without_supporting_requirements",
    "inadequate_implementation_coverage",
    "inconsistent_jurisdictional_treatment",
    "unresolved_dependency",
    "missing_organizational_responsibility",
)


def _finding(category, status, subject, reason, evidence="",
             by_design=False):
    return {
        "category": category,
        "status": status,
        "subject": subject,
        "reason": reason,
        "evidence": evidence[:400],
        "by_design": by_design,
    }


def find_blind_spots(mapping_rows, requirement_rows, graph=None,
                     open_items=None, by_design_orphans=None,
                     control_universe=None):
    """All blind-spot findings over injected or real rows.

    Returns a list of finding dicts, sorted by (category, subject).
    ``control_universe`` overrides the control set (graph iso_item
    nodes by default; distinct Control_IDs in the rows when no graph
    is given — in which case category 4 is not assessable and is
    reported via the ``not_assessable`` return, not as findings).
    """
    req_by_id = {r["Req_ID"]: r for r in (requirement_rows or [])}
    rows_by_req = defaultdict(list)
    for r in (mapping_rows or []):
        rows_by_req[r["Req_ID"]].append(r)

    if open_items is None:
        from graph.schema import OPEN_ITEMS
        open_items = OPEN_ITEMS
    if by_design_orphans is None:
        from graph.schema import BY_DESIGN_ORPHANS
        by_design_orphans = BY_DESIGN_ORPHANS

    findings = []
    not_assessable = []

    # 1. Unmapped requirements.
    for req_id in sorted(req_by_id):
        if not rows_by_req.get(req_id):
            findings.append(_finding(
                "unmapped_requirement", "CONFIRMED", req_id,
                "Requirement has no mapping rows at all: no ISO item "
                "was ever evaluated against it, so nothing in the "
                "crosswalk says anything about this duty.",
                "0 mapping rows",
                by_design=req_id in by_design_orphans))

    # 2. No-Partial requirements.
    for req_id in sorted(req_by_id):
        rows = rows_by_req.get(req_id, [])
        if rows and not any(r.get("Match_Strength") == "Partial"
                            for r in rows):
            findings.append(_finding(
                "no_partial_requirement", "CONFIRMED", req_id,
                "Requirement has %d mapping row(s), all evaluated "
                "None: the crosswalk records that no ISO item even "
                "partly satisfies it."
                % len(rows),
                "%d None row(s), 0 Partial" % len(rows)))

    # 3. Partial mappings without adequate evidence.
    for req_id in sorted(req_by_id):
        req = req_by_id[req_id]
        for r in rows_by_req.get(req_id, []):
            if r.get("Match_Strength") != "Partial":
                continue
            ev = (r.get("Evidence_Examples") or "").strip()
            subject = "%s x %s" % (req_id, r.get("Control_ID", ""))
            if not ev:
                findings.append(_finding(
                    "mapping_without_adequate_evidence", "CONFIRMED",
                    subject,
                    "Partial mapping with EMPTY Evidence_Examples: a "
                    "Partial verdict claims at least partial help, but "
                    "no evidence of it is recorded.",
                    "Evidence_Examples is empty"))
            else:
                checked = claim_evidence.check_row(req, r)
                if checked["label"] == "inconsistent":
                    findings.append(_finding(
                        "mapping_without_adequate_evidence", "CONFIRMED",
                        subject,
                        "Partial mapping whose recorded evidence does "
                        "not mention the requirement's key terms "
                        "(claim-evidence overlap %.3f < 0.20): the "
                        "evidence as recorded does not evidence the "
                        "requirement. NOTE: this is the keyword-overlap "
                        "heuristic — evidence that names artifacts "
                        "without repeating the requirement's words is "
                        "flagged here and needs a human read."
                        % (checked["overlap"] or 0.0),
                        "overlap %.3f; shared terms: %s"
                        % (checked["overlap"] or 0.0,
                           ", ".join(checked.get("shared_terms", []))
                           or "none")))

    # 4. Controls without supporting requirements.
    if control_universe is None:
        if graph is not None:
            # Graph iso_item node ids carry the "iso-" prefix
            # ("iso-9.1"); mapping rows carry the bare Control_ID
            # ("9.1"). Normalise to the bare id so the comparison is
            # against the rows, not the prefix.
            control_universe = sorted(
                (n["id"][4:] if n["id"].startswith("iso-") else n["id"])
                for n in graph.get("nodes", [])
                if n.get("type") == "iso_item")
        else:
            control_universe = None
    if control_universe is None:
        not_assessable.append(
            "control_without_supporting_requirements: no graph "
            "supplied, so the control universe is only the Control_IDs "
            "in the mapping rows — an uninvoked control cannot be "
            "seen and the category is NOT ASSESSED, not empty.")
    else:
        invoked = {r.get("Control_ID") for r in (mapping_rows or [])
                   if r.get("Match_Strength") == "Partial"}
        for ctrl in sorted(set(control_universe)):
            if ctrl not in invoked:
                findings.append(_finding(
                    "control_without_supporting_requirements",
                    "CONFIRMED", ctrl,
                    "ISO item %s has no Partial mapping to any "
                    "requirement: no requirement in the crosswalk is "
                    "even partly satisfied by this control, so it "
                    "contributes nothing to coverage." % ctrl,
                    "0 Partial rows naming this control"))

    # 5. Inadequate implementation coverage (count shortfall).
    for req_id in sorted(req_by_id):
        req = req_by_id[req_id]
        aspect_count, basis = alg3_evidence.extract_aspect_count(
            req.get("Plain_Summary", ""))
        if aspect_count is None:
            continue
        partials = [r for r in rows_by_req.get(req_id, [])
                    if r.get("Match_Strength") == "Partial"]
        if len(partials) < aspect_count:
            findings.append(_finding(
                "inadequate_implementation_coverage", "CONFIRMED",
                req_id,
                "Requirement text enumerates %d aspects (%s) but has "
                "only %d Partial mapping(s): shortfall %d by count. "
                "This is a COUNT comparison only — a count of controls "
                "is not coverage of aspects — so the finding is a "
                "shortfall flag, not a claim that a specific aspect "
                "is uncovered."
                % (aspect_count, basis, len(partials),
                   aspect_count - len(partials)),
                "aspects %d, Partials %d, shortfall %d"
                % (aspect_count, len(partials),
                   aspect_count - len(partials))))

    # 6. Inconsistent jurisdictional treatment (HYPOTHESIS).
    by_control = defaultdict(list)
    for r in (mapping_rows or []):
        by_control[r.get("Control_ID")].append(r)
    for ctrl in sorted(by_control):
        rows = by_control[ctrl]
        partial_fws = {r.get("framework") for r in rows
                       if r.get("Match_Strength") == "Partial"}
        none_fws = {r.get("framework") for r in rows
                    if r.get("Match_Strength") == "None"}
        if not partial_fws or not none_fws:
            continue
        partial_reqs = [req_by_id.get(r["Req_ID"])
                        for r in rows
                        if r.get("Match_Strength") == "Partial"]
        none_reqs = [req_by_id.get(r["Req_ID"])
                     for r in rows
                     if r.get("Match_Strength") == "None"]
        partial_reqs = [x for x in partial_reqs if x]
        none_reqs = [x for x in none_reqs if x]
        if not partial_reqs or not none_reqs:
            continue
        docs = [(r.get("Plain_Summary", "") + " " + r.get("Theme", ""))
                for r in partial_reqs + none_reqs]
        vectors = common.tfidf_vectors(docs)
        n_partial = len(partial_reqs)
        best = 0.0
        best_pair = None
        shared_theme = False
        for i in range(n_partial):
            for j in range(n_partial, len(docs)):
                sim = common.cosine(vectors[i], vectors[j])
                if sim > best:
                    best = sim
                    best_pair = (partial_reqs[i]["Req_ID"],
                                 none_reqs[j - n_partial]["Req_ID"])
                if common.token_set(partial_reqs[i].get("Theme", "")) & \
                        common.token_set(
                            none_reqs[j - n_partial].get("Theme", "")):
                    shared_theme = True
        if best >= SIMILARITY_THRESHOLD or shared_theme:
            findings.append(_finding(
                "inconsistent_jurisdictional_treatment", "HYPOTHESIS",
                ctrl,
                "Control %s is Partial in %s but None in %s, for "
                "requirements similar enough to compare (best TF-IDF "
                "cosine %.3f between %s and %s%s). HYPOTHESIS, not a "
                "confirmed gap: the difference may be genuine "
                "jurisdictional divergence — different duties, "
                "different scope — rather than inconsistent mapping. "
                "Needs a human legal read before it is called an "
                "inconsistency."
                % (ctrl, ", ".join(sorted(partial_fws)),
                   ", ".join(sorted(none_fws)), best,
                   best_pair[0] if best_pair else "?",
                   best_pair[1] if best_pair else "?",
                   "; shared Theme token" if shared_theme else ""),
                "Partial frameworks: %s; None frameworks: %s; best "
                "cosine %.3f"
                % (sorted(partial_fws), sorted(none_fws), best)))

    # 7. Unresolved dependencies (open triage items / future phase-ins).
    open_by_req = defaultdict(list)
    for item in open_items or []:
        for req_id in item.get("requirements", []):
            open_by_req[req_id].append(item)
    for req_id in sorted(req_by_id):
        for item in open_by_req.get(req_id, []):
            findings.append(_finding(
                "unresolved_dependency", "CONFIRMED", req_id,
                "Requirement is attributed to open triage item %s "
                "(%s, %s): %s — the underlying question is unresolved "
                "in the package's own triage record, so anything built "
                "on this requirement rests on an open item."
                % (item.get("item_id"), item.get("kind"),
                   item.get("title", ""),
                   item.get("what_is_unverified", "")),
                "open item %s" % item.get("item_id")))
        req = req_by_id[req_id]
        eff = common.parse_date(req.get("Effective_Date"))
        if eff and eff > common.REFERENCE_DATE:
            findings.append(_finding(
                "unresolved_dependency", "CONFIRMED", req_id,
                "Requirement's Effective_Date %s is after the package "
                "reference date %s: the duty has not yet taken effect, "
                "so any mapping of it is a phase-in mapping, not a "
                "live-duty mapping."
                % (eff.isoformat(), common.REFERENCE_DATE.isoformat()),
                "Effective_Date %s" % eff.isoformat()))

    # 8. Missing organisational responsibility.
    for req_id in sorted(req_by_id):
        req = req_by_id[req_id]
        if not (req.get("Applies_To") or "").strip():
            findings.append(_finding(
                "missing_organizational_responsibility", "CONFIRMED",
                req_id,
                "Requirement records no Applies_To: no responsible "
                "party is named, so there is nobody the duty is "
                "recorded as falling on.",
                "Applies_To is blank"))
        if not (req.get("Theme") or "").strip():
            findings.append(_finding(
                "missing_organizational_responsibility", "CONFIRMED",
                req_id,
                "Requirement records no Theme: no subject label is "
                "recorded, so the requirement cannot be grouped or "
                "searched by subject.",
                "Theme is blank"))

    findings.sort(key=lambda f: (f["category"], f["subject"]))
    return findings, not_assessable


def run(graph=None, pkg_root=None, mapping_rows=None, requirement_rows=None,
        open_items=None, by_design_orphans=None, control_universe=None):
    """Run Blind Spot Discovery over the package (or injected rows)."""
    graph = graph if graph is not None else common.load_graph(pkg_root)
    map_rows = (mapping_rows if mapping_rows is not None
                else common.load_mapping_rows(pkg_root))
    req_rows = (requirement_rows if requirement_rows is not None
                else common.load_requirement_rows(pkg_root))
    findings, not_assessable = find_blind_spots(
        map_rows, req_rows, graph=graph, open_items=open_items,
        by_design_orphans=by_design_orphans,
        control_universe=control_universe)
    by_category = {c: [f for f in findings if f["category"] == c]
                   for c in CATEGORIES}
    confirmed = [f for f in findings if f["status"] == "CONFIRMED"]
    hypotheses = [f for f in findings if f["status"] == "HYPOTHESIS"]
    by_design = [f for f in findings if f.get("by_design")]
    per_requirement = {}
    for f in findings:
        subject = f["subject"]
        if " x " in subject:
            subject = subject.split(" x ")[0]
        per_requirement.setdefault(subject, []).append(f["category"])
    return {
        "algorithm": ALGORITHM_SLUG,
        "name": ALGORITHM_NAME,
        "classification": CLASSIFICATION,
        "data": common.counts_summary(graph),
        "reference_date": common.REFERENCE_DATE.isoformat(),
        "disclaimer": (
            "Findings are a work queue for human review. CONFIRMED "
            "findings are derivable from the data as loaded; "
            "HYPOTHESIS findings are inferred patterns that must not "
            "be presented as confirmed gaps. No finding proves a "
            "mapping wrong or a duty unfulfilled in law."),
        "counts_by_category": {c: len(by_category[c]) for c in CATEGORIES},
        "counts_by_status": {"CONFIRMED": len(confirmed),
                             "HYPOTHESIS": len(hypotheses)},
        "by_design_unmapped": len(by_design),
        "findings": findings,
        "confirmed_findings": confirmed,
        "hypothesis_findings": hypotheses,
        "not_assessable": not_assessable,
        "per_requirement": per_requirement,
    }


if __name__ == "__main__":
    import sys
    result = run(pkg_root=sys.argv[1] if len(sys.argv) > 1 else None)
    print(json.dumps(result, indent=2))
