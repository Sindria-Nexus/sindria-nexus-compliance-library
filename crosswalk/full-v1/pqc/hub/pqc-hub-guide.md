# Post-Quantum Cryptography: A Hub Guide

> **Status of this guide.** Statuses are as of **4 December 2026**,
> verified against the sources listed in
> [`../standards/source_catalogue.csv`](../standards/source_catalogue.csv)
> and the verified timeline in
> [`pqc-timeline.md`](pqc-timeline.md). This guide is **not legal
> advice** and **not a certification** of any kind: it explains what
> the published standards and guidance say, and where the binding
> duties actually sit. Nothing here certifies a product, an
> organisation, or a migration as compliant. Crosswalk mappings in
> this package are unreviewed — expert review required — and this
> guide does not rely on them for any claim about what a framework
> requires.

> **Dated 5 December 2026 — hub content verified 4 December 2026.**
> The dates below were verified 4 December 2026; this note is dated
> 5 December 2026 and does not imply re-verification.

## Upcoming dates

Near-term first, then the major horizons. Each entry says what it
binds — none of these is a general private-sector obligation.

- **~19 Dec 2026 — FAR Council proposed rule due** (EO 14412 §6(c),
  180-day clock from 22 Jun 2026). A *proposed* rule requiring covered
  federal contractors to meet NIST PQC standards (FIPS) by 31 Dec 2030.
  Due, not issued, not in force. Binds: federal contractors, once final.
- **1 Jan 2027 — CNSA 2.0 required in all new NSS acquisitions**
  (CNSSP 15, per FAQ v2.2 Oct 2026). Binds: National Security Systems
  only.
- **15 Mar 2027 — Chrome stops trusting ECDSA P-256 CA keys.** The
  rule covers CA keys in the certificate chain, not a site's own leaf
  key. Binds: browsers (Chrome).
- **~19 Mar 2027 — CISA/NIST CBOM minimum elements due, and second FAR proposed rule due** (EO 14412
  §5(d) and §6(d), 270-day clocks). The minimum elements for a cryptographic bill
  of materials; not yet published, so no CBOM compliance claim is
  possible today. The second FAR rule would amend FAR requirements and contract
  clauses so contractor vulnerability disclosure programs cover cryptographic
  vulnerabilities, including testing for lack of encryption and the use of
  non-FIPS approved algorithms. Binds: federal agencies (and contractors preparing
  for federal procurement).
- **27 Mar 2027 — X-Wing Internet-Draft expires**
  (`draft-connolly-cfrg-xwing-kem-11`). A draft expiry, not an
  obligation — the draft lapses unless revised or advanced.
- **31 Dec 2030 — three horizons converge:** NSS equipment/services
  unable to support CNSA 2.0 are phased out; federal HVAs/high-impact
  systems move to PQC key establishment (EO 14412), and covered federal
  contractors must comply with NIST PQC FIPS under the FAR rule; NIST
  IR 8547 deprecates classical public-key algorithms at all strengths.
  Binds: NSS / federal / standards schedule respectively.
- **31 Dec 2031 — CNSA 2.0 mandated for NSS use; EO 14412 digital
  signatures for federal HVAs/high-impact systems.** Binds: NSS /
  federal.
- **After 2035 — NIST IR 8547 disallows classical public-key
  algorithms** under NIST standards and guidelines. A standards
  schedule, not a legal deadline.

## 1. What post-quantum cryptography is — and is not

**Post-quantum cryptography (PQC)** is public-key cryptography
designed to resist attack by a cryptographically relevant quantum
computer. It runs on ordinary (classical) computers: new
mathematical problems, same hardware. The three NIST-standardised
algorithms — ML-KEM, ML-DSA and SLH-DSA — are classical algorithms
you can deploy today in software and firmware.

**PQC is not quantum key distribution (QKD).** QKD uses quantum
physics (photons, dedicated links) to agree keys; PQC uses
mathematics on classical machines. They solve different problems,
they are not interchangeable, and no standard in this package
requires QKD. If a vendor sells you "quantum-safe" hardware that
only does QKD, it has not sold you PQC.

**A KEM is not encryption.** A key-encapsulation mechanism (KEM)
such as ML-KEM establishes a shared secret between two parties; it
does not encrypt your data. The shared secret is then used with a
symmetric cipher (for example AES) to encrypt. Saying "we use
ML-KEM encryption" is wrong in the same way as saying "we use
Diffie-Hellman encryption" — the KEM replaces the key exchange, not
the cipher. Your AES keys and data-at-rest encryption are not
themselves broken by a quantum computer; Grover's algorithm only
halves the effective strength of symmetric cryptography, so AES-256
remains sound.

**PQC is not "quantum-proof".** The standardised algorithms are the
best current answer to a threat whose arrival date is unknown. They
were selected through NIST's multi-round public competition, and
they may themselves be revised as cryptanalysis advances. "Quantum
resistant" means resistant to known quantum attacks — not immune to
all future ones. Crypto agility (Section 4) matters precisely
because the answer may change again.

**Why it matters now, before any quantum computer exists.** The
threat is *harvest now, decrypt later*: an adversary can record
encrypted traffic today and decrypt it when a capable quantum
computer arrives. Data with a long secrecy lifetime — health
records, state secrets, long-term contracts, intellectual property
— is already at risk even if the quantum computer is a decade away.
That is why the deadlines in Section 5 are set by data lifetime,
not by a predicted breakthrough date.

## 2. The standards at a glance

| Algorithm / document | What it is | Status (4 Dec 2026) |
|---|---|---|
| **ML-KEM** — FIPS 203 | Key-encapsulation mechanism (module-lattice based). The default key-exchange replacement. | **Final, 13 Aug 2024** |
| **ML-DSA** — FIPS 204 | Digital signatures (module-lattice based). The default signature replacement. | **Final, 13 Aug 2024** |
| **SLH-DSA** — FIPS 205 | Digital signatures (stateless hash-based). A conservative backup to ML-DSA. | **Final, 13 Aug 2024** |
| **LMS / XMSS** — SP 800-208 | Stateful hash-based signatures (firmware / code signing). | **Final, Oct 2020** |
| **FN-DSA** — FIPS 206 | Digital signatures (Falcon-derived, lattice based). A second signature option. | **Draft — not final.** Final expected late 2026 / early 2027 per secondary sources; unresolved. |
| **HQC** — future FIPS | Backup KEM (code-based). Selected as a second KEM in case ML-KEM weakens. | **Selected 11 Mar 2025**; NIST expected a draft standard in about a year (~early 2026) and a final standard in ~2027 — an expectation, not a commitment. No public draft had appeared as of 30 Nov 2026, so the draft expectation has already slipped. |
| **SP 800-227** | Guidance on using KEMs safely (security targets, hybrid combiners). | **Final, 18 Sep 2025** |
| **IR 8547** | NIST's transition plan: which classical algorithms go, and when. | **Final, 27 Oct 2026** |
| **CNSA 2.0** (NSA, via CNSSP 15) | The algorithm suite national security systems must use. | **FAQ v2.2, Oct 2026** |
| **RFC 10024** | Hybrid key agreement for TLS 1.3 (ML-KEM + ECDHE groups). | **Standards Track, Aug 2026** |
| **RFC 9954** | The generic hybrid key-exchange framework RFC 10024 applies. | **Informational, Jul 2026** |
| **RFC 9794** | Terminology for hybrid schemes. | **Informational, Jun 2025** |
| **RFC 10073** | Composite ML-DSA signatures for X.509 certificates. | **Standards Track, Nov 2026** |

Three facts in that table catch people out:

- **SLH-DSA is final but excluded from CNSA 2.0.** NIST
  standardised it, and the NSA's national-security suite does not
  permit it for NSS use. "NIST final" and "approved for my use" are
  different questions — always check the suite that governs you.
- **FN-DSA is not final yet.** Do not build a migration plan that
  depends on it being available on a fixed date.
- **RFC 9954 is Informational, not Standards Track.** It is the
  framework RFC 10024 applies; RFC 10024 is the Standards Track
  document. (This package previously misstated RFC 9954's status;
  the correction is recorded in
  [`PASS7-1_CHANGE_MANIFEST.md`](../../PASS7-1_CHANGE_MANIFEST.md).)

The full source list, with verification method per row, is in
[`../standards/source_catalogue.csv`](../standards/source_catalogue.csv).

## 3. Verified timeline (condensed)

The complete timeline — 109 dated rows — is in
[`pqc-timeline.md`](pqc-timeline.md). The milestones that matter
most:

| Date | Event | Who it binds |
|---|---|---|
| 11 Apr 2024 | Commission Recommendation (EU) 2024/1101 — coordinated PQC roadmap | EU Member States (recommendation, not law) |
| 13 Aug 2024 | FIPS 203 / 204 / 205 published (ML-KEM, ML-DSA, SLH-DSA) | — (standards available) |
| 11 Mar 2025 | HQC selected as backup KEM | — (selection) |
| 20 Mar 2025 | UK NCSC publishes PQC migration timelines (2028 / 2031 / 2035) | UK guidance |
| Jun 2025 | EU PQC roadmap published (NIS Cooperation Group) | EU coordination |
| 18 Sep 2025 | SP 800-227 final (KEM guidance) | US federal guidance |
| 23 Jan 2026 | CISA publishes product categories for PQC technologies | US federal procurement signal |
| 22 Jun 2026 | Executive Order 14412 — federal PQC migration | US federal agencies |
| 24 Jun 2026 | OMB M-26-15 — implements EO 14412 (five-phase timeline 2026–2035) | US federal agencies |
| Jun 2026 | RFC 9794 (Informational) | — |
| Jul 2026 | RFC 9954 (Informational) | — |
| Aug 2026 | RFC 10024 (Standards Track) | — |
| Oct 2026 | CNSA 2.0 FAQ v2.2 | NSS |
| 27 Oct 2026 | NIST IR 8547 final | US federal transition plan |
| Nov 2026 | RFC 10073 (Standards Track) | — |
| **1 Jan 2027** | **CNSA 2.0 required in all new NSS acquisitions** | **NSS** |
| **31 Dec 2030** | **NIST deprecates quantum-vulnerable public-key algorithms (all strengths)**; NSS equipment unable to support CNSA 2.0 phased out; federal high-value assets / high-impact systems on PQC key establishment | **NIST standards schedule; NSS; US federal** |
| **31 Dec 2031** | **CNSA 2.0 mandated for NSS use**; federal high-value assets on PQC digital signatures | **NSS; US federal** |
| **2035** | **NIST disallows quantum-vulnerable public-key algorithms**; UK NCSC migration complete; NSM-10 goal | **NIST standards schedule; UK guidance** |

Read the dates with their scope attached. "Deprecated after 2030"
is a NIST standards schedule (IR 8547); it becomes binding on you
only through the regime that governs you — CNSA 2.0 for NSS, EO
14412 / M-26-15 for federal systems, or your own policy. The
timeline file carries a "How to read the deadlines" section that
corrects the common misstatements; read it before quoting a date.

## 4. Migration guidance in plain language

Drawn from the algorithm inventory
([`../algorithm_inventory/`](../algorithm_inventory/)) and the
control taxonomy
([`../control_taxonomy/`](../control_taxonomy/)); the crosswalk
([`../crosswalk/pqc-crosswalk.csv`](../crosswalk/pqc-crosswalk.csv))
is unreviewed and is cited here only for where frameworks touch
cryptography, never as proof of a requirement.

**1. Inventory first.** You cannot migrate what you cannot see.
Build a cryptographic inventory (a CBOM — cryptographic bill of
materials): every place public-key cryptography is used — TLS
endpoints, certificates, code signing, VPNs, email encryption,
backups, embedded devices, third-party libraries, SaaS
dependencies. The inventory schema in this package
([`../asset_schema/`](../asset_schema/)) lists 41 properties
per asset; the 11 required ones are the minimum. Undocumented
crypto — hard-coded keys, vendored libraries, HSM firmware — is
where migrations fail.

**2. Rank by data lifetime, not by system age.** The question is
not "which system is oldest" but "which data must stay secret
longest". Data that must remain confidential past ~2030 goes first:
long-lived records, credentials that cannot be rotated, encrypted
archives. This is the Mosca X+Y>Z logic in the package's risk
model ([`../risk_models/RISK_MODEL.md`](../risk_models/RISK_MODEL.md)):
if the time your data must stay secret (X) plus the time migration
takes (Y) exceeds the time until a quantum computer arrives (Z),
you are already exposed. Z is unknown, which is why the model
reports a range of scenarios rather than a single date.

**3. Build crypto agility before you migrate.** The ability to swap
algorithms without rebuilding the system is worth more than any
single algorithm choice. If your TLS stack, certificate pipeline,
and signing tooling can only do one algorithm, every future change
is a project. Agility means: algorithm identifiers are
configuration, not code; keys are generated and rotated by tooling,
not by hand; and your vendors can tell you which algorithms their
products support.

**4. Hybrid or pure?** Both are legitimate. A *hybrid* combines a
classical algorithm with a PQC one (for example X25519 + ML-KEM in
TLS 1.3, standardised in RFC 10024): if either component holds, the
combination holds. A *pure* deployment uses only the PQC algorithm.
NSA's NSS end state is pure ML-KEM-1024 / ML-DSA-87; BSI, ANSSI and
ENISA recommend hybrid deployment during transition. A hybrid is
not automatically compliant, and a pure deployment is not
automatically risky — the right choice depends on your
interoperability needs and your governing suite. The hybrid
analysis in this package
([`../hybrid/HYBRID_CRYPTOGRAPHY.md`](../hybrid/HYBRID_CRYPTOGRAPHY.md))
sets out the trade-offs per use case.

**5. Start with the highest-leverage changes.** In practice: TLS
termination and public-facing services first (they carry the
harvest-now risk), then code signing and certificates (long-lived
trust anchors), then internal systems, then embedded and long-life
devices last (they are the hardest to update, so start their
planning earliest even if the change comes last).

**6. Do not wait for FN-DSA or HQC.** Build on the three final
algorithms. FN-DSA and HQC are future options, not current
dependencies.

**7. Keep evidence.** Whatever you migrate, record the algorithm,
the standard, the date, and the verification. The evidence
catalogue ([`../evidence_catalogue/`](../evidence_catalogue/)) is the package's model
for how that record should look.

## 5. Who must act, by when

This is the section most often overstated. The honest summary, from
the crosswalk research in this package: **no general framework in
scope explicitly requires PQC for the private sector.** The binding
duties are narrow, and they sit in three places:

**National security systems (NSS) — the hard deadlines.** CNSA 2.0
(via CNSSP 15, FAQ v2.2 Oct 2026) requires ML-KEM-1024 and
ML-DSA-87 (plus LMS/XMSS for stateful hash-based signatures) in NSS.
Gates: CNSA 2.0 required in all **new NSS acquisitions from 1
January 2027**; equipment and services unable to support CNSA 2.0
**phased out by 31 December 2030**; CNSA 2.0 **mandated for use by
31 December 2031**. Signing support and preference applies from
2025, exclusive from 2030. If you sell into NSS, these dates are
your deadlines. SLH-DSA is **not** approved for NSS use despite
being NIST-final.

**US federal civilian systems — the EO 14412 programme.** Executive
Order 14412 (22 June 2026) and OMB memorandum M-26-15 (24 June
2026) run a five-phase federal migration (2026–2035). The headline
gates: PQC key establishment for high-value assets and
high-impact systems by **31 December 2030**; PQC digital signatures
for the same by **31 December 2031**. Federal contractors should
watch the FAR rule directed by the same programme, which will
require covered contractors to comply with the NIST PQC FIPS. The
federal crypto inventories — begun under OMB M-23-02, now continued
under OMB M-26-15, which functionally superseded M-23-02 as
operative civilian guidance (Jun 2026) — run annually until 2035.

**Private sector — no general mandate in the frameworks in scope,
but real pressure.** ISO 27001, SOC 2, NIST CSF 2.0, NIS2, DORA
and the EU Cyber Resilience Act as enacted contain **no PQC-specific
requirement** as of this research pass. What they do contain is
general cryptography and risk-management language (for example ISO
27001 Annex A 8.24 on the use of cryptography, SP 800-53 SC-13 on
cryptographic protection) through which a PQC expectation can
flow — as a control expectation from a customer, an auditor, or a
regulator, not as a named PQC rule. The practical drivers for a
private company are therefore: customer security questionnaires
asking about PQC readiness; long-lived data exposed to harvest-now
risk; and the 2030/2035 NIST schedule, which sets the date after
which quantum-vulnerable algorithms are deprecated and then
disallowed in NIST standards — and therefore in the products and
audits that follow NIST. Plan to the data-lifetime logic of Section
4, not to a mandate that does not yet exist. If a regulator or
customer imposes a PQC date on you, that date governs you; this
guide cannot predict it.

**Other jurisdictions.** The EU roadmap (Recommendation (EU)
2024/1101, April 2024; NIS Cooperation Group roadmap, June 2025)
is coordinated guidance to Member States, not law; the UK NCSC
timelines (2028 discovery and plan, 2031 highest-priority, 2035
complete) are guidance; Australia (ASD/ACSC) targets transition
complete by end 2030 as guidance. None of these is a private-sector
legal duty as written.

## 6. Frequently asked questions

**1. What is post-quantum cryptography?**
Public-key cryptography designed to resist attack by a quantum
computer, running on ordinary computers. The NIST-standardised
algorithms are ML-KEM (key exchange), ML-DSA and SLH-DSA
(signatures), finalised 13 August 2024 (FIPS 203/204/205).
Source: NIST FIPS 203/204/205; [`pqc-timeline.md`](pqc-timeline.md).

**2. Is PQC the same as quantum key distribution (QKD)?**
No. QKD uses quantum physics over dedicated links to agree keys;
PQC uses mathematics on classical machines. They are not
interchangeable, and no standard in this package requires QKD.
Source: Section 1 of this guide; the algorithm inventory
([`../algorithm_inventory/ALGORITHM_INVENTORY.md`](../algorithm_inventory/ALGORITHM_INVENTORY.md))
lists QKD as a separate, non-algorithm entry (ALG-NQ-01).

**3. Will a quantum computer break all my encryption?**
No — only public-key cryptography (RSA, ECDSA, EdDSA, ECDH/DH) is
broken by Shor's algorithm. Symmetric cryptography (AES) and
hashing are only weakened: Grover's algorithm halves effective
strength, so AES-256 remains sound and AES-128 should be moved to
AES-256. Your data-at-rest encryption does not need replacing for
quantum reasons; your key exchange and signatures do. Source: NIST
IR 8547 (final, 27 Oct 2026).

**4. What are ML-KEM, ML-DSA and SLH-DSA?**
The three NIST-standardised PQC algorithms: ML-KEM (FIPS 203) for
key establishment, ML-DSA (FIPS 204) for signatures, SLH-DSA (FIPS
205) as a hash-based signature backup. All final 13 August 2024.
ML-KEM-768 is NIST's recommended default parameter set; CNSA 2.0
requires ML-KEM-1024 for NSS. Source: FIPS 203/204/205; IR 8547.

**5. Is a KEM encryption?**
No. A KEM (key-encapsulation mechanism) establishes a shared
secret; a symmetric cipher such as AES then encrypts the data.
"ML-KEM encryption" is a misnomer — ML-KEM replaces the key
exchange, not the cipher. Source: Section 1; SP 800-227 (final,
18 Sep 2025).

**6. Do I have to migrate now?**
It depends on who you are. NSS: yes, to the CNSA 2.0 gates (new
acquisitions from 1 Jan 2027). US federal: yes, to the EO 14412 /
M-26-15 phases. Private sector: there is no general mandate in the
frameworks in scope — but if you hold data that must stay secret
past ~2030, harvest-now-decrypt-later means the risk is already
real, and migration takes years. Source: Section 5; EO 14412;
OMB M-26-15; CNSA 2.0 FAQ v2.2.

**7. What are the 2030 and 2035 dates I keep hearing about?**
Under NIST IR 8547 (final, 27 Oct 2026), quantum-vulnerable
public-key algorithms are **deprecated after 2030** (at every
approved strength — larger keys do not help) and **disallowed
after 2035**. The same dates appear in CNSA 2.0 (NSS phase-out
31 Dec 2030, mandated 31 Dec 2031) and in the federal programme
(key establishment 31 Dec 2030, signatures 31 Dec 2031). They are
different instruments with the same horizon; do not quote one as
the other. Source: IR 8547; CNSA 2.0 FAQ v2.2; M-26-15;
[`pqc-timeline.md`](pqc-timeline.md).

**8. Should I use hybrid or pure PQC?**
Either can be right. A hybrid (classical + PQC, e.g. X25519 +
ML-KEM in TLS 1.3 per RFC 10024, Standards Track, Aug 2026) hedges
against a weakness in either component; pure PQC (ML-KEM alone) is
the NSS end state. BSI, ANSSI and ENISA recommend hybrids during
transition. A hybrid is not automatically compliant, and pure is
not automatically risky — the choice turns on interoperability and
your governing suite. Source:
[`../hybrid/HYBRID_CRYPTOGRAPHY.md`](../hybrid/HYBRID_CRYPTOGRAPHY.md);
RFC 10024; RFC 9954 (Informational, Jul 2026).

**9. What is crypto agility, and why does it matter?**
The ability to change algorithms without rebuilding systems:
algorithm choice as configuration, keys managed by tooling, vendors
able to state which algorithms they support. It matters because the
answer may change again — FN-DSA is still a draft, HQC is still
being standardised, and cryptanalysis continues. An organisation
that can swap algorithms in weeks is safe against a future
algorithm break; one that cannot is not, whatever it deploys
today. Source: the control taxonomy
([`../control_taxonomy/`](../control_taxonomy/)).

**10. Where do I start?**
Inventory, then rank by data lifetime, then pilot. Build the
cryptographic inventory (Section 4, step 1); rank assets by how
long their data must stay secret; pilot ML-KEM on a public-facing
TLS endpoint and ML-DSA on a signing workflow; then expand. The
self-check in this folder
([`self-check-questionnaire.json`](self-check-questionnaire.json),
with [`self-check-examples.md`](self-check-examples.md) and
[`self-check-scoring.py`](self-check-scoring.py)) gives a
structured starting assessment. Source: Section 4; the risk model
([`../risk_models/RISK_MODEL.md`](../risk_models/RISK_MODEL.md)).

**11. Why is SLH-DSA final but not allowed for national security systems?**
Because "NIST-standardised" and "approved for NSS" are different
decisions. CNSA 2.0 (NSA, via CNSSP 15) approves ML-KEM-1024 and
ML-DSA-87 for NSS and excludes SLH-DSA. If you sell into NSS, the
CNSA 2.0 suite governs you, not the FIPS list alone. Source:
CNSA 2.0 FAQ v2.2 (Oct 2026); the graph fragment
([`../graph/pqc_nodes.json`](../graph/pqc_nodes.json)) records the
exclusion explicitly.

**12. Is there a PQC requirement in NIS2, DORA or the Cyber Resilience Act?**
No PQC-specific requirement was found in NIS2, DORA or the CRA as
enacted, as of this research pass — nor in the Cayman Islands
regime checked. Those frameworks impose general cryptography and
risk-management duties through which a PQC expectation can flow
from a customer, auditor or regulator, but none names a PQC
algorithm or deadline. If that changes, the monitoring watchlist
([`../monitoring/watchlist.csv`](../monitoring/watchlist.csv))
tracks it. Source: the regulatory-source files
([`../regulatory_sources/`](../regulatory_sources/)) and the
crosswalk research.

## 7. Disclaimers

- **Not legal advice.** This guide summarises published standards
  and guidance as of 4 December 2026. It is not legal advice, and
  it does not interpret any law or regulation for any specific
  organisation. Take legal questions to qualified counsel.
- **Not certification.** Nothing here certifies a product, a
  system, or an organisation as compliant, secure, or
  quantum-safe. A maturity or risk score from this package is a
  prioritisation aid, never a compliance percentage or a proof of
  security.
- **Statuses move.** FIPS 206 (FN-DSA) is a draft; HQC is selected
  but not standardised; the FAR rule under EO 14412 is directed
  but not final; ISO/IEC PQC standardisation (SC 27 WG 2) is
  ongoing with no published standard yet. Re-check the timeline
  and the watchlist before relying on any date.
- **Unreviewed mappings.** The 100 crosswalk rows in this package
  are all marked "Unreviewed — expert review required". This guide
  does not present any of them as a verified requirement.
- **Sources.** Every dated claim above traces to
  [`pqc-timeline.md`](pqc-timeline.md),
  [`../standards/source_catalogue.csv`](../standards/source_catalogue.csv),
  or a file linked inline. Where this package previously stated
  something differently (notably RFC 9954's status), the correction
  is recorded in the change manifest, not silently rewritten.
