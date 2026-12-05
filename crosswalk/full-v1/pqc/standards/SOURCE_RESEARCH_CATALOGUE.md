# PQC Source Research Catalogue — Pass 7.1 (Workstream R)

**Scope:** every source researched for the Sindria Nexus PQC hub and crosswalk integration.
**Status date:** 4 December 2026. All "verified" statements below mean "checked on 4 Dec 2026"
by the method recorded in `source_catalogue.csv` (`primary-live`, `primary-search`,
`secondary-corroborated`, or `not-live-checked`).
**Machine-readable companion:** `source_catalogue.csv` (same directory).

## Reading guide — status vocabulary (exact)

| Status | Meaning |
|---|---|
| Final | Published as a finished standard/guidance; in force where stated. |
| Draft | A public draft exists and is open/under review; not final. |
| Selected | Algorithm selected for standardisation; no standard (draft or final) yet. |
| In force | A law, regulation, policy or binding instrument currently operative. |
| Proposed | A legislative/regulatory proposal; not adopted, not law. |
| Published (guidance/study/assessment) | A finished non-standard document (guidance, study, joint statement). |
| UNVERIFIED | Not re-checked live in this pass. Do not rely on the entry until re-verified. |

## Standing cautions (apply to the whole catalogue)

1. **PQC ≠ QKD.** Post-quantum cryptography is classical algorithms that resist quantum
   attack. Quantum key distribution is a different technology (physics-based key exchange).
   Sources that discuss QKD (ITU-T SG17, some 3GPP/GSMA material) are flagged as such.
2. **Symmetric crypto is not being replaced wholesale.** IR 8547 deprecates/debars
   *public-key* algorithms. AES-256 and SHA-384/512 remain approved everywhere
   (CNSA 2.0, ASD ISM, ECCG ACM). Grover's algorithm only weakens symmetric crypto
   quadratically; the response is adequate key sizes (e.g. 256-bit), not replacement.
3. **A general cybersecurity duty is not a PQC requirement.** NIS2, DORA and the CIMA
   Cayman RSOG impose cryptography/risk duties without naming PQC or a PQC date.
   They are recorded as such — never as PQC mandates.
4. **"Deprecated after 2030 / disallowed after 2035" is a NIST-standards schedule**
   (IR 8547). It is not a universal legal deadline; federal, NSS and national timelines
   differ and are recorded per instrument.

---

## A. NIST standards — the algorithm core

### FIPS 203 — ML-KEM (Final, 13 Aug 2024)
**What it says:** specifies ML-KEM, the module-lattice key-encapsulation mechanism
derived from CRYSTALS-Kyber, with parameter sets ML-KEM-512, ML-KEM-768 and
ML-KEM-1024. NIST recommends ML-KEM-768 as the default. Effective on publication.
**What it does NOT say:** it does not say how to deploy a KEM in a protocol, how to
combine KEMs, or which parameter set a given system must use — that is SP 800-227's job.
**Status at time of writing:** Final. NIST's publication page carries a note dated
17 Nov 2025 that an identified issue will be corrected in a future update/revision —
implementers must check the errata list. Verified live (nist.gov publication page).

### FIPS 204 — ML-DSA (Final, 13 Aug 2024)
**What it says:** specifies ML-DSA (ex-CRYSTALS-Dilithium), parameter sets ML-DSA-44,
ML-DSA-65, ML-DSA-87. The general-purpose signature standard; ML-DSA-87 is the
CNSA 2.0 and ASD parameter set.
**What it does NOT say:** it does not cover hash-based signatures (FIPS 205) or
stateful hash-based signatures (SP 800-208), and it does not mandate ML-DSA over
SLH-DSA — the choice is a risk decision.
**Status at time of writing:** Final. Verified via the Federal Register approval
notice (89 FR, 14 Aug 2024); the individual NIST publication page was not fetched
in this pass.

### FIPS 205 — SLH-DSA (Final, 13 Aug 2024)
**What it says:** specifies SLH-DSA (ex-SPHINCS+), 12 parameter sets across SHA-2 /
SHAKE, three security levels and small/fast variants. Security rests on hash
functions only — the conservative, non-lattice hedge.
**What it does NOT say:** it does not make SLH-DSA the default (ML-DSA is), and it
does not approve SLH-DSA for NSS use — CNSA 2.0 explicitly excludes it.
**Status at time of writing:** Final. Verified via the Federal Register notice;
individual NIST page not fetched in this pass.

### FIPS 206 — FN-DSA (Draft, not final)
**What it says (so far):** will specify FN-DSA, the FALCON-derived compact signature
scheme (expected FN-DSA-512 / FN-DSA-1024). FALCON was selected in 2022 alongside
the three finalised algorithms.
**What it does NOT say:** nothing is final — parameter encodings, OIDs and
implementation details remain subject to change, and major CAs have said they will
not ship FN-DSA in production until FIPS 206 is final.
**Status at time of writing:** DRAFT — with an unresolved conflict. Some secondary
sources report the initial public draft was submitted for approval on 28 Aug 2025
with a final expected late 2026 / early 2027. Other secondary sources, reviewing the
NIST site in Nov 2026, report no public draft listed. The NIST PQC project page,
read live on 4 Dec 2026, says only that Falcon "was selected for ongoing
standardization; that process is underway" and lists no draft. **Recorded as:
draft, publication of an initial public draft UNRESOLVED — do not assert a draft
publication date.**

### HQC (Selected, 11 Mar 2025 — standard pending)
**What it says:** NIST selected HQC (Hamming Quasi-Cyclic), a code-based KEM, as the
fifth algorithm and the backup to ML-KEM, because it rests on a different
mathematical problem (syndrome decoding) than ML-KEM's lattices. NIST IR 8545
records the reasoning, including why HQC beat BIKE and why Classic McEliece was
not selected.
**What it does NOT say:** it does not replace ML-KEM — NIST is explicit that
organisations should continue migrating to the 2024 standards. It does not yet
have a FIPS number: "FIPS 207" is an expectation in secondary sources, NOT a
NIST-confirmed designation.
**Status at time of writing:** Selected. Draft standard was expected "in about a
year" (i.e. ~Mar 2026) with a final in 2027; no public draft had been located as
of 30 Nov 2026, and final IR 8547 (Oct 2026) says only that a FIPS specifying
HQC-KEM is under development.

### NIST IR 8545 (Final, 11 Mar 2025)
**What it says:** status report on the fourth round; the HQC selection rationale.
**What it does NOT say:** it standardises nothing.
**Status at time of writing:** Final. Corroborated via CSRC search result and the
NIST HQC announcement; direct CSRC publication URL not retrieved in this pass.

### NIST IR 8547 (Final, Oct 2026)
**What it says:** the transition schedule. Quantum-vulnerable public-key algorithms
(RSA, ECDSA, EdDSA, finite-field and elliptic-curve DH/MQV) are **deprecated after
2030 and disallowed after 2035 under NIST standards and guidelines, at every
approved security strength**. The Nov 2024 draft deprecated only 112-bit sets
after 2030 — the final broadens this to all sizes, including RSA-3072 and P-256.
It names ML-KEM-768 as the recommended default parameter set, gives hybrids more
specific room, and supports EO 14412 / OMB M-26-15 (federal HVAs: key
establishment by 31 Dec 2030, signatures by 31 Dec 2031).
**What it does NOT say:** it does not deprecate symmetric cryptography or hash
functions; it does not set the NSS dates (those are CNSA 2.0 / CNSSP 15); it is
a NIST report, not a regulation.
**Status at time of writing:** Final. CSRC page read live 4 Dec 2026 ("Date
Published: October 2026"). The day — 27 Oct 2026 — is corroborated by multiple
secondary sources; the primary page gives month only. The pre-pass claim "final
Oct 2026" is therefore confirmed, with the day marked as secondary-corroborated.

### NIST IR 8413 (Final, 5 Jul 2022)
Third-round status report (the 2022 selections). **Verified live
2026-12-04** (nist.gov publication page): published 5 July 2022. An
updated version, IR 8413-upd1, exists (updates as of 26 Sep 2022).

### NIST SP 800-227 (Final, 18 Sep 2025)
**What it says:** general KEM framework — definitions (KeyGen/Encaps/Decaps),
IND-CCA security target, implementation requirements RS1–RS5, and hybrid /
multi-algorithm KEMs (§4.6) with approved key combiners (SP 800-56C KDFs and
SP 800-133 combiners). The companion that turns "use ML-KEM" into "use a KEM safely".
**What it does NOT say:** it standardises no algorithm (FIPS 203 does that) and
does not cover signatures.
**Status at time of writing:** Final. Verified via CSRC news item.

### NIST SP 800-208 (Final, 30 Oct 2020)
**What it says:** approves stateful hash-based signatures LMS/HSS and XMSS/XMSS^MT
(RFCs 8554/8391) for federal use, with approved parameter sets (SHA-256 or
SHAKE256, 192-/256-bit outputs). Supplements FIPS 186.
**What it does NOT say:** it does not approve these schemes for general-purpose
use — they are for low-volume, long-lived signing (firmware/software). It requires
key/signature generation inside hardware modules that do not export secret
keying material. It does not cover stateless SLH-DSA (FIPS 205).
**Status at time of writing:** Final. A revision enabling key export is in work
per the CSRC project page; its status was not confirmed in this pass.

### NIST SP 800-56A Rev. 3 / 56B Rev. 2 / 56C Rev. 2 (Final, 2018/2019/2020)
The classical key-establishment family: 56A (DH/ECDH/MQV, Apr 2018), 56B (RSA,
Mar 2019), 56C (key derivation, Aug 2020). 56A and 56B specify the schemes PQC
replaces; both are quantum-vulnerable and on the IR 8547 clock. 56C's derivation
machinery carries forward into hybrids (it is an approved combiner family in
SP 800-227). Verified via the CSRC Key Management pages.

### NIST SP 800-57 Part 1 Rev. 5 (Final, May 2020)
General key-management guidance (types, cryptoperiods, states, protection).
**Caution:** Rev. 6 exists only as an initial public draft (5 Dec 2025, comments
through 5 Feb 2026) and reportedly adds the FIPS 203/204/205 algorithms. Do not
cite Rev. 6 as current.

### NIST SP 800-131A Rev. 2 (Final, 21 Mar 2019)
Algorithm/key-length transition statuses (acceptable / deprecated / disallowed /
legacy-use). **Caution:** Rev. 3 is an initial public draft since 21 Oct 2024
(comments closed 4 Dec 2024); its 2030 cut-offs are proposed, not settled. The
authoritative PQC dates now sit in final IR 8547.

### NIST SP 800-52 Rev. 2, SP 800-53 Rev. 5, SP 800-37 Rev. 2, SP 800-30 Rev. 1,
### SP 800-161 Rev. 1 Update 1, FIPS 180-4, FIPS 202, FIPS 186-5
Listed in the directive and included in the CSV. **Verified live
2026-12-04** (primary NIST pages) except SP 800-53 Rev. 5, which
remains secondary-corroborated via a standards tracker (Release
5.2.0 dated 27 Aug 2025): SP 800-52 Rev. 2 (Aug 2019, DOI text read
live; NIST announced 19 Nov 2026 it will revise Rev. 2 — expected to
add PQC algorithms and raise the minimum strength to 128 bits);
SP 800-37 Rev. 2 (**20 Dec 2018** — the catalogue's 1 Dec date was
corrected); SP 800-30 Rev. 1 (**17 Sep 2012** — corrected from 1
Sep); SP 800-161 **Rev. 1 Update 1 (1 Nov 2024)** — the May 2022
Rev. 1 was withdrawn/superseded 1 Nov 2024; FIPS 180-4 (Aug 2015;
NIST decided 7 Mar 2023 to revise it); FIPS 202 (Aug 2015, nvlpubs
PDF read live); FIPS 186-5 (**3 Feb 2023** — corrected from the
month-precision 1 Feb). None of these documents contains a PQC
algorithm mandate as such; SP 800-53's SC-13 is the control hook
through which PQC requirements flow, and SP 800-52 is the TLS
deployment surface for ML-KEM hybrids.

### NIST FIPS 140-3 (Final, Mar 2019)
Current CMVP validation standard (references ISO/IEC 19790). CMVP began
accepting FIPS 140-3 submissions 22 Sep 2020, stopped accepting new FIPS 140-2
submissions 22 Sep 2021, and moved all remaining FIPS 140-2 certificates to
Historical status on 21 Sep 2026. **Caution:** the 22 Mar 2019 approval date is
from secondary sources in this pass — re-verify against the FIPS publication
page before citing. PQC relevance: ML-KEM/ML-DSA implementations need validated
modules; SP 800-227 RS2 requires FIPS 140-3 compliance for KEM implementations.

### NIST NCCoE — Migration to Post-Quantum Cryptography project (ongoing)
Not a standard. Demonstrates crypto-discovery/prioritisation tools and migration
guidance with industry, academia and federal partners. Confirmed as live via the
NIST PQC project page (read 4 Dec 2026). No project start date was retrieved —
do not cite one.

---

## B. United States — policy, NSS and federal mandates

### NSA CNSA 2.0 FAQ v2.2 (Oct 2026) — PARTIALLY VERIFIED
**What it says (per 3+ agreeing secondary summaries):** ML-KEM-1024 (FIPS 203)
for key establishment; ML-DSA-87 (FIPS 204) for signatures; AES-256; SHA-384/512;
LMS/XMSS per SP 800-208 for software/firmware signing only. **SLH-DSA is NOT
part of CNSA 2.0 and is not approved for any NSS use.** Dates (CNSSP 15 as stated
in the FAQ): CNSA 2.0 required in all new NSS acquisitions from **1 Jan 2027**;
equipment/services unable to support CNSA 2.0 phased out by **31 Dec 2030**
(exceptions possible); CNSA 2.0 mandated for use by **31 Dec 2031** unless
otherwise noted. Hybrids are NOT required for NSS. Applies to NSS only.
**What it does NOT say:** it imposes nothing on non-NSS entities (NSA says the
requirements may serve as guidance where interoperability leads a broader
community to adopt them).
**Status at time of writing:** the pre-pass claims (FAQ v2.2 Oct 2026; the three
dates; ML-KEM-1024 / ML-DSA-87 / LMS-XMSS per SP 800-208; SLH-DSA not approved)
are all corroborated by multiple independent secondary sources, but the primary
NSA document was NOT fetched live in this pass. Recorded as PARTIALLY VERIFIED
— re-fetch the primary before citing as primary-verified. The 2022 advisory's
per-category timetable (2025–2033) is superseded in effect by the FAQ's CNSSP 15
dates; do not cite the 2022 dates as current without noting that.

### NSA Advisory PP-26-4956 — "Immediate Actions to Push Toward Post-Quantum" (2 Dec 2026)
**What it says:** NSS owners/operators/vendors must "immediately accelerate" the
PQC transition. Trigger: recent discoveries responsibly disclosed by frontier SI
companies that impact the security of some cryptography in use, plus
harvest-now-decrypt-later collection and the difficulty of updating firmware
signatures / hardware roots of trust. Six actions, quickest wins first:
inventory crypto dependencies; TLS 1.3 with approved PQ profiles (hybrids per
IETF RFC 10024); stand up PQ CAs/roots of trust; reissue certificates and
re-sign code; apply vendor updates; contain what cannot be fixed. Appendix
restates CNSA 1.0/2.0.
**What it does NOT say:** it names NO affected algorithm and sets NO new deadline.
The inventory flag list (DSA; elliptic curves other than P-384/P-521 for ECDH/
ECDSA; EdDSA; deprecated DH groups; pairing-based crypto) is reported from the
advisory text by secondary sources; RSA is NOT on that list. Any claim naming
the affected algorithm goes beyond the source.
**Status at time of writing:** VERIFIED LIVE — NSA press release read live
4 Dec 2026; advisory PDF URL identified from search results. The 2 Dec 2026
date is confirmed by the press release and five independent secondary reports.

### ONCD / NSA / CISA joint statement (2 Dec 2026)
Same-day statement assessing that the frontier-AI advances "do not present an
immediate and widespread threat" while urging accelerated upgrades. Corroborated
by multiple secondary sources; primary text URL not retrieved in this pass.

### NSM-10 (4 May 2022), OMB M-23-02 (18 Nov 2022), EO 14412 (22 Jun 2026),
### OMB M-26-15 (24 Jun 2026), Quantum Computing Cybersecurity Preparedness Act (P.L. 117-260, 21 Dec 2022)
The federal stack, in authority order: NSM-10 sets the 2035 goal ("mitigating as
much of the quantum risk as is feasible by 2035") and tasks NIST/OMB/NSA; M-23-02
required annual prioritised inventories from 4 May 2023 until 2035; the
Preparedness Act codified inventory/migration planning in statute; EO 14412
compresses the schedule for HVAs/high-impact systems (PQC key establishment by
31 Dec 2030, signatures by 31 Dec 2031) and directs a FAR proposed rule (~19 Dec
2026) pushing PQC FIPS onto covered contractors by 31 Dec 2030; M-26-15
implements EO 14412 (agency plans within 120 days, ~22 Oct 2026; five-phase
programme to 2035; excludes NSS). EO 14412 verified via the White House text;
the rest are secondary-corroborated in this pass. M-23-02 is reported as
functionally superseded as operative civilian guidance by M-26-15 — verify
supersession against OMB before asserting it flatly.

### CISA/NSA/NIST Quantum-Readiness factsheet (21 Aug 2023) and CISA PQC Initiative (6 Jul 2022)
Non-binding guidance and coordination, not regulation. The factsheet (TLP:CLEAR)
urges quantum-readiness roadmaps, crypto inventory, risk assessment and vendor
engagement, aimed principally at critical infrastructure. No deadline. The
Initiative is the civilian coordination hub; it operationalises the binding
directives rather than issuing deadlines of its own.

---

## C. The 30 Nov 2026 lattice papers and the CIRG assessment

### Anthropic — four lattice-cryptography papers (30 Nov 2026)
An internal unreleased research Claude model is credited with the discoveries;
AI models wrote the Lean 4 formalisations (132 main statements, 190
intermediate, 63 complexity-model theorems). The headline paper (283-page
monograph, "Galactic quasi-polynomial quantum algorithms for integral and module
lattices") gives a quasi-polynomial quantum algorithm for certain structured
lattice problems (Ring-/Module-LWE) with asymptotic gains as ring degree grows
at fixed rank. Anthropic itself states the attack is NOT practical against
ML-KEM/ML-DSA parameter sets and calls ML-KEM and ML-DSA two of the strongest
public-key algorithms available. Papers 2–4 concern reductions and unstructured
lattices and, per CIRG, strengthen the case for unstructured-lattice alternatives.

### CIRG Statement 1 (30 Nov 2026) — "Initial Assessment of Anthropic's Findings on Lattice Cryptography"
The 21-member Cryptography Incident Review Group (members in a personal
capacity) assessed the papers the same day. Verdict: the attack requires
"vastly more computation than the best previously known attacks" (already far
beyond reach); its scale is "galactic" — even **2^1000 quantum operations would
fall far short** against ML-KEM-512 and ML-DSA-44 under attacker-favourable
assumptions. No improvement in classical attacks; no quantum improvement against
unstructured lattices. Recommendations: continue PQC migration, prefer the
highest practical security levels, use hybrids, build crypto-agility — and
expect this type of cryptanalysis to improve over time.
**The disagreement, recorded honestly:** CIRG (and the ONCD/NSA/CISA joint
statement) assess **no immediate, widespread threat** to deployed standards,
while the NSA's 2 Dec advisory treats the same disclosures as a **significant
threat warranting immediate acceleration for NSS**. The difference is audience
and risk posture, not a dispute about the attack's practicality — no source in
this pass claims a practical break of ML-KEM or ML-DSA. The pre-pass CIRG claim
("2^1000 ops, galactic, no practical threat") is CONFIRMED. Primary site
(cirg.org) was not fetched directly; the full statement text is corroborated
via multiple independent reproductions.

---

## D. Browsers — the P-256 cliff

### Google Chrome — "Keeping HTTPS Connections Safe in Chrome" (3 Dec 2026)
**VERIFIED LIVE** (blog.google, read 4 Dec 2026; published 3 Dec 2026 22:26 UTC,
updated 4 Dec 2026). As of **15 Mar 2027** Chrome intends to stop trusting CA
keys using ECDSA P-256 (secp256r1); sites chaining to a P-256 CA get a
full-page interstitial. Scope is the **CA's key** (root/intermediate), not the
site's own leaf key — though Google strongly encourages migrating server keys
off P-256 and adopting hybrid ML-KEM key agreement (X25519MLKEM768).
Replacement should ideally be CNSA 1.0 compliant (P-384 / RSA-3072 or
stronger). Chrome has contacted all affected CAs. **Not stated:** which Chrome
versions/platforms enforce it, enterprise exceptions, or treatment of
pre-existing certificates — do not assert them. Secondary analysis: ~27.5% of
new TLS certificates issued in Nov 2026 (173.2M of 629.3M) were signed by CAs
with P-256 keys.
**Mozilla** has also announced a move away from P-256 but has NOT set a hard
cutoff date (secondary: The Register, 4 Dec 2026).

---

## E. European Union

### Commission Recommendation (EU) 2024/1101 (11 Apr 2024)
Soft law. Asked Member States to coordinate; tasked the NIS Cooperation Group
with a PQC workstream. Creates no enforceable obligation on its own.

### NIS Cooperation Group — Coordinated Implementation Roadmap (Jun 2025)
Milestones: start transition (national roadmaps, First Steps, pilots) by
**end 2026**; high-risk use cases by **end 2030** (quantum-vulnerable public-key
mechanisms not used stand-alone after 2030); medium-risk by **end 2035**,
low-risk as far as feasible. A coordinated recommendation, not law. FAQ
published after an Aug–Sep 2025 survey (FAQ dated Apr 2026 per secondary
sources — verify before citing); second deliverable in preparation. National
implementation examples: Spain published its roadmap 19 Nov 2026 (inventory
before 31 May 2027; high-risk by 31 Dec 2030; medium/low by 31 Dec 2035).

### NIS2 (Directive (EU) 2022/2555) and DORA (Regulation (EU) 2022/2554)
**Neither contains an explicit PQC requirement or a PQC date as adopted.**
NIS2 requires cryptography policies and state-of-the-art measures; DORA requires
financial entities' encryption policies to update "on the basis of developments
in cryptanalysis" plus a certificate register. PQC enters through those general
duties once authorities treat quantum as a material threat. **Proposed:**
COM(2026) 13 (20 Jan 2026) would amend NIS2 to require national cybersecurity
strategies to include PQC transition policy (new Art. 7(2)(k)) — proposed, not
adopted.

### Cyber Resilience Act (Regulation (EU) 2024/2847)
Main obligations apply from 11 Dec 2027 (secondary-sourced date — re-verify
against EUR-Lex). No PQC algorithm mandate; relevant as the crypto-agility /
upgradability hook for products with service life beyond 2030.

### EU Quantum Act — proposal COM(2026) 965 (25 Nov 2026)
**Proposed, not law.** Art. 21 would require NIS2-covered public administrations
to buy only products supporting PQC and crypto-agility in procurements started
6+ months after entry into force (documented migration-plan exception where no
suitable product exists). Would also require Member States to deliver roadmap
commitments, report preparedness annually, and would let the Commission later
make milestones binding. Parliament and Council must agree a text first.

### ECCG Agreed Cryptographic Mechanisms (v2.0 May 2025; v3.0 Dec 2026)
Certification guidance for EUCC. v2.0 first included PQC (FrodoKEM, ML-KEM,
ML-DSA, SLH-DSA). v3.0 (Dec 2026, secondary-sourced) lists ML-KEM and FrodoKEM
for key establishment and ML-DSA, SLH-DSA, XMSS, LMS for signatures. ENISA
recommends PQ/T hybrids where possible. v3.0 details not verified against a
primary ENISA source in this pass.

### ENISA studies (2021; integration study 2022)
ENISA supports the EU PQC work and publishes state/integration studies; it does
not set national algorithm rules.

### G7 Cybersecurity Working Group — "Preparing for the Post-Quantum Era: A Call to Action" (3 Sep 2026)
Joint statement, not binding, no date of its own. Five priorities (awareness,
national strategies, R&D, public-private partnerships, PQC in cybersecurity
requirements). Sharpest line: delaying organisations "may lose competitive
advantage or may be excluded from contracting opportunities, including public
procurement." Builds on the G7 CWG statement of 1 Jun 2026.

---

## F. International standards bodies

### ISO/IEC JTC 1/SC 27 (WG 2) — Standing Document 8; ISO/IEC 18033-2 amendment; ISO/IEC 14888-4:2024
SC 27/WG 2 is the international home for cryptographic standards. SD8 is the
standing consensus reference on PQC. The 18033-2 amendment adds three KEMs at
once — ML-KEM, FrodoKEM, Classic McEliece — broader than NIST's single primary
KEM; it reached DIS ballot in early 2025 and Classic McEliece was reported
standardised at ISO/IEC in Jun 2026, but **full amendment publication status
was not confirmed against an ISO source in this pass — do not cite as a
published International Standard**. ISO/IEC 14888-4:2024 (stateful hash-based
signatures, XMSS/LMS) was published Jun 2024 per secondary sources.

### ETSI TC CYBER / QSC WG
- **TR 103 619 v1.1.1 (Jul 2020)** — migration strategies (HNDL, Mosca
  inequality, pure/hybrid/QKD strategies). Guidance, not regulation. Pre-dates
  NIST finals, so algorithm names are pre-standardisation.
- **TS 103 744 v1.2.1 (Mar 2025)** — quantum-safe hybrid key establishment
  (authenticated), aligned with the IETF TLS hybrid design; PQ KEM restricted
  to ML-KEM per secondary analysis.
- **TS 119 312 (v1.4.1 Aug 2022; v2.1.1 current per secondaries)** — algorithm
  registry for EU qualified trust services (eIDAS); v2.1.1 reportedly
  recommends ML-DSA, SLH-DSA (levels 3/5), RSA-PSS. v2.1.1 date not verified.
- **TR 103 966 (Oct 2024)** — hybrid-scheme deployment considerations.
- **TS 104 015 v1.1.1 (Feb/Mar 2025)** — Covercrypt hybrid KEM; not
  separately verified in this pass.

### IETF
- **RFC 10024 (Aug 2026, Standards Track)** — PQ/T hybrid key agreement for
  TLS 1.3: X25519MLKEM768 (recommended, code point 4588), SecP256r1MLKEM768,
  SecP384r1MLKEM1024. Applies the RFC 9954 framework. Referenced by NSA
  PP-26-4956. Verified via the RFC Editor text.
- **RFC 9954 (Jul 2026, Informational)** — "Hybrid Key Exchange in
  TLS 1.3", the generic hybrid framework; RFC 10024 applies it.
  **RFC 9794 (Jun 2025, Informational)** — "Terminology for
  Post-Quantum Traditional Hybrid Schemes". Both verified live
  against the RFC Editor info pages, 2026-12-04 (Pass 7.1
  assembly). Neither is Standards Track — the catalogue and the
  hybrid analysis previously called RFC 9954 Standards Track; that
  was wrong and is corrected here, in the catalogue CSV, and in
  `HYBRID_CRYPTOGRAPHY.md`.
- **RFC 9881 (Oct 2025) / RFC 9909 (Dec 2025)** — X.509 algorithm identifiers
  for ML-DSA / SLH-DSA. Secondary-sourced; primary RFC Editor pages not
  fetched.
- **RFC 8391 (May 2018) / RFC 8554 (Apr 2019)** — XMSS / LMS, the underlying
  specs profiled by SP 800-208.
- Most other lattice protocol work (LAMPS, IPSECME, TLS) remains
  Internet-Draft stage — direction of travel, not stable standards.

### ITU-T SG17 and X.509 (Edition 9, Oct 2019)
X.509 ed. 9 added alternative-public-key / alternative-signature extensions
enabling hybrid PKI certificates and migration to quantum-safe algorithms.
SG17 owns telecom security; its 2025–2028 study period includes quantum-based
security. ITU-T standardises **no PQC algorithm itself** — it provides the PKI
migration vehicle. QKD networking work (SG13/SG17) is a different technology
and must not be conflated with PQC.

### 3GPP SA3
- **TR 33.938** — cryptographic inventory of 5G (standalone); splits symmetric
  vs asymmetric use.
- **TR 33.703 (Rel-20, v20.0.1)** — study on transitioning to PQC in 3GPP;
  generation-agnostic (5G/5G-Advanced/6G). Headline asymmetric target:
  **SUCI/ECIES** (TS 33.501 Profiles A/B — Curve25519/P-256), which is
  Shor-vulnerable; no normative PQC SUCI replacement yet.
- **TS 35.240–35.248 (Rel-20)** — 256-bit algorithm sets (256-NEA4/5,
  256-NIA4/5, 256-NCA4/5). These are **symmetric key-size measures against
  Grover**, not PQC replacements — do not present them as public-key migration.
- Normative PQC in 3GPP is still study/roadmap phase. GSMA PQ.03 (PQTN
  taskforce guidelines) is a trigger document for the SA3 work.

---

## G. Other jurisdictions — summary positions

Full per-jurisdiction files are under `../regulatory_sources/`. In brief:

- **UK (NCSC):** guidance, three phases (discovery+plan by 2028; priority
  migrations by 2031; complete by 2035). Advisory, not statutory.
- **Germany (BSI TR-02102-1 v2026-01):** recommendation with end dates
  (classical-only key agreement not recommended after end-2031; end-2030 for
  very high protection needs; classical signatures until end-2035); hybrid
  strongly recommended. National guideline 12 Oct 2026 adds inventory by
  end-2026, high-risk quantum-safe by 2030, near-complete by 2035.
- **France (ANSSI):** hybrid-first, phased; PQC obligations for products
  entering qualification from 2027; buying non-PQC products unreasonable
  after 2030. State-ministry deadlines to 2030.
- **Switzerland (FINMA Guidance 05/2026, 9 Jul 2026):** supervisory guidance,
  not law; board-adopted PQC strategy by mid-2027. No binding PQC deadline.
- **Canada:** CCCS ITSM.40.001 roadmap (Jun 2025) + **binding** TBS SPIN
  (effective 9 Oct 2025): plans Apr 2026, high-priority by end-2031,
  remainder by end-2035. ITSP.40.111 v5 (May 2026) lists ML-KEM/ML-DSA/
  SLH-DSA. OSFI Mar 2026 bulletin is best practice only.
- **Australia (ASD/ACSC):** cease traditional asymmetric crypto by end-2030;
  refined plan by end-2026, transition under way by end-2028, complete by
  end-2030. ISM Sep 2026 controls require ML-DSA-87 / ML-KEM-1024 / SHA-384 /
  SHA-512 / AES-256 support by 2030. Hybrids not recommended (not prohibited).
- **Singapore (CSA):** CII owners — plans by 31 Mar 2027, quantum-safe in new
  procurement from 2028, migration complete by 31 Dec 2031. Others exposed:
  plan by 2027, complete by 2035 (encouraged). MAS consultation (6 Nov 2026,
  closed 23 Nov 2026) proposes FI timelines to 2034 — **proposed, not final**.
- **Cayman Islands (CIMA):** general cybersecurity RSOG (Oct 2026, consultation draft — not yet in force) with **no
  PQC-specific requirement found**. Absence recorded honestly.
- **Others (others-countries.md):** Netherlands (national quantum strategy,
  Oct 2026, central-government timetable to 2030), Spain (national roadmap
  19 Nov 2026), Ireland (National Cyber Security Strategy 2030, Oct 2026 —
  roadmap promised, none yet), Finland (Traficom PQC guide), Japan (CRYPTREC;
  NCO co-signatory of G7 call), South Korea (KpqC competition; final selection
  Jan 2025 incl. SMAUG-T), India (DST quantum-safe roadmap; Tier-1/2 labs
  target Dec 2026), Saudi Arabia (SAMA circular 27 Aug 2026 — inventory by
  end-2026, risk assessment by 31 Mar 2027), Israel (Bank of Israel letter
  Jan 2026 — plans within a year), Brazil (ABIN technical recommendations,
  Nov 2026), Hong Kong (HKMA dates per secondary sources). All secondary-
  sourced; verify against primary sources before citing as settled.

---

## H. What was NOT found (gaps)

- No public draft of FIPS 206 located on the NIST site as of the live check
  on 4 Dec 2026 (see conflict note under FIPS 206).
- No public draft of the HQC FIPS located as of 30 Nov 2026 (secondary).
- No primary NSA CNSA 2.0 FAQ v2.2 document fetched in this pass.
- No PQC-specific CIMA (Cayman Islands) requirement found.
- No single dated ITU-T PQC recommendation identified; SG17 output is
  guidance and PKI extensions.
- No normative PQC mechanism in 3GPP yet (study phase).
- No fines, examination findings, procurement rejections or public censures
  tied to a post-quantum requirement had been publicly reported as of
  10 Oct 2026 (secondary) — enforcement is via procurement/market access,
  not penalties, so far.

## Method note

Primary sources were read live with `browser.open` where a verbatim URL was
available from search results (NIST PQC project page, IR 8547 CSRC page, NSA
press release, Chrome blog). Other entries rest on the text of primary sources
as returned by `browser.search` ("primary-search") or on agreement across
multiple independent secondary sources ("secondary-corroborated"). Entries
marked `not-live-checked` were not re-verified in this pass and must not be
cited as verified. No URL in this catalogue or in `source_catalogue.csv` was
guessed or constructed; every URL was copied verbatim from a search or open
result, or is explicitly recorded as not retrieved.
