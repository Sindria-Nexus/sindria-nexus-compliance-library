# Canada — PQC regulatory sources

**Status date:** 4 December 2026. Verification method per item is given in
`../standards/source_catalogue.csv`.

## 1. The two key instruments (guidance + binding policy)

| Instrument | Date | Character | Content |
|---|---|---|---|
| CCCS ITSM.40.001 — "Roadmap for the Migration to Post-Quantum Cryptography for the Government of Canada" | 23 Jun 2025 | Guidance (technical roadmap) | Departmental PQC migration plans by Apr 2026; annual progress reporting from Apr 2026; high-priority systems by end-2031; remaining systems by end-2035. Quantum-vulnerable algorithms must be disabled, isolated or tunnelled — not left running alongside new ones. |
| Treasury Board of Canada Secretariat SPIN — "Migrating the Government of Canada to Post-Quantum Cryptography" | Effective 9 Oct 2025 | **Binding policy instrument** | Makes the ITSM.40.001 dates department-wide obligations, enforced via the TBS Framework for the Management of Compliance. |

**The SPIN's dated checkpoints:**
- **1 Apr 2026** — high-level departmental PQC migration plan in place; annual
  progress reporting to TBS begins; new contracts with a digital component
  must include a PQC procurement clause.
- **1 Apr 2027** — plans updated for the second phase.
- **1 Apr 2028** — IT system records updated in TBS's Application Portfolio
  Management tool (architecture, cryptographic algorithms, vendor information,
  contract expiry, migration status); transition of identified high-priority
  systems begins.
- **End 2031** — high-priority systems fully migrated.
- **End 2035** — all remaining systems migrated.

**Scope:** any GC information system (departmental or enterprise) that employs
cryptography; systems up to and including Protected B. Departments with
Protected C or classified systems must engage the Cyber Centre separately.

**Sources:** https://www.cyber.gc.ca/en/guidance/roadmap-migration-post-quantum-cryptography-government-canada-itsm40001
(ITSM.40.001 — primary-search); SPIN via https://www.pqc-security.org/countries/canada
(secondary-corroborated in this pass — primary TBS text not fetched).

## 2. Algorithm guidance

**CCCS ITSP.40.111, version 5 (May 2026)** — cryptographic algorithms for
UNCLASSIFIED / PROTECTED A / PROTECTED B information. Lists ML-KEM, ML-DSA
and SLH-DSA (full NIST parameter sets per secondary reporting). RSA without a
post-quantum scheme should be phased out by end-2035; same direction for
elliptic-curve key agreement and signatures. Recommended contract clauses
(ITSM.00.501) ask for newly procured cryptographic modules to support
post-quantum algorithms by end-2026. (Secondary-corroborated; primary
cyber.gc.ca page not fetched in this pass.)

**CCCS ITSAP.00.017 — "Preparing your organization for the quantum threat to
cryptography" (Feb 2025):** general-organisation preparation guidance
(inventory-first, agility-first).
Source: https://www.cyber.gc.ca/en/guidance/preparing-your-organization-quantum-threat-cryptography-itsap00017

## 3. Financial sector

**OSFI Technology Risk Bulletin on quantum readiness (Mar 2026):** best
practices for federally regulated financial institutions, including a
centralised inventory of cryptographic assets. **Best practice, not a
requirement.** (Secondary-corroborated; primary OSFI page not fetched.)

## 4. What Canada does NOT have (as of 4 Dec 2026)
- No PQC statute; the binding force is the TBS SPIN (policy instrument),
  which binds Government of Canada departments — not the private sector
  directly. Private-sector exposure arrives through procurement (PQC clauses
  in federal contracts from 1 Apr 2026) and regulator expectations.
- No separate Canadian algorithm selection — Canada adopts the NIST suite.

## 5. Sources
`../standards/source_catalogue.csv` (rows CA-*). Primary-search: ITSM.40.001,
ITSAP.00.017 (cyber.gc.ca). Secondary: pqc-security.org, fabricnetworks.ca,
fieldguide.lamarrlabs.com.
