# United States — PQC regulatory sources

**Status date:** 4 December 2026. Verification method per item is given in
`../standards/source_catalogue.csv`. "Primary-live" = primary page read live
on 4 Dec 2026. "Secondary-corroborated" = multiple independent secondary
sources agree; primary document not fetched live in this pass.

## 1. Algorithm standards (NIST)

| Instrument | Status | Key content |
|---|---|---|
| FIPS 203 (ML-KEM) | Final, 13 Aug 2024 | KEM standard; ML-KEM-512/768/1024; ML-KEM-768 recommended default. Primary-live. |
| FIPS 204 (ML-DSA) | Final, 13 Aug 2024 | Signature standard; ML-DSA-44/65/87. Primary-search (Federal Register notice). |
| FIPS 205 (SLH-DSA) | Final, 13 Aug 2024 | Hash-based signatures; 12 parameter sets. Primary-search. |
| FIPS 206 (FN-DSA) | Draft, not final | FALCON-derived; see conflict note below. Primary-live (NIST PQC page). |
| HQC | Selected 11 Mar 2025 | Code-based backup KEM; standard pending; no public draft located as of 30 Nov 2026. |
| SP 800-227 | Final, 18 Sep 2025 | KEM framework; hybrid/multi-algorithm KEMs; RS1–RS5. Primary-search. |
| SP 800-208 | Final, 30 Oct 2020 | Stateful hash-based signatures LMS/XMSS (stateful — hardware-bound). Primary-search. |
| SP 800-56A/B/C | Final (2018/2019/2020) | Classical key establishment (quantum-vulnerable) and key derivation. Primary-search. |
| SP 800-57 Pt 1 Rev. 5 | Final, May 2020 | Key management. Rev. 6 is draft only (IPD 5 Dec 2025). Primary-search. |
| SP 800-131A Rev. 2 | Final, 21 Mar 2019 | Algorithm/key-length transitions. Rev. 3 is draft only (IPD 21 Oct 2024). Primary-search. |
| FIPS 140-3 | Final (Mar 2019) | CMVP validation standard; FIPS 140-2 certs moved to Historical 21 Sep 2026. Primary-search. |
| NIST IR 8547 | Final, Oct 2026 (27 Oct per secondaries) | Quantum-vulnerable public-key algorithms deprecated after 2030, disallowed after 2035, at all strengths. Primary-live. |
| NIST IR 8545 | Final, 11 Mar 2025 | Fourth-round report; HQC selection rationale. Secondary-corroborated. |
| NIST NCCoE Migration to PQC | Ongoing project | Demonstrations, crypto discovery, migration guidance. Primary-live. |

### FIPS 206 conflict (recorded, not resolved)
Some secondary sources report the initial public draft was submitted for
approval on 28 Aug 2025 (final expected late 2026 / early 2027). Others,
reviewing the NIST site in Nov 2026, report no public draft listed. The NIST
PQC project page read live 4 Dec 2026 states only that Falcon "was selected
for ongoing standardization; that process is underway". **Status: draft;
whether an initial public draft has been published is UNRESOLVED.**

## 2. National Security Systems — NSA / CNSSP 15

**CNSA 2.0 FAQ v2.2 (Oct 2026) — PARTIALLY VERIFIED** (primary document not
fetched live; 3+ independent secondary summaries agree):
- ML-KEM-1024 (FIPS 203) for key establishment; ML-DSA-87 (FIPS 204) for
  signatures; AES-256; SHA-384/512; LMS/XMSS per SP 800-208 for
  software/firmware signing only.
- **SLH-DSA is NOT part of CNSA 2.0 and is not approved for any NSS use.**
- Dates (CNSSP 15 as stated in the FAQ): CNSA 2.0 required in all new NSS
  acquisitions from **1 Jan 2027**; equipment/services unable to support CNSA
  2.0 phased out by **31 Dec 2030** (exceptions possible); CNSA 2.0 mandated
  for use by **31 Dec 2031** unless otherwise noted.
- Applies to NSS only. Hybrids NOT required for NSS.

**NSA Advisory PP-26-4956, "Immediate Actions to Push Toward Post-Quantum"
(2 Dec 2026) — VERIFIED LIVE** (NSA press release read live 4 Dec 2026;
advisory PDF: https://media.defense.gov/2026/Dec/01/2004039413/-1/-1/0/CSA_Immediate_Actions_Push_Toward_PQC.PDF):
advises NSS owners/operators/vendors to immediately accelerate PQC transition,
citing frontier-SI-company disclosures and harvest-now-decrypt-later
collection. Six actions: inventory; TLS 1.3 with approved PQ profiles
(hybrids per IETF RFC 10024); stand up PQ CAs/roots of trust; reissue certs
and re-sign code; apply vendor updates; contain what cannot be fixed. **Sets
no new deadline and names no affected algorithm.** The ONCD/NSA/CISA joint
statement the same day assessed the advances "do not present an immediate and
widespread threat" — the difference from the NSA advisory is audience and
risk posture, not a dispute about the attack's practicality.

## 3. Federal civilian — directives and statute

| Instrument | Date | Content |
|---|---|---|
| NSM-10 | 4 May 2022 | Presidential directive; goal to mitigate as much quantum risk as feasible by 2035. In force. |
| OMB M-23-02 | 18 Nov 2022 | Annual prioritised crypto inventories from 4 May 2023 until 2035. Reported as functionally superseded by M-26-15 — verify before asserting. |
| Quantum Computing Cybersecurity Preparedness Act (P.L. 117-260) | 21 Dec 2022 | Statute codifying inventory/migration-planning duties. |
| EO 14412 | 22 Jun 2026 | HVAs/high-impact systems: PQC key establishment by 31 Dec 2030; PQC signatures by 31 Dec 2031. FAR proposed rule due ~19 Dec 2026 (contractors to meet PQC FIPS by 31 Dec 2030). CISA CBOM minimum elements due ~19 Mar 2027. Primary-live (primary text read live 4 Dec 2026; govinfo DCPD-202600417; White House page). |
| OMB M-26-15 | 24 Jun 2026 | Implements EO 14412; agency plans within 120 days (~22 Oct 2026); five-phase programme to 2035; excludes NSS. Primary-live (primary PDF read live 4 Dec 2026 in Pass 7.2 Phase 2; previously secondary-corroborated). |
| CISA/NSA/NIST Quantum-Readiness factsheet | 21 Aug 2023 | Non-binding guidance; roadmaps, inventory, vendor engagement. No deadline. |
| CISA PQC Initiative | 6 Jul 2022 | Coordination hub, not a regulation. |

## 4. What the US does NOT require (as of 4 Dec 2026)
- No PQC mandate on the private sector generally; obligations flow through
  federal procurement (FAR rule pending), NSS acquisition, and sector
  regulators — not a blanket statutory PQC duty on all companies.
- No requirement to replace symmetric encryption (AES-256 remains approved).
- No FIPS 206 / HQC deployment obligation — neither is final.

## 5. Sources
Full citations, URLs and verification methods: `../standards/source_catalogue.csv`
(rows NIST-*, NSA-*, US-*). Primary pages read live: NIST PQC project page,
IR 8547 CSRC page, NSA press release (2 Dec 2026 advisory).
