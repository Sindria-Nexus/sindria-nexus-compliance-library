"""Source adapters for the crosswalk monitor.

Each adapter knows how to fetch, parse and classify one *kind* of
source. The monitor itself (``monitor.py``) only talks to the
:class:`SourceAdapter` interface, so adding a new framework is adding
one class here plus one row in ``config.json`` — no monitor changes.

Interface contract
------------------
``source_id``  : stable identifier, matching the ``source_id`` in
                 ``config.json`` (and the snapshot filenames).
``fetch()``    : returns a :class:`politeness.FetchResult` — raw bytes
                 plus retrieval metadata. Fetches go through
                 ``politeness.fetch_url`` (robots.txt, rate limiting,
                 timeout, size cap, backoff) and nothing else.
``parse(raw)`` : returns a structured ``dict`` record describing the
                 retrieved content (title, version/date markers,
                 key excerpts as *counts and identifiers*, never bulk
                 copied text). Parsing is text/regex/JSON only — the
                 retrieved content is never executed or evaluated.
``classify()`` : returns exactly one of the eight classifications:

    proposed_legislation, enacted_legislation, final_regulation,
    draft_regulation, official_guidance, court_decision,
    enforcement_announcement, consultation_document

Copyright boundary
------------------
:class:`ISOPublicAdapter` tracks *public pages about* ISO/IEC 42001
only — the ISO catalogue entry and committee news. It never fetches
or redistributes copyrighted standards text: the standard itself is
a paid document and no adapter in this package touches it. This
package's ISO item scopes were confirmed from public descriptions
(see ``nist-ai-rmf/docs/sources.md``), and the monitor keeps it that
way.
"""

import re
from abc import ABC, abstractmethod

from . import politeness

CLASSIFICATIONS = frozenset({
    "proposed_legislation",
    "enacted_legislation",
    "final_regulation",
    "draft_regulation",
    "official_guidance",
    "court_decision",
    "enforcement_announcement",
    "consultation_document",
})


class SourceAdapter(ABC):
    """Abstract adapter: one source kind, three operations.

    ``source_id`` and ``url`` are set at construction (the monitor
    builds adapters from ``config.json``). Subclasses implement
    ``parse()`` and ``classify()``; ``fetch()`` is shared unless a
    subclass has a documented reason to override it (none does today).
    """

    def __init__(self, source_id, url):
        self.source_id = source_id
        self.url = url

    def fetch(self):
        """Fetch the source under the politeness contract.

        Returns a :class:`politeness.FetchResult` (raw bytes +
        metadata). Raises :class:`politeness.RobotDenied` if
        robots.txt forbids the fetch, or
        :class:`politeness.SizeCapExceeded` if the response is over
        the 5 MB cap.
        """
        return politeness.fetch_url(self.url)

    @abstractmethod
    def parse(self, raw):
        """Parse ``raw`` bytes into a structured record (dict).

        Text/regex/JSON only. Never execute or evaluate the content.
        """

    @abstractmethod
    def classify(self):
        """Return one of the eight classifications in ``CLASSIFICATIONS``."""

    # -- shared helpers -------------------------------------------------

    @staticmethod
    def _as_text(raw, encoding="utf-8"):
        return raw.decode(encoding, errors="replace")

    @staticmethod
    def _check_classification(value):
        if value not in CLASSIFICATIONS:
            raise ValueError(f"unknown classification: {value!r}")
        return value


class EUAIActAdapter(SourceAdapter):
    """EUR-Lex pages for Regulation (EU) 2024/1689 and its amendments.

    Parses the consolidated text / OJ text for the CELEX identifier,
    the amendment markers (▼M1 from the Digital Omnibus), and the
    set of article numbers present, so a change record can say *what*
    moved, not just that the hash changed.
    """

    CELEX_RE = re.compile(r"02024R1689(?:-\d{8})?|32024R1689|32026R1744")
    ARTICLE_RE = re.compile(r"Article\s+(\d+[a-z]?)", re.IGNORECASE)
    AMENDMENT_MARKER = "▼M1"  # Digital Omnibus (EU) 2026/1744 marker

    def parse(self, raw):
        text = self._as_text(raw)
        articles = sorted(
            {m.group(1) for m in self.ARTICLE_RE.finditer(text)},
            key=lambda a: (int(re.match(r"\d+", a).group()), a))
        return {
            "kind": "eu_ai_act",
            "celex_ids_found": sorted(set(self.CELEX_RE.findall(text))),
            "article_numbers_present": articles,
            "article_count": len(articles),
            "digital_omnibus_marker_present": self.AMENDMENT_MARKER in text,
            "content_length_bytes": len(raw),
        }

    def classify(self):
        return self._check_classification("final_regulation")


class NISTAdapter(SourceAdapter):
    """NIST AI Risk Management Framework pages and publications.

    Covers the NIST AI RMF page (revision watch, N-02) and the
    NIST.AI.100-1 PDF. The PDF parse checks the ``%PDF`` magic and
    extracts the framework version string and the "expected no later
    than 2028" review-schedule marker from the raw bytes — no PDF
    library is used and no text is reproduced beyond short markers.
    """

    VERSION_RE = re.compile(rb"AI RMF 1\.0|AI RMF 1\.1|AI RMF 2\.0")
    REVIEW_RE = re.compile(
        rb"no later than 2028|being revised|White House AI Action Plan")

    def parse(self, raw):
        is_pdf = raw[:5] == b"%PDF-"
        version = None
        m = self.VERSION_RE.search(raw)
        if m:
            version = m.group(0).decode("ascii")
        text = self._as_text(raw)
        return {
            "kind": "nist_ai_rmf",
            "is_pdf": is_pdf,
            "version_string": version,
            "revision_marker_present": bool(self.REVIEW_RE.search(raw)),
            "mentions_genai_profile": "NIST-AI-600-1" in text,
            "content_length_bytes": len(raw),
        }

    def classify(self):
        return self._check_classification("official_guidance")


class CaliforniaAdapter(SourceAdapter):
    """California sources: leginfo bill/code texts, CPPA, OAG, courts.

    Classification is derived from the URL, because California's
    load-bearing sources span several kinds:

    * ``leginfo`` bill texts (``billTextClient``) and codified
      sections (``codes_displaySection``) -> ``enacted_legislation``
    * CPPA approved regulation text / rulemaking pages ->
      ``final_regulation`` for the approved text, ``official_guidance``
      for the rulemaking page
    * Ninth Circuit opinions page -> ``court_decision``
    * OAG / Governor / agency pages -> ``official_guidance``
    * justice.gov / whitehouse.gov federal items ->
      ``enforcement_announcement`` (DOJ) or ``official_guidance``
      (executive order)
    """

    def parse(self, raw):
        text = self._as_text(raw)
        host = self.url.split("/")[2] if "://" in self.url else ""
        record = {
            "kind": "california",
            "host": host,
            "content_length_bytes": len(raw),
        }
        bill = re.search(r"bill_id=(\d{9}[A-Z]{2}\d+)", self.url)
        if bill:
            record["bill_id"] = bill.group(1)
        section = re.search(r"sectionNum=([\w.]+)", self.url)
        if section:
            record["section_num"] = section.group(1)
        law_code = re.search(r"lawCode=([A-Z]+)", self.url)
        if law_code:
            record["law_code"] = law_code.group(1)
        # Short presence markers only — never bulk text.
        record["markers"] = {
            "mentions_sb53": "SB 53" in text or "SB53" in text,
            "mentions_frontier_ai": "frontier" in text.lower(),
            "portal_mentioned": "portal" in text.lower(),
        }
        return record

    def classify(self):
        url = self.url
        if "ca9.uscourts.gov" in url:
            return self._check_classification("court_decision")
        if "justice.gov/opa/pr" in url:
            return self._check_classification("enforcement_announcement")
        if "leginfo.legislature.ca.gov" in url:
            return self._check_classification("enacted_legislation")
        if "cppa.ca.gov/regulations/pdf" in url:
            return self._check_classification("final_regulation")
        return self._check_classification("official_guidance")


class ColoradoAdapter(SourceAdapter):
    """Colorado sources: signed act, AG rulemaking, docket, penalties.

    * ``leg.colorado.gov`` signed act / fiscal note ->
      ``enacted_legislation``
    * ``coag.gov/ai`` AG rulemaking page -> ``draft_regulation``
      (rules adopted 19 Nov 2026, not final — CO-U-01)
    * CourtListener docket -> ``court_decision``
    * Justia mirror of CRS §6-1-112 -> ``enacted_legislation``
      (mirror read; direct codified read outstanding — CO-U-03)
    """

    DOCKET_ENTRY_RE = re.compile(
        r"(\d{1,2}/\d{1,2}/\d{4})", re.IGNORECASE)

    def parse(self, raw):
        text = self._as_text(raw)
        record = {
            "kind": "colorado",
            "content_length_bytes": len(raw),
        }
        if "courtlistener.com" in self.url:
            record["docket_dates_found"] = sorted(
                set(self.DOCKET_ENTRY_RE.findall(text)))
            record["mentions_pi_motion"] = bool(re.search(
                r"preliminary injunction", text, re.IGNORECASE))
            record["mentions_stay"] = bool(re.search(
                r"stay(?:ed|ing|s)?", text, re.IGNORECASE))
        if "leg.colorado.gov" in self.url:
            record["mentions_sb26189"] = "26-189" in text or "SB 26-189" in text
        if "coag.gov" in self.url:
            record["mentions_adopted_rules"] = bool(re.search(
                r"adopted|4 CCR 904-6", text, re.IGNORECASE))
            record["mentions_filing_pending"] = "Filing pending" in text
        return record

    def classify(self):
        url = self.url
        if "courtlistener.com" in url:
            return self._check_classification("court_decision")
        if "coag.gov" in url:
            return self._check_classification("draft_regulation")
        return self._check_classification("enacted_legislation")


class ISOPublicAdapter(SourceAdapter):
    """Public ISO pages about ISO/IEC 42001 — catalogue entry and
    committee news ONLY.

    This adapter never fetches or redistributes copyrighted standards
    text. ISO/IEC 42001:2023 is a paid standard: its text is not
    fetched, not stored, not quoted and not summarised beyond the
    public catalogue metadata (title, edition, status) that ISO
    publishes for free. If a configured URL ever returns content
    that looks like standards text (a long normative document), the
    parse step records only its length and a refusal note — it does
    not store the text.

    No ISO URL is cited in any of the package's ``sources.md``
    files, so no ISO source is seeded in ``config.json``. This
    adapter exists so an ISO public page can be added the moment one
    is cited, without code changes.
    """

    # Markers that suggest the response is standards text rather than
    # a public catalogue/committee page. Kept deliberately narrow.
    _STANDARDS_TEXT_MARKERS = (
        "All rights reserved", "ISO/IEC 42001:2023",
        "terms and definitions", "shall establish, implement, maintain",
    )

    def parse(self, raw):
        text = self._as_text(raw)
        looks_like_standard_text = (
            len(raw) > 200_000
            or sum(m in text for m in self._STANDARDS_TEXT_MARKERS) >= 3)
        record = {
            "kind": "iso_public",
            "content_length_bytes": len(raw),
            "looks_like_standards_text": looks_like_standard_text,
        }
        if looks_like_standard_text:
            # Refuse to retain or characterise standards text.
            record["note"] = ("Content resembles copyrighted standards "
                              "text; not stored, not quoted. Review the "
                              "source URL by hand.")
            return record
        record["mentions_42001"] = "42001" in text
        record["mentions_ai_management"] = bool(re.search(
            r"artificial intelligence management", text, re.IGNORECASE))
        return record

    def classify(self):
        return self._check_classification("official_guidance")


# Registry: adapter name (as used in config.json) -> class.
ADAPTERS = {
    "EUAIActAdapter": EUAIActAdapter,
    "NISTAdapter": NISTAdapter,
    "CaliforniaAdapter": CaliforniaAdapter,
    "ColoradoAdapter": ColoradoAdapter,
    "ISOPublicAdapter": ISOPublicAdapter,
}


def build_adapter(name, source_id, url):
    """Build an adapter by its config name. Raises KeyError on unknown names."""
    return ADAPTERS[name](source_id, url)
