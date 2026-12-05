"""Tests for the Pass 7.2 assembly asset-inventory adapter (I-1).

Stdlib unittest only, no network. The adapter converts flat schema
rows (``pqc/asset_schema/asset_inventory_schema.json``: one CSV row
per cryptographic use) into the nested shape the PQC capability A/B
prototypes accept (one asset dict with a ``crypto`` list). Before the
adapter, a schema-conformant inventory fed to capability A was
reported entirely ``unassessed`` — silently (Phase 9, I-1).

Run from the repository root:

    python3 -m unittest discover -s tests -v
"""

import csv
import sys
import tempfile
import unittest
from pathlib import Path

PKG = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(PKG))

from pqc.algorithms import asset_inventory_adapter as adapter  # noqa: E402
from pqc.algorithms import pqc_a_dependency as cap_a  # noqa: E402
from pqc.algorithms import pqc_b_exposure as cap_b  # noqa: E402


def _row(asset_id="CRY-0001", algorithm_id="ALG-CL-02", **over):
    row = {"asset_id": asset_id, "asset_name": "Demo asset",
           "business_owner": "Demo Owner",
           "technical_owner": "Demo Tech Owner",
           "data_confidentiality_lifetime_years": "10",
           "estimated_migration_lead_time_months": "12",
           "cryptographic_purpose": "Key establishment",
           "algorithm_id": algorithm_id, "protocol": "TLS 1.2"}
    row.update(over)
    return row


class TestAdapterShape(unittest.TestCase):
    def test_phase9_demo_case_is_assessed_not_unassessed(self):
        # I-1 demonstration: CRY-0001 carrying ALG-CL-02 (RSA-2048)
        # was reported entirely `unassessed` before the adapter.
        assets = adapter.adapt_schema_rows([_row()])
        self.assertEqual(len(assets), 1)
        self.assertEqual(assets[0]["crypto"], [
            {"algorithm_id": "ALG-CL-02", "use": "Key establishment",
             "protocol": "TLS 1.2"}])
        res = cap_a.run(assets)
        self.assertEqual(res["assets"][0]["verdict"], "vulnerable")
        self.assertEqual(res["by_verdict"]["unassessed"], [])

    def test_template_csv_loads_and_assesses(self):
        # The published template's synthetic row adapts and assesses.
        assets = adapter.load_schema_csv(
            PKG / "pqc/asset_schema/asset_inventory_template.csv")
        self.assertEqual(len(assets), 1)
        self.assertEqual(assets[0]["asset_id"], "SYNTHETIC-EXAMPLE-001")
        self.assertEqual(assets[0]["data_lifetime_years"], 10)
        self.assertEqual(assets[0]["migration_years"], 0.5)
        res = cap_a.run(assets)
        self.assertEqual(res["assets"][0]["verdict"], "vulnerable")

    def test_rows_group_by_asset(self):
        rows = [_row(algorithm_id="ALG-CL-02"),
                _row(algorithm_id="ALG-CL-04",
                     cryptographic_purpose="Digital signatures",
                     protocol="TLS 1.3"),
                _row(asset_id="CRY-0002", algorithm_id="ALG-PQ-01")]
        assets = adapter.adapt_schema_rows(rows)
        self.assertEqual([a["asset_id"] for a in assets],
                         ["CRY-0001", "CRY-0002"])
        self.assertEqual(len(assets[0]["crypto"]), 2)
        self.assertEqual(len(assets[1]["crypto"]), 1)

    def test_exact_duplicate_rows_collapse(self):
        assets = adapter.adapt_schema_rows([_row(), _row()])
        self.assertEqual(len(assets[0]["crypto"]), 1)
        self.assertEqual(len(assets[0]["source_rows"]), 2)

    def test_source_rows_preserve_every_field(self):
        assets = adapter.adapt_schema_rows([_row()])
        self.assertEqual(assets[0]["source_rows"][0]["asset_name"],
                         "Demo asset")

    def test_owner_falls_back_to_technical_owner(self):
        assets = adapter.adapt_schema_rows(
            [_row(business_owner="", technical_owner="Tech Lead")])
        self.assertEqual(assets[0]["owner"], "Tech Lead")


class TestAdapterFailLoud(unittest.TestCase):
    def test_blank_asset_id_is_an_error(self):
        with self.assertRaises(adapter.AdapterError) as ctx:
            adapter.adapt_schema_rows([_row(asset_id="  ")])
        self.assertIn("row 2", str(ctx.exception))

    def test_blank_algorithm_id_is_an_error(self):
        with self.assertRaises(adapter.AdapterError) as ctx:
            adapter.adapt_schema_rows([_row(algorithm_id="")])
        self.assertIn("blank algorithm_id", str(ctx.exception))

    def test_non_integer_lifetime_is_an_error(self):
        with self.assertRaises(adapter.AdapterError):
            adapter.adapt_schema_rows(
                [_row(data_confidentiality_lifetime_years="ten")])

    def test_conflicting_lifetime_across_rows_is_an_error(self):
        rows = [_row(data_confidentiality_lifetime_years="10"),
                _row(data_confidentiality_lifetime_years="5",
                     algorithm_id="ALG-CL-04")]
        with self.assertRaises(adapter.AdapterError) as ctx:
            adapter.adapt_schema_rows(rows)
        self.assertIn("conflicting data_lifetime_years",
                      str(ctx.exception))

    def test_blank_lifetime_fills_in_from_later_row(self):
        rows = [_row(data_confidentiality_lifetime_years=""),
                _row(data_confidentiality_lifetime_years="10",
                     algorithm_id="ALG-CL-04")]
        assets = adapter.adapt_schema_rows(rows)
        self.assertEqual(assets[0]["data_lifetime_years"], 10)

    def test_missing_required_column_is_an_error(self):
        with tempfile.NamedTemporaryFile("w", suffix=".csv",
                                         delete=False) as fh:
            fh.write("asset_id,asset_name\nCRY-0001,Demo\n")
            path = fh.name
        with self.assertRaises(adapter.AdapterError) as ctx:
            adapter.load_schema_csv(path)
        self.assertIn("algorithm_id", str(ctx.exception))


class TestAdapterSensitivity(unittest.TestCase):
    def test_sensitivity_is_not_invented(self):
        # The schema has no 1..5 sensitivity field, so the adapter
        # must not invent one: without a caller-supplied mapping the
        # key is absent, capability A still assesses, and capability B
        # refuses the asset loudly instead of scoring on a default.
        assets = adapter.adapt_schema_rows([_row()])
        self.assertNotIn("sensitivity", assets[0])
        self.assertEqual(cap_a.run(assets)["assets"][0]["verdict"],
                         "vulnerable")
        with self.assertRaises(cap_b.ExposureError) as ctx:
            cap_b.run(assets, horizon_years=10)
        self.assertIn("missing 'sensitivity'", str(ctx.exception))

    def test_supplied_sensitivity_scores(self):
        assets = adapter.adapt_schema_rows(
            [_row()], sensitivity_by_asset={"CRY-0001": 4})
        self.assertEqual(assets[0]["sensitivity"], 4)
        res = cap_b.run(assets, horizon_years=10)
        ranked = res["ranking"][0]
        self.assertEqual(ranked["priority"], "CRITICAL")
        self.assertEqual(ranked["score"], 0.88)
        self.assertEqual(ranked["margin_years"], -1.0)

    def test_sensitivity_out_of_range_is_an_error(self):
        for bad in (0, 6, True, "4"):
            with self.assertRaises(adapter.AdapterError, msg=repr(bad)):
                adapter.adapt_schema_rows(
                    [_row()], sensitivity_by_asset={"CRY-0001": bad})
