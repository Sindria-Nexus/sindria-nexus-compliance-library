"""Gap/Strength Contradiction Detector (Pass 7 Phase 1; Phase 2 Algorithm A core).

Problem
-------
A mapping row carries a verdict (``Match_Strength``: Partial / None /
Full) and prose that must agree with it (``Gap``, ``Rationale``,
``Evidence_Examples``, ``Source_Type`` / ``Source_URL``). Before this
module, no algorithm in the suite read ``Gap``/``Rationale`` against
``Match_Strength`` at all: a Partial row could state in its own Gap
that its control addresses nothing, and nothing would notice. That
coverage gap was benchmark F-3 (``unsupported-mapping`` /
``gap_contradiction_flagged``): the benchmark FAILed because the
capability did not exist. This module closes it.

Formulation (deterministic lexical rules — labelled as such)
------------------------------------------------------------
Prose is split into sentences. Each sentence is classified by
narrow, literal phrase patterns (not by similarity: no claim of
legal equivalence is made from semantic similarity anywhere here):

* ``total_denial`` — the sentence denies help altogether, e.g.
  "does not address any part", "no overlap", "addresses nothing",
  "unrelated to this requirement", "neither performs nor partly
  performs". Aspect-specific denials ("does not prohibit", "does not
  establish a quality management system") are NOT total denials:
  stating the boundary of partial help is the normal language of a
  Partial row's Gap, and matching it would flood real rows.
* ``partial_help`` — the sentence claims partial help, e.g.
  "partly helps", "partly evidences", "partially addresses",
  "helps by", "addresses part". A partial-help phrase counts only
  when it is NOT negated: a negation word (not / no / never /
  neither / nor / cannot / does not / without) in the SAME CLAUSE
  as the phrase voids it ("neither performs nor partly performs"
  is a denial, not a claim of help; but "does not prohibit a
  practice, but it partly helps" keeps its help claim, because the
  "not" belongs to the prohibition clause).
* ``no_evidence`` — the Evidence_Examples text states no evidence
  exists, e.g. "None — no evidence", "no evidence from this
  control", "No artefact exists under this section".
* ``equivalence`` — an overstated equivalence claim, e.g. "fully
  satisfies", "fully addresses", "is equivalent to", "identical to".
  Negated forms ("does not fully satisfy") do NOT count: they are
  partial-help language, consistent with Partial.

Row-level rules (each firing produces one finding; a row can carry
several findings of different kinds):

* ``partial_strength_total_denial`` — Partial verdict, but Gap or
  Rationale carries a total-denial sentence.
* ``none_strength_partial_help`` — None verdict, but Gap or
  Rationale carries a (non-negated) partial-help sentence.
* ``partial_strength_no_evidence`` — Partial verdict, but
  Evidence_Examples states no evidence exists.
* ``none_strength_substantive_evidence`` — None verdict, but
  Evidence_Examples names concrete artifacts with NO disclaimer
  that they fail to evidence the requirement (no "no artefact
  exists", "would evidence", "shows the gap", "no ... counterpart",
  "none of these evidences", "is not ... evidence"). The package
  convention is that None rows' Evidence_Examples may name what
  *would* evidence the control; only unqualified artifact-naming
  is flagged.
* ``gap_rationale_disagreement`` — Gap carries a total-denial
  sentence while Rationale carries a partial-help sentence, or
  vice versa.
* ``overstated_equivalence`` — Gap, Rationale, or Evidence_Examples
  carries a (non-negated) equivalence claim. No row in this package
  is Full, so any equivalence claim contradicts its verdict.
* ``source_claim_contradicted`` — Gap or Rationale says the source
  was not read / not verified ("not read", "could not verify",
  "not verified", "unverified", "no direct read", "not opened")
  while ``Source_Type`` asserts a direct read ("Official text
  read"); or ``Source_URL`` is empty while ``Source_Type`` asserts
  a read.
* ``full_strength_not_full`` — Full verdict, but Gap or Rationale
  carries a total-denial or partial-help sentence (defensive: the
  package holds 0 Full rows).

Outputs
-------
``detect_contradictions(rows)`` returns a list of finding dicts,
sorted by (Req_ID, Control_ID, kind). Every finding carries the
row id (``"REQ_ID x CONTROL_ID"``), the fields involved, the
verdict, and a human-readable reason quoting the offending
sentence — no silent boolean. ``run()`` wraps it over the real
CSVs (or injected rows) and returns counts plus the findings.
Findings are REVIEW ITEMS, not errors: a finding never proves a
mapping wrong, and the verification script reports the finding
count without failing on it.

Assumptions and limits
-----------------------
* Lexical, not semantic: paraphrase defeats it, and it cannot judge
  whether a Gap's boundary statement is fair — that needs a human
  read of the legal text. Every finding is a flag for human review.
* The None-row Evidence_Examples convention (name what *would*
  evidence the control, with a disclaimer) is taken as legitimate:
  the ``none_strength_substantive_evidence`` rule fires only on
  unqualified artifact-naming. If the convention changes, the
  disclaimer list in ``_EVIDENCE_DISCLAIMER`` must change with it.
* The ISO/IEC 42001 standard text was never read for any row; this
  detector checks internal prose consistency only. It says nothing
  about whether a mapping is legally correct.
* Deterministic, standard library only, no network. Row order in
  the output is sorted, never input order.

Inputs
------
Mapping-row dicts with the CSV columns (``Req_ID``,
``Control_ID``, ``Match_Strength``, ``Gap``, ``Rationale``,
``Evidence_Examples``, ``Source_URL``, ``Source_Type``), as
produced by ``csv.DictReader`` over the four mappings CSVs or by
``benchmarks/datasets.py`` ``map_row``. Missing fields are treated
as empty strings; an unknown ``Match_Strength`` value is skipped
with no finding (a loud skip would need a verdict vocabulary the
detector does not own).

Algorithm A extension (Pass 7 Phase 2 — Contradiction Intelligence
Engine)
----------------------------------------------------------------------
Phase 1 (``detect_contradictions`` / ``check_row``) is preserved
exactly: its API, finding schema and calibrated real-data output
(6 findings on the 387 real rows) are unchanged. The engine adds
two layers that Phase 1 deliberately did not have, behind new
functions so the Phase 1 contract cannot drift:

* ``check_row_extended(row)`` — row-level kinds Phase 1 did not
  cover: ``missing_evidence`` (Partial verdict, empty
  Evidence_Examples), ``unsupported_compliance_claim`` (Partial
  verdict with empty Gap AND empty Rationale — no reasoning at
  all), ``evidence_gap_conflict`` (Gap/Rationale claim partial
  help while Evidence_Examples states no evidence exists).
* ``detect_cross_row_contradictions(rows)`` — contradictions that
  only exist between rows: ``duplicate_row_conflicting_strength``
  (same Req_ID x Control_ID with two different verdicts),
  ``control_incompatible_requirements`` (one control claimed
  Partial for two requirements while the prose denies an aspect
  for one and affirms the same aspect for the other — a
  lexical-heuristic candidate, labelled as such),
  ``equivalent_classification_conflict`` (prose claims requirement
  X is equivalent to requirement Y while their Partial control
  sets differ — the equivalence claim conflicts with the
  mapping verdicts).
* ``contradiction_report(rows)`` — the full engine output:
  Phase 1 + extended + cross-row findings, grouped by kind and
  by severity (HIGH / MEDIUM / LOW), each finding carrying the
  row, the fields, and the reasoning. Findings remain REVIEW
  ITEMS, not errors: nothing here proves a mapping wrong.

Mathematical / computational foundation
----------------------------------------
Row-level detection is deterministic lexical rule matching over
sentence-classified prose (Phase 1 design, unchanged). Cross-row
detection is set comparison over the mapping relation: duplicate
detection is exact key equality on (Req_ID, Control_ID) with
differing verdicts; equivalence-conflict detection compares
Partial control sets (symmetric difference); the incompatible-
requirements check is aspect-set intersection: for a shared
control, the denied-aspect set of one row's prose intersected
with the affirmed-aspect set of another row's prose, over a
small curated aspect lexicon. All three are O(R^2) worst case
only within a shared control's rows (R = rows per control, small
in practice); the duplicate check is O(R) via a dict.

What existing approaches fail to accomplish
--------------------------------------------
Phase 1 reads one row at a time: it cannot see a control claimed
to do opposite things for two requirements, two verdicts for one
row, or an equivalence claim contradicted by the control sets.
The claim-evidence heuristic (Pass 6) and algorithm 3 read
evidence text for keyword overlap only; neither reads Gap /
Rationale against the verdict, and neither compares rows. No
prior module grouped findings by severity or produced an
explainable report.

Novel contribution and literature comparison
---------------------------------------------
Classification: (b) original implementation of a known idea.
Contradiction detection over structured records is established
(e.g. data-cleaning rule systems; consistency checking in
knowledge bases), and the lexical sentence classification is an
adaptation of the Phase 1 detector. What is original here is the
application to this crosswalk's verdict/prose/evidence triple
and the cross-row aspect-set comparison over shared controls.
This is NOT a novel algorithm in the research sense, and it is
not claimed as one: it is a deterministic audit rule-set whose
value is the audit trail, not the method. No semantic or
statistical model is used; paraphrase defeats it, exactly as in
Phase 1.

Limitations
-----------
* Lexical, not semantic: paraphrase defeats every rule; the
  aspect lexicon is small and curated, so unlisted aspects are
  invisible to the incompatible-requirements check.
* The incompatible-requirements kind is a HEURISTIC candidate:
  aspect denial/affirmation is matched by phrase patterns, and
  a sentence can deny an aspect for a legitimate scoping reason
  (e.g. "does not require an annual review of the framework"
  vs "provides an annual review of the policy"). Every such
  finding needs a human read; the finding says so.
* The equivalence-conflict check only fires when the prose names
  another requirement id literally; an unnamed equivalence claim
  is invisible to it.
* Severity is a work-queue priority assigned by rule kind, not a
  measured probability of error.
* Deterministic, standard library only, no network.
"""

import csv
import re
from pathlib import Path

# D5 (Pass 7 security review): CSV size cap. This module must stay
# stdlib-only and loadable by file path — graph/build.py and
# graph/engine.py load it with importlib.spec_from_file_location
# (importing it as algorithms.contradiction would execute the
# algorithms package __init__, which imports modules that import
# graph). It therefore cannot import algorithms.common; the bound
# below mirrors algorithms/common.py MAX_CSV_BYTES (10 MB, the
# graph/build.py bound, L-5) and must be kept in step with it.
MAX_CSV_BYTES = 10 * 1024 * 1024

ALGORITHM = {
    "id": "gap-contradiction",
    "name": "Gap/Strength Contradiction Detector",
    "classification": "lexical consistency check (not a proof)",
}

# Package root is the parent of this ``algorithms/`` directory.
PKG_ROOT = Path(__file__).resolve().parent.parent

FRAMEWORK_DIRS = {"CA": "california-preview", "EU": "eu-ai-act",
                  "NIST": "nist-ai-rmf", "CO": "colorado"}
FRAMEWORK_PREFIX = {"CA": "ca", "EU": "eu", "NIST": "nist", "CO": "co"}

# ---------------------------------------------------------------- patterns
# Sentence-level patterns. Every pattern is a literal phrase, matched
# case-insensitively. TOTAL_DENIAL patterns are denials of help
# altogether; PARTIAL_HELP patterns claim partial help (negation-guarded
# by _NEGATION_WORDS); EQUIVALENCE patterns claim full equivalence
# (also negation-guarded); NO_EVIDENCE patterns state that no evidence
# exists.
_TOTAL_DENIAL = (
    r"does not address any part",
    r"does not address any\b",
    r"addresses nothing",
    r"no overlap",
    r"unrelated to (this|the) requirement",
    r"is unrelated",
    r"does not help\b",
    r"does not cover any part",
    r"no part of (this|the) requirement",
    r"addresses no part",
    r"neither performs nor partly performs",
    r"does not address\b.{0,20}\bat all",
    r"provides no\b",
    r"offers no\b",
)
_PARTIAL_HELP = (
    r"partly helps",
    r"partly performs",
    r"partly evidences",
    r"partly satisfies",
    r"partly addresses",
    r"partially helps",
    r"partially addresses",
    r"partially satisfies",
    r"partially covers",
    r"partly covers",
    r"helps by",
    r"does address",
    r"addresses part",
    r"covers part",
    # "in part" only counts attached to a help verb or "only": the bare
    # phrase also occurs in denials ("does not satisfy, even in part",
    # CA-FEHA-11009 x 6.1.4), which must not read as a help claim.
    r"\bonly in part\b",
    r"satisfies in part",
    r"satisfied in part",
    r"helps in part",
    r"covers in part",
    r"some overlap",
    r"\bpartly\b",
    r"\bpartially\b",
)
_NO_EVIDENCE = (
    r"none\s*[—\-]\s*no evidence",
    r"no evidence from",
    r"no artefact exists under this",
    r"no artifact arises under this",
    r"no applicable evidence",
)
_EQUIVALENCE = (
    r"fully satisfies",
    r"fully addresses",
    r"completely satisfies",
    r"fully covers",
    r"entirely covers",
    r"is equivalent to",
    r"\bidentical to\b",
    r"exactly the same as",
)
# A sentence that says the cited source was NOT read / verified.
_SOURCE_NOT_READ = (
    r"not read",
    r"could not verify",
    r"not verified",
    r"\bunverified\b",
    r"no direct read",
    r"not opened",
    r"never read",
)
# Words that, appearing within five words before a PARTIAL_HELP or
# EQUIVALENCE match, negate the claim ("neither performs nor partly
# performs", "does not fully satisfy").
_NEGATION_WORDS = frozenset({
    "not", "no", "never", "neither", "nor", "cannot", "can't",
    "doesn't", "isn't", "without", "n't",
})
# Evidence_Examples disclaimers: when a None row's evidence text
# carries one of these, it is the package's "would evidence the
# control" convention, not a claim that artifacts evidence the
# requirement — so it is NOT substantive evidence for the verdict.
_EVIDENCE_DISCLAIMER = re.compile(
    r"no (artefact|artifact|applicable evidence)|would evidence|"
    r"shows the gap|no .* counterpart|none of these evidences|"
    r"is not .* evidence|not .* evidence:|no .* exists|"
    r"no .* arises|does not evidence|no evidence",
    re.I)
# Source_Type values that assert the source text was directly read.
_READ_ASSERTING_SOURCE_TYPES = frozenset({
    "Official text read",
    "Court/docket record directly read",
})

_TOTAL_DENIAL_RE = [re.compile(p, re.I) for p in _TOTAL_DENIAL]
_PARTIAL_HELP_RE = [re.compile(p, re.I) for p in _PARTIAL_HELP]
_NO_EVIDENCE_RE = [re.compile(p, re.I) for p in _NO_EVIDENCE]
_EQUIVALENCE_RE = [re.compile(p, re.I) for p in _EQUIVALENCE]
_SOURCE_NOT_READ_RE = [re.compile(p, re.I) for p in _SOURCE_NOT_READ]


def _sentences(text):
    """Split prose into sentences on '. ' / '; ' boundaries."""
    return [s.strip() for s in re.split(r"[.;]\s+", text or "")
            if s.strip()]


def _is_negated(text, match):
    """True if a negation word governs the match.

    Only negations in the SAME CLAUSE count: the text before the
    match is cut at the last clause boundary (",", ";", em dash, or
    "but"), and the words after that boundary are checked. This
    matters because a Gap routinely denies one thing and claims
    partial help for another in one sentence ("it does not prohibit
    a practice, but it partly helps by surfacing the harms"): the
    "not" belongs to the prohibition clause, not to the help claim.
    A bare "neither ... nor partly performs" has no clause boundary,
    so its negations still govern the phrase.
    """
    before = text[:match.start()]
    parts = re.split(r"[,;—]|\bbut\b", before)
    clause = parts[-1].lower()
    words = re.findall(r"[a-z']+", clause)
    return any(w in _NEGATION_WORDS for w in words)


def _find(text, compiled, negation_guarded=False):
    """(pattern, matched text) pairs found in ``text``.

    With ``negation_guarded``, a match governed by a negation word
    in the same clause is skipped (the phrase is denied, not
    claimed). See :func:`_is_negated`.
    """
    hits = []
    for rx in compiled:
        for m in rx.finditer(text or ""):
            if negation_guarded and _is_negated(text, m):
                continue
            hits.append((rx.pattern, m.group(0)))
    return hits


def _classify_sentence(sentence):
    """Signal classes present in one sentence."""
    return {
        "total_denial": bool(_find(sentence, _TOTAL_DENIAL_RE)),
        "partial_help": bool(_find(sentence, _PARTIAL_HELP_RE,
                                   negation_guarded=True)),
        "equivalence": bool(_find(sentence, _EQUIVALENCE_RE,
                                  negation_guarded=True)),
    }


def _field_signals(text):
    """OR of the sentence classifications across a field's text."""
    out = {"total_denial": False, "partial_help": False,
           "equivalence": False}
    for sentence in _sentences(text):
        for key, present in _classify_sentence(sentence).items():
            out[key] = out[key] or present
    return out


def _first_sentence_with(text, compiled, negation_guarded=False):
    """First sentence containing a match, for quoting in a finding."""
    for sentence in _sentences(text):
        if _find(sentence, compiled, negation_guarded):
            return sentence
    return ""


def _finding(row, kind, fields, reason, evidence=""):
    """One explainable finding: row id, fields, verdict, reason."""
    return {
        "row_id": "%s x %s" % (row.get("Req_ID", ""),
                               row.get("Control_ID", "")),
        "req_id": row.get("Req_ID", ""),
        "control_id": row.get("Control_ID", ""),
        "kind": kind,
        "fields": list(fields),
        "strength": row.get("Match_Strength", ""),
        "reason": reason,
        "evidence": evidence[:300],
    }


def check_row(row):
    """Findings for a single mapping row (dict). Empty list: no
    contradiction detected. Never raises on missing/odd fields."""
    strength = (row.get("Match_Strength") or "").strip()
    if strength not in ("Partial", "None", "Full"):
        return []
    gap = row.get("Gap") or ""
    rationale = row.get("Rationale") or ""
    evidence = row.get("Evidence_Examples") or ""
    source_type = (row.get("Source_Type") or "").strip()
    source_url = (row.get("Source_URL") or "").strip()

    gap_sig = _field_signals(gap)
    rat_sig = _field_signals(rationale)
    findings = []

    # (b) Partial verdict, total denial in Gap/Rationale.
    for field, text, sig in (("Gap", gap, gap_sig),
                             ("Rationale", rationale, rat_sig)):
        if strength == "Partial" and sig["total_denial"]:
            findings.append(_finding(
                row, "partial_strength_total_denial",
                ["Match_Strength", field],
                "Match_Strength is Partial, but %s states the control "
                "addresses nothing for this requirement — a Partial "
                "verdict needs at least partial help." % field,
                _first_sentence_with(text, _TOTAL_DENIAL_RE)))

    # (a) None verdict, partial help claimed in Gap/Rationale.
    for field, text, sig in (("Gap", gap, gap_sig),
                             ("Rationale", rationale, rat_sig)):
        if strength == "None" and sig["partial_help"]:
            findings.append(_finding(
                row, "none_strength_partial_help",
                ["Match_Strength", field],
                "Match_Strength is None, but %s claims the control "
                "partly helps this requirement — a None verdict needs "
                "no help at all." % field,
                _first_sentence_with(text, _PARTIAL_HELP_RE,
                                     negation_guarded=True)))

    # (c) Evidence_Examples against the verdict.
    if strength == "Partial" and _find(evidence, _NO_EVIDENCE_RE):
        findings.append(_finding(
            row, "partial_strength_no_evidence",
            ["Match_Strength", "Evidence_Examples"],
            "Match_Strength is Partial, but Evidence_Examples states "
            "no evidence exists — a Partial verdict needs evidence "
            "of at least partial help.",
            _first_sentence_with(evidence, _NO_EVIDENCE_RE)))
    if strength == "None" and evidence.strip() \
            and not _EVIDENCE_DISCLAIMER.search(evidence):
        findings.append(_finding(
            row, "none_strength_substantive_evidence",
            ["Match_Strength", "Evidence_Examples"],
            "Match_Strength is None, but Evidence_Examples names "
            "concrete artifacts with no disclaimer that they fail to "
            "evidence the requirement — the text reads as if "
            "supporting evidence exists.",
            evidence.strip()))

    # (d) Gap and Rationale disagree with each other.
    if (gap_sig["total_denial"] and rat_sig["partial_help"]) or \
            (gap_sig["partial_help"] and rat_sig["total_denial"]):
        findings.append(_finding(
            row, "gap_rationale_disagreement",
            ["Gap", "Rationale"],
            "Gap and Rationale disagree: one states the control "
            "addresses nothing for this requirement while the other "
            "claims it partly helps.",
            "Gap: %s | Rationale: %s"
            % (_first_sentence_with(gap, _TOTAL_DENIAL_RE)
               or _first_sentence_with(gap, _PARTIAL_HELP_RE,
                                       negation_guarded=True),
               _first_sentence_with(rationale, _TOTAL_DENIAL_RE)
               or _first_sentence_with(rationale, _PARTIAL_HELP_RE,
                                       negation_guarded=True))))

    # (e) Overstated equivalence claims in any prose field.
    for field, text in (("Gap", gap), ("Rationale", rationale),
                        ("Evidence_Examples", evidence)):
        if _find(text, _EQUIVALENCE_RE, negation_guarded=True):
            findings.append(_finding(
                row, "overstated_equivalence",
                [field],
                "%s claims full equivalence ('%s') for a %s verdict — "
                "no row in this package is Full, so equivalence "
                "language overstates the verdict."
                % (field,
                   _find(text, _EQUIVALENCE_RE,
                         negation_guarded=True)[0][1],
                   strength),
                _first_sentence_with(text, _EQUIVALENCE_RE,
                                     negation_guarded=True)))

    # Source references against the verdict/prose.
    for field, text in (("Gap", gap), ("Rationale", rationale)):
        if source_type in _READ_ASSERTING_SOURCE_TYPES and \
                _find(text, _SOURCE_NOT_READ_RE):
            findings.append(_finding(
                row, "source_claim_contradicted",
                ["Source_Type", field],
                "Source_Type asserts the source was directly read, "
                "but %s says it was not read or not verified." % field,
                _first_sentence_with(text, _SOURCE_NOT_READ_RE)))
    if not source_url and source_type in _READ_ASSERTING_SOURCE_TYPES:
        findings.append(_finding(
            row, "source_claim_contradicted",
            ["Source_Type", "Source_URL"],
            "Source_Type asserts the source was directly read, but "
            "Source_URL is empty — there is nothing the read could "
            "have read.",
            ""))

    # Defensive: a Full verdict contradicted by its own prose.
    if strength == "Full" and (gap_sig["total_denial"]
                               or rat_sig["total_denial"]
                               or gap_sig["partial_help"]
                               or rat_sig["partial_help"]):
        findings.append(_finding(
            row, "full_strength_not_full",
            ["Match_Strength", "Gap", "Rationale"],
            "Match_Strength is Full, but Gap/Rationale describe only "
            "partial help or no help at all.",
            _first_sentence_with(gap, _TOTAL_DENIAL_RE)
            or _first_sentence_with(gap, _PARTIAL_HELP_RE,
                                    negation_guarded=True)))

    return findings


def detect_contradictions(rows):
    """Findings over an iterable of mapping-row dicts.

    Returns a list of finding dicts (row id, kind, fields involved,
    verdict, reason, quoted evidence), sorted by (Req_ID,
    Control_ID, kind) so output is deterministic regardless of
    input order. Rows with an unknown Match_Strength are skipped.
    """
    findings = []
    for row in rows or []:
        findings.extend(check_row(row))
    findings.sort(key=lambda f: (f["req_id"], f["control_id"],
                                 f["kind"]))
    return findings


def _load_real_mappings(pkg_root):
    """All four mappings CSVs as row dicts (package data)."""
    rows = []
    for fw, directory in FRAMEWORK_DIRS.items():
        path = Path(pkg_root) / directory / "data" / (
            FRAMEWORK_PREFIX[fw] + "_mappings.csv")
        if path.stat().st_size > MAX_CSV_BYTES:
            raise ValueError(
                f"{path}: exceeds the {MAX_CSV_BYTES}-byte CSV size cap; "
                "refusing to load it")
        with open(path, newline="", encoding="utf-8") as f:
            rows.extend(csv.DictReader(f))
    return rows


def run(mappings=None, pkg_root=None, **kwargs):
    """Run the detector over mapping rows.

    ``mappings``: injected row dicts (benchmarks / tests). When
    omitted, the four real mappings CSVs under ``pkg_root`` (default:
    the package root) are read. Returns a JSON-serialisable dict:
    rows scored, findings, per-kind counts, and the flagged row ids.
    """
    if mappings is None:
        root = Path(pkg_root) if pkg_root is not None else PKG_ROOT
        rows = _load_real_mappings(root)
    else:
        rows = list(mappings)
    findings = detect_contradictions(rows)
    kinds = {}
    for finding in findings:
        kinds[finding["kind"]] = kinds.get(finding["kind"], 0) + 1
    flagged = sorted({f["row_id"] for f in findings})
    return {
        "algorithm": ALGORITHM["name"],
        "rows_scored": len(rows),
        "findings_count": len(findings),
        "flagged_rows": flagged,
        "counts_by_kind": kinds,
        "findings": findings,
    }


# ------------------------------------------------------- Algorithm A engine
# Pass 7 Phase 2 — Contradiction Intelligence Engine. Phase 1
# (detect_contradictions / check_row) is untouched above; everything
# below is additive, so the Phase 1 API, finding schema and
# calibrated real-data output cannot drift.

ALGORITHM_A = {
    "id": "contradiction-intelligence",
    "name": "Contradiction Intelligence Engine",
    "classification": ("(b) original implementation of a known idea — "
                       "deterministic consistency-rule auditing over the "
                       "verdict/prose/evidence triple, extended "
                       "cross-row; NOT a novel algorithm"),
}

# Severity is a work-queue priority by rule kind, not a measured
# probability of error.
SEVERITY = {
    "partial_strength_total_denial": "HIGH",
    "full_strength_not_full": "HIGH",
    "duplicate_row_conflicting_strength": "HIGH",
    "none_strength_partial_help": "MEDIUM",
    "gap_rationale_disagreement": "MEDIUM",
    "overstated_equivalence": "MEDIUM",
    "source_claim_contradicted": "MEDIUM",
    "control_incompatible_requirements": "MEDIUM",
    "equivalent_classification_conflict": "MEDIUM",
    "evidence_gap_conflict": "MEDIUM",
    "partial_strength_no_evidence": "LOW",
    "none_strength_substantive_evidence": "LOW",
    "missing_evidence": "LOW",
    "unsupported_compliance_claim": "LOW",
}

# Aspect lexicon for the incompatible-requirements check: aspects a
# control's prose may deny for one requirement and affirm for
# another. Deliberately small and curated; unlisted aspects are
# invisible to the check (documented limitation).
_ASPECTS = {
    "annual review": ("annual review", "yearly review",
                      "review at least once a year"),
    "risk assessment": ("risk assessment", "impact assessment"),
    "incident reporting": ("incident report", "incident reporting",
                           "report incidents", "reporting of incidents"),
    "transparency": ("transparency", "disclosure to the public",
                     "public disclosure"),
    "human oversight": ("human oversight", "human review"),
    "data governance": ("data governance",),
}
_DENIAL_VERB_RE = re.compile(
    r"\b(does not|do not|doesn't|never|not)\s+"
    r"(require|cover|address|include|impose|provide|perform)\b", re.I)
_DENIAL_AFTER_RE = re.compile(
    r"\b(is not|are not)\s+(required|covered|addressed|included|"
    r"imposed|provided)\b", re.I)
_AFFIRM_VERB_RE = re.compile(
    r"\b(requires?|provides?|address(es|ing)?|covers?|imposes?|"
    r"partly|must)\b", re.I)
# Equivalence phrases that name another requirement, e.g. "is
# equivalent to CA-SB53-22757-12".
_EQUIV_NAMING_RE = re.compile(
    r"(is equivalent to|same duty as|identical to|"
    r"same requirement as)\s+([A-Z]{2}-[A-Z0-9][A-Z0-9\-]*)", re.I)


def _aspect_signals(text):
    """{aspect: 'denied' | 'affirmed'} per sentence-aggregated prose.

    A sentence denies an aspect only when a denial verb directly
    governs the aspect phrase ("does not require an annual review",
    "annual review is not required"). Loose scoping language
    ("it is a privacy risk assessment, not a general AI risk
    assessment method") does NOT count: "X is not Y" denies the
    identity, not the aspect. A sentence affirms an aspect when an
    affirming verb governs the aspect phrase ("requires a defined
    risk assessment method", "provides an annual review process").
    """
    out = {}
    for sentence in _sentences(text):
        lowered = sentence.lower()
        for aspect, phrases in _ASPECTS.items():
            for phrase in phrases:
                start = 0
                while True:
                    idx = lowered.find(phrase, start)
                    if idx < 0:
                        break
                    start = idx + len(phrase)
                    # Denial: "does not require <aspect>" within
                    # 60 chars before, or "<aspect> is not
                    # required/covered/..." within 40 chars after.
                    before = lowered[max(0, idx - 60):idx]
                    after = lowered[idx + len(phrase):
                                    idx + len(phrase) + 40]
                    denied = bool(_DENIAL_VERB_RE.search(before)) or \
                        bool(_DENIAL_AFTER_RE.search(after))
                    # Affirmation: an affirming verb within 60
                    # chars before the aspect phrase.
                    affirmed = bool(_AFFIRM_VERB_RE.search(before))
                    if denied:
                        out[aspect] = "denied"
                    elif affirmed:
                        out.setdefault(aspect, "affirmed")
    return out


def check_row_extended(row):
    """Extended row-level findings (Phase 1 does NOT cover these).

    Returns findings in the same schema as :func:`check_row` for
    kinds ``missing_evidence``, ``unsupported_compliance_claim``
    and ``evidence_gap_conflict``. Never raises on missing fields.
    """
    strength = (row.get("Match_Strength") or "").strip()
    if strength not in ("Partial", "None", "Full"):
        return []
    gap = row.get("Gap") or ""
    rationale = row.get("Rationale") or ""
    evidence = row.get("Evidence_Examples") or ""
    findings = []

    # Partial verdict, no evidence text at all.
    if strength == "Partial" and not evidence.strip():
        findings.append(_finding(
            row, "missing_evidence",
            ["Match_Strength", "Evidence_Examples"],
            "Match_Strength is Partial, but Evidence_Examples is "
            "empty — a Partial verdict needs at least one named "
            "artifact, record or procedure that evidences the "
            "partial help.",
            ""))

    # Partial verdict with no reasoning anywhere.
    if strength == "Partial" and not gap.strip() \
            and not rationale.strip():
        findings.append(_finding(
            row, "unsupported_compliance_claim",
            ["Match_Strength", "Gap", "Rationale"],
            "Match_Strength is Partial, but both Gap and Rationale "
            "are empty — the verdict carries no reasoning at all, "
            "so the compliance claim is unsupported by any text in "
            "this row.",
            ""))

    # Prose claims partial help while the evidence text says there
    # is none: the two fields contradict each other.
    gap_sig = _field_signals(gap)
    rat_sig = _field_signals(rationale)
    if (gap_sig["partial_help"] or rat_sig["partial_help"]) \
            and _find(evidence, _NO_EVIDENCE_RE):
        findings.append(_finding(
            row, "evidence_gap_conflict",
            ["Gap", "Rationale", "Evidence_Examples"],
            "Gap/Rationale claim the control partly helps this "
            "requirement, but Evidence_Examples states no evidence "
            "exists — the evidence field contradicts the prose.",
            _first_sentence_with(evidence, _NO_EVIDENCE_RE)))

    return findings


def detect_cross_row_contradictions(rows):
    """Contradictions that only exist BETWEEN rows.

    Returns finding dicts in the Phase 1 schema, plus
    ``related_row_id`` / ``related_req_id`` on findings that span
    two rows. Sorted by (req_id, control_id, kind) for
    determinism. Kinds: ``duplicate_row_conflicting_strength``,
    ``control_incompatible_requirements``,
    ``equivalent_classification_conflict``.
    """
    rows = list(rows or [])
    findings = []

    # (1) Same (Req_ID, Control_ID) with different verdicts.
    by_key = {}
    for row in rows:
        key = (row.get("Req_ID", ""), row.get("Control_ID", ""))
        by_key.setdefault(key, []).append(row)
    for (req_id, control_id), group in sorted(by_key.items()):
        strengths = sorted({(r.get("Match_Strength") or "").strip()
                            for r in group})
        if len(strengths) > 1:
            findings.append(_finding(
                group[0], "duplicate_row_conflicting_strength",
                ["Req_ID", "Control_ID", "Match_Strength"],
                "The same requirement x control pair carries "
                "conflicting verdicts (%s) in different rows — at "
                "most one verdict can be right, and a reader cannot "
                "tell which." % ", ".join(strengths),
                "verdicts: %s" % ", ".join(strengths)))

    # Partial control sets per requirement, for the equivalence check.
    partial_sets = {}
    for row in rows:
        if (row.get("Match_Strength") or "").strip() == "Partial":
            partial_sets.setdefault(row.get("Req_ID", ""), set()).add(
                row.get("Control_ID", ""))

    # (2) One control, two requirements, opposite aspect claims.
    by_control = {}
    for row in rows:
        if (row.get("Match_Strength") or "").strip() == "Partial":
            by_control.setdefault(row.get("Control_ID", ""), []).append(row)
    for control_id, group in sorted(by_control.items()):
        for i, row_a in enumerate(group):
            sig_a = _aspect_signals(
                (row_a.get("Gap") or "") + " " +
                (row_a.get("Rationale") or ""))
            if not sig_a:
                continue
            for row_b in group[i + 1:]:
                if row_a.get("Req_ID") == row_b.get("Req_ID"):
                    continue
                sig_b = _aspect_signals(
                    (row_b.get("Gap") or "") + " " +
                    (row_b.get("Rationale") or ""))
                clash = sorted({a for a, s in sig_a.items()
                                if s == "denied"
                                and sig_b.get(a) == "affirmed"}
                               | {a for a, s in sig_b.items()
                                  if s == "denied"
                                  and sig_a.get(a) == "affirmed"})
                if not clash:
                    continue
                finding = _finding(
                    row_a, "control_incompatible_requirements",
                    ["Control_ID", "Gap", "Rationale"],
                    "Control %s is claimed Partial for both %s and "
                    "%s, but the prose denies %s for one requirement "
                    "while affirming it for the other — the control "
                    "cannot both require and not require the same "
                    "aspect. HEURISTIC CANDIDATE: aspect "
                    "denial/affirmation is phrase-matched, so a "
                    "legitimate scoping difference can look like a "
                    "clash; a human read of both rows is required."
                    % (control_id, row_a.get("Req_ID", ""),
                       row_b.get("Req_ID", ""), ", ".join(clash)),
                    "aspect(s): %s" % ", ".join(clash))
                finding["related_row_id"] = "%s x %s" % (
                    row_b.get("Req_ID", ""), control_id)
                finding["related_req_id"] = row_b.get("Req_ID", "")
                findings.append(finding)

    # (3) Prose claims requirement equivalence the control sets deny.
    for row in rows:
        prose = (row.get("Gap") or "") + " " + (row.get("Rationale") or "")
        for match in _EQUIV_NAMING_RE.finditer(prose):
            other_id = match.group(2)
            own = partial_sets.get(row.get("Req_ID", ""), set())
            other = partial_sets.get(other_id)
            if other is None or own == other:
                continue
            finding = _finding(
                row, "equivalent_classification_conflict",
                ["Gap", "Rationale", "Match_Strength"],
                "Prose claims %s is equivalent to %s ('%s'), but "
                "their Partial control sets differ (%s vs %s) — the "
                "equivalence claim conflicts with the mapping "
                "verdicts, so the two requirements are incorrectly "
                "classified as equivalent (or the prose overstates "
                "the relationship)."
                % (row.get("Req_ID", ""), other_id,
                   match.group(0), sorted(own), sorted(other)),
                match.group(0))
            finding["related_req_id"] = other_id
            findings.append(finding)

    findings.sort(key=lambda f: (f["req_id"], f["control_id"],
                                 f["kind"]))
    return findings


def contradiction_report(rows=None, pkg_root=None):
    """Full Contradiction Intelligence Engine report.

    ``rows``: injected mapping-row dicts; when omitted, the four
    real mappings CSVs are read. Returns a JSON-serialisable dict:
    Phase 1 + extended + cross-row findings, grouped by kind and
    by severity, with per-finding row, fields and reasoning.
    Findings are REVIEW ITEMS, not errors.
    """
    if rows is None:
        root = Path(pkg_root) if pkg_root is not None else PKG_ROOT
        rows = _load_real_mappings(root)
    else:
        rows = list(rows)

    phase1 = detect_contradictions(rows)
    extended = []
    for row in rows:
        extended.extend(check_row_extended(row))
    extended.sort(key=lambda f: (f["req_id"], f["control_id"],
                                 f["kind"]))
    cross_row = detect_cross_row_contradictions(rows)
    findings = phase1 + extended + cross_row
    findings.sort(key=lambda f: (f["req_id"], f["control_id"],
                                 f["kind"]))

    by_kind = {}
    by_severity = {"HIGH": [], "MEDIUM": [], "LOW": []}
    for finding in findings:
        by_kind.setdefault(finding["kind"], []).append(finding)
        by_severity[SEVERITY.get(finding["kind"], "LOW")].append(finding)

    return {
        "algorithm": ALGORITHM_A["name"],
        "classification": ALGORITHM_A["classification"],
        "rows_scored": len(rows),
        "findings_count": len(findings),
        "counts_by_kind": {k: len(v) for k, v in sorted(by_kind.items())},
        "counts_by_severity": {k: len(v)
                               for k, v in sorted(by_severity.items())},
        "counts_by_layer": {
            "phase1_row_level": len(phase1),
            "extended_row_level": len(extended),
            "cross_row": len(cross_row),
        },
        "flagged_rows": sorted({f["row_id"] for f in findings}),
        "grouped_by_type": {k: by_kind[k] for k in sorted(by_kind)},
        "grouped_by_severity": by_severity,
        "findings": findings,
        "note": ("Findings are REVIEW ITEMS, not errors: a finding "
                 "never proves a mapping wrong. The "
                 "control_incompatible_requirements kind is a "
                 "heuristic candidate and always needs a human read."),
    }


if __name__ == "__main__":
    import json
    import sys
    result = run(pkg_root=Path(sys.argv[1]) if len(sys.argv) > 1
                 else None)
    print(json.dumps(result, indent=2))
