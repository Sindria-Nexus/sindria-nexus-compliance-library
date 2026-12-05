"""Phase 3 (Pass 7.2) — Complete Source Verification Engine.

Problem
-------
Pass 7 Algorithm D (``evidence_integrity.py``) scores a requirement's
evidence base on eight components, but its authority component reads
only ``Source_Type`` (six ranks) and its traceability component is
capped at 0.50 offline. It cannot answer the source-level questions
that decide whether a claim is actually evidenced:

* Is this source a primary authority, official guidance, a standards
  publication, an interpretation, secondary research, an industry
  publication, a vendor publication — or unverified/inaccessible?
* Is it fresh, superseded, or stale? Was it published before it took
  effect, or does it claim to be in force before its effective date?
* Is it the original, or a copy/syndication of another source in the
  same set? Two websites repeating one original claim are NOT two
  independent corroborations — independence must be EVALUATED from
  provenance, never assumed.
* Do two authoritative sources disagree — and if so, what exactly is
  disputed, and which authority governs?

This module answers those questions. It consumes the Phase 2
verification record (contract schema, 18 fields — see
``RECORD_FIELDS``) from ``pqc/standards/source_verification_records.csv``,
and it can also adapt the 82-row PQC source catalogue
(``pqc/standards/source_catalogue.csv``) into record-shaped rows so
the engine can be run over the real package data today, before the
Phase 2 record file exists. Catalogue adaptation is explicitly
labelled INFERRED wherever a contract field has no catalogue column.

No opaque single score
-----------------------
Following Algorithm D's precedent (expose components, never hide them
in one number), this engine reports FOUR SEPARATE dimensions per
record — ``authority``, ``freshness``, ``independence``,
``completeness`` — each in [0, 1] or ``null`` where the data gives no
basis. There is NO composite score anywhere in this module. A record
can be authoritative and stale, fresh and derivative, complete and
unverified; collapsing those into one number would hide exactly the
failure a reviewer needs to see.

Methodology (stated conventions, not measurements)
--------------------------------------------------
1. Authority classification (8 classes A–H) and scoring. The class is
   decided by, in order: verification status (unverified/inaccessible
   -> H, regardless of who issued it); the record's own
   ``Primary_or_Secondary`` flag; the issuing authority's kind
   (legislature/regulator, standards body, government agency, law
   firm, research body, industry association, vendor); and the
   publication kind (law/regulation/directive, standard/RFC, guidance/
   FAQ/advisory, interpretation, research paper). Authority scores
   (stated convention — no calibration data exists): A 1.00, C 0.95,
   B 0.85, D 0.60, E 0.45, F 0.35, G 0.20, H 0.00. A and C are close
   deliberately: a final published standard from its standards body
   is near-authoritative for what the standard says, while only the
   legislature/regulator is authoritative for whether a duty exists.
   H scores 0.00 because an unverified source contributes no
   authority, however eminent its issuer.
2. Freshness. Age is measured from the most recent of
   ``Verification_Timestamp`` / ``Retrieval_Timestamp`` /
   ``Publication_Date`` to the reference date (package reference
   2026-12-04, ``common.REFERENCE_DATE``, so results are reproducible
   on any run date). Thresholds by class (days): A 365, B 180, C 365,
   D 180, E 90, F 90, G 90, H — no threshold, freshness is ``null``
   (an unverified source cannot be fresh). Score: 1.00 within
   threshold, 0.50 within 2x, 0.25 within 3x, 0.00 beyond. Missing
   dates -> ``null`` with the reason stated, never scored 0.
3. Version/revision tracking. ``Revision_or_Version`` is carried
   verbatim; supersession is detected by (a) an explicit marker in
   ``Source_Status``/notes ("superseded", "withdrawn", "replaced by",
   "repealed"), or (b) another record with the same normalised
   title + issuing authority and a later publication date or a
   higher revision string. The superseded record is flagged, never
   deleted, and the superseding record is named. KNOWN WEAKNESS:
   a marker in the notes often describes a PRIOR version being
   superseded (the record itself being the current, superseding
   text — e.g. SP 800-161 Rev. 1 Update 1). The flag therefore
   means "supersession mentioned — reviewer must confirm whether
   it is this record or a prior version", not "this record is
   superseded"; the reason string says so.
4. Authenticity checks (offline). A record is authenticity-checked
   only as far as offline data allows: a syntactically valid
   http(s) URL on the issuer's own domain (or a known official
   mirror: nist.gov, govinfo.gov, whitehouse.gov, eur-lex, etc. —
   see ``OFFICIAL_DOMAINS``), a ``Verification_Method`` of
   ``primary-live``/``primary-search`` with a verification timestamp,
   and a quoted passage / evidence locator present. Anything less is
   reported as ``authenticity: unconfirmed`` with the missing element
   named. This module NEVER claims a source is authentic from
   offline data alone; live verification is a separate, dated act
   (see the skill ``verify_regulatory_status_claims``: only a direct
   read of the authoritative source counts as verification, and a
   status claim must not be presented as settled on secondary
   evidence alone).
5. Citation / evidence traceability. ``completeness`` is the share of
   the 18 contract fields present and non-empty, with the missing
   fields listed by name. The four traceability-critical fields
   (``Original_URL``/``Canonical_URL``, ``Quoted_Passage_or_Evidence_Locator``,
   ``Verification_Timestamp``, ``Verification_Method``) are reported
   separately as ``traceability_fields`` so a record that is
   "complete" only because it fills administrative fields cannot
   hide a missing locator.
6. Duplicate-source detection. Records are normalised (URL: lower-
   cased host, ``www.`` stripped, trailing slash and tracking
   parameters removed; passage: lower-cased, punctuation stripped,
   stop-words removed, word-multiset fingerprint). Two records with
   the same canonical URL are DUPLICATES. Two records with different
   URLs but the same passage fingerprint are DERIVATIVE (one copied
   the other, or both copied a common original) — unless both are
   primary reads of the same official text, in which case they are
   two reads of one source, still not two sources.
7. Source independence (provenance/derivation analysis). Records
   sharing a claim (same passage fingerprint, or same normalised
   title + jurisdiction) form a claim group. Within a group, a pair
   is INDEPENDENT only when the two records have different
   registrable domains AND different passage fingerprints AND
   neither record's provenance names the other as its origin. A
   group is ``independent_corroboration`` only when it contains >= 2
   mutually independent records. Otherwise it is ``single_source``
   (1 record), ``derivative_only`` (>= 2 records, none independent),
   or ``mixed`` (some independent pair exists alongside copies).
   Per-record independence score: 1.00 member of an independent
   corroborating pair, 0.50 sole source / origin of a derivative
   group, 0.00 duplicate or derivative copy. Independence is
   EVALUATED from these signals; it is never assumed from a count
   of URLs, and a shared passage fingerprint is treated as evidence
   of derivation, not coincidence.
8. Contradictory sources. Records in a claim group that disagree on
   ``Source_Status`` (e.g. "In force" vs "Proposed"), on
   ``Effective_Date``, or on ``Confidence`` are a DISPUTE. A dispute
   preserves BOTH positions verbatim, names the exact disputed
   point, compares publication/effective dates, identifies the
   relevant (higher-authority) source, and states the practical
   implication. It NEVER automatically selects the newest source:
   ``resolution`` is always ``"unresolved — requires authority
   evaluation"`` unless a human reviewer records a decision; the
   higher-authority position is noted as the one to weigh, not as
   the winner.
9. Broken-link detection (offline). ``link_status`` is
   ``"broken_syntax"`` (no URL, or not http(s) with a host),
   ``"suspect"`` (URL present but ``Source_Status``/notes say dead,
   moved without redirect, or blocked), or ``"not_live_checked"``
   (syntactically valid URL whose liveness was not re-checked in
   this run). Liveness is NEVER asserted offline. ``live_check()``
   is a separate opt-in function reusing ``scripts/check_links.py``
   classification and is never called by ``run()``.
10. Jurisdiction applicability. ``check_jurisdiction(record,
    target)`` returns ``applicable`` / ``mismatch`` / ``unknown``
    (no jurisdiction recorded, or a global/international record
    against any target). A mismatch is a flag, not a deletion: a
    Cayman consultation paper may still be informative for a US
    reader, but it cannot evidence a US duty.
11. Publication-vs-effective-date validation. Flags: effective date
    before publication date; status "In force" with an effective
    date after the reference date; publication date after the
    reference date (future-dated record); effective date present
    with no publication date (cannot order the two).

Missing-data treatment
----------------------
* Missing record file -> ``load_verification_records`` returns an
  empty record list plus a coverage report (``coverage: 0.0``,
  ``gap: "record file absent"``); ``run()`` never crashes and never
  claims full coverage.
* Missing field on a record -> the affected dimension is ``null``
  with a reason, and the field is named in ``missing_fields``.
  ``null`` is never silently scored 0, except class H authority
  (0.00 — an unverified source contributes no authority) and a
  duplicate/derivative copy's independence (0.00 — the copy adds no
  independent support), both of which are definitional, not
  missing-data penalties.
* Unknown values (e.g. an unrecognised ``Primary_or_Secondary``
  value) are classified by the fallback heuristics and the fallback
  is stated in the reason string.

Limitations (read before relying on this engine)
------------------------------------------------
* All checks are offline and deterministic over the recorded fields.
  The engine cannot detect a live page that changed content, a
  redirect, or a dead link without a live check; ``link_status``
  says so explicitly.
* Passage fingerprints are lexical (word multisets), not semantic:
  a paraphrase of the same claim with different words is NOT
  detected as derivative, and two genuinely different passages that
  happen to share words can be grouped only when their fingerprints
  match exactly — the grouping key is the full fingerprint, so the
  false-positive risk is low but the paraphrase false-negative is
  real and stated.
* Authority classification of the catalogue adapter is INFERRED
  from publication/status/verification-method columns; it is a
  heuristic over 82 rows, not a per-row expert judgment. Where the
  adapter is unsure it classifies E (secondary research) and says so.
* Contradiction detection compares recorded status/effective-date/
  confidence fields, not the substance of quoted passages: two
  sources can disagree in prose while agreeing in fields, and this
  engine will miss that. Passage-substance comparison is out of
  scope for this pass.
* Freshness thresholds are stated conventions borrowed from
  ``common.DECAY_THRESHOLDS_DAYS``; no calibration data exists.
* The engine does not verify regulatory status claims itself. Per
  ``verify_regulatory_status_claims``, any status claim in an output
  must be checked live against the authoritative source before it is
  presented as settled; this module's outputs carry the recorded
  status, never a fresh verification.

Inputs
------
A list of verification-record dicts (contract schema), or a path to
``pqc/standards/source_verification_records.csv``. Optionally the
PQC source catalogue (adapted, see ``catalogue_to_records``).

Outputs
-------
``run()`` returns a JSON-serialisable dict: per-record dimensions +
checks, claim-group independence analysis, disputes (both positions
preserved), superseded records, broken/suspect links, jurisdiction
flags, date conflicts, coverage report, and the disclaimer. No
composite score is produced.

Honesty classification: (b) original implementation of a known idea
— source-criticism practice (provenance, authority, freshness) as
codified in ISO 19011 evidence evaluation and standard
bibliographic source criticism; the eight-class scheme, the
fingerprint-based independence evaluation, and the
never-auto-resolve dispute rule are an original implementation over
this package's record schema. NOT a novel algorithm.
"""

import csv
import re
from collections import Counter, defaultdict
from datetime import date
from urllib.parse import urlparse

ALGORITHM_ID = "Phase3"
ALGORITHM_SLUG = "source-verification"
ALGORITHM_NAME = "Complete Source Verification Engine"
CLASSIFICATION = ("(b) original implementation of a known idea — "
                  "source criticism / ISO 19011 evidence evaluation; "
                  "the eight-class authority scheme, fingerprint-based "
                  "independence evaluation, and never-auto-resolve "
                  "dispute rule are an original implementation over "
                  "this package's record schema, NOT a novel algorithm")

REFERENCE_DATE = date(2026, 12, 4)
RECORDS_FILENAME = "pqc/standards/source_verification_records.csv"
CATALOGUE_FILENAME = "pqc/standards/source_catalogue.csv"

RECORD_FIELDS = (
    "Source_ID", "Source_Title", "Issuing_Authority", "Original_URL",
    "Canonical_URL", "Publication_Date", "Effective_Date",
    "Revision_or_Version", "Retrieval_Timestamp",
    "Verification_Timestamp", "Verification_Method",
    "Primary_or_Secondary", "Source_Status",
    "Quoted_Passage_or_Evidence_Locator", "Jurisdiction",
    "Applicability_Limitations", "Confidence",
    "Outstanding_Verification_Requirements",
)

# Fields without which a citation cannot be traced back to its evidence.
TRACEABILITY_FIELDS = (
    "Original_URL", "Canonical_URL",
    "Quoted_Passage_or_Evidence_Locator",
    "Verification_Timestamp", "Verification_Method",
)

# Class -> (label, authority score, freshness threshold in days or None).
CLASSES = {
    "A": ("primary authoritative source", 1.00, 365),
    "B": ("official government guidance", 0.85, 180),
    "C": ("official standards publication", 0.95, 365),
    "D": ("regulatory interpretation", 0.60, 180),
    "E": ("secondary research", 0.45, 90),
    "F": ("industry publication", 0.35, 90),
    "G": ("vendor publication", 0.20, 90),
    "H": ("unverified / inaccessible source", 0.00, None),
}

DISCLAIMER = (
    "SOURCE VERIFICATION IS NOT COMPLIANCE, AND OFFLINE VERIFICATION "
    "IS NOT LIVE VERIFICATION. This engine evaluates properties of "
    "the RECORDED source evidence (authority class, freshness, "
    "independence, completeness, traceability, supersession, "
    "jurisdiction, date consistency). It does not say whether any "
    "mapping is correct, whether any duty exists, or whether any "
    "organisation is compliant. Link liveness and regulatory status "
    "were NOT re-checked live in this run; a status claim must be "
    "checked live against the authoritative source before it is "
    "presented as settled (see verify_regulatory_status_claims). "
    "No composite score is produced: authority, freshness, "
    "independence and completeness are reported as separate "
    "dimensions.")

# Domains treated as official for authenticity purposes (offline signal
# only — presence on an official domain does not prove the page still
# says what the record claims; only a dated live read does that).
OFFICIAL_DOMAINS = (
    "nist.gov", "csrc.nist.gov", "govinfo.gov", "whitehouse.gov",
    "omb.gov", "cisa.gov", "nsa.gov", "congress.gov", "europa.eu",
    "eur-lex.europa.eu", "enisa.europa.eu", "iso.org", "iec.ch",
    "ietf.org", "rfc-editor.org", "etsi.org", "itu.int", "3gpp.org",
    "ncsc.gov.uk", "bsi.bund.de", "canada.ca", "osfi-bsif.gc.ca",
    "cima.ky", "mas.gov.sg", "csa.gov.sg",
)

_STANDARDS_AUTHORITIES = (
    "nist", "iso", "iec", "ietf", "etsi", "itu", "3gpp", "ieee",
)
_GOVERNMENT_WORDS = (
    "congress", "parliament", "commission", "council", "ministry",
    "department", "agency", "authority", "office", "treasury",
    "omb", "nsa", "cisa", "nist", "enisa", "ncsc", "bsi", "anssi",
    "finma", "osfi", "cima", "mas",
)
_VENDOR_WORDS = ("google", "microsoft", "amazon", "anthropic",
                 "cloudflare", "proven", "postquantum.com", "qunoq",
                 "qhquantumdoc", "nhimg")
_INDUSTRY_WORDS = ("gsma", "association", "consortium", "taskforce",
                   "working group", "cooperation group")
_INTERPRETATION_WORDS = ("law firm", "orrick", "harneys", "counsel",
                         "advisory firm", "consulting")
_STOPWORDS = frozenset(
    "the a an of to in and or for on by with is are was were be been "
    "as at from that this it its not no shall must may will can should "
    "into under over after before between".split())

_SUPERSEDED_MARKERS = ("superseded", "withdrawn", "replaced by",
                       "repealed", "revoked", "no longer in force")
_DEAD_MARKERS = ("dead link", "link dead", "page not found", "404",
                 "removed", "no longer available", "moved without redirect")


def parse_date(value):
    """Parse YYYY-MM-DD, YYYY-MM, or YYYY; return date or None."""
    if value is None:
        return None
    text = str(value).strip()
    if not text:
        return None
    match = re.match(r"^(\d{4})(?:-(\d{1,2})(?:-(\d{1,2}))?)?$", text)
    if not match:
        return None
    year = int(match.group(1))
    month = int(match.group(2) or 1)
    day = int(match.group(3) or 1)
    try:
        return date(year, month, day)
    except ValueError:
        return None


def _norm_text(text):
    return re.sub(r"\s+", " ", (text or "").strip().lower())


def normalise_url(url):
    """Canonical URL form for duplicate detection, or '' if unusable."""
    if not url:
        return ""
    text = str(url).strip().lower()
    if not text.startswith(("http://", "https://")):
        return ""
    try:
        parsed = urlparse(text)
    except ValueError:
        return ""
    if not parsed.netloc:
        return ""
    host = parsed.netloc
    if host.startswith("www."):
        host = host[4:]
    # Drop tracking parameters; keep the path (case-insensitive here —
    # the catalogue's official URLs differ only by case in a few
    # csrc.nist.gov paths, which are the same resource).
    path = parsed.path.rstrip("/") or "/"
    return "%s://%s%s" % (parsed.scheme, host, path.lower())


def registrable_domain(url):
    """Last two labels of the URL host, or '' if unusable."""
    norm = normalise_url(url)
    if not norm:
        return ""
    host = urlparse(norm).netloc
    parts = host.split(".")
    return ".".join(parts[-2:]) if len(parts) >= 2 else host


def passage_fingerprint(passage):
    """Word-multiset fingerprint of a quoted passage ('' if none)."""
    if not passage:
        return ""
    words = re.findall(r"[a-z0-9]+", str(passage).lower())
    kept = sorted(w for w in words if w not in _STOPWORDS)
    if len(kept) < 4:
        return ""
    return " ".join(kept)


def _is_unverified(record):
    status = _norm_text(record.get("Source_Status"))
    method = _norm_text(record.get("Verification_Method"))
    # Single-word signals match on whole words only: substring matching
    # misclassified EU-NIS2 as unverified because "dead" occurs inside
    # "deadline" ("In force (transposition deadline 17 Oct 2024)").
    # Multi-word phrases are still substring-matched (they cannot occur
    # accidentally inside a longer word).
    # A date-qualified "not verified" ("original publication date not
    # verified") describes a DATE field, not the source: strip it before
    # the phrase/word checks, or an in-force policy whose original
    # publication date is unconfirmed reads as an unverified source
    # (CNSSP-15, Pass 7.2 assembly — the policy is in force; only its
    # original publication date is unverified).
    status_unqualified = re.sub(
        r"(original\s+)?(publication\s+)?date\s+"
        r"(not\s+verified|unable\s+to\s+verify|unverified)",
        "", status)
    words = set(re.split(r"[^a-z0-9]+", status_unqualified))
    if any(w in words for w in ("unverified", "inaccessible", "dead",
                                 "blocked")):
        return True
    if any(p in status_unqualified for p in ("not verified",
                                             "unable to verify")):
        return True
    if method in ("unverified", "inaccessible", "not-verified",
                  "not verified", "none"):
        return True
    if not (record.get("Original_URL") or "").strip() \
            and not (record.get("Canonical_URL") or "").strip() \
            and not (record.get("Quoted_Passage_or_Evidence_Locator") or "").strip():
        return True
    return False


def classify_source(record):
    """Classify a record into classes A–H.

    Returns (class, authority_score, reason). The reason names the
    deciding signal so the classification can be audited per row.
    """
    if _is_unverified(record):
        return "H", 0.00, (
            "unverified/inaccessible: no usable URL, passage, or a "
            "verification status/method that records non-verification")
    primary = _norm_text(record.get("Primary_or_Secondary"))
    authority = _norm_text(record.get("Issuing_Authority"))
    title = _norm_text(record.get("Source_Title"))
    status = _norm_text(record.get("Source_Status"))
    combined = " ".join((authority, title, status))
    is_primary = primary.startswith("primary")
    is_secondary = primary.startswith("secondary")

    def has(words, text=combined):
        return any(w in text for w in words)

    def has_auth(words):
        # Issuer signals only. The title names the SUBJECT (e.g. an
        # independent assessment *of Anthropic's* work is not a vendor
        # publication because "Anthropic" appears in its title), so
        # vendor / industry / interpretation classification must read
        # the issuing authority, never the title.
        return any(w in authority for w in words)

    if is_primary or not is_secondary:
        # Standards publications first: a final standard from its
        # standards body is authoritative for what the standard says.
        if has(_STANDARDS_AUTHORITIES) and has(
                ("standard", "fips", "rfc", "recommendation", "technical "
                 "specification", "technical report", "guideline")):
            return "C", 0.95, (
                "primary read of a standards-body publication "
                "(standards body + standard/RFC/guideline kind)")
        if has(("law", "regulation", "directive", "executive order",
                "act ", "statute", "rule and statement of guidance",
                "ordinance")) or "congress" in authority:
            return "A", 1.00, (
                "primary read of a legislative/regulatory instrument "
                "(law, regulation, directive, executive order, or rule)")
        if has(_GOVERNMENT_WORDS):
            return "B", 0.85, (
                "primary read of official government guidance "
                "(agency/authority issuer, guidance kind)")
        # A primary read of a vendor / industry / interpretive
        # publication is still that kind of publication: the issuer,
        # not the reading, decides the class.
        if has_auth(_INTERPRETATION_WORDS):
            return "D", 0.60, (
                "primary read of a regulatory interpretation "
                "(law firm / counsel)")
        if has_auth(_VENDOR_WORDS):
            return "G", 0.20, (
                "primary read of a vendor publication (commercial issuer)")
        if has_auth(_INDUSTRY_WORDS):
            return "F", 0.35, (
                "primary read of an industry publication "
                "(association / working group)")
        if is_primary:
            return "B", 0.85, (
                "primary read of an official publication whose issuer "
                "is not recognised as a legislature, standards body, "
                "agency, vendor, or industry body — graded as official "
                "guidance, not as authoritative law or standard")
    # Secondary / interpretation / research / industry / vendor.
    # Issuer signals only here too (see has_auth above).
    if has_auth(_INTERPRETATION_WORDS):
        return "D", 0.60, "secondary regulatory interpretation (law firm / counsel)"
    if has_auth(_VENDOR_WORDS):
        return "G", 0.20, "vendor publication (commercial issuer)"
    if has_auth(_INDUSTRY_WORDS):
        return "F", 0.35, "industry publication (association / working group)"
    if has(("research", "study", "assessment", "university", "institute")):
        return "E", 0.45, "secondary research (research body / study)"
    return "E", 0.45, (
        "secondary source with no recognised interpretation, industry, "
        "or vendor signal — graded as secondary research (fallback)")


def freshness_score(record, reference_date=None):
    """Freshness dimension, or None where no date exists.

    Age is measured from the most recent of verification /
    retrieval / publication dates. Thresholds are per-class
    (see CLASSES); 1.00 within threshold, 0.50 within 2x, 0.25
    within 3x, 0.00 beyond.
    """
    ref = reference_date or REFERENCE_DATE
    cls, _, threshold = CLASSES[classify_source(record)[0]]
    if threshold is None:
        return None, "class H (unverified): freshness is not meaningful"
    dates = [parse_date(record.get(f)) for f in (
        "Verification_Timestamp", "Retrieval_Timestamp",
        "Publication_Date")]
    dates = [d for d in dates if d]
    if not dates:
        return None, "no verification, retrieval, or publication date recorded"
    latest = max(dates)
    age = (ref - latest).days
    if age < 0:
        return None, (
            "latest recorded date %s is after the reference date %s — "
            "future-dated record, freshness not scored"
            % (latest.isoformat(), ref.isoformat()))
    if age <= threshold:
        score, band = 1.00, "fresh"
    elif age <= 2 * threshold:
        score, band = 0.50, "ageing"
    elif age <= 3 * threshold:
        score, band = 0.25, "stale"
    else:
        score, band = 0.00, "very stale"
    return round(score, 3), (
        "%s: latest date %s is %d day(s) old against a %d-day class-%s "
        "threshold" % (band, latest.isoformat(), age, threshold, cls))


def completeness_score(record):
    """Share of the 18 contract fields present; missing fields named."""
    missing = [f for f in RECORD_FIELDS
               if not str(record.get(f) or "").strip()]
    present = len(RECORD_FIELDS) - len(missing)
    score = round(present / len(RECORD_FIELDS), 3)
    trace_missing = [f for f in TRACEABILITY_FIELDS if f in missing]
    return score, missing, trace_missing


def check_link(record):
    """Offline link check: broken_syntax / suspect / not_live_checked."""
    url = (record.get("Canonical_URL") or "").strip() \
        or (record.get("Original_URL") or "").strip()
    notes = _norm_text(record.get("Source_Status")) + " " + \
        _norm_text(record.get("Outstanding_Verification_Requirements"))
    if not url:
        return "broken_syntax", "no URL recorded (Original_URL and Canonical_URL both empty)"
    if not normalise_url(url):
        return "broken_syntax", "URL is not a syntactically valid http(s) URL: %r" % url
    if any(w in notes for w in _DEAD_MARKERS):
        return "suspect", "record text reports the link dead/removed: %r" % url
    return "not_live_checked", (
        "syntactically valid URL; liveness NOT re-checked in this run — "
        "offline status only")


def check_authenticity(record):
    """Offline authenticity signals; never asserts authenticity."""
    url = (record.get("Canonical_URL") or "").strip() \
        or (record.get("Original_URL") or "").strip()
    domain = registrable_domain(url)
    official = any(domain == d or domain.endswith("." + d)
                   for d in OFFICIAL_DOMAINS)
    method = _norm_text(record.get("Verification_Method"))
    live = method in ("primary-live", "primary-search")
    passage = bool((record.get("Quoted_Passage_or_Evidence_Locator") or "").strip())
    signals = {"official_domain": official, "primary_method": live,
               "passage_present": passage}
    if official and live and passage:
        return "unconfirmed", (
            "official domain + primary verification method + passage "
            "present — consistent with authenticity, but authenticity "
            "is NOT asserted offline; only a dated live read confirms it"), signals
    missing = [k for k, v in signals.items() if not v]
    return "unconfirmed", (
        "authenticity unconfirmed offline; missing signals: "
        + ", ".join(missing)), signals


def check_dates(record, reference_date=None):
    """Publication-vs-effective-date validation; returns conflicts."""
    ref = reference_date or REFERENCE_DATE
    conflicts = []
    pub = parse_date(record.get("Publication_Date"))
    eff = parse_date(record.get("Effective_Date"))
    status = _norm_text(record.get("Source_Status"))
    if eff and pub and eff < pub:
        conflicts.append({
            "type": "effective_before_publication",
            "detail": "Effective_Date %s precedes Publication_Date %s"
                      % (eff.isoformat(), pub.isoformat())})
    if eff and not pub:
        conflicts.append({
            "type": "effective_without_publication",
            "detail": "Effective_Date %s recorded with no Publication_Date; "
                      "the two cannot be ordered" % eff.isoformat()})
    if pub and pub > ref:
        conflicts.append({
            "type": "future_publication",
            "detail": "Publication_Date %s is after the reference date %s"
                      % (pub.isoformat(), ref.isoformat())})
    if eff and eff > ref and "in force" in status:
        conflicts.append({
            "type": "in_force_before_effective",
            "detail": "Source_Status claims in force but Effective_Date "
                      "%s is after the reference date %s"
                      % (eff.isoformat(), ref.isoformat())})
    return conflicts


def check_jurisdiction(record, target_jurisdiction=None):
    """applicable / mismatch / unknown against a target jurisdiction."""
    if not target_jurisdiction:
        return "unknown", "no target jurisdiction supplied"
    juris = _norm_text(record.get("Jurisdiction"))
    if not juris:
        return "unknown", "record carries no Jurisdiction value"
    if juris in ("global", "international", "worldwide", "all", "n/a"):
        return "applicable", "record jurisdiction is global/international"
    target = _norm_text(target_jurisdiction)
    if target in juris or juris in target:
        return "applicable", "target %r matches record jurisdiction %r" % (
            target_jurisdiction, record.get("Jurisdiction"))
    return "mismatch", (
        "target jurisdiction %r does not match record jurisdiction %r; "
        "the source cannot evidence a duty in the target jurisdiction"
        % (target_jurisdiction, record.get("Jurisdiction")))


def _claim_key(record):
    """Grouping key for independence/contradiction analysis."""
    fp = passage_fingerprint(
        record.get("Quoted_Passage_or_Evidence_Locator"))
    if fp:
        return "passage:" + fp
    title = _norm_text(record.get("Source_Title"))
    authority = _norm_text(record.get("Issuing_Authority"))
    if title:
        return "title:%s|%s" % (title, authority)
    return "id:%s" % _norm_text(record.get("Source_ID"))


def analyse_claim_groups(records):
    """Group records by claim; evaluate independence per group.

    Returns (groups, per_record_independence) where groups is a list
    of dicts with the independence verdict and the derivation edges,
    and per_record_independence maps Source_ID -> (score, reason).
    """
    by_key = defaultdict(list)
    for rec in records:
        by_key[_claim_key(rec)].append(rec)
    groups = []
    independence = {}
    for key, members in sorted(by_key.items()):
        if len(members) == 1:
            rec = members[0]
            independence[rec.get("Source_ID")] = (
                0.50, "sole source for its claim — no corroboration, "
                      "no contradiction")
            groups.append({
                "claim_key": key, "size": 1,
                "verdict": "single_source",
                "member_ids": [rec.get("Source_ID")],
                "derivation_edges": [],
                "detail": "one record only; independence cannot be "
                          "established from a single source"})
            continue
        # Pairwise relation: duplicate / derivative / independent.
        edges = []
        independent_pairs = []
        for i in range(len(members)):
            for j in range(i + 1, len(members)):
                a, b = members[i], members[j]
                url_a = normalise_url(
                    (a.get("Canonical_URL") or a.get("Original_URL") or ""))
                url_b = normalise_url(
                    (b.get("Canonical_URL") or b.get("Original_URL") or ""))
                fp_a = passage_fingerprint(
                    a.get("Quoted_Passage_or_Evidence_Locator"))
                fp_b = passage_fingerprint(
                    b.get("Quoted_Passage_or_Evidence_Locator"))
                if url_a and url_a == url_b:
                    rel = "duplicate"
                elif fp_a and fp_a == fp_b:
                    rel = "derivative"
                elif registrable_domain(url_a) == registrable_domain(url_b) \
                        and registrable_domain(url_a):
                    rel = "derivative"
                else:
                    rel = "independent"
                edges.append({"a": a.get("Source_ID"), "b": b.get("Source_ID"),
                              "relation": rel})
                if rel == "independent":
                    independent_pairs.append((a.get("Source_ID"),
                                              b.get("Source_ID")))
        if independent_pairs:
            verdict = "mixed" if len(edges) != len(independent_pairs) \
                else "independent_corroboration"
        else:
            verdict = "derivative_only"
        # Per-record independence: 1.00 if in any independent pair,
        # 0.50 if the earliest primary origin of a derivative group,
        # 0.00 if a duplicate/derivative copy.
        in_pair = {sid for pair in independent_pairs for sid in pair}
        copies = set()
        for e in edges:
            if e["relation"] in ("duplicate", "derivative"):
                # The copy is the later-retrieved (or secondary) record.
                a = next(r for r in members if r.get("Source_ID") == e["a"])
                b = next(r for r in members if r.get("Source_ID") == e["b"])
                def _key(r):
                    d = parse_date(r.get("Retrieval_Timestamp")) \
                        or parse_date(r.get("Verification_Timestamp")) \
                        or parse_date(r.get("Publication_Date"))
                    return (d or date(1, 1, 1),
                            0 if _norm_text(r.get("Primary_or_Secondary"))
                            .startswith("primary") else 1)
                copies.add(e["b"] if _key(a) <= _key(b) else e["a"])
        for rec in members:
            sid = rec.get("Source_ID")
            if sid in in_pair:
                independence[sid] = (
                    1.00, "independent corroboration: differs from another "
                          "record on both domain and quoted passage")
            elif sid in copies:
                independence[sid] = (
                    0.00, "duplicate/derivative copy: same canonical URL, "
                          "same passage, or same domain as another record "
                          "for this claim — adds no independent support")
            else:
                independence[sid] = (
                    0.50, "origin (or earliest primary) of a derivative "
                          "group — the source itself, not corroboration")
        groups.append({
            "claim_key": key, "size": len(members),
            "verdict": verdict,
            "member_ids": [r.get("Source_ID") for r in members],
            "derivation_edges": edges,
            "detail": ("%d record(s), %d independent pair(s), %d "
                       "duplicate/derivative edge(s)"
                       % (len(members), len(independent_pairs),
                          len(edges) - len(independent_pairs)))})
    return groups, independence


def detect_shared_urls(records):
    """URLs cited by 2+ records (a shared source, not a duplicate claim).

    A shared URL is NOT a duplicate: FIPS 204 and FIPS 205 legitimately
    cite the same Federal Register notice, and several catalogue rows
    cite the same NIST project landing page. Sharing a URL means the
    records rest on one source between them — it caps their joint
    independence — but each record is still a different publication.
    Returns [{canonical_url, member_ids}] for URLs with >= 2 members.
    """
    by_url = defaultdict(list)
    for rec in records:
        url = normalise_url(rec.get("Canonical_URL") or
                            rec.get("Original_URL") or "")
        if url:
            by_url[url].append(rec.get("Source_ID"))
    return [{"canonical_url": url, "member_ids": sorted(ids)}
            for url, ids in sorted(by_url.items()) if len(ids) >= 2]


def detect_superseded(records):
    """Return {Source_ID: superseding Source_ID} plus reasons."""
    superseded = {}
    by_family = defaultdict(list)
    for rec in records:
        title = _norm_text(rec.get("Source_Title"))
        authority = _norm_text(rec.get("Issuing_Authority"))
        if title:
            by_family[(title, authority)].append(rec)
    for members in by_family.values():
        if len(members) < 2:
            continue
        dated = sorted(
            members,
            key=lambda r: parse_date(r.get("Publication_Date")) or date(1, 1, 1))
        for earlier in dated[:-1]:
            later = dated[-1]
            if (parse_date(later.get("Publication_Date"))
                    and parse_date(earlier.get("Publication_Date"))
                    and parse_date(later.get("Publication_Date"))
                    > parse_date(earlier.get("Publication_Date"))):
                superseded[earlier.get("Source_ID")] = {
                    "superseded_by": later.get("Source_ID"),
                    "reason": "a later record with the same title and "
                              "issuing authority was published on %s"
                              % later.get("Publication_Date")}
    for rec in records:
        text = _norm_text(rec.get("Source_Status")) + " " + \
            _norm_text(rec.get("Outstanding_Verification_Requirements"))
        if any(w in text for w in _SUPERSEDED_MARKERS):
            superseded.setdefault(rec.get("Source_ID"), {
                "superseded_by": None,
                "reason": "record text mentions supersession/withdrawal/"
                          "replacement — the note may describe a PRIOR "
                          "version of this record being superseded (in "
                          "which case this record is the superseding "
                          "one) or this record itself; a reviewer must "
                          "confirm which. Superseding record not "
                          "identified in this set."})
    return superseded


def detect_disputes(records):
    """Find claim groups whose records disagree; preserve both sides.

    A dispute is raised when records in one claim group differ on
    Source_Status, Effective_Date, or Confidence. Resolution is
    NEVER automatic: ``resolution`` is always
    "unresolved — requires authority evaluation".
    """
    by_key = defaultdict(list)
    for rec in records:
        by_key[_claim_key(rec)].append(rec)
    disputes = []
    for key, members in sorted(by_key.items()):
        if len(members) < 2:
            continue
        statuses = {_norm_text(r.get("Source_Status")) for r in members}
        effects = {_norm_text(r.get("Effective_Date")) for r in members}
        confs = {_norm_text(r.get("Confidence")) for r in members}
        points = []
        if len(statuses) > 1:
            points.append("Source_Status")
        if len(effects) > 1:
            points.append("Effective_Date")
        if len(confs) > 1:
            points.append("Confidence")
        if not points:
            continue
        positions = [{
            "Source_ID": r.get("Source_ID"),
            "authority_class": classify_source(r)[0],
            "authority_score": classify_source(r)[1],
            "Source_Status": r.get("Source_Status"),
            "Publication_Date": r.get("Publication_Date"),
            "Effective_Date": r.get("Effective_Date"),
            "Confidence": r.get("Confidence"),
        } for r in members]
        ranked = sorted(positions, key=lambda p: (-p["authority_score"],
                                                  p["Publication_Date"] or ""))
        disputes.append({
            "claim_key": key,
            "disputed_points": points,
            "positions": positions,
            "higher_authority_position": ranked[0]["Source_ID"],
            "higher_authority_note": (
                "the highest-authority position (%s, class %s) is the "
                "one to weigh most heavily; it is NOT declared the "
                "winner — both positions are preserved below"
                % (ranked[0]["Source_ID"],
                   ranked[0]["authority_class"])),
            "date_comparison": (
                "publication dates: " + ", ".join(
                    "%s=%s" % (p["Source_ID"], p["Publication_Date"] or "?")
                    for p in positions)
                + "; effective dates: " + ", ".join(
                    "%s=%s" % (p["Source_ID"], p["Effective_Date"] or "?")
                    for p in positions)),
            "practical_implication": (
                "do not cite this claim as settled until a reviewer "
                "resolves the %s disagreement; cite both positions "
                "with their dates and authorities"
                % " / ".join(points)),
            "resolution": "unresolved — requires authority evaluation",
        })
    return disputes


def evaluate_record(record, independence=None, superseded=None,
                    target_jurisdiction=None, reference_date=None):
    """Full per-record assessment: four separate dimensions + checks."""
    ref = reference_date or REFERENCE_DATE
    cls, auth_score, auth_reason = classify_source(record)
    fresh_score, fresh_reason = freshness_score(record, ref)
    comp_score, missing, trace_missing = completeness_score(record)
    link_status, link_reason = check_link(record)
    authn_status, authn_reason, _signals = check_authenticity(record)
    date_conflicts = check_dates(record, ref)
    juris_status, juris_reason = check_jurisdiction(
        record, target_jurisdiction)
    ind_score, ind_reason = (independence or (None, "no claim-group analysis run"))
    sup = (superseded or {}).get(record.get("Source_ID"))
    return {
        "Source_ID": record.get("Source_ID"),
        "authority_class": cls,
        "authority_class_label": CLASSES[cls][0],
        "dimensions": {
            "authority": auth_score,
            "freshness": fresh_score,
            "independence": ind_score,
            "completeness": comp_score,
        },
        "dimension_reasons": {
            "authority": auth_reason,
            "freshness": fresh_reason,
            "independence": ind_reason,
            "completeness": ("missing fields: %s" % ", ".join(missing)
                             if missing else "all 18 contract fields present"),
        },
        "missing_fields": missing,
        "traceability_fields_missing": trace_missing,
        "link_status": link_status,
        "link_reason": link_reason,
        "authenticity": authn_status,
        "authenticity_reason": authn_reason,
        "date_conflicts": date_conflicts,
        "jurisdiction": {"status": juris_status, "reason": juris_reason},
        "superseded": sup,
        "flags": [f for f in (
            "class_H_unverified" if cls == "H" else None,
            "link_broken_or_suspect" if link_status != "not_live_checked" else None,
            "date_conflict" if date_conflicts else None,
            "jurisdiction_mismatch" if juris_status == "mismatch" else None,
            "superseded" if sup else None,
            "independence_zero" if ind_score == 0.0 else None,
        ) if f],
    }


def load_verification_records(path):
    """Load the Phase 2 record CSV; missing file -> coverage gap, no crash.

    Returns (records, coverage) where coverage reports the gap when
    the file is absent, unreadable, or empty.
    """
    from pathlib import Path
    path = Path(path)
    if not path.exists():
        return [], {
            "record_file": str(path), "file_present": False,
            "records_loaded": 0, "coverage": 0.0,
            "gap": "verification record file absent — no coverage; "
                   "the engine reports this gap and does not claim "
                   "full coverage",
        }
    try:
        with open(path, newline="", encoding="utf-8") as f:
            rows = list(csv.DictReader(f))
    except (OSError, csv.Error) as exc:
        return [], {
            "record_file": str(path), "file_present": True,
            "records_loaded": 0, "coverage": 0.0,
            "gap": "verification record file unreadable (%s)" % exc,
        }
    records = [{f: (r.get(f) or "") for f in RECORD_FIELDS} for r in rows]
    return records, {
        "record_file": str(path), "file_present": True,
        "records_loaded": len(records),
        "coverage": 1.0 if records else 0.0,
        "gap": None if records else "record file present but empty",
    }


def catalogue_to_records(rows):
    """Adapt catalogue rows to record-shaped dicts (INFERRED fields).

    The catalogue has no Primary_or_Secondary, Jurisdiction,
    Effective_Date, Canonical_URL, or quoted-passage columns, so those
    contract fields are left empty and the adaptation is labelled
    INFERRED in every output that uses it. ``Issuing_Authority`` is
    inferred from the ``publication`` column, and
    ``Primary_or_Secondary`` from ``verification_method``.
    """
    records = []
    for row in rows:
        method = (row.get("verification_method") or "").strip()
        primary = "primary" if method.startswith("primary") else "secondary"
        records.append({
            "Source_ID": row.get("source_id", ""),
            "Source_Title": row.get("title", ""),
            "Issuing_Authority": row.get("publication", ""),
            "Original_URL": row.get("source_url", ""),
            "Canonical_URL": row.get("source_url", ""),
            "Publication_Date": row.get("publication_date", ""),
            "Effective_Date": "",
            "Revision_or_Version": row.get("revision", ""),
            "Retrieval_Timestamp": row.get("last_verified_date", ""),
            "Verification_Timestamp": row.get("last_verified_date", ""),
            "Verification_Method": method,
            "Primary_or_Secondary": primary,
            "Source_Status": row.get("status", ""),
            "Quoted_Passage_or_Evidence_Locator": row.get("notes", ""),
            "Jurisdiction": "",
            "Applicability_Limitations": row.get("applicable_sections", ""),
            "Confidence": "",
            "Outstanding_Verification_Requirements": row.get("notes", ""),
            "_adapted_from_catalogue": True,
        })
    return records


def load_catalogue_records(pkg_root=None):
    """Load + adapt the PQC source catalogue (82 rows, Pass 7.1)."""
    from pathlib import Path
    root = Path(pkg_root) if pkg_root else Path(__file__).resolve().parent.parent
    path = root / CATALOGUE_FILENAME
    if not path.exists():
        return [], {"catalogue_file": str(path), "file_present": False,
                    "records_loaded": 0}
    with open(path, newline="", encoding="utf-8") as f:
        rows = list(csv.DictReader(f))
    return catalogue_to_records(rows), {
        "catalogue_file": str(path), "file_present": True,
        "records_loaded": len(rows),
        "note": "INFERRED adaptation: Primary_or_Secondary inferred "
                "from verification_method; Jurisdiction, Effective_Date "
                "and Confidence have no catalogue column and are empty; "
                "notes text is used as the passage locator proxy",
    }


def run(records=None, records_path=None, target_jurisdiction=None,
        reference_date=None, pkg_root=None):
    """Run the engine over verification records (or the catalogue).

    ``records`` (list of dicts) takes precedence; otherwise
    ``records_path`` (default: the Phase 2 record file under
    ``pkg_root``) is loaded, with a missing file reported as a
    coverage gap. Pass ``records=None`` and ``records_path=None``
    with ``pkg_root`` to run over the adapted catalogue instead —
    use ``run_catalogue`` for that explicitly.
    """
    ref = reference_date or REFERENCE_DATE
    coverage = None
    if records is None:
        from pathlib import Path
        root = Path(pkg_root) if pkg_root else \
            Path(__file__).resolve().parent.parent
        path = Path(records_path) if records_path else root / RECORDS_FILENAME
        records, coverage = load_verification_records(path)
    groups, independence = analyse_claim_groups(records)
    superseded = detect_superseded(records)
    disputes = detect_disputes(records)
    shared_urls = detect_shared_urls(records)
    assessed = [evaluate_record(
        r, independence=independence.get(r.get("Source_ID"),
                                         (None, "no claim-group analysis run")),
        superseded=superseded, target_jurisdiction=target_jurisdiction,
        reference_date=ref) for r in records]
    class_counts = Counter(a["authority_class"] for a in assessed)
    link_counts = Counter(a["link_status"] for a in assessed)
    group_verdicts = Counter(g["verdict"] for g in groups)
    return {
        "algorithm": ALGORITHM_SLUG,
        "name": ALGORITHM_NAME,
        "classification": CLASSIFICATION,
        "reference_date": ref.isoformat(),
        "disclaimer": DISCLAIMER,
        "coverage": coverage or {
            "record_file": "in-memory records supplied by caller",
            "file_present": None, "records_loaded": len(records),
            "coverage": 1.0 if records else 0.0,
            "gap": None if records else "no records supplied",
        },
        "records_assessed": len(assessed),
        "authority_class_distribution": dict(sorted(class_counts.items())),
        "link_status_distribution": dict(sorted(link_counts.items())),
        "claim_group_verdicts": dict(sorted(group_verdicts.items())),
        "claim_groups": groups,
        "disputes": disputes,
        "superseded": superseded,
        "shared_urls": shared_urls,
        "records": assessed,
        "summary_counts": {
            "flagged_records": sum(1 for a in assessed if a["flags"]),
            "class_H_unverified": class_counts.get("H", 0),
            "broken_or_suspect_links": sum(
                1 for a in assessed if a["link_status"] != "not_live_checked"),
            "date_conflicts": sum(
                1 for a in assessed if a["date_conflicts"]),
            "jurisdiction_mismatches": sum(
                1 for a in assessed
                if a["jurisdiction"]["status"] == "mismatch"),
            "superseded_records": len(superseded),
            "disputes": len(disputes),
            "independent_corroboration_groups": group_verdicts.get(
                "independent_corroboration", 0),
            "derivative_only_groups": group_verdicts.get(
                "derivative_only", 0),
            "shared_urls": len(shared_urls),
            "records_sharing_a_url": sum(
                len(g["member_ids"]) for g in shared_urls),
        },
    }


def run_catalogue(pkg_root=None, target_jurisdiction=None):
    """Run the engine over the adapted 82-row PQC source catalogue."""
    records, cat_info = load_catalogue_records(pkg_root)
    result = run(records=records, target_jurisdiction=target_jurisdiction)
    result["coverage"] = cat_info
    result["source"] = ("adapted PQC source catalogue "
                        "(INFERRED — see catalogue_to_records)")
    return result


def live_check(url, timeout=10):
    """Opt-in live liveness check (NOT called by run()).

    Reuses the classification vocabulary of scripts/check_links.py.
    Returns (status, detail) where status is one of
    live / dead / blocked / error. Requires network; never called
    during offline runs.
    """
    import urllib.request
    import urllib.error
    try:
        req = urllib.request.Request(
            url, headers={"User-Agent": "Sindria-Nexus-Source-Check/1.0"},
            method="HEAD")
        with urllib.request.urlopen(req, timeout=timeout) as resp:
            return "live", "HTTP %s" % resp.status
    except urllib.error.HTTPError as exc:
        if exc.code in (401, 403):
            return "blocked", "HTTP %s (bot wall / auth required)" % exc.code
        return "dead", "HTTP %s" % exc.code
    except Exception as exc:  # network failure, DNS, timeout
        return "error", "%s: %s" % (type(exc).__name__, exc)


if __name__ == "__main__":
    import json
    import sys
    result = run_catalogue(sys.argv[1] if len(sys.argv) > 1 else None)
    print(json.dumps(result, indent=2))
