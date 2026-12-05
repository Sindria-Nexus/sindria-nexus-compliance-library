# Cross-Framework Analysis — Which Frameworks Address PQC, and How

> **NOT YET ATTORNEY-REVIEWED. NOT YET EXPERT-REVIEWED.** Research analysis,
> not legal advice. Status claims verified live 2026-12-04; see §7 for what
> was not verified.

## 1. The headline finding

**No general framework in this crosswalk explicitly requires post-quantum
cryptography for the private sector.** The only instruments that name PQC
algorithms and dates are US federal/NSS instruments with narrowly bound
populations. Every other framework in scope requires cryptography *generally*,
key management, or risk-based measures — and PQC reaches an organisation
through its own risk assessment, through procurement, or through a regulator's
expectations, not through the framework's text. Any vendor or consultant who
tells a private-sector client that "NIS2 / DORA / GDPR / ISO 27001 requires
ML-KEM" is overstating the position. This section says exactly what each
framework does and does not do.

## 2. Explicit vs indirect, framework by framework

### 2.1 Explicit PQC requirements (binding, narrow population)

| Instrument | What it explicitly requires | Who is bound | Dates |
|---|---|---|---|
| **NSA CNSA 2.0** (CSA PP-22-1338, Sep 2022; FAQ v2.2 Oct 2026; CNSSP 15) | ML-KEM-1024, ML-DSA-87, AES-256, SHA-384/512, LMS/XMSS for firmware/software signing | National Security Systems (NSS) and their vendors | New NSS acquisitions CNSA 2.0-compliant from **1 Jan 2027**; equipment that cannot support CNSA 2.0 phased out by **31 Dec 2030**; CNSA 2.0 mandated by **31 Dec 2031**; all NSS quantum-resistant by 2035 (NSM-10 goal) |
| **EO 14412 / OMB M-26-15** (Jun 2026) | PQC for key establishment, then signatures, for federal high-value assets (HVAs) and high-impact systems; CBOM minimum elements to be published | Federal agencies; federal contractors via forthcoming FAR rulemaking | Key establishment **31 Dec 2030**; signatures **31 Dec 2031**; FAR proposed rule due ~19 Dec 2026; CBOM minimum elements due ~19 Mar 2027 |
| **NIST IR 8547 (final, 27 Oct 2026)** | Transition schedule: all quantum-vulnerable public-key algorithms deprecated after 2030, disallowed under NIST standards/guidelines after 2035; ML-KEM-768 recommended default | Nobody directly — it is NIST guidance, but federal policy (EO 14412, M-26-15) points agencies at it, and procurement carries it outward | Deprecate after **2030**; disallow after **2035** (all key sizes — the final widened the draft, which deprecated only 112-bit strengths after 2030) |

### 2.2 Indirect — cryptography required, PQC unnamed

| Framework | What it actually requires | How PQC enters | PQC date? |
|---|---|---|---|
| **NIS2, Art. 21** | Art. 21(2)(h): policies and procedures on cryptography/encryption; Art. 21(2)(d) supply chain; (e) acquisition security; (i) asset management; (j) MFA/secured communications; Art. 21(1) proportionality | An entity's own risk analysis may conclude its cryptography must be quantum-resistant; the cryptography policy is the vehicle. No algorithm is named. | None in the Directive. Note the NIS Cooperation Group PQC roadmap (Jun 2025, recommendation, not law): national plans by end-2026, high-risk uses migrated by end-2030, rest as far as feasible by end-2035. |
| **DORA, Art. 9 + RTS (EU) 2024/1774 Arts. 6–7** | Art. 9(4)(d): key protection, encryption per classification and risk assessment; RTS Art. 6: documented encryption/cryptographic-controls policy with selection criteria and crypto-change provisions (Art. 6(4)); Art. 7: full key lifecycle and certificate register | The Art. 6(4) crypto-change provision is the strongest PQC hook in EU financial regulation: it requires provisions to update/change cryptographic technology as cryptanalysis develops. Still no algorithm or date. | None. DORA applied 17 Jan 2025; no PQC deadline. |
| **GDPR, Arts. 5(1)(f), 25, 32** | Art. 32(1)(a): encryption as an *example* of an appropriate measure "as appropriate"; "state of the art" and risk-proportionality test; Art. 32(1)(d) regular testing | A controller whose personal data has a long confidentiality lifetime may judge PQC to be "state of the art" for that data. That is a risk judgement, not a duty to deploy ML-KEM. | None. |
| **ISO/IEC 27001:2022 / 27002:2022** | A.8.24: rules for effective use of cryptography including key management; A.5.31: legal/regulatory requirements; Clause 6.1: risk actions | The approved-algorithm list under A.8.24 is where ML-KEM/ML-DSA/hybrid choices are recorded; A.5.31 is where binding PQC duties (CNSA 2.0, EO 14412, contracts) are registered. | None in the standard. |
| **NIST CSF 2.0** | Outcome-based subcategories: PR.DS-01/02/10/11 (data protection), PR.DS-06 (integrity checking), PR.AA-01 (identities/credentials), ID.AM-01 (inventories), GV.SC (supply chain) | PQC is a means to the outcome for long-lived data; the inventory outcome (ID.AM-01) is the foundation of the cryptographic inventory. | None. |
| **NIST SP 800-53 Rev. 5** | SC-8/SC-8(1) transmission protection; SC-12 key establishment/management; SC-13 cryptographic protection (FIPS-approved crypto); SC-17 PKI certificates; SC-28 at-rest protection; CM-8 component inventory; SR family supply chain | SC-13 is the sharpest hook: it requires FIPS-approved cryptography, and FIPS 203/204/205 are the FIPS-approved PQC options. But SC-13 accepts *any* approved algorithm, so it does not mandate PQC. | None in Rev. 5. (SP 800-131A revision, promised by IR 8547, may add dates — not yet published.) |
| **NIST RMF (SP 800-37 Rev. 2)** | Seven-step process: Prepare, Categorize, Select, Implement, Assess, Authorize, Monitor | PQC transition planning sits in Prepare (P-2/P-3), control tailoring in Select (S-1…S-6), and migration tracking in Monitor (M-1…M-7). The RMF is algorithm-neutral. | None. |
| **NIST SP 800-161 Rev. 1 Upd. 1** | SR-1 policy, SR-3 controls/processes, SR-5 acquisition strategies, SR-6 supplier assessments, SR-11 component authenticity | PQC readiness (roadmaps, CBOMs, validation) is a supplier-assessment and acquisition question. | None. |
| **ISO/IEC 42001:2023** | AI risk assessment (6.1.2), impact assessment (6.1.4), data provenance (A.7.5), suppliers (A.10.3), responsibility allocation (A.10.2), data resources (A.4.3) | Interpretive only: quantum risk to AI data and supplier PQC readiness can be assessed inside 42001 processes. 42001 says nothing about cryptography. | None. |

### 2.3 Guidance that is not law (but shapes expectations)

- **ENISA** ("Post-Quantum Cryptography: Current State and Quantum Mitigation",
  2021; "Integration Study", 2022): recommends inventory, risk assessment,
  algorithm agility, PQC-aware new protocols, and hybrid deployment. EU-level
  guidance, not binding on any organisation.
- **NIS Cooperation Group Roadmap on PQC** (June 2025): member-state milestones
  (national plans end-2026; high-risk uses migrated end-2030; rest as far as
  feasible end-2035). Recommendation to Member States, not law; its April 2026
  FAQ says NIS2-covered organisations should at minimum build a cryptographic
  inventory and dependency map, involve suppliers, and carry out a quantum risk
  analysis. (Verified via secondary reporting only — see §7.)
- **UK NCSC PQC migration timelines** (March 2025 per secondary reporting):
  discovery and initial plan by 2028, highest-priority migrations by 2031,
  complete migration by 2035. Guidance, not law. (Verified via secondary
  reporting only.)
- **BSI (Germany) and ANSSI (France)**: both recommend hybrid use in certain
  contexts — cited as [BSI2021] and [ANSSI2024] in RFC 10073, which notes
  "certain jurisdictions have recommended that ML-DSA be used exclusively
  within a PQ/T hybrid framework". National positions; not verified in detail
  in this pass.
- **EU Quantum Act** (proposed 25 Nov 2026 per secondary reporting): would make
  some PQC elements binding, including post-quantum procurement rules for
  public bodies. A proposal, not law. Not verified in this pass.

## 3. Where the gaps are

1. **No private-sector PQC deadline exists anywhere in the frameworks mapped.**
   The only dates are federal/NSS (2027/2030/2031/2035) and the EU roadmap's
   recommended milestones. An organisation that waits for a binding private-
   sector deadline will be late: the binding mechanism that will actually
   reach it is procurement (FAR rulemaking, NSS acquisition rules, customer
   contracts, DORA/NIS2 supervisory expectations), not a framework revision.
2. **CBOM minimum elements do not exist yet.** EO 14412 directs CISA/NIST to
   publish them by ~19 Mar 2027. Until then, no organisation can claim a
   standards-compliant CBOM; inventories should be built in a CBOM-capable
   format (CycloneDX cryptographic-asset) and labelled as pre-guidance.
3. **No framework governs hybrid-crypto risk.** Hybrids are standardised
   (RFC 9954, RFC 10024, RFC 10073) but no destination framework says when a
   hybrid is required, when it may be retired, or how to evidence that the
   combiner is sound. The risk is silent downgrade to classical-only
   operation, which no framework's monitoring control currently names.
4. **IKEv2/VPN migration has no final standard.** The ML-KEM IKEv2 draft
   (draft-08, expires 29 Dec 2026) is the only vehicle; RFC 9370 (multiple key
   exchanges in IKEv2) was not re-verified in this pass. VPN estates are
   therefore the least standardised part of the migration.
5. **Signature migration lags key establishment everywhere.** Key exchange has
   a deployed default (X25519MLKEM768, RFC 10024, IANA Recommended: Y) and
   broad browser/cloud deployment; certificates and signatures have no
   equivalent default — pure ML-DSA in TLS is Informational (draft-ietf-tls-
   mldsa, RFC Editor queue), composite ML-DSA is new (RFC 10073, Nov 2026),
   and FIPS 206 (FN-DSA) is unpublished. IR 8547 still calls the signature
   migration the harder problem.
6. **Constrained/embedded devices (PQC-C22) have no mapping.** No destination
   control in this crosswalk addresses device constraints (key/signature
   sizes, stateful-signature state management on devices, firmware update
   channels). This is a known gap, not an oversight: the frameworks are
   silent and the IETF constrained-device work is still a draft.
7. **ISO 42001 has no cryptographic content.** The AI-governance link is
   entirely interpretive (7 rows, all Low confidence). If the hub's AI
   customers ask "does 42001 require PQC?", the honest answer is no — but
   their AI risk assessment can and should consider it.
8. **Crypto-agility is required nowhere as a testable control.** DORA RTS
   Art. 6(4) comes closest (provisions to change cryptographic technology).
   Everywhere else, agility is implied by "approved algorithms" lists and key
   lifecycle controls, and is evidenced only by demonstrated swaps — which
   almost nobody tests.

## 4. Where guidance conflicts

| # | Conflict | Positions | How this crosswalk records it |
|---|---|---|---|
| 1 | **Hybrid vs pure PQC** | NSA/CNSA 2.0 does **not** require hybrids for NSS (pure ML-KEM-1024/ML-DSA-87 is the NSS end state); BSI/ANSSI recommend hybrid use; ENISA recommends hybrid deployment; NIST IR 8547 §3.2 accommodates hybrids and FIPS 140 validation accepts them if at least one component is approved. | Rows state the position per source; the hybrid analysis (`HYBRID_CRYPTOGRAPHY.md` §2) treats hybrid as the transition default, not a mandate, and records that a hybrid is not automatically compliant. |
| 2 | **Which ML-KEM parameter set is "the" default** | NIST IR 8547 (final): ML-KEM-768 is the recommended default. CNSA 2.0: ML-KEM-1024 (Level V) only. RFC 10024: X25519MLKEM768 is the IANA-Recommended group. | All three are recorded with their scopes; they do not contradict each other once scope is stated (general default vs NSS vs TLS deployment), but a reader who strips scope will misquote them. |
| 3 | **Composite ML-DSA status** | One secondary tracker (checked Oct 2026) listed draft-ietf-lamps-pq-composite-sigs as "Approved, RFC pending, no RFC number yet". The RFC Editor confirms RFC 10073 (Nov 2026, Standards Track). | Resolved in favour of the RFC Editor (verified live 2026-12-04); the stale tracker entry is noted in the affected rows' regulatory reference. |
| 4 | **TLS hybrid draft status** | A sibling workstream's draft notes the TLS hybrid document as "IESG-approved, RFC number NOT verified". The RFC Editor confirms RFC 10024 (Aug 2026, Standards Track) and RFC 9954 (Jul 2026, Informational). | Resolved: RFC 10024 is a published Standards Track RFC and RFC 9954 is a published Informational RFC; verified live 2026-12-04 from rfc-editor.org. |
| 5 | **FIPS 206 (FN-DSA) status** | One secondary source says the FN-DSA draft was "submitted for approval Aug 28, 2025" with final expected late 2026/early 2027. Another (checked 4–5 Nov 2026) says no public draft was listed on the NIST site and IR 8547 says only that a Falcon-derived FIPS is in development. | Recorded as in development with conflicting secondary reporting; rows are Research hypothesis / Low confidence. No date is asserted. |
| 6 | **IR 8547 deprecation scope** | The Nov 2024 draft deprecated only 112-bit quantum-vulnerable algorithms after 2030. The Oct 2026 final deprecates **all** of them after 2030, regardless of key size. | The final governs; the change is recorded here and in the methodology. Any material citing the draft's narrower scope is out of date. |
| 7 | **CNSA 2.0 timeline — two versions** | The Sep 2022 advisory gives per-equipment-type dates (support/prefer 2025–2030, exclusive 2030–2033). The Oct 2026 FAQ v2.2 (via CNSSP 15) gives the binding gates (new acquisitions 1 Jan 2027; phase-out 31 Dec 2030; mandated 31 Dec 2031). | Both are recorded; the FAQ/CNSSP 15 dates are the binding ones and are used in the crosswalk rows. |
| 8 | **QKD vs PQC** | Some vendors present QKD as a PQC alternative. NSA's position (verified live): QKD is not recommended for NSS, is a partial solution (key distribution only), needs special-purpose equipment and trusted relays, and NSA does not anticipate certifying QKD products. | No QKD rows; the distinction is stated in the methodology and hybrid document. |
| 9 | **"Recommended" status of pure ML-KEM in TLS** | Pure ML-KEM groups (draft-ietf-tls-mlkem) are Informational and marked Recommended: N in the IANA registry, while hybrid X25519MLKEM768 is Recommended: Y. Some commentators treat pure ML-KEM as the cleaner target; the IETF registry does not. | Recorded in the hybrid analysis (§4); not a crosswalk row (the draft is not a destination-mapped source). |

## 5. What "explicit" would look like — and why it matters for the hub

A framework addresses PQC *explicitly* only if it names a PQC algorithm, a
parameter set, or a PQC migration date. By that test, in this crosswalk:

- **Explicit:** CNSA 2.0, EO 14412 / OMB M-26-15, NIST IR 8547 (schedule only,
  not binding), and the IETF/NIST hybrid specifications themselves.
- **Indirect only:** NIS2, DORA (+RTS), GDPR, ISO 27001/27002, CSF 2.0,
  SP 800-53, RMF, SP 800-161, ISO 42001.

For the planned Intelligence-section hub and its grounded AI chat, this
distinction is load-bearing: the chat must never answer "does NIS2 require
ML-KEM?" with anything but "no — NIS2 requires cryptography policies; ML-KEM
is one way to satisfy them, and here is the evidence your policy needs". Every
crosswalk row's relationship type and applicability column exist to make that
answer generatable from the data rather than from the model's priors.

## 6. Summary table — framework posture at a glance

| Framework | Names PQC? | Names a PQC date? | Binding PQC duty? | PQC entry point |
|---|---|---|---|---|
| CNSA 2.0 | Yes (ML-KEM-1024, ML-DSA-87, LMS/XMSS) | Yes (2027/2030/2031) | Yes — NSS only | Direct requirement |
| EO 14412 / M-26-15 | Yes (NIST PQC FIPS) | Yes (2030/2031) | Yes — federal only | Direct requirement |
| NIST IR 8547 | Yes (schedule + defaults) | Yes (2030/2035) | No (guidance) | Risk input / schedule |
| NIS2 | No | No | No | Risk analysis + Art. 21(2)(h) policy |
| DORA / RTS | No | No | No | RTS Art. 6(4) crypto-change provision |
| GDPR | No | No | No | Art. 32 "state of the art" judgement |
| ISO 27001/27002 | No | No | No | A.8.24 approved-algorithm list; A.5.31 register |
| NIST CSF 2.0 | No | No | No (voluntary) | Outcomes (PR.DS, ID.AM-01) |
| SP 800-53 Rev. 5 | No | No | No (federal baseline) | SC-13 approved crypto; SC-12/SC-8/SC-17 |
| RMF | No | No | No (federal process) | Prepare / Select / Monitor |
| SP 800-161 | No | No | No | SR-5/SR-6 supplier questions |
| ISO 42001 | No | No | No | Interpretive (risk + suppliers) |

## 7. What was not verified in this pass

- ENISA report texts (only secondary summaries read); NCSC UK PQC timelines
  and the NIS Cooperation Group roadmap/FAQ (secondary reporting only); BSI
  TR-02102 and ANSSI PQC positions (cited via RFC 10073 references only);
  the EU Quantum Act proposal (secondary reporting only); Spain's national
  roadmap (secondary reporting only).
- RFC 9370 (multiple key exchanges in IKEv2) — mentioned in the hybrid
  analysis as UNVERIFIED.
- SP 800-208 (LMS/XMSS) publication date — not re-verified; cited only via
  CNSA 2.0 for the LMS/XMSS requirement.
- FIPS 206 date claims — conflicting secondary reporting, recorded as such.
- DORA RTS Arts. 6–7 text — verified via secondary explainers quoting the
  RTS, not from EUR-Lex directly.
- ISO 27001/27002 standard text — paywalled; control names verified via
  published listings (see methodology §5).
- SP 800-53 CM-8 title and GDPR Art. 25(1) text — not re-verified live;
  flagged Low confidence in the affected rows.
