# Pass 7.2 Phase 5 — PQC Crosswalk Validation Report

> **NOT YET ATTORNEY-REVIEWED. NOT YET EXPERT-REVIEWED.** This report records an
> independent review of the 100-row PQC crosswalk (`pqc/crosswalk/pqc-crosswalk.csv`).
> It is not legal advice and not a compliance certification. No row in this package
> is marked VERIFIED: no human expert review is on record, so the highest status any
> row carries is VERIFIED WITH LIMITATIONS (see §1).

- **Reviewer:** Pass 7.2 Phase 5 worker (automated checks + live-source verification)
- **Review date:** 2026-12-04 (one primary-document fetch landed 2026-12-05 UTC; see §4)
- **Scope:** all 100 rows, PQC-X001…PQC-X100, against the Pass 7.1 baseline. The 100-row
  crosswalk is preserved; no row was added, removed, or reclassified. Four factual
  corrections were made where a defect could be demonstrated with cited evidence (§5).
- **Sidecar:** `pqc/crosswalk/review_status.csv` — one status per row, keyed to Mapping_ID,
  so the original CSV diff stays clean except for the four corrections in §5.
- **Method:** §9 appended to `PQC_CROSSWALK_METHODOLOGY.md`.

## 1. What automated validation did and did NOT establish

This review combined (a) a full read of all 100 rows, (b) live verification of the
cited sources for the 9 Direct rows and all 7 Research-hypothesis rows, and (c) live
verification of the destination control/article text for the remaining rows (EUR-Lex /
legislation.gov.uk text for NIS2, GDPR and DORA; RFC Editor text for RFCs; NIST CSRC /
govinfo text for NIST publications; published control listings for the paywalled ISO
standards). The headline finding from Pass 7.1 **stands**: no general framework
explicitly requires PQC for the private sector; the only binding PQC duties found are
CNSA 2.0 (NSS, via CNSSP 15) and EO 14412 / OMB M-26-15 (federal HVAs/high-impact
systems; contractors via forthcoming FAR rulemaking). Nothing in this review found a
general-framework PQC mandate for the private sector.

**What this review established:**

- Source requirement accuracy, version accuracy and effective-date accuracy for the
  headline instruments (FIPS 203/204/205, IR 8547 final, CNSA 2.0 suite and CNSSP 15
  dates, EO 14412 / M-26-15, RFC 9954 / 10024 / 10073 / 9881, SP 800-56C Rev. 2,
  SP 800-227) — verified live against primary or authoritative sources.
- Destination control/article identifiers and wording for all 100 rows — verified live
  except ISO 27001/27002/42001, whose text was not read from the paywalled standards
  (titles verified via multiple published control listings; those rows are capped at
  Medium confidence and carry the limitation in their review notes).
- Relationship classifications are conservative throughout: no row presents a general
  cryptographic obligation as a mandatory PQC algorithm deployment requirement, and
  every Direct row states its bound population (NSS / federal) in the row text.
- The private-sector / NSS / federal distinction is preserved in every row that
  touches it, including the two CNSA→EU rows (X044, X045), which correctly state that
  CNSA 2.0 does not bind EU entities.

**What this review did NOT establish:**

- **No legal approval.** Whether a Direct row's binding-scope claim, or an Indirect
  row's reading of an open-textured duty ("appropriate and proportionate", "high
  standards", "state of the art"), is correct as a matter of law. That needs an
  attorney or qualified legal reviewer. All 9 Direct rows and the EU-law interpretive
  rows are therefore REQUIRES EXPERT REVIEW, not VERIFIED WITH LIMITATIONS.
- **No cryptographic approval.** Whether a Research-hypothesis row's "would be"
  relationship will hold for the final standard (FIPS 206, HQC, IKEv2 ML-KEM), or
  whether a parameter-set recommendation (e.g. ML-DSA-65 as general-purpose default)
  is the right engineering choice. That needs a cryptographic expert.
- **No expert approval of the 26 Interpretive rows.** Each is the workstream's own
  reasoned reading; the destination framework says nothing about PQC. They are
  recorded as interpretations, not requirements, and all 26 require expert review.
- **No verification of the ISO standards' verbatim text.** ISO 27001/27002/42001
  control text was not read from the paywalled standards in this pass either.
- Automated checks (the PQC validator, the test suite) check structure, uniqueness,
  URL presence and taxonomy membership. They do not and cannot check whether a
  mapping is legally or technically correct. **No row is marked VERIFIED in this
  review, and none may be promoted to VERIFIED on the strength of automated checks.**

## 2. Counts

### 2.1 By review status

| Review status | Rows |
|---|---|
| VERIFIED WITH LIMITATIONS | 58 |
| REQUIRES EXPERT REVIEW | 42 |
| SOURCE INSUFFICIENT | 0 |
| DISPUTED | 0 |
| OUTDATED | 0 as delivered (3 rows found outdated as received and corrected in this pass — see §5) |
| VERIFIED | 0 — ceiling: no human expert review is on record |
| **Total** | **100** |

### 2.2 By review status × relationship type

| Relationship type | VERIFIED WITH LIMITATIONS | REQUIRES EXPERT REVIEW | Total |
|---|---|---|---|
| Direct requirement | 0 | 9 | 9 |
| Indirect control relationship | 45 | 3 | 48 |
| Technical dependency | 10 | 0 | 10 |
| Interpretive relationship | 0 | 26 | 26 |
| Research hypothesis | 3 | 4 | 7 |
| Explicit recommendation | 0 | 0 | 0 |
| Not applicable | 0 | 0 | 0 |
| **Total** | **58** | **42** | **100** |

### 2.3 By review status × confidence

| Confidence | VERIFIED WITH LIMITATIONS | REQUIRES EXPERT REVIEW | Total |
|---|---|---|---|
| High | 10 | 8 | 18 |
| Medium | 44 | 8 | 52 |
| Low | 4 | 26 | 30 |
| **Total** | **58** | **42** | **100** |

Note: 8 High-confidence rows are REQUIRES EXPERT REVIEW. High confidence in Pass 7.1
meant "source text read live and destination wording verified" — it never meant
"expert-approved". The Direct rows are High-confidence and still require legal review.

## 3. Rows requiring expert review (42)

### 3.1 Legal review — binding scope and regulatory interpretation (11 rows)

| Row | Why a lawyer is needed |
|---|---|
| PQC-X031 | Reads the IR 8547 schedule into NIS2 Art. 21(1) "appropriate and proportionate". |
| PQC-X032 | Reads the IR 8547 schedule into DORA Art. 9(2) "high standards". |
| PQC-X041 | Direct: CNSA 2.0 → ISO 27001 A.8.24 for NSS; binding-scope claim + CNSA citation caveat (§4). |
| PQC-X042 | Direct: CNSA 2.0 → SP 800-53 SC-13 for NSS; binding-scope claim + citation caveat. |
| PQC-X043 | Direct: CNSA 2.0 → CSF PR.DS-02 for NSS; binding-scope claim + citation caveat. |
| PQC-X046 | Direct: CNSA 2.0 ML-DSA-87 certificates → SC-17 for NSS; binding-scope claim + citation caveat. |
| PQC-X047 | Direct: CNSA 2.0 LMS/XMSS → CSF PR.DS-06 for NSS; "exclusive by 2030" follows the 2022 advisory timetable, not the CNSSP 15 binding dates — confirm the distinction. |
| PQC-X048 | Direct: CNSA 2.0 LMS/XMSS → ISO 27001 A.8.24 for NSS; binding-scope claim + citation caveat. |
| PQC-X050 | Direct: EO 14412 / M-26-15 → ISO 27001 A.5.31 for federal; mapping an EO onto a legal-requirements register. |
| PQC-X051 | Direct: EO 14412 / M-26-15 → RMF Prepare for federal; migration-plan requirement. |
| PQC-X053 | Direct: EO 14412 / M-26-15 → SP 800-53 CM-8 for federal; "CM-8 is the underlying record" for the (not yet published) CBOM is a judgement. |

### 3.2 Cryptographic review — unfinished sources (4 rows)

| Row | Why a cryptographer is needed |
|---|---|
| PQC-X079 | FIPS 206 (FN-DSA): not published, no public draft as of Dec 2026; cited source URL is a secondary FAQ, not a primary NIST source. |
| PQC-X080 | As X079, for the A.8.24 mapping. |
| PQC-X081 | HQC: selected 11 Mar 2025, no public draft as of 30 Nov 2026; final form unknown. |
| PQC-X082 | As X081, for the A.8.24 mapping. |

### 3.3 Subject-matter review — interpretive extensions (26 rows)

Every Interpretive row requires expert review because the link is the workstream's own
reading and the destination says nothing about PQC: PQC-X010, X011, X021, X026, X027,
X028, X029, X030, X039, X049, X085, X086, X087, X088, X089, X090, X091, X092, X093,
X094, X095, X096, X097, X098, X099, X100. One of them, X094, flags itself as a weak
link in its own row text (PQC does not directly protect data-in-use); the other weak
link, X060, is an Indirect row and is listed separately in §3.4.

### 3.4 Weak link (1 row)

| Row | Issue |
|---|---|
| PQC-X060 | RFC 10024 → ISO 27001 A.8.20 (Network security). The row itself states the two are "adjacent, not overlapping". Expert to confirm the row earns its place or should be dropped. |

### 3.5 Expert-review priority: the 9 Direct rows go first

All 9 Direct rows are REQUIRES EXPERT REVIEW, and they go to a lawyer
or expert before any other row. They are the only rows asserting
something is mandatory, so they carry the highest liability if misread.

| Row | Source | What it asserts is mandatory |
|---|---|---|
| PQC-X041 | NSA CNSA 2.0 | CNSA 2.0 algorithm suite and timelines |
| PQC-X042 | NSA CNSA 2.0 | CNSA 2.0 algorithm suite and timelines |
| PQC-X043 | NSA CNSA 2.0 | CNSA 2.0 algorithm suite and timelines |
| PQC-X046 | NSA CNSA 2.0 | CNSA 2.0 algorithm suite and timelines |
| PQC-X047 | NSA CNSA 2.0 | CNSA 2.0 algorithm suite and timelines |
| PQC-X048 | NSA CNSA 2.0 | CNSA 2.0 algorithm suite and timelines |
| PQC-X050 | EO 14412 / OMB M-26-15 | Federal PQC migration deadlines and CBOM direction |
| PQC-X051 | EO 14412 / OMB M-26-15 | Federal PQC migration deadlines and CBOM direction |
| PQC-X053 | EO 14412 / OMB M-26-15 | Federal PQC migration deadlines and CBOM direction |

The CNSA rows rest on CNSSP 15 / FAQ v2.2 — note the §4.1 caveat: the
URL cited for FAQ v2.2 serves v2.1 when fetched, and all substantive
CNSA claims were verified in the fetched v2.1 primary. The EO 14412
rows rest on the order's primary text, read live 4 Dec 2026.

## 4. Findings and caveats

### 4.1 CNSA 2.0 FAQ citation caveat (all 10 CNSA rows: X041–X049, X100)

The crosswalk cites "CNSA 2.0 FAQ v2.2 (October 2026 update)" at the NSA URL
`https://www.nsa.gov/Portals/75/documents/CNSA Suite documents 09-2026/CSI_CNSA_2.0_FAQ_.pdf`.
When that URL was fetched live on 2026-12-04 (first fetched 2026-12-05 00:55 UTC, i.e. 2026-12-04 19:55 EST; re-confirmed live 2026-12-04), the document served is **Version 2.1,
December 2024** (footer on every page: "December 2024 Ver. 2.1", PP-24-4014), not v2.2.
FAQ v2.2 (October 2026, PP-26-3194) is real — multiple secondary sources describe it and
quote it — but its official NSA URL was not located in this pass (the only copy surfaced
was on a third-party mirror, which is not cited as a source). **The substantive claims
are unaffected**: the fetched v2.1 primary document already states the full suite table
(ML-KEM-1024, ML-DSA-87, AES-256, SHA-384/512, LMS/XMSS for firmware and software signing;
SLH-DSA "not part of CNSA and not approved for any use in NSS") and the three CNSSP 15
dates verbatim ("by January 1, 2027, all new acquisitions for NSS will be required to be
CNSA 2.0 compliant unless otherwise noted. By December 31, 2030, all equipment and services
that cannot support CNSA 2.0 must be phased out unless otherwise noted, and by December 31,
2031, CNSA 2.0 algorithms are mandated for use unless otherwise noted"). The citation
should be corrected to the true v2.2 URL once located; until then the rows carry this
caveat in their review notes. No CSV edit was made for this, because relabelling the
citation v2.1 would be a worse citation (v2.2 is the current version) and the correct v2.2
URL is not established.

Related watch item (not a crosswalk defect): NSA's 2 December 2026 advisory (PP-26-4956)
urges NSS owners, operators and vendors to "immediately accelerate" the PQC transition;
and FAQ v2.2 drops v2.1's line that a validated NSS stays approved for the life of that
validation, with NIAP archiving of partially quantum-resistant certificates expected in
late 2027. Neither contradicts any crosswalk row, but both belong in the monitoring
watchlist.

### 4.2 Headline finding stands

No row was found that contradicts the Pass 7.1 headline: no general framework explicitly
requires PQC for the private sector. Every EU-law row (NIS2, DORA, GDPR) correctly states
that the provision names no algorithm and imposes no PQC duty. No general cryptographic
obligation is presented as a mandatory PQC algorithm deployment requirement anywhere in
the 100 rows.

### 4.3 Items checked and found sound (no change)

- FIPS 203/204/205: 13 Aug 2024; parameter sets ML-KEM-512/768/1024, ML-DSA-44/65/87,
  SLH-DSA 12 sets. ML-KEM-768 as NIST's recommended default verified (IR 8547 final).
- IR 8547 final 27 Oct 2026: quantum-vulnerable public-key algorithms deprecated after
  2030 at **all** approved strengths and disallowed after 2035; HQC the only further KEM
  planned; hybrid approaches in Sec. 3.2.
- RFC 10024 (Standards Track, Aug 2026), RFC 9954 (Informational, Jul 2026), RFC 10073
  (Standards Track, Nov 2026), RFC 9881 (ML-DSA in X.509, Oct 2025). The 1,216-byte
  X25519MLKEM768 client share (RFC 10024 Sec. 4.1) verified exactly — relevant to X055/X092.
- SP 800-56C Rev. 2 (Aug 2020): hybrid shared secret Z' = Z || T verified verbatim.
- SP 800-227 final (18 Sep 2025): Sec. 4.6 multi-algorithm KEMs, Sec. 4.6.2 approved key
  combiners, X-Wing example.
- EO 14412 Sec. 4(b): HVAs/high-impact systems to PQC key establishment by 31 Dec 2030,
  digital signatures by 31 Dec 2031; NSS excluded; FAR proposed rule ~19 Dec 2026 (180-day
  clock); CBOM minimum elements ~19 Mar 2027 (270-day clock, Sec. 5(d)). M-26-15 (24 Jun
  2026) migration plans due ~22 Oct 2026 (120 days).
- DORA RTS (EU) 2024/1774 Arts. 6 and 7 verified verbatim, including Art. 6(4)
  crypto-agility provisions and the Art. 16(1) simplified-framework carve-out (X012).
- NIS2 Art. 21(1), 21(2)(e)/(h)/(i)/(j) verified verbatim; GDPR Arts. 25(1), 32(1)(a)/(b)/(d)
  verified verbatim.
- All SP 800-53 control-titles used (SC-7, SC-8, SC-8(1), SC-12, SC-13, SC-17, SC-28, CM-8,
  RA-3), all CSF 2.0 subcategories used (ID.AM-01, PR.AA-01, PR.DS-01/02/06/10), all ISO
  27001 controls used (A.5.31, A.8.20, A.8.24), all ISO 42001 controls/clauses used
  (A.4.3, A.7.5, A.10.2, A.10.3, 6.1.2, 6.1.4), all SP 800-161 SR controls used (SR-1,
  SR-3, SR-5, SR-6, SR-11) and all RMF step task ranges used (P-1–P-18, S-1–S-6, I-1–I-2,
  A-1–A-6, M-1–M-7) verified.

### 4.4 Unverified or partially verified items (limitations, not defects)

- "ML-DSA-65 is the general-purpose default" (X013): not independently verified live in
  this pass; expert to confirm.
- FIPS 206 draft status: secondary sources disagree in wording (one says NIST submitted an
  initial public draft for approval in Aug 2025; others say no public draft listed as of
  5 Nov 2026 / Dec 2026). The rows' claim — no public draft, no SC-13/A.8.24 claim can rest
  on FN-DSA today — holds under either reading. Re-check at the next review.
- ISO 27001/27002/42001 verbatim control text: not read (paywalled); titles verified via
  multiple published listings.
- The 2022 CNSA advisory's per-category timetable (e.g. software/firmware signing
  exclusive by 2030, cited in X047) was not re-read from the primary advisory in this pass;
  it is corroborated by secondary sources quoting the advisory.

## 5. Corrections made (5, in 10 rows; 32 cells total)

Each correction is recorded in full (original / new / reason / evidence / verification /
impact) in `PASS72_CHANGES_PHASE5.md`. Summary:

| # | Rows | Correction |
|---|---|---|
| 1 | PQC-X076, X077, X078 | Source updated from superseded IETF draft-08 (27 Jun 2026, expiring 29 Dec 2026) to draft-09 (5 Jul 2026, expires 6 Jan 2027; IESG-approved 7 Jul 2026, in RFC Editor queue). Relationship stays Research hypothesis. As received, these 3 rows were OUTDATED. |
| 2 | PQC-X022 | SLH-DSA signature size corrected from "(~8 KB)" to "7,856 bytes (SLH-DSA-128s) to 49,856 bytes (SLH-DSA-256f)" — ~8 KB holds only for the smallest parameter sets. |
| 3 | PQC-X034 | Stale self-flag removed: "Title not re-verified live in this pass" — CM-8 title verified live in this pass. |
| 4 | PQC-X088 | Stale self-flag removed: "Article text not re-read live in this pass" — GDPR Art. 25(1) text re-read live in this pass. |
| 5 | PQC-X050, X051, X052, X053 | Review-date normalization only: `last_verified_date` 2026-12-05 → 2026-12-04 (and X053's inline "read live 5 Dec 2026" → "4 Dec 2026"), aligning the four EO 14412 rows to this review's date after live re-verification. |

No mapping substance was changed: no requirement, control, relationship type or confidence
value was altered. The methodology (§3) sentence citing CM-8 and GDPR Art. 25(1) as
not-re-verified is left intact as a Pass 7.1 historical record; §9 (appended in this pass)
records that both flags were cleared.

## 6. Hub-content corrections flagged (hub files NOT edited)

One factual correction to hub content was found while spot-checking `pqc/hub/` against the
same verified sources. It is recorded here and in the change fragment only; no hub file
was modified.

| Location | Issue | Correction for the site build |
|---|---|---|
| `pqc/hub/pqc-timeline.md`, row "End 2030 — EU — high-risk use cases transitioned" (NIS Cooperation Group) | Status column says "In force" for a coordinated recommendation. The methodology (§5) already records that the NIS Cooperation Group roadmap (June 2025) is a recommendation to Member States, not law; "In force" overstates its legal status. | Change Status from "In force" to "Published" (or "Recommendation"). The Type column already says "Coordinated recommendation" — the Status column should match it. |

Spot-checks that found hub content sound (no change): FIPS 203/204/205 dates, HQC selection
date and slipped-draft note, FN-DSA "not final" status, IR 8547 final date, CNSA 2.0 FAQ
v2.2 and CNSSP 15 dates (1 Jan 2027 / 31 Dec 2030 / 31 Dec 2031), EO 14412 / M-26-15 dates,
RFC 10024 / 9954 statuses, RFC 9909 (SLH-DSA X.509, Dec 2025, Standards Track — verified
live in this pass), SLH-DSA excluded from CNSA 2.0.

## 7. Per-row summary

| ID | Source → Destination | Relationship | Conf. | Status | Note (short) |
|---|---|---|---|---|---|
| PQC-X001 | NIST FIPS 203 → ISO/IEC 27001:2022 A.8.24 | Indirect | Medium | VWL | Source FIPS 203 + A.8.24 verified live 2026-12-04; ML-KEM-768 as NIST recommended default verified (IR 8547... |
| PQC-X002 | NIST FIPS 203 → ISO/IEC 27002:2022 A.8.24 | Indirect | Medium | VWL | FIPS 203 + 27002 8.24 guidance verified; relationship conservative. ISO 27001/27002 control text verified v... |
| PQC-X003 | NIST FIPS 203 → NIST SP 800-53 Rev. 5 SC-12 | Technical dependency | Medium | VWL | FIPS 203 + SC-12 (Cryptographic Key Establishment and Management) verified live; technical-dependency class... |
| PQC-X004 | NIST FIPS 203 → NIST SP 800-53 Rev. 5 SC-13 | Indirect | Medium | VWL | FIPS 203 + SC-13 verified; row correctly requires a FIPS 140-3 validated module for the SC-13 claim. Limita... |
| PQC-X005 | NIST FIPS 203 → NIST SP 800-53 Rev. 5 SC-8 | Technical dependency | Medium | VWL | FIPS 203 + SC-8 verified; hybrid X25519MLKEM768 per RFC 10024 verified (Standards Track, Aug 2026). Limitat... |
| PQC-X006 | NIST FIPS 203 → NIST CSF 2.0 (CSWP 29) PR.DS-02 | Indirect | Medium | VWL | FIPS 203 + CSF PR.DS-02 text verified live; relationship conservative. Limitation: no human expert sign-off... |
| PQC-X007 | NIST FIPS 203 → NIS2 (Directive (EU) 2022/2555) Art. 21(2)(h) | Indirect | High | VWL | NIS2 Art. 21(2)(h) text verified live (EUR-Lex text); row correctly states NIS2 names no PQC algorithm and ... |
| PQC-X008 | NIST FIPS 203 → DORA (Regulation (EU) 2022/2554) Art. 9(4)(d) | Indirect | High | VWL | DORA Art. 9(4)(d) text verified live; row correctly states DORA names no algorithm. Limitation: no human ex... |
| PQC-X009 | NIST FIPS 203 → GDPR (Regulation (EU) 2016/679) Art. 32(1)(a) | Indirect | High | VWL | GDPR Art. 32(1)(a) text verified live; row correctly states the GDPR imposes no PQC duty and frames ML-KEM ... |
| PQC-X010 | NIST FIPS 203 → ISO/IEC 42001:2023 A.10.3 | Interpretive | Low | RER | Interpretive relationship: the link is this workstream's reasoned reading; the destination says nothing abo... |
| PQC-X011 | NIST FIPS 203 → ISO/IEC 42001:2023 6.1.2 | Interpretive | Low | RER | Interpretive relationship: the link is this workstream's reasoned reading; the destination says nothing abo... |
| PQC-X012 | NIST FIPS 203 → DORA RTS (Delegated Regulation (EU) 2024/1774) Art. 7 | Indirect | Medium | VWL | DORA RTS Art. 7 key-lifecycle list verified verbatim live; simplified-framework (Art. 16(1)) scope carve-ou... |
| PQC-X013 | NIST FIPS 204 → ISO/IEC 27001:2022 A.8.24 | Indirect | Medium | VWL | FIPS 204 + A.8.24 verified; CNSA 2.0 ML-DSA-87 note verified. Caveat: "ML-DSA-65 is the general-purpose def... |
| PQC-X014 | NIST FIPS 204 → ISO/IEC 27002:2022 A.8.24 | Indirect | Medium | VWL | FIPS 204 + 27002 8.24 verified; relationship conservative. ISO 27001/27002 control text verified via publis... |
| PQC-X015 | NIST FIPS 204 → NIST SP 800-53 Rev. 5 SC-13 | Indirect | Medium | VWL | FIPS 204 + SC-13 verified; row correctly requires a FIPS 140-3 validated module. Limitation: no human exper... |
| PQC-X016 | NIST FIPS 204 → NIST SP 800-53 Rev. 5 SC-17 | Technical dependency | Medium | VWL | FIPS 204 + SC-17 verified; RFC 9881 (ML-DSA in X.509, Oct 2025, Standards Track) verified live. Limitation:... |
| PQC-X017 | NIST FIPS 204 → NIST CSF 2.0 (CSWP 29) PR.DS-01 | Indirect | Medium | VWL | FIPS 204 + CSF PR.DS-01 verified; SLH-DSA named as the conservative alternative, correctly not claimed as C... |
| PQC-X018 | NIST FIPS 204 → NIS2 (Directive (EU) 2022/2555) Art. 21(2)(h) | Indirect | High | VWL | NIS2 Art. 21(2)(h) verified live; row correctly states NIS2 names no PQC algorithm. Limitation: no human ex... |
| PQC-X019 | NIST FIPS 204 → DORA RTS (Delegated Regulation (EU) 2024/1774) Art. 6 | Indirect | Medium | VWL | DORA RTS Art. 6(3) selection-criteria wording verified live ("taking into account leading practices, and st... |
| PQC-X020 | NIST FIPS 204 → GDPR (Regulation (EU) 2016/679) Art. 32(1)(a) | Indirect | High | VWL | GDPR Art. 32(1) verified live; row correctly frames ML-DSA as a risk-based "state of the art" judgement, no... |
| PQC-X021 | NIST FIPS 204 → ISO/IEC 42001:2023 A.7.5 | Interpretive | Low | RER | Interpretive relationship: the link is this workstream's reasoned reading; the destination says nothing abo... |
| PQC-X022 | NIST FIPS 205 → ISO/IEC 27001:2022 A.8.24 | Indirect | Medium | VWL | FIPS 205 + A.8.24 verified; 12 parameter sets verified. Correction applied in this pass: SLH-DSA signature ... |
| PQC-X023 | NIST FIPS 205 → NIST SP 800-53 Rev. 5 SC-13 | Indirect | Medium | VWL | FIPS 205 + SC-13 verified; row correctly requires a FIPS 140-3 validated module. Limitation: no human exper... |
| PQC-X024 | NIST FIPS 205 → NIST SP 800-53 Rev. 5 SC-17 | Technical dependency | Medium | VWL | FIPS 205 + SC-17 verified; SLH-DSA for long-lived roots is a sound diversity argument. Limitation: no human... |
| PQC-X025 | NIST FIPS 205 → NIST CSF 2.0 (CSWP 29) PR.DS-06 | Indirect | Medium | VWL | FIPS 205 + CSF PR.DS-06 verified live ("Integrity checking mechanisms are used to verify software, firmware... |
| PQC-X026 | NIST IR 8547 (final) → ISO/IEC 27001:2022 6.1 | Interpretive | Low | RER | Interpretive relationship: the link is this workstream's reasoned reading; the destination says nothing abo... |
| PQC-X027 | NIST IR 8547 (final) → ISO/IEC 27001:2022 A.5.31 | Interpretive | Low | RER | Interpretive relationship: the link is this workstream's reasoned reading; the destination says nothing abo... |
| PQC-X028 | NIST IR 8547 (final) → NIST SP 800-53 Rev. 5 RA-3 | Interpretive | Low | RER | Interpretive relationship: the link is this workstream's reasoned reading; the destination says nothing abo... |
| PQC-X029 | NIST IR 8547 (final) → NIST SP 800-37 Rev. 2 (RMF) Prepare | Interpretive | Medium | RER | Interpretive relationship: the link is this workstream's reasoned reading; the destination says nothing abo... |
| PQC-X030 | NIST IR 8547 (final) → NIST SP 800-37 Rev. 2 (RMF) Monitor | Interpretive | Medium | RER | Interpretive relationship: the link is this workstream's reasoned reading; the destination says nothing abo... |
| PQC-X031 | NIST IR 8547 (final) → NIS2 (Directive (EU) 2022/2555) Art. 21(1) | Indirect | High | RER | Legal interpretation: reads the IR 8547 schedule into NIS2 Art. 21(1) "appropriate and proportionate" duty.... |
| PQC-X032 | NIST IR 8547 (final) → DORA (Regulation (EU) 2022/2554) Art. 9(2) | Indirect | High | RER | Legal interpretation: reads the IR 8547 schedule into DORA Art. 9(2) "high standards" duty. Article text ve... |
| PQC-X033 | NIST IR 8547 (final) → NIST CSF 2.0 (CSWP 29) ID.AM-01 | Indirect | Medium | VWL | IR 8547 + CSF ID.AM-01 verified live (hardware inventories); cryptographic inventory as an ID.AM-01 extensi... |
| PQC-X034 | NIST IR 8547 (final) → NIST SP 800-53 Rev. 5 CM-8 | Indirect | Low | VWL | IR 8547 + SP 800-53 CM-8 (System Component Inventory) verified live. Correction applied in this pass: stale... |
| PQC-X035 | NIST IR 8547 (final) → NIS2 (Directive (EU) 2022/2555) Art. 21(2)(i) | Indirect | High | VWL | NIS2 Art. 21(2)(i) verified live (asset management is listed); cryptographic assets as inventory items is a... |
| PQC-X036 | NIST IR 8547 (final) → NIST CSF 2.0 (CSWP 29) PR.DS-01 | Indirect | Medium | VWL | IR 8547 + CSF PR.DS-01 verified live; harvest-now-decrypt-later exposure of long-lived data-at-rest is corr... |
| PQC-X037 | NIST IR 8547 (final) → NIST SP 800-53 Rev. 5 SC-28 | Indirect | Medium | VWL | IR 8547 + SC-28 verified; row correctly states AES-256 itself is not quantum-vulnerable in the sense IR 854... |
| PQC-X038 | NIST IR 8547 (final) → GDPR (Regulation (EU) 2016/679) Art. 32(1)(d) | Indirect | High | VWL | GDPR Art. 32(1)(d) verified live; PQC pilot testing as part of the regular effectiveness-evaluation cycle i... |
| PQC-X039 | NIST IR 8547 (final) → ISO/IEC 42001:2023 6.1.4 | Interpretive | Low | RER | Interpretive relationship: the link is this workstream's reasoned reading; the destination says nothing abo... |
| PQC-X040 | NIST IR 8547 (final) → ISO/IEC 27002:2022 A.8.24 | Indirect | Medium | VWL | IR 8547 + 27002 8.24 verified; documenting the migration plan inside the 8.24 cryptography policy is a soun... |
| PQC-X041 | NSA CNSA 2.0 → ISO/IEC 27001:2022 A.8.24 | Direct requirement | High | RER | Direct/binding-scope claim. Requires legal expert review of the binding scope and of the mapping of a bindi... |
| PQC-X042 | NSA CNSA 2.0 → NIST SP 800-53 Rev. 5 SC-13 | Direct requirement | High | RER | Direct/binding-scope claim. Requires legal expert review of the binding scope and of the mapping of a bindi... |
| PQC-X043 | NSA CNSA 2.0 → NIST CSF 2.0 (CSWP 29) PR.DS-02 | Direct requirement | High | RER | Direct/binding-scope claim. Requires legal expert review of the binding scope and of the mapping of a bindi... |
| PQC-X044 | NSA CNSA 2.0 → NIS2 (Directive (EU) 2022/2555) Art. 21(2)(h) | Indirect | Medium | VWL | Correctly states CNSA 2.0 is a US NSS mandate, not an EU obligation, and frames it as reference-only for NI... |
| PQC-X045 | NSA CNSA 2.0 → DORA (Regulation (EU) 2022/2554) Art. 9(4)(d) | Indirect | Medium | VWL | Correctly states CNSA 2.0 does not bind EU financial entities; reference-only framing for DORA Art. 9(4)(d)... |
| PQC-X046 | NSA CNSA 2.0 → NIST SP 800-53 Rev. 5 SC-17 | Direct requirement | High | RER | Direct/binding-scope claim. Requires legal expert review of the binding scope and of the mapping of a bindi... |
| PQC-X047 | NSA CNSA 2.0 → NIST CSF 2.0 (CSWP 29) PR.DS-06 | Direct requirement | High | RER | Direct/binding-scope claim. Requires legal expert review of the binding scope and of the mapping of a bindi... |
| PQC-X048 | NSA CNSA 2.0 → ISO/IEC 27001:2022 A.8.24 | Direct requirement | High | RER | Direct/binding-scope claim. Requires legal expert review of the binding scope and of the mapping of a bindi... |
| PQC-X049 | NSA CNSA 2.0 → ISO/IEC 42001:2023 6.1.2 | Interpretive | Low | RER | Interpretive relationship: the link is this workstream's reasoned reading; the destination says nothing abo... |
| PQC-X050 | Executive Order 14412 / OMB M-26-15 → ISO/IEC 27001:2022 A.5.31 | Direct requirement | Medium | RER | Direct/binding-scope claim. Requires legal expert review of the binding scope and of the mapping of a bindi... |
| PQC-X051 | Executive Order 14412 / OMB M-26-15 → NIST SP 800-37 Rev. 2 (RMF) Prepare | Direct requirement | Medium | RER | Direct/binding-scope claim. Requires legal expert review of the binding scope and of the mapping of a bindi... |
| PQC-X052 | Executive Order 14412 / OMB M-26-15 → NIST SP 800-161 Rev. 1 Update 1 SR-5 | Indirect | Medium | VWL | EO 14412 FAR-rulemaking direction verified; SR-5 (Acquisition Strategies, Tools, and Methods) title verifie... |
| PQC-X053 | Executive Order 14412 / OMB M-26-15 → NIST SP 800-53 Rev. 5 CM-8 | Direct requirement | Medium | RER | Direct/binding-scope claim. Requires legal expert review of the binding scope and of the mapping of a bindi... |
| PQC-X054 | IETF RFC 10024 → NIST SP 800-53 Rev. 5 SC-8 | Technical dependency | Medium | VWL | RFC 10024 verified live (Standards Track, Aug 2026; X25519MLKEM768, SecP256r1MLKEM768, SecP384r1MLKEM1024) ... |
| PQC-X055 | IETF RFC 10024 → NIST SP 800-53 Rev. 5 SC-8(1) | Technical dependency | Medium | VWL | RFC 10024 + SC-8(1) verified; 1,216-byte X25519MLKEM768 client share verified in RFC 10024 Sec. 4.1. Limita... |
| PQC-X056 | IETF RFC 10024 → NIST CSF 2.0 (CSWP 29) PR.DS-02 | Indirect | Medium | VWL | RFC 10024 + CSF PR.DS-02 verified live. Limitation: no human expert sign-off; automated + live-source revie... |
| PQC-X057 | IETF RFC 10024 → ISO/IEC 27001:2022 A.8.24 | Indirect | Medium | VWL | RFC 10024 + A.8.24 verified; relationship conservative. ISO 27001/27002 control text verified via published... |
| PQC-X058 | IETF RFC 10024 → ISO/IEC 27002:2022 A.8.24 | Indirect | Medium | VWL | RFC 10024 + 27002 8.24 verified. ISO 27001/27002 control text verified via published listings only (paywall... |
| PQC-X059 | IETF RFC 10024 → NIS2 (Directive (EU) 2022/2555) Art. 21(2)(j) | Indirect | High | VWL | NIS2 Art. 21(2)(j) verified live; hybrid TLS as the transport underpinning secured communications is a soun... |
| PQC-X060 | IETF RFC 10024 → ISO/IEC 27001:2022 A.8.20 | Indirect | Low | RER | Weak link: the row itself states A.8.20 (Network security) and RFC 10024 are "adjacent, not overlapping". E... |
| PQC-X061 | IETF RFC 10024 → GDPR (Regulation (EU) 2016/679) Art. 32(1)(a) | Indirect | High | VWL | GDPR Art. 32(1)(a) verified live; hybrid TLS 1.3 as a defensible "state of the art" choice is correctly hed... |
| PQC-X062 | IETF RFC 10024 → NIS2 (Directive (EU) 2022/2555) Art. 21(2)(e) | Indirect | High | VWL | NIS2 Art. 21(2)(e) verified live; requiring hybrid support in new acquisitions is a sound reading of the ac... |
| PQC-X063 | IETF RFC 10024 → DORA RTS (Delegated Regulation (EU) 2024/1774) Art. 6 | Indirect | Medium | VWL | DORA RTS Art. 6 verified live (encryption policy incl. data in transit and internal/external traffic); row ... |
| PQC-X064 | IETF RFC 9954 → NIST SP 800-53 Rev. 5 SC-12 | Technical dependency | Medium | VWL | RFC 9954 verified live (Informational, Jul 2026) + SC-12 verified. Limitation: no human expert sign-off; au... |
| PQC-X065 | IETF RFC 9954 → NIST SP 800-53 Rev. 5 SC-13 | Indirect | Medium | VWL | RFC 9954 + SC-13 verified; "implementable in a FIPS-approved way (per RFC 10024 Sec. 5)" verified in RFC 10... |
| PQC-X066 | IETF RFC 9954 → ISO/IEC 27001:2022 A.8.24 | Indirect | Medium | VWL | RFC 9954 + A.8.24 verified. ISO 27001/27002 control text verified via published listings only (paywalled st... |
| PQC-X067 | IETF RFC 10073 → NIST SP 800-53 Rev. 5 SC-17 | Technical dependency | Medium | VWL | RFC 10073 verified live (Standards Track, Nov 2026; composite ML-DSA with RSASSA-PKCS1-v1_5, RSASSA-PSS, EC... |
| PQC-X068 | IETF RFC 10073 → NIST SP 800-53 Rev. 5 SC-13 | Indirect | Medium | VWL | RFC 10073 + SC-13 verified; row correctly notes composite use does not by itself establish compliance. Limi... |
| PQC-X069 | IETF RFC 10073 → ISO/IEC 27001:2022 A.8.24 | Indirect | Medium | VWL | RFC 10073 + A.8.24 verified. ISO 27001/27002 control text verified via published listings only (paywalled s... |
| PQC-X070 | IETF RFC 10073 → NIST CSF 2.0 (CSWP 29) PR.DS-06 | Indirect | Medium | VWL | RFC 10073 + CSF PR.DS-06 verified live. Limitation: no human expert sign-off; automated + live-source revie... |
| PQC-X071 | NIST SP 800-56C Rev. 2 → NIST SP 800-53 Rev. 5 SC-12 | Technical dependency | Medium | VWL | SP 800-56C Rev. 2 (Aug 2020) hybrid shared secret Z' = Z || T verified verbatim live + SC-12 verified. Limi... |
| PQC-X072 | NIST SP 800-56C Rev. 2 → NIST SP 800-53 Rev. 5 SC-13 | Indirect | Medium | VWL | SP 800-56C Rev. 2 verified as X071 + SC-13 verified. Limitation: no human expert sign-off; automated + live... |
| PQC-X073 | NIST SP 800-227 → NIST SP 800-53 Rev. 5 SC-12 | Technical dependency | Medium | VWL | SP 800-227 final (18 Sep 2025) Sec. 4.6 multi-algorithm KEMs verified live + SC-12 verified. Limitation: no... |
| PQC-X074 | NIST SP 800-227 → NIST SP 800-53 Rev. 5 SC-13 | Indirect | Medium | VWL | SP 800-227 Sec. 4.6 verified as X073 + SC-13 verified; row correctly states SP 800-227 imposes no requireme... |
| PQC-X075 | NIST SP 800-227 → ISO/IEC 27001:2022 A.8.24 | Indirect | Medium | VWL | SP 800-227 Sec. 4.6 verified as X073 + A.8.24 verified. ISO 27001/27002 control text verified via published... |
| PQC-X076 | IETF draft-ietf-ipsecme-ikev2-mlkem-09 → NIST SP 800-53 Rev. 5 SC-8 | Research hypothesis | Low | VWL | Correction applied in this pass: source updated from superseded draft-08 (27 Jun 2026, expiring 29 Dec 2026... |
| PQC-X077 | IETF draft-ietf-ipsecme-ikev2-mlkem-09 → NIST CSF 2.0 (CSWP 29) PR.DS-02 | Research hypothesis | Low | VWL | Correction applied in this pass: draft-08 superseded by draft-09, as X076. Relationship remains Research hy... |
| PQC-X078 | IETF draft-ietf-ipsecme-ikev2-mlkem-09 → ISO/IEC 27001:2022 A.8.24 | Research hypothesis | Low | VWL | Correction applied in this pass: draft-08 superseded by draft-09, as X076. Relationship remains Research hy... |
| PQC-X079 | NIST FIPS 206 (FN-DSA) - IN DEVELOPMENT → NIST SP 800-53 Rev. 5 SC-13 | Research hypothesis | Low | RER | Research hypothesis: FIPS 206 (FN-DSA) not published and no public draft as of Dec 2026 (verified via Dec 2... |
| PQC-X080 | NIST FIPS 206 (FN-DSA) - IN DEVELOPMENT → ISO/IEC 27001:2022 A.8.24 | Research hypothesis | Low | RER | Research hypothesis: as X079; an A.8.24 approved-algorithm list must not name FN-DSA as approved. Requires ... |
| PQC-X081 | NIST HQC (second KEM) - IN DEVELOPMENT → NIST SP 800-53 Rev. 5 SC-12 | Research hypothesis | Low | RER | Research hypothesis: HQC selected 11 Mar 2025 (NIST IR 8545) verified; no public draft as of 30 Nov 2026; F... |
| PQC-X082 | NIST HQC (second KEM) - IN DEVELOPMENT → ISO/IEC 27001:2022 A.8.24 | Research hypothesis | Low | RER | Research hypothesis: as X081; an A.8.24 approved-algorithm list must not name HQC as approved. Requires cry... |
| PQC-X083 | NIST IR 8547 (final) → ISO/IEC 27001:2022 A.8.24 | Indirect | Medium | VWL | IR 8547 Sec. 3.2 hybrid discussion verified live + A.8.24 verified; row correctly notes neither document ma... |
| PQC-X084 | NIST IR 8547 (final) → NIST SP 800-53 Rev. 5 SC-12 | Indirect | Medium | VWL | IR 8547 Sec. 3.2 verified as X083 + SC-12 verified. Limitation: no human expert sign-off; automated + live-... |
| PQC-X085 | NIST FIPS 203 → NIST SP 800-161 Rev. 1 Update 1 SR-6 | Interpretive | Low | RER | Interpretive relationship: the link is this workstream's reasoned reading; the destination says nothing abo... |
| PQC-X086 | NIST FIPS 204 → NIST SP 800-161 Rev. 1 Update 1 SR-11 | Interpretive | Low | RER | Interpretive relationship: the link is this workstream's reasoned reading; the destination says nothing abo... |
| PQC-X087 | NIST IR 8547 (final) → NIST SP 800-161 Rev. 1 Update 1 SR-3 | Interpretive | Low | RER | Interpretive relationship: the link is this workstream's reasoned reading; the destination says nothing abo... |
| PQC-X088 | NIST IR 8547 (final) → GDPR (Regulation (EU) 2016/679) Art. 25(1) | Interpretive | Low | RER | Interpretive relationship: the link is this workstream's reasoned reading; the destination says nothing abo... |
| PQC-X089 | NIST FIPS 204 → ISO/IEC 42001:2023 A.10.2 | Interpretive | Low | RER | Interpretive relationship: the link is this workstream's reasoned reading; the destination says nothing abo... |
| PQC-X090 | NIST FIPS 203 → ISO/IEC 42001:2023 A.4.3 | Interpretive | Low | RER | Interpretive relationship: the link is this workstream's reasoned reading; the destination says nothing abo... |
| PQC-X091 | NIST IR 8547 (final) → NIST SP 800-161 Rev. 1 Update 1 SR-1 | Interpretive | Low | RER | Interpretive relationship: the link is this workstream's reasoned reading; the destination says nothing abo... |
| PQC-X092 | NIST IR 8547 (final) → NIST SP 800-53 Rev. 5 SC-7 | Interpretive | Low | RER | Interpretive relationship: the link is this workstream's reasoned reading; the destination says nothing abo... |
| PQC-X093 | NIST FIPS 203 → NIST CSF 2.0 (CSWP 29) PR.AA-01 | Interpretive | Low | RER | Interpretive relationship: the link is this workstream's reasoned reading; the destination says nothing abo... |
| PQC-X094 | NIST IR 8547 (final) → NIST CSF 2.0 (CSWP 29) PR.DS-10 | Interpretive | Low | RER | Interpretive relationship: the link is this workstream's reasoned reading; the destination says nothing abo... |
| PQC-X095 | NIST IR 8547 (final) → NIST SP 800-37 Rev. 2 (RMF) Select | Interpretive | Medium | RER | Interpretive relationship: the link is this workstream's reasoned reading; the destination says nothing abo... |
| PQC-X096 | NIST IR 8547 (final) → NIST SP 800-37 Rev. 2 (RMF) Assess | Interpretive | Medium | RER | Interpretive relationship: the link is this workstream's reasoned reading; the destination says nothing abo... |
| PQC-X097 | NIST IR 8547 (final) → NIST SP 800-37 Rev. 2 (RMF) Implement | Interpretive | Medium | RER | Interpretive relationship: the link is this workstream's reasoned reading; the destination says nothing abo... |
| PQC-X098 | NIST FIPS 203 → NIST SP 800-161 Rev. 1 Update 1 SR-1 | Interpretive | Low | RER | Interpretive relationship: the link is this workstream's reasoned reading; the destination says nothing abo... |
| PQC-X099 | NIST FIPS 204 → GDPR (Regulation (EU) 2016/679) Art. 32(1)(b) | Interpretive | Low | RER | Interpretive relationship: the link is this workstream's reasoned reading; the destination says nothing abo... |
| PQC-X100 | NSA CNSA 2.0 → NIST SP 800-161 Rev. 1 Update 1 SR-5 | Interpretive | Low | RER | Interpretive relationship: the link is this workstream's reasoned reading; the destination says nothing abo... |

Full review notes are in `pqc/crosswalk/review_status.csv`.

## 8. Validation after review

`python3 pqc/validation/validate_pqc.py` run after the corrections and the sidecar were
added — **62/63 checks pass**. The single failure is:

- `!! csv pqc/standards/source_catalogue.csv: no ragged rows — rows [34, 47, 75]`

That file is in `pqc/standards/`, outside this phase's ownership, and was **not modified in
this pass** — the ragged rows are pre-existing data (header has 11 columns; rows 34, 47 and
75 carry 13, 15 and 12 fields respectively, apparently unquoted commas in notes fields).
It is flagged here for the coordinator / owning phase; it was not fixed in this pass and no
validator expectation was weakened. The sidecar `review_status.csv` and the corrected
`pqc-crosswalk.csv` are both well-formed (uniform widths, no ragged rows) and introduce no
new check failures.
