"""Politeness and safety layer for the crosswalk source monitor.

Hard requirements, implemented here — not merely documented:

* robots.txt is checked (via ``urllib.robotparser``) before every fetch.
  A disallow is a hard refusal: the fetch does not happen.
* Every request carries a project-identifying User-Agent.
* Per-host rate limiting: a minimum of 5 seconds between requests to the
  same host.
* 30-second timeout and a 5 MB size cap on every network read.
* Exponential backoff on 429 / 5xx (max 3 attempts).
* Redirects to a different *registrable domain* are never followed
  silently: the redirect is logged and the 3xx response is returned
  as-is (the link-checker's REDIRECT classification), so a human can
  decide whether the new target is legitimate.
* Retrieved content is never executed or evaluated: bytes are returned
  to the caller for text/JSON parsing only.

No function in this module performs a fetch without going through
``fetch_url`` (or an explicit, test-injected opener with the same
signature).
"""

import ipaddress
import logging
import socket
import threading
import time
import urllib.error
import urllib.parse
import urllib.request
import urllib.robotparser
from dataclasses import dataclass, field

log = logging.getLogger("crosswalk.monitor.politeness")

USER_AGENT = "SindriaNexus-Crosswalk-Monitor/1.0 (+https://sindrianexus.com)"

# Hard limits. Do not raise these without a written justification:
# they are the politeness contract of this monitor.
MIN_INTERVAL_SECONDS = 5.0      # minimum gap between requests, same host
REQUEST_TIMEOUT_SECONDS = 30.0  # per-request socket timeout
MAX_BYTES = 5 * 1024 * 1024     # 5 MB cap on any single network read
MAX_ATTEMPTS = 3                # fetch attempts (1 initial + 2 retries)
BACKOFF_BASE_SECONDS = 2.0      # retry delays: 2s, 4s, then give up

# HTTP statuses that are worth retrying with backoff. 401/403 are NOT
# retried: they are bot-blocking, and hammering a host that has refused
# us is exactly what the politeness rules exist to prevent.
RETRYABLE_STATUSES = frozenset({429, 500, 502, 503, 504})


class RobotDenied(Exception):
    """robots.txt disallows fetching this URL with our User-Agent."""


class SizeCapExceeded(Exception):
    """The response exceeded the 5 MB size cap; the read was aborted."""


class CrossDomainRedirect(Exception):
    """A redirect pointed at a different registrable domain.

    Raised only when a redirect is *followed* through a path that does
    not go through :class:`SafeRedirectHandler`; the handler itself
    returns the 3xx response instead of raising, so this exception is
    a backstop for direct ``urlopen`` use.
    """


class UnsafeHostError(Exception):
    """A fetch target is not a public host (private/loopback/link-local
    address, or a hostname resolving to one)."""


# Multi-label public suffixes where the registrable domain is three
# labels, not two (``example.co.uk``, not ``co.uk``). Deliberately a
# small curated set, not a full public-suffix list: anything not listed
# falls back to the two-label rule, and the SSRF guard in
# :func:`validate_public_url` independently blocks private targets even
# if a redirect slips past the domain check. Extend this set when a
# monitored source lives under a suffix it does not cover.
_MULTI_LABEL_SUFFIXES = frozenset({
    "co.uk", "org.uk", "ac.uk", "gov.uk", "nhs.uk", "police.uk",
    "com.au", "net.au", "org.au", "edu.au", "gov.au",
    "co.jp", "or.jp", "ne.jp",
    "co.nz", "org.nz", "ac.nz", "govt.nz",
    "co.kr", "or.kr",
    "com.br", "org.br", "gov.br",
    "github.io", "gitlab.io",
})


def registrable_domain(host):
    """Best-effort registrable domain of a hostname.

    IP literals return themselves: same-domain only on exact match
    (``127.0.0.1`` and ``10.0.0.1`` are different hosts, not the same
    "domain"). Hostnames under a known multi-label public suffix use
    three labels (``a.example.co.uk`` -> ``example.co.uk``); all other
    hostnames use the last two labels (``eur-lex.europa.eu`` ->
    ``europa.eu``). This is a heuristic, not a public-suffix-list
    lookup: it is conservative in the safe direction for the hosts this
    monitor visits (``.gov``, ``.europa.eu``, ``.nist.gov``), and any
    redirect whose target domain is *not* provably the same is treated
    as cross-domain. Two hosts under the same registrable domain
    (``a.example.co.uk`` and ``b.example.co.uk``) are the same domain
    by this definition and a redirect between them is allowed.
    """
    if not host:
        return ""
    host = host.lower().rstrip(".")
    try:
        ipaddress.ip_address(host)
        return host
    except ValueError:
        pass  # hostname, not a literal: fall through to the label rules
    labels = host.split(".")
    for suffix in _MULTI_LABEL_SUFFIXES:
        parts = suffix.split(".")
        if host == suffix:
            return host
        if host.endswith("." + suffix) and len(labels) > len(parts):
            return ".".join(labels[-(len(parts) + 1):])
    if len(labels) <= 2:
        return host
    return ".".join(labels[-2:])


def _address_is_denied(ip):
    """True if *ip* (an ``ipaddress`` object) is in a range the monitor
    must never fetch: loopback, RFC 1918 private, link-local,
    CGNAT (100.64/10), unspecified, multicast, or IPv6 unique-local.
    Deliberately an explicit denylist, NOT ``ip.is_global``: sandboxed
    resolvers answer every public name from 198.18.0.0/15
    (benchmarking range, RFC 2544), and ``is_global`` is False there —
    using it would reject every legitimate fetch in such an
    environment. 198.18/15 is not denied: it is not routable to the
    operator's LAN, so a target there cannot reach internal services;
    a literal 198.18.x address in config is still suspicious, but the
    request cannot escape to anything sensitive.
    """
    denied = (
        ip.is_loopback or ip.is_link_local or ip.is_multicast
        or ip.is_unspecified or ip.is_reserved
    )
    if denied:
        return True
    for network in _DENIED_NETWORKS:
        if ip.version == network.version and ip in network:
            return True
    return False


_DENIED_NETWORKS = (
    ipaddress.ip_network("10.0.0.0/8"),
    ipaddress.ip_network("172.16.0.0/12"),
    ipaddress.ip_network("192.168.0.0/16"),
    ipaddress.ip_network("100.64.0.0/10"),
    ipaddress.ip_network("fc00::/7"),
    # D3 (Pass 7 security review): the documentation ranges
    # (TEST-NET-1/2/3, 2001:db8::/32) are non-routable, so a fetch
    # would fail anyway — denying them explicitly is defense in depth.
    ipaddress.ip_network("192.0.2.0/24"),
    ipaddress.ip_network("198.51.100.0/24"),
    ipaddress.ip_network("203.0.113.0/24"),
    ipaddress.ip_network("2001:db8::/32"),
)


def _resolved_addresses_public(host):
    """DNS check for ``host``: True if no resolved address is denied,
    False if any is denied, None if the host cannot be resolved at all
    (the caller then lets the fetch proceed — it will fail as a DNS
    error and be recorded BLOCKED, as before)."""
    try:
        infos = socket.getaddrinfo(host, None, proto=socket.IPPROTO_TCP)
    except (socket.gaierror, UnicodeError):
        return None
    addrs = {info[4][0] for info in infos if info[4]}
    if not addrs:
        return None
    for addr in addrs:
        try:
            ip = ipaddress.ip_address(addr)
        except ValueError:
            return False
        if _address_is_denied(ip):
            return False
    return True


def validate_public_url(url, resolve=True):
    """Reject a URL whose host is not public.

    Raises :class:`UnsafeHostError` if the host is an IP literal in a
    denied range (loopback, RFC 1918, link-local 169.254.0.0/16,
    CGNAT, unspecified, multicast, IPv6 unique-local), or — when
    ``resolve`` is True — if the hostname resolves to any such
    address. ``resolve=False`` performs the literal-only check (used
    at config-load time, where no DNS lookup belongs). An
    unresolvable hostname is NOT rejected here: the fetch itself will
    fail as a DNS error and be recorded BLOCKED, exactly as before.
    """
    parsed = urllib.parse.urlparse(url)
    host = parsed.hostname or ""
    if not host:
        raise UnsafeHostError(f"URL has no host: {url!r}")
    # P72-8 (Phase 9): refuse embedded credentials (userinfo).
    # This package never needs authenticated fetches — every
    # monitored source is a public page — and a credentialed URL
    # is a secrets-handling hazard: the pre-fix error messages
    # below echo the full URL, so a ``user:password@`` URL in
    # config had its password copied into the exception text (and
    # from there into logs / review-queue records). This check
    # runs first, so no later message can echo a credentialed
    # URL, and its own message names only the host, never the
    # URL. (urllib itself does not transmit URL userinfo as an
    # Authorization header in Python 3.12 — a live probe showed
    # the request fails before reaching the server — but the
    # echo hazard was real and is now closed at the guard.)
    if parsed.username is not None or parsed.password is not None:
        raise UnsafeHostError(
            "URL must not contain embedded credentials (userinfo); "
            f"refusing fetch target with host {host!r}")
    try:
        ip = ipaddress.ip_address(host)
    except ValueError:
        ip = None
    if ip is not None:
        if _address_is_denied(ip):
            raise UnsafeHostError(
                f"host {host!r} is not a public address (refusing SSRF "
                f"target): {url!r}")
        return
    if resolve and _resolved_addresses_public(host) is False:
        raise UnsafeHostError(
            f"host {host!r} resolves to a denied address (refusing "
            f"SSRF target): {url!r}")


class SafeRedirectHandler(urllib.request.HTTPRedirectHandler):
    """Redirect handler that refuses cross-registrable-domain targets.

    Same-domain (or same registrable domain) redirects are followed
    exactly as ``urllib`` does by default. A redirect to a different
    registrable domain is logged and NOT followed: ``redirect_request``
    returns ``None``, which makes ``urllib`` return the 3xx response
    to the caller instead of chasing the Location.
    """

    def redirect_request(self, req, fp, code, msg, headers, newurl):
        source_host = urllib.parse.urlparse(req.full_url).hostname or ""
        target_host = urllib.parse.urlparse(newurl).hostname or ""
        if registrable_domain(target_host) != registrable_domain(source_host):
            log.warning(
                "cross-domain redirect refused: %s -> %s (HTTP %s); "
                "returning the 3xx response unfollowed",
                req.full_url, newurl, code)
            return None
        return super().redirect_request(req, fp, code, msg, headers, newurl)


class RateLimiter:
    """Per-host minimum-interval rate limiter (default: 5 seconds).

    ``clock`` and ``sleep`` are injectable so tests can verify the
    limiting behaviour without waiting in real time.
    """

    def __init__(self, min_interval=MIN_INTERVAL_SECONDS,
                 clock=time.monotonic, sleep=time.sleep):
        self.min_interval = min_interval
        self._clock = clock
        self._sleep = sleep
        self._lock = threading.Lock()
        self._last = {}  # host -> monotonic time of last request

    def wait(self, host):
        """Block until ``min_interval`` has elapsed since the last
        request to ``host``, then record this request's time."""
        with self._lock:
            now = self._clock()
            last = self._last.get(host)
            if last is not None:
                remaining = self.min_interval - (now - last)
                if remaining > 0:
                    self._sleep(remaining)
                    now = self._clock()
            self._last[host] = now


# One process-wide limiter: the 5-second rule is per host across the
# whole monitor, not per adapter or per thread.
DEFAULT_LIMITER = RateLimiter()


def check_robots(url, user_agent=USER_AGENT, timeout=REQUEST_TIMEOUT_SECONDS,
                 urlopen_fn=None):
    """Return ``(allowed, reason)`` for fetching ``url``.

    Fetches and parses the host's robots.txt. If robots.txt cannot be
    fetched at all (network error, 404, timeout), the fetch is allowed
    — that is the standard fail-open behaviour for an absent robots.txt
    — and the reason records that the file was unavailable. A parsed
    disallow is a hard denial.
    """
    parsed = urllib.parse.urlparse(url)
    robots_url = f"{parsed.scheme}://{parsed.netloc}/robots.txt"
    parser = urllib.robotparser.RobotFileParser(robots_url)
    # The robots fetch goes through the same SafeRedirectHandler as a
    # normal fetch (a robots.txt redirect must not bypass the
    # cross-domain guard) unless the caller injected a fake opener.
    if urlopen_fn is None:
        opener = urllib.request.build_opener(SafeRedirectHandler()).open
    else:
        opener = urlopen_fn
    try:
        # RobotFileParser.read() uses urllib.request.urlopen internally;
        # pass our opener through by monkeypatching is avoided — instead
        # read the file ourselves and feed the parser the lines.
        request = urllib.request.Request(
            robots_url, headers={"User-Agent": user_agent})
        with opener(request, timeout=timeout) as resp:
            body = resp.read(MAX_BYTES)
        parser.parse(body.decode("utf-8", errors="replace").splitlines())
    except Exception as exc:  # noqa: BLE001 - any robots.txt failure
        log.info("robots.txt unavailable for %s (%s); treating as allowed",
                 parsed.netloc, exc)
        return True, f"robots.txt unavailable ({exc}); allowed"
    allowed = parser.can_fetch(user_agent, url)
    return allowed, ("allowed by robots.txt" if allowed
                     else "disallowed by robots.txt")


@dataclass
class FetchResult:
    """What a fetch returned. ``raw`` is bytes; never eval() it."""
    raw: bytes
    url: str                       # URL as requested
    final_url: str                 # URL after same-domain redirects
    http_status: int | None        # None when no HTTP response arrived
    content_type: str = ""
    retrieved_at: str = ""         # ISO-8601 UTC timestamp
    attempts: int = 1
    robots_reason: str = ""
    classification: str = ""       # check_links classification (OK/REDIRECT/BLOCKED/DEAD)
    detail: str = ""               # human-readable note (redirect target, error, ...)
    redirect_refused: bool = False

    def content_hash(self):
        """SHA-256 hex digest of the raw bytes (change detection)."""
        import hashlib
        return hashlib.sha256(self.raw).hexdigest()


def _read_capped(response, max_bytes=MAX_BYTES):
    """Read a response body in chunks, aborting over ``max_bytes``."""
    chunks = []
    total = 0
    while True:
        chunk = response.read(65536)
        if not chunk:
            break
        total += len(chunk)
        if total > max_bytes:
            raise SizeCapExceeded(
                f"response exceeded the {max_bytes}-byte size cap "
                f"({total} bytes read so far); read aborted")
        chunks.append(chunk)
    return b"".join(chunks)


def fetch_url(url, *, limiter=None, user_agent=USER_AGENT,
              timeout=REQUEST_TIMEOUT_SECONDS, max_bytes=MAX_BYTES,
              max_attempts=MAX_ATTEMPTS, backoff_base=BACKOFF_BASE_SECONDS,
              sleep=time.sleep, urlopen_fn=None, check_robots_fn=None):
    """Fetch ``url`` under the full politeness contract.

    Order of operations: SSRF guard (reject non-public hosts) ->
    rate limit -> robots.txt check -> rate limit -> request.
    The robots fetch is rate-limited like any other request to the
    host (the pre-robots wait covers it; the per-attempt wait then
    enforces the gap before the real fetch). 429/5xx responses are
    retried with exponential backoff (2s, 4s) up to ``max_attempts``.
    401/403 are returned, not retried. Cross-registrable-domain
    redirects are refused by :class:`SafeRedirectHandler` and returned
    as 3xx results. After a successful fetch the final URL is
    re-validated: a redirect chain that ends on a non-public host is
    refused and its content is discarded (the request itself cannot be
    undone, but nothing from it is stored or parsed).

    ``urlopen_fn`` and ``check_robots_fn`` exist so tests can inject
    fakes; production callers leave them unset.
    """
    from datetime import datetime, timezone

    # SSRF guard first: never issue a request to a non-public host,
    # and never let a robots.txt fetch be the vector for one either.
    validate_public_url(url)

    limiter = limiter or DEFAULT_LIMITER
    host = urllib.parse.urlparse(url).hostname or ""
    limiter.wait(host)
    robots_check = check_robots_fn or check_robots
    allowed, robots_reason = robots_check(url, user_agent=user_agent)
    if not allowed:
        raise RobotDenied(f"robots.txt disallows fetching {url}")

    opener = urlopen_fn
    if opener is None:
        opener = urllib.request.build_opener(SafeRedirectHandler()).open

    last_error = None
    for attempt in range(1, max_attempts + 1):
        limiter.wait(host)
        request = urllib.request.Request(
            url, headers={"User-Agent": user_agent})
        try:
            with opener(request, timeout=timeout) as resp:
                raw = _read_capped(resp, max_bytes=max_bytes)
                status = getattr(resp, "status", 200)
                headers = getattr(resp, "headers", {}) or {}
                final_url = getattr(resp, "geturl", lambda: url)()
                # Re-validate after redirects: a chain ending on a
                # non-public host is refused and its content discarded
                # (the request itself cannot be undone, but nothing
                # from it is stored or parsed).
                validate_public_url(final_url)
                return FetchResult(
                    raw=raw, url=url, final_url=final_url,
                    http_status=status,
                    content_type=headers.get("Content-Type", ""),
                    retrieved_at=datetime.now(timezone.utc).isoformat(),
                    attempts=attempt, robots_reason=robots_reason,
                    classification=_classify(status))
        except SizeCapExceeded:
            raise
        except urllib.error.HTTPError as exc:
            # HTTPError *is* a response: it carries the real status.
            if exc.code in RETRYABLE_STATUSES and attempt < max_attempts:
                delay = backoff_base * (2 ** (attempt - 1))
                log.info("HTTP %s from %s (attempt %d/%d); retrying in %ss",
                         exc.code, url, attempt, max_attempts, delay)
                sleep(delay)
                last_error = exc
                continue
            location = ""
            try:
                location = (exc.headers or {}).get("Location", "")
            except Exception:  # noqa: BLE001 - headers may be absent
                location = ""
            return FetchResult(
                raw=b"", url=url, final_url=url, http_status=exc.code,
                retrieved_at=datetime.now(timezone.utc).isoformat(),
                attempts=attempt, robots_reason=robots_reason,
                classification=_classify(exc.code),
                detail=f"-> {location}" if location else "",
                redirect_refused=bool(location) and 300 <= exc.code < 400)
        except (urllib.error.URLError, TimeoutError, OSError) as exc:
            # No HTTP response arrived (DNS failure, timeout, refused
            # connection). These are not retried: a timeout may mean
            # the server is struggling, and re-hammering it helps
            # nobody. The outcome is recorded as BLOCKED/DEAD by the
            # caller via check_links' classification of the error.
            last_error = exc
            return FetchResult(
                raw=b"", url=url, final_url=url, http_status=None,
                retrieved_at=datetime.now(timezone.utc).isoformat(),
                attempts=attempt, robots_reason=robots_reason,
                classification=_classify_error(exc),
                detail=str(exc))
    # Unreachable in practice (the loop always returns or raises), but
    # keep the type checker and future editors honest.
    raise RuntimeError(f"fetch_url exhausted {max_attempts} attempts "
                       f"for {url} without a result: {last_error!r}")


def _classify(status):
    """HTTP-status classification, reused from scripts/check_links.py.

    Imported, not duplicated: check_links is the package's authority
    for OK / REDIRECT / BLOCKED / DEAD. The import is local so this
    module stays importable for its pure helpers (registrable_domain,
    RateLimiter) even where the scripts directory is absent.
    """
    import sys
    from pathlib import Path
    scripts_dir = str(Path(__file__).resolve().parent.parent / "scripts")
    if scripts_dir not in sys.path:
        sys.path.insert(0, scripts_dir)
    from check_links import classify_status  # noqa: PLC0415
    return classify_status(status)


def _classify_error(exc):
    """Error classification, reused from scripts/check_links.py."""
    import sys
    from pathlib import Path
    scripts_dir = str(Path(__file__).resolve().parent.parent / "scripts")
    if scripts_dir not in sys.path:
        sys.path.insert(0, scripts_dir)
    from check_links import classify_error  # noqa: PLC0415
    cls, _detail = classify_error(exc)
    return cls
