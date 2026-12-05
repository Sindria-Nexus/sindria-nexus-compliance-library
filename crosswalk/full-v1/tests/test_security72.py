"""Pass 7.2 Phase 9 security regression tests (tests/test_security72.py).

Regression tests for the defects found in the Phase 9 security
review (``PASS72_SECURITY_REVIEW.md``). Every test in this file
demonstrates its defect on the pre-fix code: the pre-fix behaviour
is recorded in the review (reproduction steps + observed output),
and the test fails on the pre-fix code for exactly the stated
reason. The fixes landed in the same change as these tests.

IDs (see the review for severity and full evidence):

* P72-1  (LOW)  ``pqc/algorithms/common.py:load_benchmark_dataset``
  joined a caller-supplied name onto the datasets directory with no
  validation — ``"../../../graph/graph"`` loaded ``graph.json``
  from outside the directory (D9 pattern, Pass 7).
* P72-2  (LOW)  ``pqc/algorithms/pqc_a_dependency.py`` crashed
  with bare AttributeError / TypeError on malformed customer
  inventories (string ``crypto``, non-dict crypto entry,
  unhashable ``algorithm_id``, non-string ``asset_id``).
* P72-3  (LOW)  ``pqc/algorithms/pqc_b_exposure.py`` silently
  mis-scored malformed inputs: float sensitivity truncated,
  ``True`` became 1, ``inf``/``nan`` lifetimes or horizons
  accepted — ``nan`` reported a harvest-exposed asset LOW
  priority with score 0.36.
* P72-4  (LOW)  Uncapped JSON reads on operator-supplied files:
  PQC inventory / catalogue ``main()`` entry points, the
  self-check questionnaire loader, and the maturity criteria
  loader (D5/D6 class).
* P72-5  (LOW)  ``pqc/algorithms/pqc_g_lifecycle.py`` passed
  catalogue fields straight to ``int()`` / ``date()``:
  ``deprecated_after=True`` silently became year 1 (transition
  effective 0002-01-01); a huge year raised a bare ValueError.
* P72-6  (LOW)  ``pqc/hub/self-check-scoring.py`` raised bare
  AttributeError / TypeError / StopIteration on non-dict answers
  and on a questionnaire whose result bands cover no level;
  ``pqc/migration_maturity/maturity.py`` accepted float 2.0
  as a criterion score by equality.
* P72-7  (LOW)  ``interface/server.py:_csv_cell`` stripped only
  space/tab, so a ``\\r`` / ``\\n`` / ``\\x0b`` / ``\\x0c``
  prefix bypassed the D7 CSV-formula guard.
* P72-8  (LOW)  ``monitoring/politeness.py:validate_public_url``
  accepted URLs with embedded credentials (userinfo); the
  pre-fix error messages echoed the full URL, so a
  ``user:password@`` URL had its password copied into the
  exception text (and from there into logs).
* P72-9  (LOW)  Three more uncapped loaders from the
  previously-unreviewed files: ``monitoring/impact.py``
  requirements CSVs, ``algorithms/adversarial.py`` fixture JSON,
  ``benchmarks/benchutil.py`` dataset JSON (D5/D6 class).
* P72-10 (LOW)  The Pass 7 security scans (``tests/test_security.py``
  CODE_DIRS and the ``.github/workflows/security.yml`` greps)
  covered only the six original code directories — the whole
  Pass 7.1 ``pqc/`` tree was never scanned.

No test here touches the network: oversized fixtures are built in
``tempfile.TemporaryDirectory`` (or the size bound is patched
small, so the test stays fast), and every hostname that needs
resolution is a numeric literal or ``resolve=False``.

Run from the package root: ``python3 -m unittest discover -s tests``.
"""

import ast
import importlib.util
import json
import math
import re
import sys
import tempfile
import unittest
from pathlib import Path
from unittest import mock

PKG_ROOT = Path(__file__).resolve().parent.parent
if str(PKG_ROOT) not in sys.path:
    sys.path.insert(0, str(PKG_ROOT))

from algorithms import adversarial  # noqa: E402
from benchmarks import benchutil  # noqa: E402
from interface import server as interface_server  # noqa: E402
from monitoring import impact as mon_impact  # noqa: E402
from monitoring import monitor, politeness  # noqa: E402
from monitoring.politeness import UnsafeHostError, validate_public_url  # noqa: E402
from pqc.algorithms import common as pqc_common  # noqa: E402


def _load_pqc_module(name, rel):
    spec = importlib.util.spec_from_file_location(name, PKG_ROOT / rel)
    module = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(module)
    return module


pqc_a = _load_pqc_module("_p72_pqc_a", "pqc/algorithms/pqc_a_dependency.py")
pqc_b = _load_pqc_module("_p72_pqc_b", "pqc/algorithms/pqc_b_exposure.py")
pqc_g = _load_pqc_module("_p72_pqc_g", "pqc/algorithms/pqc_g_lifecycle.py")
self_check = _load_pqc_module("_p72_self_check", "pqc/hub/self-check-scoring.py")
maturity = _load_pqc_module("_p72_maturity", "pqc/migration_maturity/maturity.py")


def _valid_asset_a():
    return {"asset_id": "T1", "name": "t", "owner": "o",
            "crypto": [{"algorithm_id": "ALG-CL-02", "use": "TLS"}]}


def _valid_asset_b():
    return {"asset_id": "T1",
            "crypto": [{"algorithm_id": "ALG-CL-02"}],
            "data_lifetime_years": 10, "migration_years": 5,
            "sensitivity": 3}


# ------------------------------------------------------------- P72-1
class TestP721BenchmarkDatasetTraversal(unittest.TestCase):
    """P72-1: pqc load_benchmark_dataset must not escape its dir."""

    def test_traversal_names_refused(self):
        # Names containing a separator (or an absolute path) must
        # be refused as invalid names. Bare ".." / "." are not in
        # this list: the ".json" suffix turns them into the plain
        # filenames "...json" / "..json" inside the datasets
        # directory (a missing file, never an escape — same as the
        # D9 loader in benchmarks/benchutil.py).
        for bad in ("../../../graph/graph", "../datasets/bench_pqc_a",
                    "/etc/passwd", "bench_pqc_a/../../graph"):
            with self.subTest(name=bad):
                with self.assertRaises(ValueError):
                    pqc_common.load_benchmark_dataset(bad)

    def test_valid_stem_still_loads(self):
        doc = pqc_common.load_benchmark_dataset("bench_pqc_a")
        self.assertIsInstance(doc, dict)
        self.assertTrue(doc.get("synthetic"))
        self.assertIn("assets", doc)


# ------------------------------------------------------------- P72-2
class TestP722InventoryValidation(unittest.TestCase):
    """P72-2: pqc-a rejects malformed inventories as DependencyError."""

    def test_string_crypto_is_dependency_error(self):
        with self.assertRaises(pqc_a.DependencyError):
            pqc_a.run([{"asset_id": "A1", "crypto": "RSA"}])

    def test_non_dict_crypto_entry_is_dependency_error(self):
        with self.assertRaises(pqc_a.DependencyError):
            pqc_a.run([{"asset_id": "A1", "crypto": ["RSA"]}])

    def test_unhashable_algorithm_id_is_dependency_error(self):
        with self.assertRaises(pqc_a.DependencyError):
            pqc_a.run([{"asset_id": "A1",
                        "crypto": [{"algorithm_id": ["ALG-CL-02"]}]}])

    def test_missing_algorithm_id_is_dependency_error(self):
        with self.assertRaises(pqc_a.DependencyError):
            pqc_a.run([{"asset_id": "A1", "crypto": [{}]}])

    def test_non_string_asset_id_is_dependency_error(self):
        with self.assertRaises(pqc_a.DependencyError):
            pqc_a.run([{"asset_id": 1, "crypto": []},
                       {"asset_id": "A", "crypto": []}])

    def test_non_list_inventory_is_dependency_error(self):
        with self.assertRaises(pqc_a.DependencyError):
            pqc_a.run({"asset_id": "A1"})

    def test_valid_inventory_still_runs(self):
        result = pqc_a.run([_valid_asset_a()])
        self.assertEqual(result["by_verdict"]["vulnerable"], ["T1"])


# ------------------------------------------------------------- P72-3
class TestP723ExposureValidation(unittest.TestCase):
    """P72-3: pqc-b rejects malformed inputs instead of mis-scoring."""

    def test_float_sensitivity_rejected(self):
        asset = _valid_asset_b()
        asset["sensitivity"] = 4.9
        with self.assertRaises(pqc_b.ExposureError):
            pqc_b.run([asset])

    def test_bool_sensitivity_rejected(self):
        asset = _valid_asset_b()
        asset["sensitivity"] = True
        with self.assertRaises(pqc_b.ExposureError):
            pqc_b.run([asset])

    def test_string_sensitivity_rejected(self):
        asset = _valid_asset_b()
        asset["sensitivity"] = "3"
        with self.assertRaises(pqc_b.ExposureError):
            pqc_b.run([asset])

    def test_string_lifetime_rejected(self):
        asset = _valid_asset_b()
        asset["data_lifetime_years"] = "10"
        with self.assertRaises(pqc_b.ExposureError):
            pqc_b.run([asset])

    def test_inf_and_nan_lifetimes_rejected(self):
        for bad in (math.inf, float("nan"), -1):
            asset = _valid_asset_b()
            asset["data_lifetime_years"] = bad
            with self.subTest(value=bad):
                with self.assertRaises(pqc_b.ExposureError):
                    pqc_b.run([asset])

    def test_non_list_inventory_rejected(self):
        with self.assertRaises(pqc_b.ExposureError):
            pqc_b.run({"asset_id": "A1"})

    def test_non_dict_asset_rejected(self):
        with self.assertRaises(pqc_b.ExposureError):
            pqc_b.run(["A1"])

    def test_bad_horizon_rejected(self):
        for bad in ("10", math.inf, float("nan"), -1, True):
            with self.subTest(horizon=bad):
                with self.assertRaises(pqc_b.ExposureError):
                    pqc_b.run([_valid_asset_b()], horizon_years=bad)

    def test_valid_inventory_still_scores(self):
        result = pqc_b.run([_valid_asset_b()])
        row = result["ranking"][0]
        # margin -5, sensitivity 3: HIGH (CRITICAL needs >= 4),
        # score 0.6*3/5 + 0.4*1.0 = 0.76.
        self.assertEqual(row["priority"], "HIGH")
        self.assertEqual(row["margin_years"], -5)
        self.assertEqual(row["score"], 0.76)


# ------------------------------------------------------------- P72-4
class TestP724CappedJsonLoads(unittest.TestCase):
    """P72-4: operator-supplied JSON files are size-capped."""

    def test_load_json_capped_refuses_oversize(self):
        with tempfile.TemporaryDirectory() as tmp:
            big = Path(tmp) / "inv.json"
            big.write_text(json.dumps({"pad": "x" * 500}),
                           encoding="utf-8")
            with mock.patch.object(pqc_common, "MAX_JSON_BYTES", 100):
                with self.assertRaises(ValueError):
                    pqc_common.load_json_capped(big)
            small = Path(tmp) / "small.json"
            small.write_text(json.dumps({"assets": []}), encoding="utf-8")
            self.assertEqual(pqc_common.load_json_capped(small),
                             {"assets": []})

    def test_pqc_a_main_refuses_oversize_inventory(self):
        with tempfile.TemporaryDirectory() as tmp:
            big = Path(tmp) / "inv.json"
            big.write_text(json.dumps([{"pad": "x" * 500}]),
                           encoding="utf-8")
            with mock.patch.object(pqc_common, "MAX_JSON_BYTES", 100):
                self.assertEqual(pqc_a.main([str(big)]), 2)

    def test_pqc_b_main_refuses_oversize_inventory(self):
        with tempfile.TemporaryDirectory() as tmp:
            big = Path(tmp) / "inv.json"
            big.write_text(json.dumps([{"pad": "x" * 500}]),
                           encoding="utf-8")
            with mock.patch.object(pqc_common, "MAX_JSON_BYTES", 100):
                self.assertEqual(pqc_b.main([str(big)]), 2)

    def test_pqc_g_main_refuses_oversize_catalogue(self):
        with tempfile.TemporaryDirectory() as tmp:
            big = Path(tmp) / "cat.json"
            big.write_text(json.dumps([{"pad": "x" * 500}]),
                           encoding="utf-8")
            with mock.patch.object(pqc_common, "MAX_JSON_BYTES", 100):
                self.assertEqual(
                    pqc_g.main(["--catalogue", str(big)]), 2)

    def test_questionnaire_loader_refuses_oversize(self):
        with tempfile.TemporaryDirectory() as tmp:
            big = Path(tmp) / "q.json"
            big.write_text(json.dumps({"pad": "x" * 500}),
                           encoding="utf-8")
            with mock.patch.object(
                    self_check, "MAX_QUESTIONNAIRE_BYTES", 100):
                with self.assertRaises(ValueError):
                    self_check.load_questionnaire(str(big))
            # The shipped questionnaire still loads.
            self.assertIn("questions", self_check.load_questionnaire())

    def test_maturity_loader_refuses_oversize(self):
        with tempfile.TemporaryDirectory() as tmp:
            big = Path(tmp) / "c.json"
            big.write_text(json.dumps({"pad": "x" * 500}),
                           encoding="utf-8")
            with mock.patch.object(
                    maturity, "MAX_CRITERIA_BYTES", 100):
                with self.assertRaises(ValueError):
                    maturity.load_criteria(str(big))
            self.assertIn("criteria", maturity.load_criteria())


# ------------------------------------------------------------- P72-5
class TestP725LifecycleValidation(unittest.TestCase):
    """P72-5: pqc-g validates catalogue years and intervals."""

    def _row(self, **over):
        row = {"standard_id": "S1", "status": "final",
               "status_date": "2024-08-13",
               "review_interval_days": 365}
        row.update(over)
        return row

    def test_bool_year_rejected(self):
        with self.assertRaises(ValueError):
            pqc_g.assess_standard(
                self._row(deprecated_after=True))

    def test_huge_year_rejected(self):
        with self.assertRaises(ValueError):
            pqc_g.assess_standard(
                self._row(deprecated_after=999999))

    def test_year_9999_rejected(self):
        # 9999 + 1 overflows datetime.date; must be a clear
        # ValueError, not a bare one from date().
        with self.assertRaises(ValueError):
            pqc_g.assess_standard(
                self._row(deprecated_after=9999))

    def test_bad_review_interval_rejected(self):
        for bad in ("abc", True, 0, -5, 1.5):
            with self.subTest(interval=bad):
                with self.assertRaises(ValueError):
                    pqc_g.assess_standard(
                        self._row(review_interval_days=bad))

    def test_digit_string_year_still_works(self):
        out = pqc_g.assess_standard(
            self._row(deprecated_after="2030"))
        self.assertEqual(out["transitions"][0]["effective_date"],
                         "2031-01-01")

    def test_valid_row_still_assesses(self):
        out = pqc_g.assess_standard(self._row(deprecated_after=2030))
        self.assertEqual(out["status"], "final")
        self.assertIn("review-due", out["flags"])


# ------------------------------------------------------------- P72-6
class TestP726SelfCheckAndMaturity(unittest.TestCase):
    """P72-6: self-check answers and maturity scores are validated."""

    def test_non_dict_answers_rejected(self):
        for bad in (["INV-1"], None, "INV-1", 42):
            with self.subTest(answers=bad):
                with self.assertRaises(ValueError):
                    self_check.score_answers(bad)

    def test_bandless_questionnaire_rejected(self):
        q = self_check.load_questionnaire()
        q = dict(q)
        q["result_bands"] = [{"id": "x", "maturity_levels": [99],
                              "title": "t", "guidance": "g",
                              "next_steps": []}]
        with self.assertRaises(ValueError):
            self_check.score_answers({}, questionnaire=q)

    def test_valid_example_still_scores(self):
        result = self_check.score_answers(
            self_check.EXAMPLE_ANSWER_SETS["low"])
        self.assertGreater(result["questions_answered"], 0)
        self.assertIn("risk", result)
        self.assertIn("maturity", result)

    def test_float_criterion_score_rejected(self):
        with self.assertRaises(ValueError):
            maturity.assess_maturity({"M1.1": 2.0})

    def test_valid_maturity_still_assesses(self):
        out = maturity.assess_maturity(
            {"M1.1": 2, "M1.2": 2, "M1.3": 2,
             "M2.1": 2, "M2.2": 2, "M2.3": 2})
        self.assertEqual(out["level"], 2)


# ------------------------------------------------------------- P72-7
class TestP727CsvCellWhitespace(unittest.TestCase):
    """P72-7: CSV formula guard covers all leading whitespace."""

    def test_control_char_prefixes_neutralised(self):
        for prefix in ("\r", "\n", "\x0b", "\x0c", "\u00a0", " ", "\t"):
            cell = prefix + "=2+5+cmd|' /C calc'!A0"
            with self.subTest(prefix=repr(prefix)):
                out = interface_server._csv_cell(cell)
                self.assertFalse(out.lstrip()[:1] in ("=", "+", "@"),
                                 f"cell {cell!r} not neutralised -> {out!r}")
                self.assertTrue(out.startswith("'"))

    def test_plain_cells_unchanged(self):
        self.assertEqual(interface_server._csv_cell("hello"), "hello")
        self.assertEqual(interface_server._csv_cell(""), "")
        self.assertEqual(interface_server._csv_cell(42), 42)
        self.assertEqual(interface_server._csv_cell(None), None)


# ------------------------------------------------------------- P72-8
class TestP728UserinfoRefused(unittest.TestCase):
    """P72-8: fetch targets must not carry embedded credentials."""

    def test_userinfo_urls_refused(self):
        for url in ("http://user:pass@93.184.216.34/x",
                    "http://user:pass@127.0.0.1/x",
                    "https://user:pass@example.com/x",
                    "http://user@example.com/x"):
            with self.subTest(url=url):
                with self.assertRaises(UnsafeHostError) as ctx:
                    validate_public_url(url, resolve=False)
                self.assertNotIn("pass", str(ctx.exception),
                                 "error must not echo credentials")

    def test_plain_public_urls_still_allowed(self):
        validate_public_url("http://8.8.8.8/", resolve=False)
        validate_public_url("https://eur-lex.europa.eu/x", resolve=False)

    def test_config_with_userinfo_url_rejected(self):
        with tempfile.TemporaryDirectory() as tmp:
            cfg = {"version": 1, "sources": [{
                "source_id": "bad-auth",
                "url": "https://user:pass@example.com/x",
                "adapter": "NISTAdapter", "check_interval_days": 30,
                "classification": "official_guidance"}]}
            path = Path(tmp) / "config.json"
            path.write_text(json.dumps(cfg), encoding="utf-8")
            with self.assertRaises(ValueError):
                monitor.load_config(path)


# ------------------------------------------------------------- P72-9
class TestP729UncappedLoaders(unittest.TestCase):
    """P72-9: the three remaining uncapped loaders are now capped."""

    def test_impact_requirements_csv_capped(self):
        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp)
            (root / "california-preview" / "data").mkdir(parents=True)
            big = (root / "california-preview" / "data"
                   / "ca_requirements.csv")
            big.write_text("Req_ID,Citation\nCA-X-1,Some citation\n",
                           encoding="utf-8")
            with mock.patch.object(mon_impact, "MAX_CSV_BYTES", 10):
                with self.assertRaises(ValueError):
                    mon_impact._load_requirements("CA", pkg_root=root)
            rows = mon_impact._load_requirements("CA", pkg_root=root)
            self.assertEqual(rows, [("CA-X-1", "Some citation")])

    def test_adversarial_fixture_capped(self):
        with tempfile.TemporaryDirectory() as tmp:
            big = Path(tmp) / "bench_F_big.json"
            big.write_text(json.dumps({"cases": [{"pad": "x" * 500}]}),
                           encoding="utf-8")
            with mock.patch.object(
                    adversarial, "MAX_FIXTURE_JSON_BYTES", 100):
                with self.assertRaises(ValueError):
                    adversarial.load_fixtures(str(big))
            small = Path(tmp) / "bench_F_small.json"
            small.write_text(json.dumps({"cases": [{"case_id": "F1"}]}),
                             encoding="utf-8")
            self.assertEqual(adversarial.load_fixtures(str(small)),
                             [{"case_id": "F1"}])

    def test_benchutil_dataset_capped(self):
        with tempfile.TemporaryDirectory() as tmp:
            datasets = Path(tmp) / "datasets"
            datasets.mkdir()
            big = datasets / "bench_big.json"
            big.write_text(json.dumps({"cases": ["x" * 500]}),
                           encoding="utf-8")
            with mock.patch.object(benchutil, "DATASETS_DIR", datasets), \
                    mock.patch.object(benchutil,
                                      "MAX_DATASET_JSON_BYTES", 100):
                with self.assertRaises(ValueError):
                    benchutil.load_bench_dataset("bench_big")
            small = datasets / "bench_A_contradiction.json"
            small.write_text(json.dumps({"cases": []}), encoding="utf-8")
            with mock.patch.object(benchutil, "DATASETS_DIR", datasets):
                self.assertEqual(
                    benchutil.load_bench_dataset("bench_A_contradiction"),
                    {"cases": []})


# ------------------------------------------------------------ P72-10
class TestP7210ScanCoverage(unittest.TestCase):
    """P72-10: the security scans now cover pqc/ and research/."""

    def test_security_test_scans_pqc_and_research(self):
        text = (PKG_ROOT / "tests" / "test_security.py").read_text(
            encoding="utf-8")
        m = re.search(r"CODE_DIRS = \((.*?)\)", text, re.S)
        self.assertIsNotNone(m, "CODE_DIRS not found")
        self.assertIn('"pqc"', m.group(1))
        self.assertIn('"research"', m.group(1))

    def test_ci_workflow_greps_cover_pqc_and_research(self):
        text = (PKG_ROOT / ".github" / "workflows"
                / "security.yml").read_text(encoding="utf-8")
        self.assertIn("pqc/", text)
        self.assertIn("research/", text)

    def test_pqc_tree_stdlib_only_and_no_dangerous_calls(self):
        # The scan test_security.py now runs over pqc/; this test
        # pins the same properties directly on that tree so a
        # future pqc/ addition cannot silently leave the scan.
        bad = []
        for path in sorted((PKG_ROOT / "pqc").rglob("*.py")):
            if "__pycache__" in path.parts:
                continue
            tree = ast.parse(path.read_text(encoding="utf-8"))
            for node in ast.walk(tree):
                if isinstance(node, ast.Import):
                    for alias in node.names:
                        top = alias.name.split(".")[0]
                        if top not in sys.stdlib_module_names \
                                and top != "pqc":
                            bad.append(f"{path}: import {alias.name}")
                elif isinstance(node, ast.ImportFrom):
                    if node.level:
                        continue
                    if node.module:
                        top = node.module.split(".")[0]
                        if top not in sys.stdlib_module_names \
                                and top != "pqc":
                            bad.append(
                                f"{path}: from {node.module} import")
                if isinstance(node, ast.Call):
                    func = node.func
                    if isinstance(func, ast.Name) \
                            and func.id in ("eval", "exec"):
                        bad.append(f"{path}:{node.lineno}: {func.id}()")
                    if isinstance(func, ast.Name) and func.id == "__import__":
                        arg = node.args[0] if node.args else None
                        if not (isinstance(arg, ast.Constant)
                                and arg.value == "sys"):
                            bad.append(f"{path}:{node.lineno}: __import__ "
                                       "with non-'sys' argument")
                if isinstance(node, ast.Import):
                    for alias in node.names:
                        if alias.name.split(".")[0] in (
                                "pickle", "marshal", "subprocess"):
                            bad.append(f"{path}:{node.lineno}: "
                                       f"import {alias.name}")
        self.assertEqual(bad, [])

    def test_no_secrets_in_pqc_tree(self):
        secret_res = [
            re.compile(r"BEGIN (RSA |EC |OPENSSH |PGP )?PRIVATE KEY"),
            re.compile(r"AKIA[0-9A-Z]{16}"),
            re.compile(r"ghp_[A-Za-z0-9]{20,}"),
            re.compile(r"sk-[A-Za-z0-9]{20,}"),
        ]
        hits = []
        for path in (PKG_ROOT / "pqc").rglob("*"):
            if not path.is_file() or "__pycache__" in path.parts:
                continue
            if path.suffix not in (".py", ".md", ".json", ".csv", ".txt"):
                continue
            try:
                text = path.read_text(encoding="utf-8")
            except (UnicodeDecodeError, OSError):
                continue
            for rx in secret_res:
                if rx.search(text):
                    hits.append(f"{path}: {rx.pattern}")
        self.assertEqual(hits, [])
        for pattern in ("*.pem", "*.key", ".env", "*secret*"):
            found = [str(p) for p in (PKG_ROOT / "pqc").rglob(pattern)
                     if "__pycache__" not in p.parts]
            self.assertEqual(found, [], f"secret-like files: {pattern}")


# ------------------------------------------------- monitor bool interval
class TestMonitorBoolInterval(unittest.TestCase):
    """load_config must reject a bool check_interval_days.

    ``isinstance(True, int)`` is True in Python, so the pre-fix
    check accepted ``True`` as an interval of 1 day. Found in the
    Phase 9 review alongside the PQC bool holes (P72-3/P72-5).
    """

    def test_bool_interval_rejected(self):
        with tempfile.TemporaryDirectory() as tmp:
            cfg = {"version": 1, "sources": [{
                "source_id": "x", "url": "https://example.com/x",
                "adapter": "NISTAdapter", "check_interval_days": True,
                "classification": "official_guidance"}]}
            path = Path(tmp) / "config.json"
            path.write_text(json.dumps(cfg), encoding="utf-8")
            with self.assertRaises(ValueError):
                monitor.load_config(path)


if __name__ == "__main__":
    unittest.main()
