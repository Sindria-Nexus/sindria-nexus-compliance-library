"""Pass 7 security regression tests.

Two kinds of test live here; do not blur them.

1. PASSING tests lock controls that hold today: the three Pass 6 live
   demonstrations re-run as unit tests (M-1 SSRF guard, M-2 redirect
   guard, M-3 snapshot traversal), the L-2/L-3/L-5/L-10 fixes, the
   stdlib-only / no-secrets / no-unsafe-deserialization scans, the
   app.html output-escaping inventory, and the CI workflow checks.

2. Regression tests for the nine defects found in the Pass 7 review
   (D1–D9, ``pass7-security-report.md`` §4). Each one demonstrated
   its defect while marked ``@unittest.expectedFailure``; the fixes
   landed in the Pass 7 integration (4 Dec 2026), the decorators
   were removed in the same change, and the tests now pass as
   ordinary regression tests. If a fix ever regresses, the test
   fails outright — by design.

No test here touches the network: every server is a loopback
``http.server`` on an ephemeral port, every hostname that needs
resolution is a numeric literal (resolved locally, no DNS query), and
every oversized fixture is built in a ``tempfile.TemporaryDirectory``.

Run from the package root: ``python3 -m unittest discover -s tests``.
"""

import ast
import csv
import io
import json
import re
import socket
import sys
import tempfile
import threading
import unittest
import urllib.error
import urllib.request
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer
from pathlib import Path
from unittest import mock

PKG_ROOT = Path(__file__).resolve().parent.parent
if str(PKG_ROOT) not in sys.path:
    sys.path.insert(0, str(PKG_ROOT))
SCRIPTS_DIR = PKG_ROOT / "scripts"
if str(SCRIPTS_DIR) not in sys.path:
    sys.path.insert(0, str(SCRIPTS_DIR))

import check_links  # noqa: E402
from algorithms import common, contradiction  # noqa: E402
from algorithms import source_integrity  # noqa: E402
from graph.export import load_graphml, load_json  # noqa: E402
from graph.build import _read_csv as build_read_csv  # noqa: E402
from interface import server as interface_server  # noqa: E402
from monitoring import monitor, politeness  # noqa: E402
from monitoring.politeness import (  # noqa: E402
    SafeRedirectHandler, UnsafeHostError, fetch_url, registrable_domain,
    validate_public_url)
from monitoring.normalize import fingerprint, normalize_content  # noqa: E402

CODE_DIRS = ("graph", "algorithms", "monitoring", "interface",
             "benchmarks", "scripts", "pqc", "research")
# P72-10 (Phase 9): the Pass 7 scan covered only the six original
# code directories, so the whole Pass 7.1 ``pqc/`` tree (15 .py
# files, including the customer-inventory loaders) and
# ``research/`` were never scanned for stdlib-only imports,
# dangerous calls, or unsafe deserialization — and the CI
# security.yml greps list the same six directories. Both now
# cover ``pqc/`` and ``research/``.


# ------------------------------------------------------------------ helpers
class _CountingHandler(BaseHTTPRequestHandler):
    """Counts requests; optionally serves a body or a redirect."""
    hits = 0
    body = b"TOP-SECRET-INTERNAL"
    redirect_to = None

    def _count(self):
        type(self).hits += 1

    def do_GET(self):
        self._count()
        if type(self).redirect_to:
            self.send_response(302)
            self.send_header("Location", type(self).redirect_to)
            self.send_header("Content-Length", "0")
            self.end_headers()
            return
        self.send_response(200)
        self.send_header("Content-Type", "text/plain")
        self.send_header("Content-Length", str(len(type(self).body)))
        self.end_headers()
        self.wfile.write(type(self).body)

    def do_HEAD(self):
        self._count()
        if type(self).redirect_to:
            self.send_response(302)
            self.send_header("Location", type(self).redirect_to)
            self.send_header("Content-Length", "0")
            self.end_headers()
            return
        self.send_response(200)
        self.send_header("Content-Length", "0")
        self.end_headers()

    def log_message(self, *args):
        pass


def _serve(handler_cls):
    srv = ThreadingHTTPServer(("127.0.0.1", 0), handler_cls)
    srv.daemon_threads = True
    threading.Thread(target=srv.serve_forever, daemon=True).start()
    return srv


class _FakeResponse:
    """Minimal urlopen response: chunked read + geturl + headers."""

    def __init__(self, final_url, body=b"x", status=200):
        self._body = body
        self._read = False
        self.status = status
        self.headers = {"Content-Type": "text/plain"}
        self._final_url = final_url

    def read(self, n=-1):
        if self._read:
            return b""
        self._read = True
        return self._body

    def geturl(self):
        return self._final_url

    def __enter__(self):
        return self

    def __exit__(self, *exc):
        return False


# ------------------------------------------------------- Pass 6 re-runs: M-1
class TestSSRFGuard(unittest.TestCase):
    """M-1 (Pass 6): the SSRF guard refuses non-public fetch targets."""

    def test_m1_loopback_fetch_refused_before_request(self):
        handler = type("H", (_CountingHandler,), {})
        handler.hits = 0
        handler.redirect_to = None
        srv = _serve(handler)
        port = srv.server_address[1]
        try:
            with self.assertRaises(UnsafeHostError):
                fetch_url(f"http://127.0.0.1:{port}/secret",
                          check_robots_fn=lambda *a, **k: (True, "stubbed"))
            self.assertEqual(handler.hits, 0,
                             "no request may reach a refused host")
        finally:
            srv.shutdown()
            srv.server_close()

    def test_m1_denied_ranges(self):
        for url in (
                "http://127.0.0.1/", "http://127.0.0.2/",
                "http://10.0.0.1/", "http://172.16.0.1/",
                "http://192.168.1.1/", "http://169.254.169.254/",
                "http://100.64.0.1/", "http://0.0.0.0/",
                "http://[::1]/", "http://[fc00::1]/",
                "http://[fe80::1]/", "http://224.0.0.1/"):
            with self.subTest(url=url):
                with self.assertRaises(UnsafeHostError, msg=url):
                    validate_public_url(url)

    def test_m1_obfuscated_ip_literals_refused(self):
        # Numeric / hex / short forms resolve to 127.0.0.1 via the local
        # resolver (no network): the guard must catch them through DNS,
        # not just through the literal parse.
        for host in ("2130706433", "0x7f000001", "127.1", "0177.0.0.1"):
            with self.subTest(host=host):
                with self.assertRaises(UnsafeHostError):
                    validate_public_url(f"http://{host}:18799/secret")

    def test_m1_public_targets_still_allowed(self):
        # Literals need no DNS: a public literal and the deliberately
        # allowed benchmarking range must NOT raise (SECURITY.md §3).
        validate_public_url("http://8.8.8.8/")
        validate_public_url("http://198.18.0.1/")
        validate_public_url("http://93.184.216.34/")
        # Hostname, literal-only check (no DNS in this test).
        validate_public_url("https://eur-lex.europa.eu/x", resolve=False)

    def test_m1_config_rejects_private_literal(self):
        with tempfile.TemporaryDirectory() as tmp:
            cfg = {"version": 1, "sources": [{
                "source_id": "bad-host", "url": "http://10.0.0.1/x",
                "adapter": "NISTAdapter", "check_interval_days": 30,
                "classification": "official_guidance"}]}
            path = Path(tmp) / "config.json"
            path.write_text(json.dumps(cfg), encoding="utf-8")
            with self.assertRaises(ValueError):
                monitor.load_config(path)

    def test_fetch_url_revalidates_final_url(self):
        # A fake opener "redirects" to a loopback final URL: fetch_url
        # must refuse and discard the content even though the initial
        # URL was public.
        def fake_opener(request, timeout=None):
            return _FakeResponse("http://127.0.0.1:9/secret",
                                 body=b"should-be-discarded")
        with self.assertRaises(UnsafeHostError):
            fetch_url("http://93.184.216.34/x",
                      urlopen_fn=fake_opener,
                      check_robots_fn=lambda *a, **k: (True, "stubbed"))


# ------------------------------------------------------- Pass 6 re-runs: M-2
class TestRedirectGuard(unittest.TestCase):
    """M-2 (Pass 6): cross-registrable-domain redirects are refused."""

    def test_m2_redirect_between_private_literals_refused(self):
        handler = SafeRedirectHandler()
        req = urllib.request.Request("http://127.0.0.1:18798/a")
        self.assertIsNone(handler.redirect_request(
            req, None, 302, "Found", {}, "http://10.0.0.1/x"))

    def test_m2_redirect_across_registrable_domains_refused(self):
        handler = SafeRedirectHandler()
        req = urllib.request.Request("http://a.example.co.uk/x")
        self.assertIsNone(handler.redirect_request(
            req, None, 302, "Found", {}, "http://b.other.co.uk/y"))

    def test_m2_redirect_within_registrable_domain_allowed(self):
        handler = SafeRedirectHandler()
        req = urllib.request.Request("http://a.example.co.uk/x")
        self.assertIsNotNone(handler.redirect_request(
            req, None, 302, "Found", {}, "http://b.example.co.uk/y"))

    def test_m2_registrable_domain_ip_literals_exact_match(self):
        self.assertNotEqual(registrable_domain("127.0.0.1"),
                            registrable_domain("10.0.0.1"))
        self.assertEqual(registrable_domain("127.0.0.1"), "127.0.0.1")
        self.assertEqual(registrable_domain("a.example.co.uk"),
                         "example.co.uk")
        self.assertEqual(registrable_domain("b.example.co.uk"),
                         "example.co.uk")
        self.assertEqual(registrable_domain("a.example.github.io"),
                         "example.github.io")
        self.assertEqual(registrable_domain("eur-lex.europa.eu"),
                         "europa.eu")


# ------------------------------------------------------- Pass 6 re-runs: M-3
class TestSnapshotTraversal(unittest.TestCase):
    """M-3 (Pass 6): snapshot paths cannot escape the snapshots dir."""

    def test_m3_traversal_source_id_refused(self):
        with tempfile.TemporaryDirectory() as tmp:
            store = monitor.SnapshotStore(Path(tmp) / "snapshots")
            with self.assertRaises(ValueError):
                store.save({"source_id": "../../evil-escape", "seq": 1})
            self.assertFalse((Path(tmp) / "evil-escape-0001.json").exists())
            self.assertFalse(Path("/evil-escape-0001.json").exists())

    def test_m3_glob_injection_source_id_refused(self):
        for bad in ("a*b", "a?b", "a[b", "..", ".", "", "a/b", "a\\b",
                    "a" * 65):
            with self.subTest(source_id=bad):
                with self.assertRaises(ValueError):
                    monitor.validate_source_id(bad)

    def test_m3_config_rejects_traversal_source_id(self):
        with tempfile.TemporaryDirectory() as tmp:
            cfg = {"version": 1, "sources": [{
                "source_id": "../../evil-escape",
                "url": "https://example.com/x",
                "adapter": "NISTAdapter", "check_interval_days": 30,
                "classification": "official_guidance"}]}
            path = Path(tmp) / "config.json"
            path.write_text(json.dumps(cfg), encoding="utf-8")
            with self.assertRaises(ValueError):
                monitor.load_config(path)


# ------------------------------------------------------- Pass 6 re-runs: L-*
class TestLocalCapsAndInterface(unittest.TestCase):
    """L-5 size caps, L-2 headers, L-3 localhost-only bind, L-10 flags."""

    def test_l5_graph_json_cap(self):
        with tempfile.TemporaryDirectory() as tmp:
            big = Path(tmp) / "big.json"
            big.write_text('{"nodes": [], "edges": [], "pad": "%s"}'
                           % ("x" * (51 * 1024 * 1024)), encoding="utf-8")
            with self.assertRaises(ValueError):
                load_json(big)
            small = Path(tmp) / "small.json"
            small.write_text('{"nodes": [], "edges": []}', encoding="utf-8")
            self.assertEqual(load_json(small), {"nodes": [], "edges": [],
                                                "meta": {}})

    def test_l5_build_csv_cap(self):
        with tempfile.TemporaryDirectory() as tmp:
            big = Path(tmp) / "big.csv"
            with open(big, "w", encoding="utf-8") as fh:
                fh.write("Req_ID,Control_ID\n")
                for i in range(700000):
                    fh.write(f"CA-X-{i},9.1\n")
            self.assertGreater(big.stat().st_size, 10 * 1024 * 1024)
            from graph.build import BuildError
            with self.assertRaises(BuildError):
                build_read_csv(Path(tmp), "big.csv")

    def test_l5_monitor_json_cap(self):
        with tempfile.TemporaryDirectory() as tmp:
            big = Path(tmp) / "config.json"
            big.write_text('{"version": 1, "pad": "%s"}'
                           % ("x" * (6 * 1024 * 1024)), encoding="utf-8")
            with self.assertRaises(ValueError):
                monitor._read_json_capped(big, "config")

    def test_l2_security_headers_live(self):
        srv = interface_server.make_server(0, "127.0.0.1")
        threading.Thread(target=srv.serve_forever, daemon=True).start()
        try:
            port = srv.server_address[1]
            req = urllib.request.Request(
                f"http://127.0.0.1:{port}/api/frameworks", method="GET")
            with urllib.request.urlopen(req, timeout=10) as resp:
                self.assertEqual(resp.headers.get("Content-Security-Policy"),
                                 "default-src 'self'")
                self.assertEqual(resp.headers.get("X-Content-Type-Options"),
                                 "nosniff")
                self.assertEqual(resp.status, 200)
        finally:
            srv.shutdown()
            srv.server_close()

    def test_l3_localhost_only_bind(self):
        with self.assertRaises(ValueError):
            interface_server.make_server(0, "0.0.0.0")
        srv = interface_server.make_server(0, "127.0.0.1")
        srv.server_close()

    def test_interface_route_validation(self):
        with self.assertRaises(interface_server.ApiError) as ctx:
            interface_server._match_route(
                "GET", "/api/requirement/../../etc/passwd")
        self.assertEqual(ctx.exception.status, 404)
        with self.assertRaises(interface_server.ApiError) as ctx:
            interface_server._validate_id("../../evil")
        self.assertEqual(ctx.exception.status, 400)
        with self.assertRaises(interface_server.ApiError) as ctx:
            interface_server._parse_query("q=" + "x" * 3000)
        self.assertEqual(ctx.exception.status, 400)

    def test_l10_check_links_flag_validation(self):
        with self.assertRaises(SystemExit) as ctx:
            check_links.main(["--workers", "0"])
        self.assertEqual(ctx.exception.code, 2)
        with self.assertRaises(SystemExit) as ctx:
            check_links.main(["--workers", "65"])
        self.assertEqual(ctx.exception.code, 2)
        with self.assertRaises(SystemExit) as ctx:
            check_links.main(["--timeout", "-1"])
        self.assertEqual(ctx.exception.code, 2)

    def test_check_links_private_literal_refused_no_request(self):
        handler = type("H", (_CountingHandler,), {})
        handler.hits = 0
        handler.redirect_to = None
        srv = _serve(handler)
        port = srv.server_address[1]
        try:
            url, status, cls, detail = check_links.check_one(
                f"http://127.0.0.1:{port}/", timeout=5)
            self.assertIsNone(status)
            self.assertEqual(cls, "BLOCKED")
            self.assertIn("refused", detail)
            self.assertEqual(handler.hits, 0)
        finally:
            srv.shutdown()
            srv.server_close()


# ------------------------------------------------------- tree-wide scans
def _iter_py_files():
    for dirname in CODE_DIRS:
        for path in sorted((PKG_ROOT / dirname).rglob("*.py")):
            if "__pycache__" in path.parts:
                continue
            yield path


class TestTreeHygiene(unittest.TestCase):
    """Stdlib-only, no dangerous calls, no unsafe deserialization,
    no secrets — the CI security.yml greps as unit tests."""

    def test_stdlib_only_imports(self):
        allowed_extra = {"graph", "algorithms", "monitoring", "interface",
                         "benchmarks", "scripts", "check_links",
                         "regulatory_intelligence", "adapters",
                         "alg3_evidence", "pqc"}
        bad = []
        for path in _iter_py_files():
            tree = ast.parse(path.read_text(encoding="utf-8"))
            for node in ast.walk(tree):
                if isinstance(node, ast.Import):
                    for alias in node.names:
                        top = alias.name.split(".")[0]
                        if top not in sys.stdlib_module_names \
                                and top not in allowed_extra:
                            bad.append(f"{path}: import {alias.name}")
                elif isinstance(node, ast.ImportFrom):
                    if node.level:
                        continue  # relative import: intra-package
                    if node.module:
                        top = node.module.split(".")[0]
                        if top not in sys.stdlib_module_names \
                                and top not in allowed_extra:
                            bad.append(f"{path}: from {node.module} import")
        self.assertEqual(bad, [])

    def test_no_dangerous_calls(self):
        # eval/exec calls, os.system, subprocess imports, shell=True.
        # The only sanctioned dynamic import is __import__("sys") with a
        # string literal (SECURITY.md §3); anything else is a failure.
        # One sanctioned subprocess import (Pass 7.2 Phase 4): the
        # combined suite runner scripts/run_full_suite.py MUST spawn the
        # four suites as isolated subprocesses — that isolation is the
        # Phase 4 design (shared interpreter state between the suites is
        # unsafe: tests/test_monitoring.py replaces socket.getaddrinfo
        # process-wide). The coverage runner scripts/run_coverage.py
        # spawns the same four stages under `trace` for the same reason.
        # Their argv is hardcoded, shell is never used, and they take no
        # user-controlled command input, so the ban's threat model
        # (arbitrary command execution) does not apply. The exception
        # covers these files only, for `import subprocess` only.
        sanctioned_subprocess = {
            PKG_ROOT / "scripts" / "run_full_suite.py",
            PKG_ROOT / "scripts" / "run_coverage.py",
        }
        bad = []
        for path in _iter_py_files():
            text = path.read_text(encoding="utf-8")
            tree = ast.parse(text)
            for node in ast.walk(tree):
                if isinstance(node, ast.Call):
                    func = node.func
                    if isinstance(func, ast.Name) and func.id in ("eval", "exec"):
                        bad.append(f"{path}:{node.lineno}: {func.id}() call")
                    if isinstance(func, ast.Attribute) \
                            and func.attr == "system" \
                            and isinstance(func.value, ast.Name) \
                            and func.value.id == "os":
                        bad.append(f"{path}:{node.lineno}: os.system()")
                    if isinstance(func, ast.Name) and func.id == "__import__":
                        arg = node.args[0] if node.args else None
                        if not (isinstance(arg, ast.Constant)
                                and arg.value == "sys"):
                            bad.append(f"{path}:{node.lineno}: __import__ "
                                       f"with non-'sys' argument")
                if isinstance(node, ast.Import):
                    for alias in node.names:
                        if alias.name.split(".")[0] == "subprocess" \
                                and path in sanctioned_subprocess:
                            continue
                        if alias.name.split(".")[0] == "subprocess":
                            bad.append(f"{path}:{node.lineno}: "
                                       "import subprocess")
                if isinstance(node, ast.keyword) and node.arg == "shell" \
                        and isinstance(node.value, ast.Constant) \
                        and node.value.value is True:
                    bad.append(f"{path}:{node.lineno}: shell=True")
        self.assertEqual(bad, [])

    def test_no_unsafe_deserialization(self):
        bad = []
        for path in _iter_py_files():
            tree = ast.parse(path.read_text(encoding="utf-8"))
            for node in ast.walk(tree):
                if isinstance(node, ast.Import):
                    for alias in node.names:
                        if alias.name.split(".")[0] in (
                                "pickle", "marshal", "shelve", "dill"):
                            bad.append(f"{path}:{node.lineno}: "
                                       f"import {alias.name}")
                if isinstance(node, ast.ImportFrom) and node.module:
                    if node.module.split(".")[0] in (
                            "pickle", "marshal", "shelve", "dill", "yaml"):
                        bad.append(f"{path}:{node.lineno}: "
                                   f"from {node.module} import")
                if isinstance(node, ast.Call) \
                        and isinstance(node.func, ast.Attribute) \
                        and node.func.attr in ("loads", "load"):
                    value = node.func.value
                    if isinstance(value, ast.Name) and value.id in (
                            "pickle", "marshal", "yaml"):
                        bad.append(f"{path}:{node.lineno}: "
                                   f"{value.id}.{node.func.attr}()")
        self.assertEqual(bad, [])

    def test_no_secret_files_or_patterns(self):
        secret_names = ("*.pem", "*.key", ".env", ".env.*",
                        "credentials*", "*secret*", "id_rsa*")
        found = []
        for pattern in secret_names:
            found.extend(str(p) for p in PKG_ROOT.rglob(pattern)
                         if "__pycache__" not in p.parts
                         and ".git" not in p.parts)
        self.assertEqual(found, [])
        secret_res = [
            re.compile(r"BEGIN (RSA |EC |OPENSSH |PGP )?PRIVATE KEY"),
            re.compile(r"AKIA[0-9A-Z]{16}"),
            re.compile(r"ghp_[A-Za-z0-9]{20,}"),
            re.compile(r"sk-[A-Za-z0-9]{20,}"),
        ]
        hits = []
        for path in PKG_ROOT.rglob("*"):
            if not path.is_file() or "__pycache__" in path.parts:
                continue
            if path.suffix not in (".py", ".md", ".json", ".yml",
                                   ".html", ".txt"):
                continue
            try:
                text = path.read_text(encoding="utf-8")
            except (UnicodeDecodeError, OSError):
                continue
            for rx in secret_res:
                if rx.search(text):
                    hits.append(f"{path}: {rx.pattern}")
        self.assertEqual(hits, [])

    def test_config_rejects_non_http_url(self):
        with tempfile.TemporaryDirectory() as tmp:
            cfg = {"version": 1, "sources": [{
                "source_id": "ftp-source", "url": "ftp://example.com/x",
                "adapter": "NISTAdapter", "check_interval_days": 30,
                "classification": "official_guidance"}]}
            path = Path(tmp) / "config.json"
            path.write_text(json.dumps(cfg), encoding="utf-8")
            with self.assertRaises(ValueError):
                monitor.load_config(path)


# ------------------------------------------------------- output escaping
class TestAppHtmlEscaping(unittest.TestCase):
    """interface/app.html: every string-valued ${...} interpolation
    must go through esc(), except the enumerated server-side
    enums/numbers in _UNESCAPED_ALLOWLIST. Any new unescaped
    interpolation fails this test and must be justified."""

    # Interpolations that are NOT esc() calls but are safe by
    # construction: counts / numeric fields, server-side enums
    # (edge-type names from graph/schema.py; hop keys "0".."4";
    # decay status FRESH/DUE/STALE from regulatory_intelligence;
    # the Partial/None CSS-class ternary), and .map() expressions
    # whose only string parts are esc() calls.
    _UNESCAPED_ALLOWLIST = {
        "c.mappings",
        "ccr.controls_with_partial", "ccr.covered_requirements",
        "ccr.effective_ratio", "ccr.greedy_ratio_k5",
        "ccr.greedy_ratio_k8",
        "d.by_hop[hop].length", "d.by_hop[hop][typ].length",
        "d.controls.length", "d.direct_neighbours.length",
        "d.early_warning.length", 'd.edge_types.join(", ")',
        "d.gaps.none_count", "d.gaps.unmapped_count",
        "d.graph_source_count", "d.mapping_counts.none",
        "d.mapping_counts.partial", "d.mapping_counts.total",
        "d.mappings.length", "d.max_depth", "d.mean_rci_all_pairs",
        "d.monitored_count", "d.none_count", "d.pending_count",
        "d.requirements.length", "d.review_queue_pending", "d.total",
        "d.total_affected", "d.total_reached", "d.totals.iso_items",
        "d.totals.mappings", "d.totals.requirements",
        "d.unmapped_count", "ebi.max", "ebi.median",
        "f.confidence_high", "f.confidence_medium",
        "f.iso_items_used", "f.mappings", "f.none", "f.partial",
        "f.requirements", "hop", "lev.controls_with_partial",
        "lev.greedy[4].cumulative_covered",
        "lev.greedy[4].cumulative_pct",
        "lev.partial_covered_requirements",
        'm.match_strength==="Partial"?"partial":"none"',
        "p.confidence_high", "p.confidence_medium",
        "p.iso_items_used", "p.mappings", "p.none", "p.partial",
        "p.requirements", "r.intersection", "r.jaccard", "r.union",
        "rci.mean", "rem.already_effective", "rem.momentum_12m",
        "rem.momentum_13m", "rem.within_12_months",
        "rem.within_13_months_cumulative", "s.check_interval_days",
        "s.mapping_rows", "s.snapshots_recorded",
        'Object.entries(d.by_type).map(([k,v])=>esc(k)+" "+v)'
        '.join(", ")',
        'Object.entries(dec).map(([k,v])=>esc(k)+": "+v.status+" ("'
        '+esc(v.governing_class)+", last checked "+esc(v.last_checked)'
        '+", age "+v.age_days+"d)").join("; ")',
        'Object.entries(rci.pairs).map(([k,v])=>esc(k)+" "+v.jaccard'
        '+" ("+v.intersection+"/"+v.union+")").join("; ")',
        'Object.entries(rci.sets).map(([k,v])=>esc(k)+" "+v)'
        '.join(", ")',
        'c.frameworks.map(esc).join(", ")',
        'd.dependency_concentration.top_controls_by_partial_requirements'
        '.map(c=>esc(c.control)+" ("+c.partial_requirements+")")'
        '.join(", ")',
        'd.dependency_concentration.top_requirements_by_control_fanout'
        '.map(r=>esc(r.requirement)+" ("+r.controls_all_strengths+")")'
        '.join(", ")',
        'd.frameworks.map(esc).join(", ")',
        'ebi.top10.slice(0,5).map(e=>esc(e.requirement)+" EBI "+e.ebi)'
        '.join(", ")',
        'lev.naive.slice(0,5).map(e=>esc(e.control)+" ("'
        '+e.partial_requirements+")").join(", ")',
        '(r.triage_item||[]).map(esc).join(", ")',
        '(s.triage_item||[]).map(esc).join(", ")',
        's.frameworks.map(esc).join(", ")',
        's.source_types.map(esc).join("; ")',
    }

    def test_every_interpolation_is_escaped_or_allowlisted(self):
        html = (PKG_ROOT / "interface" / "app.html").read_text(
            encoding="utf-8")
        # esc() must escape &, <, >, " and '.
        self.assertIn('"&":"&amp;"', html)
        self.assertIn('"<":"&lt;"', html)
        self.assertIn('">":"&gt;"', html)
        self.assertIn('\'"\':"&quot;"', html)
        self.assertIn('"\'":"&#39;"', html)
        interpolations = re.findall(r"\$\{([^{}]*)\}", html)
        self.assertGreater(len(interpolations), 100,
                           "expected the full app.html template")
        offenders = [i for i in interpolations
                     if not i.startswith("esc(")
                     and i not in self._UNESCAPED_ALLOWLIST]
        self.assertEqual(offenders, [],
                         "unescaped interpolations (must be esc()'d or "
                         "added to the allowlist with justification)")


# ------------------------------------------------------- CI workflows
class TestWorkflows(unittest.TestCase):
    """CI workflows parse, stay credential-free, and pin actions to
    major versions (SHAs deliberately not claimed — see headers)."""

    def test_workflows_parse_and_are_credential_free(self):
        for name in ("ci.yml", "security.yml"):
            path = PKG_ROOT / ".github" / "workflows" / name
            text = path.read_text(encoding="utf-8")
            self.assertNotIn("\t", text, f"{name}: tabs in YAML")
            self.assertNotIn("${{ secrets.", text)
            try:
                import yaml  # noqa: PLC0415 - optional in CI
            except ImportError:
                self.assertIn("name:", text)
                self.assertIn("jobs:", text)
                continue
            data = yaml.safe_load(text)
            self.assertIn("jobs", data)
            for job in data["jobs"].values():
                for step in job.get("steps", []):
                    uses = step.get("uses", "")
                    if uses:
                        self.assertRegex(
                            uses, r"^actions/(checkout|setup-python)@v\d+$",
                            f"{name}: action pin must be a major version")

    def test_security_workflow_greps_still_catch(self):
        # The security.yml tripwires, re-implemented: a deliberately
        # planted eval() must be caught by the same patterns.
        evil = "x = eval(user_input)\n"
        rx = re.compile(r"(^|[^A-Za-z0-9_.])(eval|exec)[ \t]*\(")
        self.assertIsNotNone(rx.search(evil))
        clean = (PKG_ROOT / "monitoring" / "politeness.py").read_text(
            encoding="utf-8")
        self.assertIsNone(rx.search(
            "\n".join(l for l in clean.splitlines()
                      if "never eval() it" not in l)))


# ------------------------------------------------------- new-code parsers
class TestNewCodeParsers(unittest.TestCase):
    """Phase 1 + parallel-work parsers treat hostile text as data."""

    def test_contradiction_detector_parses_hostile_text(self):
        rows = [{
            "Req_ID": "CA-X-1", "Control_ID": "9.1",
            "Match_Strength": "Partial",
            "Gap": "__import__('os').system('id'); ${7*7}; "
                   "<script>alert(1)</script> does not address any part",
            "Rationale": "", "Evidence_Examples": "",
            "Source_URL": "https://example.com/x",
            "Source_Type": "Official text read",
        }]
        findings = contradiction.detect_contradictions(rows)
        self.assertIsInstance(findings, list)
        self.assertTrue(any(
            f["kind"] == "partial_strength_total_denial"
            for f in findings))
        self.assertFalse(Path("/tmp/pass7_pwned").exists())

    def test_normalize_strips_script_and_caps_fingerprint(self):
        raw = (b"<html><head><script>alert(1)</script><style>x{}</style>"
               b"</head><body>" + b"<p>Article 5 shall apply.</p>\n" * 6000
               + b"</body></html>")
        text = normalize_content(raw)
        self.assertNotIn("alert(1)", text)
        self.assertNotIn("<script>", text)
        self.assertIn("Article 5 shall apply.", text)
        fp = fingerprint(text)
        self.assertTrue(fp["truncated"])
        self.assertEqual(len(fp["line_hashes"]), 5000)
        self.assertEqual(len(fp["line_kinds"]), 5000)
        self.assertIn("5", fp["identifiers"]["articles"])


if __name__ == "__main__":
    unittest.main()


# ------------------------------------------------- defects found in Pass 7
# Fixed in the Pass 7 integration (4 Dec 2026); these are now ordinary
# regression tests. Severities and patches: pass7-security-report.md §4.
class TestPass7Defects(unittest.TestCase):
    """Defects found in the Pass 7 review, fixed in integration."""


    def test_d1_check_links_redirect_to_private_host(self):
        """D1 (LOW): scripts/check_links.py follows redirects with the
        default opener, so a public URL that 302s to a loopback /
        link-local host issues an internal HEAD and reports it OK.
        Fix: build the opener with monitoring.politeness
        .SafeRedirectHandler and re-validate the final URL."""
        secret = type("S", (_CountingHandler,), {})
        secret.hits = 0
        secret.redirect_to = None
        secret_srv = _serve(secret)
        secret_port = secret_srv.server_address[1]
        redir = type("R", (_CountingHandler,), {})
        redir.hits = 0
        redir.redirect_to = f"http://127.0.0.1:{secret_port}/secret"
        redir_srv = _serve(redir)
        redir_port = redir_srv.server_address[1]
        try:
            url, status, cls, detail = check_links.check_one(
                f"http://localhost:{redir_port}/start", timeout=5)
            self.assertEqual(secret.hits, 0,
                             "check_one must not issue a request to a "
                             f"private redirect target (got status={status} "
                             f"cls={cls}, secret hits={secret.hits})")
        finally:
            secret_srv.shutdown()
            secret_srv.server_close()
            redir_srv.shutdown()
            redir_srv.server_close()


    def test_d2_check_links_obfuscated_literal_no_request(self):
        """D2 (LOW): scripts/check_links.py:check_one only refuses IP
        literals that ipaddress parses. An obfuscated loopback form
        ("2130706433" resolves to 127.0.0.1) is treated as a hostname
        and a request is attempted. (In this sandbox an egress proxy
        blocks the attempt, so the test patches urlopen and counts
        attempts instead of relying on a live hit.) Fix: validate the
        URL with monitoring.politeness.validate_public_url() before
        any request."""
        attempts = []

        def recorder(request, timeout=None):
            attempts.append(request.full_url)
            raise urllib.error.URLError("recorder: no live request")

        with mock.patch.object(urllib.request, "urlopen", recorder):
            check_links.check_one("http://2130706433:18799/secret",
                                  timeout=5)
        self.assertEqual(attempts, [],
                         "no request may be attempted to a host that "
                         "resolves to loopback")


    def test_d3_documentation_ranges_denied(self):
        """D3 (LOW): monitoring/politeness.py:_address_is_denied does
        not cover the documentation ranges (TEST-NET-1/2/3,
        2001:db8::/32). They are non-routable, so a fetch would fail
        anyway — this is defense in depth. Fix: add the four ranges
        to _DENIED_NETWORKS."""
        for url in ("http://192.0.2.1/", "http://198.51.100.1/",
                    "http://203.0.113.1/", "http://[2001:db8::1]/"):
            with self.subTest(url=url):
                with self.assertRaises(UnsafeHostError, msg=url):
                    validate_public_url(url)


    def test_d4_load_graphml_size_cap(self):
        """D4 (LOW): graph/export.py:load_graphml has no size cap,
        while load_json caps at 50 MB (L-5). A 56 MB GraphML loads
        without complaint. Fix: refuse files over
        MAX_GRAPH_JSON_BYTES, like load_json."""
        with tempfile.TemporaryDirectory() as tmp:
            big = Path(tmp) / "big.graphml"
            with open(big, "w", encoding="utf-8") as fh:
                fh.write('<?xml version="1.0" encoding="UTF-8"?>\n'
                         '<graphml xmlns="http://graphml.graphdrawing.org'
                         '/xmlns"><graph id="g" edgedefault="directed">')
                for i in range(60000):
                    fh.write(f'<node id="n{i}"><data key="x">'
                             f"{'y' * 900}</data></node>")
                fh.write("</graph></graphml>")
            self.assertGreater(big.stat().st_size, 50 * 1024 * 1024)
            with self.assertRaises(ValueError):
                load_graphml(big)


    def test_d5_algorithm_csv_loaders_size_cap(self):
        """D5 (LOW): algorithms/common.py:load_mapping_rows (and the
        sibling _load helpers in claim_evidence, collision_detection,
        volatility_forecasting, control_survivability,
        coverage_optimizer, contradiction, source_integrity) read
        CSVs with no size cap, while graph/build.py caps at 10 MB
        (L-5). Fix: refuse CSVs over MAX_CSV_BYTES (10 MB), reusing
        the graph/build.py bound."""
        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp)
            for fw, d in (("ca", "california-preview"),
                          ("eu", "eu-ai-act"),
                          ("nist", "nist-ai-rmf"),
                          ("co", "colorado")):
                (root / d / "data").mkdir(parents=True)
                (root / d / "data" / f"{fw}_mappings.csv").write_text(
                    "Req_ID,Control_ID,Match_Strength\n", encoding="utf-8")
            big = root / "california-preview" / "data" / "ca_mappings.csv"
            with open(big, "w", encoding="utf-8") as fh:
                fh.write("Req_ID,Control_ID,Match_Strength\n")
                for i in range(500000):
                    fh.write(f"CA-X-{i},9.1,Partial\n")
            self.assertGreater(big.stat().st_size, 10 * 1024 * 1024)
            with self.assertRaises(ValueError):
                common.load_mapping_rows(root)


    def test_d6_source_integrity_snapshot_cap(self):
        """D6 (LOW): algorithms/source_integrity.py:_load_snapshots
        (and run()'s config read) read JSON with no size cap, while
        monitoring/monitor.py caps the same files at 5 MB (L-5).
        Fix: refuse snapshot/config JSON over MAX_LOCAL_JSON_BYTES
        (5 MB)."""
        with tempfile.TemporaryDirectory() as tmp:
            snap_dir = Path(tmp) / "snaps"
            snap_dir.mkdir()
            big = snap_dir / "x-0001.json"
            big.write_text(json.dumps(
                {"source_id": "x", "seq": 1, "content_hash": "a",
                 "pad": "z" * (6 * 1024 * 1024)}), encoding="utf-8")
            self.assertGreater(big.stat().st_size, 5 * 1024 * 1024)
            chains = source_integrity._load_snapshots(
                "/nonexistent", snapshots_dir=snap_dir)
            self.assertNotIn("x", chains)


    def test_d7_csv_export_formula_injection(self):
        """D7 (LOW): interface/server.py:_export writes CSV cells
        verbatim, so a mapping cell starting with '=' / '+' / '@'
        becomes a live formula when the export is opened in a
        spreadsheet. No such cell exists in the real data today (0
        found); this locks the hardening. Fix: prefix formula-leading
        cells (e.g. with a single quote or tab) in the CSV writer."""
        store = interface_server.get_store()
        row = store.mappings_by_fw["CA"][0]
        original = row.get("Gap", "")
        try:
            row["Gap"] = "=2+5+cmd|' /C calc'!A0"
            _status, _ctype, body, _headers = interface_server._export(
                store, {"format": ["csv"]}, [])
            reader = csv.reader(io.StringIO(body.decode("utf-8")))
            formula_cells = [c for r in reader for c in r
                             if c[:1] in ("=", "+", "@")]
            self.assertEqual(formula_cells, [],
                             "CSV export must not emit formula-leading "
                             "cells verbatim")
        finally:
            row["Gap"] = original


    def test_d9_bench_dataset_path_traversal(self):
        """D9 (LOW): benchmarks/benchutil.py:load_bench_dataset joins
        a caller-supplied name onto DATASETS_DIR with no validation,
        so "../secret" escapes the datasets directory and loads
        arbitrary JSON. The name is operator/test-controlled today,
        but the function is the natural loader for a future dataset
        API parameter. Fix: reject names outside ^[A-Za-z0-9_.-]+$
        and assert the resolved path stays inside DATASETS_DIR."""
        from benchmarks import benchutil
        with tempfile.TemporaryDirectory() as tmp:
            datasets = Path(tmp) / "datasets"
            datasets.mkdir()
            (Path(tmp) / "secret.json").write_text(
                '{"cases": ["escaped"]}', encoding="utf-8")
            with mock.patch.object(benchutil, "DATASETS_DIR", datasets):
                with self.assertRaises(ValueError):
                    benchutil.load_bench_dataset("../secret")


    def test_d8_app_html_link_scheme_guard(self):
        """D8 (LOW): interface/app.html renders monitored-source URLs
        as <a href="..."> with esc() (which blocks attribute
        breakout) but no scheme check, so a 'javascript:' URL in
        config/CSV data would render as a clickable script link.
        Fix: render the anchor only for http(s) URLs, else plain
        text. This test asserts the guard exists in the sources
        table; update the assertion to match the implemented guard."""
        html = (PKG_ROOT / "interface" / "app.html").read_text(
            encoding="utf-8")
        sources_fn = html.split("async function loadSources()")[1].split(
            "async function runImpact()")[0]
        self.assertIn('startsWith("http', sources_fn)
