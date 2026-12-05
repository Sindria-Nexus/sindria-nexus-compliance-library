# PQC Regulatory Crosswalk — Methodology

> **NOT YET ATTORNEY-REVIEWED. NOT YET EXPERT-REVIEWED.** This is a research
> crosswalk, not legal advice and not a compliance certification. Every row
> carries reviewer status `Unreviewed - expert review required`.

- **Workstream:** Pass 7.1, Workstream X (Crosswalk Integration, Hybrid Crypto, Evidence)
- **Dataset:** `pqc-crosswalk.csv` — 100 mapping rows (PQC-X001…PQC-X100), separate
  dataset under `pqc/crosswalk/`; it does **not** modify the Pass 7 primary
  crosswalk, its 8 framework CSVs, graph files, or any existing dataset.
- **Verification date:** 2026-12-04 (all live research for this pass was done on
  this date; `last_verified_date` is 2026-12-04 on every row).
- **Status of sources:** every URL in the CSV was copied verbatim from a
  `browser.search` / `browser.open` result obtained on 2026-12-04, or from a
  file read in the Pass 7 baseline. No URL, date, control identifier or
  requirement was invented.

## 1. What this crosswalk is

The crosswalk maps **PQC-side source requirements** (NIST PQC standards and
transition guidance, NSA CNSA 2.0, EO 14412 / OMB M-26-15, and IETF/NIST
hybrid-cryptography specifications) to **destination controls** in ten
frameworks that do not themselves standardise PQC:

| Destination framework | Edition used | Rows |
|---|---|---|
| ISO/IEC 27001:2022 | 2022 | 17 |
| ISO/IEC 27002:2022 | 2022 | 4 |
| ISO/IEC 42001:2023 | 2023 | 7 |
| NIST CSF 2.0 (CSWP 29) | 26 Feb 2024 | 12 |
| NIST SP 800-53 Rev. 5 | Sep 2020 (upd. Dec 2020; Release 5.2.0 Aug 2025 noted, not used) | 28 |
| NIST SP 800-37 Rev. 2 (RMF) | Dec 2018 | 6 |
| NIST SP 800-161 Rev. 1 Update 1 | 1 Nov 2024 | 7 |
| GDPR (Regulation (EU) 2016/679) | applicable 25 May 2018 | 6 |
| NIS2 (Directive (EU) 2022/2555) | adopted 14 Dec 2022, in force 16 Jan 2023 | 7 |
| DORA (Regulation (EU) 2022/2554) + RTS (EU) 2024/1774 | applied 17 Jan 2025; RTS adopted 13 Mar 2024 | 6 |

Direction matters: the **source** is the PQC requirement; the **destination**
is the framework control it relates to. The crosswalk therefore answers "where
does this PQC requirement land inside each framework?" — not "which framework
requires PQC?" (almost none does; see §5 and `CROSS_FRAMEWORK_ANALYSIS.md`).

## 2. Relationship types (fixed vocabulary, per directive)

| Relationship | Meaning in this dataset |
|---|---|
| Direct requirement | The destination control, read with its binding instrument, **directly requires** the source item. Used only where the source instrument itself binds the in-scope population (CNSA 2.0 for NSS; EO 14412 / OMB M-26-15 for federal agencies/contractors). 9 rows. |
| Explicit recommendation | The source is explicitly recommended by an authoritative source for the destination. **Not used in this pass** — no destination framework explicitly recommends a PQC algorithm, and no row was forced into this class. |
| Indirect control relationship | The destination control requires cryptography (or a related outcome) generally; the PQC source is one compliant way to satisfy it under quantum risk. The destination does **not** name the source. 48 rows. |
| Technical dependency | The destination control governs a mechanism (key establishment, certificates, transmission protection) that technically depends on the PQC source to remain effective against a quantum adversary. 10 rows. |
| Interpretive relationship | The link is this workstream's reasoned reading (e.g. extending an AI risk assessment or a supply-chain control to quantum risk). The destination says nothing about PQC. 26 rows. |
| Research hypothesis | The source is a draft or in-development item (IKEv2 ML-KEM draft, FIPS 206, HQC) whose final form is unknown; the row states what the relationship **would** be if finalised as specified. 7 rows. |
| Not applicable | **Not used in this pass** — rows with no relationship were omitted rather than recorded as Not applicable. A future extension may add explicit N/A rows for completeness. |

**Hard rule applied throughout:** a general cybersecurity obligation is never
presented as an explicit legal requirement to deploy a particular PQC
algorithm unless the authoritative source actually says so. Where the source
does say so, the applicability column states the exact bound population (NSS;
federal HVAs/high-impact systems; federal contractors via FAR rulemaking).

## 3. Confidence

| Confidence | Definition used |
|---|---|
| High | The source text (or an authoritative page) was read live in this pass and the destination provision's wording was verified from the official text or a verbatim quotation of it (EUR-Lex text for NIS2/GDPR/DORA Art. 9; RFC Editor text for RFCs; NIST CSRC pages). |
| Medium | The source was verified live, but the destination control's exact text was verified only via published control listings/secondary sources (ISO 27001/27002 — paywalled standards; CSF 2.0 subcategory text quoted in secondary listings; SP 800-53 control names from catalogues). |
| Low | Interpretive or hypothesis rows; or a destination identifier whose title was not re-verified live in this pass (flagged in the row text, e.g. SP 800-53 CM-8, GDPR Art. 25(1)). |

Counts: High 18, Medium 52, Low 30 (of 100).

## 4. PQC control taxonomy (PQC-C01…PQC-C32)

The category IDs are the canonical PQC control taxonomy defined by the
Pass 7.1 control-taxonomy workstream in
`pqc/control_taxonomy/control_taxonomy.csv` (with full risk descriptions in
`pqc/control_taxonomy/CONTROL_TAXONOMY.md`). This crosswalk was first built
against a provisional reading of the IDs; on 2026-12-04 the canonical
taxonomy landed and **every row in `pqc-crosswalk.csv` and
`evidence_catalogue.csv` was remapped to it** (remap script
`/tmp/remap_pqc.py`, CSVs regenerated and re-validated the same day). The
table below reproduces the canonical category names verbatim.

| ID | Category | ID | Category |
|---|---|---|---|
| PQC-C01 | Cryptographic asset discovery and inventory | PQC-C17 | Hardware security modules |
| PQC-C02 | Dependency mapping | PQC-C18 | Cryptographic libraries and modules |
| PQC-C03 | Risk assessment | PQC-C19 | Cloud and SaaS dependencies |
| PQC-C04 | Harvest-now-decrypt-later exposure | PQC-C20 | Backup and archival protection |
| PQC-C05 | Data confidentiality lifetime | PQC-C21 | Database and storage encryption |
| PQC-C06 | Cryptographic agility | PQC-C22 | IoT and embedded devices |
| PQC-C07 | Quantum-resistant key establishment | PQC-C23 | OT and critical infrastructure |
| PQC-C08 | Digital signature migration | PQC-C24 | Third-party and supplier readiness |
| PQC-C09 | PKI modernisation | PQC-C25 | Legacy systems and technical debt |
| PQC-C10 | Certificate lifecycle management | PQC-C26 | Key generation, storage, distribution and destruction |
| PQC-C11 | Identity and access management | PQC-C27 | Random number generation |
| PQC-C12 | TLS and network protocol modernisation | PQC-C28 | Cryptographic validation and testing |
| PQC-C13 | VPN and secure communications | PQC-C29 | Migration governance and accountability |
| PQC-C14 | Email and document encryption | PQC-C30 | Continuous monitoring and reassessment |
| PQC-C15 | Software and firmware signing | PQC-C31 | Incident response and recovery |
| PQC-C16 | Code-signing infrastructure | PQC-C32 | Long-term digital signature validation and trust preservation |

Crosswalk coverage by category: C07 22, C12 13, C08 12, C29 9, C24 8, C03 5,
C09 4, C15 4, C01 3, C05 3, C13 3, C32 3, C04 2, C26 2, C28 2, C30 2, C02 1,
C11 1, C21 1. Categories with no crosswalk rows in this pass — C06, C10,
C14, C16, C17, C18, C19, C20, C22, C23, C25, C27, C31 — are used in the
evidence catalogue and/or hybrid analysis where applicable; several have no
destination control that maps cleanly yet (notably C22 IoT/embedded and C23
OT, where the frameworks are silent) and are candidates for a future
extension.

## 5. Scope boundaries and rules applied

- **PQC ≠ QKD.** Quantum key distribution is a different technology (physics-
  based key distribution over dedicated hardware) and is not a PQC migration
  option. NSA does not recommend QKD for National Security Systems
  (nsa.gov QKD/QC page, verified live 2026-12-04). No row maps QKD.
- **Installing a PQC algorithm does not establish compliance.** Every row
  states what evidence the destination control needs; a hybrid or PQC
  deployment is not classified as compliant merely because it contains a PQC
  algorithm (see `HYBRID_CRYPTOGRAPHY.md` §8).
- **Drafts are never presented as final.** IKEv2 ML-KEM (draft-08, expires
  29 Dec 2026), FIPS 206 (FN-DSA, in development, no public draft listed as
  of 5 Nov 2026) and HQC (selected, no FIPS) are all Research hypothesis /
  Low confidence.
- **No destination framework in this crosswalk explicitly requires PQC for
  the general private sector.** NIS2, DORA, GDPR, ISO 27001/27002, CSF 2.0,
  SP 800-53, RMF and SP 800-161 require cryptography, key management, or risk-
  based measures generally. PQC enters those frameworks through the
  organisation's own risk assessment, not through the framework's text.
- **Binding PQC duties found in this pass are narrow:** CNSA 2.0 (NSS only,
  via CNSSP 15) and EO 14412 / OMB M-26-15 (federal HVAs/high-impact systems;
  contractors via forthcoming FAR rulemaking). Both are marked Direct
  requirement with the bound population stated in every row.
- **EU roadmap (NIS Cooperation Group, June 2025)** — high-risk uses to PQC
  by end-2030, medium-risk by end-2035 — is a recommendation to Member States,
  not law, and is recorded in `CROSS_FRAMEWORK_ANALYSIS.md`, not as crosswalk
  rows (its status was verified only via secondary reporting).
- **ISO 27001/27002 control text** was not read from the paywalled standards;
  control names were verified via multiple published control listings and the
  control wording quoted there (e.g. A.8.24: "Rules for the effective use of
  cryptography, including cryptographic key management, shall be defined and
  implemented."). Rows depending on this are capped at Medium confidence.
- **SP 800-53 Release 5.2.0** (27 Aug 2025) was noted during research; the
  crosswalk cites Rev. 5 (Sep 2020, upd. Dec 2020) as the baseline edition and
  does not rely on 5.2.0 additions.

## 6. Sources verified live in this pass (verbatim URLs)

FIPS 203/204/205 — `https://doi.org/10.6028/NIST.FIPS.203`,
`https://doi.org/10.6028/NIST.FIPS.204`, `https://doi.org/10.6028/NIST.FIPS.205`
(also Federal Register notice `https://www.govinfo.gov/content/pkg/FR-2024-08-14/html/2024-17956.htm`).
IR 8547 final — `https://csrc.nist.gov/pubs/ir/8547/final` (27 Oct 2026).
CNSA 2.0 FAQ v2.2 — `https://www.nsa.gov/Portals/75/documents/CNSA Suite documents 09-2026/CSI_CNSA_2.0_FAQ_.pdf?ver=TpEt_3h8AhgZ-u21Jf6eZA%3d%3d`;
NSA 2 Dec 2026 advisory —
`https://www.nsa.gov/DesktopModules/ArticleCS/Print.aspx?PortalId=75&ModuleId=12594&Article=4662430`.
RFC 9954 / 10024 / 10073 — `https://www.rfc-editor.org/info/rfc9954`,
`https://www.rfc-editor.org/info/rfc10024`, `https://www.rfc-editor.org/info/rfc10073`
(read in full from the RFC Editor on 2026-12-04).
SP 800-56C Rev. 2 — `https://doi.org/10.6028/NIST.SP.800-56Cr2`.
SP 800-227 — `https://doi.org/10.6028/nist.sp.800-227`.
IKEv2 ML-KEM draft-08 — `https://www.ietf.org/archive/id/draft-ietf-ipsecme-ikev2-mlkem-08.txt`.
NIS2 — `https://eur-lex.europa.eu/legal-content/EN/TXT/HTML/?uri=CELEX%3A32022L2555`.
DORA Art. 9 — `https://www.digital-operational-resilience-act.com/Article_9.html`;
RTS (EU) 2024/1774 Arts. 6–7 via `https://www.cryptagion.io/resources/dora-article-9-cryptographic-inventory`
and `https://www.duokey.ch/en/resources/dora-encryption-requirements` (secondary).
GDPR Art. 32 — `https://www.legislation.gov.uk/eur/2016/679/chapter/IV/section/2/2025-08-20?view=plain+extent`.
ISO 27001 A.8.24 — `https://www.keyfactor.com/blog/iso-27001-annex-a-8-24-a-practical-guide-to-cryptography-and-key-management-for-it-service-providers/`
(secondary listing); A.5.31/A.8.20 via `https://www.grcmana.io/vault/iso-27001/annex-a-8-24-use-of-cryptography`.
CSF 2.0 PR.DS — `https://www.baremetalcyber.com/wiki/nist-csf-20-pr-ds-data-security/`
(secondary listing quoting CSWP 29).
SP 800-53 Rev. 5 — `https://www.trackr.live/rmf-controls/sc-system-and-communications-protection/`
and `https://csrc.nist.gov/pubs/sp/800/53/r5/upd1/final` (publication date 23 Sep 2020).
SP 800-37 Rev. 2 — `https://www.smartsuite.com/frameworks/nist-sp-800-37-rev-2-risk-management-framework-rmf`.
SP 800-161 Rev. 1 Upd. 1 — `https://nhimg.org/nist-sp-800-161-cyber-supply-chain-risk-management-guide`.
ISO 42001 Annex A titles — `https://iso42001toolkit.com/iso-42001-annex-a-controls.html`
(secondary listing of Table A.1); clause/control IDs from the Pass 7 baseline
`ISO-42001-CONTROLS.md`.
EO 14412 — `https://www.govinfo.gov/content/pkg/DCPD-202600417/pdf/DCPD-202600417.pdf`
(primary instrument: Daily Compilation of Presidential Documents text, read live 5 Dec 2026; also published at 91 FR 38483, 25 June 2026).
CBOM / CycloneDX — `https://cycode.com/blog/cryptographic-bill-of-materials-cbom/`
(secondary; CBOM minimum elements not yet published — due ~19 Mar 2027).
NSA QKD position — `https://www.nsa.gov/Cybersecurity/Quantum-Key-Distribution-QKD-and-Quantum-Cryptography-QC/`.
ENISA PQC reports — `https://www.enisa.europa.eu/publications/post-quantum-cryptography-current-state-and-quantum-mitigation`
(secondary reference; ENISA report text not read in this pass).
FIPS 206 status — `https://www.pqctoday.com/faq` (secondary; no FIPS 206 draft
or final text listed as of 5 Nov 2026).

## 7. Counts

100 rows. By relationship: Indirect control relationship 48, Interpretive
relationship 26, Technical dependency 10, Direct requirement 9, Research
hypothesis 7, Explicit recommendation 0, Not applicable 0. By confidence:
High 18, Medium 52, Low 30. By source: IR 8547 25, FIPS 203 16, FIPS 204 12,
CNSA 2.0 10, RFC 10024 10, FIPS 205 4, EO 14412 4, RFC 10073 4, RFC 9954 3,
SP 800-227 3, IKEv2 ML-KEM draft 3, SP 800-56C 2, FIPS 206 2, HQC 2. By
destination: SP 800-53 Rev. 5 28, ISO 27001 17, CSF 2.0 12, NIS2 7, SP 800-161
7, ISO 42001 7, GDPR 6, RMF 6, ISO 27002 4, DORA 3, DORA RTS 3. Full
framework-pair counts are in the audit report. Counts were computed by script
from the CSV (`/tmp/build_pqc_x.py`), not by hand.

## 8. File inventory (this workstream)

- `pqc/crosswalk/pqc-crosswalk.csv` — 100 rows, UTF-8, header row, no trailing blank rows.
- `pqc/crosswalk/PQC_CROSSWALK_METHODOLOGY.md` — this file.
- `pqc/crosswalk/CROSS_FRAMEWORK_ANALYSIS.md` — explicit-vs-indirect analysis, gaps, conflicts.
- `pqc/hybrid/HYBRID_CRYPTOGRAPHY.md` — hybrid cryptography analysis.
- `pqc/evidence_catalogue/EVIDENCE_CATALOGUE.md` — evidence catalogue (narrative).
- `pqc/evidence_catalogue/evidence_catalogue.csv` — 22 evidence rows (EVID-01…EVID-22).
- Build script (not a deliverable): `/tmp/build_pqc_x.py` (ephemeral; regenerate
  from it if the CSVs need rebuilding — the CSVs are the deliverables).

## 9. Pass 7.2 Phase 5 review method (appended 2026-12-04)

- **Reviewer:** Pass 7.2 Phase 5 worker. **Date:** 2026-12-04. **Sidecar:**
  `pqc/crosswalk/review_status.csv` (columns: Mapping_ID, Review_Status, Review_Notes,
  Checked_Date, Checker), one status per row, keyed to Mapping_ID.
- **Statuses used:** VERIFIED WITH LIMITATIONS (58 rows) / REQUIRES EXPERT REVIEW
  (42 rows). SOURCE INSUFFICIENT, DISPUTED and OUTDATED: 0 rows as delivered.
  **VERIFIED was not used for any row and must not be assigned on the strength of
  automated checks.** No human expert review is on record, so VERIFIED WITH LIMITATIONS
  is the ceiling for this review. A row reaches VERIFIED only when a named human expert
  (legal, cryptographic, or subject-matter as the row requires) reviews it and signs off;
  that sign-off, with reviewer name and date, must be recorded in the sidecar.
- **Assignment rule applied:** a row is REQUIRES EXPERT REVIEW when its claim turns on
  judgement a machine check cannot settle — all 9 Direct (binding-scope) rows, all 26
  Interpretive rows, the 4 Research-hypothesis rows whose source is not yet published
  (FIPS 206, HQC), the 2 Indirect rows that read an open-textured EU duty (X031, X032),
  and 1 Indirect weak link (X060). All other rows are VERIFIED WITH LIMITATIONS, with the
  residual limitation stated in their review notes (no expert sign-off; ISO text via
  published listings where applicable).
- **Live verification in this pass:** all 9 Direct rows and all 7 Research-hypothesis rows
  checked against their cited sources; destination control/article text verified for the
  remaining rows. Primary sources read live: NSA CNSA 2.0 FAQ (document served at the
  cited URL, fetched 2026-12-04 — see the citation caveat below), EO 14412 text
  (whitehouse.gov), IR 8547 final (nvlpubs.nist.gov), RFCs 9881/9954/10024/10073/9909
  (RFC Editor), SP 800-56C Rev. 2, SP 800-227 (secondary walkthrough of the final text),
  NIS2 Art. 21 and GDPR Arts. 25/32 (EUR-Lex / legislation.gov.uk text), DORA RTS Arts. 6–7.
  ISO 27001/27002/42001 text was not read (paywalled); titles verified via multiple
  published control listings.
- **CNSA citation caveat (found in this pass):** the NSA URL cited for FAQ v2.2 (October
  2026, PP-26-3194) served FAQ **v2.1 (December 2024, PP-24-4014)** when fetched
  2026-12-04 (first fetched 2026-12-05 00:55 UTC, i.e. 2026-12-04 19:55 EST; re-confirmed live 2026-12-04, when the URL still served v2.1). v2.2 is confirmed to exist via secondary sources, but its official NSA URL
  was not located in this pass. All substantive CNSA claims (suite table, CNSSP 15 dates,
  SLH-DSA exclusion) were verified in the fetched v2.1 primary document, so no CNSA row
  was changed; the caveat is recorded in the review notes of all 10 CNSA rows and in
  `PASS72_PQC_REVIEW_REPORT.md` §4.1. The citation should be corrected to the true v2.2
  URL once located.
- **Corrections made in this pass (see `PASS72_CHANGES_PHASE5.md`):** IKEv2 ML-KEM draft
  updated from superseded draft-08 to draft-09 (X076–X078); SLH-DSA signature-size range
  corrected (X022); two stale "not verified in this pass" self-flags cleared after live
  verification (X034 CM-8 title, X088 GDPR Art. 25(1) text). The §3 sentence citing CM-8
  and GDPR Art. 25(1) as not re-verified is left intact above as a Pass 7.1 historical
  record; both flags were cleared by this review.
- **Headline finding re-confirmed:** no general framework explicitly requires PQC for the
  private sector; binding duties remain CNSA 2.0 (NSS) + EO 14412 / M-26-15 (federal) only.
