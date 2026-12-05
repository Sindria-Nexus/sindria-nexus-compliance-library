#!/usr/bin/env python3
"""Opt-in link checker for the crosswalk package (Pass 5).

HEAD-checks the load-bearing external URLs listed in the package — the CSV
Source_URLs plus every URL in the framework `docs/sources.md` files
(deduplicated) — and classifies each one:

    OK       2xx: the URL serves.
    REDIRECT 3xx: the URL redirects (the Location is reported; the target is
             NOT followed, so a redirect is a prompt to update the link,
             not a failure).
    BLOCKED  401/403/429, timeout, or connection error: the URL could not be
             verified from here. BLOCKED means "could not verify", NOT
             "dead" — 401/403 in particular are the normal responses of
             leginfo, CourtListener, justice.gov and similar sites to
             automated requests. (401 is classed BLOCKED, not DEAD, because
             the live run showed justice.gov returning 401 to automated
             requests for documents verified in the browser in Pass 4.)
    DEAD     other 4xx/5xx, or a DNS failure: the URL does not resolve or
             the server rejects it for a reason other than bot-blocking.

Usage:
    python3 scripts/check_links.py [--timeout SECONDS] [--workers N]
    python3 scripts/check_links.py --self-test   # classification unit tests, no network

Exit code: 1 if any URL is DEAD, else 0. This script is OPT-IN and needs
network access; it is deliberately NOT run by verify_pass4.py, which must
stay offline.
"""

import argparse
import csv
import re
import socket
import sys
import urllib.error
import urllib.request
from concurrent.futures import ThreadPoolExecutor, as_completed
from pathlib import Path
from urllib.parse import urlparse

PKG = Path(__file__).resolve().parent.parent  # repository root

if str(PKG) not in sys.path:
    sys.path.insert(0, str(PKG))
from monitoring.politeness import (  # noqa: E402
    SafeRedirectHandler, UnsafeHostError, validate_public_url)

URL_RE = re.compile(r"https?://[^\s)>\]\"']+")
CSV_PATHS = (
    "california-preview/data/ca_mappings.csv",
    "eu-ai-act/data/eu_mappings.csv",
    "nist-ai-rmf/data/nist_mappings.csv",
    "colorado/data/co_mappings.csv",
)
USER_AGENT = "SindriaNexus-Crosswalk-LinkCheck/1.0 (+https://sindrianexus.com)"


def collect_urls():
    """Load-bearing external URLs: CSV Source_URLs + sources.md files."""
    urls = set()
    for rel in CSV_PATHS:
        with open(PKG / rel, newline="", encoding="utf-8") as fh:
            for row in csv.DictReader(fh):
                if row.get("Source_URL"):
                    urls.add(row["Source_URL"].strip())
    for path in sorted(PKG.rglob("sources.md")):
        for m in URL_RE.finditer(path.read_text(encoding="utf-8")):
            urls.add(m.group(0).rstrip(".,;"))
    return sorted(urls)


def classify_status(status):
    """Classify an HTTP status code. Pure function — unit-tested, no network."""
    if 200 <= status < 300:
        return "OK"
    if 300 <= status < 400:
        return "REDIRECT"
    if status in (401, 403, 429):
        return "BLOCKED"
    return "DEAD"


def classify_error(exc):
    """Classify a request failure. DNS failure is DEAD; anything else that
    prevented a response (timeout, refused/reset connection) is BLOCKED —
    the link was not proven dead, it was merely unreachable from here."""
    if isinstance(exc, urllib.error.URLError):
        reason = exc.reason
        if isinstance(reason, socket.gaierror):
            return "DEAD", f"DNS failure: {reason}"
        if isinstance(reason, TimeoutError) or "timed out" in str(reason):
            return "BLOCKED", f"timeout: {reason}"
        return "BLOCKED", f"unreachable: {reason}"
    if isinstance(exc, TimeoutError):
        return "BLOCKED", "timeout"
    return "BLOCKED", f"unreachable: {exc}"


def check_one(url, timeout):
    """HEAD the URL (falling back to a ranged GET where HEAD is refused or
    where HEAD returns an error other than bot-blocking); returns
    (url, status_or_None, class, detail).

    D1/D2 (Pass 7 security review): the URL is validated with the
    shared SSRF guard (``monitoring.politeness.validate_public_url``)
    BEFORE any request — this refuses private IP literals (M-1, Pass 6),
    obfuscated numeric forms such as ``2130706433`` (which resolve to
    127.0.0.1), and hostnames that resolve to a denied address. The
    request goes through an opener built with ``SafeRedirectHandler``,
    so a cross-registrable-domain redirect is returned unfollowed
    (3xx) instead of chased, and the final URL is re-validated after
    any same-domain redirect. Hostnames are not refused merely for
    being unresolvable: the fetch then fails as a DNS error (DEAD),
    as before.
    """
    try:
        validate_public_url(url)
    except UnsafeHostError as exc:
        return url, None, "BLOCKED", f"refused: {exc}"
    req = urllib.request.Request(url, method="HEAD",
                                 headers={"User-Agent": USER_AGENT})
    opener = urllib.request.build_opener(SafeRedirectHandler())
    try:
        with opener.open(req, timeout=timeout) as resp:
            try:
                validate_public_url(resp.geturl())
            except UnsafeHostError as exc:
                return url, None, "BLOCKED", \
                    f"refused redirect target: {exc}"
            return url, resp.status, classify_status(resp.status), ""
    except urllib.error.HTTPError as exc:
        # HTTPError carries the real status. 401/403/429 are bot-blocking:
        # take them at face value. Any other HEAD error is retried with a
        # ranged GET, because some servers (notably nvlpubs.nist.gov for
        # PDFs) answer HEAD with 404/405 while GET serves fine.
        if exc.code not in (401, 403, 429):
            return _get_fallback(url, timeout)
        location = exc.headers.get("Location", "") if exc.headers else ""
        return url, exc.code, classify_status(exc.code), \
            f"-> {location}" if location else ""
    except Exception as exc:  # noqa: BLE001 - classified, not raised
        cls, detail = classify_error(exc)
        return url, None, cls, detail


def _get_fallback(url, timeout):
    get_req = urllib.request.Request(
        url, method="GET",
        headers={"User-Agent": USER_AGENT, "Range": "bytes=0-0"})
    opener = urllib.request.build_opener(SafeRedirectHandler())
    try:
        with opener.open(get_req, timeout=timeout) as resp:
            try:
                validate_public_url(resp.geturl())
            except UnsafeHostError as exc:
                return url, None, "BLOCKED", \
                    f"refused redirect target: {exc}"
            return url, resp.status, classify_status(resp.status), "via GET"
    except urllib.error.HTTPError as exc2:
        location = exc2.headers.get("Location", "") if exc2.headers else ""
        return url, exc2.code, classify_status(exc2.code), \
            (f"-> {location}" if location else "") + " (via GET)"
    except Exception as exc2:  # noqa: BLE001 - classified, not raised
        cls, detail = classify_error(exc2)
        return url, None, cls, detail


def main(argv=None):
    ap = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    ap.add_argument("--timeout", type=float, default=15.0,
                    help="per-request timeout in seconds (default 15)")
    ap.add_argument("--workers", type=int, default=8,
                    help="concurrent workers (default 8)")
    ap.add_argument("--self-test", action="store_true",
                    help="run the classification unit tests (no network) and exit")
    args = ap.parse_args(argv)

    # L-10 (Pass 6 security review): unvalidated flags used to raise
    # uncaught ValueErrors at run time (0 workers, negative timeout).
    if not 1 <= args.workers <= 64:
        ap.error("--workers must be 1..64")
    if args.timeout <= 0:
        ap.error("--timeout must be > 0")

    if args.self_test:
        return 0 if self_test() else 1

    urls = collect_urls()
    print(f"checking {len(urls)} unique URLs (timeout {args.timeout}s, "
          f"{args.workers} workers)")
    results = []
    with ThreadPoolExecutor(max_workers=args.workers) as pool:
        futures = {pool.submit(check_one, u, args.timeout): u for u in urls}
        for fut in as_completed(futures):
            results.append(fut.result())
    results.sort(key=lambda r: (r[2], r[0]))

    counts = {}
    for url, status, cls, detail in results:
        counts[cls] = counts.get(cls, 0) + 1
        host = urlparse(url).netloc
        print(f"{cls:9s} {status if status else '-':>3}  {url}"
              + (f"  {detail}" if detail else ""))
    print(f"\nTOTAL: {len(results)} URLs — " +
          ", ".join(f"{k} {v}" for k, v in sorted(counts.items())))
    print("Note: BLOCKED means 'could not verify from here' (403/429, timeout, "
          "connection error), not 'dead'. Only DEAD fails this check.")
    if counts.get("DEAD"):
        print(f"FAIL: {counts['DEAD']} DEAD link(s)")
        return 1
    print("OK: no DEAD links")
    return 0


def self_test():
    """Classification unit tests only — no network."""
    cases = [
        # (status, expected class)
        (200, "OK"), (204, "OK"), (301, "REDIRECT"), (302, "REDIRECT"),
        (307, "REDIRECT"), (308, "REDIRECT"), (400, "DEAD"), (401, "BLOCKED"),
        (403, "BLOCKED"), (404, "DEAD"), (429, "BLOCKED"), (500, "DEAD"),
        (502, "DEAD"), (503, "DEAD"),
    ]
    ok = True
    for status, expected in cases:
        got = classify_status(status)
        if got != expected:
            print(f"FAIL: classify_status({status}) = {got}, expected {expected}")
            ok = False
    # DNS failure is DEAD; timeout / refused connection is BLOCKED.
    dns = urllib.error.URLError(socket.gaierror(-2, "Name or service not known"))
    cls, _ = classify_error(dns)
    if cls != "DEAD":
        print(f"FAIL: DNS error classified {cls}, expected DEAD")
        ok = False
    timeout = urllib.error.URLError(TimeoutError("timed out"))
    cls, _ = classify_error(timeout)
    if cls != "BLOCKED":
        print(f"FAIL: timeout classified {cls}, expected BLOCKED")
        ok = False
    refused = urllib.error.URLError(ConnectionRefusedError("refused"))
    cls, _ = classify_error(refused)
    if cls != "BLOCKED":
        print(f"FAIL: refused connection classified {cls}, expected BLOCKED")
        ok = False
    if ok:
        print(f"check_links self-test: OK ({len(cases)} status cases + "
              "3 error cases)")
    return ok


if __name__ == "__main__":
    sys.exit(main())
