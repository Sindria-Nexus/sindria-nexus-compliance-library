"""Content normalisation for the crosswalk source monitor.

Raw bytes from a fetch are not comparable across checks: a page can
gain a navigation item, a tracking query string or a reflowed
whitespace run without any regulatory content moving. Normalisation
turns retrieved bytes into a stable, line-oriented text form so the
change classifier (``classify_change.py``) can tell a reflow from a
real edit — and so a hash change that is only formatting does not
reach a human as a regulatory change.

What normalisation does
-----------------------
* Decode as UTF-8 (errors replaced — a byte that is not decodable
  text is not regulatory content).
* Strip ``<script>`` / ``<style>`` blocks entirely (code, not text).
* Strip all remaining HTML tags (attributes included: a changed
  ``class`` or ``data-`` attribute is layout, not law).
* Unescape HTML entities (``&amp;`` -> ``&``) and normalise
  non-breaking spaces to plain spaces.
* Split into lines, collapse every run of whitespace inside a line
  to a single space, strip leading/trailing space, drop empty lines.
* Drop nothing else: boilerplate lines (navigation, footer,
  copyright) are KEPT and tagged by :func:`classify_line`, because
  the classifier needs to see that a change touched *only* those
  lines in order to call it editorial.

A fingerprint (see :func:`fingerprint`) is what a snapshot stores:
the SHA-256 of the normalised text, one SHA-256 per normalised line
(capped — see ``MAX_FINGERPRINT_LINES``), the per-line kind tags,
and the extracted structural identifiers (article / section /
function codes). The full normalised text is deliberately NOT stored
in snapshots: the monitor stores hashes and markers, never bulk
copied page text (see ``monitoring/README.md`` "Copyright boundary").
The fingerprint is enough to diff a later check against: added lines
are visible in full (the new text is in hand), removed lines are
visible by kind and count (their hashes and tags were stored).

Deterministic, standard library only, no network. Text is parsed,
never executed or evaluated.
"""

import hashlib
import html as html_lib
import re

# A fingerprint stores at most this many line hashes/kinds. Pages
# longer than this are still fingerprinted — the tail is dropped and
# ``truncated`` is set, so a later diff says so instead of silently
# comparing a prefix as if it were the whole document.
MAX_FINGERPRINT_LINES = 5000

_SCRIPT_STYLE_RE = re.compile(
    r"<(script|style)\b[^>]*>.*?</\1\s*>",
    re.IGNORECASE | re.DOTALL)
_TAG_RE = re.compile(r"<[^>]*>")
_WS_RE = re.compile(r"\s+")

# Article / section / function identifiers, extracted from the
# normalised text so the classifier and the impact matcher can see
# *which* provisions moved. Patterns are deliberately narrow and
# literal: they name provisions, they do not interpret them.
ARTICLE_RE = re.compile(r"\bArticle\s+(\d+[a-z]?)\b", re.IGNORECASE)
ANNEX_RE = re.compile(r"\bAnnex\s+([IVX]+|\d+[a-z]?)\b", re.IGNORECASE)
SECTION_RE = re.compile(
    r"§\s*(\d+(?:\.\d+)?(?:-\d+(?:\.\d+)?)?)", re.IGNORECASE)
NIST_CODE_RE = re.compile(
    r"\b(GOVERN|MAP|MEASURE|MANAGE)-\d+(?:\.\d+)?\b")
CO_SECTION_RE = re.compile(r"\b6-1-1\d\d\b")


def normalize_content(raw, content_type=""):
    """Normalise retrieved bytes to stable line-oriented text.

    ``raw`` is bytes; ``content_type`` is advisory only (a PDF's raw
    bytes are normalised the same way — tags are absent, so the text
    passes through whitespace collapsing unchanged). Returns a single
    string, one normalised line per line, ``\\n``-joined, no trailing
    newline.
    """
    if isinstance(raw, bytes):
        text = raw.decode("utf-8", errors="replace")
    else:
        text = str(raw)
    text = _SCRIPT_STYLE_RE.sub("\n", text)
    text = _TAG_RE.sub("\n", text)
    text = html_lib.unescape(text)
    text = text.replace("\u00a0", " ")
    lines = []
    for raw_line in text.splitlines():
        line = _WS_RE.sub(" ", raw_line).strip()
        if line:
            lines.append(line)
    return "\n".join(lines)


# ---------------------------------------------------------------- line kinds
# A line's kind is a *lexical* tag used only by the change classifier.
# It says what sort of text the line is, never what it means legally.

_BOILERPLATE_RE = re.compile(
    r"(copyright|all rights reserved|cookie|privacy policy|"
    r"terms of (use|service)|site map|sitemap|breadcrumb|"
    r"skip to (main )?content|back to top|menu|navigation|"
    r"subscribe|newsletter|follow us|share this page|"
    r"you are here)",
    re.IGNORECASE)
_DATESTAMP_RE = re.compile(
    r"\b(last (updated|modified|reviewed)|date (published|modified|"
    r"issued)|published on|updated on|version\s+\d|"
    r"consolidated version|celex\s+\d{5}[a-z]\d{4})",
    re.IGNORECASE)
_INTERPRETATION_RE = re.compile(
    r"\b(interpret\w*|guidance|clarif\w*|recommend\w*|should\b|"
    r"note that|for example|in practice|in other words)\b",
    re.IGNORECASE)
_DUTY_RE = re.compile(
    r"\b(shall|must\b|required to|prohibit\w*|forbidden|"
    r"penalt\w*|fine[sd]?\b|liable|obligation|duty|duties|"
    r"sanction\w*|enforce\w*)\b",
    re.IGNORECASE)
_NUMERIC_RE = re.compile(
    r"(\$\s?\d|\d+\s?%|€\s?\d|\d{1,3}(,\d{3})+|\b\d+\s+"
    r"(years?|months?|days?|euros?|dollars?)\b|"
    r"\b(threshold|exceed\w*|above|below)\b.{0,30}\d)",
    re.IGNORECASE)
_DATE_RE = re.compile(
    r"\b(\d{1,2}\s+(January|February|March|April|May|June|July|"
    r"August|September|October|November|December)\s+\d{4}|"
    r"\d{4}-\d{2}-\d{2}|\d{1,2}/\d{1,2}/\d{4})\b")
_EFFECTIVE_RE = re.compile(
    r"\b(effective (date|from|on)|applies from|comes into force|"
    r"entry into force|in force (from|on))\b",
    re.IGNORECASE)
# A line that *begins* with a provision marker is a heading for that
# provision, not a duty sentence that happens to cite it.
_HEADING_RE = re.compile(
    r"^(Article\s+\d|Annex\s+[IVX\d]|Section\s+\d+|§\s*\d+|"
    r"(GOVERN|MAP|MEASURE|MANAGE)-\d)",
    re.IGNORECASE)


def classify_line(line):
    """Tag one normalised line. Exactly one kind is returned.

    Priority order matters — a line can match several patterns, and
    the most change-significant tag wins: a duty line that also
    carries a date is a ``duty`` line (the date is part of the duty),
    while a bare "Last updated: ..." line is a ``datestamp``. A line
    that *starts* with a provision marker ("Article 5 ...",
    "§22757.12 ...") is a ``provision`` heading even when the rest
    of the heading names a prohibition; a duty line that merely
    cites a provision mid-sentence stays a ``duty`` line.
    """
    if _BOILERPLATE_RE.search(line):
        return "boilerplate"
    if _HEADING_RE.match(line):
        return "provision"
    if _EFFECTIVE_RE.search(line):
        return "duty"  # an effective/application date is part of a duty
    if _DUTY_RE.search(line) or _NUMERIC_RE.search(line):
        return "duty"
    if _DATESTAMP_RE.search(line) or _DATE_RE.search(line):
        return "datestamp"
    if _INTERPRETATION_RE.search(line):
        return "interpretation"
    if ARTICLE_RE.search(line) or ANNEX_RE.search(line) \
            or SECTION_RE.search(line) or NIST_CODE_RE.search(line):
        return "provision"
    return "other"


def extract_identifiers(text):
    """Structural identifiers present in normalised text.

    Returns ``{"articles": [...], "annexes": [...], "sections":
    [...], "nist_codes": [...]}`` — sorted, deduplicated. These are
    provision *names* (Article 5, §22757.12, GOVERN-1.1), used by the
    classifier to spot a new/removed requirement and by the impact
    matcher to name the crosswalk rows that may be affected. They say
    nothing about what the provision requires.
    """
    return {
        "articles": sorted({m.group(1) for m in ARTICLE_RE.finditer(text)},
                           key=lambda a: (int(re.match(r"\d+", a).group()), a)),
        "annexes": sorted({m.group(1).upper()
                           for m in ANNEX_RE.finditer(text)}),
        "sections": sorted({m.group(1) for m in SECTION_RE.finditer(text)}),
        "nist_codes": sorted({m.group(0).upper()
                              for m in NIST_CODE_RE.finditer(text)}),
    }


def _line_hash(line):
    return hashlib.sha256(line.encode("utf-8")).hexdigest()


def fingerprint(normalized_text):
    """Fingerprint of normalised text, for storage in a snapshot.

    ``line_hashes`` / ``line_kinds`` are parallel lists (same order
    as the lines). ``identifiers`` is the extracted provision set.
    ``counts`` tallies lines per kind. ``sha256`` is the hash of the
    whole normalised text. ``truncated`` is True when the page had
    more lines than ``MAX_FINGERPRINT_LINES`` — the stored lists are
    then a prefix, and a later diff must say so.
    """
    lines = normalized_text.split("\n") if normalized_text else []
    truncated = len(lines) > MAX_FINGERPRINT_LINES
    kept = lines[:MAX_FINGERPRINT_LINES]
    kinds = [classify_line(line) for line in kept]
    counts = {}
    for kind in kinds:
        counts[kind] = counts.get(kind, 0) + 1
    return {
        "sha256": hashlib.sha256(
            normalized_text.encode("utf-8")).hexdigest(),
        "line_count": len(lines),
        "truncated": truncated,
        "line_hashes": [_line_hash(line) for line in kept],
        "line_kinds": kinds,
        "identifiers": extract_identifiers(normalized_text),
        "counts": counts,
    }
