# PQC Timeline — verified standards, milestones and deadlines

**Status date:** 4 December 2026. **Hub-ready:** every row carries a date, a
source and a status. Statuses use the catalogue vocabulary: Final / Draft /
Selected / In force / Proposed / Published (guidance, statement or research).
**Do not present guidance dates as legal deadlines** — the "Force" column
says what each date actually is.

Sources and verification methods: `../standards/source_catalogue.csv`.
Narrative per source: `../standards/SOURCE_RESEARCH_CATALOGUE.md`.

## How to read the deadlines
- **Binding** dates bind the named audience (federal agencies, NSS, a
  regulator's supervised population, CII owners).
- **Guidance** dates are authoritative recommendations, not law.
- **Proposed** dates are not in force.
- The 2030/2035 NIST dates (IR 8547) are a *standards* schedule — they say
  when algorithms stop being acceptable under NIST standards, not when any
  particular company must migrate (that depends on its own regulator,
  contracts and risk).

## Timeline (chronological)

| Date | Event | Source | Status | Force |
|---|---|---|---|---|
| Feb 2016 | NIST issues call for PQC proposals; standardisation process begins | NIST PQC project | Published | — |
| Sep 2017 | ITU-T SG17 agrees to start work on quantum-safe PKI (multiple-algorithm support in X.509) | ITU-T SG17 liaison statement | Published | — |
| May 2018 | RFC 8391 — XMSS (eXtended Merkle Signature Scheme) | IETF/IRTF CFRG | Final | Standard |
| Apr 2019 | RFC 8554 — LMS/HSS (Leighton-Micali Hash-Based Signatures) | IETF/IRTF CFRG | Final | Standard |
| Oct 2019 | ITU-T X.509 Edition 9 — alternative-key/signature extensions for hybrid PKI migration | ITU-T | In force | Standard |
| Jul 2020 | ETSI TR 103 619 v1.1.1 — migration strategies to quantum-safe schemes | ETSI TC CYBER QSC | Published | Guidance |
| 22 Sep 2020 | CMVP begins validating modules to FIPS 140-3 | NIST CMVP | In force | Programme |
| 30 Oct 2020 | NIST SP 800-208 — stateful hash-based signatures (LMS/XMSS) approved for federal use | NIST | Final | Standard (federal) |
| 4 Jan 2022 | ANSSI position paper — hybrid-first phased transition (France) | ANSSI | Published | Guidance |
| 4 May 2022 | NSM-10 signed — US goal: mitigate as much quantum risk as feasible by 2035 | White House | In force | Policy |
| 6 Jul 2022 | CISA Post-Quantum Cryptography Initiative announced | CISA | In force | Programme |
| Jul 2022 | NIST IR 8413 — third-round status report; Kyber, Dilithium, Falcon, SPHINCS+ selected | NIST | Final | Report |
| 18 Nov 2022 | OMB M-23-02 — federal crypto inventories, annually from 4 May 2023 until 2035 | OMB | Functionally superseded by M-26-15 (Jun 2026) | Binding (federal civilian) |
| 21 Dec 2022 | Quantum Computing Cybersecurity Preparedness Act (P.L. 117-260) signed | US Congress | In force | Statute |
| May 2023 | ETSI TR 103 949 — QSC migration, C-ITS use case | ETSI | Published | Guidance |
| 21 Aug 2023 | CISA/NSA/NIST Quantum-Readiness factsheet — roadmaps, inventory, vendor engagement | CISA/NSA/NIST | Published | Guidance |
| 11 Oct 2023 | ANSSI follow-up — views on the PQC transition (France) | ANSSI | Published | Guidance |
| 11 Apr 2024 | Commission Recommendation (EU) 2024/1101 — coordinated PQC roadmap | European Commission | In force | Soft law |
| Jun 2024 | ISO/IEC 14888-4:2024 — stateful hash-based signatures (XMSS/LMS) | ISO/IEC SC 27 | Final | Standard |
| 13 Aug 2024 | **FIPS 203 (ML-KEM), FIPS 204 (ML-DSA), FIPS 205 (SLH-DSA) published** | NIST | Final | Standards |
| 14 Aug 2024 | Federal Register notice announces approval of FIPS 203/204/205 (effective 14 Aug 2024 per notice) | NIST / Federal Register | Final | Notice |
| Oct 2024 | ETSI TR 103 966 — hybrid-scheme deployment considerations | ETSI | Published | Guidance |
| 17 Oct 2024 | NIS2 transposition deadline (Directive (EU) 2022/2555) | EU | In force | Directive |
| 21 Oct 2024 | SP 800-131A Rev. 3 initial public draft (comments closed 4 Dec 2024) | NIST | Draft | — |
| 12 Nov 2024 | NIST IR 8547 initial public draft | NIST | Draft (superseded) | — |
| 17 Jan 2025 | DORA applies (Regulation (EU) 2022/2554) | EU | In force | Regulation |
| Jan 2025 | KpqC (South Korea) final selection incl. SMAUG-T | KpqC (NSR/NIS) | Published | National selection |
| Feb 2025 | CCCS ITSAP.00.017 — preparing for the quantum threat (Canada) | CCCS | Published | Guidance |
| Mar 2025 | ETSI TS 103 744 v1.2.1 — quantum-safe hybrid key establishment | ETSI | Published | Specification |
| Mar 2025 | ETSI TS 104 015 v1.1.1 — Covercrypt hybrid KEM | ETSI | Published | Specification |
| 11 Mar 2025 | **HQC selected** as fifth NIST PQC algorithm (backup KEM); NIST IR 8545 final | NIST | Selected / Final (IR) | Selection |
| 20 Mar 2025 | UK NCSC — timelines for migration to PQC (2028 / 2031 / 2035) | NCSC | Published | Guidance |
| Apr/May 2025 | ECCG Agreed Cryptographic Mechanisms v2.0 — first PQC inclusion (FrodoKEM, ML-KEM, ML-DSA, SLH-DSA) | ECCG/ENISA | In force | Certification guidance |
| 23 Jun 2025 | CCCS ITSM.40.001 — Canada PQC migration roadmap | CCCS | Published | Guidance |
| 23 Jun 2025 | EU Coordinated Implementation Roadmap for the transition to PQC | NIS Cooperation Group | In force | Coordinated recommendation |
| 18 Sep 2025 | NIST SP 800-227 — Recommendations for Key-Encapsulation Mechanisms | NIST | Final | Standard |
| 22 Sep 2025 | ASD/ACSC "Planning for post-quantum cryptography" updated (Sep 2025) | ASD/ACSC | Published | Guidance |
| 9 Oct 2025 | TBS SPIN — Migrating the Government of Canada to PQC (binding) | TBS | In force | Binding (GC departments) |
| Oct 2025 | Ireland — National Cyber Security Strategy 2030 (national PQC roadmap promised) | Ireland NCSC | Published | Strategy |
| Oct 2025 | Netherlands — National Quantum Strategy (central-government PQC timetable) | Dutch cabinet | Published | Policy |
| Oct 2025 | RFC 9881 — X.509 algorithm identifiers for ML-DSA | IETF | Final | Standard |
| 5 Dec 2025 | SP 800-57 Part 1 Rev. 6 initial public draft (comments through 5 Feb 2026) | NIST | Draft | — |
| 1 Apr 2026 | Canada — departmental PQC plans + annual reporting + PQC clauses in new digital contracts (TBS SPIN) | TBS | In force | Binding (GC) |
| 1 Jun 2026 | G7 Cybersecurity Working Group statement on preparing for a PQC migration (Canada presidency) | G7 CWG | Published | Statement |
| 16 Jun 2026 | ANSSI announces PQC obligations for products entering qualification from 2027 | ANSSI | Published | Guidance / qualification |
| 22 Jun 2026 | **EO 14412** — Securing the Nation Against Advanced Cryptographic Attacks | White House | In force | Executive order |
| 24 Jun 2026 | OMB M-26-15 — execution of the migration to PQC | OMB | In force | Binding (federal civilian) |
| Jun 2026 | CSA Singapore — quantum-safe migration guidance to CII owners | CSA | Published | Guidance (CII) |
| 9 Jul 2026 | FINMA Guidance 05/2026 (Switzerland) — board-adopted PQC strategy expected by mid-2027 | FINMA | In force | Supervisory guidance |
| Aug 2026 | RFC 10024 — PQ/T hybrid key agreement for TLS 1.3 (X25519MLKEM768 et al.) | IETF | Final | Standard |
| Sep 2026 | ASD ISM — Guidelines for cryptography, Sep 2026 edition (controls ISM-1917/ISM-2073) | ASD | In force | Framework |
| 3 Sep 2026 | G7 Cybersecurity Working Group — "Preparing for the Post-Quantum Era: A Call to Action" | G7 CWG | Published | Statement |
| 21 Sep 2026 | All remaining FIPS 140-2 certificates move to CMVP Historical status | NIST CMVP | In force | Programme |
| 12 Oct 2026 | Germany — national PQC guideline (BSI/BMI/BMDS) | BSI/BMI/BMDS | Published | Joint guideline |
| 14 Oct 2026 | CSA Singapore — quantum-safe migration timeline + Kickstarter Grant | CSA | Published | Guidance |
| 27 Oct 2026 | **NIST IR 8547 final** — Transition to Post-Quantum Cryptography Standards | NIST | Final | Report |
| 6 Nov 2026 | MAS (Singapore) consultation on quantum-safe timelines for financial institutions (comments closed 23 Nov 2026) | MAS | Proposed | Consultation |
| 19 Nov 2026 | Spain — national PQC roadmap published | Spain | Published | Guidance |
| 25 Nov 2026 | EU Quantum Act proposed — COM(2026) 965 | European Commission | Proposed | Proposal |
| 30 Nov 2026 | Anthropic publishes four lattice-cryptography papers; CIRG Statement 1 — attack "galactic", no practical threat to ML-KEM/ML-DSA | Anthropic / CIRG | Published | Research / assessment |
| 1 Dec 2026 | NCSC (UK) CTO statement — Anthropic research does not threaten ML-KEM/ML-DSA; guidance unchanged | NCSC | Published | Statement |
| 2 Dec 2026 | **NSA Advisory PP-26-4956** — "Immediate Actions to Push Toward Post-Quantum"; ONCD/NSA/CISA joint statement | NSA / ONCD / CISA | Final (advisory) / Published (statement) | Advisory (NSS) |
| 3 Dec 2026 | **Google Chrome announces ECDSA P-256 CA distrust from 15 Mar 2027** | Google Chrome | Announced | Browser policy |
| 4 Dec 2026 | Mozilla announces move away from P-256 (no hard cutoff date set) | Mozilla | Announced | Browser policy |
| Dec 2026 | ECCG Agreed Cryptographic Mechanisms v3.0 (ML-KEM/FrodoKEM; ML-DSA/SLH-DSA/XMSS/LMS) | ECCG/ENISA | In force | Certification guidance |
| Dec 2026 | RFC 9909 — X.509 algorithm identifiers for SLH-DSA | IETF | Final | Standard |
| 1 Jan 2027 | **CNSA 2.0 required in all new NSS acquisitions** (CNSSP 15, per FAQ v2.2 Oct 2026) | NSA / CNSSP 15 | In force | Binding (NSS) |
| 7 Jan 2027 | Bank of Israel quantum preparedness plans due (letter 7 Jan 2026) | Bank of Israel | In force | Supervisory |
| 31 Mar 2027 | Singapore CII owners — quantum-safe migration plans due to CSA | CSA | In force | Requirement (CII) |
| 31 Mar 2027 | SAMA — enterprise quantum risk assessment with action plans due (circular 27 Aug 2026) | SAMA | In force | Requirement (licensed institutions) |
| 1 Apr 2027 | Canada — departmental plans updated, second phase (TBS SPIN) | TBS | In force | Binding (GC) |
| 31 May 2027 | Spain — initial cryptographic inventory due (national roadmap) | Spain | Published | Guidance |
| Mid-2027 | FINMA — board-adopted PQC strategy/roadmap expected (Guidance 05/2026) | FINMA | In force | Supervisory guidance |
| 30 Jun 2027 | MAS (proposed) — CIIOs/D-SIBs/NETS quantum-safe plans due | MAS | Proposed | — |
| 2027 (expected) | HQC final FIPS expected ~2027 (NIST expectation, Mar 2025 — not a commitment); the draft standard NIST expected ~early 2026 had not appeared as of 30 Nov 2026; FIPS 206 final expected late 2026 / early 2027 (per secondary sources — unresolved) | NIST | Draft / Selected | — |
| 2027 | ANSSI — PQC obligations for products entering qualification (France) | ANSSI | Published | Qualification |
| 2027 | Singapore — other organisations: quantum-safe migration plan in place (encouraged) | CSA | Published | Guidance |
| 11 Dec 2027 | Cyber Resilience Act — main obligations apply | EU | In force | Regulation |
| 31 Dec 2027 | MAS (proposed) — all FIs: quantum-safe migration plan | MAS | Proposed | — |
| 1 Jan 2028 | Singapore — quantum-safe considerations in new CII procurement | CSA | In force | Requirement (CII) |
| 1 Apr 2028 | Canada — IT system records updated with crypto inventory (TBS SPIN) | TBS | In force | Binding (GC) |
| 2028 | UK NCSC — discovery and initial migration plan complete | NCSC | Published | Guidance |
| End 2028 | Australia (ASD) — PQC transition commenced, critical systems first | ASD/ACSC | Published | Guidance |
| 31 Dec 2029 | MAS (proposed) — CIIOs complete CII migration | MAS | Proposed | — |
| 2030 | ANSSI — buying products without PQC unreasonable; only encryption products including PQC (France, state) | ANSSI | Published | Guidance / procurement |
| End 2030 | EU — high-risk use cases transitioned; quantum-vulnerable public-key mechanisms not used stand-alone | NIS Cooperation Group | In force | Coordinated recommendation |
| End 2030 | Germany — high-risk systems quantum-safe; classical-only key agreement not recommended for very high protection needs (BSI) | BSI | Published | Guidance |
| End 2030 | Australia — cease traditional asymmetric cryptography; transition complete | ASD/ACSC | Published | Guidance |
| 31 Dec 2030 | **US federal HVAs/high-impact systems — PQC key establishment** (EO 14412 / M-26-15); **covered federal contractors to comply with NIST PQC FIPS** (FAR rule directed) | White House / OMB | In force | Binding (federal) |
| 31 Dec 2030 | **NSS — equipment/services unable to support CNSA 2.0 phased out** (CNSSP 15, exceptions possible) | NSA / CNSSP 15 | In force | Binding (NSS) |
| 31 Dec 2030 | **NIST — quantum-vulnerable public-key algorithms deprecated** (all strengths) under NIST standards/guidelines (IR 8547) | NIST | Final | Standards schedule |
| 31 Dec 2030 | MAS (proposed) — all FIs: critical systems migrated | MAS | Proposed | — |
| 31 Dec 2030 | Spain — high-risk systems migrated (national roadmap) | Spain | Published | Guidance |
| 2031 | UK NCSC — highest-priority migrations complete | NCSC | Published | Guidance |
| End 2031 | Canada — high-priority systems migrated (TBS SPIN / ITSM.40.001) | TBS / CCCS | In force | Binding (GC) |
| 31 Dec 2031 | Singapore — CII migration complete | CSA | In force | Requirement (CII) |
| 31 Dec 2031 | **US federal HVAs/high-impact systems — PQC digital signatures** (EO 14412 / M-26-15) | White House / OMB | In force | Binding (federal) |
| 31 Dec 2031 | **NSS — CNSA 2.0 mandated for use** (CNSSP 15, unless otherwise noted) | NSA / CNSSP 15 | In force | Binding (NSS) |
| End 2031 | Germany (BSI) — classical-only key agreement not recommended generally | BSI | Published | Guidance |
| 31 Dec 2034 | MAS (proposed) — all FIs: all remaining systems migrated | MAS | Proposed | — |
| 2035 | NSM-10 goal — mitigate as much quantum risk as feasible | White House | In force | Policy goal |
| 2035 | UK NCSC — migration complete | NCSC | Published | Guidance |
| End 2035 | EU — medium-risk transitioned; low-risk as far as feasible | NIS Cooperation Group | In force | Coordinated recommendation |
| End 2035 | Canada — all remaining systems migrated | TBS / CCCS | In force | Binding (GC) |
| 2035 | Singapore — other organisations: migration complete (encouraged) | CSA | Published | Guidance |
| 2035 | Germany — near-complete migration (national guideline) | BSI/BMI/BMDS | Published | Guidance |
| 31 Dec 2035 | Spain — medium-risk (and low-risk where feasible) migrated | Spain | Published | Guidance |
| End 2035 | BSI — classical signatures end (TR-02102-1 v2026-01) | BSI | Published | Guidance |
| **After 2035** | **NIST — quantum-vulnerable public-key algorithms disallowed** under NIST standards and guidelines (IR 8547) | NIST | Final | Standards schedule |

## Notes and corrections to common misstatements
1. **IR 8547's day:** the CSRC page gives "October 2026"; 27 Oct 2026 is
   corroborated by multiple secondary sources (CSA research note 30 Oct 2026;
   appliedpqc). The table uses 27 Oct 2026 with that caveat.
2. **ECCG ACM v2.0 date:** secondary sources variously give April/May 2025;
   the table follows the May 2025 dating in the catalogue and flags the
   discrepancy. v3.0 (Dec 2026) is secondary-sourced only.
3. **FIPS 204/205 effective dates:** the standards are dated 13 Aug 2024;
   the Federal Register notice states effectiveness 14 Aug 2024. Both dates
   are shown; the difference is publication vs notice.
4. **15 Mar 2027 (Chrome):** the rule covers CA keys in the chain, not the
   site's own leaf key. Mozilla has announced a move away from P-256 with no
   hard date.
5. **2 Dec 2026 (NSA):** the advisory sets no new deadline and names no
   affected algorithm; CIRG and the joint ONCD/NSA/CISA statement assess no
   immediate, widespread threat. The urgency is NSS-specific.
6. **FIPS 206 / HQC 2027 dates are expectations, not commitments** — see the
   FIPS 206 conflict note in the catalogue.
