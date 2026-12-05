# PQC Algorithm Inventory — Pass 7.1 Workstream I

**Location:** `pqc/algorithm_inventory/`
**Files:** `algorithm_inventory.csv` (machine-readable, 31 rows) + this document
**Verification date:** 2026-12-04 (all live research done on this date)
**Scope:** Directive §3. Baseline Pass 7 files were not modified; this is a new workstream addition.

## What this inventory is

One row per algorithm, family, construct or explicitly out-of-scope technology, covering:

- **Quantum-vulnerable public-key cryptography** — RSA (signature and key encapsulation as separate rows), finite-field Diffie-Hellman, ECDH, MQV/ECMQV, DSA (legacy, verification-only), ECDSA, EdDSA (Ed25519/Ed448).
- **Standardised PQC** — ML-KEM (FIPS 203), ML-DSA (FIPS 204), SLH-DSA (FIPS 205), LMS/HSS and XMSS/XMSS^MT (SP 800-208).
- **Selected / in development** — FN-DSA (FIPS 206, in development) and HQC (FIPS 207 planned, selected 2025-03-11).
- **Not selected / broken** — Classic McEliece, BIKE (not selected, Round 4) and SIKE (broken 2022, withdrawn).
- **Additional signature candidates** — the nine NIST IR 8610 Round 3 candidates (UOV, MAYO, QR-UOV, SNOVA, SQIsign, FAEST, MQOM, SDitH) plus HAWK (withdrawn during Round 3).
- **Related primitives and constructs** — AES and SHA-2/SHA-3 (not public-key, not replaced by PQC), hybrid classical+PQC key exchange, and quantum key distribution (QKD, explicitly not PQC).

## Counts by status

| Status | Count | Algorithms |
|---|---|---|
| Final (standard published) | 15 | RSA-SIG, RSA-KEM, DH-FF, ECDH, MQV/ECMQV, DSA (verify-only), ECDSA, EdDSA, AES, SHA-2/SHA-3, ML-KEM, ML-DSA, SLH-DSA, LMS/HSS, XMSS/XMSS^MT |
| Selected for standardisation — standard in development, NOT final | 2 | FN-DSA (FIPS 206), HQC (FIPS 207 planned) |
| Under evaluation — NIST Additional Signatures Round 3, no selection made | 8 | UOV, MAYO, QR-UOV, SNOVA, SQIsign, FAEST, MQOM, SDitH |
| Not selected by NIST (Round 4) | 2 | Classic McEliece, BIKE |
| Broken and withdrawn | 1 | SIKE |
| Withdrawn during Round 3 | 1 | HAWK |
| RFC 10024 (Standards Track, Aug 2026; formerly draft-ietf-tls-ecdhe-mlkem) | 1 | Hybrid classical+PQC key exchange |
| Not applicable — outside the NIST PQC process | 1 | QKD |
| **Total** | **31** | |

## Function distinctions (read before using this inventory)

- **Key encapsulation (KEM) ≠ encryption.** ML-KEM and HQC establish a shared secret over a public channel. They do **not** encrypt data. The shared secret is used to derive a symmetric key, and AES (or another approved symmetric cipher) encrypts the data. Do not describe a KEM as a replacement for AES.
- **Key establishment ≠ digital signature.** ECDH/DH/RSA-KEM establish keys; ECDSA/EdDSA/RSA-signatures authenticate and prove origin. ML-KEM replaces the first group; ML-DSA/SLH-DSA/FN-DSA replace the second. The two functions migrate on different timelines and through different infrastructure (TLS key exchange vs PKI/certificates).
- **PQC ≠ QKD.** Post-quantum cryptography is classical mathematics that runs on ordinary computers and is standardised by NIST. Quantum key distribution is physics-based key distribution over dedicated quantum hardware. QKD is not a NIST PQC standard, does not provide authentication or digital signatures, and is not a migration option for PKI, TLS certificates or code signing. It is inventoried here (ALG-NQ-01) only so the distinction is on the record.

## Key timeline facts (verified live 2026-12-04)

- **FIPS 203 (ML-KEM), FIPS 204 (ML-DSA), FIPS 205 (SLH-DSA): final, 13 August 2024** (effective 14 August 2024).
- **FN-DSA / FIPS 206: selected, in development, not final.** NIST IR 8547 (final, October 2026) confirms the Falcon-derived FIPS is still in development; no public draft was listed on the NIST site as of 2026-11-04. Some secondary sources report a draft submitted for approval on 2025-08-28 — that is **not** verified against a primary source and is flagged as such in the CSV.
- **HQC: selected 11 March 2025** (NIST IR 8545) as the code-based backup KEM to ML-KEM. FIPS 207 is planned; NIST expected a draft standard in about a year (~early 2026) and a final standard in ~2027 — an expectation, not a commitment. No public draft had appeared as of 30 Nov 2026, so the draft expectation has already slipped.
- **NIST IR 8547 (final, 27 October 2026)** deprecates all quantum-vulnerable public-key algorithms **after 2030** at every approved strength and disallows them under NIST standards and guidelines **after 2035**. It also aligns with Executive Order 14412 (22 June 2026) and OMB Memorandum M-26-15 (24 June 2026): federal high-value assets / high-impact systems move to PQC key establishment by 31 December 2030 and to PQC digital signatures by 31 December 2031.
- **CNSA 2.0 (NSA FAQ v2.2, October 2026):** ML-KEM-1024 and ML-DSA-87 for all classification levels; AES-256; SHA-384/512; LMS/XMSS (single-tree only) for firmware/software signing. SLH-DSA is **not** approved for any NSS use; FN-DSA will not be added; HashML-DSA is not permitted; HSS/XMSS^MT are not allowed. Dates: CNSA 2.0 required in new NSS acquisitions from 1 January 2027; equipment that cannot support it phased out by 31 December 2030; CNSA 2.0 mandated by 31 December 2031.
- **SP 800-227** (Recommendations for Key-Encapsulation Mechanisms) is **final, 18 September 2025**. It recommends ML-KEM-768 as the default parameter set context (per NIST IR 8547 final) and requires ephemeral KEM key pairs to be single-use.
- **Additional signatures:** NIST IR 8610 (14 May 2026) advanced nine candidates to Round 3. No selection has been made; no standardisation date has been announced; a further round is likely before any multivariate scheme is standardised.
- **FIPS 186-5** (Digital Signature Standard, final 3 February 2023) approves RSA, ECDSA and EdDSA for signing; DSA is retained for verification of existing signatures only.

## How to use this file

- `algorithm_id` is the stable key. Asset inventory rows reference it (`asset_inventory_schema.json`, field `algorithm_id`); taxonomy rows cite it in `related_algorithm_ids`.
- `verification_status` is per-row: `VERIFIED-PRIMARY` (NIST/CSRC/Federal Register source), `VERIFIED-SECONDARY` (consistent secondary reporting), `PARTIAL` (some field not verified — see the row text), `UNVERIFIED` (not checked live — see the row text).
- `standard_status` is the exact status. Drafts and selected algorithms are never presented as final standards.

## Assumptions, uncertainties and open items

1. **FN-DSA draft-submission date (2025-08-28)** is reported by multiple secondary sources but could not be confirmed against a NIST primary source in this pass; the CSV records both the claim and the gap. Re-check the NIST CSRC PQC project page before citing a draft date.
2. **Hybrid TLS RFC number — RESOLVED in the Pass 7.1 assembly
   (2026-12-04).** The IETF draft `draft-ietf-tls-ecdhe-mlkem` was
   published as **RFC 10024, Standards Track, August 2026**
   ("Post-Quantum Traditional (PQ/T) Hybrid Key Agreement Mechanisms
   for TLS 1.3"), verified live against the RFC Editor info page.
   The inventory row ALG-HY-01 now cites RFC 10024; the draft
   lineage is corroborated by two independent secondary sources
   (the RFC text itself does not name the draft).
3. **HAWK withdrawal:** reported by secondary sources as withdrawn by its team during Round 3 (2026) after a key-recovery attack; exact date not verified against a primary source.
4. **Classic McEliece ISO standardisation** ("in progress at ISO") is secondary-source reporting only; not live-verified.
5. **Key/signature sizes** for ML-KEM, ML-DSA and SLH-DSA are taken from the FIPS 203/204/205 parameter tables as reproduced by multiple secondary sources (they agree with each other). FN-DSA and HQC sizes are planning figures from the Falcon round-3 submission and the HQC specification of 2026-10-12 respectively, and may change in the final standards.
6. **SP 800-56A Rev. 3 (April 2018), SP 800-56B Rev. 2 (March 2019), SP 800-56C Rev. 2 (August 2020)** dates are from secondary sources (including a NIST CSRC presentation). They were not re-verified against the CSRC publication pages in this pass; the rows are marked VERIFIED-SECONDARY.
7. **ETSI/ITU-T QKD standards** were not live-verified; the QKD row records that explicitly.
8. **ML-KEM-768 as "recommended default"** is per NIST IR 8547 final as reported by secondary analysis; the primary document should be consulted for the exact wording before it is quoted in client-facing material.

## Sources (URLs copied verbatim from browser.search results, 2026-12-04)

- Federal Register, FIPS 203/204/205 issuance: https://www.govinfo.gov/content/pkg/FR-2024-08-14/html/2024-17956.htm
- Federal Register, FIPS 186-5 issuance: https://www.govinfo.gov/content/pkg/FR-2023-02-03/html/2023-02273.htm
- NIST, FIPS 186-5 / SP 800-186 release: https://csrc.nist.gov/News/2023/nist-releases-fips-186-5-and-sp-800-186
- NIST IR 8547 (final, October 2026), PDF: https://nvlpubs.nist.gov/nistpubs/ir/2026/NIST.IR.8547.pdf
- NIST IR 8547, DOI: https://doi.org/10.6028/NIST.IR.8547
- NIST, HQC selection announcement (11 March 2025): https://www.nist.gov/news-events/news/2025/03/nist-selects-hqc-fifth-algorithm-post-quantum-encryption
- NIST CSRC, HQC as 4th-round selection: https://CSRC.NIST.gov/news/2025/hqc-announced-as-a-4th-round-selection
- NIST, SP 800-227 final publication (18 September 2025): https://www.nist.gov/news-events/news/2025/09/recommendations-key-encapsulation-mechanisms-nist-publishes-sp-800-227
- NIST, SP 800-227 publication page: https://www.nist.gov/publications/nist-special-publication-800-227-recommendations-key-encapsulation-mechanisms
- NIST IR 8547 final, changes from the draft: https://postquantum.com/security-pqc/nist-ir-8547-final/
- FIPS 206 (FN-DSA) status: https://www.quantumsecuritydefence.com/insights/fips-206-fn-dsa/ ; https://www.encryptionconsulting.com/education-center/fn-dsa-fips-206/ ; https://www.pqaudit.org/algorithms/fn-dsa/
- SP 800-56 series: https://fieldguide.lamarrlabs.com/NIST-SP-800-56-Series-(Key-Establishment)
- SP 800-208 (LMS/XMSS): https://fieldguide.lamarrlabs.com/NIST-SP-800-208 ; https://www.pqaudit.org/algorithms/xmss/
- FIPS 203/204/205 parameter sizes: https://jacar.es/en/fips-203-204-205-explained-ml-kem-ml-dsa-slh-dsa/ ; https://www.postquantumfield.com/blog/pqc-algorithm-reference/
- Additional signatures, Round 3 (NIST IR 8610): https://www.contentlora.com/wiki/nist-additional-post-quantum-signatures
- Code-based candidates, SIKE, Round 4: https://entangledfuture.com/post-quantum-cryptography/algorithms/ ; https://en.wikipedia.org/wiki/NIST_Post-Quantum_Cryptography_Standardization
- CNSA 2.0 (FAQ v2.2, October 2026): https://www.pqctoday.com/learn/compliance-strategy ; https://www.pqctoday.com/learn/government-defense-pqc
- Hybrid TLS (IESG approval): https://mailarchive.ietf.org/arch/msg/ietf-announce/geN8_jv5V8xBh8dTbWqQzDvD4sE/
- HQC-KEM for TLS 1.3 (IETF draft): https://www.ietf.org/archive/id/draft-preussmattsson-tls-hqckem-02.html
