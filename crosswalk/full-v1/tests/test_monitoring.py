"""Tests for the crosswalk source-monitoring framework (Pass 6).

Stdlib unittest only. NO live network anywhere in this file: every
fetch goes through a fake ``urlopen`` serving fixture files, or
through a monkeypatched ``politeness.fetch_url`` returning fixture
bytes — and the DNS resolver itself is stubbed (see ``setUpModule``),
so no test can trigger a real DNS lookup even through the SSRF
guard's ``validate_public_url``. Run from the repository root:

    python3 -m unittest discover -s tests -v
"""

import hashlib
import io
import ipaddress
import json
import socket
import tempfile
import unittest
import urllib.error
import urllib.request
from datetime import datetime, timedelta, timezone
from pathlib import Path

from monitoring import politeness
from monitoring.adapters import (
    CLASSIFICATIONS,
    CaliforniaAdapter,
    ColoradoAdapter,
    EUAIActAdapter,
    ISOPublicAdapter,
    NISTAdapter,
    build_adapter,
)
from monitoring.monitor import (
    ReviewQueue,
    SnapshotStore,
    check_source,
    is_due,
    load_config,
)

FIXTURES = Path(__file__).resolve().parent / "fixtures"


def fixture(name):
    return (FIXTURES / name).read_bytes()


# ---------------------------------------------------------------- stubbed DNS
# The SSRF guard (monitoring/politeness.validate_public_url) resolves
# hostnames with socket.getaddrinfo, and fetch_url calls it on every
# fetch — including the fake-opener fetches in this file, whose URLs
# use the .test domain. Left unstubbed, this module would issue a real
# DNS lookup per fetch_url test. The stub below replaces the resolver
# for the whole module (restored in tearDownModule): IP literals
# resolve to themselves (no lookup is needed for a literal);
# "localhost" resolves to 127.0.0.1; every other hostname raises
# socket.gaierror, exactly the answer a resolver gives for .test
# names — but without touching the network. Production code is
# untouched: politeness.py still calls socket.getaddrinfo, and the
# SSRF guard's logic is exercised, not bypassed.
_REAL_GETADDRINFO = socket.getaddrinfo


def _stub_getaddrinfo(host, port, family=0, type=0, proto=0, flags=0):
    if host is None:
        raise socket.gaierror(socket.EAI_NONAME,
                              "Name or service not known")
    name = str(host).rstrip(".")
    try:
        ip = ipaddress.ip_address(name)
    except ValueError:
        ip = None
    if ip is not None:
        fam = socket.AF_INET6 if ip.version == 6 else socket.AF_INET
        return [(fam, socket.SOCK_STREAM, socket.IPPROTO_TCP, "",
                 (str(ip), port or 0))]
    if name.lower() == "localhost":
        return [(socket.AF_INET, socket.SOCK_STREAM, socket.IPPROTO_TCP,
                 "", ("127.0.0.1", port or 0))]
    raise socket.gaierror(socket.EAI_NONAME,
                          "Name or service not known")


def setUpModule():
    socket.getaddrinfo = _stub_getaddrinfo


def tearDownModule():
    socket.getaddrinfo = _REAL_GETADDRINFO


# ---------------------------------------------------------------- fakes

class FakeResponse:
    """Minimal urlopen response: read(n), status, headers, geturl()."""

    def __init__(self, body, status=200, headers=None, url="http://example.test/"):
        self._body = body
        self._pos = 0
        self.status = status
        self.headers = headers or {}
        self._url = url

    def read(self, n=-1):
        if n is None or n < 0:
            chunk, self._pos = self._body[self._pos:], len(self._body)
            return chunk
        chunk = self._body[self._pos:self._pos + n]
        self._pos += len(chunk)
        return chunk

    def geturl(self):
        return self._url

    def __enter__(self):
        return self

    def __exit__(self, *exc):
        return False


class FakeUrlopen:
    """Callable fake for urlopen: dispatch on URL, record calls."""

    def __init__(self, routes):
        # routes: {url_prefix: body_bytes | Exception | FakeResponse}
        self.routes = routes
        self.calls = []          # (url, timeout)
        self.call_count = 0

    def __call__(self, request, timeout=None):
        url = request.full_url if isinstance(request, urllib.request.Request) \
            else str(request)
        self.calls.append((url, timeout))
        self.call_count += 1
        for prefix, outcome in self.routes.items():
            if url.startswith(prefix):
                if isinstance(outcome, Exception):
                    raise outcome
                if isinstance(outcome, FakeResponse):
                    return outcome
                return FakeResponse(outcome, url=url)
        raise urllib.error.URLError(f"no fake route for {url}")


class FakeClock:
    """Controllable monotonic clock + sleep recorder for rate limiting."""

    def __init__(self):
        self.now = 1000.0
        self.sleeps = []

    def clock(self):
        return self.now

    def sleep(self, seconds):
        self.sleeps.append(seconds)
        self.now += seconds


def no_robots(url, user_agent=None):
    return True, "test: robots check skipped"


# ---------------------------------------------------------------- adapters

class TestAdapterClassification(unittest.TestCase):
    def test_each_adapter_returns_a_valid_classification(self):
        cases = [
            (EUAIActAdapter("eu-x", "https://eur-lex.europa.eu/legal-content/EN/TXT/?uri=CELEX%3A02024R1689-20260727"),
             "final_regulation"),
            (NISTAdapter("nist-x", "https://nvlpubs.nist.gov/nistpubs/ai/NIST.AI.100-1.pdf"),
             "official_guidance"),
            (NISTAdapter("nist-page", "https://www.nist.gov/itl/ai-risk-management-framework"),
             "official_guidance"),
            (CaliforniaAdapter("ca-sb53", "https://leginfo.legislature.ca.gov/faces/billTextClient.xhtml?bill_id=202520260SB53"),
             "enacted_legislation"),
            (CaliforniaAdapter("ca-cppa-text", "https://cppa.ca.gov/regulations/pdf/ccpa_updates_cyber_risk_admt_appr_text.pdf"),
             "final_regulation"),
            (CaliforniaAdapter("ca-cppa-page", "https://cppa.ca.gov/regulations/ccpa_updates"),
             "official_guidance"),
            (CaliforniaAdapter("ca-ca9", "https://www.ca9.uscourts.gov/opinions/"),
             "court_decision"),
            (CaliforniaAdapter("ca-doj", "https://www.justice.gov/opa/pr/department-justice-launches-super-intelligence-task-force"),
             "enforcement_announcement"),
            (ColoradoAdapter("co-act", "https://leg.colorado.gov/bill_files/116489/download"),
             "enacted_legislation"),
            (ColoradoAdapter("co-ag", "https://coag.gov/ai/"),
             "draft_regulation"),
            (ColoradoAdapter("co-docket", "https://www.courtlistener.com/docket/73171074/x-ai-llc-v-weiser/"),
             "court_decision"),
            (ColoradoAdapter("co-justia", "https://law.justia.com/codes/colorado/title-6/fair-trade-and-restraint-of-trade/article-1/part-1/section-6-1-112/"),
             "enacted_legislation"),
            (ISOPublicAdapter("iso-x", "https://www.iso.org/standard/81230.html"),
             "official_guidance"),
        ]
        for adapter, expected in cases:
            with self.subTest(adapter=adapter.source_id):
                got = adapter.classify()
                self.assertEqual(got, expected)
                self.assertIn(got, CLASSIFICATIONS)

    def test_build_adapter_registry(self):
        adapter = build_adapter(
            "EUAIActAdapter", "eu-x",
            "https://eur-lex.europa.eu/legal-content/EN/TXT/?uri=CELEX%3A02024R1689-20260727")
        self.assertIsInstance(adapter, EUAIActAdapter)
        with self.assertRaises(KeyError):
            build_adapter("NoSuchAdapter", "x", "https://example.test/")

    def test_classification_vocabulary_is_exactly_the_eight(self):
        self.assertEqual(CLASSIFICATIONS, {
            "proposed_legislation", "enacted_legislation",
            "final_regulation", "draft_regulation", "official_guidance",
            "court_decision", "enforcement_announcement",
            "consultation_document",
        })


class TestAdapterParsing(unittest.TestCase):
    def test_eu_adapter_parses_consolidated_text(self):
        record = EUAIActAdapter("eu-x", "https://eur-lex.europa.eu/").parse(
            fixture("eurlex_consolidated.html"))
        self.assertIn("02024R1689-20260727", record["celex_ids_found"])
        self.assertEqual(record["article_numbers_present"],
                         ["5", "6", "9", "50"])
        self.assertTrue(record["digital_omnibus_marker_present"])

    def test_nist_adapter_parses_pdf_markers(self):
        record = NISTAdapter("nist-x", "https://nvlpubs.nist.gov/").parse(
            fixture("nist_rmf.pdf"))
        self.assertTrue(record["is_pdf"])
        self.assertEqual(record["version_string"], "AI RMF 1.0")
        self.assertTrue(record["revision_marker_present"])
        self.assertTrue(record["mentions_genai_profile"])

    def test_california_adapter_parses_bill_text(self):
        record = CaliforniaAdapter(
            "ca-sb53",
            "https://leginfo.legislature.ca.gov/faces/billTextClient.xhtml"
            "?bill_id=202520260SB53").parse(fixture("ca_sb53.html"))
        self.assertEqual(record["bill_id"], "202520260SB53")
        self.assertTrue(record["markers"]["mentions_sb53"])

    def test_colorado_adapter_parses_docket(self):
        record = ColoradoAdapter(
            "co-docket",
            "https://www.courtlistener.com/docket/73171074/x-ai-llc-v-weiser/"
        ).parse(fixture("co_docket.html"))
        self.assertIn("04/27/2026", record["docket_dates_found"])
        self.assertTrue(record["mentions_pi_motion"])
        self.assertTrue(record["mentions_stay"])

    def test_iso_adapter_accepts_catalogue_page(self):
        record = ISOPublicAdapter(
            "iso-x", "https://www.iso.org/standard/81230.html").parse(
            fixture("iso_catalogue.html"))
        self.assertFalse(record["looks_like_standards_text"])
        self.assertTrue(record["mentions_42001"])

    def test_iso_adapter_refuses_standards_like_text(self):
        chunk = (b"All rights reserved. ISO/IEC 42001:2023 terms and "
                 b"definitions shall establish, implement, maintain ")
        raw = chunk * 3000  # > 200 KB and >= 3 normative markers
        self.assertGreater(len(raw), 200_000)
        record = ISOPublicAdapter(
            "iso-x", "https://www.iso.org/standard/81230.html").parse(raw)
        self.assertTrue(record["looks_like_standards_text"])
        self.assertIn("not stored", record["note"])
        self.assertNotIn("mentions_42001", record)


# ---------------------------------------------------------------- politeness

class TestPolitenessHelpers(unittest.TestCase):
    def test_registrable_domain(self):
        self.assertEqual(politeness.registrable_domain("eur-lex.europa.eu"),
                         "europa.eu")
        self.assertEqual(politeness.registrable_domain("www.nist.gov"),
                         "nist.gov")
        self.assertEqual(politeness.registrable_domain("coag.gov"), "coag.gov")
        self.assertEqual(politeness.registrable_domain(""), "")

    def test_cross_domain_redirect_is_refused(self):
        handler = politeness.SafeRedirectHandler()
        req = urllib.request.Request("https://eur-lex.europa.eu/legal-content/EN/TXT/")
        result = handler.redirect_request(
            req, None, 301, "Moved Permanently", {},
            "https://tracking.example.com/collect")
        self.assertIsNone(result)

    def test_same_domain_redirect_is_followed(self):
        handler = politeness.SafeRedirectHandler()
        req = urllib.request.Request("https://eur-lex.europa.eu/legal-content/EN/TXT/")
        result = handler.redirect_request(
            req, None, 301, "Moved Permanently", {},
            "https://eur-lex.europa.eu/legal-content/EN/TXT/?uri=CELEX%3A02024R1689")
        self.assertIsNotNone(result)
        self.assertTrue(result.full_url.startswith(
            "https://eur-lex.europa.eu/"))

    def test_rate_limiter_enforces_five_second_gap(self):
        fake = FakeClock()
        limiter = politeness.RateLimiter(clock=fake.clock, sleep=fake.sleep)
        limiter.wait("eur-lex.europa.eu")
        limiter.wait("eur-lex.europa.eu")
        limiter.wait("www.nist.gov")       # different host: no wait
        limiter.wait("eur-lex.europa.eu")
        self.assertEqual(fake.sleeps, [5.0, 5.0])
        self.assertEqual(politeness.MIN_INTERVAL_SECONDS, 5.0)

    def test_hard_limits(self):
        self.assertEqual(politeness.REQUEST_TIMEOUT_SECONDS, 30.0)
        self.assertEqual(politeness.MAX_BYTES, 5 * 1024 * 1024)
        self.assertEqual(politeness.MAX_ATTEMPTS, 3)

    def test_check_links_classification_is_reused_not_duplicated(self):
        # The package's authority is scripts/check_links.py; politeness
        # must agree with it exactly.
        self.assertEqual(politeness._classify(200), "OK")
        self.assertEqual(politeness._classify(301), "REDIRECT")
        self.assertEqual(politeness._classify(403), "BLOCKED")
        self.assertEqual(politeness._classify(404), "DEAD")
        self.assertEqual(politeness._classify(429), "BLOCKED")
        dns = urllib.error.URLError(socket.gaierror(-2, "Name or service not known"))
        self.assertEqual(politeness._classify_error(dns), "DEAD")
        timeout = urllib.error.URLError(TimeoutError("timed out"))
        self.assertEqual(politeness._classify_error(timeout), "BLOCKED")


class TestRobotsTxt(unittest.TestCase):
    def test_disallow_is_a_hard_denial(self):
        fake = FakeUrlopen({
            "https://example.test/robots.txt": fixture("robots_disallow.txt"),
        })
        allowed, reason = politeness.check_robots(
            "https://example.test/some/page", urlopen_fn=fake)
        self.assertFalse(allowed)
        self.assertIn("disallowed", reason)

    def test_allow_permits_fetch(self):
        fake = FakeUrlopen({
            "https://example.test/robots.txt": fixture("robots_allow.txt"),
        })
        allowed, _ = politeness.check_robots(
            "https://example.test/some/page", urlopen_fn=fake)
        self.assertTrue(allowed)

    def test_unavailable_robots_txt_fails_open_with_a_reason(self):
        fake = FakeUrlopen({
            "https://example.test/robots.txt":
                urllib.error.URLError("connection refused"),
        })
        allowed, reason = politeness.check_robots(
            "https://example.test/some/page", urlopen_fn=fake)
        self.assertTrue(allowed)
        self.assertIn("unavailable", reason)

    def test_fetch_url_refuses_when_robots_disallows(self):
        fake = FakeUrlopen({
            "https://example.test/": fixture("ca_sb53.html"),
        })
        with self.assertRaises(politeness.RobotDenied):
            politeness.fetch_url(
                "https://example.test/some/page",
                urlopen_fn=fake,
                check_robots_fn=lambda url, user_agent=None: (False, "disallowed"),
                limiter=politeness.RateLimiter(min_interval=0))
        self.assertEqual(fake.call_count, 0, "no fetch may happen after denial")


class TestFetchUrl(unittest.TestCase):
    def _limiter(self):
        return politeness.RateLimiter(min_interval=0)

    def test_success_returns_bytes_and_metadata(self):
        body = fixture("ca_sb53.html")
        fake = FakeUrlopen({"https://example.test/": body})
        result = politeness.fetch_url(
            "https://example.test/page", urlopen_fn=fake,
            check_robots_fn=no_robots, limiter=self._limiter())
        self.assertEqual(result.raw, body)
        self.assertEqual(result.http_status, 200)
        self.assertEqual(result.classification, "OK")
        self.assertEqual(result.content_hash(), hashlib.sha256(body).hexdigest())
        self.assertEqual(fake.calls[0][1], 30.0, "timeout must be 30s")

    def test_user_agent_identifies_the_project(self):
        seen = {}

        def spy(request, timeout=None):
            seen["ua"] = request.get_header("User-agent")
            return FakeResponse(b"ok")

        politeness.fetch_url("https://example.test/page", urlopen_fn=spy,
                             check_robots_fn=no_robots, limiter=self._limiter())
        self.assertIn("SindriaNexus-Crosswalk-Monitor", seen["ua"])

    def test_429_retries_with_exponential_backoff_then_succeeds(self):
        attempts = {"n": 0}
        sleeps = []

        def flaky(request, timeout=None):
            attempts["n"] += 1
            if attempts["n"] < 3:
                raise urllib.error.HTTPError(
                    request.full_url, 429, "Too Many Requests", {}, io.BytesIO(b""))
            return FakeResponse(b"ok")

        result = politeness.fetch_url(
            "https://example.test/page", urlopen_fn=flaky,
            check_robots_fn=no_robots, limiter=self._limiter(),
            sleep=sleeps.append)
        self.assertEqual(result.http_status, 200)
        self.assertEqual(result.attempts, 3)
        self.assertEqual(sleeps, [2.0, 4.0])

    def test_500_retries_then_reports_blocked_or_dead(self):
        def always_500(request, timeout=None):
            raise urllib.error.HTTPError(
                request.full_url, 500, "Server Error", {}, io.BytesIO(b""))

        result = politeness.fetch_url(
            "https://example.test/page", urlopen_fn=always_500,
            check_robots_fn=no_robots, limiter=self._limiter(),
            sleep=lambda s: None)
        self.assertEqual(result.attempts, 3)
        self.assertEqual(result.http_status, 500)
        self.assertEqual(result.classification, "DEAD")

    def test_404_is_not_retried(self):
        calls = {"n": 0}

        def not_found(request, timeout=None):
            calls["n"] += 1
            raise urllib.error.HTTPError(
                request.full_url, 404, "Not Found", {}, io.BytesIO(b""))

        result = politeness.fetch_url(
            "https://example.test/page", urlopen_fn=not_found,
            check_robots_fn=no_robots, limiter=self._limiter(),
            sleep=lambda s: None)
        self.assertEqual(calls["n"], 1)
        self.assertEqual(result.classification, "DEAD")

    def test_403_is_not_retried(self):
        calls = {"n": 0}

        def forbidden(request, timeout=None):
            calls["n"] += 1
            raise urllib.error.HTTPError(
                request.full_url, 403, "Forbidden", {}, io.BytesIO(b""))

        result = politeness.fetch_url(
            "https://example.test/page", urlopen_fn=forbidden,
            check_robots_fn=no_robots, limiter=self._limiter(),
            sleep=lambda s: None)
        self.assertEqual(calls["n"], 1)
        self.assertEqual(result.classification, "BLOCKED")

    def test_timeout_is_recorded_not_raised(self):
        def slow(request, timeout=None):
            raise TimeoutError("timed out")

        result = politeness.fetch_url(
            "https://example.test/page", urlopen_fn=slow,
            check_robots_fn=no_robots, limiter=self._limiter())
        self.assertIsNone(result.http_status)
        self.assertEqual(result.classification, "BLOCKED")

    def test_size_cap_aborts_the_read(self):
        big = b"x" * 5000
        fake = FakeUrlopen({"https://example.test/": FakeResponse(big)})
        with self.assertRaises(politeness.SizeCapExceeded):
            politeness.fetch_url(
                "https://example.test/page", urlopen_fn=fake,
                check_robots_fn=no_robots, limiter=self._limiter(),
                max_bytes=1000)


# ---------------------------------------------------------------- monitor

class MonitorTestBase(unittest.TestCase):
    def setUp(self):
        self.tmp = tempfile.TemporaryDirectory()
        self.store = SnapshotStore(Path(self.tmp.name) / "snapshots")
        self.queue = ReviewQueue(Path(self.tmp.name) / "review_queue.json")
        self.entry = {
            "source_id": "eu-ai-act-consolidated",
            "url": "https://eur-lex.europa.eu/legal-content/EN/TXT/?uri=CELEX%3A02024R1689-20260727",
            "adapter": "EUAIActAdapter",
            "check_interval_days": 30,
            "classification": "final_regulation",
            "triage_item": ["EU-U-01"],
        }

    def tearDown(self):
        self.tmp.cleanup()

    def _fake_fetch(self, body, status=200):
        def fake_fetch(url):
            return politeness.FetchResult(
                raw=body, url=url, final_url=url, http_status=status,
                retrieved_at=datetime.now(timezone.utc).isoformat(),
                classification=politeness._classify(status))
        return fake_fetch


class TestHashChangeDetection(MonitorTestBase):
    def test_first_check_is_baseline_no_queue_record(self):
        import unittest.mock as mock
        body = fixture("eurlex_consolidated.html")
        with mock.patch("monitoring.politeness.fetch_url",
                        self._fake_fetch(body)):
            record = check_source(self.entry, self.store, self.queue)
        self.assertEqual(record["change"], "first")
        self.assertEqual(record["content_hash"],
                         hashlib.sha256(body).hexdigest())
        self.assertEqual(record["seq"], 1)
        self.assertEqual(self.queue.records(), [])

    def test_same_content_is_unchanged_no_queue_record(self):
        import unittest.mock as mock
        body = fixture("eurlex_consolidated.html")
        with mock.patch("monitoring.politeness.fetch_url",
                        self._fake_fetch(body)):
            check_source(self.entry, self.store, self.queue)
            record = check_source(self.entry, self.store, self.queue)
        self.assertEqual(record["change"], "unchanged")
        self.assertEqual(record["seq"], 2)
        self.assertEqual(self.queue.records(), [])

    def test_changed_content_creates_change_record_and_queue_entry(self):
        import unittest.mock as mock
        v1 = fixture("eurlex_consolidated.html")
        v2 = fixture("eurlex_consolidated_v2.html")
        with mock.patch("monitoring.politeness.fetch_url",
                        self._fake_fetch(v1)):
            check_source(self.entry, self.store, self.queue)
        with mock.patch("monitoring.politeness.fetch_url",
                        self._fake_fetch(v2)):
            record = check_source(self.entry, self.store, self.queue)
        self.assertEqual(record["change"], "changed")
        self.assertEqual(record["seq"], 2)
        self.assertEqual(record["previous_hash"],
                         hashlib.sha256(v1).hexdigest())
        self.assertEqual(record["content_hash"],
                         hashlib.sha256(v2).hexdigest())
        pending = self.queue.pending()
        self.assertEqual(len(pending), 1)
        self.assertEqual(pending[0]["source_id"], "eu-ai-act-consolidated")
        self.assertEqual(pending[0]["previous_hash"],
                         hashlib.sha256(v1).hexdigest())
        self.assertEqual(pending[0]["new_hash"],
                         hashlib.sha256(v2).hexdigest())
        self.assertEqual(pending[0]["status"], "pending")
        self.assertEqual(pending[0]["triage_item"], ["EU-U-01"])
        # The parsed record shows *what* changed, not just the hash.
        self.assertEqual(record["parsed"]["article_count"], 5)

    def test_failed_fetch_is_recorded_not_silent(self):
        import unittest.mock as mock
        with mock.patch("monitoring.politeness.fetch_url",
                        side_effect=politeness.RobotDenied("disallowed")):
            record = check_source(self.entry, self.store, self.queue)
        self.assertIsNone(record["change"])
        self.assertEqual(record["content_hash"], "")
        self.assertIn("robots.txt", record["detail"])
        self.assertEqual(self.queue.records(), [])


class TestSnapshotVersioning(MonitorTestBase):
    def test_seq_increments_and_latest_returns_newest(self):
        import unittest.mock as mock
        body = fixture("eurlex_consolidated.html")
        with mock.patch("monitoring.politeness.fetch_url",
                        self._fake_fetch(body)):
            for _ in range(3):
                check_source(self.entry, self.store, self.queue)
        files = sorted((Path(self.tmp.name) / "snapshots").glob("*.json"))
        self.assertEqual(len(files), 3)
        latest = self.store.latest("eu-ai-act-consolidated")
        self.assertEqual(latest["seq"], 3)
        self.assertEqual(latest["schema_version"], 1)
        self.assertEqual(self.store.next_seq("eu-ai-act-consolidated"), 4)
        self.assertIsNone(self.store.latest("no-such-source"))

    def test_is_due_respects_interval(self):
        import unittest.mock as mock
        body = fixture("eurlex_consolidated.html")
        with mock.patch("monitoring.politeness.fetch_url",
                        self._fake_fetch(body)):
            check_source(self.entry, self.store, self.queue)
        self.assertFalse(is_due(self.entry, self.store))
        # With an explicit "now" far in the future, the same source is due.
        future = datetime(2027, 6, 1, tzinfo=timezone.utc)
        self.assertTrue(is_due(self.entry, self.store, now=future))
        # A source never checked is always due.
        self.assertTrue(is_due({**self.entry, "source_id": "never-checked"},
                               self.store))


class TestReviewQueue(unittest.TestCase):
    def setUp(self):
        self.tmp = tempfile.TemporaryDirectory()
        self.queue = ReviewQueue(Path(self.tmp.name) / "review_queue.json")

    def tearDown(self):
        self.tmp.cleanup()

    def _record(self):
        return {
            "created_at": "2026-12-04T00:00:00+00:00",
            "source_id": "co-courtlistener-docket-xai-v-weiser",
            "url": "https://www.courtlistener.com/docket/73171074/x-ai-llc-v-weiser/",
            "classification": "court_decision",
            "triage_item": ["CO-U-02", "CO-U-05"],
            "previous_hash": "a" * 64,
            "new_hash": "b" * 64,
            "retrieved_at": "2026-12-04T00:00:00+00:00",
        }

    def test_append_assigns_sequential_ids_and_pending_status(self):
        first = self.queue.append(self._record())
        second = self.queue.append(self._record())
        self.assertEqual(first["id"], "RQ-0001")
        self.assertEqual(second["id"], "RQ-0002")
        self.assertEqual(first["status"], "pending")
        self.assertEqual(first["reviewer_note"], "")
        self.assertEqual(len(self.queue.pending()), 2)

    def test_status_transition_to_reviewed_with_note(self):
        rec = self.queue.append(self._record())
        updated = self.queue.set_status(
            rec["id"], "reviewed",
            note="PI motion filed; triage.md updated",
            reviewer="Johnathan Payne")
        self.assertEqual(updated["status"], "reviewed")
        self.assertEqual(updated["reviewer_note"],
                         "PI motion filed; triage.md updated")
        self.assertEqual(updated["reviewed_by"], "Johnathan Payne")
        self.assertIsNotNone(updated["reviewed_at"])
        self.assertEqual(self.queue.pending(), [])

    def test_status_transition_to_dismissed(self):
        rec = self.queue.append(self._record())
        self.queue.set_status(rec["id"], "dismissed",
                              note="boilerplate change only")
        self.assertEqual(self.queue.records()[0]["status"], "dismissed")

    def test_terminal_states_cannot_change(self):
        rec = self.queue.append(self._record())
        self.queue.set_status(rec["id"], "reviewed", note="done")
        with self.assertRaises(ValueError):
            self.queue.set_status(rec["id"], "dismissed", note="reopen")

    def test_invalid_status_and_unknown_id(self):
        rec = self.queue.append(self._record())
        with self.assertRaises(ValueError):
            self.queue.set_status(rec["id"], "approved")
        with self.assertRaises(KeyError):
            self.queue.set_status("RQ-9999", "reviewed")

    def test_queue_persists_across_instances(self):
        self.queue.append(self._record())
        reopened = ReviewQueue(Path(self.tmp.name) / "review_queue.json")
        self.assertEqual(len(reopened.records()), 1)
        self.assertEqual(reopened.records()[0]["id"], "RQ-0001")


class TestConfig(unittest.TestCase):
    def test_seeded_config_loads_and_has_34_sources(self):
        config = load_config()
        self.assertEqual(len(config["sources"]), 34)
        ids = [s["source_id"] for s in config["sources"]]
        self.assertEqual(len(set(ids)), 34, "source_ids must be unique")
        for entry in config["sources"]:
            self.assertIn(entry["classification"], CLASSIFICATIONS)
            self.assertTrue(entry["url"].startswith("https://"))

    def test_config_rejects_duplicates_and_unknown_adapters(self):
        with tempfile.TemporaryDirectory() as tmp:
            path = Path(tmp) / "config.json"
            base = load_config()
            bad = dict(base)
            bad["sources"] = [dict(base["sources"][0]),
                              dict(base["sources"][0])]
            path.write_text(json.dumps(bad), encoding="utf-8")
            with self.assertRaises(ValueError):
                load_config(path)
            bad2 = dict(base)
            bad2["sources"] = [dict(base["sources"][0],
                                    adapter="NoSuchAdapter")]
            path.write_text(json.dumps(bad2), encoding="utf-8")
            with self.assertRaises(ValueError):
                load_config(path)


class TestSecurityFixes(unittest.TestCase):
    """Pass 6 security review (Part 10) fixes: M-1/M-2/M-3, L-4, L-5.

    No live network anywhere: SSRF-guard tests use IP literals and
    ``localhost`` (resolves to 127.0.0.1 via the stubbed resolver in
    ``setUpModule``) or unresolvable ``.test`` names; fetch tests use
    the fake opener.
    """

    def _config_path(self, tmp, **overrides):
        entry = {
            "source_id": "eu-x",
            "url": "https://eur-lex.europa.eu/",
            "adapter": "EUAIActAdapter",
            "check_interval_days": 30,
            "classification": "final_regulation",
        }
        entry.update(overrides)
        path = Path(tmp) / "config.json"
        path.write_text(json.dumps({"version": 1, "sources": [entry]}),
                        encoding="utf-8")
        return path

    # -- M-3: source_id validation ---------------------------------
    def test_source_id_rejects_traversal_and_glob(self):
        from monitoring.monitor import validate_source_id
        for bad in ("../../evil-escape", "../x", "a/b", "a*b", "a?b",
                    "a[b", "", ".hidden", "-dash", "a" * 65):
            with self.assertRaises(ValueError, msg=bad):
                validate_source_id(bad)
        for good in ("eu-ai-act-consolidated", "a", "A1._-x"):
            validate_source_id(good)  # must not raise

    def test_load_config_rejects_traversal_source_id(self):
        with tempfile.TemporaryDirectory() as tmp:
            path = self._config_path(tmp, source_id="../../evil-escape")
            with self.assertRaises(ValueError):
                load_config(path)

    def test_snapshot_save_refuses_to_escape_its_directory(self):
        store = SnapshotStore(Path(tempfile.mkdtemp()) / "snapshots")
        with self.assertRaises(ValueError):
            store.save({"source_id": "../../evil-escape", "seq": 1})
        self.assertFalse(Path("/evil-escape-0001.json").exists())

    def test_snapshot_files_rejects_glob_injection(self):
        store = SnapshotStore(Path(tempfile.mkdtemp()) / "snapshots")
        store.save({"source_id": "aaa", "seq": 1})
        with self.assertRaises(ValueError):
            store._files("a*")
        with self.assertRaises(ValueError):
            store.latest("a*")
        self.assertEqual(len(store._files("aaa")), 1)

    # -- M-1: SSRF guard --------------------------------------------
    def test_validate_public_url_rejects_private_literals(self):
        for url in ("http://127.0.0.1:9/x", "http://10.0.0.5/admin",
                    "http://172.16.0.1/", "http://192.168.1.1/",
                    "http://169.254.169.254/latest/meta-data/",
                    "http://[::1]/", "http://0.0.0.0/",
                    "https://127.0.0.1/"):
            with self.assertRaises(politeness.UnsafeHostError, msg=url):
                politeness.validate_public_url(url)

    def test_validate_public_url_allows_public_literals(self):
        politeness.validate_public_url("https://8.8.8.8/")
        politeness.validate_public_url("https://1.1.1.1/x")

    def test_validate_public_url_rejects_localhost_hostname(self):
        # localhost resolves to 127.0.0.1 via the stubbed resolver
        # (see setUpModule) — no network.
        with self.assertRaises(politeness.UnsafeHostError):
            politeness.validate_public_url("http://localhost:9/x")

    def test_validate_public_url_unresolvable_is_allowed(self):
        # .test never resolves (the stubbed resolver raises
        # gaierror): the guard cannot prove anything, so the fetch
        # proceeds and fails as a DNS error (existing behaviour).
        politeness.validate_public_url("https://example.test/page")

    def test_load_config_rejects_private_literal_url(self):
        with tempfile.TemporaryDirectory() as tmp:
            path = self._config_path(
                tmp, url="http://169.254.169.254/latest/meta-data/")
            with self.assertRaises(ValueError):
                load_config(path)

    def test_fetch_url_refuses_private_host_before_any_request(self):
        spy = FakeUrlopen({"http://127.0.0.1/": b"secret"})
        fake_clock = FakeClock()
        with self.assertRaises(politeness.UnsafeHostError):
            politeness.fetch_url(
                "http://127.0.0.1/secret", urlopen_fn=spy,
                check_robots_fn=no_robots, limiter=politeness.RateLimiter(
                    min_interval=0, clock=fake_clock.clock,
                    sleep=fake_clock.sleep))
        self.assertEqual(spy.call_count, 0)

    # -- M-2: redirect guard ----------------------------------------
    def test_registrable_domain_ip_literals_are_exact_match_only(self):
        self.assertEqual(politeness.registrable_domain("127.0.0.1"),
                         "127.0.0.1")
        self.assertNotEqual(politeness.registrable_domain("127.0.0.1"),
                            politeness.registrable_domain("10.0.0.1"))
        self.assertEqual(politeness.registrable_domain("10.0.0.1"),
                         "10.0.0.1")

    def test_registrable_domain_multi_label_suffix(self):
        self.assertEqual(politeness.registrable_domain("a.example.co.uk"),
                         "example.co.uk")
        self.assertNotEqual(
            politeness.registrable_domain("a.example.co.uk"),
            politeness.registrable_domain("b.other.co.uk"))
        # Same registrable domain (different subdomains) is allowed.
        self.assertEqual(politeness.registrable_domain("a.example.co.uk"),
                         politeness.registrable_domain("b.example.co.uk"))
        self.assertEqual(politeness.registrable_domain("eur-lex.europa.eu"),
                         "europa.eu")

    def test_redirect_between_private_literals_is_refused(self):
        handler = politeness.SafeRedirectHandler()
        req = urllib.request.Request("http://127.0.0.1:8000/page")
        result = handler.redirect_request(
            req, None, 302, "Found", {},
            "http://10.0.0.1:8000/secret")
        self.assertIsNone(result)

    def test_redirect_within_same_private_literal_is_followed(self):
        handler = politeness.SafeRedirectHandler()
        req = urllib.request.Request("http://127.0.0.1:8000/page")
        result = handler.redirect_request(
            req, None, 302, "Found", {},
            "http://127.0.0.1:8000/other")
        self.assertIsNotNone(result)

    # -- L-4: robots fetch uses the safe opener + limiter ------------
    def test_check_robots_builds_safe_redirect_opener(self):
        import unittest.mock as mock
        from types import SimpleNamespace
        seen = {}

        def spy(*handlers):
            seen["handlers"] = handlers
            # build_opener returns an opener with an .open callable.
            return SimpleNamespace(open=FakeUrlopen(
                {"https://example.test/robots.txt":
                 b"User-agent: *\nDisallow:\n"}))

        with mock.patch("urllib.request.build_opener", spy):
            allowed, _ = politeness.check_robots("https://example.test/page")
        self.assertTrue(allowed)
        self.assertTrue(any(
            isinstance(h, politeness.SafeRedirectHandler)
            for h in seen["handlers"]))

    def test_fetch_url_rate_limits_before_the_robots_check(self):
        class RecordingLimiter:
            def __init__(self):
                self.waits = []

            def wait(self, host):
                self.waits.append(host)

        rec = RecordingLimiter()
        spy = FakeUrlopen({"https://example.test/page": b"ok"})
        politeness.fetch_url("https://example.test/page", urlopen_fn=spy,
                             check_robots_fn=no_robots, limiter=rec)
        # Once before the robots fetch, once before the real fetch.
        self.assertEqual(rec.waits, ["example.test", "example.test"])

    # -- L-5: local read cap -----------------------------------------
    def test_read_json_capped_refuses_oversize_file(self):
        from monitoring.monitor import _read_json_capped, MAX_LOCAL_JSON_BYTES
        with tempfile.TemporaryDirectory() as tmp:
            path = Path(tmp) / "big.json"
            path.write_bytes(b"x" * (MAX_LOCAL_JSON_BYTES + 1))
            with self.assertRaises(ValueError):
                _read_json_capped(path, "test")


# ---------------------------------------------------------------- Pass 7
# Pipeline: normalisation, version comparison, change classification,
# impact identification, pipeline run / history / status / report.
# All offline: fetches are monkeypatched politeness.fetch_url calls
# serving fixture bytes, exactly like the Pass 6 tests above; the
# module-level stubbed resolver (setUpModule) still applies.

from monitoring import classify_change, impact, normalize, pipeline  # noqa: E402


class TestNormalize(unittest.TestCase):
    def test_strips_script_style_tags_and_entities(self):
        raw = (b"<html><head><style>.x{color:red}</style>"
               b"<script>var a = 1;</script></head><body>"
               b"<p>Hello &amp;&nbsp; world</p></body></html>")
        self.assertEqual(normalize.normalize_content(raw),
                         "Hello & world")

    def test_collapses_whitespace_and_drops_empty_lines(self):
        raw = b"a   b\n\n\n   c\td  \n"
        self.assertEqual(normalize.normalize_content(raw), "a b\nc d")

    def test_line_kinds(self):
        self.assertEqual(normalize.classify_line(
            "Copyright 2026, All rights reserved"), "boilerplate")
        self.assertEqual(normalize.classify_line(
            "Last updated: 3 December 2026"), "datestamp")
        self.assertEqual(normalize.classify_line(
            "Providers shall retain records for five years."), "duty")
        self.assertEqual(normalize.classify_line(
            "The fine is up to EUR 35,000,000 or 7% of turnover."),
            "duty")
        self.assertEqual(normalize.classify_line(
            "Note that this guidance clarifies the scope."),
            "interpretation")
        self.assertEqual(normalize.classify_line(
            "Article 5 Prohibited artificial intelligence practices"),
            "provision")
        self.assertEqual(normalize.classify_line(
            "The regulation was adopted in 2024."), "other")
        # An effective date is part of a duty, not a datestamp.
        self.assertEqual(normalize.classify_line(
            "Effective date: 1 January 2027"), "duty")

    def test_extract_identifiers(self):
        text = ("Article 5 Prohibited practices\n"
                "Article 10 Data and data governance\n"
                "SB 53, Bus. & Prof. Code \u00a722757.12\n"
                "See GOVERN-1.1 and MAP-2.3.")
        ids = normalize.extract_identifiers(text)
        self.assertEqual(ids["articles"], ["5", "10"])
        self.assertEqual(ids["sections"], ["22757.12"])
        self.assertEqual(ids["nist_codes"], ["GOVERN-1.1", "MAP-2.3"])

    def test_fingerprint_is_deterministic(self):
        text = "Article 5\nProviders shall comply."
        first = normalize.fingerprint(text)
        second = normalize.fingerprint(text)
        self.assertEqual(first, second)
        self.assertEqual(first["sha256"],
                         hashlib.sha256(text.encode("utf-8")).hexdigest())
        self.assertEqual(first["line_count"], 2)
        self.assertFalse(first["truncated"])
        self.assertEqual(first["counts"], {"provision": 1, "duty": 1})

    def test_fingerprint_truncates_long_documents(self):
        text = "\n".join("line %d" % i for i in range(
            normalize.MAX_FINGERPRINT_LINES + 10))
        fp = normalize.fingerprint(text)
        self.assertTrue(fp["truncated"])
        self.assertEqual(len(fp["line_hashes"]),
                         normalize.MAX_FINGERPRINT_LINES)
        self.assertEqual(fp["line_count"],
                         normalize.MAX_FINGERPRINT_LINES + 10)


class TestDiffAndClassify(unittest.TestCase):
    def _diff(self, old_text, new_text):
        return classify_change.diff_fingerprints(
            normalize.fingerprint(old_text), new_text)

    def test_identical_normalised_text_is_formatting(self):
        diff = self._diff("Article 5\nProviders shall comply.",
                          "Article 5\nProviders shall comply.")
        self.assertTrue(diff["identical"])
        result = classify_change.classify_change(diff)
        self.assertEqual(result["classification"], "formatting")
        self.assertEqual(result["confidence"], "high")

    def test_editorial_only_boilerplate_moves(self):
        diff = self._diff("Home\nCopyright 2026\nArticle 5 text",
                          "Home\nCopyright 2027\nArticle 5 text")
        result = classify_change.classify_change(diff)
        self.assertEqual(result["classification"], "editorial")
        self.assertEqual(result["confidence"], "high")

    def test_administrative_only_datestamp_moves(self):
        diff = self._diff("Last updated: 1 January 2026\nArticle 5 text",
                          "Last updated: 3 December 2026\nArticle 5 text")
        result = classify_change.classify_change(diff)
        self.assertEqual(result["classification"], "administrative")

    def test_substantive_duty_language_added(self):
        diff = self._diff(
            "Article 5 text",
            "Article 5 text\nProviders shall retain records for five years.")
        result = classify_change.classify_change(diff)
        self.assertEqual(result["classification"], "substantive")
        self.assertEqual(result["confidence"], "high")
        self.assertTrue(any("duty" in reason.lower()
                            for reason in result["reasons"]))

    def test_new_requirement_on_added_article(self):
        v1 = fixture("eurlex_consolidated.html")
        v2 = fixture("eurlex_consolidated_v2.html")
        diff = classify_change.diff_fingerprints(
            normalize.fingerprint(normalize.normalize_content(v1)),
            normalize.normalize_content(v2))
        self.assertEqual(diff["new_identifiers"], {"articles": ["10"]})
        result = classify_change.classify_change(diff)
        self.assertEqual(result["classification"], "new_requirement")
        # The added article line is also provision language.
        self.assertIn("substantive", result["also"])

    def test_removed_requirement_on_dropped_article(self):
        diff = self._diff("Article 5 text\nArticle 10 Data governance",
                          "Article 5 text")
        self.assertEqual(diff["removed_identifiers"],
                         {"articles": ["10"]})
        result = classify_change.classify_change(diff)
        self.assertEqual(result["classification"], "removed_requirement")

    def test_interpretation_change(self):
        diff = self._diff(
            "Article 5 text",
            "Article 5 text\nNote that this guidance clarifies the scope.")
        result = classify_change.classify_change(diff)
        self.assertEqual(result["classification"], "interpretation_change")

    def test_uncertain_when_no_baseline(self):
        diff = classify_change.diff_fingerprints(None, "Article 5 text")
        self.assertTrue(diff["no_baseline"])
        result = classify_change.classify_change(diff)
        self.assertEqual(result["classification"], "uncertain")
        self.assertEqual(result["confidence"], "low")

    def test_uncertain_when_baseline_truncated(self):
        fp = normalize.fingerprint("Article 5 text")
        fp["truncated"] = True
        diff = classify_change.diff_fingerprints(
            fp, "Article 5 text\nProviders shall comply.")
        result = classify_change.classify_change(diff)
        self.assertEqual(result["classification"], "uncertain")

    def test_uncertain_for_unclassifiable_rewording(self):
        diff = self._diff("The regulation was adopted in 2024.",
                          "The regulation was adopted in 2025.")
        result = classify_change.classify_change(diff)
        self.assertEqual(result["classification"], "uncertain")
        self.assertIn("human must read", result["reasons"][-1])

    def test_editorial_plus_unclassifiable_prose_is_uncertain(self):
        # A footer change plus a reworded sentence is NOT editorial:
        # the rewording might matter and the rules cannot judge it.
        diff = self._diff(
            "Copyright 2026\nThe regulation was adopted in 2024.",
            "Copyright 2027\nThe regulation was adopted in 2025.")
        result = classify_change.classify_change(diff)
        self.assertEqual(result["classification"], "uncertain")
        self.assertIn("editorial", result["also"])

    def test_substantive_is_not_downgraded_by_boilerplate(self):
        diff = self._diff(
            "Copyright 2026\nArticle 5 text",
            "Copyright 2027\nArticle 5 text\n"
            "Providers shall retain records for five years.")
        result = classify_change.classify_change(diff)
        self.assertEqual(result["classification"], "substantive")
        self.assertIn("editorial", result["also"])

    def test_classifier_vocabulary_is_the_eight_classes(self):
        self.assertEqual(set(classify_change.CLASSES), {
            "formatting", "editorial", "administrative", "substantive",
            "new_requirement", "removed_requirement",
            "interpretation_change", "uncertain",
        })


class TestImpact(unittest.TestCase):
    def test_eu_article_matches_requirement_row(self):
        rows = impact.identify_impact("EU", {"articles": ["10"]}, {})
        self.assertEqual([r["req_id"] for r in rows], ["EU-AIA-ART10"])
        self.assertEqual(rows[0]["direction"], "added")
        self.assertEqual(rows[0]["basis"], "identifier match: 10")

    def test_eu_article_5_does_not_match_article_50(self):
        rows = impact.identify_impact("EU", {"articles": ["5"]}, {})
        ids = [r["req_id"] for r in rows]
        self.assertIn("EU-AIA-ART5", ids)
        self.assertNotIn("EU-AIA-ART50", ids)

    def test_eu_removed_article_direction(self):
        rows = impact.identify_impact("EU", {}, {"articles": ["5"]})
        self.assertEqual(rows[0]["direction"], "removed")

    def test_ca_section_matches_requirement_row(self):
        rows = impact.identify_impact("CA", {"sections": ["22757.12"]}, {})
        # The (d) and (e)-(f) subsection rows cite the parent section
        # in their Citations, so a change to §22757.12 plausibly
        # affects them too; they are named as leads, not findings.
        self.assertEqual([r["req_id"] for r in rows],
                         ["CA-SB53-22757-12", "CA-SB53-22757-12D",
                          "CA-SB53-22757-12EF"])

    def test_nist_code_matches_requirement_row(self):
        rows = impact.identify_impact(
            "NIST", {"nist_codes": ["GOVERN-1.1"]}, {})
        self.assertEqual([r["req_id"] for r in rows],
                         ["NIST-GOVERN-1-1"])

    def test_same_row_added_and_removed_is_changed_once(self):
        rows = impact.identify_impact(
            "CA", {"sections": ["22757.12"]},
            {"sections": ["22757.12"]})
        # §22757.12 plus its two subsection rows, each listed once.
        self.assertEqual(len(rows), 3)
        self.assertTrue(all(r["direction"] == "changed" for r in rows))
        self.assertEqual([r["req_id"] for r in rows],
                         ["CA-SB53-22757-12", "CA-SB53-22757-12D",
                          "CA-SB53-22757-12EF"])

    def test_no_framework_or_unknown_identifier_returns_empty(self):
        self.assertEqual(impact.identify_impact(None, {"articles": ["5"]}, []),
                         [])
        self.assertEqual(impact.identify_impact("EU", {"articles": ["999"]}, {}),
                         [])
        self.assertEqual(impact.identify_impact("CO", {"sections": ["6-1-112"]}, {}),
                         [])

    def test_adapter_framework_map(self):
        self.assertEqual(impact.ADAPTER_FRAMEWORK["EUAIActAdapter"], "EU")
        self.assertEqual(impact.ADAPTER_FRAMEWORK["NISTAdapter"], "NIST")
        self.assertEqual(impact.ADAPTER_FRAMEWORK["CaliforniaAdapter"], "CA")
        self.assertEqual(impact.ADAPTER_FRAMEWORK["ColoradoAdapter"], "CO")
        self.assertIsNone(impact.ADAPTER_FRAMEWORK["ISOPublicAdapter"])


class TestPipelineRun(MonitorTestBase):
    def _config(self):
        return {"sources": [self.entry]}

    def test_pipeline_classifies_new_requirement_and_records_impact(self):
        import unittest.mock as mock
        v1 = fixture("eurlex_consolidated.html")
        v2 = fixture("eurlex_consolidated_v2.html")
        future = datetime(2027, 6, 1, tzinfo=timezone.utc)
        with mock.patch("monitoring.politeness.fetch_url",
                        self._fake_fetch(v1)):
            first = pipeline.run_pipeline(self._config(), self.store,
                                          self.queue)
        self.assertEqual(first["outcomes"][0]["change"], "first")
        self.assertEqual(first["sources_changed"], 0)
        with mock.patch("monitoring.politeness.fetch_url",
                        self._fake_fetch(v2)):
            second = pipeline.run_pipeline(self._config(), self.store,
                                           self.queue, now=future)
        outcome = second["outcomes"][0]
        self.assertEqual(outcome["change"], "changed")
        self.assertEqual(outcome["change_classification"]["classification"],
                         "new_requirement")
        self.assertEqual(
            [i["req_id"] for i in outcome["impact"]], ["EU-AIA-ART10"])
        pending = self.queue.pending()
        self.assertEqual(len(pending), 1)
        self.assertEqual(pending[0]["change_classification"]["classification"],
                         "new_requirement")
        self.assertEqual(pending[0]["impact"][0]["req_id"], "EU-AIA-ART10")

    def test_pipeline_formatting_change_is_classified_not_substantive(self):
        import unittest.mock as mock
        v1 = fixture("eurlex_consolidated.html")
        # Same text, reflowed markup only: the raw hash moves, the
        # normalised text does not.
        v1_reflowed = v1.replace(b"<p>", b'<p class="reflowed">')
        self.assertNotEqual(v1, v1_reflowed)
        future = datetime(2027, 6, 1, tzinfo=timezone.utc)
        with mock.patch("monitoring.politeness.fetch_url",
                        self._fake_fetch(v1)):
            pipeline.run_pipeline(self._config(), self.store, self.queue)
        with mock.patch("monitoring.politeness.fetch_url",
                        self._fake_fetch(v1_reflowed)):
            run = pipeline.run_pipeline(self._config(), self.store,
                                        self.queue, now=future)
        outcome = run["outcomes"][0]
        self.assertEqual(outcome["change"], "changed")
        self.assertEqual(outcome["change_classification"]["classification"],
                         "formatting")
        # The hash still triggered a queue record — the classification
        # is the triage, not a suppression.
        self.assertEqual(len(self.queue.pending()), 1)

    def test_pipeline_skips_sources_that_are_not_due(self):
        import unittest.mock as mock
        v1 = fixture("eurlex_consolidated.html")
        with mock.patch("monitoring.politeness.fetch_url",
                        self._fake_fetch(v1)):
            pipeline.run_pipeline(self._config(), self.store, self.queue)
            second = pipeline.run_pipeline(self._config(), self.store,
                                           self.queue)
        self.assertFalse(second["outcomes"][0]["checked"])
        self.assertEqual(second["outcomes"][0]["reason"], "not due")
        self.assertEqual(second["sources_checked"], 0)

    def test_source_history_orders_snapshots_and_classifications(self):
        import unittest.mock as mock
        v1 = fixture("eurlex_consolidated.html")
        v2 = fixture("eurlex_consolidated_v2.html")
        future = datetime(2027, 6, 1, tzinfo=timezone.utc)
        with mock.patch("monitoring.politeness.fetch_url",
                        self._fake_fetch(v1)):
            check_source(self.entry, self.store, self.queue)
        with mock.patch("monitoring.politeness.fetch_url",
                        self._fake_fetch(v2)):
            # Force due by moving "now" forward.
            from monitoring.monitor import is_due
            self.assertTrue(is_due(self.entry, self.store, now=future))
            check_source(self.entry, self.store, self.queue)
        history = pipeline.source_history(
            self.store, "eu-ai-act-consolidated")
        self.assertEqual([h["seq"] for h in history], [1, 2])
        self.assertEqual(history[0]["change"], "first")
        self.assertIsNone(history[0]["classification"])
        self.assertEqual(history[1]["change"], "changed")
        self.assertEqual(history[1]["classification"], "new_requirement")
        self.assertEqual(history[1]["impact"][0]["req_id"], "EU-AIA-ART10")

    def test_discovery_reports_due_state_and_next_due(self):
        import unittest.mock as mock
        v1 = fixture("eurlex_consolidated.html")
        discovered = pipeline.discover_sources(
            self._config(), self.store,
            now=datetime(2026, 12, 4, tzinfo=timezone.utc))
        self.assertEqual(discovered[0]["snapshots"], 0)
        self.assertIsNone(discovered[0]["last_checked"])
        self.assertTrue(discovered[0]["due"])
        with mock.patch("monitoring.politeness.fetch_url",
                        self._fake_fetch(v1)):
            check_source(self.entry, self.store, self.queue)
        discovered = pipeline.discover_sources(
            self._config(), self.store,
            now=datetime(2026, 12, 4, tzinfo=timezone.utc))
        self.assertEqual(discovered[0]["snapshots"], 1)
        self.assertFalse(discovered[0]["due"])
        # next_due is derived from the real clock: check_source stamps
        # retrieved_at from datetime.now(timezone.utc), so the expected
        # date is the actual last-checked date + the configured
        # interval — not a hardcoded calendar date. (The hardcoded
        # "2027-01-03" passed only when the test ran on 4 Dec 2026;
        # fixed as a Pass 7 test repair, test-file only.)
        latest = self.store.latest("eu-ai-act-consolidated")
        last_checked = datetime.fromisoformat(
            latest["retrieved_at"]).date()
        expected_next_due = (last_checked + timedelta(
            days=self.entry["check_interval_days"])).isoformat()
        self.assertEqual(discovered[0]["next_due"], expected_next_due)


class TestPipelineStatusAndReport(unittest.TestCase):
    def setUp(self):
        self.tmp = tempfile.TemporaryDirectory()
        self.dir = Path(self.tmp.name)
        self.config_path = self.dir / "config.json"
        self.config_path.write_text(json.dumps({
            "version": 1,
            "sources": [{
                "source_id": "eu-x",
                "url": "https://eur-lex.europa.eu/",
                "adapter": "EUAIActAdapter",
                "check_interval_days": 30,
                "classification": "final_regulation",
                "triage_item": ["EU-U-01"],
            }],
            "not_seeded": [{"triage_item": "EU-U-05",
                            "reason": "no cited URL"}],
        }), encoding="utf-8")

    def tearDown(self):
        self.tmp.cleanup()

    def test_status_reads_live_state_without_fetching(self):
        status = pipeline.pipeline_status(
            config_path=self.config_path,
            snapshots_dir=self.dir / "snapshots",
            queue_path=self.dir / "review_queue.json",
            now=datetime(2026, 12, 4, tzinfo=timezone.utc))
        self.assertEqual(status["sources_tracked"], 1)
        self.assertEqual(status["snapshots_total"], 0)
        self.assertEqual(status["review_queue"]["pending"], 0)
        self.assertEqual(status["due_now"], ["eu-x"])
        self.assertEqual(status["due_count"], 1)
        self.assertEqual(status["sources"][0]["next_due"], "2026-12-04")
        self.assertEqual(len(status["not_seeded"]), 1)

    def test_report_is_reproducible_and_carries_provenance(self):
        import unittest.mock as mock
        store = SnapshotStore(self.dir / "snapshots")
        queue = ReviewQueue(self.dir / "review_queue.json")
        config = load_config(self.config_path)
        entry = config["sources"][0]
        body = fixture("eurlex_consolidated.html")

        def fake_fetch(url):
            return politeness.FetchResult(
                raw=body, url=url, final_url=url, http_status=200,
                retrieved_at=datetime.now(timezone.utc).isoformat(),
                classification="OK")

        with mock.patch("monitoring.politeness.fetch_url", fake_fetch):
            run = pipeline.run_pipeline(config, store, queue)
        report = pipeline.build_report(run, config, store, queue,
                                       config_path=self.config_path)
        self.assertEqual(len(report["run_id"]), 16)
        self.assertEqual(
            report["provenance"]["config_sha256"],
            hashlib.sha256(self.config_path.read_bytes()).hexdigest())
        self.assertEqual(report["provenance"]["snapshot_schema_version"], 1)
        self.assertEqual(report["summary"]["sources_checked"], 1)
        self.assertEqual(report["summary"]["sources_changed"], 0)
        self.assertEqual(report["classifications"], {})
        # Same inputs, same run_id: the report is reproducible.
        again = pipeline.build_report(run, config, store, queue,
                                      config_path=self.config_path)
        self.assertEqual(again["run_id"], report["run_id"])
        self.assertEqual(again["provenance"], report["provenance"])
        # And it round-trips through the writer as sorted JSON.
        path = pipeline.write_report(report, self.dir / "report.json")
        reloaded = json.loads(path.read_text(encoding="utf-8"))
        self.assertEqual(reloaded["run_id"], report["run_id"])

    def test_cli_pipeline_writes_report(self):
        import unittest.mock as mock
        from monitoring import monitor as monitor_module
        store = SnapshotStore(self.dir / "snapshots")
        queue = ReviewQueue(self.dir / "review_queue.json")
        body = fixture("eurlex_consolidated.html")

        def fake_fetch(url):
            return politeness.FetchResult(
                raw=body, url=url, final_url=url, http_status=200,
                retrieved_at=datetime.now(timezone.utc).isoformat(),
                classification="OK")

        report_path = self.dir / "cli-report.json"
        with mock.patch("monitoring.politeness.fetch_url", fake_fetch), \
                mock.patch.object(monitor_module, "SnapshotStore",
                                  lambda *a, **k: store), \
                mock.patch.object(monitor_module, "ReviewQueue",
                                  lambda *a, **k: queue):
            code = monitor_module.main([
                "--config", str(self.config_path),
                "--pipeline", "--report", str(report_path)])
        self.assertEqual(code, 0)
        report = json.loads(report_path.read_text(encoding="utf-8"))
        self.assertEqual(report["summary"]["sources_checked"], 1)
        self.assertEqual(report["outcomes"][0]["change"], "first")


if __name__ == "__main__":
    unittest.main()
