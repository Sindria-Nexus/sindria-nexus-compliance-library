"""CLI for Pass 6 algorithms 1-10 + claim-evidence heuristic + Pass 7
algorithms A-F.

Usage (from the package root)::

    python3 -m algorithms.cli <algorithm-id> [--json out.json]
    python3 -m algorithms.cli 1 [--top 5]
    python3 -m algorithms.cli 2 [--pair CA-EU]
    python3 -m algorithms.cli 3 [--requirement CA-SB53-22757-12]
    python3 -m algorithms.cli 4 --node CA-SB53-22757-12 --change-kind provision
    python3 -m algorithms.cli 5 [--requirement EU-AIA-ART17]
    python3 -m algorithms.cli 6
    python3 -m algorithms.cli 7
    python3 -m algorithms.cli 8
    python3 -m algorithms.cli 9
    python3 -m algorithms.cli 10
    python3 -m algorithms.cli claim-evidence
    python3 -m algorithms.cli A
    python3 -m algorithms.cli B --node CA-SB53-22757-12 --change-kind provision
    python3 -m algorithms.cli C [--pair CA-EU]
    python3 -m algorithms.cli D [--requirement CA-SB53-22757-12]
    python3 -m algorithms.cli E
    python3 -m algorithms.cli F [--fixture benchmarks/datasets/bench_F_1.json]
    python3 -m algorithms.cli --list

Algorithm ids: 1-10, or the slugs obligation-dependency,
regulatory-divergence, evidence-sufficiency, blast-radius,
uncertainty-propagation, collision-detection, volatility-forecasting,
control-survivability, source-integrity, coverage-optimizer,
claim-evidence; Pass 7 ids A-F, or the slugs contradiction,
change-propagation, cross-jurisdictional-divergence,
evidence-integrity, blind-spot, adversarial.

Exit code is non-zero on failure (unknown algorithm id, unknown node /
requirement, invalid change kind, or any run error). Human-readable
output goes to stdout; ``--json`` additionally writes the full result.
"""

import argparse
import json
import sys
from pathlib import Path

# Allow running from the package root as ``python3 -m algorithms.cli``.
PKG_ROOT = Path(__file__).resolve().parent.parent
if str(PKG_ROOT) not in sys.path:
    sys.path.insert(0, str(PKG_ROOT))

from algorithms import ALGORITHMS  # noqa: E402
from algorithms import alg1_dependency  # noqa: E402


def _print_header(result):
    print(f"== {result['name']} ==")
    print(f"Classification: {result['classification']}")
    print(f"Data: {result['data']}")


def _print_alg1(result, top_n):
    _print_header(result)
    b = result["betweenness"]
    print("\nTop requirements by betweenness (structural position, NOT "
          "legal importance):")
    for e in b["top_requirements"]:
        print(f"  {e['requirement']}: {e['betweenness']}")
    print("Top controls by betweenness:")
    for e in b["top_controls"]:
        print(f"  {e['control']}: {e['betweenness']}")
    print("\nTop requirements by degree:")
    for e in result["degree"]["top_requirements"]:
        print(f"  {e['requirement']}: degree {e['degree']}")
    print("Top controls by degree:")
    for e in result["degree"]["top_controls"]:
        print(f"  {e['control']}: degree {e['degree']}")
    arts = result["articulation_points"]
    print(f"\nArticulation points ({arts['count']}): "
          f"{', '.join(arts['nodes']) if arts['nodes'] else 'none'}")
    sole = result["sole_partial_requirements"]
    print(f"Sole-Partial requirements ({sole['count']}):")
    for e in sole["requirements"]:
        print(f"  {e['requirement']} — only Partial: {e['only_partial_control']}")
    ind = result["independent_obligations"]
    print(f"Independent obligations ({ind['count']}): "
          f"{', '.join(ind['requirements']) if ind['requirements'] else 'none'}")
    unc = result["uncovered_requirements"]
    print(f"Uncovered requirements ({unc['count']}): "
          f"{', '.join(unc['requirements'])}")
    print("\nConditional dependencies (shared triage open items):")
    for group in result["conditional_dependencies"]:
        print(f"  {group['open_item']} ({group['kind']}): "
              f"{', '.join(group['requirements'])}")
    print("\nWhy the top requirements are structurally important:")
    for expl in result["top_requirement_explanations"]:
        print(f"  {expl['text']}")
        if expl.get("impact_all_strengths"):
            a = expl["impact_all_strengths"]
            p = expl["impact_partial_only"]
            print(f"    impact (mapping subgraph, depth 2): "
                  f"{a['total_affected']} nodes affected, by type "
                  f"{a['by_type']}; Partial-only: "
                  f"{p['total_affected']} nodes, by type {p['by_type']}")
    cascade = result.get("cascading_impact_top_hub")
    if cascade:
        print(f"\nCascading impact, top hub {cascade['hub']}: "
              f"propagate() reaches {cascade['propagate_reach_nodes']} "
              f"nodes (max hop {cascade['propagate_max_hop']}).")


def _print_alg2(result):
    _print_header(result)
    print("\nNOTE: no equivalence verdict is emitted anywhere below. "
          "Similarity ranks candidates for human review only.")
    for pair in result["pairs"]:
        a, b = pair["frameworks"]
        print(f"\n-- {a} vs {b} --")
        print(f"  Scope Jaccard (all mappings): "
              f"{pair['scope_jaccard_all_mappings']} "
              f"(Partial-only {pair['scope_jaccard_partial_only']}); "
              f"RDI_presence {pair['rdi_presence']}")
        print(f"  RDI_strength: {pair['rdi_strength']['status']}")
        t = pair["terminology_tfidf_cosine"]
        print(f"  Terminology TF-IDF cosine: mean {t['mean']}, max "
              f"{t['max']} over {t['pairs_compared']} pairs "
              f"(linguistic signal only)")
        d = pair["deadline"]
        print(f"  Median Effective_Date: {d['median_effective_date']}; "
              f"median delta {d['median_delta_days']} days")
        print(f"  Applies_To token Jaccard: "
              f"{pair['responsible_parties_applies_to_jaccard']}")
        for diff in pair["differences"]:
            print(f"  [{diff['dimension']}] {diff['classification']}: "
                  f"{diff['detail']}")
        print("  Candidates for human review (top TF-IDF cosine):")
        for cand in pair["candidates_for_human_review"]:
            print(f"    {cand['requirement_a']} x {cand['requirement_b']}: "
                  f"cosine {cand['tfidf_cosine']}; shared terms: "
                  f"{', '.join(cand['shared_terms'])}")


def _print_alg3(result):
    _print_header(result)
    print(f"\n{result['disclaimer']}")
    print(f"Verdict totals over all dimensions: "
          f"{result['verdict_summary_over_all_dimensions']}")
    for req in result["requirements"]:
        print(f"\n-- {req['requirement']} "
              f"({req['framework']}) {req['verdict_counts']} --")
        for name, dim in req["dimensions"].items():
            print(f"  {name}: {dim['verdict']} — {dim['evidence']}")
        if req["remains_unverified"]:
            print("  Remains unverified:")
            for item in req["remains_unverified"]:
                print(f"    - {item}")


def _print_alg4(result):
    _print_header(result)
    print(f"\n{result['node_counting_convention']}")
    ch = result["change"]
    print(f"\nChange: node {ch['node_id']} ({ch['node_type']}), kind "
          f"{ch['change_kind']}")
    if ch.get("co_changed_note"):
        print(f"  {ch['co_changed_note']}")
    if ch.get("kind_node_mismatch_note"):
        print(f"  WARNING: {ch['kind_node_mismatch_note']}")
    fg = result["full_graph_propagate"]
    print(f"\nFull-graph propagate: {fg['total_affected_nodes']} nodes "
          f"affected ({fg['confirmed_hop_1_nodes']} CONFIRMED hop 1, "
          f"{fg['possible_hop_2_plus_nodes']} POSSIBLE hop 2+, max hop "
          f"{fg['max_hop']}); by type {fg['affected_by_node_type']}")
    conf = result["confirmed_impacts"]
    print(f"\nCONFIRMED impacts ({conf['count']}):")
    for node in conf["nodes"][:25]:
        print(f"  {node['node']} ({node['type']}) via "
              f"{', '.join(node['via_edge_types'])}")
    if conf["count"] > 25:
        print(f"  ... and {conf['count'] - 25} more (see JSON)")
    poss = result["possible_impacts"]
    print(f"\nPOSSIBLE impacts ({poss['count']}): hop distribution "
          f"{poss['hop_distribution']}")
    mi = result.get("mapping_subgraph_impact")
    if mi:
        print(f"\nMapping-subgraph impact (depth 2): "
              f"{mi['total_affected']} nodes; by type {mi['by_type']}")
    am = result["affected_mapping_edges"]
    print(f"\nAffected mapping edges: {am['count']}")
    print("\nDownstream analytic results affected:")
    for item in result["downstream_analytic_results_affected"]:
        print(f"  [{item['status']}] {item['analytic']} — {item['basis']}")
    print(f"\nAffected frameworks: "
          f"{', '.join(result['affected_frameworks'])}")


def _print_alg5(result):
    _print_header(result)
    print(f"\nScale: {result['scale']} — {result['scale_note']}")
    print(f"Rules: {result['rules']}")
    print(f"Mapping label counts: {result['mapping_label_counts']}")
    print("\nDerived analytic labels:")
    for analytic in result["derived_analytics"]:
        print(f"  {analytic['analytic']}: {analytic['label']} — "
              f"{analytic['reason']}")
    print("\nPer-mapping labels (first 15; full list in JSON):")
    for mapping in result["mappings"][:15]:
        m = mapping["mapping"]
        print(f"  {m['control']} x {m['requirement']} "
              f"({m['strength']}/{m['confidence']}): {mapping['label']} "
              f"(evidence {mapping['evidence_label']})")
        for step in mapping["propagation_path"]:
            print(f"      {step['stage']}: {step['level']} — {step['reason']}")


def _print_header_b(result):
    """Header for algorithms 6-10 / claim-evidence, whose results nest
    the name and classification under result['algorithm']."""
    algo = result["algorithm"]
    print(f"== {algo['name']} ==")
    print(f"Classification: {algo['classification']}")


def _print_alg6(result):
    _print_header_b(result)
    print(f"\nRequirements examined: {result['requirements_examined']}; "
          f"candidate pairs examined: {result['candidate_pairs_examined']}")
    print("Counts by class:")
    for k, v in result["counts_by_class"].items():
        print(f"  {k}: {v}")
    print(f"\n{result['statement']}")
    print(f"{result['disclaimer']}")
    print("\nClass 1 + 2 findings (all listed):")
    for f in result["findings"]:
        if f["classification"] in ("confirmed_textual_conflict",
                                    "potential_operational_conflict"):
            print(f"  {f['requirement_a']} x {f['requirement_b']} "
                  f"[{f['classification']}]: {str(f.get('detail', ''))[:160]}")


def _print_alg7(result):
    _print_header_b(result)
    print(f"\nReference date: {result['reference_date']}")
    print("Band distribution:")
    for k, v in result["band_distribution"].items():
        print(f"  {k}: {v}")
    print("\nHIGH band requirements:")
    for r in result["requirements"]:
        if r["band"] == "HIGH":
            print(f"  {r['requirement']} ({r['framework']}, {r['points']} points): "
                  f"{'; '.join(r['factors'])}")
    bt = result["backtest"]
    print(f"\nBacktest: {bt['verdict']} "
          f"(genuine legal-amendment events in history: "
          f"{bt['genuine_legal_amendment_events']})")
    print(f"{result['disclaimer']}")


def _print_alg8(result):
    _print_header_b(result)
    print(f"\nControls scored: {result['controls_scored']}")
    print("Band distribution:")
    for k, v in result["band_distribution"].items():
        print(f"  {k}: {v}")
    print(f"\nOmitted factor: {result['omitted_factor']['factor']} — "
          f"{result['omitted_factor']['reason_omitted']}")
    print("Nearest reusable-but-fragile cases:")
    for c in result["nearest_cases"]:
        print(f"  {c['control']}: {c['partial_requirements']} Partial, "
              f"{c['frameworks_spanned']} frameworks, band {c['descriptive_band']}")
    print(f"{result['disclaimer']}")


def _print_alg9(result):
    _print_header_b(result)
    print(f"\nSources examined: {result['sources_examined']} "
          f"({result['configured_sources']} configured, "
          f"{result['csv_only_sources']} CSV-only); "
          f"snapshot chains: {result['snapshot_chains']}")
    print(f"{result['snapshot_status_note']}")
    print("Issue counts:")
    for k, v in result["issue_counts"].items():
        print(f"  {k}: {v}")
    print("Substitution events (documented):")
    for s in result["substitution_events"]:
        print(f"  {s.get('original_url', s)[:100]}")
    print(f"{result['live_check_note']}")
    print(f"{result['disclaimer']}")


def _print_alg10(result):
    _print_header_b(result)
    print(f"\nUniverse (Partial-covered requirements): "
          f"{result['universe_partial_covered_requirements']}; "
          f"gaps (no Partial): {result['gap_count']}")
    print(f"Assumption: {result['assumption_mandatory']}")
    for label in ("plain_greedy", "cost_aware_greedy", "naive_frequency_benchmark"):
        d = result[label]
        line = (f"{label}: {d['controls_to_full_coverage']} controls to full cover")
        if "coverage_at_k5" in d:
            line += f"; coverage at k=5: {d['coverage_at_k5']}, k=8: {d['coverage_at_k8']}"
        elif "cost_detail" in d:
            line += f"; cost detail: {d['cost_detail']}"
        print(line)
    print(f"Benchmark: {result['benchmark_comparison']}")
    print("Proxies declared:")
    for k, v in result["proxies_declared"].items():
        print(f"  {k}: {v}")
    print(f"{result['disclaimer']}")


def _print_claim_evidence(result):
    _print_header_b(result)
    print(f"\nMapping rows examined: {result['mapping_rows_examined']}")
    print("Counts by label:")
    for k, v in result["counts_by_label"].items():
        print(f"  {k}: {v}")
    print(f"{result['disclaimer']}")


# ------------------------------------------------------- Pass 7 printers
def _print_contradiction(result):
    print(f"== {result['algorithm']} ==")
    print(f"Rows scored: {result['rows_scored']}; "
          f"findings: {result['findings_count']}")
    print("Counts by kind:")
    for k, v in result["counts_by_kind"].items():
        print(f"  {k}: {v}")
    print("\nFindings (first 10; full list in JSON):")
    for f in result["findings"][:10]:
        print(f"  {f['req_id']} x {f['control_id']} [{f['kind']}]: "
              f"{str(f.get('evidence', ''))[:160]}")


def _print_change_propagation(result):
    print(f"== {result['name']} ==")
    print(f"Classification: {result['classification']}")
    ch = result["change"]
    print(f"\nChange: node {ch['node_id']} "
          f"({ch.get('node_type', '?')}), kind {ch['change_kind']}")
    print(f"\n{result['prediction_marker']}")
    print(f"\nCandidates scored: {result['candidates_scored']}")
    print("Counts by class:")
    for k, v in result["counts_by_class"].items():
        print(f"  {k}: {v}")
    print("\nDirect impacts (first 10; full list in JSON):")
    for node_id in result["items_by_class"].get("direct", {}).get("ids", [])[:10]:
        print(f"  {node_id}")


def _print_divergence(result):
    print(f"== {result['name']} ==")
    print(f"Classification: {result['classification']}")
    print(f"\nRequirements compared: {result['requirements_compared']}; "
          f"pairs compared: {result['pairs_compared']}")
    print(f"{result.get('equivalence_note', '')}")
    print("\nCounts by framework pair:")
    for pair, roll in result["rollup_by_framework_pair"].items():
        print(f"  {pair}: {roll['pairs_compared']} pairs, "
              f"{roll['counts_by_class']}")


def _print_evidence(result):
    print(f"== {result['name']} ==")
    print(f"Classification: {result['classification']}")
    print(f"\n{result.get('disclaimer', '')}")
    pkg = result["package"]
    print(f"\nEvidence quality composite (package): "
          f"{pkg.get('evidence_quality_composite')}")
    print("Component means:")
    for k, v in pkg.get("component_means", {}).items():
        print(f"  {k}: {v}")
    print(f"Flag threshold: {result['flag_threshold']}; "
          f"requirements examined: {len(result['requirements'])}; "
          f"flagged: {sum(1 for r in result['requirements'] if r.get('low_integrity_flag'))}")


def _print_blind_spot(result):
    print(f"== {result['name']} ==")
    print(f"Classification: {result['classification']}")
    print(f"\n{result.get('disclaimer', '')}")
    print("\nCounts by status:")
    for k, v in result["counts_by_status"].items():
        print(f"  {k}: {v}")
    print("Counts by category:")
    for k, v in result["counts_by_category"].items():
        print(f"  {k}: {v}")
    print("\nCONFIRMED findings (first 10; full list in JSON):")
    shown = 0
    for f in result["findings"]:
        if f.get("status") == "CONFIRMED" and shown < 10:
            print(f"  [{f.get('category')}] {str(f)[:200]}")
            shown += 1


def _print_adversarial(result):
    print(f"== {result['name']} ==")
    print(f"Classification: {result['classification']}")
    print(f"\nSource: {result['source']}")
    print(f"Cases evaluated: {result['cases_evaluated']}; "
          f"expectation matches: {result['expectation_matches']}; "
          f"mismatches: {len(result['expectation_mismatches'])}")
    print(f"Confusion: {result['confusion']}")
    print(f"\n{result.get('disclaimer', '')}")
    print("\nPer-type results:")
    for t, d in result["per_type"].items():
        print(f"  {t}: {d}")


_PRINTERS = {
    "1": _print_alg1,
    "obligation-dependency": _print_alg1,
    "2": _print_alg2,
    "regulatory-divergence": _print_alg2,
    "3": _print_alg3,
    "evidence-sufficiency": _print_alg3,
    "4": _print_alg4,
    "blast-radius": _print_alg4,
    "5": _print_alg5,
    "uncertainty-propagation": _print_alg5,
    "6": _print_alg6,
    "collision-detection": _print_alg6,
    "7": _print_alg7,
    "volatility-forecasting": _print_alg7,
    "8": _print_alg8,
    "control-survivability": _print_alg8,
    "9": _print_alg9,
    "source-integrity": _print_alg9,
    "10": _print_alg10,
    "coverage-optimizer": _print_alg10,
    "claim-evidence": _print_claim_evidence,
    "A": _print_contradiction,
    "contradiction": _print_contradiction,
    "B": _print_change_propagation,
    "change-propagation": _print_change_propagation,
    "C": _print_divergence,
    "cross-jurisdictional-divergence": _print_divergence,
    "D": _print_evidence,
    "evidence-integrity": _print_evidence,
    "E": _print_blind_spot,
    "blind-spot": _print_blind_spot,
    "F": _print_adversarial,
    "adversarial": _print_adversarial,
}


def main(argv=None):
    ap = argparse.ArgumentParser(
        description="Run a Pass 6 algorithm (1-10), the claim-evidence "
                    "heuristic, or a Pass 7 algorithm (A-F) and print results.",
        epilog="--pkg-root must point at a TRUSTED package tree: code from "
               "that tree (graph/*, scripts/check_links.py) is imported "
               "and executed. Never point it at a tree you did not build "
               "or verify yourself (L-7, Pass 6 security review).")
    ap.add_argument("algorithm", nargs="?",
                    help="algorithm id: 1-10, claim-evidence, or slug")
    ap.add_argument("--json", metavar="PATH", default=None,
                    help="write the full results JSON to PATH")
    ap.add_argument("--pkg-root", metavar="PATH", default=None,
                    help="package root (default: parent of algorithms/); "
                         "trusted input only — see epilog")
    ap.add_argument("--top", type=int, default=10,
                    help="top-N for algorithm 1 rankings (default 10)")
    ap.add_argument("--pair", default=None,
                    help="framework pair for algorithm 2, e.g. CA-EU")
    ap.add_argument("--requirement", default=None,
                    help="Req_ID for algorithms 3 and 5")
    ap.add_argument("--control", default=None,
                    help="Control_ID for algorithm 5")
    ap.add_argument("--node", default=None,
                    help="changed node id for algorithms 4 and B")
    ap.add_argument("--change-kind", default=None,
                    choices=["source", "provision", "effective_date",
                             "interpretation"],
                    help="change kind for algorithms 4 and B")
    ap.add_argument("--list", action="store_true",
                    help="list the algorithms and exit")
    ap.add_argument("--fixture", metavar="PATH", default=None,
                    help="algorithm F: one bench_F_*.json fixture file "
                         "(default: all of them)")
    ap.add_argument("--generated", action="store_true",
                    help="algorithm F: evaluate the mutation-generated "
                         "cases instead of the fixtures")
    ap.add_argument("--benchmark", action="store_true",
                    help="algorithm 1: also print the degree-vs-betweenness "
                         "benchmark comparison")
    args = ap.parse_args(argv)

    if args.list or not args.algorithm:
        print("Pass 6 algorithms 1-10 + claim-evidence heuristic + "
              "Pass 7 algorithms A-F:")
        seen = set()
        for key, spec in ALGORITHMS.items():
            if spec["name"] in seen:
                continue
            seen.add(spec["name"])
            print(f"  {key}: {spec['name']} — {spec['classification']}")
        return 0

    spec = ALGORITHMS.get(args.algorithm)
    if spec is None:
        print(f"unknown algorithm: {args.algorithm!r}", file=sys.stderr)
        print("Use --list to see the available ids.", file=sys.stderr)
        return 2

    pkg_root = Path(args.pkg_root) if args.pkg_root else PKG_ROOT
    try:
        kwargs = {"pkg_root": pkg_root}
        if args.algorithm in ("1", "obligation-dependency"):
            kwargs["top_n"] = args.top
        elif args.algorithm in ("2", "regulatory-divergence"):
            if args.pair:
                kwargs["pair"] = args.pair
        elif args.algorithm in ("3", "evidence-sufficiency"):
            if args.requirement:
                kwargs["requirement"] = args.requirement
        elif args.algorithm in ("4", "blast-radius"):
            kwargs["node_id"] = args.node
            kwargs["change_kind"] = args.change_kind
        elif args.algorithm in ("5", "uncertainty-propagation"):
            if args.requirement:
                kwargs["requirement"] = args.requirement
            if args.control:
                kwargs["control"] = args.control
        elif args.algorithm in ("B", "change-propagation"):
            kwargs["node_id"] = args.node
            kwargs["change_kind"] = args.change_kind
        elif args.algorithm in ("C", "cross-jurisdictional-divergence"):
            if args.pair:
                kwargs["pair"] = args.pair
        elif args.algorithm in ("D", "evidence-integrity",
                                "E", "blind-spot"):
            if args.requirement:
                kwargs["requirement"] = args.requirement
        elif args.algorithm in ("F", "adversarial"):
            if args.fixture:
                kwargs["fixture_path"] = args.fixture
            if args.generated:
                kwargs["generated"] = True
        result = spec["run"](**kwargs)
    except (ValueError, FileNotFoundError, KeyError) as exc:
        print(f"error: {exc}", file=sys.stderr)
        return 1

    _PRINTERS[args.algorithm](result, args.top) \
        if args.algorithm in ("1", "obligation-dependency") \
        else _PRINTERS[args.algorithm](result)

    if args.benchmark and args.algorithm in ("1", "obligation-dependency"):
        bench = alg1_dependency.benchmark_degree_vs_betweenness(
            pkg_root=pkg_root, top_n=args.top)
        print("\n== Benchmark: degree (baseline) vs betweenness ==")
        for part in ("requirements", "controls"):
            b = bench[part]
            print(f"  {part}: overlap {b['overlap_count']}/{args.top}; "
                  f"same top-1: {b['same_top_1']}")
            print(f"    only in degree: {b['only_in_degree']}")
            print(f"    only in betweenness: {b['only_in_betweenness']}")
        print(f"  {bench['interpretation']}")
        result["benchmark_degree_vs_betweenness"] = bench

    if args.json:
        Path(args.json).write_text(json.dumps(result, indent=2))
        print(f"\nwrote {args.json}")
    return 0


if __name__ == "__main__":
    sys.exit(main())
