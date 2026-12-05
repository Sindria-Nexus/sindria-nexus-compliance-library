# PQC Control Taxonomy — Pass 7.1 Workstream I

**Location:** `pqc/control_taxonomy/`
**Files:** `control_taxonomy.csv` (machine-readable, 32 rows) + this document
**Verification date:** 2026-12-04
**Scope:** Directive §4 — all 32 categories, each with a stable ID `PQC-C01` … `PQC-C32`.

## What this taxonomy is

Thirty-two control categories covering the whole PQC migration problem — from discovering what cryptography exists, through replacing it, to keeping signatures verifiable for decades. For **every** category the CSV records: what the risk is, why PQC affects it, what an organisation should assess, what control/mitigation is appropriate, what evidence demonstrates implementation, which frameworks or standards address it, related algorithm IDs (cross-reference to `pqc/algorithm_inventory/algorithm_inventory.csv`), and related asset-schema fields (cross-reference to `pqc/asset_schema/asset_inventory_schema.json`).

## The 32 categories

| ID | Category | Primary focus |
|---|---|---|
| PQC-C01 | Cryptographic asset discovery and inventory | Know what crypto exists |
| PQC-C02 | Dependency mapping | SBOM / CBOM, transitive crypto |
| PQC-C03 | Risk assessment | Per-asset quantum risk |
| PQC-C04 | Harvest-now-decrypt-later exposure | Recorded traffic, future decryption |
| PQC-C05 | Data confidentiality lifetime | Secrecy period vs quantum horizon |
| PQC-C06 | Cryptographic agility | Ability to change algorithms |
| PQC-C07 | Quantum-resistant key establishment | ML-KEM migration |
| PQC-C08 | Digital signature migration | ML-DSA / SLH-DSA migration |
| PQC-C09 | PKI modernisation | CA and trust infrastructure |
| PQC-C10 | Certificate lifecycle management | Issuance, renewal, revocation |
| PQC-C11 | Identity and access management | Authentication, machine identities |
| PQC-C12 | TLS and network protocol modernisation | Hybrid TLS 1.3 |
| PQC-C13 | VPN and secure communications | IPsec, messaging, file transfer |
| PQC-C14 | Email and document encryption | S/MIME, PGP, archives |
| PQC-C15 | Software and firmware signing | Long-lived signatures, CNSA 2.0 priority |
| PQC-C16 | Code-signing infrastructure | Signing keys, HSMs, timestamping |
| PQC-C17 | Hardware security modules | HSM/TPM PQC support |
| PQC-C18 | Cryptographic libraries and modules | Library versions, validated modules |
| PQC-C19 | Cloud and SaaS dependencies | Provider roadmaps, KMS |
| PQC-C20 | Backup and archival protection | Re-encryption of backups |
| PQC-C21 | Database and storage encryption | Key wrapping, KMS |
| PQC-C22 | IoT and embedded devices | Constrained, un-updatable devices |
| PQC-C23 | OT and critical infrastructure | ICS/SCADA, safety certification |
| PQC-C24 | Third-party and supplier readiness | Vendor migration, contracts |
| PQC-C25 | Legacy systems and technical debt | Isolation, expiring exceptions |
| PQC-C26 | Key generation/storage/distribution/destruction | Key lifecycle, stateful keys |
| PQC-C27 | Random number generation | DRBG, entropy sources |
| PQC-C28 | Cryptographic validation and testing | FIPS 140-3, CAVP, side channels |
| PQC-C29 | Migration governance and accountability | Ownership, milestones, reporting |
| PQC-C30 | Continuous monitoring and reassessment | Watch items, re-assessment triggers |
| PQC-C31 | Incident response and recovery | Algorithm-break playbooks |
| PQC-C32 | Long-term digital signature validation and trust preservation | Decades-long verifiability |

## How the categories hang together

- **Foundation (C01–C06):** discovery, dependency mapping, risk assessment, harvest-now-decrypt-later exposure, data lifetime, agility. Nothing else can be planned without these.
- **Replacement (C07–C08):** key establishment and signatures — the two functions PQC standardises, on different timelines and through different infrastructure.
- **Infrastructure (C09–C11, C17–C18):** PKI, certificates, identity, HSMs, libraries. This is where most migrations stall.
- **Protocols and data (C12–C14, C19–C21):** TLS, VPN, email, cloud, backups, storage — where the cryptography actually runs.
- **Hard cases (C15–C16, C22–C25):** signing infrastructure, IoT, OT, suppliers, legacy — the long tail that determines the real completion date.
- **Assurance and governance (C26–C32):** keys, randomness, validation, governance, monitoring, incident response, long-term trust. These keep the migration honest after the first algorithms ship.

## Cross-references

- Every taxonomy row cites `related_algorithm_ids` from the algorithm inventory (e.g. PQC-C07 cites ALG-PQ-01 ML-KEM, ALG-HY-01 hybrid key exchange). All cited IDs were machine-checked against `algorithm_inventory.csv` — no dangling references.
- Every taxonomy row cites `related_asset_schema_fields` from the asset schema, so an assessor can go from a category to the exact inventory fields that evidence it.
- Conversely, every algorithm-inventory row cites the taxonomy categories it is relevant to (`related_taxonomy_ids`), also machine-checked.

## Frameworks and standards cited

Only frameworks and standards verified or directly supported by the live research of 2026-12-04 are cited in the CSV: NIST IR 8547 (final, Oct 2026); FIPS 203/204/205; FIPS 186-5; FIPS 197; FIPS 140-3; SP 800-227 (final, Sep 2025); SP 800-208 (final, Oct 2020); SP 800-56A Rev. 3 / SP 800-56B Rev. 2 / SP 800-56C Rev. 2; SP 800-57 Part 1; SP 800-52 Rev. 2; SP 800-53 Rev. 5; SP 800-63B; SP 800-82 Rev. 3; SP 800-90A/B/C; SP 800-61 Rev. 2; SP 800-30 Rev. 1; NIST CSF 2.0; CNSA 2.0 FAQ v2.2 (Oct 2026); ISO/IEC 27001:2022; ISO/IEC 27002:2022; ISO/IEC 27005; ISO/IEC 27017; IEC 62443; RFC 5280 (X.509); RFC 8446 (TLS 1.3); RFC 9370 (hybrid IKEv2); RFC 8784 (PQC pre-shared keys for IKEv2).

## Assumptions, uncertainties and open items

1. **ETSI archival-signature references (EN 319 122 / TS 119 312)** appear only in PQC-C32's frameworks column, flagged in the row itself as **not live-verified in this pass**. Verify against ETSI before citing them in client-facing material.
2. **Framework mappings are indicative, not authoritative.** The frameworks column names the documents an assessor should consult for that category; it does not assert that a given clause maps 1:1 to the category. Clause-level mapping to ISO 42001 / NIST AI RMF / EU AI Act is a later crosswalk-integration step, not part of this workstream.
3. **Prioritisation is deliberately not scored.** The taxonomy records what to assess and what good looks like; it does not assign priority scores, because priority depends on the organisation's data lifetimes and exposure (PQC-C03/C04/C05). A scoring model is an open item for a later workstream.
4. **CNSA 2.0 dates apply to US National Security Systems only.** The taxonomy cites them as the most specific published government timeline; they are not binding on commercial organisations. NIST IR 8547's 2030/2035 dates are the civilian baseline.
5. **Protocol standards in development** (e.g. PQC certificate profiles in IETF LAMPS, PQC S/MIME profiles) are not cited as frameworks because they were not verified live in this pass; PQC-C09/PQC-C14 note the gap in their assessment text rather than inventing a reference.
