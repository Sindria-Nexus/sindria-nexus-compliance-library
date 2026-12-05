"""Synthetic benchmark datasets for the Pass 6 algorithms (Part 6).

Every dataset here is SYNTHETIC: small in-memory graphs and CSV-like row
lists built by the helpers in this module, with KNOWN answers stated in
each dataset's ``ground_truth``. Nothing here is real legal data, and no
dataset edits the package's real CSVs or graph.

Design rules for this module:

* A dataset is a :class:`Dataset`: a name, the scenario letter (a)-(i)
  from the Part 6 task, requirement/mapping rows, a graph dict built by
  :func:`build_graph_from_rows` (valid per ``graph.validate`` unless the
  dataset's stated purpose is an invalid graph), a ``ground_truth`` dict
  (metric name -> expected value + how it was derived + its limits), and
  a ``benchmarks`` list (which algorithm runs over it, with which
  arguments, and which metrics apply).
* Ground truth is derived BY HAND from the dataset construction and the
  algorithm's documented rules — never by running the algorithm and
  copying its output. Where a value is computed (e.g. a Jaccard), the
  derivation shows the sets and the arithmetic.
* No probabilities anywhere. No synthetic-to-real-world transfer: see
  ``benchmarks/README.md`` and ``BENCHMARKS.md``.
* Deterministic: no randomness, no wall-clock dependence, fixed
  reference date 2026-12-04 (the package reference date).
"""

import hashlib
import json
from pathlib import Path

from graph.schema import FRAMEWORKS, JURISDICTIONS

REFERENCE_DATE = "2026-12-04"

# The single synthetic source URL used by most small datasets. It is a
# placeholder domain, never a real cited source; it exists only so the
# graph's source / source_version nodes and the traceability cross-check
# have something to point at.
SYN_SOURCE_URL = "https://example.org/syn/benchmark-source"
SYN_SOURCE_URL_2 = "https://example.org/syn/benchmark-source-2"


# ------------------------------------------------------------------ helpers
def _prov(ref="synthetic benchmark fixture"):
    return {"source_file": "benchmarks/datasets.py", "ref": ref}


def _node(nid, ntype, label=None, **attrs):
    node = {"id": nid, "type": ntype, "label": label or nid,
            "provenance": _prov()}
    node.update(attrs)
    return node


def _edge(src, dst, etype, **attrs):
    edge = {"source": src, "type": etype, "target": dst,
            "provenance": _prov(), "evidence": "synthetic benchmark edge"}
    edge.update(attrs)
    return edge


def _sha12(text):
    return hashlib.sha256(text.encode()).hexdigest()[:12]


def req_row(req_id, framework_code, summary, theme,
            effective_date="2026-01-01", applies_to="synthetic subjects",
            notes="", snapshot_date="2026-12-01", status="In effect"):
    """One CSV-like requirement row.

    ``framework_code`` is the code (CA/EU/NIST/CO); ``Framework`` carries
    the full name exactly as the real CSVs do, and the lowercase
    ``framework`` key is what algorithms 2/3/5 filter on.
    """
    name = FRAMEWORKS[framework_code][1]
    return {"Req_ID": req_id, "Framework": name,
            "Citation": "synthetic citation for %s" % req_id,
            "Plain_Summary": summary, "Theme": theme,
            "Effective_Date": effective_date, "Applies_To": applies_to,
            "Status": status, "Notes": notes,
            "Snapshot_Date": snapshot_date, "framework": framework_code}


def map_row(control, req, strength="Partial", framework_code="CA",
            gap="", evidence="synthetic record; synthetic log",
            rationale="", source_url=SYN_SOURCE_URL,
            source_type="Official text read",
            date_accessed="2026-12-01", snapshot_date="2026-12-01",
            confidence="High", reviewer="", last_reviewed=""):
    """One CSV-like mapping row."""
    return {"Control_ID": control, "Req_ID": req,
            "Match_Strength": strength, "Gap": gap,
            "Evidence_Examples": evidence, "Rationale": rationale,
            "Source_URL": source_url, "Source_Type": source_type,
            "Date_Accessed": date_accessed, "Snapshot_Date": snapshot_date,
            "Confidence": confidence, "Reviewer": reviewer,
            "Last_Reviewed": last_reviewed, "framework": framework_code}


def build_graph_from_rows(req_rows, map_rows, extra_edges=(),
                          dataset_name="synthetic"):
    """Build a valid graph dict from synthetic rows.

    Mirrors the real ``graph/build.py`` construction at small scale:
    framework + jurisdiction nodes, requirement / iso_item / source /
    source_version / effective_date / obligation nodes, mapping edges
    (SATISFIES_PART / EVALUATED_NO_MAPPING), and the structural edges
    DERIVED_FROM / APPLIES_FROM / DEPENDS_ON / SUPPORTS. No
    EVIDENCED_BY edges: the benchmark graphs do not mint evidence
    artifacts (the large-graph dataset documents this omission; the
    algorithms benchmarked here do not read EVIDENCED_BY edges).

    ``extra_edges`` is a list of (source, target, edge_type, attrs)
    tuples appended after the structural edges (e.g. SUPERSEDES).

    Raises ValueError on a duplicate (source, type, target) triple —
    a loud failure, never a silently invalid graph.
    """
    nodes = []
    edges = {}

    def add_edge(edge):
        key = (edge["source"], edge["type"], edge["target"])
        if key in edges:
            raise ValueError("duplicate edge in synthetic graph: %r" % (key,))
        edges[key] = edge

    fw_codes = sorted({r["framework"] for r in req_rows}
                      | {r["framework"] for r in map_rows})
    for code in fw_codes:
        directory, label, jur_id, ver_date, status = FRAMEWORKS[code]
        nodes.append(_node("fw-%s" % code.lower(), "framework", label,
                           name=label, directory=directory,
                           jurisdiction=jur_id,
                           verification_date=ver_date, status=status))
        if not any(n["id"] == jur_id for n in nodes):
            nodes.append(_node(jur_id, "jurisdiction",
                               JURISDICTIONS[jur_id],
                               name=JURISDICTIONS[jur_id]))
        add_edge(_edge("fw-%s" % code.lower(), jur_id, "DEPENDS_ON",
                       framework=code))

    for row in req_rows:
        rid = row["Req_ID"]
        nodes.append(_node(rid, "requirement", rid,
                           framework=row["framework"],
                           citation=row["Citation"],
                           plain_summary=row["Plain_Summary"],
                           theme=row["Theme"],
                           effective_date=row["Effective_Date"],
                           applies_to=row["Applies_To"],
                           status=row["Status"],
                           snapshot_date=row["Snapshot_Date"]))
        nodes.append(_node("obl-%s" % rid, "obligation",
                           "Duty of %s" % rid,
                           requirement=rid, theme=row["Theme"],
                           plain_summary=row["Plain_Summary"],
                           applies_to=row["Applies_To"],
                           framework=row["framework"]))
        add_edge(_edge(rid, "fw-%s" % row["framework"].lower(),
                       "DERIVED_FROM", framework=row["framework"]))
        add_edge(_edge(rid, "obl-%s" % rid, "DERIVED_FROM",
                       framework=row["framework"]))
        add_edge(_edge(rid, "date-%s" % row["Effective_Date"],
                       "APPLIES_FROM", framework=row["framework"],
                       effective_date=row["Effective_Date"]))

    for row in map_rows:
        cid = row["Control_ID"]
        nid = "iso-%s" % cid
        if not any(n["id"] == nid for n in nodes):
            kind = "annex_a" if cid.startswith("A.") else "clause"
            nodes.append(_node(nid, "iso_item", cid, control_id=cid,
                               kind=kind))

    # Sources + source versions, one per distinct (URL, Snapshot_Date).
    url_to_id = {}
    for row in map_rows:
        url = row["Source_URL"]
        if url not in url_to_id:
            sid = "source-%s" % _sha12(url)
            url_to_id[url] = sid
            nodes.append(_node(sid, "source", url, url=url))
    seen_versions = set()
    for row in map_rows:
        sid = url_to_id[row["Source_URL"]]
        vid = "%s-%s" % (sid, row["Snapshot_Date"])
        if vid not in seen_versions:
            seen_versions.add(vid)
            nodes.append(_node(vid, "source_version", vid,
                               source_id=sid, url=row["Source_URL"],
                               snapshot_date=row["Snapshot_Date"]))
            add_edge(_edge(vid, sid, "DERIVED_FROM"))

    for row in map_rows:
        cid, rid = row["Control_ID"], row["Req_ID"]
        strength = row["Match_Strength"]
        etype = ("SATISFIES_PART" if strength == "Partial"
                 else "EVALUATED_NO_MAPPING")
        add_edge(_edge("iso-%s" % cid, rid, etype,
                       framework=row["framework"],
                       match_strength=strength,
                       confidence=row["Confidence"], gap=row["Gap"],
                       rationale=row["Rationale"],
                       source_url=row["Source_URL"],
                       source_type=row["Source_Type"],
                       date_accessed=row["Date_Accessed"],
                       snapshot_date=row["Snapshot_Date"],
                       reviewer=row["Reviewer"],
                       last_reviewed=row["Last_Reviewed"]))

    seen_depends = set()
    seen_supports = set()
    for row in map_rows:
        rid = row["Req_ID"]
        sid = url_to_id[row["Source_URL"]]
        if (rid, sid) not in seen_depends:
            seen_depends.add((rid, sid))
            add_edge(_edge(rid, sid, "DEPENDS_ON",
                           framework=row["framework"]))
        vid = "%s-%s" % (sid, row["Snapshot_Date"])
        if (vid, rid) not in seen_supports:
            seen_supports.add((vid, rid))
            add_edge(_edge(vid, rid, "SUPPORTS",
                           framework=row["framework"]))

    for date_text in sorted({r["Effective_Date"] for r in req_rows}):
        nodes.append(_node("date-%s" % date_text, "effective_date",
                           date_text, date=date_text))

    for src, dst, etype, attrs in extra_edges:
        add_edge(_edge(src, dst, etype, **attrs))

    ordered = [edges[k] for k in sorted(edges)]
    for i, edge in enumerate(ordered, start=1):
        edge["id"] = "e%05d" % i
    return {"nodes": nodes, "edges": ordered,
            "meta": {"graph_version": "6.0.0-benchmark-synthetic",
                     "synthetic": True, "dataset": dataset_name}}


# ------------------------------------------------------------------ dataset
class Dataset:
    """One named synthetic benchmark dataset.

    ``ground_truth`` maps a metric name to
    ``{"expected": ..., "derivation": ..., "limits": ...}``.
    ``benchmarks`` is a list of
    ``{"algorithm": <id>, "run_kwargs": {...}, "metrics": [<name>, ...]}``.
    ``pkg_root_builder`` (optional) materialises a synthetic package
    root (monitoring config + CSVs) in a caller-supplied directory for
    algorithms that read files instead of injected rows (algorithm 9,
    and algorithm 7's backtest on the outdated-source dataset).
    """

    def __init__(self, name, scenario, description, req_rows, map_rows,
                 ground_truth, benchmarks, pkg_root_builder=None,
                 notes=""):
        self.name = name
        self.scenario = scenario
        self.description = description
        self.requirement_rows = list(req_rows)
        self.mapping_rows = list(map_rows)
        self.graph = build_graph_from_rows(
            self.requirement_rows, self.mapping_rows,
            extra_edges=getattr(self, "_extra_edges", ()),
            dataset_name=name) if (req_rows or map_rows) else {
                "nodes": [], "edges": [],
                "meta": {"graph_version": "6.0.0-benchmark-synthetic",
                         "synthetic": True, "dataset": name}}
        self.ground_truth = ground_truth
        self.benchmarks = benchmarks
        self.pkg_root_builder = pkg_root_builder
        self.notes = notes

    def __repr__(self):
        return "Dataset(%r)" % self.name


def _dataset_with_extra_edges(name, scenario, description, req_rows,
                              map_rows, ground_truth, benchmarks,
                              extra_edges, pkg_root_builder=None, notes=""):
    ds = Dataset.__new__(Dataset)
    ds._extra_edges = extra_edges
    Dataset.__init__(ds, name, scenario, description, req_rows, map_rows,
                     ground_truth, benchmarks,
                     pkg_root_builder=pkg_root_builder, notes=notes)
    return ds


# Shared ground-truth entry for the graph-validate benchmark: every
# synthetic graph in this module is built to satisfy graph.validate
# (required attributes + provenance on every node, evidence +
# provenance on every edge, allowed triples only), so the expected
# error list is empty. Datasets merge this entry into their
# ground_truth; the empty-graph dataset carries it too, although its
# metrics are never evaluated (empty input is INCONCLUSIVE by rule).
_GT_GRAPH_VALIDATE = {
    "expected": [],
    "derivation": "The synthetic graph was built to satisfy "
                  "graph.validate: every node carries its required "
                  "attributes and provenance, every edge carries "
                  "evidence and provenance, all (source, edge, target) "
                  "triples are allowed, no duplicates or self-loops.",
    "limits": "Structural validity only; a valid graph can still "
              "encode wrong legal content.",
}


# ------------------------------------------------------- (a) identical frameworks
_A_SUMMARIES = [
    ("Providers must publish a frontier AI framework and review it annually.",
     "frontier framework",
     "Published frontier AI framework; framework approval record; "
     "annual framework review record"),
    ("Providers must report critical safety incidents to the regulator "
     "within seventy-two hours.",
     "incident reporting",
     "Incident reporting record; regulator notification; critical safety "
     "incident report within seventy-two hours"),
    ("Deployers must complete AI literacy training for staff.",
     "AI literacy",
     "AI literacy training record; staff training completion log"),
]
_A_CONTROLS = (("9.1", "A.5.1"), ("9.1", "A.7.5"), ("A.5.1",))


def _build_identical():
    reqs, maps = [], []
    for fw in ("CA", "EU"):
        prefix = "CA" if fw == "CA" else "EU"
        for i, (summary, theme, evidence) in enumerate(_A_SUMMARIES, 1):
            rid = "%s-SYN-A%d" % (prefix, i)
            reqs.append(req_row(rid, fw, summary, theme))
            for ctrl in _A_CONTROLS[i - 1]:
                maps.append(map_row(ctrl, rid, "Partial", fw,
                                    evidence=evidence))
    return reqs, maps


_REQS_A, _MAPS_A = _build_identical()
DATASET_IDENTICAL = Dataset(
    name="identical-frameworks",
    scenario="a",
    description="Two frameworks (CA, EU) with identical requirement texts "
                "and identical ISO-item structure. Divergence must be 0.",
    req_rows=_REQS_A, map_rows=_MAPS_A,
    ground_truth={"graph_validate_errors": _GT_GRAPH_VALIDATE,
        "alg2_scope_jaccard_all": {
            "expected": 1.0,
            "derivation": "Both frameworks map the same 3 ISO items "
                          "{9.1, A.5.1, A.7.5}; |intersection| = 3, "
                          "|union| = 3, J = 3/3 = 1.0.",
            "limits": "Jaccard over ISO-item sets measures shared "
                      "management-system items, not shared duties.",
        },
        "alg2_scope_jaccard_partial": {
            "expected": 1.0,
            "derivation": "Partial-only sets are the same 3 items; "
                          "J = 3/3 = 1.0.",
            "limits": "Same as the all-mappings Jaccard.",
        },
        "alg2_rdi_presence": {
            "expected": 0.0,
            "derivation": "RDI_presence = 1 - J = 1 - 1.0 = 0.0.",
            "limits": "Presence-only divergence; strength differences "
                      "are not computed (RDI_strength is unimplemented).",
        },
        "alg2_max_tfidf_cosine": {
            "expected": 1.0,
            "derivation": "Each CA requirement text is identical to its "
                          "EU twin, so the TF-IDF vectors are identical "
                          "and cosine = 1.0 for those pairs; the maximum "
                          "over cross-framework pairs is therefore 1.0.",
            "limits": "Cosine measures shared vocabulary only; a 1.0 "
                      "here is a property of identical strings, not a "
                      "finding of equivalent obligation.",
        },
        "alg1_degree_map": {
            "expected": {"CA-SYN-A1": 2, "CA-SYN-A2": 2, "CA-SYN-A3": 1,
                         "EU-SYN-A1": 2, "EU-SYN-A2": 2, "EU-SYN-A3": 1},
            "derivation": "Degree counts Partial controls per "
                          "requirement, read off the mapping rows.",
            "limits": "Structural degree only; says nothing about legal "
                      "weight.",
        },
        "alg1_sole_partial": {
            "expected": ["CA-SYN-A3", "EU-SYN-A3"],
            "derivation": "Only A3 (both frameworks) has exactly one "
                          "Partial control (A.5.1).",
            "limits": "Sole-Partial is a structural single point of "
                      "failure, not a legal-priority rank.",
        },
        "alg1_uncovered": {
            "expected": [],
            "derivation": "Every requirement has at least one Partial "
                          "mapping.",
            "limits": "Uncovered means no Partial mapping; a None-only "
                      "requirement would also be uncovered.",
        },
        "alg1_articulation_points": {
            "expected": ["iso-9.1", "iso-A.5.1"],
            "derivation": "Removing A.5.1 disconnects CA-SYN-A3 and "
                          "EU-SYN-A3 (their only control). Removing 9.1 "
                          "disconnects {CA-SYN-A2, EU-SYN-A2, A.7.5}: "
                          "A.7.5's only neighbours are the two A2 rows, "
                          "so without 9.1 that trio is cut off from the "
                          "rest. No other single removal disconnects "
                          "anything. (First hand derivation listed only "
                          "A.5.1 and missed the 9.1 cut; the benchmark "
                          "run exposed the error, and the derivation was "
                          "corrected — see BENCHMARKS.md.)",
            "limits": "Articulation on the Partial-only bipartite graph.",
        },
        "alg8_controls_scored": {
            "expected": 3,
            "derivation": "Three controls carry Partial mappings: 9.1, "
                          "A.5.1, A.7.5.",
            "limits": "A count of scored controls, not a resilience "
                      "finding.",
        },
        "alg10_plain_greedy_size": {
            "expected": 2,
            "derivation": "Plain greedy (first-appearance tie-break; "
                          "rows order 9.1 first) picks 9.1 (covers 4 of "
                          "6 universe elements), then A.5.1 (covers the "
                          "remaining 2).",
            "limits": "Greedy is not optimal in general; the bound "
                      "check is the separate metric.",
        },
        "alg10_brute_force_optimum": {
            "expected": 2,
            "derivation": "No single control covers all 6 universe "
                          "elements; {9.1, A.5.1} covers all 6, so the "
                          "exact optimum is 2.",
            "limits": "Brute force is only run on small universes "
                      "(guarded in metrics.py).",
        },
        "alg10_greedy_within_harmonic_bound": {
            "expected": True,
            "derivation": "Chvatal bound: greedy <= H_n * OPT with n = "
                          "largest set size (4), H_4 = 25/12, OPT = 2, "
                          "so greedy <= 4.17; observed greedy is 2.",
            "limits": "The bound is a worst-case guarantee, not a "
                      "measurement of quality.",
        },
    },
    benchmarks=[
        {"algorithm": "2", "run_kwargs": {"pair": "CA-EU"},
         "metrics": ["alg2_scope_jaccard_all",
                     "alg2_scope_jaccard_partial", "alg2_rdi_presence",
                     "alg2_max_tfidf_cosine"]},
        {"algorithm": "1", "run_kwargs": {},
         "metrics": ["alg1_degree_map", "alg1_sole_partial",
                     "alg1_uncovered", "alg1_articulation_points"]},
        {"algorithm": "8", "run_kwargs": {},
         "metrics": ["alg8_controls_scored"]},
        {"algorithm": "10", "run_kwargs": {},
         "metrics": ["alg10_plain_greedy_size",
                     "alg10_brute_force_optimum",
                     "alg10_greedy_within_harmonic_bound"]},
        {"algorithm": "graph-validate", "run_kwargs": {},
         "metrics": ["graph_validate_errors"]},
    ],
)


# --------------------------------------------- (b) overlapping-but-different
def _build_overlapping():
    reqs = [
        req_row("CA-SYN-B1", "CA",
                "Frontier developers must publish a safety framework.",
                "safety framework"),
        req_row("CA-SYN-B2", "CA",
                "Frontier developers must report incidents within a day.",
                "incident reporting"),
        req_row("CA-SYN-B3", "CA",
                "Frontier developers must keep training records.",
                "training records"),
        req_row("EU-SYN-B1", "EU",
                "Providers must assess high-risk systems before deployment.",
                "risk assessment"),
        req_row("EU-SYN-B2", "EU",
                "Providers must keep technical documentation up to date.",
                "documentation"),
        req_row("EU-SYN-B3", "EU",
                "Providers must register high-risk systems in the database.",
                "registration"),
    ]
    maps = [
        map_row("9.1", "CA-SYN-B1", "Partial", "CA"),
        map_row("A.5.1", "CA-SYN-B1", "Partial", "CA"),
        map_row("A.7.5", "CA-SYN-B2", "Partial", "CA"),
        map_row("A.2.2", "CA-SYN-B3", "None", "CA",
                gap="The control does not touch training records.",
                evidence="No artefact exists for this control."),
        map_row("A.7.5", "EU-SYN-B1", "Partial", "EU"),
        map_row("A.5.1", "EU-SYN-B2", "Partial", "EU"),
        map_row("A.6.1", "EU-SYN-B2", "Partial", "EU"),
        map_row("9.1", "EU-SYN-B3", "None", "EU",
                gap="The control does not touch registration.",
                evidence="No artefact exists for this control."),
    ]
    return reqs, maps


_REQS_B, _MAPS_B = _build_overlapping()
DATASET_OVERLAPPING = Dataset(
    name="overlapping-frameworks",
    scenario="b",
    description="Two frameworks with partial ISO-item overlap and a known "
                "hand-computed Jaccard value.",
    req_rows=_REQS_B, map_rows=_MAPS_B,
    ground_truth={"graph_validate_errors": _GT_GRAPH_VALIDATE,
        "alg2_scope_jaccard_all": {
            "expected": 0.6,
            "derivation": "All-mappings sets: CA {9.1, A.5.1, A.7.5, "
                          "A.2.2}, EU {A.7.5, A.5.1, A.6.1, 9.1}; "
                          "intersection {9.1, A.5.1, A.7.5} = 3, union "
                          "{9.1, A.5.1, A.7.5, A.2.2, A.6.1} = 5; "
                          "J = 3/5 = 0.6.",
            "limits": "Jaccard over ISO-item sets measures shared "
                      "management-system items, not shared duties.",
        },
        "alg2_scope_jaccard_partial": {
            "expected": 0.5,
            "derivation": "Partial-only sets: CA {9.1, A.5.1, A.7.5}, "
                          "EU {A.7.5, A.5.1, A.6.1}; intersection "
                          "{A.5.1, A.7.5} = 2, union {9.1, A.5.1, A.7.5, "
                          "A.6.1} = 4; J = 2/4 = 0.5.",
            "limits": "Same as the all-mappings Jaccard.",
        },
        "alg2_rdi_presence": {
            "expected": 0.4,
            "derivation": "RDI_presence = 1 - J_all = 1 - 0.6 = 0.4.",
            "limits": "Presence-only divergence.",
        },
        "alg1_sole_partial": {
            "expected": ["CA-SYN-B2", "EU-SYN-B1"],
            "derivation": "CA-SYN-B2 has only A.7.5; EU-SYN-B1 has only "
                          "A.7.5. CA-SYN-B1 and EU-SYN-B2 have two "
                          "Partials each.",
            "limits": "Structural only.",
        },
        "alg1_uncovered": {
            "expected": ["CA-SYN-B3", "EU-SYN-B3"],
            "derivation": "Both B3 rows have only a None mapping, so no "
                          "Partial coverage.",
            "limits": "Uncovered means no Partial mapping.",
        },
        "alg10_plain_greedy_size": {
            "expected": 2,
            "derivation": "First-appearance order is [9.1, A.5.1, "
                          "A.7.5, A.6.1]; gains are 1, 2, 2, 1, so the "
                          "first tie goes to A.5.1 (covers CA-B1, "
                          "EU-B2), then A.7.5 (covers CA-B2, EU-B1) "
                          "completes the 4-element universe.",
            "limits": "Greedy is not optimal in general; see the bound "
                      "metric.",
        },
        "alg10_brute_force_optimum": {
            "expected": 2,
            "derivation": "No single control covers all 4 universe "
                          "elements; {A.5.1, A.7.5} covers all 4, so the "
                          "exact optimum is 2.",
            "limits": "Brute force only on small universes.",
        },
        "alg10_greedy_within_harmonic_bound": {
            "expected": True,
            "derivation": "Largest set size n = 2, H_2 = 3/2, OPT = 2, "
                          "so greedy <= 3; observed greedy is 2.",
            "limits": "Worst-case guarantee, not a quality measurement.",
        },
    },
    benchmarks=[
        {"algorithm": "2", "run_kwargs": {"pair": "CA-EU"},
         "metrics": ["alg2_scope_jaccard_all",
                     "alg2_scope_jaccard_partial", "alg2_rdi_presence"]},
        {"algorithm": "1", "run_kwargs": {},
         "metrics": ["alg1_sole_partial", "alg1_uncovered"]},
        {"algorithm": "10", "run_kwargs": {},
         "metrics": ["alg10_plain_greedy_size",
                     "alg10_brute_force_optimum",
                     "alg10_greedy_within_harmonic_bound"]},
        {"algorithm": "graph-validate", "run_kwargs": {},
         "metrics": ["graph_validate_errors"]},
    ],
)


# ----------------------------------------------------- (c) conflicting dates
def _build_conflicting_dates():
    reqs = [
        req_row("CA-SYN-C1", "CA",
                "Providers must retain assessment records for five years.",
                "record retention", effective_date="2027-01-01",
                notes="Chaptered text: duty applies from 2026-01-01."),
        req_row("EU-SYN-C1", "EU",
                "Deployers must keep evaluation logs for five years.",
                "record retention", effective_date="2026-01-01",
                notes="Applies from 2026-01-01."),
    ]
    maps = [
        map_row("A.7.5", "CA-SYN-C1", "Partial", "CA",
                evidence="Assessment record archive; retention log"),
        map_row("A.7.5", "EU-SYN-C1", "Partial", "EU",
                evidence="Evaluation log archive; retention log"),
    ]
    return reqs, maps


_REQS_C, _MAPS_C = _build_conflicting_dates()
DATASET_CONFLICTING_DATES = Dataset(
    name="conflicting-dates",
    scenario="c",
    description="The same five-year retention duty recorded in two "
                "frameworks with different Effective_Dates, and the CA "
                "row's own Notes state yet another date (2026-01-01) "
                "than its Effective_Date (2027-01-01). The conflict must "
                "be surfaced, not silently resolved to one date.",
    req_rows=_REQS_C, map_rows=_MAPS_C,
    ground_truth={"graph_validate_errors": _GT_GRAPH_VALIDATE,
        "alg6_contradictory_date_notes": {
            "expected": ["CA-SYN-C1"],
            "derivation": "Algorithm 6's date-quality rule fires when a "
                          "row's Notes name an ISO date different from "
                          "its Effective_Date. CA-SYN-C1 states "
                          "2026-01-01 in Notes against Effective_Date "
                          "2027-01-01; EU-SYN-C1's Notes agree with its "
                          "Effective_Date, so exactly one note fires.",
            "limits": "The note is a data-quality flag, not a legal "
                      "finding that either date is wrong; a human must "
                      "decide which date is correct.",
        },
        "alg6_confirmed_conflicts": {
            "expected": 0,
            "derivation": "Both rows state the same five-year retention "
                          "value, so the confirmed-textual-conflict rule "
                          "(same duty, different numeric values) cannot "
                          "fire.",
            "limits": "Class 1 needs exactly one primary numeric value "
                      "per side with different values; equal values are "
                      "not a conflict.",
        },
        "alg6_potential_conflicts": {
            "expected": 0,
            "derivation": "Same reason as the confirmed count: the "
                          "numeric retention values are equal, and the "
                          "two texts share only 2 content tokens "
                          "('five', 'years') with no shared actor, so "
                          "the pair is not even a candidate.",
            "limits": "Class 2 needs different primary values for the "
                      "same duty type.",
        },
        "alg2_median_effective_date": {
            "expected": {"CA": "2027-01-01", "EU": "2026-01-01"},
            "derivation": "One requirement per framework, so each "
                          "framework's median is its single date.",
            "limits": "Medians compare dates, not duties; "
                      "Effective_Date means different things per "
                      "framework in the real data.",
        },
        "alg2_median_delta_days": {
            "expected": -365,
            "derivation": "2026-01-01 minus 2027-01-01 = -365 days.",
            "limits": "A date delta, not a divergence judgment.",
        },
        "alg7_points": {
            "expected": {"CA-SYN-C1": 1, "EU-SYN-C1": 0},
            "derivation": "CA-SYN-C1: Effective_Date 2027-01-01 is 28 "
                          "days after the 2026-12-04 reference date, so "
                          "the phase-in rule adds 1 point; no open "
                          "items, fresh snapshot (3 days). EU-SYN-C1: "
                          "Effective_Date 2026-01-01 is in the past, no "
                          "phase-in, no open items, fresh snapshot: 0.",
            "limits": "Volatility points are a work-queue priority, "
                      "not a forecast. Algorithm 7 differentiates the "
                      "two rows by phase-in proximity; it does NOT "
                      "detect that the dates conflict — that is "
                      "algorithm 6's note, and the gap is recorded in "
                      "BENCHMARKS.md.",
        },
    },
    benchmarks=[
        {"algorithm": "6", "run_kwargs": {},
         "metrics": ["alg6_contradictory_date_notes",
                     "alg6_confirmed_conflicts",
                     "alg6_potential_conflicts"]},
        {"algorithm": "2", "run_kwargs": {"pair": "CA-EU"},
         "metrics": ["alg2_median_effective_date",
                     "alg2_median_delta_days"]},
        {"algorithm": "7", "run_kwargs": {},
         "metrics": ["alg7_points"]},
        {"algorithm": "graph-validate", "run_kwargs": {},
         "metrics": ["graph_validate_errors"]},
    ],
)


# ------------------------------------------------------ (d) outdated source
def _build_outdated_pkg_root(base_dir):
    """Materialise a synthetic package root for algorithm 9 (and 7).

    One configured source (enacted legislation, 365-day freshness
    threshold) whose only mapping row was snapshotted 2025-11-01 —
    398 days before the 2026-12-04 reference date, so it is OUTDATED.
    """
    base = Path(base_dir)
    (base / "monitoring").mkdir(parents=True, exist_ok=True)
    (base / "california-preview" / "data").mkdir(parents=True, exist_ok=True)
    config = {
        "sources": [{
            "source_id": "syn-old-statute",
            "url": "https://example.org/syn/old-statute",
            "classification": "enacted_legislation",
            "check_interval_days": 90,
        }],
        "not_seeded": [],
    }
    (base / "monitoring" / "config.json").write_text(
        json.dumps(config, indent=2), encoding="utf-8")
    import csv
    req_path = base / "california-preview" / "data" / "ca_requirements.csv"
    with open(req_path, "w", newline="", encoding="utf-8") as fh:
        w = csv.writer(fh)
        w.writerow(["Req_ID", "Framework", "Citation", "Plain_Summary",
                    "Theme", "Effective_Date", "Applies_To", "Status",
                    "Notes", "Snapshot_Date"])
        w.writerow(["CA-SYN-D1", "California", "synthetic citation",
                    "Providers must publish a safety framework.",
                    "safety framework", "2026-01-01",
                    "synthetic subjects", "In effect", "", "2025-11-01"])
    map_path = base / "california-preview" / "data" / "ca_mappings.csv"
    with open(map_path, "w", newline="", encoding="utf-8") as fh:
        w = csv.writer(fh)
        w.writerow(["Control_ID", "Req_ID", "Match_Strength", "Gap",
                    "Evidence_Examples", "Rationale", "Source_URL",
                    "Source_Type", "Date_Accessed", "Snapshot_Date",
                    "Confidence", "Reviewer", "Last_Reviewed"])
        w.writerow(["A.5.1", "CA-SYN-D1", "Partial", "",
                    "Published safety framework; framework record", "",
                    "https://example.org/syn/old-statute",
                    "Official text read", "2025-11-01", "2025-11-01",
                    "High", "", ""])
    return base


_REQS_D = [req_row("CA-SYN-D1", "CA",
                   "Providers must publish a safety framework.",
                   "safety framework", snapshot_date="2025-11-01")]
_MAPS_D = [map_row("A.5.1", "CA-SYN-D1", "Partial", "CA",
                   evidence="Published safety framework; framework record",
                   source_url="https://example.org/syn/old-statute",
                   date_accessed="2025-11-01",
                   snapshot_date="2025-11-01")]
DATASET_OUTDATED_SOURCE = Dataset(
    name="outdated-source",
    scenario="d",
    description="A mapping whose Snapshot_Date (2025-11-01) predates the "
                "reference date (2026-12-04) by 398 days — beyond the "
                "365-day freshness threshold for enacted legislation. "
                "Algorithm 9 must flag it OUTDATED; algorithm 7 must add "
                "the stale-verification point.",
    req_rows=_REQS_D, map_rows=_MAPS_D,
    ground_truth={"graph_validate_errors": _GT_GRAPH_VALIDATE,
        "alg9_source_status": {
            "expected": {"syn-old-statute": "OUTDATED"},
            "derivation": "Last checked 2025-11-01; age at 2026-12-04 "
                          "is 398 days; enacted-legislation threshold "
                          "is 365 days; 398 > 365, so status OUTDATED.",
            "limits": "OUTDATED is a freshness verdict against a "
                      "threshold, not proof the source text changed.",
        },
        "alg9_outdated_issues": {
            "expected": ["syn-old-statute"],
            "derivation": "The same age/threshold comparison appends "
                          "exactly one outdated_version issue for this "
                          "source.",
            "limits": "Only sources in the monitor config with a dated "
                      "CSV read can be judged this way; unconfigured "
                      "sources report UNKNOWN.",
        },
        "alg7_points": {
            "expected": {"CA-SYN-D1": 1},
            "derivation": "Snapshot_Date 2025-11-01 is 398 days before "
                          "the reference date; the rule adds 1 point for "
                          "last verification > 180 days ago. No open "
                          "items, no phase-in (Effective_Date "
                          "2026-01-01 is past).",
            "limits": "Work-queue priority, not a forecast.",
        },
        "alg7_factors": {
            "expected": {"CA-SYN-D1": [
                "last verification 398 days ago (>180d)"]},
            "derivation": "The single point comes from the stale-"
                          "snapshot rule; the factor string names the "
                          "398-day age.",
            "limits": "Factor strings are the algorithm's own wording.",
        },
    },
    benchmarks=[
        {"algorithm": "9",
         "run_kwargs": {"reference_date": REFERENCE_DATE},
         "metrics": ["alg9_source_status", "alg9_outdated_issues"]},
        {"algorithm": "7", "run_kwargs": {},
         "metrics": ["alg7_points", "alg7_factors"]},
        {"algorithm": "graph-validate", "run_kwargs": {},
         "metrics": ["graph_validate_errors"]},
    ],
    pkg_root_builder=_build_outdated_pkg_root,
)


# ---------------------------------------------- (e) superseded provision
def _build_superseded():
    reqs = [
        req_row("CA-SYN-E1", "CA",
                "Providers must publish a safety framework.",
                "safety framework"),
        req_row("CA-SYN-E2", "CA",
                "Providers must publish a safety framework and have it "
                "independently reviewed.",
                "safety framework"),
    ]
    maps = [
        map_row("A.5.1", "CA-SYN-E1", "Partial", "CA"),
        map_row("A.5.1", "CA-SYN-E2", "Partial", "CA"),
        map_row("A.7.5", "CA-SYN-E2", "Partial", "CA"),
    ]
    return reqs, maps


_REQS_E, _MAPS_E = _build_superseded()
DATASET_SUPERSEDED = _dataset_with_extra_edges(
    name="superseded-provision",
    scenario="e",
    description="Requirement CA-SYN-E2 supersedes CA-SYN-E1 (SUPERSEDES "
                "edge E2 -> E1). A provision change to E1 must reach E2 "
                "through that edge.",
    req_rows=_REQS_E, map_rows=_MAPS_E,
    ground_truth={"graph_validate_errors": _GT_GRAPH_VALIDATE,
        "alg4_confirmed_contains": {
            "expected": ["CA-SYN-E2"],
            "derivation": "Blast radius propagates undirected over all "
                          "edge types, so E2 is hop 1 from E1 via the "
                          "SUPERSEDES edge and lands in the CONFIRMED "
                          "(hop 1) set.",
            "limits": "CONFIRMED means structurally reached at hop 1, "
                      "not legally affected; propagate() is the "
                      "conservative re-check set.",
        },
        "alg4_confirmed_via_supersedes": {
            "expected": {"CA-SYN-E2": ["SUPERSEDES"]},
            "derivation": "The only edge between E1 and E2 is the "
                          "SUPERSEDES edge, so E2's confirmed via-edge "
                          "list is exactly [SUPERSEDES].",
            "limits": "Via-edge lists name the connecting edge type(s) "
                      "only.",
        },
        "graph_cycle_count": {
            "expected": 0,
            "derivation": "One SUPERSEDES edge, no path back: the graph "
                          "is acyclic.",
            "limits": "Cycle count over all directed edge types.",
        },
        "alg1_sole_partial": {
            "expected": ["CA-SYN-E1"],
            "derivation": "E1 has exactly one Partial control (A.5.1); "
                          "E2 has two.",
            "limits": "Structural only.",
        },
        "alg1_articulation_points": {
            "expected": ["CA-SYN-E2", "iso-A.5.1"],
            "derivation": "Removing A.5.1 disconnects E1 (its only "
                          "control). Removing E2 isolates A.7.5 (E2 is "
                          "its only neighbour). No other single removal "
                          "disconnects anything. (First hand derivation "
                          "listed only A.5.1 and missed the E2 cut; the "
                          "benchmark run exposed the error, and the "
                          "derivation was corrected — see "
                          "BENCHMARKS.md.)",
            "limits": "Articulation on the Partial-only bipartite graph.",
        },
    },
    benchmarks=[
        {"algorithm": "4",
         "run_kwargs": {"node_id": "CA-SYN-E1",
                        "change_kind": "provision"},
         "metrics": ["alg4_confirmed_contains",
                     "alg4_confirmed_via_supersedes"]},
        {"algorithm": "graph-cycles", "run_kwargs": {},
         "metrics": ["graph_cycle_count"]},
        {"algorithm": "1", "run_kwargs": {},
         "metrics": ["alg1_sole_partial", "alg1_articulation_points"]},
        {"algorithm": "graph-validate", "run_kwargs": {},
         "metrics": ["graph_validate_errors"]},
    ],
    extra_edges=[("CA-SYN-E2", "CA-SYN-E1", "SUPERSEDES",
                  {"framework": "CA"})],
    notes="Algorithm 1 does not read SUPERSEDES edges (it works on the "
          "Partial-mapping bipartite graph only), so it has no "
          "supersession metric here; that is a documented coverage gap, "
          "not a dataset error. See BENCHMARKS.md.",
)


# ---------------------------------------------- (f) circular dependency
def _build_circular():
    reqs = [
        req_row("CA-SYN-F1", "CA", "Providers must keep a risk register.",
                "risk register"),
        req_row("CA-SYN-F2", "CA", "Providers must review the risk register.",
                "risk register"),
        req_row("CA-SYN-F3", "CA", "Providers must publish the risk register.",
                "risk register"),
    ]
    maps = [
        map_row("A.5.1", "CA-SYN-F1", "Partial", "CA"),
        map_row("A.7.5", "CA-SYN-F2", "Partial", "CA"),
        map_row("A.6.1", "CA-SYN-F3", "Partial", "CA"),
    ]
    return reqs, maps


_REQS_F, _MAPS_F = _build_circular()
DATASET_CIRCULAR = _dataset_with_extra_edges(
    name="circular-dependency",
    scenario="f",
    description="A three-node SUPERSEDES cycle (F1 -> F2 -> F3 -> F1). "
                "Cycle detection must find it, and blast-radius / "
                "dependency traversal must terminate.",
    req_rows=_REQS_F, map_rows=_MAPS_F,
    ground_truth={"graph_validate_errors": _GT_GRAPH_VALIDATE,
        "graph_cycle_count": {
            "expected": 1,
            "derivation": "Exactly one directed cycle exists: "
                          "F1 -> F2 -> F3 -> F1. No other directed cycle "
                          "is present (all other edges point from "
                          "requirements to sources/frameworks/dates or "
                          "from ISO items to requirements).",
            "limits": "Cycle enumeration is capped at 500 cycles; this "
                      "graph has 1.",
        },
        "graph_cycle_members": {
            "expected": ["CA-SYN-F1", "CA-SYN-F2", "CA-SYN-F3"],
            "derivation": "The single cycle's member set is the three "
                          "requirements.",
            "limits": "Member set only; the reported rotation starts at "
                      "the smallest node id.",
        },
        "alg4_confirmed_contains": {
            "expected": ["CA-SYN-F2", "CA-SYN-F3"],
            "derivation": "Blast radius from F1 (provision) propagates "
                          "undirected over all edge types. F2 is hop 1 "
                          "via SUPERSEDES F1 -> F2; F3 is hop 1 via "
                          "SUPERSEDES F3 -> F1 (traversed backwards). "
                          "Both land in the CONFIRMED (hop 1) set — and "
                          "the run must terminate (BFS visited set), not "
                          "loop around the cycle.",
            "limits": "CONFIRMED means structurally reached at hop 1, "
                      "not legally affected.",
        },
        "alg1_sole_partial": {
            "expected": ["CA-SYN-F1", "CA-SYN-F2", "CA-SYN-F3"],
            "derivation": "Each requirement has exactly one Partial "
                          "control.",
            "limits": "Structural only; algorithm 1 does not read "
                      "SUPERSEDES edges, so the cycle is invisible to "
                      "it — it must still terminate, which the runtime "
                      "records.",
        },
    },
    benchmarks=[
        {"algorithm": "graph-cycles", "run_kwargs": {},
         "metrics": ["graph_cycle_count", "graph_cycle_members"]},
        {"algorithm": "4",
         "run_kwargs": {"node_id": "CA-SYN-F1",
                        "change_kind": "provision"},
         "metrics": ["alg4_confirmed_contains"]},
        {"algorithm": "1", "run_kwargs": {},
         "metrics": ["alg1_sole_partial"]},
        {"algorithm": "graph-validate", "run_kwargs": {},
         "metrics": ["graph_validate_errors"]},
    ],
    extra_edges=[
        ("CA-SYN-F1", "CA-SYN-F2", "SUPERSEDES", {"framework": "CA"}),
        ("CA-SYN-F2", "CA-SYN-F3", "SUPERSEDES", {"framework": "CA"}),
        ("CA-SYN-F3", "CA-SYN-F1", "SUPERSEDES", {"framework": "CA"}),
    ],
    notes="The cycle is expressed with SUPERSEDES, not DEPENDS_ON: the "
          "schema's allowed triples (graph/schema.py ALLOWED_EDGES) "
          "permit no requirement -> requirement DEPENDS_ON edge, so a "
          "DEPENDS_ON cycle between requirements would fail "
          "graph.validate(). A unit test in tests/test_benchmarks.py "
          "asserts that rejection, so the design choice is grounded, "
          "not a workaround. The benchmark tests cycle detection and "
          "termination, which is what the scenario requires.",
)


# -------------------------------------------------- (g) missing evidence
_REQS_G = [req_row("CA-SYN-G1", "CA",
                   "Providers must publish a safety framework.",
                   "safety framework")]
_MAPS_G = [map_row("A.5.1", "CA-SYN-G1", "Partial", "CA", evidence="")]
DATASET_MISSING_EVIDENCE = Dataset(
    name="missing-evidence",
    scenario="g",
    description="A Partial mapping with an empty Evidence_Examples field. "
                "Evidence-sufficiency must score it down (relevance "
                "UNKNOWN); the claim-evidence heuristic must label it "
                "inconsistent, not consistent.",
    req_rows=_REQS_G, map_rows=_MAPS_G,
    ground_truth={"graph_validate_errors": _GT_GRAPH_VALIDATE,
        "alg3_relevance_verdicts": {
            "expected": {"CA-SYN-G1": "UNKNOWN"},
            "derivation": "Algorithm 3's relevance rule returns UNKNOWN "
                          "with overlap 0.0 when there is no "
                          "Evidence_Examples text to compare against.",
            "limits": "UNKNOWN means 'cannot judge relevance', not "
                      "'mapping is wrong'.",
        },
        "alg3_relevance_overlaps": {
            "expected": {"CA-SYN-G1": 0.0},
            "derivation": "No evidence text, so the keyword overlap is "
                          "0.0 by the rule above.",
            "limits": "Overlap is a keyword heuristic, not a relevance "
                      "proof.",
        },
        "claim_evidence_labels": {
            "expected": {("CA-SYN-G1", "A.5.1"): "inconsistent"},
            "derivation": "The heuristic labels empty evidence text "
                          "'inconsistent' with reason 'empty evidence "
                          "text' — an empty field cannot evidence "
                          "anything.",
            "limits": "A flag for human review, not a proof the mapping "
                      "is wrong.",
        },
        "alg5_evidence_labels": {
            "expected": {"CA-SYN-G1": "PARTIAL"},
            "derivation": "Algorithm 5's evidence stage is the weakest "
                          "link of mapping (PARTIAL: Official text read "
                          "source VERIFIED, interpretation PARTIAL with "
                          "no open items and no expert review), "
                          "existence (VERIFIED: 1 Partial) and recency "
                          "(VERIFIED: Date_Accessed 2026-12-01, age 3d). "
                          "Empty Evidence_Examples enters none of those "
                          "three inputs, so the label is PARTIAL — "
                          "unchanged by the missing evidence. That is "
                          "recorded as a limitation, not a detection.",
            "limits": "Algorithm 5 never claims to check evidence text; "
                      "its evidence stage reuses algorithm 3 existence "
                      "and recency only.",
        },
    },
    benchmarks=[
        {"algorithm": "3",
         "run_kwargs": {"requirement": "CA-SYN-G1"},
         "metrics": ["alg3_relevance_verdicts",
                     "alg3_relevance_overlaps"]},
        {"algorithm": "claim-evidence", "run_kwargs": {},
         "metrics": ["claim_evidence_labels"]},
        {"algorithm": "5",
         "run_kwargs": {"requirement": "CA-SYN-G1"},
         "metrics": ["alg5_evidence_labels"]},
        {"algorithm": "graph-validate", "run_kwargs": {},
         "metrics": ["graph_validate_errors"]},
    ],
)


# ----------------------------------------------- (h) unsupported mapping
_REQS_H = [req_row("CA-SYN-H1", "CA",
                   "Providers must maintain a risk register and publish "
                   "an AI policy.",
                   "risk policy")]
_MAPS_H = [map_row(
    "A.5.1", "CA-SYN-H1", "Partial", "CA",
    gap="The control does not address any part of this requirement; "
        "there is no overlap between the control's scope and the duty.",
    evidence="risk register; policy document",
    rationale="No overlap found; the control is unrelated to this "
              "requirement.")]
DATASET_UNSUPPORTED_MAPPING = Dataset(
    name="unsupported-mapping",
    scenario="h",
    description="A Partial mapping whose Gap and Rationale state the "
                "control addresses nothing, contradicting its Partial "
                "strength. The row's Evidence_Examples shares keywords "
                "with the requirement on purpose, so the keyword-based "
                "checks pass it. Expected outcome: some algorithm flags "
                "the Gap/strength contradiction for review.",
    req_rows=_REQS_H, map_rows=_MAPS_H,
    ground_truth={"graph_validate_errors": _GT_GRAPH_VALIDATE,
        "claim_evidence_labels": {
            "expected": {("CA-SYN-H1", "A.5.1"): "consistent"},
            "derivation": "Key terms of the requirement: {provider, "
                          "maintain, risk, register, publish, policy} "
                          "(6). Evidence tokens {risk, register, policy, "
                          "document} share 3, overlap 3/6 = 0.5, which "
                          "meets the heuristic's >= 0.50 'consistent' "
                          "threshold. The heuristic therefore PASSES "
                          "this row — the Gap contradiction is invisible "
                          "to it.",
            "limits": "Keyword overlap is a consistency heuristic, not "
                      "a proof; it never reads Gap or Rationale.",
        },
        "alg3_relevance_verdicts": {
            "expected": {"CA-SYN-H1": "SUPPORTED"},
            "derivation": "Same 3/6 = 0.5 keyword overlap against the "
                          ">= 0.50 SUPPORTED threshold, so algorithm 3's "
                          "relevance dimension also passes the row. "
                          "Algorithm 3 never reads Gap or Rationale.",
            "limits": "Relevance is a keyword heuristic, not a "
                      "sufficiency proof.",
        },
        "alg5_mapping_labels": {
            "expected": {"CA-SYN-H1": "PARTIAL"},
            "derivation": "Source 'Official text read' (rank 1) gives "
                          "source reliability VERIFIED; interpretation "
                          "is PARTIAL (no open items, no expert review); "
                          "weakest link gives mapping label PARTIAL. The "
                          "Gap/Rationale contradiction enters no stage "
                          "of the propagation.",
            "limits": "Ordinal label only; algorithm 5 never reads Gap "
                      "or Rationale.",
        },
        "gap_contradiction_flagged": {
            "expected": True,
            "derivation": "The benchmark's expectation: at least one of "
                          "the 11 algorithms flags a Partial row whose "
                          "Gap/Rationale contradict its strength. The "
                          "expected value is True because the scenario "
                          "was built to be flagged.",
            "limits": "This metric is a coverage check over the whole "
                      "algorithm suite, not a property of any single "
                      "algorithm. In Pass 6 no algorithm in the suite "
                      "read Gap/Rationale against Match_Strength, so "
                      "the observed value was False and this benchmark "
                      "FAILED (recorded honestly in BENCHMARKS.md §5). "
                      "Pass 7 Phase 1 added the Gap/Strength "
                      "Contradiction Detector "
                      "(algorithms/contradiction.py), which reads Gap / "
                      "Rationale / Evidence_Examples / Source "
                      "references against Match_Strength; the metric "
                      "now passes because the detector flags the row. "
                      "The keyword-overlap checks (claim-evidence, "
                      "algorithm 3, algorithm 5) still pass the row — "
                      "they cannot see a Gap/strength contradiction — "
                      "so the detector is the only flagging path.",
        },
    },
    benchmarks=[
        {"algorithm": "claim-evidence", "run_kwargs": {},
         "metrics": ["claim_evidence_labels"]},
        {"algorithm": "3",
         "run_kwargs": {"requirement": "CA-SYN-H1"},
         "metrics": ["alg3_relevance_verdicts"]},
        {"algorithm": "5",
         "run_kwargs": {"requirement": "CA-SYN-H1"},
         "metrics": ["alg5_mapping_labels"]},
        {"algorithm": "gap-contradiction", "run_kwargs": {},
         "metrics": ["gap_contradiction_flagged"]},
        {"algorithm": "graph-validate", "run_kwargs": {},
         "metrics": ["graph_validate_errors"]},
    ],
)


# ------------------------------------------------- (i) large-graph change
def _build_large_graph(n_req, mappings_per_req, tag):
    """Deterministic large synthetic graph for runtime scaling.

    69 ISO items (31 clause + 38 Annex A); each requirement maps to
    ``mappings_per_req`` distinct controls by a fixed stride-7 pattern
    (gcd(7, 69) = 1, so the picks are distinct). No EVIDENCED_BY edges:
    this fixture measures traversal/centrality scaling, not a replica
    workload; the omission is stated in benchmarks/README.md.
    """
    controls = ["C%02d" % i for i in range(1, 32)] + \
               ["A.%02d" % i for i in range(1, 39)]
    reqs, maps = [], []
    dates = ["2026-0%d-01" % m for m in range(1, 10)] + ["2026-10-01"]
    sources = [SYN_SOURCE_URL] + [
        "https://example.org/syn/large-%d" % i for i in range(1, 5)]
    for i in range(n_req):
        rid = "LG-%s-R%04d" % (tag, i)
        reqs.append(req_row(rid, "CA",
                            "Synthetic requirement %d for runtime scaling "
                            "measurement." % i,
                            "scaling",
                            effective_date=dates[i % len(dates)]))
        for k in range(mappings_per_req):
            ctrl = controls[(i + 7 * k) % len(controls)]
            maps.append(map_row(ctrl, rid, "Partial", "CA",
                                evidence="scaling record; scaling log",
                                source_url=sources[i % len(sources)]))
    return reqs, maps


def _large_graph_dataset(tag, n_req, mappings_per_req, ratio_label):
    reqs, maps = _build_large_graph(n_req, mappings_per_req, tag)
    # Exact edge count by construction: per requirement, m mapping edges
    # + 5 structural edges (DERIVED_FROM framework, DERIVED_FROM
    # obligation, APPLIES_FROM, DEPENDS_ON, SUPPORTS); plus 1 framework
    # -> jurisdiction edge and 5 source_version -> source edges.
    total_edges = n_req * (mappings_per_req + 5) + 6
    return Dataset(
        name="large-graph-%s" % tag,
        scenario="i",
        description="Synthetic graph at ~%s the real graph's edge count "
                    "(%d edges vs 1,887 real) to measure runtime "
                    "scaling. Ground truth is the runtime curve, not a "
                    "correctness value." % (ratio_label, total_edges),
        req_rows=reqs, map_rows=maps,
        ground_truth={"graph_validate_errors": _GT_GRAPH_VALIDATE,
            "graph_total_edges": {
                "expected": total_edges,
                "derivation": "%d requirements x (%d mappings + 5 "
                              "structural edges) + 6 fixed edges = %d."
                              % (n_req, mappings_per_req, total_edges),
                "limits": "Edge count by construction; the mix differs "
                          "from the real graph (no EVIDENCED_BY edges).",
            },
            "graph_cycle_count": {
                "expected": 0,
                "derivation": "All edges point requirement -> "
                              "framework/obligation/date/source, "
                              "source_version -> requirement/source, or "
                              "ISO item -> requirement: no directed cycle "
                              "can form.",
                "limits": "Cycle count over all directed edge types.",
            },
            "alg1_bipartite_partial_edges": {
                "expected": n_req * mappings_per_req,
                "derivation": "%d requirements x %d Partial mappings "
                              "each." % (n_req, mappings_per_req),
                "limits": "Count of Partial mapping edges read by "
                          "algorithm 1.",
            },
            "runtime_within_budget": {
                "expected": 120,
                "derivation": "The completion budget is 120 seconds per "
                              "algorithm run. The metric passes when the "
                              "run's wall-clock seconds are <= 120; the "
                              "recorded seconds are the measurement, not "
                              "a performance claim.",
                "limits": "Wall-clock seconds are machine-dependent and "
                          "vary run to run; the curve across sizes is "
                          "the signal, not any single number.",
            },
        },
        benchmarks=[
            {"algorithm": "1", "run_kwargs": {},
             "metrics": ["alg1_bipartite_partial_edges",
                         "runtime_within_budget"]},
            {"algorithm": "4",
             "run_kwargs": {"node_id": "LG-%s-R0000" % tag,
                            "change_kind": "provision"},
             "metrics": ["runtime_within_budget"]},
            {"algorithm": "graph-cycles", "run_kwargs": {},
             "metrics": ["graph_cycle_count"]},
            {"algorithm": "graph-validate", "run_kwargs": {},
             "metrics": ["graph_validate_errors",
                         "graph_total_edges"]},
        ],
    )


DATASET_LARGE_1X = _large_graph_dataset("1x", 100, 14, "1x")
DATASET_LARGE_3X = _large_graph_dataset("3x", 200, 23, "3x")
DATASET_LARGE_10X = _large_graph_dataset("10x", 400, 42, "10x")


# ------------------------------------------------------- (adv) empty graph
DATASET_EMPTY = Dataset(
    name="empty-graph",
    scenario="adv",
    description="Adversarial case: an empty graph (no nodes, no edges) "
                "and no rows. The harness must never report a PASS on "
                "empty input; every metric is INCONCLUSIVE.",
    req_rows=[], map_rows=[],
    ground_truth={"graph_validate_errors": _GT_GRAPH_VALIDATE,
        "alg1_sole_partial": {
            "expected": [],
            "derivation": "No requirements exist, so no requirement can "
                          "have exactly one Partial control. This value "
                          "is never evaluated: the empty dataset is "
                          "INCONCLUSIVE by rule before any metric runs.",
            "limits": "Stated only so the dataset's benchmark contract "
                      "is complete; the harness short-circuits empty "
                      "datasets.",
        },
        "empty_input_never_passes": {
            "expected": "INCONCLUSIVE",
            "derivation": "With no input there is no signal; any "
                          "metric that would trivially pass is vacuous, "
                          "so the harness marks the benchmark "
                          "INCONCLUSIVE instead of PASS.",
            "limits": "This is a harness rule, not an algorithm "
                      "property.",
        },
    },
    benchmarks=[
        {"algorithm": "1", "run_kwargs": {},
         "metrics": ["alg1_sole_partial"]},
        {"algorithm": "graph-validate", "run_kwargs": {},
         "metrics": ["graph_validate_errors"]},
    ],
)


DATASETS = {
    "identical-frameworks": DATASET_IDENTICAL,
    "overlapping-frameworks": DATASET_OVERLAPPING,
    "conflicting-dates": DATASET_CONFLICTING_DATES,
    "outdated-source": DATASET_OUTDATED_SOURCE,
    "superseded-provision": DATASET_SUPERSEDED,
    "circular-dependency": DATASET_CIRCULAR,
    "missing-evidence": DATASET_MISSING_EVIDENCE,
    "unsupported-mapping": DATASET_UNSUPPORTED_MAPPING,
    "large-graph-1x": DATASET_LARGE_1X,
    "large-graph-3x": DATASET_LARGE_3X,
    "large-graph-10x": DATASET_LARGE_10X,
    "empty-graph": DATASET_EMPTY,
}


def get_dataset(name):
    """Return the dataset named ``name`` or raise KeyError."""
    return DATASETS[name]


def list_datasets():
    """Dataset names in scenario order."""
    return list(DATASETS)
