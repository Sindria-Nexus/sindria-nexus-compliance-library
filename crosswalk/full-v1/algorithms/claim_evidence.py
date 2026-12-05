"""Claim–Evidence Consistency (supporting heuristic for Pass 6, Part 3).

Problem
-------
The designed Claim-Evidence Consistency Engine (REGULATORY_INTELLIGENCE.md)
would evaluate prose claims as predicates over the CSVs. That engine is
blocked on the absence of a machine-readable claim registry. This module
implements the honest subset that IS computable today: for each Partial
mapping row, does the ``Evidence_Examples`` text actually mention the
requirement's key terms?

Formulation (heuristic keyword overlap — labelled as such)
-----------------------------------------------------------
Key terms of a requirement = content words (length >= 4, stopwords
removed) from its ``Plain_Summary`` + ``Theme``. The evidence text is
tokenised the same way. Overlap = |key terms ∩ evidence tokens| /
|key terms| (0 when the requirement has no key terms, reported as
``no_key_terms`` rather than scored).

Labels (stated heuristic thresholds, not measurements):

* ``consistent`` — overlap >= 0.50;
* ``weak`` — 0.20 <= overlap < 0.50;
* ``inconsistent`` — overlap < 0.20.

None mappings are skipped with reason "no evidence artifacts by
construction" (their ``Evidence_Examples`` states that no artefact
exists). Rows with empty evidence text are labelled ``inconsistent``
with the note "empty evidence text" — an empty field cannot evidence
anything — but the row is still only a flag for human review.

This is a CONSISTENCY HEURISTIC, not a proof. Low overlap does NOT
prove a mapping is wrong: evidence text legitimately names artifacts
("risk register", "incident log", "transparency report") that do not
repeat the requirement's summary words, and a high overlap does not
prove the evidence is sufficient (see research-notes §3: ISO 19011
sufficiency is auditor judgment over sampled, corroborated evidence).
Every low-overlap row is a flag for human review, nothing more.

Inputs
------
The four mappings CSVs (``Req_ID``, ``Control_ID``, ``Match_Strength``,
``Evidence_Examples``) and the four requirements CSVs
(``Plain_Summary``, ``Theme``), or equivalent dicts passed via
``requirements=`` / ``mappings=``.

Outputs
-------
``run()`` returns a JSON-serialisable dict: per-row labels with the
overlap ratio and the shared/missing terms, aggregate counts, and the
flagged-for-review list. ``check_row(requirement, mapping_row)`` scores
a single row (used by the tests, including the misleading-similarity
adversarial case).

Assumptions
-----------
* Keyword overlap approximates "the evidence text is about the same
  subject as the requirement". Synonyms, paraphrase, and artifact
  naming all defeat it — that is why the output is a review queue.
* Theme words are part of the requirement's key terms (the theme is
  the package's own subject label for the row).

Limitations
-----------
* No stemming beyond lower-casing and hyphen handling; "assessment"
  and "assessments" are different tokens only if the plural form
  differs (both are kept as written; the tokeniser strips a trailing
  "s" on words longer than 4 characters as a crude normaliser).
* No claim registry exists, so prose claims in triage/methodology/README
  are NOT evaluated here — that engine remains blocked as documented.

Complexity
----------
O(M * T) for M mapping rows and T key terms per row (small constants).

Honesty classification
-----------------------
Heuristic (not a proof). It is the computable subset of the designed
Claim-Evidence Consistency Engine; the full engine (claim registry +
predicate evaluation) is not implemented, and mapping-correctness
claims remain blocked by the ISO/IEC 42001 standard text never having
been read.
"""

import re
from pathlib import Path
from . import common

ALGORITHM = {
    "id": "claim-evidence",
    "name": "Claim-Evidence Consistency Heuristic",
    "classification": "heuristic (not a proof)",
}

__all__ = ["ALGORITHM", "run", "check_row", "key_terms"]

_STOPWORDS = frozenset(
    "a an the and or of to in on for with by from as at is are was were be "
    "been being it its this that these those which who whom whose shall must "
    "may will would can could should not no nor if then than when where "
    "under over into per each any all both either neither such other same "
    "more most less least only also have has had do does did their there "
    "here after before between through during about against without within "
    "upon among towards toward upon they them he she we you his her our "
    "your my mine ours theirs itself themselves him her year years day days "
    "date once every".split())

_TOKEN_RE = re.compile(r"[a-z][a-z\-]{2,}")


def _norm_token(w):
    w = w.lower().replace("-", " ")
    out = []
    for part in w.split():
        # "summaries" -> "summary", "modalities" -> "modality": the
        # naive trailing-s strip would otherwise produce "summarie",
        # a token that can never match the singular form.
        if len(part) > 4 and part.endswith("ies"):
            part = part[:-3] + "y"
        elif len(part) > 4 and part.endswith("s") and not part.endswith("ss"):
            part = part[:-1]
        out.append(part)
    return out


def key_terms(req):
    """Content words (length >= 4, stopwords removed) from a
    requirement's Plain_Summary + Theme."""
    text = ((req or {}).get("Plain_Summary") or "") + " " + \
        ((req or {}).get("Theme") or "")
    terms = set()
    for w in _TOKEN_RE.findall(text.lower()):
        if w in _STOPWORDS:
            continue
        for part in _norm_token(w):
            if len(part) >= 4 and part not in _STOPWORDS:
                terms.add(part)
    return terms


def check_row(req, mapping_row):
    """Score one mapping row. Returns a dict with label, overlap, and
    the shared / missing key terms."""
    if (mapping_row or {}).get("Match_Strength") != "Partial":
        return {"requirement": (mapping_row or {}).get("Req_ID"),
                "control": (mapping_row or {}).get("Control_ID"),
                "label": "skipped",
                "reason": "None mapping: no evidence artifacts by "
                          "construction.",
                "overlap": None}
    terms = key_terms(req)
    if not terms:
        return {"requirement": (mapping_row or {}).get("Req_ID"),
                "control": (mapping_row or {}).get("Control_ID"),
                "label": "no_key_terms",
                "reason": "Requirement text yields no key terms; cannot "
                          "be scored.",
                "overlap": None}
    evidence = (mapping_row or {}).get("Evidence_Examples") or ""
    ev_tokens = set()
    for w in _TOKEN_RE.findall(evidence.lower()):
        ev_tokens.update(_norm_token(w))
    shared = terms & ev_tokens
    overlap = round(len(shared) / len(terms), 3)
    if not evidence.strip():
        label, reason = "inconsistent", "empty evidence text"
    elif overlap >= 0.50:
        label, reason = "consistent", "evidence mentions >= half the key terms"
    elif overlap >= 0.20:
        label, reason = "weak", "evidence mentions some key terms only"
    else:
        label, reason = "inconsistent", (
            "evidence mentions < 20% of the key terms; flag for human "
            "review (artifact naming may explain it — see module docstring)")
    return {"requirement": (mapping_row or {}).get("Req_ID"),
            "control": (mapping_row or {}).get("Control_ID"),
            "label": label, "overlap": overlap,
            "shared_terms": sorted(shared),
            "missing_terms": sorted(terms - ev_tokens),
            "reason": reason}


def _find_pkg_root(start=None):
    here = Path(start).resolve() if start else Path(__file__).resolve().parent
    for cand in [here, *here.parents]:
        if (cand / "graph" / "graph.json").exists() and \
                (cand / "california-preview" / "data").exists():
            return cand
    return Path(__file__).resolve().parent.parent


def _load(pkg_root, requirements=None, mappings=None):
    import csv
    reqs = {}
    if requirements is not None:
        for r in requirements:
            reqs[r["Req_ID"]] = dict(r)
    else:
        for rel in ("california-preview/data/ca_requirements.csv",
                    "eu-ai-act/data/eu_requirements.csv",
                    "nist-ai-rmf/data/nist_requirements.csv",
                    "colorado/data/co_requirements.csv"):
            path = Path(pkg_root) / rel
            if not path.exists():
                continue
            common.check_csv_size(path)
            with open(path, newline="", encoding="utf-8") as fh:
                for row in csv.DictReader(fh):
                    reqs[row["Req_ID"]] = row
    maps = []
    if mappings is not None:
        maps = [dict(r) for r in mappings]
    else:
        for rel in ("california-preview/data/ca_mappings.csv",
                    "eu-ai-act/data/eu_mappings.csv",
                    "nist-ai-rmf/data/nist_mappings.csv",
                    "colorado/data/co_mappings.csv"):
            path = Path(pkg_root) / rel
            if not path.exists():
                continue
            common.check_csv_size(path)
            with open(path, newline="", encoding="utf-8") as fh:
                maps.extend(csv.DictReader(fh))
    return reqs, maps


def run(graph_path=None, requirements=None, mappings=None, pkg_root=None,
        **kwargs):
    """Run the Claim-Evidence Consistency Heuristic over all mapping rows."""
    if pkg_root is None:
        pkg_root = _find_pkg_root(
            Path(graph_path).parent.parent if graph_path else None)
    reqs, maps = _load(pkg_root, requirements=requirements, mappings=mappings)
    rows = []
    for r in maps:
        req = reqs.get(r.get("Req_ID"))
        if req is None:
            rows.append({"requirement": r.get("Req_ID"),
                         "control": r.get("Control_ID"),
                         "label": "skipped",
                         "reason": "Requirement id not found in "
                                   "requirements CSVs.",
                         "overlap": None})
            continue
        rows.append(check_row(req, r))
    counts = {"consistent": 0, "weak": 0, "inconsistent": 0,
              "skipped": 0, "no_key_terms": 0}
    for row in rows:
        counts[row["label"]] = counts.get(row["label"], 0) + 1
    flagged = [r for r in rows if r["label"] == "inconsistent"]
    flagged.sort(key=lambda r: (r["overlap"] if r["overlap"] is not None
                                else -1, r["requirement"], r["control"]))
    return {
        "algorithm": ALGORITHM,
        "mapping_rows_examined": len(rows),
        "counts_by_label": counts,
        "rows": rows,
        "flagged_for_human_review": flagged,
        "disclaimer": "Consistency HEURISTIC, not a proof. Low overlap "
                      "flags a row for human review; it does not prove "
                      "the mapping wrong, and high overlap does not prove "
                      "the evidence sufficient. Evidence text legitimately "
                      "names artifacts that do not repeat the "
                      "requirement's words.",
    }


if __name__ == "__main__":
    import json
    print(json.dumps(run(), indent=2))
