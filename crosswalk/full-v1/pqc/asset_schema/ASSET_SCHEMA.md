# Cryptographic Asset Discovery Schema — Pass 7.1 Workstream I

**Location:** `pqc/asset_schema/`
**Files:** `asset_inventory_schema.json` (JSON Schema, draft 2020-12) + `asset_inventory_template.csv` (header + one SYNTHETIC example row) + this document
**Verification date:** 2026-12-04
**Scope:** Directive §5.

## What this schema is

A field-level schema for a cryptographic asset inventory that supports PQC migration planning. One row describes **one cryptographic use on one asset** — an asset that uses ECDH for TLS and RSA for code signing gets two rows, so each use can be migrated and tracked independently.

## Fields (41 total, 11 required)

Required fields are marked ★. Every field is defined in `asset_inventory_schema.json` with a description; this document is the human-readable dictionary.

### Identity and ownership
| Field | Required | Notes |
|---|---|---|
| `asset_id` | ★ | Stable unique identifier, organisation-defined format (e.g. `CRY-0001`). Stable across imports. |
| `asset_name` | ★ | Human-readable name of the system, service, application, device or data store. |
| `business_owner` | ★ | Named business owner (person or role). |
| `technical_owner` | ★ | Named technical owner / team for the asset's cryptography and migration. |
| `business_function` | | Business function the asset supports. |
| `system_classification` | | Critical / High / Medium / Low / Unclassified. |
| `geographic_location` | | Country/region or data-centre identifier. |

### Data and sensitivity
| Field | Required | Notes |
|---|---|---|
| `data_classification` | | Public / Internal / Confidential / Restricted / Regulated. |
| `data_confidentiality_lifetime_years` | | Years the protected data must stay confidential. Drives harvest-now-decrypt-later prioritisation (PQC-C05). 0 = no requirement; null = unknown. |
| `regulatory_sensitivity` | | Free text; name the regime where one applies (e.g. HIPAA, PCI DSS, GDPR). |

### Cryptography (the core of the row)
| Field | Required | Notes |
|---|---|---|
| `cryptographic_purpose` | ★ | Enum: Key establishment, Key encapsulation, Digital signature, Symmetric encryption, Hashing / integrity, Authentication, Certificate issuance, Code signing, Firmware signing, Key wrapping, Other. One value per row. |
| `algorithm_family` | ★ | Enum including Lattice-based, Code-based, Hash-based (stateless/stateful), Multivariate, Isogeny-based, Symmetric, etc. |
| `algorithm_id` | | Cross-reference to `algorithm_inventory.csv` (e.g. `ALG-PQ-01`). The machine-readable link to the algorithm inventory. |
| `algorithm_name` | ★ | Algorithm as implemented (e.g. RSA, ECDH, X25519, ML-KEM, ML-DSA, AES-256). |
| `key_length_or_parameter_set` | ★ | E.g. RSA-2048, P-256, Ed25519, ML-KEM-768, ML-DSA-65, SLH-DSA-SHA2-128s. |
| `cryptographic_security_category` | | NIST category (PQC) or classical strength in bits (e.g. "Category 3", "128-bit classical"). |
| `protocol` | | E.g. TLS 1.3, SSH, IPsec/IKEv2, S/MIME, mTLS, OPC UA. |
| `cryptographic_library` | | E.g. OpenSSL, BoringSSL, Bouncy Castle, vendor SDK. |
| `library_version` | | Version of the library/module. |

### Certificates and keys
| Field | Required | Notes |
|---|---|---|
| `certificate_authority` | | Issuing CA, where certificates are used. |
| `certificate_expiration_date` | | YYYY-MM-DD, where certificates are used. |
| `key_management_mechanism` | | How keys are generated, stored, distributed and destroyed (HSM model, KMS service, TPM, software keystore). |

### Dependencies and exposure
| Field | Required | Notes |
|---|---|---|
| `hardware_dependency` | | HSM/TPM/enclave/chipset/OT controller the crypto depends on. |
| `software_dependency` | | OS, runtime, framework, SBOM component. |
| `cloud_provider_dependency` | | Cloud KMS / provider service, where applicable. |
| `third_party_supplier` | | Vendor responsible for the component/service carrying the crypto. |
| `data_transmission_exposure` | | Public internet / Partner-extranet / Internal network only / No network transmission / Unknown. |
| `data_storage_exposure` | | Cloud / On-premises / Endpoint-device / Backup-archive / Multiple / Unknown. |
| `external_integration_dependencies` | | External systems/partners exchanging cryptographically protected data with this asset. |

### Migration state and risk
| Field | Required | Notes |
|---|---|---|
| `pqc_support_status` | ★ | Enum: PQC deployed / PQC supported - not enabled / PQC supported - partial / No PQC support / Vendor roadmap only / Unknown. |
| `hybrid_migration_status` | | Not applicable / Not started / Hybrid deployed / Hybrid planned / Pure PQC deployed / Blocked. |
| `migration_complexity` | | Low / Medium / High / Very high / Unknown. |
| `estimated_migration_lead_time_months` | | Months to complete migration (0 = migrated; null = unknown). |
| `current_risk_level` | ★ | Critical / High / Medium / Low / Unknown (from the organisation's risk assessment, PQC-C03). |
| `recommended_remediation` | | Free text, e.g. "Enable X25519MLKEM768; replace RSA-2048 certificate with ML-DSA-65 by Q3 2028". |
| `evidence_reference` | | Scan report ID, configuration export, certificate inventory extract, vendor statement. |
| `last_verification_date` | ★ | YYYY-MM-DD the recorded information was last verified. |

### Import support
| Field | Required | Notes |
|---|---|---|
| `source_system` | | External system the row was imported from (CMDB, certificate manager, SBOM tool, scanner). Blank for manual rows. |
| `external_record_id` | | Record identifier in the source system, for traceability. |
| `imported_at` | | ISO 8601 import timestamp. Blank for manual rows. |
| `notes` | | Free text, including assumptions and uncertainties about the row. |

## Import design

The schema is designed so organisations can import inventory data from external systems:

- `source_system` + `external_record_id` + `imported_at` record provenance for every imported row, so re-imports can be matched to existing rows instead of duplicating them.
- `asset_id` is the stable key: importers should map the source system's identifier to `asset_id` deterministically and keep it stable across imports.
- `additionalProperties: false` in the JSON Schema means imports must conform exactly to these 41 fields; new fields are a schema-version change, not an ad-hoc addition.
- Enum fields use fixed vocabularies so imported values can be validated mechanically; values outside the enums are rejected by the schema and must be mapped (or the enum extended deliberately) before import.
- One row per cryptographic use (not per asset) means imports from certificate managers, SBOM tools and scanners can each contribute rows for the same `asset_id` without collision.

## The template and its example row

`asset_inventory_template.csv` contains the header row plus **one SYNTHETIC example row** (`SYNTHETIC-EXAMPLE-001`). Every value in that row is invented for illustration only — the asset, owners, provider, CA and dates are fictional — and the row is labelled `SYNTHETIC` in the asset name, owners, function, sensitivity and notes fields, and in the notes field explicitly: "SYNTHETIC EXAMPLE ROW - every value is invented for illustration only. DO NOT treat any value in this row as real asset information. Delete this row before using the template for a real inventory."

**No real asset information has been fabricated anywhere in this workstream.** The example row is the only row in the template, and it is synthetic by design.

## Validation performed

- `asset_inventory_schema.json` parses as JSON and conforms to JSON Schema draft 2020-12 structure (`$schema`, `$id`, `type: object`, `properties`, `required`, `additionalProperties: false`).
- `asset_inventory_template.csv` is UTF-8, has a header row, exactly one data row (the synthetic example), and no trailing blank rows.
- The template header matches the schema's property list exactly (41 fields, same order).
- The example row's `algorithm_id` (`ALG-CL-04`) exists in `algorithm_inventory.csv` (ECDH).
- The schema's `$id` (`https://sindrianexus.com/schemas/pqc/asset-inventory-schema-v1.json`) is a stable identifier for this schema document. It was **not** verified as a resolvable URL in this pass and should not be cited as a published location until the schema is published.

## Assumptions, uncertainties and open items

1. **Enum vocabularies are a starting point, not a standard.** The enums (e.g. `cryptographic_purpose`, `pqc_support_status`) were chosen for this workstream; an organisation adopting the schema should confirm the vocabularies fit its own taxonomy before importing at scale.
2. **No `asset_id` format is mandated.** The schema requires uniqueness and stability but leaves the format organisation-defined, so existing CMDB identifiers can be reused.
3. **Certificate fields are optional by design.** Non-certificate assets leave `certificate_authority` and `certificate_expiration_date` blank; validators should treat blank as "not applicable", not "missing".
4. **`data_confidentiality_lifetime_years` uses integer years.** Sub-year or indefinite lifetimes ("retain indefinitely") have no representation; use a large sentinel value with a note, or extend the field, if that case arises.
5. **Schema versioning is not yet defined.** This is v1.0.0 for Pass 7.1. A change log and version-bump policy for the schema should be agreed when the crosswalk integration workstream consumes it.
6. **No mapping to the 8 framework CSVs is included.** The schema is standalone PQC inventory tooling; mapping its fields to ISO 42001 / EU AI Act / NIST AI RMF / Colorado / California crosswalk rows is a later integration step.
