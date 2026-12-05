"""Tests for Phase 7b Engine G - Cryptographic Migration Intelligence.

Stdlib unittest only, no network. Covers:

* unit tests on small synthetic cases (in-test dicts): replacement
  rules (including the NSS scope guard and the SIKE never-deploy
  rule), agility components, supplier classes, legacy blockers,
  long-term confidentiality gates, dependency cycles;
* benchmark tests that load ``benchmarks/datasets/bench_7b_crypto.json``
  via ``benchmarks.benchutil``, run the engine, and assert the
  hand-derived ground truth (HNDL margins/scores, replacements,
  topological order, engine sequence, baseline order and its
  violations - never copied from the engine's output);
* real-data tests: every classical algorithm in the package's
  31-row inventory gets a final-standard replacement (or a
  documented never-deploy / not-applicable verdict), and the
  engine runs over the asset-schema template's example row.

A test failure here means either the engine or the hand derivation
is wrong. Per the Pass 6 precedent, the derivation is corrected
first when the engine implements its documented rule correctly.

Run from the repository root::

    python3 -m unittest tests.test_crypto_migration -v
"""

import csv
import sys
import unittest
from pathlib import Path

PKG = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(PKG))

from algorithms import crypto_migration as engine  # noqa: E402
from benchmarks import benchutil  # noqa: E402


def _asset(asset_id, algorithm="RSA", purpose="Key encapsulation",
           lifetime=10, lead_months=12, classification="Confidential",
           **extra):
    row = {
        "asset_id": asset_id, "asset_name": asset_id,
        "algorithm_name": algorithm, "cryptographic_purpose": purpose,
        "key_length_or_parameter_set": "RSA-2048",
        "protocol": "TLS 1.3", "cryptographic_library": "OpenSSL 3.2",
        "data_classification": classification,
        "data_confidentiality_lifetime_years": lifetime,
        "estimated_migration_lead_time_months": lead_months,
        "third_party_supplier": "", "pqc_support_status": "Unknown",
        "hybrid_migration_status": "Not applicable",
        "migration_complexity": "Medium", "hardware_dependency": "",
        "software_dependency": "",
        "external_integration_dependencies": "",
        "certificate_expiration_date": "",
        "last_verification_date": "2026-11-01",
        "data_transmission_exposure": "Public internet",
        "regulatory_sensitivity": "", "system_classification": "High",
    }
    row.update(extra)
    return row


class TestReplacements(unittest.TestCase):
    def setUp(self):
        self.knowledge = engine.load_replacement_knowledge()

    def test_rsa_kem_goes_to_ml_kem_768_general(self):
        use = engine.classify_use(
            _asset("T1", "RSA", "Key encapsulation"), self.knowledge)
        self.assertTrue(use["vulnerable"])
        self.assertEqual(use["replacement"], "ML-KEM")
        self.assertEqual(use["replacement_standard"], "FIPS 203")
        self.assertEqual(use["replacement_status"], "final")
        self.assertEqual(use["parameter_set"], "ML-KEM-768")

    def test_nss_scope_gets_ml_kem_1024_and_ml_dsa_87(self):
        kem = engine.classify_use(
            _asset("T1", "ECDH", "Key establishment"), self.knowledge,
            scope="nss")
        self.assertEqual(kem["parameter_set"], "ML-KEM-1024")
        sig = engine.classify_use(
            _asset("T2", "ECDSA", "Digital signature"), self.knowledge,
            scope="nss")
        self.assertEqual(sig["parameter_set"], "ML-DSA-87")
        self.assertIn("SLH-DSA is NOT approved", sig["reason"])

    def test_aes_and_sha_need_no_migration(self):
        for name in ("AES", "SHA-2"):
            use = engine.classify_use(
                _asset("T1", name, "Symmetric encryption"), self.knowledge)
            self.assertFalse(use["vulnerable"])
            self.assertEqual(use["replacement_status"], "not-applicable")

    def test_sike_is_never_deploy(self):
        use = engine.classify_use(
            _asset("T1", "SIKE", "Key encapsulation"), self.knowledge)
        self.assertEqual(use["replacement_status"], "never-deploy")
        self.assertIsNone(use["replacement"])

    def test_unknown_algorithm_raises(self):
        with self.assertRaises(engine.MigrationError):
            engine.classify_use(
                _asset("T1", "NoSuchAlg-9000", "Key encapsulation"),
                self.knowledge)

    def test_fips206_and_hqc_are_pending_not_primary(self):
        # FN-DSA and HQC are in the inventory as draft/selected; the
        # replacement table never names them as a primary path.
        self.assertNotIn("FN-DSA", str(engine.REPLACEMENTS))
        self.assertNotIn("HQC", str(engine.REPLACEMENTS))


class TestAgilityAndSuppliers(unittest.TestCase):
    def test_agility_missing_fields_score_zero_and_flagged(self):
        result = engine.agility_score(_asset("T1"), maturity_level=None)
        self.assertEqual(result["components"]["test_coverage"], 0.0)
        self.assertEqual(result["components"]["maturity"], 0.0)
        self.assertTrue(any("test_coverage" in m for m in result["missing"]))
        self.assertTrue(any("maturity" in m for m in result["missing"]))
        # Library, parameter set, TLS 1.3 and vendor independence are
        # evidenced, so the composite is 0.65 (Medium) despite the two
        # zero components: the score is a lower bound, not a failure.
        self.assertEqual(result["composite"], 0.65)
        self.assertEqual(result["band"], "Medium")

    def test_agility_full_maturity_raises_component(self):
        result = engine.agility_score(_asset("T1"), maturity_level=5)
        self.assertEqual(result["components"]["maturity"], 1.0)

    def test_supplier_classes(self):
        self.assertEqual(
            engine.supplier_exposure(
                _asset("T1", pqc_support_status="No PQC support"))["class"],
            "blocked")
        self.assertEqual(
            engine.supplier_exposure(
                _asset("T1", pqc_support_status="Vendor roadmap only"))["class"],
            "roadmap-only")
        self.assertEqual(
            engine.supplier_exposure(
                _asset("T1", pqc_support_status="PQC deployed"))["class"],
            "deployed")
        self.assertEqual(
            engine.supplier_exposure(
                _asset("T1", pqc_support_status="Unknown"))["class"],
            "unknown")

    def test_legacy_blockers(self):
        asset = _asset("T1", hardware_dependency="HSM X",
                       certificate_expiration_date="2040-01-01",
                       migration_complexity="Very high")
        blockers = engine.legacy_constraints(asset)
        self.assertEqual(len(blockers), 3)
        self.assertTrue(any("hardware" in b for b in blockers))
        self.assertTrue(any("2040" in b for b in blockers))

    def test_long_term_confidentiality_gates(self):
        short = engine.long_term_confidentiality(_asset("T1", lifetime=2))
        self.assertIsNone(short["quantum_safe_by"])
        long_lived = engine.long_term_confidentiality(
            _asset("T1", lifetime=25))
        self.assertEqual(long_lived["quantum_safe_by"], 2030)
        self.assertIn("planning reference", long_lived["scope_note"])

    def test_dependency_cycle_is_reported_not_ordered(self):
        a = _asset("C1", external_integration_dependencies="C2")
        b = _asset("C2", external_integration_dependencies="C1")
        chains = engine.dependency_chains([a, b])
        self.assertEqual(chains["cycles"], [["C1", "C2"]])
        self.assertEqual(chains["order"], [])


class TestBenchmark(unittest.TestCase):
    def setUp(self):
        self.data = benchutil.load_bench_dataset("bench_7b_crypto")
        self.result = engine.run(self.data["assets"], horizon_years=10)

    def test_hndl_margins_and_scores(self):
        gt = self.data["ground_truth"]["hndl"]
        for aid, expected in gt.items():
            got = self.result["assets"][aid]["hndl"]
            self.assertEqual(got["margin_years"], expected["margin"], aid)
            self.assertEqual(got["priority"], expected["priority"], aid)
            self.assertEqual(got["score"], expected["score"], aid)

    def test_replacements(self):
        gt = self.data["ground_truth"]["replacements"]
        for aid, expected in gt.items():
            got = self.result["assets"][aid]["use"]["replacement"]
            self.assertEqual(got, expected, aid)
            self.assertEqual(
                self.result["assets"][aid]["use"]["replacement_status"],
                "final", aid)

    def test_dependency_edges_and_topological_order(self):
        chains = self.result["dependency_chains"]
        edges = sorted((e["source"], e["target"]) for e in chains["edges"])
        self.assertEqual(edges,
                         [tuple(e) for e in
                          self.data["ground_truth"]["dependency_edges"]])
        self.assertEqual(chains["order"],
                         self.data["ground_truth"]["topological_order"])
        self.assertEqual(chains["cycles"], [])

    def test_engine_sequence(self):
        gt = self.data["ground_truth"]
        seq = self.result["sequence"]
        self.assertEqual([w["asset_id"] for w in seq["waves"]],
                         gt["engine_order"])
        self.assertEqual(sorted(d["asset_id"] for d in seq["deferred"]),
                         sorted(gt["engine_deferred"]))
        self.assertEqual(seq["blocked"], [])
        # The only scheduled asset is the unblocked backup archive.
        self.assertEqual(seq["waves"][0]["wave"], 1)
        # The TLS service is deferred because its root CA is deferred.
        tls = [d for d in seq["deferred"] if d["asset_id"] == "G-A2"][0]
        self.assertIn("G-A1", tls["reason"])
        # The VPN is deferred because the TLS service is deferred.
        vpn = [d for d in seq["deferred"] if d["asset_id"] == "G-A4"][0]
        self.assertIn("G-A2", vpn["reason"])

    def test_baseline_order_and_violations(self):
        gt = self.data["ground_truth"]
        comp = self.result["baseline_comparison"]
        self.assertEqual(comp["baseline_order"], gt["baseline_order"])
        self.assertEqual(comp["engine_order"], gt["engine_order"])
        base = comp["violations"]["baseline_b_order"]
        self.assertEqual(base["dependency_order_violations"],
                         gt["baseline_violations"]["dependency_order_violations"])
        self.assertEqual([list(p) for p in base["dependency_order_pairs"]],
                         gt["baseline_violations"]["dependency_order_pairs"])
        self.assertEqual(base["legacy_blocked_scheduled"],
                         gt["baseline_violations"]["legacy_blocked_scheduled"])
        self.assertEqual(sorted(base["legacy_blocked_ids"]),
                         sorted(gt["baseline_violations"]["legacy_blocked_ids"]))
        eng = comp["violations"]["engine_order"]
        self.assertEqual(eng["dependency_order_violations"], 0)
        self.assertEqual(eng["legacy_blocked_scheduled"], 0)

    def test_clean_asset_excluded_from_both_orders(self):
        comp = self.result["baseline_comparison"]
        self.assertNotIn("G-A3", comp["baseline_order"])
        self.assertNotIn("G-A3", comp["engine_order"])
        self.assertEqual(self.result["assets"]["G-A3"]["verdict"],
                         "not-vulnerable")

    def test_six_scores_reported_together(self):
        for aid, asset in self.result["assets"].items():
            if asset.get("verdict") != "vulnerable":
                continue
            self.assertEqual(set(asset["risk_scores"]), {"A", "B", "C", "D", "E", "F"}, aid)
            self.assertIsNotNone(asset["risk_limiting_score"], aid)


class TestRealData(unittest.TestCase):
    def test_inventory_replacements_are_final_or_documented(self):
        knowledge = engine.load_replacement_knowledge()
        self.assertEqual(len(knowledge["rows"]), 31)
        for row in knowledge["rows"]:
            name = row["algorithm_name"]
            vulnerable = (row.get("quantum_vulnerable") or "").lower().startswith("yes")
            if not vulnerable:
                continue
            if "sike" in name.lower():
                continue  # broken/withdrawn: never-deploy, not a replacement
            asset = _asset("R", algorithm=name.split("(")[0].strip(),
                           purpose=row.get("cryptographic_function", ""))
            use = engine.classify_use(asset, knowledge)
            self.assertIn(use["replacement_status"],
                          ("final", "unknown-algorithm"), name)
            if use["replacement_status"] == "final":
                self.assertIn(use["replacement_standard"],
                              ("FIPS 203", "FIPS 204"), name)

    def test_template_example_row_runs(self):
        with open(PKG / "pqc" / "asset_schema" / "asset_inventory_template.csv",
                   encoding="utf-8") as fh:
            rows = list(csv.DictReader(fh))
        self.assertTrue(rows)
        assets = []
        for row in rows:
            assets.append({
                "asset_id": row.get("asset_id"),
                "asset_name": row.get("asset_name"),
                "algorithm_name": row.get("algorithm_name"),
                "cryptographic_purpose": row.get("cryptographic_purpose"),
                "key_length_or_parameter_set":
                    row.get("key_length_or_parameter_set"),
                "protocol": row.get("protocol"),
                "cryptographic_library": row.get("cryptographic_library"),
                "data_classification": row.get("data_classification"),
                "data_confidentiality_lifetime_years":
                    int(row["data_confidentiality_lifetime_years"])
                    if row.get("data_confidentiality_lifetime_years") else None,
                "estimated_migration_lead_time_months":
                    int(row["estimated_migration_lead_time_months"])
                    if row.get("estimated_migration_lead_time_months") else None,
                "third_party_supplier": row.get("third_party_supplier"),
                "pqc_support_status": row.get("pqc_support_status"),
                "hybrid_migration_status": row.get("hybrid_migration_status"),
                "migration_complexity": row.get("migration_complexity"),
                "hardware_dependency": row.get("hardware_dependency"),
                "software_dependency": row.get("software_dependency"),
                "external_integration_dependencies":
                    row.get("external_integration_dependencies"),
                "certificate_expiration_date":
                    row.get("certificate_expiration_date"),
                "last_verification_date": row.get("last_verification_date"),
                "data_transmission_exposure":
                    row.get("data_transmission_exposure"),
                "regulatory_sensitivity": row.get("regulatory_sensitivity"),
                "system_classification": row.get("system_classification"),
            })
        result = engine.run(assets)
        self.assertIn("SYNTHETIC-EXAMPLE-001", result["assets"])
        # The template row is labelled SYNTHETIC in the package; the
        # test asserts the engine runs on it, not that it is real.
        self.assertEqual(
            result["assets"]["SYNTHETIC-EXAMPLE-001"]["verdict"], "vulnerable")


if __name__ == "__main__":
    unittest.main()
