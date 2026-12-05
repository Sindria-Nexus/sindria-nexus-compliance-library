"""Tests for the Pass 6 interface (interface/server.py + app.html).

Starts the real server on an ephemeral localhost port in a thread and
exercises every route with urllib, plus adversarial cases. Stdlib
unittest only. Run from the package root:

    python3 -m unittest tests.test_interface -v
"""

import http.client
import importlib.util
import json
import tempfile
import threading
import unittest
import urllib.error
import urllib.request
from pathlib import Path

from interface.server import export_all, get_store, make_server

PKG_ROOT = Path(__file__).resolve().parent.parent


def _get(port, path):
    """GET via urllib; returns (status, content_type, body_text)."""
    req = urllib.request.Request(f"http://127.0.0.1:{port}{path}", method="GET")
    try:
        with urllib.request.urlopen(req, timeout=10) as resp:
            return resp.status, resp.headers.get_content_type(), resp.read().decode("utf-8")
    except urllib.error.HTTPError as exc:
        return exc.code, exc.headers.get_content_type(), exc.read().decode("utf-8")


def _raw(port, path, method="GET"):
    """Raw request via http.client (no URL normalisation by urllib)."""
    conn = http.client.HTTPConnection("127.0.0.1", port, timeout=10)
    conn.request(method, path)
    resp = conn.getresponse()
    body = resp.read().decode("utf-8", errors="replace")
    ctype = resp.getheader("Content-Type", "")
    conn.close()
    return resp.status, ctype, body


class InterfaceTestCase(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.server = make_server(0, "127.0.0.1")
        cls.port = cls.server.server_address[1]
        cls.thread = threading.Thread(target=cls.server.serve_forever, daemon=True)
        cls.thread.start()

    @classmethod
    def tearDownClass(cls):
        cls.server.shutdown()
        cls.server.server_close()
        cls.thread.join(timeout=5)

    # -- helpers ------------------------------------------------------
    def get_json(self, path, expect=200):
        status, ctype, body = _get(self.port, path)
        self.assertEqual(status, expect, f"{path} -> {status}: {body[:200]}")
        if expect == 200:
            self.assertIn("application/json", ctype, path)
        data = json.loads(body)
        self.assertNotIn("Traceback", body)
        return data

    # -- app ----------------------------------------------------------
    def test_root_serves_app(self):
        status, ctype, body = _get(self.port, "/")
        self.assertEqual(status, 200)
        self.assertIn("text/html", ctype)
        self.assertIn("Sindria Nexus Crosswalk", body)
        self.assertIn("High confidence measures source-reading diligence", body)
        self.assertNotIn("http://", body.replace("http://127.0.0.1", ""))
        self.assertLess(len(body.encode("utf-8")), 120 * 1024,
                        "app.html must stay under ~120 KB")

    def test_app_html_file_under_limit(self):
        size = (PKG_ROOT / "interface" / "app.html").stat().st_size
        self.assertLess(size, 120 * 1024)

    # -- frameworks ---------------------------------------------------
    def test_frameworks(self):
        d = self.get_json("/api/frameworks")
        self.assertEqual(d["totals"]["requirements"], 101)
        self.assertEqual(d["totals"]["mappings"], 387)
        self.assertEqual(d["totals"]["iso_items"], 69)
        by_fw = {f["framework"]: f for f in d["frameworks"]}
        self.assertEqual(by_fw["CA"]["requirements"], 40)
        self.assertEqual(by_fw["CA"]["mappings"], 123)
        self.assertEqual(by_fw["EU"]["requirements"], 18)
        self.assertEqual(by_fw["NIST"]["requirements"], 37)
        self.assertEqual(by_fw["CO"]["requirements"], 6)
        self.assertEqual(by_fw["CA"]["full"], 0)
        self.assertIn("not mapping correctness",
                      d["caveats"]["confidence"])

    # -- search -------------------------------------------------------
    def test_search(self):
        d = self.get_json("/api/search?q=SB%2053")
        ids = [r["req_id"] for r in d["requirements"]]
        self.assertIn("CA-SB53-22757-12", ids)
        self.assertGreater(len(d["requirements"]), 0)
        self.assertLessEqual(len(d["requirements"]), 50)

    def test_search_by_id(self):
        d = self.get_json("/api/search?q=CA-SB53-22757-12")
        self.assertEqual(d["requirements"][0]["req_id"], "CA-SB53-22757-12")

    def test_search_control(self):
        d = self.get_json("/api/search?q=9.1")
        self.assertTrue(any(c["control_id"] == "9.1" for c in d["controls"]))

    def test_search_missing_q(self):
        d = self.get_json("/api/search", expect=400)
        self.assertIn("error", d)

    # -- requirement / control ---------------------------------------
    def test_requirement_known(self):
        d = self.get_json("/api/requirement/CA-SB53-22757-12")
        self.assertEqual(d["framework"], "CA")
        self.assertIn("22757.12", d["citation"])
        self.assertEqual(d["mapping_counts"]["total"], 31)
        self.assertEqual(d["mapping_counts"]["partial"], 26)
        self.assertEqual(d["mapping_counts"]["none"], 5)
        first = d["mappings"][0]
        for key in ("control_id", "match_strength", "gap", "rationale",
                    "evidence_examples", "confidence"):
            self.assertIn(key, first)

    def test_requirement_unknown(self):
        self.get_json("/api/requirement/NOPE-123", expect=404)

    def test_control_known(self):
        d = self.get_json("/api/control/9.1")
        self.assertEqual(d["kind"], "clause")
        self.assertEqual(d["mapping_counts"]["partial"], 14)
        self.assertEqual(sorted(d["frameworks"]), ["CA", "CO", "EU", "NIST"])

    def test_control_annex_and_iso_prefix(self):
        d = self.get_json("/api/control/A.7.5")
        self.assertEqual(d["mapping_counts"]["partial"], 12)
        d2 = self.get_json("/api/control/iso-9.1")
        self.assertEqual(d2["control_id"], "9.1")

    def test_control_unknown(self):
        self.get_json("/api/control/99.99", expect=404)

    # -- gaps ---------------------------------------------------------
    def test_gaps(self):
        d = self.get_json("/api/gaps")
        self.assertEqual(d["none_count"], 61)
        self.assertEqual(d["unmapped_count"], 6)
        self.assertEqual(len(d["none_mappings"]), 61)
        unmapped = [r["req_id"] for r in d["unmapped_requirements"]]
        self.assertIn("CA-SB947-1520", unmapped)
        self.assertIn("CA-FEHA-11016", unmapped)
        self.assertTrue(all(m["gap"] for m in d["none_mappings"]))

    # -- compare ------------------------------------------------------
    def test_compare(self):
        d = self.get_json("/api/compare?f1=CA&f2=NIST")
        rci = d["regulatory_convergence_index"]
        self.assertAlmostEqual(rci["jaccard"], 0.942, places=3)
        self.assertEqual((rci["intersection"], rci["union"]), (65, 69))
        self.assertEqual(d["per_framework"]["CA"]["requirements"], 40)
        self.assertEqual(d["per_framework"]["NIST"]["requirements"], 37)

    def test_compare_same_framework(self):
        self.get_json("/api/compare?f1=CA&f2=CA", expect=400)

    def test_compare_unknown_framework(self):
        self.get_json("/api/compare?f1=CA&f2=XX", expect=400)

    def test_compare_missing_param(self):
        self.get_json("/api/compare?f1=CA", expect=400)

    # -- sources ------------------------------------------------------
    def test_sources(self):
        d = self.get_json("/api/sources")
        self.assertEqual(d["monitored_count"], 34)
        self.assertEqual(d["graph_source_count"], 13)
        self.assertGreater(len(d["not_seeded"]), 0)
        first = d["monitored_sources"][0]
        for key in ("source_id", "url", "adapter", "classification",
                    "check_interval_days", "triage_item"):
            self.assertIn(key, first)

    # -- neighbours / impact -----------------------------------------
    def test_neighbors(self):
        d = self.get_json("/api/neighbors?node=CA-SB53-22757-12&depth=1")
        self.assertEqual(d["node"], "CA-SB53-22757-12")
        self.assertGreater(len(d["direct_neighbours"]), 0)
        self.assertEqual(d["max_depth"], 1)

    def test_neighbors_unknown(self):
        self.get_json("/api/neighbors?node=NOPE-1", expect=404)

    def test_impact_hub(self):
        d = self.get_json("/api/impact?node=CA-SB53-22757-12")
        # Graph engine reproduction of REGULATORY_INTELLIGENCE.md §9:
        # 31 ISO items at hop 1, 65 other requirements at hop 2.
        self.assertEqual(len(d["by_hop"]["1"]["iso_item"]), 31)
        self.assertEqual(len(d["by_hop"]["2"]["requirement"]), 65)
        self.assertEqual(d["total_affected"], 96)
        self.assertEqual(d["by_type"]["iso_item"], 31)
        self.assertEqual(d["by_type"]["requirement"], 65)

    def test_impact_control(self):
        d = self.get_json("/api/impact?node=iso-9.1")
        self.assertEqual(d["node"], "iso-9.1")
        self.assertGreater(d["total_affected"], 0)

    def test_impact_unknown(self):
        self.get_json("/api/impact?node=NOPE-1", expect=404)

    def test_impact_bad_depth(self):
        self.get_json("/api/impact?node=CA-SB53-22757-12&depth=abc", expect=400)
        self.get_json("/api/impact?node=CA-SB53-22757-12&depth=99", expect=400)

    # -- intelligence / monitoring ------------------------------------
    def test_intelligence(self):
        d = self.get_json("/api/intelligence")
        self.assertAlmostEqual(d["regulatory_convergence_index"]["mean"], 0.6128, places=4)
        self.assertEqual(d["control_leverage"]["partial_covered_requirements"], 88)
        self.assertEqual(d["control_leverage"]["naive"][0]["control"], "9.1")
        self.assertEqual(d["evidence_burden_index"]["top10"][0]["requirement"],
                         "CA-SB53-22757-12")
        self.assertEqual(len(d["early_warning"]), 15)
        self.assertTrue(d["invariants_ok"])
        self.assertIn("not legal conclusions", d["caveats"]["scores"])

    def test_monitoring_queue(self):
        d = self.get_json("/api/monitoring/queue")
        self.assertEqual(d["total"], 0)
        self.assertEqual(d["pending_count"], 0)
        self.assertEqual(d["records"], [])
        self.assertIn("append-only", d["note"])

    # -- export -------------------------------------------------------
    def test_export_json(self):
        d = self.get_json("/api/export?format=json")
        self.assertEqual(len(d["requirements"]), 101)
        self.assertEqual(len(d["mappings"]), 387)
        self.assertEqual(d["gaps"]["none_count"], 61)

    def test_export_csv(self):
        status, ctype, body = _get(self.port, "/api/export?format=csv")
        self.assertEqual(status, 200)
        self.assertIn("text/csv", ctype)
        lines = body.strip().split("\n")
        self.assertEqual(len(lines), 388)  # header + 387 mappings
        self.assertTrue(lines[0].startswith("Framework,Control_ID,Req_ID"))

    def test_export_bad_format(self):
        self.get_json("/api/export?format=xml", expect=400)

    def test_export_default_is_json(self):
        d = self.get_json("/api/export")
        self.assertEqual(len(d["requirements"]), 101)

    # -- adversarial --------------------------------------------------
    def test_unknown_route(self):
        self.get_json("/api/nope", expect=404)

    def test_path_traversal(self):
        # Raw client: no URL normalisation, so ../ reaches the server.
        status, _, body = _raw(self.port, "/api/requirement/..%2F..%2Fetc%2Fpasswd")
        self.assertIn(status, (400, 404))
        self.assertNotIn("Traceback", body)
        self.assertNotIn("root:", body)
        status, _, body = _raw(self.port, "/api/requirement/../secret")
        self.assertIn(status, (400, 404))
        self.assertNotIn("Traceback", body)

    def test_overlong_query(self):
        self.get_json("/api/search?q=" + "A" * 300, expect=400)
        status, _, body = _raw(self.port, "/api/search?q=" + "A" * 3000)
        self.assertEqual(status, 400)
        self.assertNotIn("Traceback", body)

    def test_malformed_query_string(self):
        # Unknown extra params are ignored; a bad depth is rejected.
        self.get_json("/api/impact?node=CA-SB53-22757-12&depth=", expect=400)
        self.get_json("/api/impact?node=CA-SB53-22757-12&depth=-1", expect=400)
        # Percent-encoded garbage in an id is rejected, not executed.
        status, _, body = _raw(self.port, "/api/requirement/%3Cscript%3E")
        self.assertIn(status, (400, 404))
        self.assertNotIn("Traceback", body)

    def test_method_not_allowed(self):
        status, _, body = _raw(self.port, "/api/frameworks", method="POST")
        self.assertEqual(status, 405)

    def test_no_traceback_on_unknown_id(self):
        _, _, body = _get(self.port, "/api/control/%27%3B%20DROP%20TABLE")
        self.assertNotIn("Traceback", body)
        self.assertNotIn("File \"", body)

    # -- localhost-only binding ---------------------------------------
    def test_bind_rejects_non_localhost(self):
        with self.assertRaises(ValueError):
            make_server(0, "0.0.0.0")

    # -- static export -------------------------------------------------
    def test_static_export(self):
        store = get_store()
        with tempfile.TemporaryDirectory() as tmp:
            written, skipped = export_all(store, tmp)
            self.assertEqual(skipped, [])
            root = Path(tmp)
            self.assertGreater(len(written), 300)
            for rel in ("frameworks.json", "gaps.json", "sources.json",
                        "intelligence.json", "monitoring-queue.json",
                        "export.json", "export.csv", "index.json",
                        "requirement/CA-SB53-22757-12.json",
                        "control/9.1.json",
                        "impact/CA-SB53-22757-12.json",
                        "impact/iso-9.1.json",
                        "compare/CA-NIST.json"):
                self.assertTrue((root / rel).is_file(), rel)
            req = json.loads((root / "requirement/CA-SB53-22757-12.json").read_text())
            self.assertEqual(req["mapping_counts"]["total"], 31)
            imp = json.loads((root / "impact/CA-SB53-22757-12.json").read_text())
            self.assertEqual(imp["total_affected"], 96)
            idx = json.loads((root / "index.json").read_text())
            self.assertEqual(sorted(idx["files"]), sorted(written))
            self.assertEqual(idx["skipped"], [])

    def test_static_export_skips_invalid_id_and_reports_it(self):
        # L-6 (Pass 6 security review): one invalid CSV-derived id no
        # longer aborts the whole export; it is skipped and recorded.
        import unittest.mock as mock
        import interface.server as srv
        store = get_store()
        real_req = srv._requirement

        def flaky(store_, params, args):
            if args and args[0] == "CA-SB53-22757-12":
                raise srv.ApiError(
                    400, "invalid requirement id: 'CA-SB53-22757-12'")
            return real_req(store_, params, args)

        with tempfile.TemporaryDirectory() as tmp:
            with mock.patch.object(srv, "_requirement", flaky):
                written, skipped = srv.export_all(store, tmp)
                self.assertEqual(len(skipped), 1)
                self.assertIn("CA-SB53-22757-12", skipped[0])
                self.assertNotIn("requirement/CA-SB53-22757-12.json",
                                 written)
                idx = json.loads((Path(tmp) / "index.json").read_text())
                self.assertEqual(idx["skipped"], skipped)
            with mock.patch.object(srv, "_requirement", flaky):
                self.assertEqual(srv.main(["--export", tmp]), 1)

    # -- security headers, HEAD, daemon threads (Pass 6 review) --------
    def test_security_headers_present(self):
        req = urllib.request.Request(
            f"http://127.0.0.1:{self.port}/api/frameworks", method="GET")
        with urllib.request.urlopen(req, timeout=10) as resp:
            self.assertEqual(resp.getheader("Content-Security-Policy"),
                             "default-src 'self'")
            self.assertEqual(resp.getheader("X-Content-Type-Options"),
                             "nosniff")

    def test_head_returns_405_with_no_body(self):
        # L-8: HEAD must not advertise a body length it will not send.
        status, _, body = _raw(self.port, "/api/frameworks", method="HEAD")
        self.assertEqual(status, 405)
        self.assertEqual(body, "")
        conn = http.client.HTTPConnection("127.0.0.1", self.port, timeout=10)
        conn.request("HEAD", "/api/frameworks")
        resp = conn.getresponse()
        self.assertEqual(resp.getheader("Content-Length"), "0")
        self.assertEqual(resp.read(), b"")
        conn.close()

    def test_server_uses_daemon_threads(self):
        self.assertTrue(self.server.daemon_threads)

    def test_read_json_capped_refuses_oversize_file(self):
        from interface.server import _read_json_capped, MAX_LOCAL_JSON_BYTES
        with tempfile.TemporaryDirectory() as tmp:
            path = Path(tmp) / "big.json"
            path.write_bytes(b"x" * (MAX_LOCAL_JSON_BYTES + 1))
            with self.assertRaises(ValueError):
                _read_json_capped(path)


# ---------------------------------------------------------------- Pass 7
# Algorithm endpoints (registry-driven) + monitoring status. The
# B-F tests SKIP — never fail — when the algorithm module is absent
# (the parallel build had not landed it yet) and PASS when present,
# decided with importlib.util.find_spec at collection time. The 503
# path itself is tested by pointing the registry at a module that
# does not exist, so it is covered either way.

from interface import registry as _alg_registry  # noqa: E402


def _module_present(dotted):
    return importlib.util.find_spec(dotted) is not None


class Pass7RegistryTestCase(unittest.TestCase):
    def test_index_lists_all_six_endpoints(self):
        entries = _alg_registry.index()
        self.assertEqual([e["slug"] for e in entries], [
            "contradiction", "change-propagation", "cross-jurisdictional-divergence",
            "evidence-integrity", "blind-spot", "adversarial"])
        for entry in entries:
            self.assertEqual(entry["available"],
                             _module_present(
                                 _alg_registry.ALGORITHM_ENDPOINTS[
                                     entry["slug"]]["module"]))

    def test_resolve_unknown_slug_raises_key_error(self):
        with self.assertRaises(KeyError):
            _alg_registry.resolve("no-such-algorithm")

    def test_resolve_missing_module_raises_algorithm_unavailable(self):
        import unittest.mock as mock
        entry = dict(_alg_registry.ALGORITHM_ENDPOINTS["contradiction"])
        entry["module"] = "algorithms.no_such_module_yet"
        with mock.patch.dict(_alg_registry.ALGORITHM_ENDPOINTS,
                             {"contradiction": entry}):
            with self.assertRaises(_alg_registry.AlgorithmUnavailable) as ctx:
                _alg_registry.resolve("contradiction")
            self.assertIn("not yet available", str(ctx.exception))
            self.assertIn("algorithms.no_such_module_yet",
                          str(ctx.exception))


class Pass7EndpointTestCase(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.server = make_server(0, "127.0.0.1")
        cls.port = cls.server.server_address[1]
        cls.thread = threading.Thread(target=cls.server.serve_forever,
                                      daemon=True)
        cls.thread.start()

    @classmethod
    def tearDownClass(cls):
        cls.server.shutdown()
        cls.server.server_close()
        cls.thread.join(timeout=5)

    def get_json(self, path, expect=200):
        status, ctype, body = _get(self.port, path)
        self.assertEqual(status, expect, f"{path} -> {status}: {body[:200]}")
        if expect == 200:
            self.assertIn("application/json", ctype, path)
        data = json.loads(body)
        self.assertNotIn("Traceback", body)
        return data

    # -- registry index -------------------------------------------------
    def test_algorithms_index(self):
        d = self.get_json("/api/algorithms")
        self.assertEqual(d["count"], 6)
        slugs = [e["slug"] for e in d["algorithms"]]
        self.assertEqual(slugs, ["contradiction", "change-propagation",
                                 "cross-jurisdictional-divergence", "evidence-integrity",
                                 "blind-spot", "adversarial"])
        for entry in d["algorithms"]:
            self.assertIn("available", entry)
            self.assertIn("description", entry)
        self.assertEqual(d["available_count"],
                         sum(1 for e in d["algorithms"] if e["available"]))

    def test_unknown_algorithm_slug_is_404(self):
        self.get_json("/api/algorithms/nope", expect=404)

    # -- 503 path --------------------------------------------------------
    def test_missing_module_answers_503_not_a_crash(self):
        # Point one registry entry at a module that does not exist:
        # the endpoint must answer 503 with the module named, and
        # the other endpoints must keep working.
        import interface.server as srv
        import unittest.mock as mock
        entry = dict(_alg_registry.ALGORITHM_ENDPOINTS["cross-jurisdictional-divergence"])
        entry["module"] = "algorithms.no_such_module_yet"
        with mock.patch.dict(_alg_registry.ALGORITHM_ENDPOINTS,
                             {"cross-jurisdictional-divergence": entry}):
            d = self.get_json("/api/algorithms/cross-jurisdictional-divergence", expect=503)
            self.assertIn("not yet available", d["error"])
            self.assertIn("algorithms.no_such_module_yet", d["error"])
            self.assertEqual(d["status"], 503)
        # Registry restored: the endpoint is live again.
        d = self.get_json("/api/algorithms/cross-jurisdictional-divergence?pair=CA-EU&limit=1")
        self.assertEqual(d["pairs_compared"], 720)

    # -- pagination validation (shared by all list endpoints) ----------
    def test_pagination_validation(self):
        for bad in ("limit=0", "limit=201", "limit=abc", "limit=-1",
                    "offset=-1", "offset=abc"):
            self.get_json(f"/api/algorithms/contradiction?{bad}", expect=400)
        d = self.get_json("/api/algorithms/contradiction?limit=200")
        self.assertEqual(d["pagination"]["limit"], 200)

    # -- contradiction (Algorithm A: fully implemented) ------------------
    def test_contradiction_full_report(self):
        d = self.get_json("/api/algorithms/contradiction")
        self.assertEqual(d["algorithm_id"], "contradiction")
        self.assertEqual(d["rows_scored"], 387)
        self.assertEqual(d["findings_count"], 6)
        self.assertEqual(d["counts_by_kind"],
                         {"none_strength_substantive_evidence": 6})
        self.assertEqual(len(d["flagged_rows"]), 6)
        self.assertEqual(len(d["findings"]), 6)
        self.assertEqual(d["pagination"],
                         {"limit": 50, "offset": 0, "total": 6,
                          "returned": 6, "has_more": False})
        first = d["findings"][0]
        for key in ("row_id", "req_id", "control_id", "kind", "fields",
                    "strength", "reason", "evidence"):
            self.assertIn(key, first)
        self.assertIn("REVIEW ITEMS", d["caveats"]["findings"])

    def test_contradiction_kind_filter(self):
        d = self.get_json("/api/algorithms/contradiction"
                          "?kind=none_strength_substantive_evidence")
        self.assertEqual(d["findings_count"], 6)
        self.assertEqual(d["kind_filter"],
                         "none_strength_substantive_evidence")
        d = self.get_json("/api/algorithms/contradiction"
                          "?kind=partial_strength_no_evidence")
        self.assertEqual(d["findings_count"], 0)
        self.assertEqual(d["findings"], [])
        self.assertEqual(d["pagination"]["total"], 0)

    def test_contradiction_bad_kind_is_400(self):
        self.get_json("/api/algorithms/contradiction?kind=bogus",
                      expect=400)

    def test_contradiction_pagination_pages_deterministically(self):
        page1 = self.get_json("/api/algorithms/contradiction?limit=2&offset=0")
        page2 = self.get_json("/api/algorithms/contradiction?limit=2&offset=2")
        page3 = self.get_json("/api/algorithms/contradiction?limit=2&offset=4")
        self.assertEqual(page1["pagination"],
                         {"limit": 2, "offset": 0, "total": 6,
                          "returned": 2, "has_more": True})
        self.assertEqual(page3["pagination"]["has_more"], False)
        ids = [f["row_id"] for f in
               page1["findings"] + page2["findings"] + page3["findings"]]
        self.assertEqual(len(set(ids)), 6, "pages must not overlap")
        # Same request twice: byte-identical, deterministic output.
        again = self.get_json("/api/algorithms/contradiction?limit=2&offset=0")
        self.assertEqual(again["findings"], page1["findings"])

    # -- change propagation (Algorithm B) --------------------------------
    @unittest.skipUnless(
        _module_present("algorithms.change_propagation"),
        "algorithm B module not built yet")
    def test_change_propagation(self):
        d = self.get_json("/api/algorithms/change-propagation"
                          "?node=CA-SB53-22757-12&change_kind=provision")
        self.assertEqual(d["algorithm_id"], "change-propagation")
        self.assertEqual(d["node"], "CA-SB53-22757-12")
        self.assertEqual(d["change_kind"], "provision")
        self.assertEqual(d["candidates_scored"], 1583)
        self.assertEqual(d["pagination"]["total"], 1583)
        self.assertEqual(len(d["items"]), 50)
        self.assertIn("prediction_marker", d)
        d2 = self.get_json("/api/algorithms/change-propagation"
                           "?node=CA-SB53-22757-12&change_kind=provision"
                           "&limit=2&offset=1582")
        self.assertEqual(len(d2["items"]), 1)
        self.assertFalse(d2["pagination"]["has_more"])

    @unittest.skipUnless(
        _module_present("algorithms.change_propagation"),
        "algorithm B module not built yet")
    def test_change_propagation_validation(self):
        self.get_json("/api/algorithms/change-propagation", expect=400)
        self.get_json("/api/algorithms/change-propagation"
                      "?node=CA-SB53-22757-12", expect=400)
        self.get_json("/api/algorithms/change-propagation"
                      "?node=NOPE-1&change_kind=provision", expect=404)
        self.get_json("/api/algorithms/change-propagation"
                      "?node=CA-SB53-22757-12&change_kind=bogus",
                      expect=400)

    # -- divergence (Algorithm C) -----------------------------------------
    @unittest.skipUnless(
        _module_present("algorithms.divergence_engine"),
        "algorithm C module not built yet")
    def test_divergence(self):
        d = self.get_json("/api/algorithms/cross-jurisdictional-divergence?limit=2")
        self.assertEqual(d["algorithm_id"], "cross-jurisdictional-divergence")
        self.assertEqual(d["pairs_compared"], 3436)
        self.assertEqual(d["pagination"]["total"], 3436)
        self.assertEqual(len(d["pairs"]), 2)
        self.assertIsNone(d["equivalence_verdict"])
        d2 = self.get_json("/api/algorithms/cross-jurisdictional-divergence?pair=CA-EU&limit=1")
        self.assertEqual(d2["pairs_compared"], 720)
        self.assertEqual(d2["pair_filter"], "CA-EU")
        self.assertEqual(d2["pagination"]["total"], 720)

    @unittest.skipUnless(
        _module_present("algorithms.divergence_engine"),
        "algorithm C module not built yet")
    def test_divergence_bad_pair_is_400(self):
        self.get_json("/api/algorithms/cross-jurisdictional-divergence?pair=CA-CA", expect=400)
        self.get_json("/api/algorithms/cross-jurisdictional-divergence?pair=XX-EU", expect=400)
        self.get_json("/api/algorithms/cross-jurisdictional-divergence?pair=CAEU", expect=400)

    # -- evidence integrity (Algorithm D) ---------------------------------
    @unittest.skipUnless(
        _module_present("algorithms.evidence_integrity"),
        "algorithm D module not built yet")
    def test_evidence_integrity(self):
        d = self.get_json("/api/algorithms/evidence-integrity?limit=2")
        self.assertEqual(d["algorithm_id"], "evidence-integrity")
        self.assertEqual(d["pagination"]["total"], 101)
        self.assertEqual(len(d["requirements"]), 2)
        first = d["requirements"][0]
        for key in ("requirement", "framework", "components",
                    "evidence_quality_composite", "low_integrity_flag"):
            self.assertIn(key, first)
        self.assertEqual(sorted(d["by_framework"]), ["CA", "CO", "EU", "NIST"])

    # -- blind spots (Algorithm E) ----------------------------------------
    @unittest.skipUnless(
        _module_present("algorithms.blind_spot"),
        "algorithm E module not built yet")
    def test_blind_spots(self):
        d = self.get_json("/api/algorithms/blind-spot?limit=2")
        self.assertEqual(d["algorithm_id"], "blind-spot")
        self.assertEqual(d["findings_count"], 457)
        self.assertEqual(d["counts_by_status"],
                         {"CONFIRMED": 447, "HYPOTHESIS": 10})
        self.assertEqual(d["pagination"]["total"], 457)
        self.assertEqual(len(d["findings"]), 2)
        self.assertIn("CONFIRMED findings are derivable",
                      d["disclaimer"])

    @unittest.skipUnless(
        _module_present("algorithms.blind_spot"),
        "algorithm E module not built yet")
    def test_blind_spots_filters(self):
        d = self.get_json("/api/algorithms/blind-spot?status=HYPOTHESIS")
        self.assertEqual(d["findings_count"], 10)
        self.assertTrue(all(f["status"] == "HYPOTHESIS"
                            for f in d["findings"]))
        d = self.get_json("/api/algorithms/blind-spot"
                          "?category=unmapped_requirement")
        self.assertEqual(d["findings_count"], 6)
        self.assertTrue(all(f["category"] == "unmapped_requirement"
                            for f in d["findings"]))
        d = self.get_json("/api/algorithms/blind-spot"
                          "?status=CONFIRMED&category=unmapped_requirement")
        self.assertEqual(d["findings_count"], 6)
        self.get_json("/api/algorithms/blind-spot?status=BAD", expect=400)
        self.get_json("/api/algorithms/blind-spot?category=bogus",
                      expect=400)

    # -- adversarial (Algorithm F) -----------------------------------------
    @unittest.skipUnless(
        _module_present("algorithms.adversarial"),
        "algorithm F module not built yet")
    def test_adversarial(self):
        d = self.get_json("/api/algorithms/adversarial")
        self.assertEqual(d["algorithm_id"], "adversarial")
        self.assertEqual(d["cases_evaluated"], 18)
        self.assertEqual(d["expectation_matches"], 18)
        self.assertEqual(d["expectation_mismatches"], [])
        self.assertEqual(d["pagination"]["total"], 18)
        self.assertEqual(len(d["cases"]), 18)
        self.assertIn("precision", d["confusion"])

    # -- monitoring status --------------------------------------------------
    def test_monitoring_status(self):
        d = self.get_json("/api/monitoring/status")
        self.assertEqual(d["sources_tracked"], 34)
        self.assertEqual(len(d["sources"]), 34)
        self.assertEqual(d["snapshots_total"], 0)
        self.assertEqual(d["review_queue"],
                         {"total": 0, "pending": 0,
                          "reviewed": 0, "dismissed": 0})
        self.assertEqual(d["due_count"], len(d["due_now"]))
        self.assertEqual(d["due_count"], 34)
        first = d["sources"][0]
        for key in ("source_id", "url", "adapter", "classification",
                    "check_interval_days", "triage_item", "snapshots",
                    "last_checked", "due", "next_due"):
            self.assertIn(key, first)
        self.assertTrue(all(s["due"] for s in d["sources"]))
        self.assertGreater(len(d["not_seeded"]), 0)

    # -- static export -------------------------------------------------------
    def test_static_export_includes_pass7_files(self):
        store = get_store()
        with tempfile.TemporaryDirectory() as tmp:
            written, skipped = export_all(store, tmp)
            self.assertEqual(skipped, [])
            root = Path(tmp)
            for rel in ("algorithms.json", "algorithms-contradiction.json",
                        "monitoring-status.json"):
                self.assertTrue((root / rel).is_file(), rel)
            contra = json.loads(
                (root / "algorithms-contradiction.json").read_text())
            self.assertEqual(contra["findings_count"], 6)
            status = json.loads(
                (root / "monitoring-status.json").read_text())
            self.assertEqual(status["sources_tracked"], 34)
            idx = json.loads((root / "index.json").read_text())
            self.assertIn("algorithms.json", idx["files"])


if __name__ == "__main__":
    unittest.main()
