"""Schema-conformant asset-inventory adapter (Pass 7.2 assembly, I-1).

Problem (Phase 9 security review, informational I-1): the published
asset-inventory schema (``pqc/asset_schema/asset_inventory_schema.json``)
is flat — one CSV row per cryptographic use on one asset — while the
PQC capability A/B prototypes accept a nested shape (one asset dict
with a ``crypto`` list). Nothing validated an inventory against the
schema or loaded the template CSV, so a schema-conformant inventory
fed to capability A was reported entirely ``unassessed`` — silently.
That is the worst failure mode for an audit tool: a clean-looking
answer that means "I did not read your data".

This module is the adapter Phase 9 called for. It converts flat
schema rows into the prototype shape, groups rows by ``asset_id``,
and fails loudly (``ValueError`` citing the CSV row number) on
malformed input instead of misreading it.

Field mapping (schema column -> prototype field):

* ``asset_id`` -> ``asset_id`` (grouping key; blank is an error)
* ``asset_name`` -> ``name``
* ``business_owner`` (fallback ``technical_owner``) -> ``owner``
* ``data_confidentiality_lifetime_years`` -> ``data_lifetime_years``
  (blank -> None; must be an integer when present)
* ``estimated_migration_lead_time_months`` -> ``migration_years``
  (months / 12; blank -> None)
* ``cryptographic_purpose`` -> ``crypto[].use``
* ``algorithm_id`` -> ``crypto[].algorithm_id`` (blank is an error:
  a schema row with no algorithm is not a cryptographic use)
* ``protocol`` -> ``crypto[].protocol``
* every adapted asset also carries ``source_rows`` — the raw schema
  rows it came from — so no schema field is dropped silently.

Deliberately NOT mapped: ``sensitivity`` (1..5). The schema has no
1..5 sensitivity field (it has ``system_classification``,
``data_classification`` and ``current_risk_level``, none of which is
a 1..5 scale), and inventing a label-to-number mapping would put a
fabricated input underneath capability B's priority bands. The
caller supplies sensitivity per asset via ``sensitivity_by_asset``
(``asset_id`` -> int 1..5, bools rejected); an asset with no supplied
sensitivity simply has no ``sensitivity`` key. Capability A does not
read sensitivity, so it assesses such assets normally; capability B
raises ``ExposureError`` naming the missing field — fail loud, never
a silently defaulted priority.

Standard library only, no network, deterministic. Row order is
preserved (first-seen asset order; crypto entries in row order).
"""

import csv
from pathlib import Path

# Same 10 MB cap the PQC validator applies to CSV inputs (Phase 9).
_MAX_CSV_BYTES = 10 * 1024 * 1024

REQUIRED_COLUMNS = ("asset_id", "algorithm_id")


class AdapterError(ValueError):
    """Malformed schema inventory: the row, column, or value is named."""


def _parse_int_field(raw, column, row_no):
    """Integer schema field: blank -> None, otherwise a strict int."""
    text = (raw or "").strip()
    if not text:
        return None
    try:
        return int(text)
    except ValueError:
        raise AdapterError(
            f"row {row_no}: {column} must be an integer, got {raw!r}")


def adapt_schema_rows(rows, sensitivity_by_asset=None):
    """Convert flat schema rows (dicts) to prototype-shaped assets.

    ``rows`` is an iterable of dicts with (at least) the schema
    columns; ``sensitivity_by_asset`` is an optional mapping of
    ``asset_id`` -> int 1..5. Returns a list of asset dicts in
    first-seen asset order. Raises AdapterError on the first
    malformed row (blank asset_id / algorithm_id, non-integer
    lifetime or lead time, sensitivity outside 1..5).
    """
    sensitivity_by_asset = sensitivity_by_asset or {}
    assets = {}
    order = []
    for row_no, row in enumerate(rows, start=2):  # row 1 is the header
        asset_id = (row.get("asset_id") or "").strip()
        if not asset_id:
            raise AdapterError(f"row {row_no}: blank asset_id")
        algorithm_id = (row.get("algorithm_id") or "").strip()
        if not algorithm_id:
            raise AdapterError(
                f"row {row_no}: asset {asset_id}: blank algorithm_id "
                "(a schema row with no algorithm is not a crypto use)")
        lifetime = _parse_int_field(
            row.get("data_confidentiality_lifetime_years"),
            "data_confidentiality_lifetime_years", row_no)
        lead_months = _parse_int_field(
            row.get("estimated_migration_lead_time_months"),
            "estimated_migration_lead_time_months", row_no)
        if asset_id not in assets:
            sensitivity = sensitivity_by_asset.get(asset_id)
            if sensitivity is not None:
                if isinstance(sensitivity, bool) or \
                        not isinstance(sensitivity, int) or \
                        not 1 <= sensitivity <= 5:
                    raise AdapterError(
                        f"asset {asset_id}: sensitivity must be an int "
                        f"1..5, got {sensitivity!r}")
            asset = {"asset_id": asset_id,
                     "name": (row.get("asset_name") or "").strip(),
                     "owner": (row.get("business_owner") or "").strip()
                     or (row.get("technical_owner") or "").strip(),
                     "crypto": [],
                     "data_lifetime_years": lifetime,
                     "migration_years":
                         lead_months / 12 if lead_months is not None
                         else None,
                     "source_rows": []}
            if sensitivity is not None:
                asset["sensitivity"] = sensitivity
            assets[asset_id] = asset
            order.append(asset_id)
        asset = assets[asset_id]
        # Per-asset fields must agree across the asset's rows: a later
        # row may fill in a value an earlier row left blank, but a
        # later row that DISAGREES is a conflicting inventory, not a
        # value to silently drop.
        name = (row.get("asset_name") or "").strip() or None
        owner = (row.get("business_owner") or "").strip() \
            or (row.get("technical_owner") or "").strip() or None
        migration_years = lead_months / 12 \
            if lead_months is not None else None
        for field, new in (("name", name), ("owner", owner),
                           ("data_lifetime_years", lifetime),
                           ("migration_years", migration_years)):
            old = asset[field]
            if field in ("name", "owner") and old == "":
                old = None
            if new is not None and old is not None and new != old:
                raise AdapterError(
                    f"row {row_no}: asset {asset_id}: conflicting "
                    f"{field}: {old!r} (earlier row) vs {new!r}")
            if (old is None or old == "") and new is not None:
                asset[field] = new
        entry = {"algorithm_id": algorithm_id,
                 "use": (row.get("cryptographic_purpose") or "").strip(),
                 "protocol": (row.get("protocol") or "").strip()}
        if entry not in asset["crypto"]:  # exact-duplicate rows collapse
            asset["crypto"].append(entry)
        asset["source_rows"].append(dict(row))
    return [assets[asset_id] for asset_id in order]


def load_schema_csv(path, sensitivity_by_asset=None):
    """Read a schema CSV file and adapt it to prototype-shaped assets.

    The header must contain ``asset_id`` and ``algorithm_id``; the
    file is size-capped at 10 MB (same cap as the PQC validator).
    """
    path = Path(path)
    if path.stat().st_size > _MAX_CSV_BYTES:
        raise AdapterError(
            f"{path}: {path.stat().st_size} bytes exceeds the "
            f"{_MAX_CSV_BYTES}-byte CSV cap")
    with open(path, newline="", encoding="utf-8") as fh:
        reader = csv.DictReader(fh)
        missing = [c for c in REQUIRED_COLUMNS
                   if c not in (reader.fieldnames or [])]
        if missing:
            raise AdapterError(
                f"{path}: missing required column(s): "
                f"{', '.join(missing)}")
        return adapt_schema_rows(reader, sensitivity_by_asset)
