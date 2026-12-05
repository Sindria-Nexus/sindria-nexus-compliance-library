# International bodies — PQC regulatory sources

**Status date:** 4 December 2026. Verification method per item is given in
`../standards/source_catalogue.csv`.

## 1. ISO/IEC JTC 1/SC 27 (information security, cybersecurity and privacy protection)

**Role:** the international home for cryptographic standards; tends to adopt
or align with NIST output, easing global procurement. Work runs through
Working Group 2 (Cryptography and security mechanisms).

| Item | Status | Content |
|---|---|---|
| Standing Document 8 (SD8) on PQC | Active work item (as of Apr 2026) | International consensus reference tracking algorithm evaluations, implementation guidance and interoperability. |
| ISO/IEC 18033-2 amendment (PQC KEMs) | DIS ballot stage early 2025; Classic McEliece reported standardised Jun 2026 | Adds three KEMs at once — ML-KEM, FrodoKEM, Classic McEliece — broader than NIST's single primary KEM. **Full amendment publication status NOT confirmed against an ISO source — do not cite as a published International Standard.** |
| ISO/IEC 14888-4:2024 | Final (International Standard), Jun 2024 | Stateful hash-based signature mechanisms (XMSS/LMS). Secondary-sourced; primary ISO page not fetched. |
| ISO/IEC 11770 (key management) | In progress (per secondary sources) | Hybrid KEM guidance expected. Not verified in this pass. |
| JWG 7 on Quantum Technologies | Active | Recommends actions on quantum-safe cryptography across ISO/IEC. |

**Source (secondary):** https://fieldguide.lamarrlabs.com/ISO-IEC-18033,
https://quantumsequrity.com/blog/iso-iec-pqc-standards

## 2. ETSI (European Telecommunications Standards Institute) — TC CYBER / QSC WG

ETSI is a recognised European Standards Organisation (Regulation (EU)
1025/2012). Its quantum-safe work sits in TC CYBER's QSC Working Group and
focuses on migration strategy, hybrid key exchange and crypto-agility — not
algorithm design. Technical Reports (TR) are informational; Technical
Specifications (TS) are normative.

| Document | Date | Content |
|---|---|---|
| TR 103 619 v1.1.1 | Jul 2020 | Migration strategies and recommendations to quantum-safe schemes (HNDL, Mosca inequality, pure/hybrid/QKD strategies, protocol guidance). Pre-dates NIST finals — algorithm names are pre-standardisation. |
| TS 103 744 v1.2.1 | Mar 2025 | Quantum-safe hybrid key establishment (authenticated); aligned with IETF TLS hybrid design; PQ KEM restricted to ML-KEM per secondary analysis. |
| TS 119 312 | v1.4.1 Aug 2022; v2.1.1 current per secondaries | Algorithm registry for EU qualified electronic signatures / trust services (eIDAS). v2.1.1 reportedly recommends ML-DSA, SLH-DSA (levels 3/5), RSA-PSS. v2.1.1 date not verified. |
| TR 103 966 | Oct 2024 | Hybrid-scheme deployment considerations. |
| TR 103 949 | May 2023 | QSC migration — C-ITS use case. |
| TS 104 015 v1.1.1 | Feb/Mar 2025 | Covercrypt efficient quantum-safe hybrid key exchanges with hidden access policies. Not separately verified. |

ETSI co-runs the annual ETSI/IQC Quantum-Safe Cryptography conference
(2026: 16–18 Jun 2026, Ottawa). ETSI's hybrid/crypto-agility stance aligns
with the conservative European regulators (BSI, ANSSI).

**Sources (secondary):** https://quantumsequrity.com/blog/etsi-tr-103-619,
https://www.qhquantumdoc.com/pqc/etsi.html,
https://quantumsecuritydefence.com/insights/etsi-quantum-safe-cryptography-standards-europe/

## 3. IETF (Internet Engineering Task Force)

The IETF weaves PQC into protocols (TLS, X.509/CMS, IKEv2, SSH). Hash-based
signatures are already RFCs; most lattice protocol work is still
Internet-Draft stage.

| Document | Status | Content |
|---|---|---|
| RFC 10024 | Standards Track, Aug 2026 | PQ/T hybrid key agreement for TLS 1.3: X25519MLKEM768 (recommended), SecP256r1MLKEM768, SecP384r1MLKEM1024. Referenced by NSA PP-26-4956. Verified via RFC Editor text. |
| RFC 9954 | Informational, Jul 2026 | "Hybrid Key Exchange in TLS 1.3" — PQ/T hybrid key-exchange framework (cited by RFC 10024). Verified live against the RFC Editor info page, 2026-12-04. |
| RFC 9794 | Informational, Jun 2025 | "Terminology for Post-Quantum Traditional Hybrid Schemes" — PQ/T hybrid terminology (cited by RFC 10024). Verified live against the RFC Editor info page, 2026-12-04. |
| RFC 9881 | Oct 2025 | X.509 algorithm identifiers for ML-DSA. Secondary-sourced. |
| RFC 9909 | Dec 2025 | X.509 algorithm identifiers for SLH-DSA. Secondary-sourced. |
| RFC 8391 | May 2018 | XMSS (IRTF CFRG); underlying spec profiled by SP 800-208. |
| RFC 8554 | Apr 2019 | LMS/HSS (IRTF CFRG); underlying spec profiled by SP 800-208. |

**Sources:** https://www.rfc-editor.org/rfc/rfc10024.pdf (primary-search);
https://csrc.nist.gov/Projects/Stateful-Hash-Based-Signatures (RFC 8391/8554);
https://nhimg.org/pq-signatures-ml-dsa-slh-dsa-guide (RFC 9881/9909).

## 4. ITU-T (Study Group 17 — Security)

- **Rec. ITU-T X.509 | ISO/IEC 9594-8, Edition 9 (Oct 2019):** added
  alternative-public-key / alternative-signature / alternative-signature-
  algorithm extensions enabling hybrid PKI certificates and migration to
  quantum-safe algorithms. ITU-T standardises **no PQC algorithm itself** —
  it provides the PKI migration vehicle.
- **SG17 work programme (2025–2028 study period):** includes quantum-based
  security; SG17 is the liaison point with IETF LAMPS/IPSECME and ETSI TC
  CYBER WG QSC on quantum-safe PKI (liaison statement Sep 2017).
- **QKD is separate:** ITU-T SG13/SG17 quantum key distribution networking
  work is a different technology from PQC and must not be conflated with it.
- **No single dated ITU-T PQC recommendation** was identified in this pass;
  SG17's PQC output is guidance and PKI extensions, not algorithm standards.

**Sources (primary-search):** https://www.ietf.org/lib/dt/documents/LIAISON/liaison-2017-09-13-itu-t-sg-17-ipsecme-lamps-ls-on-itu-t-sg17-work-on-quantum-safe-pki-attachment-1.pdf ;
ITU Kaleidoscope 2024 keynote (SG17 chair).

## 5. 3GPP (SA3 — Security and Privacy)

Normative PQC in 3GPP is **still in the study/roadmap phase**; no body has
mandated PQC for mobile networks.

| Item | Status | Content |
|---|---|---|
| TR 33.938 | Technical report | Cryptographic inventory of 5G (standalone); splits symmetric vs asymmetric use. |
| TR 33.703 v20.0.1 | Study, Rel-20 | Transitioning to PQC in 3GPP; generation-agnostic (5G/5G-Advanced/6G). Headline asymmetric target: SUCI/ECIES (TS 33.501 Profiles A/B — Curve25519/P-256), Shor-vulnerable; no normative PQC SUCI replacement yet. |
| TS 35.240–35.248 | Rel-20 | 256-bit algorithm sets (256-NEA4/5, 256-NIA4/5, 256-NCA4/5). **Symmetric key-size measures against Grover — NOT PQC replacements.** |
| GSMA PQ.03 | Guidance | Post-quantum guidelines for telecom use cases (PQTN taskforce); a trigger for SA3 work. Date not verified. |

Most 3GPP crypto (TLS, IKEv2, JOSE, COSE, PKI) is defined elsewhere
(principally IETF); SA3 adopts and profiles PQC-capable versions as they
mature rather than inventing its own.

**Source (primary-search):** https://www.3gpp.org/technologies/pqc-sa3

## 6. Cross-body notes
- **NIST selects; IETF embeds; ISO/IEC and ITU-T carry into the
  international system; ETSI leads migration guidance.** No single body owns
  the transition.
- **Maturity rule:** a published FIPS or RFC is stable; an Internet-Draft,
  technical report or DIS ballot can still change. Anchor migrations on
  stable documents.
- **GSMA Post-Quantum Telco Network (PQTN) taskforce:** industry coordination
  (impact assessment, inventory, migration guidance), aligned with NIST
  algorithms and IETF protocols.

## 7. Sources
`../standards/source_catalogue.csv` (rows ISO-*, ETSI-*, IETF-*, ITU-*,
GPP-*, GSMA-*).
