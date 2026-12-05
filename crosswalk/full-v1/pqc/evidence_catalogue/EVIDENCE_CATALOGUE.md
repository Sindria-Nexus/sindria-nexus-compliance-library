# PQC Evidence Catalogue

> **NOT YET ATTORNEY-REVIEWED. NOT YET EXPERT-REVIEWED.** Research catalogue,
> not legal advice. Statuses verified live 2026-12-04 unless marked otherwise.

- **Workstream:** Pass 7.1, Workstream X (Crosswalk Integration, Hybrid Crypto, Evidence)
- **Dataset:** `evidence_catalogue.csv` — 22 evidence rows (EVID-01…EVID-22),
  columns: `evidence_id, evidence_type, what_it_proves, intent_vs_implementation,
  typical_source, strength, pqc_categories`.
- **Verification date:** 2026-12-04.

## 1. The rule this catalogue exists to enforce

**A document that says an organisation *will* do something is not evidence
that it *did* it.** In PQC migration work the gap between intent and
implementation is the whole audit risk: a cryptography policy naming ML-KEM
proves intent; a TLS scan showing X25519MLKEM768 actually negotiated proves
implementation. This catalogue classifies every evidence type on that axis
and says what it can and cannot prove. An assessor who accepts a policy as
proof of deployment has not assessed anything.

## 2. Intent vs implementation

| Class | Meaning | Count in this catalogue |
|---|---|---|
| Intent | Demonstrates a decision, plan, policy or commitment. Necessary, never sufficient on its own. | 6 |
| Implementation | Demonstrates something actually deployed, configured, negotiated, signed or tested. | 12 |
| Both | The type spans both: the policy/procedure (intent) and its operating records (implementation). Judge the two halves separately. | 4 |

Rule of thumb: a control is evidenced only when at least one
**Implementation** item (or the implementation half of a Both item) exists for
it. Intent items support the control; they do not satisfy it.

## 3. Strength

| Strength | Meaning |
|---|---|
| Strong | Directly observable, independently checkable, hard to fabricate without detection (scan output, capture, CMVP listing, signed log). |
| Moderate | Probative but dependent on process discipline or on the completeness of a record (policies with samples, lifecycle records, test reports). |
| Limited | A claim or a plan: useful for planning and for supplier management, weak as assurance (roadmaps, contracts, training records, migration plans). |

Counts: Strong 10, Moderate 8, Limited 4.

## 4. The catalogue (summary)

| ID | Evidence type | Intent / Implementation | Strength | Categories |
|---|---|---|---|---|
| EVID-01 | Cryptographic inventory report | Implementation | Strong | C01 |
| EVID-02 | Cryptographic bill of materials (CBOM) | Implementation | Strong | C02 |
| EVID-03 | Software bill of materials (SBOM) | Implementation | Moderate | C02 |
| EVID-04 | Algorithm configuration records | Implementation | Strong | C07, C08 |
| EVID-05 | TLS configuration reports | Implementation | Strong | C12 |
| EVID-06 | Certificate inventories | Implementation | Strong | C09, C10 |
| EVID-07 | Key-management documentation | Both | Moderate | C26 |
| EVID-08 | HSM configuration evidence | Implementation | Strong | C17 |
| EVID-09 | Vendor PQC roadmaps | Intent | Limited | C24 |
| EVID-10 | Software/firmware signing records | Implementation | Strong | C15, C16 |
| EVID-11 | Migration project plans | Intent | Limited | C29 |
| EVID-12 | Risk assessments (quantum risk) | Intent | Moderate | C03, C04 |
| EVID-13 | Penetration / interoperability test results | Implementation | Strong | C28 |
| EVID-14 | Cryptographic module validation records | Implementation | Strong | C18, C28 |
| EVID-15 | Change-management records | Implementation | Moderate | C29 |
| EVID-16 | Approved cryptographic policies | Intent | Moderate | C29 |
| EVID-17 | Incident response procedures (cryptographic compromise) | Both | Moderate | C31 |
| EVID-18 | Crypto-agility assessment | Both | Moderate | C06 |
| EVID-19 | Procurement and contract clauses | Intent | Limited | C24 |
| EVID-20 | Training and awareness records | Intent | Limited | C29 |
| EVID-21 | Audit and monitoring logs | Implementation | Strong | C30 |
| EVID-22 | Data classification and retention records | Both | Moderate | C05, C20 |

Full text (what each item proves, typical source) is in
`evidence_catalogue.csv`.

## 5. Notes on the items that are most often misread

### EVID-02 CBOM — the item that does not exist yet as a standard
A CBOM is a structured, machine-readable inventory of cryptographic assets
(algorithms, key sizes, certificates, protocols, key material references),
defined in the OWASP CycloneDX standard (ECMA-424; v1.6 added CBOM support,
v1.7 added standard algorithm/curve lists). EO 14412 §5(d) directs CISA and
NIST to publish guidance on the **minimum elements** of a CBOM within 270
days of the order — due ~19 March 2027. **That guidance has not been
published.** Until it is, an organisation can produce a CBOM-shaped inventory
but cannot claim a standards-compliant CBOM. Record the inventory as
pre-guidance and re-check after March 2027. (Sources: EO 14412 secondary
explainers; CycloneDX documentation via secondary reporting — the ECMA-424
text was not read in this pass.)

### EVID-03 SBOM is not a CBOM
An SBOM lists components and versions. It does not say which algorithms a
component uses, which protocols it negotiates, or which keys it holds. An
SBOM is the starting point for deriving cryptographic dependencies, not
evidence of them. Any migration plan that treats "we have SBOMs" as "we have
a cryptographic inventory" is wrong.

### EVID-05 TLS reports — observed negotiation, not configured intent
A configuration file saying X25519MLKEM768 is enabled proves intent. A
handshake capture or server log showing the group actually negotiated proves
implementation. The distinction matters because a TLS inspection device, an
old load balancer, or a client without the group will silently negotiate
classical X25519 — and the configuration will still say "hybrid enabled".

### EVID-09 Vendor roadmaps are claims, not evidence
A vendor's PQC roadmap is a statement of intent by the vendor. It is useful
for planning and for contract negotiations, and it is **not** independently
verified evidence that the vendor's product supports ML-KEM, is FIPS 140-3
validated, or will ship on the stated date. Treat roadmaps as Limited
strength and verify against EVID-14 (CMVP listings) and EVID-13 (your own
interoperability tests) before relying on them.

### EVID-14 Module validation — the only basis for a "FIPS-validated" claim
A module is FIPS 140-3 validated only when it appears on NIST's CMVP list
with a certificate number covering the validated version and the algorithms
claimed. "FIPS-compliant", "FIPS-ready", "designed to FIPS 140-3" and
"FIPS-validated" are four different claims; only the last is checkable, and
only via the CMVP listing. A hybrid inside a non-validated module does not
satisfy SC-13.

### EVID-10 Signing records and stateful schemes
For LMS/XMSS (stateful hash-based signatures, CNSA 2.0 firmware signing),
the evidence that matters most is the **state-management record**: proof
that no state was ever reused. State reuse destroys the security of the
scheme entirely. A signing log without state accounting is incomplete
evidence for a stateful scheme.

### EVID-12 Risk assessments — the prioritisation engine
The quantum risk assessment is what turns the 2030/2035 schedule into a
migration order: data confidentiality lifetime vs deprecation date. Its
output (prioritised systems, accepted risks) is Intent; the migration that
follows is evidenced by EVID-01/02/04/05/06/13. A risk assessment with no
resulting migration activity is a plan, not a programme.

### EVID-18 Crypto-agility — demonstrated, not asserted
Agility is evidenced by a demonstrated algorithm swap or a tested rollback,
not by an architecture diagram. If no swap has ever been performed, the
honest strength is Limited and the record should say so.

## 6. Minimum evidence per crosswalk category (assessor's shortcut)

| Category | Minimum implementation evidence before the category can be called satisfied |
|---|---|
| C01 inventory | EVID-01 (report) with completeness checks |
| C02 CBOM | EVID-02, labelled pre-guidance until CISA/NIST minimum elements publish (~Mar 2027) |
| C03 risk | EVID-12 + resulting migration records |
| C04 HNDL exposure | EVID-01 (exposure inventory) + EVID-12 |
| C05 data lifetime | EVID-22 (classification/retention records) |
| C06 agility | EVID-18 — a demonstrated swap, not an architecture diagram |
| C07 key establishment | EVID-04 (configuration) + EVID-14 (validation, where FIPS claims are made) |
| C08 signature migration | EVID-04 (configuration) + EVID-10 (signing records) |
| C09/C10 PKI / certificates | EVID-06 (certificate inventory) + test issuance records |
| C12 TLS | EVID-05 (observed negotiation) |
| C13 VPN | EVID-05 (VPN configuration) + EVID-13 (interoperability tests) |
| C15/C16 signing | EVID-10 (signing + verification logs; state records for LMS/XMSS) |
| C17 HSM | EVID-08 (HSM configuration evidence) |
| C24 supply chain | EVID-09 (roadmap, Limited) **plus** EVID-13 (own tests) or EVID-14 (vendor CMVP) — roadmap alone is insufficient |
| C26 key lifecycle | EVID-07 implementation half + EVID-08 |
| C28 validation / testing | EVID-13 + EVID-14 |
| C29 governance | EVID-16 + sampled implementation evidence for the policies' claims |
| C30 monitoring | EVID-21 (logs/dashboards showing ongoing operation) |
| C31 incident response | EVID-17 (procedures + tabletop exercise records) |
| C32 long-term signatures | EVID-10 + re-signing / archival timestamping records |

## 7. What this catalogue does not cover

- **QKD evidence.** QKD is out of scope for this PQC catalogue (see
  methodology §5). If QKD is ever evaluated, it needs its own evidence
  types (trusted-node audits, distance/key-rate measurements, side-channel
  assessments).
- **AI-specific evidence** (model provenance, training-data lineage beyond
  signatures) — the canonical PQC taxonomy has no AI category; the 42001
  evidence model lives in the primary crosswalk, and the 42001 rows in
  `pqc-crosswalk.csv` (PQC-X010, X011, X021, X039, X049, X086, X089, X090)
  are interpretive links only.
- **Procurement evidence for the forthcoming FAR PQC rule** — the rule is
  not yet proposed (due ~19 Dec 2026); EVID-19 will need updating when it lands.
