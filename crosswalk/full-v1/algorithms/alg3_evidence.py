"""Algorithm 3 — Evidence Sufficiency Intelligence.

Problem
-------
For each requirement, is the evidence recorded in the crosswalk enough
to support the Partial mappings claimed for it? This module answers
that question dimension by dimension, with an explicit rule from the
data for each dimension, and lists what remains unverified. It does not
collapse the seven dimensions into a single score: a single score
would hide which dimension fails.

Mathematical formulation
------------------------
Per requirement, seven separate dimensions, each with a verdict in
{SUPPORTED, PARTIAL, UNKNOWN, NOT SUPPORTED}:

1. Existence — do Partial mappings exist? SUPPORTED if >= 1 Partial;
   NOT SUPPORTED if none (distinguishing "all evaluated pairs are
   None" from "unmapped by design / unmapped at all").
2. Relevance — does the Evidence_Examples text mention the
   requirement's subject? Keyword-overlap HEURISTIC (labelled as
   such): keywords = content tokens of Theme + Plain_Summary;
   overlap = |keywords ∩ evidence tokens| / |keywords|.
   >= 0.50 SUPPORTED; 0.20-0.50 PARTIAL; > 0-0.20 PARTIAL (weak);
   0 NOT SUPPORTED; no evidence text UNKNOWN. The thresholds are
   stated conventions, not measurements.
3. Completeness — Partial count vs the requirement's aspect count
   where the requirement text enumerates aspects (regexes for
   "covering <number-word> topics", "<n> aspects/elements/topics/
   mechanisms", lettered (a)(b)(c) enumerations). If no enumeration
   is found: UNKNOWN ("requirement text does not enumerate aspects").
   If enumerated: PARTIAL at best (a count of controls is not
   coverage of aspects), NOT SUPPORTED if zero Partials, with the
   shortfall (aspects - Partials) listed when positive.
4. Recency — Date_Accessed vs the Evidence Decay thresholds
   (REGULATORY_INTELLIGENCE.md §6: governing class per framework;
   FRESH within threshold, DUE within 2x). SUPPORTED / PARTIAL /
   NOT SUPPORTED respectively; UNKNOWN if no dates. Reference date is
   the package reference date 2026-12-04.
5. Authenticity — Source_Type rank (SAS rank order, weakest link):
   rank 1 SUPPORTED; rank 2 PARTIAL; rank 5 PARTIAL (secondary law
   firm — usable, not primary); rank 6 NOT SUPPORTED; unranked
   UNKNOWN; no mappings UNKNOWN (nothing to rank).
6. Traceability — Source_URL present and load-bearing per the
   check_links classification: URL present, syntactically valid, and
   present as a source node in the graph -> PARTIAL (ceiling: link
   liveness was NOT re-checked in this offline run, so SUPPORTED is
   unreachable here). Missing or malformed -> NOT SUPPORTED. The
   audit's live run (4 Dec 2026: 64 URLs, 0 DEAD, 35 BLOCKED) is cited
   as a dated external check, not re-verified.
7. Independent verification — Reviewer filled? A filled reviewer who
   is not the package author -> SUPPORTED. The author himself
   (Johnathan Payne, the only filled reviewer in the data) -> PARTIAL
   (self-review, not independent verification). Blank -> NOT SUPPORTED.

Inputs: the built graph dict plus the mapping/requirement CSV rows.
Outputs: per-requirement per-dimension verdicts with the rule and the
evidence for each, plus a list of what remains unverified. No aggregate
score and no overall sufficiency verdict are emitted.

SUFFICIENCY IS NOT COMPLIANCE.
------------------------------
Nothing in this module says whether a mapping is correct, whether a
duty is satisfied, or whether an organisation is compliant. A
requirement can score SUPPORTED on all seven dimensions while its
mapping is still wrong: ISO 19011 treats sufficiency as auditor
judgment over sampled, corroborated evidence, and these dimensions
measure properties of the recorded evidence (existence, volume,
freshness, source rank), not the correctness of the mapping judgment.
The ISO/IEC 42001 standard text itself was never read for any row,
and there has been no independent expert review. Do not quote any
output of this module as a compliance claim.

Explicit assumptions
--------------------
* Evidence_Examples text is the evidence record. There is no
  evidence-artifact corpus (no files with IDs) — only prose per
  mapping — so "evidence" here always means the recorded examples.
* The relevance heuristic treats shared vocabulary as a proxy for
  topical relevance. It is a heuristic, and its verdicts are labelled
  as such in the output.
* Completeness can only be assessed where the requirement text
  enumerates aspects. Most requirements do not, and those score
  UNKNOWN rather than being forced into a false verdict.
* Date_Accessed is the evidence-access date; Snapshot_Date is the
  package snapshot date. Recency uses the latest Date_Accessed across
  the requirement's mappings.

Known limitations
-----------------
* Character volume (EBI) is not used here: volume measures volume, not
  quality (research notes §1, algorithm 3).
* Dempster-Shafer belief combination is the established method a real
  sufficiency engine would build on; it is NOT implemented here — there
  is no calibrated mass assignment for this data, and inventing one
  would be inventing precision.
* Relevance overlap is sensitive to wording: a requirement whose
  evidence is described in different words scores low while being
  genuinely relevant, and vice versa.
* Traceability cannot reach SUPPORTED offline: liveness needs a live
  check (check_links.py, opt-in, needs network).

Complexity analysis
-------------------
Per requirement: O(M) over its M mappings plus O(K) token-set
operations over K keywords. Overall O(total mappings + total
evidence tokens) — linear in the data size; trivial at 387 mappings.

Honesty classification: (b) original implementation of a known idea.
ISO 19011's evidence-based approach (sufficiency + appropriateness)
is the known idea; the seven-dimension rule set is an original
implementation expressing it over this package's columns (research
notes §1, algorithm 3). The EBI volume heuristic it extends is
itself a volume measure, not a sufficiency measure, and this module
does not repeat that claim.
"""

import re
from collections import Counter

from . import common

ALGORITHM_ID = "3"
ALGORITHM_SLUG = "evidence-sufficiency"
ALGORITHM_NAME = "Evidence Sufficiency Intelligence"
CLASSIFICATION = ("(b) original implementation of a known idea — "
                  "ISO 19011 evidence-based approach "
                  "(sufficiency + appropriateness) expressed as seven "
                  "explicit per-dimension rules over this package's "
                  "columns; Dempster-Shafer combination NOT implemented")

NUMBER_WORDS = {
    "one": 1, "two": 2, "three": 3, "four": 4, "five": 5, "six": 6,
    "seven": 7, "eight": 8, "nine": 9, "ten": 10, "eleven": 11,
    "twelve": 12, "thirteen": 13, "fourteen": 14, "fifteen": 15,
    "sixteen": 16, "seventeen": 17, "eighteen": 18, "nineteen": 19,
    "twenty": 20,
}
_ASPECT_RE = [
    re.compile(r"covering\s+(one|two|three|four|five|six|seven|eight|nine|"
               r"ten|eleven|twelve|thirteen|fourteen|fifteen|sixteen|"
               r"seventeen|eighteen|nineteen|twenty|\d+)\s+topics?", re.I),
    re.compile(r"\b(one|two|three|four|five|six|seven|eight|nine|ten|"
               r"eleven|twelve|thirteen|\d+)\s+"
               r"(aspects?|elements?|mechanisms?|requirements?|topics?)\b",
               re.I),
    re.compile(r"\(([a-z])\)"),
]

# Open items that cap source reliability for specific rows (from
# graph/schema.py OPEN_ITEMS, cited per requirement in the output).
# EU-U-01: consolidated EUR-Lex text is not the authentic OJ text —
# bears on every EU requirement.
EU_OPEN_ITEM = "EU-U-01"


def extract_aspect_count(plain_summary):
    """Number of aspects the requirement text enumerates, or None.

    Returns (count, basis) or (None, reason). Lettered enumerations
    (a)(b)(c) count distinct letters only when >= 2 are present; a
    bare "(a)" citation (e.g. a statute subsection reference) is not
    an enumeration and is ignored.
    """
    text = plain_summary or ""
    for pattern in _ASPECT_RE[:2]:
        m = pattern.search(text)
        if m:
            raw = m.group(1).lower()
            count = NUMBER_WORDS.get(raw)
            if count is None:
                try:
                    count = int(raw)
                except ValueError:
                    count = None
            if count:
                return count, f"enumerated in text: {m.group(0)!r}"
    letters = sorted(set(_ASPECT_RE[2].findall(text)))
    # Ignore single-letter citations and section references like (1).
    if len(letters) >= 2:
        return len(letters), (
            f"lettered enumeration ({', '.join('(' + l + ')' for l in letters)})")
    return None, "requirement text does not enumerate aspects"


def _relevance(req_row, evidence_texts):
    """Keyword-overlap heuristic. Returns (verdict, overlap, detail)."""
    keywords = common.token_set(req_row.get("Theme", ""))
    keywords |= set(t for t in common.tokenize(
        req_row.get("Plain_Summary", "")) if len(t) >= 4)
    if not evidence_texts or not any(t.strip() for t in evidence_texts):
        return ("UNKNOWN", 0.0,
                "no Evidence_Examples text to compare against")
    ev_tokens = set()
    for text in evidence_texts:
        ev_tokens |= common.token_set(text)
    if not keywords:
        return ("UNKNOWN", 0.0, "no keywords derivable from requirement text")
    overlap = len(keywords & ev_tokens) / len(keywords)
    if overlap >= 0.50:
        verdict = "SUPPORTED"
    elif overlap > 0.0:
        verdict = "PARTIAL"
    else:
        verdict = "NOT SUPPORTED"
    shared = sorted(keywords & ev_tokens)
    return (verdict, round(overlap, 3),
            f"keyword overlap {len(keywords & ev_tokens)}/{len(keywords)} "
            f"({', '.join(shared[:8]) if shared else 'no shared keywords'}); "
            f"HEURISTIC — shared vocabulary is a proxy for topical "
            f"relevance, not a relevance proof")


def evaluate_requirement(req_id, req_row, rows, graph=None):
    """Seven-dimension evaluation for one requirement.

    ``rows``: that requirement's mapping rows (any strength).
    ``graph``: optional graph dict for the traceability cross-check.
    """
    partials = [r for r in rows if r.get("Match_Strength") == "Partial"]
    from graph.schema import BY_DESIGN_ORPHANS

    dims = {}

    # 1. Existence.
    if partials:
        dims["existence"] = {
            "verdict": "SUPPORTED",
            "rule": ">= 1 Partial mapping exists",
            "evidence": f"{len(partials)} Partial mapping(s)",
        }
    elif rows:
        dims["existence"] = {
            "verdict": "NOT SUPPORTED",
            "rule": ">= 1 Partial mapping exists",
            "evidence": (f"0 Partial mappings; {len(rows)} mapping row(s) "
                         f"all evaluated None"),
        }
    elif req_id in BY_DESIGN_ORPHANS:
        dims["existence"] = {
            "verdict": "NOT SUPPORTED",
            "rule": ">= 1 Partial mapping exists",
            "evidence": "unmapped by design (six intentionally unmapped "
                        "California requirements)",
        }
    else:
        dims["existence"] = {
            "verdict": "NOT SUPPORTED",
            "rule": ">= 1 Partial mapping exists",
            "evidence": "no mapping rows at all for this requirement",
        }

    # 2. Relevance (heuristic).
    ev_texts = [r.get("Evidence_Examples", "") for r in partials]
    verdict, overlap, detail = _relevance(req_row or {}, ev_texts)
    dims["relevance"] = {
        "verdict": verdict,
        "rule": ("keyword overlap between requirement Theme + "
                 "Plain_Summary and Evidence_Examples; >= 0.50 SUPPORTED, "
                 "> 0 PARTIAL, 0 NOT SUPPORTED, no evidence text UNKNOWN"),
        "evidence": detail,
        "overlap": overlap,
        "heuristic": True,
    }

    # 3. Completeness.
    aspect_count, basis = extract_aspect_count(
        (req_row or {}).get("Plain_Summary", ""))
    if aspect_count is None:
        dims["completeness"] = {
            "verdict": "UNKNOWN",
            "rule": ("Partial count vs enumerated aspect count; UNKNOWN "
                     "where the text enumerates no aspects"),
            "evidence": basis,
        }
    elif not partials:
        dims["completeness"] = {
            "verdict": "NOT SUPPORTED",
            "rule": "Partial count vs enumerated aspect count",
            "evidence": f"{basis}; 0 Partial mappings",
        }
    else:
        shortfall = aspect_count - len(partials)
        dims["completeness"] = {
            "verdict": "PARTIAL",
            "rule": ("Partial count vs enumerated aspect count; PARTIAL "
                     "at best — a count of controls is not coverage of "
                     "aspects"),
            "evidence": (f"{basis}; {len(partials)} Partial mapping(s)"
                         + (f"; shortfall {shortfall} aspect(s) by count"
                            if shortfall > 0 else
                            "; Partial count meets the aspect count, but "
                            "that is a count comparison, not aspect "
                            "coverage")),
            "aspect_count": aspect_count,
            "partial_count": len(partials),
        }

    # 4. Recency.
    fw = (req_row or {}).get("framework") or (rows[0].get("framework")
                                              if rows else None)
    dates = [common.parse_date(r.get("Date_Accessed")) for r in rows]
    dates = [d for d in dates if d]
    if not dates or not fw:
        dims["recency"] = {
            "verdict": "UNKNOWN",
            "rule": "Date_Accessed vs Evidence Decay thresholds",
            "evidence": "no Date_Accessed values on this requirement's rows",
        }
    else:
        latest = max(dates)
        age = (common.REFERENCE_DATE - latest).days
        cls = common.DECAY_GOVERNING_CLASS.get(fw, "statute")
        threshold = common.DECAY_THRESHOLDS_DAYS[cls]
        if age <= threshold:
            verdict = "SUPPORTED"
        elif age <= 2 * threshold:
            verdict = "PARTIAL"
        else:
            verdict = "NOT SUPPORTED"
        dims["recency"] = {
            "verdict": verdict,
            "rule": (f"Evidence Decay thresholds: governing class {cls} "
                     f"({threshold}d); FRESH <= threshold, DUE <= 2x "
                     f"threshold, STALE beyond"),
            "evidence": (f"latest Date_Accessed {latest.isoformat()}, age "
                         f"{age}d at reference "
                         f"{common.REFERENCE_DATE.isoformat()}"),
            "age_days": age,
            "threshold_days": threshold,
        }

    # 5. Authenticity (weakest-link SAS rank).
    ranks = [common.SOURCE_AUTHORITY_RANK.get(r.get("Source_Type"))
             for r in rows]
    ranks = [x for x in ranks if x is not None]
    if not rows:
        dims["authenticity"] = {
            "verdict": "UNKNOWN",
            "rule": "weakest-link Source_Type rank (SAS order)",
            "evidence": "no mappings, no source to rank",
        }
    elif not ranks:
        dims["authenticity"] = {
            "verdict": "UNKNOWN",
            "rule": "weakest-link Source_Type rank (SAS order)",
            "evidence": ("Source_Type values present but none in the "
                         "rank table: "
                         + ", ".join(sorted({r.get('Source_Type', '')
                                             for r in rows}))),
        }
    else:
        weakest = max(ranks)
        if weakest == 1:
            verdict = "SUPPORTED"
        elif weakest in (2, 5):
            verdict = "PARTIAL"
        else:
            verdict = "NOT SUPPORTED"
        dims["authenticity"] = {
            "verdict": verdict,
            "rule": ("weakest-link SAS rank: 1 SUPPORTED; 2 or 5 PARTIAL; "
                     "6 NOT SUPPORTED; unranked UNKNOWN"),
            "evidence": (f"weakest Source_Type rank {weakest} over "
                         f"{len(rows)} mapping row(s); ranks present: "
                         f"{sorted(set(ranks))}"),
            "weakest_rank": weakest,
        }

    # 6. Traceability.
    urls = [r.get("Source_URL", "") for r in rows]
    if not urls or not any(u.strip() for u in urls):
        dims["traceability"] = {
            "verdict": "NOT SUPPORTED",
            "rule": "Source_URL present, syntactically valid, and present "
                    "as a source node in the graph",
            "evidence": "no Source_URL on any mapping row",
        }
    else:
        bad = [u for u in urls if not common.is_valid_url(u)]
        present = all(common.is_valid_url(u) for u in urls)
        in_graph = None
        if graph is not None:
            source_urls = {n.get("url") for n in graph.get("nodes", [])
                           if n.get("type") == "source"}
            in_graph = all(u.strip() in source_urls for u in urls if u.strip())
        if present and (in_graph is not False):
            dims["traceability"] = {
                "verdict": "PARTIAL",
                "rule": ("Source_URL present + valid + in graph; PARTIAL "
                         "is the ceiling offline — liveness was NOT "
                         "re-checked in this run"),
                "evidence": (f"{len(urls)} Source_URL(s), all syntactically "
                             f"valid"
                             + (", all present as graph source nodes"
                                if in_graph else
                                " (graph cross-check skipped)")
                             + "; liveness: NOT re-checked here. Dated "
                             "external check (audit live run 4 Dec 2026, "
                             "check_links.py): 64 URLs, 0 DEAD, 35 BLOCKED "
                             "— cited, not re-verified."),
            }
        else:
            dims["traceability"] = {
                "verdict": "NOT SUPPORTED",
                "rule": "Source_URL present, syntactically valid, and "
                        "present as a source node in the graph",
                "evidence": (f"malformed URL(s): {bad}" if bad else
                             "Source_URL(s) not present as graph source nodes"),
            }

    # 7. Independent verification.
    reviewers = sorted({r.get("Reviewer", "") for r in rows if r.get("Reviewer")})
    if not reviewers:
        dims["independent_verification"] = {
            "verdict": "NOT SUPPORTED",
            "rule": ("Reviewer filled by someone other than the package "
                     "author"),
            "evidence": "Reviewer blank on every mapping row",
        }
    elif all(r == common.PACKAGE_AUTHOR for r in reviewers):
        dims["independent_verification"] = {
            "verdict": "PARTIAL",
            "rule": ("Reviewer filled by someone other than the package "
                     "author"),
            "evidence": (f"Reviewer is the package author "
                         f"({common.PACKAGE_AUTHOR}) — self-review, not "
                         f"independent verification"),
        }
    else:
        dims["independent_verification"] = {
            "verdict": "SUPPORTED",
            "rule": ("Reviewer filled by someone other than the package "
                     "author"),
            "evidence": f"reviewer(s): {', '.join(reviewers)}",
        }

    unverified = []
    for name, dim in dims.items():
        if dim["verdict"] in ("NOT SUPPORTED", "UNKNOWN"):
            unverified.append(f"{name}: {dim['verdict']} — {dim['evidence']}")
        elif dim["verdict"] == "PARTIAL":
            unverified.append(f"{name}: PARTIAL — {dim['evidence']}")
    return {
        "requirement": req_id,
        "framework": fw,
        "dimensions": dims,
        "verdict_counts": dict(Counter(d["verdict"] for d in dims.values())),
        "remains_unverified": unverified,
    }


def run(graph=None, pkg_root=None, mapping_rows=None, requirement_rows=None,
        requirement=None):
    """Run Evidence Sufficiency Intelligence.

    ``requirement`` optionally restricts to one Req_ID (raises
    ValueError on an unknown id).
    """
    graph = graph if graph is not None else common.load_graph(pkg_root)
    map_rows = (mapping_rows if mapping_rows is not None
                else common.load_mapping_rows(pkg_root))
    req_rows = (requirement_rows if requirement_rows is not None
                else common.load_requirement_rows(pkg_root))
    req_by_id = {r["Req_ID"]: r for r in req_rows}
    rows_by_req = {}
    for r in map_rows:
        rows_by_req.setdefault(r["Req_ID"], []).append(r)

    if requirement is not None:
        if requirement not in req_by_id and requirement not in rows_by_req:
            raise ValueError(f"unknown requirement: {requirement!r}")
        targets = [requirement]
    else:
        targets = sorted(req_by_id)

    results = [evaluate_requirement(t, req_by_id.get(t),
                                    rows_by_req.get(t, []), graph)
               for t in targets]
    summary = Counter()
    for res in results:
        for dim in res["dimensions"].values():
            summary[dim["verdict"]] += 1
    return {
        "algorithm": ALGORITHM_SLUG,
        "name": ALGORITHM_NAME,
        "classification": CLASSIFICATION,
        "data": common.counts_summary(graph),
        "reference_date": common.REFERENCE_DATE.isoformat(),
        "disclaimer": ("Sufficiency is NOT compliance. These verdicts "
                       "describe properties of the recorded evidence, not "
                       "the correctness of any mapping, and no output "
                       "here says whether a duty is satisfied or an "
                       "organisation is compliant."),
        "verdict_summary_over_all_dimensions": dict(summary),
        "requirements": results,
    }
