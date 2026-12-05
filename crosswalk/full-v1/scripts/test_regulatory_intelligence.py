#!/usr/bin/env python3
"""Hand-calculated unit tests for regulatory_intelligence.py.

Standard library unittest only, no network, no dependence on the real
package data: every expected value below was computed by hand from the toy
inputs in the test itself.

Run from the repository root:
    python3 -m unittest scripts.test_regulatory_intelligence
or directly:
    python3 scripts/test_regulatory_intelligence.py
"""

import unittest

try:
    from scripts import regulatory_intelligence as ri
except ImportError:  # direct run: scripts/ is on sys.path
    import regulatory_intelligence as ri


def _row(control, req, strength="Partial", evidence="", source="Official text read"):
    return {"Control_ID": control, "Req_ID": req, "Match_Strength": strength,
            "Gap": "", "Evidence_Examples": evidence, "Rationale": "",
            "Source_URL": "", "Source_Type": source, "Date_Accessed": "",
            "Snapshot_Date": "2026-12-01", "Confidence": "High",
            "Reviewer": "", "Last_Reviewed": ""}


def _mappings(**by_fw):
    """Toy mappings dict keyed by framework; unspecified frameworks are empty."""
    return {fw: by_fw.get(fw, []) for fw in ri.FRAMEWORKS}


class TestJaccard(unittest.TestCase):
    def test_basic(self):
        # CA {a,b,c}, EU {b,c,d}: intersection {b,c} = 2, union {a,b,c,d} = 4 -> 0.5
        m = _mappings(CA=[_row("a", "R1"), _row("b", "R1"), _row("c", "R2")],
                      EU=[_row("b", "R1"), _row("c", "R2"), _row("d", "R2")])
        out = ri.convergence(m)
        self.assertEqual(out["pairs"]["CA-EU"]["jaccard"], 0.5)
        self.assertEqual(out["pairs"]["CA-EU"]["intersection"], 2)
        self.assertEqual(out["pairs"]["CA-EU"]["union"], 4)
        self.assertEqual(out["sets"], {"CA": 3, "EU": 3, "NIST": 0, "CO": 0})

    def test_empty_sets(self):
        # Two empty sets: union is 0; defined as similarity 1.0 (identical).
        m = _mappings()
        out = ri.convergence(m)
        self.assertEqual(out["pairs"]["NIST-CO"]["jaccard"], 1.0)
        # Empty vs non-empty: intersection 0, union = size of the non-empty set.
        m2 = _mappings(CA=[_row("a", "R1")])
        out2 = ri.convergence(m2)
        self.assertEqual(out2["pairs"]["CA-NIST"]["jaccard"], 0.0)
        self.assertEqual(out2["pairs"]["CA-NIST"]["union"], 1)

    def test_disjoint(self):
        m = _mappings(CA=[_row("a", "R1")], EU=[_row("b", "R1")])
        self.assertEqual(ri.convergence(m)["pairs"]["CA-EU"]["jaccard"], 0.0)


class TestGreedySetCover(unittest.TestCase):
    def test_marginal_ordering(self):
        # X covers {r1,r2,r3}, Y covers {r2,r3,r4}, Z covers {r4,r5}.
        # Step 1: X +3 (r1,r2,r3). Step 2: Y would add only r4 (+1), Z adds
        # r4 and r5 (+2), so Z wins; everything is then covered and Y is
        # never picked. Expected order X -> Z, cumulative 3, 5.
        rows = [_row("X", "r1"), _row("X", "r2"), _row("X", "r3"),
                _row("Y", "r2"), _row("Y", "r3"), _row("Y", "r4"),
                _row("Z", "r4"), _row("Z", "r5")]
        out = ri.control_leverage(_mappings(CA=rows))
        self.assertEqual(out["partial_covered_requirements"], 5)
        self.assertEqual([(g["control"], g["marginal_gain"], g["cumulative_covered"])
                          for g in out["greedy"]],
                         [("X", 3, 3), ("Z", 2, 5)])

    def test_tie_goes_to_first_seen(self):
        # P and Q both cover {r1,r2} exactly; P appears first, so P is picked
        # and Q then adds nothing (it is never picked: the loop ends once
        # every covered requirement is covered).
        rows = [_row("P", "r1"), _row("P", "r2"),
                _row("Q", "r1"), _row("Q", "r2"),
                _row("R", "r3")]
        out = ri.control_leverage(_mappings(CA=rows))
        self.assertEqual([g["control"] for g in out["greedy"]], ["P", "R"])
        self.assertEqual(out["greedy"][0]["marginal_gain"], 2)
        self.assertEqual(out["greedy"][1]["marginal_gain"], 1)

    def test_naive_leverage_score(self):
        # A: CA r1, NIST r2 -> CLS 1.0 + 0.5 = 1.5; B: NIST r3, NIST r4 -> 1.0.
        rows = [_row("A", "r1"), _row("A", "r2"),
                _row("B", "r3"), _row("B", "r4")]
        m = _mappings(CA=[rows[0]], NIST=[rows[1], rows[2], rows[3]])
        out = ri.control_leverage(m)
        by_ctrl = {e["control"]: e for e in out["naive"]}
        self.assertEqual(by_ctrl["A"]["leverage_score"], 1.5)
        self.assertEqual(by_ctrl["B"]["leverage_score"], 1.0)
        self.assertEqual(by_ctrl["A"]["framework_breakdown"],
                         {"CA": 1, "EU": 0, "NIST": 1, "CO": 0})


class TestEvidenceDecay(unittest.TestCase):
    def test_boundaries(self):
        # Exactly at the threshold is FRESH; one day over is DUE;
        # exactly twice the threshold is DUE; one day past that is STALE.
        self.assertEqual(ri.decay_status(365, 365), "FRESH")
        self.assertEqual(ri.decay_status(366, 365), "DUE")
        self.assertEqual(ri.decay_status(730, 365), "DUE")
        self.assertEqual(ri.decay_status(731, 365), "STALE")
        self.assertEqual(ri.decay_status(30, 30), "FRESH")
        self.assertEqual(ri.decay_status(31, 30), "DUE")
        self.assertEqual(ri.decay_status(0, 90), "FRESH")
        self.assertEqual(ri.decay_status(181, 90), "STALE")


class TestCompressionRatio(unittest.TestCase):
    def test_effective_and_distribution(self):
        # A -> r1,r2,r3 (3); B -> r3,r4 (2); C -> r5 (1).
        # Covered = 5, controls = 3, effective = 5/3 = 1.67.
        # Distribution: one control with 3, one with 2, one with 1.
        rows = [_row("A", "r1"), _row("A", "r2"), _row("A", "r3"),
                _row("B", "r3"), _row("B", "r4"), _row("C", "r5")]
        m = _mappings(CA=rows)
        lev = ri.control_leverage(m)
        out = ri.compression(m, {"CA": [{"Req_ID": "r%d" % i} for i in range(1, 6)],
                                  "EU": [], "NIST": [], "CO": []}, lev)
        self.assertEqual(out["covered_requirements"], 5)
        self.assertEqual(out["controls_with_partial"], 3)
        self.assertEqual(out["effective_ratio"], 1.67)
        self.assertEqual(out["per_control_distribution"], {"1": 1, "2": 1, "3": 1})
        # Fewer than 5 greedy steps: k5/k8 ratios are undefined, not a crash.
        self.assertIsNone(out["greedy_ratio_k5"])
        self.assertIsNone(out["greedy_ratio_k8"])
        # Gross uses ALL requirements (5) / ISO items used (3) = 1.67.
        self.assertEqual(out["gross_per_framework"]["CA"]["ratio"], 1.67)

    def test_greedy_ratios(self):
        # 8 controls, each covering exactly one distinct requirement:
        # greedy k=5 -> 5/5 = 1.0, k=8 -> 8/8 = 1.0.
        rows = [_row("C%d" % i, "r%d" % i) for i in range(1, 9)]
        m = _mappings(CA=rows)
        lev = ri.control_leverage(m)
        out = ri.compression(m, {"CA": [{"Req_ID": "r%d" % i} for i in range(1, 9)],
                                  "EU": [], "NIST": [], "CO": []}, lev)
        self.assertEqual(out["greedy_ratio_k5"], 1.0)
        self.assertEqual(out["greedy_ratio_k8"], 1.0)


class TestSourceAuthority(unittest.TestCase):
    def test_ranking_and_weakest(self):
        # req1: Official (rank 1) + Secondary (rank 5) -> weakest 5.
        # req2: Official only -> weakest 1.
        # req3: unknown type "Blog post" -> unranked, counted separately.
        rows = [_row("A", "req1", source="Official text read"),
                _row("B", "req1", source="Secondary (law firm)"),
                _row("A", "req2", source="Official text read"),
                _row("A", "req3", source="Blog post")]
        out = ri.source_authority(_mappings(CA=rows))
        self.assertEqual(out["per_framework_counts"]["CA"],
                         {"Official text read": 2, "Secondary (law firm)": 1,
                          "Blog post": 1})
        self.assertEqual(out["weakest_rank_per_requirement"], {"1": 1, "5": 1, "unranked": 1})
        self.assertEqual(out["unranked_source_types"], ["Blog post"])
        self.assertEqual(out["rank_order"][0], "Official text read")
        self.assertLess(out["rank_order"].index("Official text read"),
                        out["rank_order"].index("Secondary (law firm)"))
        self.assertLess(out["rank_order"].index("Secondary (law firm)"),
                        out["rank_order"].index("Mirror"))


class TestImpact(unittest.TestCase):
    def test_traversal(self):
        # r1 -> {A, B}; r2 -> {B, C}; r3 -> {C}.
        # impact(r1): controls {A, B}; requirements sharing them {r1, r2};
        # frameworks touched: CA only (all rows are CA here).
        rows = [_row("A", "r1"), _row("B", "r1"),
                _row("B", "r2"), _row("C", "r2"),
                _row("C", "r3")]
        m = _mappings(CA=rows)
        out = ri.impact(m, "r1")
        self.assertEqual(out["all_strengths"]["controls"], ["A", "B"])
        self.assertEqual(out["all_strengths"]["affected_requirements"], ["r1", "r2"])
        self.assertEqual(out["all_strengths"]["affected_count"], 2)
        self.assertEqual(out["all_strengths"]["other_requirements"], 1)
        self.assertEqual(out["all_strengths"]["frameworks_touched"], ["CA"])
        # r3 reaches only itself plus r2 (via C).
        out3 = ri.impact(m, "r3")
        self.assertEqual(out3["all_strengths"]["affected_requirements"], ["r2", "r3"])

    def test_partial_only_differs(self):
        # r1 -> A (Partial), B (None); r2 -> B (Partial).
        # All-strengths traversal from r1 reaches r2 (via B); Partial-only
        # traversal does not (B's r1 link is None, so B is not in r1's
        # Partial control set).
        rows = [_row("A", "r1", "Partial"), _row("B", "r1", "None"),
                _row("B", "r2", "Partial")]
        m = _mappings(CA=rows)
        out = ri.impact(m, "r1")
        self.assertEqual(out["all_strengths"]["affected_requirements"], ["r1", "r2"])
        self.assertEqual(out["partial_only"]["affected_requirements"], ["r1"])
        self.assertEqual(out["partial_only"]["controls"], ["A"])

    def test_unknown_requirement(self):
        self.assertIsNone(ri.impact(_mappings(CA=[_row("A", "r1")]), "nope"))


if __name__ == "__main__":
    unittest.main()
