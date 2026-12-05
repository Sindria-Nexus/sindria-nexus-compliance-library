# European Union — PQC regulatory sources

**Status date:** 4 December 2026. Verification method per item is given in
`../standards/source_catalogue.csv`.

## 1. The PQC layer is a recommendation, not law

| Instrument | Date | Status | Content |
|---|---|---|---|
| Commission Recommendation (EU) 2024/1101 | 11 Apr 2024 | In force (soft law) | Asked Member States to coordinate PQC transition; tasked the NIS Cooperation Group with a PQC workstream. Creates no enforceable obligation on its own. |
| NIS Cooperation Group — Coordinated Implementation Roadmap for the Transition to PQC | 23 Jun 2025 (document dated 11 Jun 2025) | Coordinated recommendation | Milestones: start transition — national roadmaps, First Steps, pilots — by **end 2026**; high-risk use cases by **end 2030** (quantum-vulnerable public-key mechanisms not used stand-alone after 2030); medium-risk by **end 2035**, low-risk as far as feasible. FAQ after Aug–Sep 2025 survey (dated Apr 2026 per secondaries — verify). Second deliverable in preparation. |

Primary source: https://digital-strategy.ec.europa.eu/en/policies/post-quantum-cryptography

## 2. General cybersecurity law — the rails PQC runs on (NOT PQC mandates)

| Instrument | Status | PQC content |
|---|---|---|
| NIS2, Directive (EU) 2022/2555 | In force (transposition deadline 17 Oct 2024) | **No explicit PQC requirement, no PQC date.** Requires cryptography policies/procedures and state-of-the-art measures (Art. 21(2)(h)). PQC enters through that general duty once authorities treat quantum as a material threat. |
| DORA, Regulation (EU) 2022/2554 | In force since 17 Jan 2025 | **No explicit PQC requirement, no PQC date.** Financial entities must keep encryption policy updated "on the basis of developments in cryptanalysis" (RTS (EU) 2024/1774) and maintain a certificate register. |
| Cyber Resilience Act, Regulation (EU) 2024/2847 | In force 10 Dec 2024; main obligations apply from 11 Dec 2027 (EUR-Lex primary, verified Pass 7.2) | No PQC algorithm mandate. Relevant as the crypto-agility/upgradability hook for products with service life beyond 2030. |

**Proposed, not adopted:** COM(2026) 13 (20 Jan 2026) would amend NIS2 to add
Art. 7(2)(k), requiring national cybersecurity strategies to include PQC
transition policy. Do not cite as law.

## 3. Proposed legislation — EU Quantum Act, COM(2026) 965 (25 Nov 2026)

**Proposed, not law** (ordinary legislative procedure; Parliament and Council
must agree a text). Art. 21 would require NIS2-covered public administrations
to buy only products supporting PQC and crypto-agility in procurements started
6+ months after entry into force (documented migration-plan exception where no
suitable product exists). It would also require Member States to deliver
roadmap commitments, report preparedness annually, and would let the
Commission later make milestones binding. Do not cite as binding.

## 4. Certification and agency guidance

- **ECCG Agreed Cryptographic Mechanisms** (ENISA-supported): v2.0 (May 2025)
  first included PQC (FrodoKEM, ML-KEM, ML-DSA, SLH-DSA). v3.0 (Dec 2026,
  secondary-sourced) lists ML-KEM and FrodoKEM for key establishment and
  ML-DSA, SLH-DSA, XMSS, LMS for signatures. ENISA recommends PQ/T hybrids
  where possible. v3.0 details not verified against a primary ENISA source.
- **ENISA studies** (2021 state/mitigation study; 2022 integration study):
  ENISA supports the EU PQC work; it does not set national algorithm rules.
- **G7 Cybersecurity Working Group call to action** (3 Sep 2026, ANSSI-chaired,
  EU Commission/ENISA supported): joint statement, no date of its own; warns
  delaying organisations "may lose competitive advantage or may be excluded
  from contracting opportunities, including public procurement".

## 5. National implementation (Member State examples)

- **Spain:** national roadmap published 19 Nov 2026 — initial crypto
  inventory before 31 May 2027; high-risk by 31 Dec 2030; medium-risk (and
  low-risk where feasible) by 31 Dec 2035. Creates no legal obligation by itself.
- **Germany:** BSI TR-02102-1 v2026-01 (recommendation with end dates:
  classical-only key agreement not recommended after end-2031, end-2030 for
  very high protection needs; classical signatures until end-2035; hybrid
  strongly recommended). National PQC guideline (BSI/BMI/BMDS, 12 Oct 2026):
  inventory by end-2026, high-risk quantum-safe by 2030, near-complete by
  2035. NIS2-regulated entities must keep cryptography state-of-the-art under
  Sec. 30 BSIG.
- **France:** ANSSI hybrid-first, phased transition (position paper 4 Jan
  2022; follow-up 11 Oct 2023). PQC obligations for products entering
  qualification from 2027; buying non-PQC products unreasonable after 2030.
  State ministries: inventory by end-2026, components identified by end-2027,
  PQC on Diffusion Restreinte systems before end-2030.
- **Netherlands:** cabinet National Quantum Strategy (Oct 2026) with a dated
  central-government timetable — quantum risk in each organisation's risk
  management by end-2026, mature crypto asset management by end-2027,
  high-risk systems migrated by 2030. (Secondary-sourced; verify against the
  Dutch government publication before citing.)
- **Finland:** Traficom (National Cyber Security Centre) PQC transition guide
  reproducing the EU roadmap; quantum-safe algorithms added to national
  cryptographic criteria 9 Oct 2024. (Secondary-sourced.)
- **Ireland:** National Cyber Security Strategy 2030 (Oct 2026) says the NCSC
  will deliver a national roadmap setting deadlines for public services and
  critical infrastructure; framework for government departments due Q1 2027.
  No PQC requirement yet.

## 6. What the EU does NOT require (as of 4 Dec 2026)
- No directly applicable PQC obligation on private companies from the roadmap
  itself; obligations arrive via Member State implementation, NIS2/DORA
  general duties, procurement, and certification.
- No EU-level PQC algorithm mandate; the roadmap sets no algorithms (the
  ECCG ACM does that for EUCC certification).
- The Quantum Act and the NIS2 amendment are proposals, not law.

## 7. Sources
`../standards/source_catalogue.csv` (rows EU-*, G7-*, DE-*, FR-*).
Primary: EC PQC policy page. Secondary: NIS Cooperation Group roadmap text,
postquantum.com, qunoq.com, pqc-security.org, pitch.law, Lexology.
