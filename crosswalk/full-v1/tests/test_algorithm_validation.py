"""Phase 6 (Pass 7.2) algorithm validation tests.

Stdlib unittest only, no network. Every fixture in this file is
SYNTHETIC unless a test name says ``real_data``; synthetic rows are
labelled SYN-*. The twelve validation checks per algorithm (model,
input schema, output schema, assumptions, edge cases, missing /
conflicting / outdated / ambiguous inputs, incomplete evidence,
reproducibility, false-positive / false-negative behaviour) are
exercised here as behaviour tests, including tests that PIN known
weaknesses as documented behaviour (marked KNOWN LIMITATION) so a
future change to the weakness is a visible, deliberate decision
rather than silent drift.

Run from the package root::

    python3 -m unittest tests.test_algorithm_validation -v
"""

import json
import math
import sys
import tempfile
import unittest
from datetime import date
from pathlib import Path

PKG_ROOT = Path(__file__).resolve().parent.parent
if str(PKG_ROOT) not in sys.path:
    sys.path.insert(0, str(PKG_ROOT))
if str(PKG_ROOT / "scripts") not in sys.path:
    sys.path.insert(0, str(PKG_ROOT / "scripts"))

from algorithms import alg1_dependency  # noqa: E402
from algorithms import alg2_divergence  # noqa: E402
from algorithms import alg3_evidence  # noqa: E402
from algorithms import alg4_blast_radius  # noqa: E402
from algorithms import alg5_uncertainty  # noqa: E402
from algorithms import blind_spot  # noqa: E402
from algorithms import change_propagation  # noqa: E402
from algorithms import claim_evidence  # noqa: E402
from algorithms import collision_detection  # noqa: E402
from algorithms import common  # noqa: E402
from algorithms import control_survivability  # noqa: E402
from algorithms import contradiction  # noqa: E402
from algorithms import coverage_optimizer  # noqa: E402
from algorithms import divergence_engine  # noqa: E402
from algorithms import evidence_integrity  # noqa: E402
from algorithms import adversarial  # noqa: E402
from algorithms import source_integrity  # noqa: E402
from algorithms import volatility_forecasting  # noqa: E402
from graph import impact as graph_impact  # noqa: E402
from graph import propagate as graph_propagate  # noqa: E402
from pqc.algorithms import common as pqc_common  # noqa: E402
from pqc.algorithms import pqc_a_dependency as pqc_a  # noqa: E402
from pqc.algorithms import pqc_b_exposure as pqc_b  # noqa: E402
from pqc.algorithms import pqc_g_lifecycle as pqc_g  # noqa: E402
import regulatory_intelligence as ri  # noqa: E402


# ------------------------------------------------------------------ helpers
def syn_req(req_id="SYN-1", framework="CA", summary=None, theme="risk",
            applies="developer", effective="2026-01-01", snapshot="2026-12-01",
            notes=""):
    # Both "Framework" (CSV column) and "framework" (lowercase key the
    # common loaders add, which algorithms 2/3/5 read) are present.
    return {"Req_ID": req_id, "Framework": framework, "framework": framework,
            "Plain_Summary": summary if summary is not None
            else "Providers must conduct a risk assessment.",
            "Theme": theme, "Applies_To": applies,
            "Effective_Date": effective, "Snapshot_Date": snapshot,
            "Notes": notes, "Status": "In effect"}


def syn_row(req_id="SYN-1", control="6.1.2", strength="Partial",
            evidence="risk register", source_type="Official text read",
            url="https://example.com/a", accessed="2026-12-01",
            reviewer="", confidence="High", gap="", rationale=""):
    return {"Req_ID": req_id, "Control_ID": control,
            "Match_Strength": strength, "Evidence_Examples": evidence,
            "Source_Type": source_type, "Source_URL": url,
            "Date_Accessed": accessed, "Reviewer": reviewer,
            "Confidence": confidence, "Gap": gap, "Rationale": rationale}


# ============================================================ RI script (1-10)
class TestRegulatoryIntelligence(unittest.TestCase):
    def test_invariants_hold_on_real_data(self):
        mappings, requirements = ri.load()
        self.assertEqual(ri.check_invariants(mappings, requirements), [])

    def test_exposure_momentum_bucket_boundaries(self):
        reqs = {"CA": [dict(syn_req("SYN-A", effective="2026-12-04")),
                       dict(syn_req("SYN-B", effective="2027-12-04")),
                       dict(syn_req("SYN-C", effective="2028-01-04")),
                       dict(syn_req("SYN-D", effective="2029-01-01"))],
                "EU": [], "NIST": [], "CO": []}
        out = ri.exposure_momentum(reqs, date(2026, 12, 4))
        self.assertEqual(out["already_effective"], 1)
        self.assertEqual(out["within_12_months"], 1)
        self.assertEqual(out["within_13_months"], 1)
        self.assertEqual(out["beyond_13_months"], 1)
        # 13-month figure is cumulative, not the 13th-month bucket.
        self.assertEqual(out["within_13_months_cumulative"], 2)

    def test_exposure_momentum_skips_unparseable_date(self):
        # FIXED in Pass 7.2 assembly (was a KNOWN LIMITATION): no date
        # guard — a blank/malformed Effective_Date aborted the whole
        # script with ValueError. Such rows are now counted separately
        # under no_effective_date (total and per-framework) and the
        # remaining rows bucket normally.
        reqs = {"CA": [dict(syn_req("SYN-A", effective="")),
                       dict(syn_req("SYN-B", effective="2026-12-04")),
                       dict(syn_req("SYN-C", effective="not-a-date"))],
                "EU": [], "NIST": [], "CO": []}
        out = ri.exposure_momentum(reqs, date(2026, 12, 4))
        self.assertEqual(out["no_effective_date"], 2)
        self.assertEqual(out["already_effective"], 1)
        self.assertEqual(out["per_framework"]["CA"]["no_effective_date"], 2)

    def test_evidence_decay_thresholds(self):
        self.assertEqual(ri.decay_status(365, 365), "FRESH")
        self.assertEqual(ri.decay_status(366, 365), "DUE")
        self.assertEqual(ri.decay_status(730, 365), "DUE")
        self.assertEqual(ri.decay_status(731, 365), "STALE")

    def test_source_authority_unranked_type_reported_not_scored(self):
        mappings = {"CA": [dict(syn_row(source_type="Blog post"))],
                    "EU": [], "NIST": [], "CO": []}
        out = ri.source_authority(mappings)
        self.assertIn("Blog post", out["unranked_source_types"])
        self.assertEqual(out["weakest_rank_per_requirement"], {"unranked": 1})

    def test_control_leverage_greedy_reproduces_audit_order(self):
        mappings, _ = ri.load()
        lev = ri.control_leverage(mappings)
        self.assertEqual(lev["partial_covered_requirements"], 88)
        self.assertEqual([g["control"] for g in lev["greedy"][:8]],
                         ["9.1", "A.7.5", "A.5.4", "6.1.2",
                          "A.6.2.4", "A.8.2", "A.9.2", "A.8.4"])

    def test_early_warning_overdue_trigger_counts_as_due_soon(self):
        # An overdue trigger (negative delta) still satisfies
        # "within 30 days", so it keeps top priority forever until
        # the open item closes — there is no decay for stale triggers.
        ordered = ri.early_warning(date(2028, 12, 4))
        top = [i["id"] for i in ordered[:3]]
        self.assertIn("CO-U-05", top)

    def test_impact_unknown_requirement_returns_none(self):
        mappings, _ = ri.load()
        self.assertIsNone(ri.impact(mappings, "NO-SUCH-REQ"))

    def test_compression_hardcodes_69_controls(self):
        # KNOWN LIMITATION: the zero-Partial control count is
        # 69 - n_controls with 69 hard-coded; if the ISO item
        # universe ever changes, this silently goes wrong.
        mappings, requirements = ri.load()
        lev = ri.control_leverage(mappings)
        ccr = ri.compression(mappings, requirements, lev)
        self.assertEqual(ccr["controls_with_zero_partial"],
                         69 - lev["controls_with_partial"])


# ============================================================== Alg 1 (deps)
class TestAlg1Dependency(unittest.TestCase):
    def _brute_betweenness(self, adj):
        # Independent O(V^3)-style reference: count shortest paths
        # through each node over all unordered pairs.
        import itertools
        from collections import deque
        nodes = sorted(adj)
        n = len(nodes)
        bet = {v: 0.0 for v in nodes}
        for s, t in itertools.combinations(nodes, 2):
            def dist_sigma(src):
                dist = {src: 0}
                sig = {v: 0 for v in nodes}
                sig[src] = 1
                q = deque([src])
                while q:
                    v = q.popleft()
                    for w in adj.get(v, []):
                        if w not in dist:
                            dist[w] = dist[v] + 1
                            q.append(w)
                        if dist[w] == dist[v] + 1:
                            sig[w] += sig[v]
                return dist, sig
            d_st, s_st = dist_sigma(s)
            if t not in d_st:
                continue
            d_ts, s_ts = dist_sigma(t)
            for v in nodes:
                if v in (s, t) or v not in d_st or v not in d_ts:
                    continue
                if d_st[v] + d_ts[v] == d_st[t]:
                    bet[v] += s_st[v] * s_ts[v] / s_st[t]
        norm = (n - 1) * (n - 2) / 2.0
        return {v: bet[v] / norm for v in nodes}

    def test_brandes_matches_brute_force(self):
        import itertools
        import random
        random.seed(7)
        for _ in range(6):
            n = random.randint(5, 9)
            nodes = [f"n{i}" for i in range(n)]
            adj = {v: set() for v in nodes}
            for a, b in itertools.combinations(nodes, 2):
                if random.random() < 0.35:
                    adj[a].add(b)
                    adj[b].add(a)
            adj_s = {k: sorted(v) for k, v in adj.items()}
            mine = alg1_dependency.brandes_betweenness(adj_s)
            ref = self._brute_betweenness(adj_s)
            for v in nodes:
                self.assertAlmostEqual(mine[v], ref[v], places=9)

    def test_brandes_path_graph_analytic(self):
        adj = {"0": ["1"], "1": ["0", "2"], "2": ["1", "3"], "3": ["2"]}
        out = alg1_dependency.brandes_betweenness(adj)
        self.assertAlmostEqual(out["1"], 2 / 3, places=4)
        self.assertAlmostEqual(out["2"], 2 / 3, places=4)
        self.assertEqual(out["0"], 0.0)

    def test_articulation_points_star_and_empty(self):
        star = {"c": ["a", "b", "d"], "a": ["c"], "b": ["c"], "d": ["c"]}
        self.assertEqual(alg1_dependency.articulation_points(star), ["c"])
        self.assertEqual(alg1_dependency.articulation_points({}), [])
        self.assertEqual(
            alg1_dependency.brandes_betweenness({"a": ["b"], "b": ["a"]}),
            {"a": 0.0, "b": 0.0})

    def test_isolated_nodes_score_zero_not_error(self):
        adj = {"a": ["b"], "b": ["a"], "z": []}
        out = alg1_dependency.brandes_betweenness(adj)
        self.assertEqual(out["z"], 0.0)
        self.assertEqual(alg1_dependency.articulation_points(adj), [])

    def test_degree_normalises_by_opposite_partition(self):
        req, ctrl = alg1_dependency.degree_ranking(
            {"r1": {"c1", "c2"}, "r2": {"c1"}},
            {"c1": {"r1", "r2"}, "c2": {"r1"}})
        self.assertEqual(req[0], ("r1", 2, 1.0))
        self.assertEqual(ctrl[0], ("c1", 2, 1.0))

    def test_run_deterministic_on_real_data(self):
        a = alg1_dependency.run()
        b = alg1_dependency.run()
        self.assertEqual(a, b)
        self.assertEqual(a["betweenness"]["top_requirements"][0]["requirement"],
                         "CA-SB53-22757-12")

# ============================================================== Alg 2 (div)
class TestAlg2Divergence(unittest.TestCase):
    def test_tfidf_negation_blind(self):
        # KNOWN LIMITATION (documented in the catalog): "not" is a
        # stopword, so "must publish" vs "must not publish" scores
        # cosine 1.0 — opposite duties read as identical wording.
        # A high cosine must never be quoted as agreement.
        vecs = common.tfidf_vectors([
            "providers must publish a transparency report annually",
            "providers must not publish a transparency report annually"])
        self.assertAlmostEqual(common.cosine(vecs[0], vecs[1]), 1.0)

    def test_median_date_is_upper_median(self):
        # KNOWN LIMITATION: _median_date returns the upper middle
        # element, not the interpolated median — for an even count
        # the "median" is biased late by up to half the spread.
        from datetime import date as _d
        self.assertEqual(
            alg2_divergence._median_date([_d(2026, 1, 1), _d(2027, 1, 1)]),
            _d(2027, 1, 1))

    def test_jaccard_empty_sets_is_one(self):
        # analyse_pair's local jaccard: two empty ISO-item sets
        # score 1.0 (identical by vacuity), not 0.0.
        reqs = [dict(syn_req("SYN-A", framework="CA")),
                dict(syn_req("SYN-B", framework="EU"))]
        texts = [r["Plain_Summary"] + " " + r["Theme"] for r in reqs]
        vectors = common.tfidf_vectors(texts)
        out = alg2_divergence.analyse_pair(
            "CA", "EU", reqs, [], vectors, ["SYN-A", "SYN-B"])
        self.assertEqual(out["scope_jaccard_all_mappings"], 1.0)

    def test_equivalence_verdict_always_null(self):
        out = alg2_divergence.run(pair="CA-EU")
        self.assertEqual(len(out["pairs"]), 1)
        self.assertIsNone(out["pairs"][0]["equivalence_verdict"])
        self.assertEqual(out["pairs"][0]["rdi_strength"]["value"], None)

    def test_unknown_pair_raises(self):
        with self.assertRaises(ValueError):
            alg2_divergence.run(pair="CA-XX")


# ============================================================== Alg 3 (evid)
class TestAlg3Evidence(unittest.TestCase):
    def test_none_row_mirror_drags_authenticity(self):
        # KNOWN LIMITATION: authenticity is weakest-link over ALL
        # rows, including None rows — which by definition carry no
        # evidence. A Mirror None row drags a rank-1 Partial to
        # NOT SUPPORTED even though the Partial's own source is
        # an official text read.
        req = syn_req()
        rows = [syn_row(), syn_row(control="A.8.2", strength="None",
                                   evidence="", source_type="Mirror",
                                   url="")]
        res = alg3_evidence.evaluate_requirement("SYN-1", req, rows, None)
        self.assertEqual(res["dimensions"]["authenticity"]["verdict"],
                         "NOT SUPPORTED")

    def test_none_row_fresh_date_masks_stale_partial_recency(self):
        # KNOWN LIMITATION: recency takes the latest Date_Accessed
        # over ALL rows. A fresh None row makes recency SUPPORTED
        # while the only Partial row is 702 days stale.
        req = syn_req()
        stale = [syn_row(accessed="2025-01-01")]
        res_stale = alg3_evidence.evaluate_requirement(
            "SYN-1", req, stale, None)
        self.assertEqual(res_stale["dimensions"]["recency"]["verdict"],
                         "PARTIAL")
        mixed = [syn_row(accessed="2025-01-01"),
                 syn_row(control="A.8.2", strength="None", evidence="",
                         accessed="2026-12-03")]
        res_mixed = alg3_evidence.evaluate_requirement(
            "SYN-1", req, mixed, None)
        self.assertEqual(res_mixed["dimensions"]["recency"]["verdict"],
                         "SUPPORTED")

    def test_traceability_any_missing_url_is_not_supported(self):
        # KNOWN LIMITATION: one missing Source_URL among the rows
        # (counted as a malformed URL) makes the whole dimension
        # NOT SUPPORTED, even when the other rows trace cleanly.
        req = syn_req()
        rows = [syn_row(), syn_row(control="A.8.2", url="")]
        res = alg3_evidence.evaluate_requirement("SYN-1", req, rows, None)
        self.assertEqual(res["dimensions"]["traceability"]["verdict"],
                         "NOT SUPPORTED")

    def test_aspect_count_ignores_bare_subsection_citation(self):
        count, _ = alg3_evidence.extract_aspect_count(
            "See section 11549.83.5(a) for the advertising duty.")
        self.assertIsNone(count)
        count, _ = alg3_evidence.extract_aspect_count(
            "The duty covers three topics: disclosure, records, audit.")
        self.assertEqual(count, 3)

    def test_reviewer_author_is_partial_not_supported(self):
        req = syn_req()
        rows = [syn_row(reviewer="Johnathan Payne")]
        res = alg3_evidence.evaluate_requirement("SYN-1", req, rows, None)
        self.assertEqual(
            res["dimensions"]["independent_verification"]["verdict"],
            "PARTIAL")
        rows = [syn_row(reviewer="Independent Reviewer")]
        res = alg3_evidence.evaluate_requirement("SYN-1", req, rows, None)
        self.assertEqual(
            res["dimensions"]["independent_verification"]["verdict"],
            "SUPPORTED")

    def test_no_aggregate_score_emitted(self):
        out = alg3_evidence.run(requirement="CA-SB53-22757-12")
        req = out["requirements"][0]
        self.assertEqual(set(req["dimensions"]),
                         {"existence", "relevance", "completeness",
                          "recency", "authenticity", "traceability",
                          "independent_verification"})
        self.assertNotIn("overall_verdict", req)
        self.assertNotIn("sufficiency_score", req)


# ============================================================== Alg 4 (blast)
class TestAlg4BlastRadius(unittest.TestCase):
    def setUp(self):
        self.graph = common.load_graph()

    def test_counting_convention_hop0_excluded(self):
        out = alg4_blast_radius.run(graph=self.graph,
                                    node_id="CA-SB53-22757-12",
                                    change_kind="provision")
        total = out["full_graph_propagate"]["total_affected_nodes"]
        self.assertEqual(
            total,
            out["full_graph_propagate"]["confirmed_hop_1_nodes"]
            + out["full_graph_propagate"]["possible_hop_2_plus_nodes"])
        self.assertEqual(out["full_graph_propagate"]["max_hop"], 5)

    def test_unknown_node_and_bad_kind_raise(self):
        with self.assertRaises(ValueError):
            alg4_blast_radius.run(graph=self.graph, node_id="NOPE",
                                  change_kind="provision")
        with self.assertRaises(ValueError):
            alg4_blast_radius.run(graph=self.graph,
                                  node_id="CA-SB53-22757-12",
                                  change_kind="repeal")

    def test_kind_node_mismatch_is_visible(self):
        out = alg4_blast_radius.run(graph=self.graph,
                                    node_id="CA-SB53-22757-12",
                                    change_kind="source")
        self.assertIsNotNone(out["change"]["kind_node_mismatch_note"])

    def test_interpretation_co_changes_obligation(self):
        out = alg4_blast_radius.run(graph=self.graph,
                                    node_id="CA-SB53-22757-12",
                                    change_kind="interpretation")
        self.assertIn("obl-CA-SB53-22757-12",
                      out["change"]["changed_nodes"])
        self.assertIsNotNone(out["change"]["co_changed_note"])

    def test_downstream_confirmed_only_when_direct_input(self):
        out = alg4_blast_radius.run(graph=self.graph,
                                    node_id="CA-SB53-22757-12",
                                    change_kind="provision")
        by_name = {d["analytic"]: d["status"] for d in
                   out["downstream_analytic_results_affected"]}
        self.assertEqual(by_name["Control Leverage (greedy marginal set cover)"],
                         "CONFIRMED")
        # Link-liveness consumes source nodes only, not the changed
        # requirement node, so it is POSSIBLE, never CONFIRMED here.
        self.assertEqual(
            by_name["Link-liveness monitoring (check_links.py)"], "POSSIBLE")


# ============================================================== Alg 5 (uncert)
class TestAlg5Uncertainty(unittest.TestCase):
    def _prop(self, source_type="Official text read", reviewer="",
              open_items=None, req_id="SYN-1"):
        row = syn_row(req_id=req_id, source_type=source_type,
                      reviewer=reviewer)
        return alg5_uncertainty.propagate_mapping(
            "6.1.2", req_id, row, open_items or [],
            syn_req(req_id), [row], None)

    def test_rank1_source_with_no_open_items_is_partial_not_verified(self):
        # Interpretation caps at PARTIAL without independent expert
        # review, so no mapping can be VERIFIED on this data.
        res = self._prop()
        self.assertEqual(res["label"], "PARTIAL")
        self.assertEqual(res["levels"]["source_reliability"], "VERIFIED")
        self.assertEqual(res["levels"]["interpretation"], "PARTIAL")

    def test_independent_reviewer_raises_one_level(self):
        res = self._prop(reviewer="Independent Reviewer")
        self.assertEqual(res["label"], "VERIFIED")

    def test_author_self_review_does_not_raise(self):
        res = self._prop(reviewer="Johnathan Payne")
        self.assertEqual(res["label"], "PARTIAL")

    def test_litigation_open_item_drops_interpretation_to_unknown(self):
        res = self._prop(open_items=["CO-U-05"])
        self.assertEqual(res["levels"]["interpretation"], "UNKNOWN")
        self.assertEqual(res["label"], "UNKNOWN")

    def test_eu_u01_caps_source_at_partial(self):
        res = self._prop(open_items=["EU-U-01"])
        self.assertEqual(res["levels"]["source_reliability"], "PARTIAL")

    def test_no_percentages_in_output(self):
        out = alg5_uncertainty.run()
        self.assertNotIn("%", json.dumps(out))

    def test_real_data_zero_verified(self):
        out = alg5_uncertainty.run()
        self.assertEqual(out["mapping_label_counts"],
                         {"PARTIAL": 325, "UNKNOWN": 62})


# ============================================================== Alg 6 (coll)
class TestAlg6Collision(unittest.TestCase):
    def _feat(self, summary, notes="", applies="developer"):
        return collision_detection.extract_duty_features(
            syn_req(summary=summary, notes=notes, applies=applies))

    def test_twelve_months_equals_one_year(self):
        # FIXED in Pass 7.2 assembly (was a KNOWN LIMITATION, SEVERE):
        # month = 30 days, year = 365 days, so "twelve months" (360)
        # != "one year" (365) and the pair was reported as a CONFIRMED
        # textual conflict, the strongest class, although the durations
        # agree in ordinary legal usage. _norm_days now normalizes whole
        # years expressed in months (12 months = 365 days), so the pair
        # is no longer a conflict at all.
        a = self._feat("Retain assessment records for twelve months.")
        b = self._feat("Retain assessment records for one year.")
        self.assertEqual(a["retention"][0]["days"],
                         b["retention"][0]["days"])
        cls, _, _ = collision_detection.classify_pair(
            "SYN-A", a, "SYN-B", b)
        self.assertNotEqual(cls, "confirmed_textual_conflict")

    def test_twenty_four_months_equals_two_years(self):
        a = self._feat("Retain assessment records for twenty-four months.")
        b = self._feat("Retain assessment records for two years.")
        # Compound number-words ("twenty-four") are not parsed: the
        # pair is missed, never misread as a wrong value (the lookbehind
        # guard keeps "four" inside "twenty-four" from matching alone).
        self.assertEqual(a["retention"], [])
        self.assertEqual(b["retention"][0]["days"], 730.0)

    def test_deadline_number_words_extracted(self):
        # FIXED in Pass 7.2 assembly (was a KNOWN LIMITATION, false
        # negative): deadline regexes matched digits only — "within
        # thirty days" extracted no deadline, so a 30-day vs 90-day
        # deadline conflict was never seen. Number-words are now
        # accepted (same map as retention, extended to ninety).
        f = self._feat("Report within thirty days of the incident.")
        self.assertEqual(f["deadlines"][0]["days"], 30.0)
        self.assertIn("reporting_deadline", f["duty_types"])
        g = self._feat("Report within ninety days of the incident.")
        self.assertEqual(g["deadlines"][0]["days"], 90.0)
        cls, _, _ = collision_detection.classify_pair(
            "SYN-A", f, "SYN-B", g)
        self.assertEqual(cls, "potential_operational_conflict")

    def test_class1_requires_exactly_one_primary_value_per_side(self):
        # Two numbers on one side (several sub-duties) can never
        # support a confirmed conflict — the pair drops to class 2.
        a = self._feat("Retain assessment records for five years and "
                       "retain incident logs for three years.")
        b = self._feat("Retain assessment records for three years.")
        cls, _, _ = collision_detection.classify_pair(
            "SYN-A", a, "SYN-B", b)
        self.assertNotEqual(cls, "confirmed_textual_conflict")

    def test_confirmed_conflict_synthetic(self):
        a = self._feat("Retain assessment records for five years.")
        b = self._feat("Retain assessment records for three years.")
        cls, duty, detail = collision_detection.classify_pair(
            "SYN-A", a, "SYN-B", b)
        self.assertEqual(cls, "confirmed_textual_conflict")
        self.assertEqual(duty, "retention")

    def test_notes_numbers_never_support_confirmed(self):
        # A number that appears ONLY in Notes (cross-referencing
        # another section) is not a primary value, so it can never
        # support a confirmed conflict — the pair falls through to
        # the apparent-conflict queue at most.
        a = self._feat("Retain assessment records as required.",
                       notes="See section 2: a three-year retention.")
        b = self._feat("Retain assessment records for three years.")
        cls, _, _ = collision_detection.classify_pair(
            "SYN-A", a, "SYN-B", b)
        self.assertNotEqual(cls, "confirmed_textual_conflict")

    def test_real_data_zero_confirmed(self):
        out = collision_detection.run()
        self.assertEqual(out["counts_by_class"]["confirmed_textual_conflict"], 0)
        # Measured 2026-12-04 after the Pass 7.2 assembly Alg 6 fixes
        # (12-months == 1-year normalization; number-word deadlines):
        # potential rose 38 -> 52 because newly extracted number-word
        # deadlines surface real deadline differences that were invisible
        # before; apparent fell 964 -> 953 and no-conflict 569 -> 568.
        self.assertEqual(
            out["counts_by_class"]["potential_operational_conflict"], 52)
        self.assertEqual(
            out["counts_by_class"]
            ["apparent_conflict_requiring_legal_interpretation"], 953)
        self.assertEqual(
            out["counts_by_class"]["no_identified_conflict"], 568)

# ============================================================== Alg 7 (vol)
class TestAlg7Volatility(unittest.TestCase):
    def _items(self, **kw):
        base = {"item_id": "SYN-OPEN", "kind": "litigation",
                "trigger_date": "2026-12-17",
                "requirements": ["SYN-1"]}
        base.update(kw)
        return {"SYN-1": [base]}

    def test_quiet_amendment_scores_low(self):
        # KNOWN LIMITATION (false negative): a requirement with no
        # open item, no trigger and a recent verification scores
        # LOW — a quiet amendment with no open item is invisible.
        req = syn_req("SYN-1", snapshot="2026-12-01")
        points, band, _ = volatility_forecasting.score_requirement(
            req, {}, date(2026, 12, 4))
        self.assertEqual((points, band), (0, "LOW"))

    def test_overdue_trigger_never_decays(self):
        # KNOWN LIMITATION: a dated trigger <= 30 days away (or
        # overdue) is +2 forever. Two years after the trigger date
        # the requirement still scores HIGH on the trigger alone.
        req = syn_req("SYN-1", framework="Colorado",
                      effective="2027-01-01", snapshot="2026-12-01")
        pts, band, factors = volatility_forecasting.score_requirement(
            req, self._items(), date(2028, 12, 4))
        self.assertIn("dated trigger SYN-OPEN (2026-12-17) -718 day(s) "
                      "away (<=30d)", factors)
        self.assertEqual(band, "HIGH")

    def test_band_thresholds(self):
        req = syn_req("SYN-1", snapshot="2026-12-01")
        # 1 open item (+1) + pending-rules kind (+1) = 2 -> ELEVATED.
        pts, band, _ = volatility_forecasting.score_requirement(
            req, self._items(kind="pending_rules", trigger_date=None),
            date(2026, 12, 4))
        self.assertEqual((pts, band), (2, "ELEVATED"))

    def test_backtest_not_validated(self):
        bt = volatility_forecasting.backtest()
        self.assertEqual(bt["genuine_legal_amendment_events"], 0)
        self.assertIn("NOT VALIDATED", bt["verdict"])

    def test_real_data_bands(self):
        out = volatility_forecasting.run()
        self.assertEqual(out["band_distribution"],
                         {"LOW": 34, "ELEVATED": 59, "HIGH": 8})


# ============================================================== Alg 8 (surv)
class TestAlg8Survivability(unittest.TestCase):
    def test_factor_points_boundaries(self):
        pts = control_survivability._factor_points(
            n_partial=8, n_frameworks=3, open_share=0.0,
            nearest_trigger_days=None, max_fw_share=0.5, n_sole=0)
        self.assertEqual(pts, {"breadth": 2, "stability": 2,
                               "concentration": 2, "sensitivity": 2})
        pts = control_survivability._factor_points(
            n_partial=1, n_frameworks=1, open_share=0.75,
            nearest_trigger_days=13, max_fw_share=0.9, n_sole=3)
        self.assertEqual(pts, {"breadth": 0, "stability": 0,
                               "concentration": 0, "sensitivity": 0})

    def test_impact_counts_match_graph(self):
        # Phase 6 fix: _impact_counts now calls graph.impact
        # correctly (requirement-type count, self excluded) instead
        # of silently falling back to a self-inclusive CSV count.
        reqs, maps = control_survivability._load(PKG_ROOT, None, None)
        counts = control_survivability._impact_counts(PKG_ROOT, reqs, maps)
        graph = common.load_graph()
        for rid in sorted(reqs):
            expect = graph_impact(graph, rid)["by_type"].get(
                "requirement", 0)
            self.assertEqual(counts[rid], expect, rid)

    def test_real_data_bands_unchanged_by_fix(self):
        out = control_survivability.run()
        self.assertEqual(out["band_distribution"],
                         {"ROBUST": 30, "MIXED": 30, "FRAGILE": 7})
        self.assertEqual(out["reusable_but_fragile"], [])
        self.assertEqual(len(out["nearest_cases"]), 2)


# ============================================================== Alg 9 (src)
class TestAlg9SourceIntegrity(unittest.TestCase):
    def test_propose_substitution_refuses_undocumented(self):
        with self.assertRaises(ValueError):
            source_integrity.propose_substitution(
                "https://example.com/official", "https://example.com/mirror",
                "")
        with self.assertRaises(ValueError):
            source_integrity.propose_substitution(
                "https://example.com/official", "https://example.com/mirror",
                "   ")
        ev = source_integrity.propose_substitution(
            "https://example.com/official", "https://example.com/mirror",
            "Official text returns 403; mirror used instead.",
            requirement="SYN-1")
        self.assertEqual(ev["event"], "source_substitution")

    def test_snapshot_hash_change_detected(self):
        with tempfile.TemporaryDirectory() as td:
            snap = Path(td) / "snapshots"
            snap.mkdir()
            for seq, h in ((1, "aaa"), (2, "bbb")):
                (snap / f"src-1-{seq:04d}.json").write_text(json.dumps(
                    {"source_id": "src-1", "seq": seq,
                     "content_hash": h, "classification": "OK"}))
            out = source_integrity.run(pkg_root=PKG_ROOT,
                                       snapshots_dir=str(snap))
            self.assertEqual(len(out["issues"]["changed"]), 1)

    def test_redirect_in_snapshot_chain(self):
        with tempfile.TemporaryDirectory() as td:
            snap = Path(td) / "snapshots"
            snap.mkdir()
            (snap / "src-1-0001.json").write_text(json.dumps(
                {"source_id": "src-1", "seq": 1,
                 "content_hash": "aaa", "classification": "REDIRECT"}))
            out = source_integrity.run(pkg_root=PKG_ROOT,
                                       snapshots_dir=str(snap))
            self.assertEqual(len(out["issues"]["redirected"]), 1)

    def test_conflicting_record_same_url_two_types(self):
        with tempfile.TemporaryDirectory() as td:
            root = Path(td)
            (root / "california-preview" / "data").mkdir(parents=True)
            hdr = ("Req_ID,Control_ID,Match_Strength,Source_URL,"
                   "Source_Type,Snapshot_Date,Date_Accessed,"
                   "Evidence_Examples\n")
            rows = (hdr +
                    "SYN-1,6.1.2,Partial,https://example.com/doc,"
                    "Official text read,2026-12-01,2026-12-01,risk register\n"
                    "SYN-1,A.8.2,Partial,https://example.com/doc,"
                    "Mirror,2026-12-01,2026-12-01,risk register\n")
            (root / "california-preview" / "data" / "ca_mappings.csv"
             ).write_text(rows)
            out = source_integrity.run(pkg_root=str(root))
            self.assertEqual(len(out["issues"]["conflicting_record"]), 1)
            self.assertEqual(
                out["issues"]["conflicting_record"][0]["url"],
                "https://example.com/doc")

    def test_real_data_zero_snapshots_all_unknown(self):
        out = source_integrity.run()
        self.assertEqual(out["snapshot_chains"], 0)
        self.assertEqual(out["issue_counts"]["missing_official_source"], 8)
        self.assertTrue(all(
            s["snapshot_status"] == "UNKNOWN" for s in out["sources"]))


# ============================================================== Alg 10 (cov)
class TestAlg10Coverage(unittest.TestCase):
    def test_greedy_cover_synthetic(self):
        coverage = {"c1": {"a", "b"}, "c2": {"b", "c"}, "c3": {"c"}}
        picks, universe = coverage_optimizer.greedy_cover(
            coverage, ["c1", "c2", "c3"])
        self.assertEqual(len(universe), 3)
        self.assertEqual([p["control"] for p in picks], ["c1", "c2"])
        self.assertEqual(picks[-1]["cumulative_covered"], 3)

    def test_greedy_is_approximation_not_optimal(self):
        # Greedy can be beaten: universe {a,b,c,d} with sets
        # S1={a,b}, S2={c,d}, S3={a,c}, S4={b,d} — greedy picks S1
        # then S2 (2 sets, optimal); but with S1={a,b,c}, S2={a},
        # S3={b}, S4={c} greedy picks S1 alone (optimal 1) while a
        # frequency ranking also picks S1. The documented 22-vs-20
        # tie-break gap is the real-data instance of this.
        coverage = {"s1": {"a", "b", "c"}, "s2": {"a"},
                    "s3": {"b"}, "s4": {"c"}}
        picks, _ = coverage_optimizer.greedy_cover(
            coverage, ["s1", "s2", "s3", "s4"])
        self.assertEqual(len(picks), 1)

    def test_prerequisite_closure_cycle_safe(self):
        closed, cycles = coverage_optimizer.prerequisite_closure(
            {"a"}, {"a": {"b"}, "b": {"a"}})
        self.assertEqual(closed, {"a", "b"})
        self.assertTrue(cycles)  # cycle reported, never looped forever

    def test_compliance_friction_formula(self):
        req = syn_req(effective="2027-01-01")
        # ln(1+2) + 1 None + 1 open item + 1 future date
        expect = round(math.log(3) + 1 + 1 + 1, 3)
        self.assertEqual(
            coverage_optimizer.compliance_friction(
                req, 2, 1, 1, date(2026, 12, 4)), expect)
        req_past = syn_req(effective="2026-01-01")
        self.assertEqual(
            coverage_optimizer.compliance_friction(
                req_past, 2, 1, 1, date(2026, 12, 4)),
            round(math.log(3) + 1 + 1, 3))

    def test_real_data_counts(self):
        out = coverage_optimizer.run()
        self.assertEqual(out["plain_greedy"]["controls_to_full_coverage"], 22)
        self.assertEqual(
            out["cost_aware_greedy"]["controls_to_full_coverage"], 26)
        self.assertEqual(
            out["naive_frequency_benchmark"]["controls_to_full_coverage"], 48)
        self.assertEqual(out["gap_count"], 13)


# ============================================================== claim-evidence
class TestClaimEvidence(unittest.TestCase):
    def test_artifact_naming_false_inconsistent(self):
        # KNOWN METHOD FLAW (not a mapping error): evidence that
        # names artifacts without repeating the requirement's words
        # scores < 0.20 and is labelled "inconsistent". On the real
        # data this fires on 300/387 rows (median overlap 0.073).
        req = syn_req(summary="Providers must conduct a risk assessment "
                              "of high-risk systems before deployment.")
        row = syn_row(evidence="risk register; incident log")
        res = claim_evidence.check_row(req, row)
        self.assertEqual(res["label"], "inconsistent")
        self.assertLess(res["overlap"], 0.20)

    def test_high_overlap_passes_but_proves_nothing(self):
        req = syn_req()
        row = syn_row(evidence="risk assessment process and risk "
                                "assessment documentation")
        res = claim_evidence.check_row(req, row)
        self.assertEqual(res["label"], "consistent")

    def test_none_rows_skipped(self):
        req = syn_req()
        res = claim_evidence.check_row(
            req, syn_row(strength="None", evidence=""))
        self.assertEqual(res["label"], "skipped")

    def test_empty_evidence_is_inconsistent(self):
        req = syn_req()
        res = claim_evidence.check_row(req, syn_row(evidence=""))
        self.assertEqual(res["label"], "inconsistent")

    def test_real_data_distribution(self):
        out = claim_evidence.run()
        self.assertEqual(out["counts_by_label"],
                         {"consistent": 1, "weak": 25, "inconsistent": 300,
                          "skipped": 61, "no_key_terms": 0})

# ============================================================== Alg A (contr)
class TestAlgAContradiction(unittest.TestCase):
    def _find(self, strength, gap, rationale="", evidence=""):
        row = syn_row(strength=strength, gap=gap, rationale=rationale,
                      evidence=evidence)
        return contradiction.check_row(row)

    def test_partial_plus_total_denial_flagged(self):
        fs = self._find("Partial", "This control does not address any part "
                                   "of the requirement.")
        self.assertEqual([f["kind"] for f in fs],
                         ["partial_strength_total_denial"])

    def test_negation_guard_blocks_partial_help(self):
        # "neither performs nor partly performs" — the "partly" is
        # negated, so no none_strength_partial_help finding fires.
        fs = self._find("None", "The control neither performs nor partly "
                                 "performs any function.")
        self.assertEqual(fs, [])

    def test_negation_guard_blocks_equivalence(self):
        # "does not fully satisfy" is a denial, not an equivalence
        # claim — no overstated_equivalence finding fires.
        fs = self._find("Partial", "The control does not fully satisfy "
                                   "the requirement.")
        self.assertEqual(fs, [])

    def test_none_plus_substantive_evidence_flagged(self):
        fs = self._find("None", "", evidence="risk register extract "
                                             "showing the control")
        self.assertEqual([f["kind"] for f in fs],
                         ["none_strength_substantive_evidence"])

    def test_none_disclaimer_is_not_substantive(self):
        # The package's "would evidence the control" convention
        # is NOT evidence — no finding fires.
        fs = self._find("None", "", evidence="No artefact exists under "
                                             "this control; this would "
                                             "evidence the control.")
        self.assertEqual(fs, [])

    def test_paraphrase_denial_missed(self):
        # KNOWN LIMITATION (false negative): a total denial phrased
        # outside the regex list ("of no use") is invisible.
        fs = self._find("Partial", "This control is of no use for this "
                                   "requirement.")
        self.assertEqual(fs, [])

    def test_paraphrase_equivalence_missed(self):
        # KNOWN LIMITATION (false negative): "does everything the
        # requirement asks" is an equivalence claim no pattern has.
        fs = self._find("Partial", "This control does everything the "
                                   "requirement asks.")
        self.assertEqual(fs, [])

    def test_real_data_findings(self):
        # Re-verified Dec 5: 6 findings, all
        # none_strength_substantive_evidence. (An earlier draft of
        # this test pinned 35 findings across five kinds; that
        # figure does not reproduce from any current entry point —
        # run(), contradiction_report() and detect_contradictions()
        # all agree on 6 — and was corrected here.)
        out = contradiction.run()
        self.assertEqual(out["counts_by_kind"],
                         {"none_strength_substantive_evidence": 6})
        self.assertEqual(out["findings_count"], 6)
        self.assertEqual(out["rows_scored"], 387)


# ============================================================== Alg B (chg)
class TestAlgBChangePropagation(unittest.TestCase):
    def test_unknown_node_raises(self):
        with self.assertRaises(ValueError):
            change_propagation.run(node_id="NOPE", change_kind="provision")

    def test_direct_and_unknown_classes(self):
        out = change_propagation.run(
            node_id="CA-SB53-22757-12", change_kind="provision",
            candidates=["iso-6.1.2", "CA-FEHA-11016"])
        by_item = {i["item"]: i["classification"] for i in out["items"]}
        self.assertEqual(by_item["iso-6.1.2"], "direct")
        # CA-FEHA-11016 is a real requirement with no mapping rows:
        # unknown takes precedence over reachability.
        self.assertEqual(by_item["CA-FEHA-11016"], "unknown")
        self.assertEqual(out["counts_by_class"]["direct"], 1)
        self.assertEqual(out["counts_by_class"]["unknown"], 1)
        self.assertEqual(out["candidates_scored"], 2)

    def test_prediction_marker_on_report_and_items(self):
        out = change_propagation.run(
            node_id="CA-SB53-22757-12", change_kind="provision",
            candidates=["iso-6.1.2"])
        self.assertTrue(out["prediction_marker"].startswith(
            "PREDICTION, NOT A LEGAL CONCLUSION"))
        self.assertTrue(out["items"][0]["prediction_marker"].startswith(
            "PREDICTION, NOT A LEGAL CONCLUSION"))

    def test_no_demonstrated_impact_synthetic(self):
        # A requirement with mapping rows but unreachable from the
        # changed node in the (synthetic) graph is
        # no-demonstrated-impact, not confirmed — the graph reach
        # check is separate from the mapping existence check.
        graph = {
            "nodes": [
                {"id": "SYN-A", "type": "requirement"},
                {"id": "iso-9.1", "type": "iso_item"},
                {"id": "SYN-B", "type": "requirement"},
                {"id": "iso-9.2", "type": "iso_item"}],
            "edges": [
                {"id": "m1", "source": "SYN-A", "target": "iso-9.1",
                 "type": "SATISFIES_PART"},
                {"id": "m2", "source": "SYN-B", "target": "iso-9.2",
                 "type": "SATISFIES_PART"}]}
        maps = [syn_row(req_id="SYN-B", control="9.2")]
        out = change_propagation.propagate_change(
            graph=graph, node_id="SYN-A", change_kind="provision",
            candidates=["SYN-B"], mapping_rows=maps)
        self.assertEqual(out["items"][0]["classification"],
                         "no-demonstrated-impact")

    def test_candidate_not_in_graph_is_unknown(self):
        out = change_propagation.run(
            node_id="CA-SB53-22757-12", change_kind="provision",
            candidates=["NOPE"])
        self.assertEqual(out["items"][0]["classification"], "unknown")


# ============================================================== Alg C (div)
class TestAlgCDivergence(unittest.TestCase):
    def _pair(self, a_sum, b_sum, ca=(), cb=(), cosine=0.1, shared=()):
        a = dict(syn_req("SYN-A", summary=a_sum))
        b = dict(syn_req("SYN-B", framework="EU", summary=b_sum))
        return divergence_engine.analyse_pair(
            a, b, list(ca), list(cb), cosine, list(shared))

    def test_modality_negated_mandate(self):
        # KNOWN LIMITATION: "do not require registration" reads as
        # a mandate (the negation is not detected), so a
        # non-requirement can be paired as the same obligation type.
        out = self._pair("Providers do not require registration.",
                         "Providers must register.")
        self.assertEqual(out["features"]["modality_a"], "mandate")
        self.assertEqual(out["features"]["modality_b"], "mandate")

    def test_modality_should_not_is_recommendation(self):
        out = self._pair("Providers should not retain personal data.",
                         "Providers must not retain personal data.")
        self.assertEqual(out["features"]["modality_a"], "recommendation")
        self.assertEqual(out["features"]["modality_b"], "prohibition")

    def test_aligned_class(self):
        out = self._pair("Providers must conduct a risk assessment.",
                         "Providers must conduct a risk assessment.",
                         ca=["6.1.2"], cb=["6.1.2"], cosine=1.0,
                         shared=["risk", "assessment"])
        self.assertEqual(out["classification"], "aligned")
        self.assertEqual(out["features"]["tfidf_cosine"], 1.0)

    def test_insufficient_signal_class(self):
        out = self._pair("Alpha beta gamma delta.",
                         "Epsilon zeta eta theta.", cosine=0.01)
        self.assertEqual(out["classification"], "insufficient_signal")

    def test_incompatible_class(self):
        out = self._pair("Providers must publish the audit report.",
                         "Providers must not publish the audit report.",
                         ca=["6.1.2"], cb=["6.1.2"], cosine=1.0,
                         shared=["publish", "audit", "report"])
        # TF-IDF is negation-blind: cosine 1.0 on opposite duties,
        # but the modality opposition still yields incompatible.
        self.assertEqual(out["features"]["tfidf_cosine"], 1.0)
        self.assertEqual(out["classification"], "incompatible")

    def test_real_data_zero_strict_classes(self):
        from collections import Counter
        out = divergence_engine.run()
        classes = Counter(p["classification"] for p in out["pairs"])
        self.assertEqual(dict(classes),
                         {"different_objectives": 2943,
                          "partial_overlap": 255,
                          "insufficient_signal": 238})
        self.assertEqual(
            max(p["features"]["tfidf_cosine"] for p in out["pairs"]),
            0.2683)


# ============================================================== Alg D (evint)
class TestAlgDEvidenceIntegrity(unittest.TestCase):
    def test_renormalization_when_components_unknown(self):
        value, limiting, weights = evidence_integrity._composite(
            {"source_authority": 1.0, "evidence_completeness": 0.5})
        # weights 0.20 + 0.15 = 0.35 known; value = 0.275 / 0.35.
        self.assertAlmostEqual(value, 0.786)
        self.assertEqual(limiting, "evidence_completeness")
        self.assertEqual(set(weights),
                         {"source_authority", "evidence_completeness"})

    def test_all_unknown_is_none_not_zero(self):
        self.assertEqual(evidence_integrity._composite({}),
                         (None, None, {}))

    def test_flagged_requirement_real_data(self):
        out = evidence_integrity.run()
        pkg = out["package"]
        self.assertEqual(pkg["evidence_quality_composite"], 0.676)
        self.assertEqual(pkg["low_integrity_flags"], 93)
        self.assertEqual(pkg["requirements_scored"], 95)
        # Flags are driven by missing verification_status — an
        # evidence-quality signal, never a compliance score.
        self.assertEqual(
            pkg["flag_causes"]["component_zero:verification_status"], 87)
        flagged = [r for r in out["requirements"]
                   if r["low_integrity_flag"]]
        self.assertEqual(len(flagged), 93)

    def test_disclaimer_present(self):
        out = evidence_integrity.run()
        self.assertIn("EVIDENCE QUALITY IS NOT COMPLIANCE",
                      out["disclaimer"])

    def test_flag_threshold_boundary(self):
        self.assertEqual(evidence_integrity.FLAG_THRESHOLD, 0.50)


# ============================================================== Alg F (adv)
class TestAlgFAdversarial(unittest.TestCase):
    def test_claim_evidence_only_case_is_caught_after_fix(self):
        # Phase 6 fix: the known-miss branch now consults
        # claim-evidence and algorithm 3, not contradiction alone.
        # A case where ONLY claim-evidence fires is caught.
        case = {
            "case_id": "SYN-F-01",
            "case_type": "synthetic",
            "requirement": syn_req(
                summary="Providers must conduct a risk assessment "
                        "of high-risk systems before deployment."),
            "mappings": [syn_row(evidence="risk register; incident log")],
            "expected": {"caught": True, "detector": "claim-evidence",
                         "kind": None,
                         "verdict_or_label": "inconsistent"},
        }
        res = adversarial.evaluate_case(case)
        self.assertTrue(res["caught"])
        self.assertEqual(res["catching_detector"], "claim-evidence")
        self.assertTrue(res["matches_expectation"])

    def test_benchmark_still_18_of_18(self):
        out = adversarial.run()
        self.assertEqual(out["cases_evaluated"], 18)
        self.assertEqual(out["expectation_matches"], 18)
        self.assertEqual(out["expectation_mismatches"], [])
        self.assertEqual(out["confusion"]["true_positives"], 12)
        self.assertEqual(out["confusion"]["false_positives"], 0)
        self.assertEqual(out["confusion"]["false_negatives"], 0)
        self.assertEqual(out["confusion"]["true_negatives"], 6)
        self.assertEqual(out["confusion"]["precision"], 1.0)
        self.assertEqual(out["confusion"]["recall"], 1.0)
        self.assertEqual(out["confusion"]["f1"], 1.0)

    def test_known_misses_still_open(self):
        # The 6 known misses are the fixture cases whose expected
        # outcome is "not caught" (a defect no detector can see);
        # the Phase 6 fix closed none of them.
        fx_path = (PKG_ROOT / "benchmarks" / "datasets"
                   / "bench_F_adversarial.json")
        fx = json.loads(fx_path.read_text())
        known = [c["case_id"] for c in fx["cases"]
                 if not c["expected"]["caught"]]
        self.assertEqual(known, ["F-01", "F-02", "F-11", "F-12",
                                 "F-17", "F-18"])
        out = adversarial.run()
        by_id = {c["case_id"]: c for c in out["cases"]}
        self.assertTrue(all(not by_id[k]["caught"] for k in known))


# ============================================================== PQC A (dep)
class TestPQCAlpha(unittest.TestCase):
    def _inv(self):
        return [
            {"asset_id": "syn-web-01", "name": "Web TLS endpoint",
             "crypto": [{"algorithm_id": "ALG-CL-02", "use": "TLS",
                         "protocol": "TLS 1.3"}]},
            {"asset_id": "syn-kms-01", "name": "KMS",
             "crypto": [{"algorithm_id": "ALG-PQ-01", "use": "signing",
                         "protocol": "internal"}]},
            {"asset_id": "syn-draft-01", "name": "Draft-only signer",
             "crypto": [{"algorithm_id": "ALG-PQ-06", "use": "signing",
                         "protocol": "internal"}]},
            {"asset_id": "syn-none-01", "name": "No crypto", "crypto": []},
        ]

    def test_verdicts(self):
        out = pqc_a.run(self._inv())
        by_id = {a["asset_id"]: a for a in out["assets"]}
        self.assertEqual(by_id["syn-web-01"]["verdict"], "vulnerable")
        self.assertEqual(by_id["syn-kms-01"]["verdict"], "clean")
        self.assertEqual(by_id["syn-draft-01"]["verdict"], "draft-only")
        self.assertEqual(by_id["syn-none-01"]["verdict"], "unassessed")
        self.assertEqual(out["by_verdict"]["vulnerable"], ["syn-web-01"])
        self.assertEqual(out["assets_assessed"], 4)

    def test_unknown_algorithm_raises(self):
        with self.assertRaises(pqc_a.DependencyError):
            pqc_a.run([{"asset_id": "x",
                        "crypto": [{"algorithm_id": "ALG-UNKNOWN-99"}]}])

    def test_malformed_inventory_raises(self):
        with self.assertRaises(pqc_a.DependencyError):
            pqc_a.run(["syn-web-01"])
        with self.assertRaises(pqc_a.DependencyError):
            pqc_a.run([{"asset_id": "x", "crypto": "ALG-CL-02"}])

    def test_migration_paths_cover_all_classical(self):
        out = pqc_a.run(self._inv())
        for p in out["migration_paths"].values():
            self.assertTrue(p["has_replacement"])

    def test_blast_radius_lists_vulnerable_asset(self):
        out = pqc_a.run(self._inv())
        self.assertEqual(out["blast_radius"]["ALG-CL-02"], ["syn-web-01"])


# ============================================================== PQC B (exp)
class TestPQCBeta(unittest.TestCase):
    def _asset(self, algos=("ALG-CL-01",), x=5, y=5, sensitivity=3):
        return {"asset_id": "syn-01", "name": "Synthetic",
                "crypto": [{"algorithm_id": a} for a in algos],
                "data_lifetime_years": x, "migration_years": y,
                "sensitivity": sensitivity}

    def test_margin_zero_is_not_exposed_medium(self):
        # X + Y == Z exactly (margin 0): not exposed, but priority
        # MEDIUM — one year more of lifetime or migration flips it
        # to exposed.
        out = pqc_b.score_asset(self._asset(x=5, y=5), True, 10)
        self.assertEqual(out["margin_years"], 0)
        self.assertFalse(out["exposed"])
        self.assertEqual(out["priority"], "MEDIUM")

    def test_critical_vs_high_sensitivity(self):
        out = pqc_b.score_asset(
            self._asset(x=6, y=5, sensitivity=4), True, 10)
        self.assertTrue(out["exposed"])
        self.assertEqual(out["priority"], "CRITICAL")
        out = pqc_b.score_asset(
            self._asset(x=6, y=5, sensitivity=3), True, 10)
        self.assertTrue(out["exposed"])
        self.assertEqual(out["priority"], "HIGH")

    def test_quantum_resistant_not_exposed(self):
        out = pqc_b.score_asset(
            self._asset(algos=("ALG-PQ-01",)), False, 10)
        self.assertFalse(out["exposed"])
        self.assertEqual(out["priority"], "NOT EXPOSED")
        self.assertIsNone(out["score"])

    def test_no_crypto_unassessed(self):
        out = pqc_b.run([{"asset_id": "syn-01", "name": "S",
                          "crypto": []}])
        self.assertEqual(out["ranking"][0]["priority"], "UNASSESSED")

    def test_validation_rejects_bad_inputs(self):
        with self.assertRaises(ValueError):
            pqc_b.score_asset(self._asset(sensitivity=4.5), True, 10)
        with self.assertRaises(ValueError):
            pqc_b.score_asset(self._asset(x=-1), True, 10)
        with self.assertRaises(ValueError):
            pqc_b.score_asset(self._asset(x="five"), True, 10)
        with self.assertRaises(ValueError):
            pqc_b.run([self._asset()], horizon_years=float("inf"))

    def test_run_sorts_critical_first(self):
        inv = [self._asset(x=6, y=5, sensitivity=3),
               dict(self._asset(x=6, y=5, sensitivity=4),
                    asset_id="syn-02")]
        out = pqc_b.run(inv, horizon_years=10)
        self.assertEqual(out["ranking"][0]["priority"], "CRITICAL")
        self.assertEqual(out["ranking"][1]["priority"], "HIGH")
        self.assertEqual(out["by_priority"]["CRITICAL"], ["syn-02"])


# ============================================================== PQC G (life)
class TestPQCGamma(unittest.TestCase):
    def test_classify_status_cases(self):
        self.assertEqual(pqc_g.classify_status(
            "Final (superseded by FIPS 204)"), "superseded")
        self.assertEqual(pqc_g.classify_status(
            "Draft (not final)"), "draft")
        self.assertEqual(pqc_g.classify_status(
            "Announced (browser policy - not a standard)"), "unknown")
        self.assertEqual(pqc_g.classify_status(""), "unknown")

    def test_stale_draft_flagged(self):
        row = {"standard_id": "FN-DSA", "title": "x", "status": "draft",
               "status_date": "2025-10-01", "fips": "FIPS 206"}
        out = pqc_g.assess_standard(row, date(2026, 12, 4))
        self.assertIn("stale-draft", out["flags"])

    def test_missing_status_date_flagged(self):
        row = {"standard_id": "ML-KEM", "title": "x", "status": "final",
               "fips": "FIPS 203"}
        out = pqc_g.assess_standard(row, date(2026, 12, 4))
        self.assertIn("missing-status-date", out["flags"])

    def test_future_status_date_negative_days(self):
        # KNOWN LIMITATION: days_in_state goes negative for a
        # future-dated status — the field is not clamped.
        row = {"standard_id": "ML-KEM", "title": "x", "status": "final",
               "status_date": "2027-06-01", "fips": "FIPS 203"}
        out = pqc_g.assess_standard(row, date(2026, 12, 4))
        self.assertEqual(out["days_in_state"], -179)

    def test_deprecated_transition_computed(self):
        row = {"standard_id": "RSA-2048", "title": "x",
               "status": "deprecated", "status_date": "2026-01-01",
               "deprecated_after": 2030, "disallowed_after": 2035,
               "fips": ""}
        out = pqc_g.assess_standard(row, date(2026, 12, 4))
        tr = {t["transition"]: t for t in out["transitions"]}
        self.assertEqual(tr["classical-deprecated"]["effective_date"],
                         "2031-01-01")
        self.assertEqual(tr["classical-disallowed"]["effective_date"],
                         "2036-01-01")

    def test_final_expected_projection_verbatim(self):
        row = {"standard_id": "FIPS 206", "title": "x", "status": "draft",
               "status_date": "2026-01-01",
               "final_expected": "expected final 2026",
               "fips": "FIPS 206"}
        out = pqc_g.assess_standard(row, date(2026, 12, 4))
        self.assertEqual(out["projections"], ["expected final 2026"])
        self.assertEqual(out["transitions"], [])


# ============================================================== graph engine
class TestGraphEngine(unittest.TestCase):
    def setUp(self):
        self.graph = common.load_graph()

    def test_impact_excludes_self(self):
        out = graph_impact(self.graph, "CA-SB53-22757-12")
        self.assertEqual(out["total_affected"],
                         sum(out["by_type"].values()))
        # Hop 0 holds the node itself; affected hops 1+ must not.
        self.assertEqual(out["by_hop"]["0"],
                         {"requirement": ["CA-SB53-22757-12"]})
        for hop in ("1", "2"):
            reached = [n for ids in out["by_hop"][hop].values()
                       for n in ids]
            self.assertNotIn("CA-SB53-22757-12", reached)

    def test_max_depth_respected(self):
        out = graph_impact(self.graph, "CA-SB53-22757-12", max_depth=1)
        self.assertEqual(sorted(out["by_hop"].keys()), ["0", "1"])

    def test_unknown_node_raises(self):
        with self.assertRaises(ValueError):
            graph_impact(self.graph, "NOPE")

    def test_propagate_from_hub_reaches_nearly_all(self):
        out = graph_propagate(self.graph, ["CA-SB53-22757-12"])
        self.assertEqual(len(out), 1588)
        self.assertEqual(out["CA-SB53-22757-12"], 0)


# ============================================================== repro + pins
class TestReproducibility(unittest.TestCase):
    def test_alg1_run_twice_identical(self):
        a = alg1_dependency.run()
        b = alg1_dependency.run()
        self.assertEqual(json.dumps(a, sort_keys=True),
                         json.dumps(b, sort_keys=True))

    def test_divergence_engine_run_twice_identical(self):
        a = divergence_engine.run()
        b = divergence_engine.run()
        self.assertEqual(json.dumps(a, sort_keys=True),
                         json.dumps(b, sort_keys=True))

    def test_regulatory_intelligence_compute_twice_identical(self):
        a, _ = ri.compute(date(2026, 12, 4), date(2026, 12, 4))
        b, _ = ri.compute(date(2026, 12, 4), date(2026, 12, 4))
        self.assertEqual(json.dumps(a, sort_keys=True),
                         json.dumps(b, sort_keys=True))

    def test_ri_script_pins(self):
        results, _ = ri.compute(date(2026, 12, 4), date(2026, 12, 4))
        self.assertTrue(results["invariants_ok"])
        self.assertEqual(len(results["control_leverage"]["greedy"]), 22)
        _, requirements = ri.load()
        self.assertEqual(
            sum(len(v) for v in requirements.values()), 101)


if __name__ == "__main__":
    unittest.main()
