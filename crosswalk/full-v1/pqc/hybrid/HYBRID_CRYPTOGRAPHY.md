# Hybrid Cryptography Analysis

> **NOT YET ATTORNEY-REVIEWED. NOT YET EXPERT-REVIEWED.** Research analysis,
> not legal advice and not a compliance certification. Status claims verified
> live 2026-12-04 unless marked UNVERIFIED.

## 1. What "hybrid" means here

A **hybrid** (formally a Post-Quantum/Traditional or PQ/T hybrid scheme, per
RFC 9794, *Terminology for Post-Quantum Traditional Hybrid Schemes*, June
2025) combines at least one post-quantum algorithm with at least one
traditional (classical) algorithm, such that the combined scheme remains
secure as long as **at least one** component remains secure. The point is
hedging in both directions at once: the classical component protects against
a break (classical or implementation) in the new PQC algorithm, and the PQC
component protects against a future quantum break of the classical algorithm.

Two structural patterns exist, and confusing them is the most common error in
this area:

- **Hybrid-aware protocols** — the protocol knows it is running two
  algorithms and combines their outputs itself (TLS 1.3 hybrid groups per RFC
  9954 / RFC 10024; IKEv2 multiple key exchanges).
- **Composite algorithms** — the two algorithms are combined into a single
  algorithm with one public key and one signature/key value, so the protocol
  treats it as an atomic algorithm and needs no hybrid awareness (composite
  ML-DSA per RFC 10073; composite ML-KEM, still a draft — see §5).

## 2. Why hybrid crypto may be useful during transition

1. **The PQC algorithms are new.** ML-KEM, ML-DSA and SLH-DSA were
   standardised in August 2024 after an eight-year process, but they have
   far less field history than RSA/ECC. A hybrid keeps the classical security
   that decades of cryptanalysis have validated while the new algorithms
   accumulate implementation hardening and certification.
2. **Implementation risk is real and current.** The NSA's 2 December 2026
   advisory ("Immediate Actions to Push Toward Post-Quantum") was prompted in
   part by responsible disclosures from frontier AI companies affecting the
   security of cryptographic systems in use — the exact class of event a
   hybrid hedges against. (The advisory names no companies and no specific
   algorithms; do not over-claim what it says.)
3. **Migration without a flag day.** Hybrids let one side upgrade while the
   other catches up: a hybrid TLS group negotiates with a classical-only peer
   by falling back to a classical group, and a composite certificate fits the
   same X.509 slot every relying party already parses.
4. **Regulatory hedging.** BSI (Germany) and ANSSI (France) recommend hybrid
   use in certain contexts, and RFC 10073 notes that "certain jurisdictions
   have recommended that ML-DSA be used exclusively within a PQ/T hybrid
   framework". A hybrid deployment satisfies both the hybrid-recommending and
   the hybrid-neutral regulators at once.
5. **NIST accommodates hybrids in validation.** NIST IR 8547 (final, Oct
   2026) §3.2 discusses hybrid approaches, and hybrid key establishment is
   accommodated in FIPS 140 validation provided at least one component is
   NIST-approved (per the CSA research note on IR 8547, secondary source).
   RFC 10024 §5 explains the FIPS-approved key derivation for its groups.

## 3. What hybrid crypto costs — the additional considerations

1. **Security is not the sum of the parts.** A hybrid is secure if at least
   one component is secure *only if the combiner is sound*. A bad combiner
   (e.g. XOR-ing shared secrets without domain separation, or feeding both
   secrets into a KDF in a way that lets one component's weakness leak into
   the other) can be weaker than either component alone. RFC 9954's security
   analysis "relies crucially on the TLS 1.3 message transcript, and one
   cannot assume a similar hybridization is secure in other protocols"
   (RFC 10024 §5). Do not transplant a TLS hybrid construction into another
   protocol and assume it holds.
2. **Composite ML-DSA is strictly weaker than pure ML-DSA.** RFC 10073
   §9.2: composite ML-DSA is EUF-CMA secure if at least one component is, but
   **none** of its combinations are SUF-CMA secure against a quantum
   adversary, and "replacing an ML-DSA signature with a Composite ML-DSA
   signature is a reduction in security and should not be used in
   applications sensitive to the difference between SUF-CMA and EUF-CMA
   security". A hybrid chosen for regulatory comfort can therefore be a
   security downgrade for signature applications that need strong
   unforgeability.
3. **Size and performance.** X25519MLKEM768 puts 1,216 bytes on the wire for
   the client key share (vs 32 bytes for X25519 alone) and 1,120 bytes for the
   server share; composite certificates are substantially larger than
   classical ones (ML-DSA-65 public key 1,952 bytes, signature 3,293 bytes,
   plus the classical component). Consequences: handshake fragmentation,
   middlebox/TLS-inspection failures, larger certificate chains, slower
   verification, and problems on constrained devices. Test boundary devices
   before enabling hybrid groups (see crosswalk row PQC-X087, SC-7).
4. **Downgrade risk.** A hybrid deployment that silently negotiates
   classical-only groups with legacy peers is, for those connections, not
   quantum-resistant at all. The risk is invisible unless negotiation is
   monitored: a TLS inspection device that lacks the hybrid group will
   silently negotiate classical X25519. Evidence must come from observed
   negotiations (captures/logs), not from configuration intent.
5. **Shared-fate risks.** RFC 10024 notes that ML-KEM encapsulation
   randomness `m` is disclosed to the peer, so an insecure RNG affects both
   components; "if the same insecure RNG is used by both algorithms, then a
   disclosure of state by one of the algorithms will also affect the security
   of the other algorithm". A hybrid does not hedge against a broken RNG, a
   broken KDF, or a side-channel that leaks both components' secrets.
6. **Algorithm substitution.** A composite algorithm's single OID hides two
   algorithms; a verifier that does not understand the composite OID may
   reject the certificate, and an attacker who can substitute one component
   (e.g. replace the classical half's parameters) may change the security
   properties without changing the outer algorithm identifier. RFC 10073
   addresses this with per-combination OIDs and weak non-separability (context
   strings), but the property is subtle and implementation-dependent.
7. **State management for stateful hybrids.** LMS/XMSS (CNSA 2.0 firmware
   signing) are stateful: reusing state destroys security. A hybrid that
   pairs a stateful scheme with a classical scheme inherits the state-
   management burden in full.
8. **Certification order matters.** RFC 10024 §5: for X25519MLKEM768 the
   ML-KEM shared secret is placed first, so the ML-KEM implementation must be
   certified for a FIPS-approved deployment; for SecP256r1MLKEM768 and
   SecP384r1MLKEM1024 the ECDHE secret is first, so the ECDHE implementation
   must be certified instead. Choosing the wrong group for your certification
   position silently breaks the FIPS claim.

## 4. Standardized hybrid constructions

| Construction | Status (verified 2026-12-04) | What it is |
|---|---|---|
| **RFC 9954, Hybrid Key Exchange in TLS 1.3** | Informational, **July 2026** | Framework for combining traditional and next-generation key exchanges in TLS 1.3. |
| **RFC 10024, PQ/T Hybrid Key Agreement Mechanisms for TLS 1.3** | Standards Track, **August 2026** | Three groups: X25519MLKEM768 (IANA 4588, Recommended: Y), SecP256r1MLKEM768 (4587, N), SecP384r1MLKEM1024 (4589, N). Obsoletes the pre-standard Kyber768 code points. |
| **RFC 10073, Composite ML-DSA for X.509** | Standards Track, **November 2026** | Composite pairings of ML-DSA with RSA-PSS, RSA-PKCS1-v1_5, ECDSA, Ed25519, Ed448; one OID per combination; EUF-CMA only. |
| **RFC 9794, Terminology for PQ/T Hybrid Schemes** | Informational, June 2025 | Definitions (PQ/T hybrid scheme, composite cryptographic element, etc.) used by RFC 9954/10024/10073. |
| **RFC 9881 (ML-DSA in X.509) / RFC 9882 (ML-DSA in CMS)** | Proposed Standard, **October 2025** | Pure ML-DSA algorithm identifiers; the base on which composites build. |
| **NIST SP 800-56C Rev. 2** | Final, **August 2020** | Permits hybrid shared secrets Z' = Z \|\| T; specifies one-step and two-step KDFs. |
| **NIST SP 800-227, §4.6** | Final, **September 2025** | Guidance on combining PQ and classical key-establishment schemes; approved key combiners (§§4.6.1–4.6.2); security considerations (§4.6.3). |

## 5. Draft specifications (NOT final — do not build production on the draft text)

| Draft | Status (verified 2026-12-04) | What it is |
|---|---|---|
| **draft-ietf-ipsecme-ikev2-mlkem-08** | Internet-Draft, 27 Jun 2026, **expires 29 Dec 2026**; -09 dated 5 Jul 2026 also observed | ML-KEM in IKEv2, alone or as an additional exchange alongside a traditional exchange. No RFC yet. |
| **draft-ietf-lamps-pq-composite-kem** | Internet-Draft, rev. 22, 12 Oct 2026 (per secondary tracker); IESG-approved, RFC pending | Composite ML-KEM keys for X.509/CMS. Track the RFC; do not build on the draft text. |
| **draft-ietf-tls-mlkem** (pure ML-KEM groups) | IESG-approved 3 Sep 2026; RFC Editor hold released 1 Dec 2026; **Informational**, Recommended: N | Pure ML-KEM-512/768/1024 as TLS groups (code points 0x0200–0x0202). Saves 64 bytes vs the hybrid; the IETF registry makes no suitability statement for it. |
| **draft-ietf-tls-mldsa** (ML-DSA in TLS) | In RFC Editor queue (per secondary reporting, Oct 2026) | Pure ML-DSA authentication in TLS 1.3. Not yet an RFC. |
| **Constrained-device PQC** (draft-ietf-… "Adapting Constrained Devices for PQC", rev. -11, 29 Oct 2026) | Internet-Draft, work in progress | Complications of PQC on constrained devices. Cited in IR 8547 discussion; not a standard. |

## 6. Experimental and vendor-specific approaches

- **X-Wing** (hybrid KEM combining X25519 and ML-KEM-768 with a custom
  combiner): a well-known experimental construction, deployed in some
  libraries (Cloudflare circl has an implementation). **Verified live
  5 Dec 2026 (A-16)** — IETF Internet-Draft
  `draft-connolly-cfrg-xwing-kem-11` (rev. -11, September 2026, expires
  27 March 2027): "This memo defines X-Wing, a general-purpose
  post-quantum/traditional hybrid key encapsulation mechanism (PQ/T KEM)
  built on X25519 and ML-KEM-768." The draft is work in progress, not a
  standard and not an RFC — do not cite it as standardised.
- **OpenSSH `mlkem768x25519-sha256`**: hybrid key exchange, default in
  OpenSSH 10.0 (release notes, 9 Apr 2025: "the hybrid post-quantum
  algorithm mlkem768x25519-sha256 is now used by default for key
  agreement"). Vendor/product default, not an IETF standard.
  **VERIFIED against the primary source (OpenSSH release notes,
  https://www.openssh.org/txt/release-10.0) 5 Dec 2026.**
- **Cloudflare/Google/Chrome deployment of X25519MLKEM768**: widely deployed
  (Cloudflare reported ~70–73% of human HTTPS traffic negotiating PQC key
  agreement in late 2026, per secondary reporting). Deployment fact, not a
  standard; figures are vendor-reported and were not independently verified.
- **RFC 8784 (mixed PSK in IKEv2)**: an existing standardised way to mix
  pre-shared keys into IKEv2. **UNVERIFIED in this pass** — mentioned only as
  a pointer for follow-up.
- **RFC 9370 (multiple key exchanges in IKEv2)**: the existing standardised
  mechanism for combining exchanges in IKEv2. **UNVERIFIED in this pass**.

## 7. Protocol-by-protocol migration notes

### TLS 1.3
The migration is furthest along. Enable X25519MLKEM768 alongside X25519;
it is the only hybrid group IANA marks Recommended: Y, and the default in
OpenSSL 3.5, Go 1.24, JDK 27 and Chrome 131 (per secondary reporting).
Certificates do **not** change: a hybrid key exchange still authenticates
with a classical (ECDSA/RSA) certificate, so the connection is quantum-
resistant for confidentiality but not for authentication. Pure ML-KEM groups
are Informational/Recommended: N — use them only where a mandate requires
pure NIST algorithms. Watch middleboxes: the 1,216-byte client share can
push the first handshake packet past one MTU and break old equipment.

### IKEv2 / VPN
The least standardised area. The ML-KEM draft is unfinished and expires
29 Dec 2026; plan pilots, not production cutover, and track the draft. Note
that VPN gateways are "traditional networking equipment" in the CNSA 2.0
timeline (support/prefer by 2026, exclusive by 2030) — the NSS deadline
assumes a standard will exist in time, which is not guaranteed.

### PKI and certificates
Two routes, different trade-offs. **Dual certificates** (separate classical
and PQC certificates for the same identity) are operationally heavy but keep
both verifiers happy. **Composite certificates** (RFC 10073) fit one X.509
slot and give protocol backwards compatibility, at the cost of EUF-CMA-only
security and larger certificates. Pure ML-DSA certificates (RFC 9881) are the
end state. Sequence: inventory certificates (PQC-C01), test verifier support,
pilot composites or duals for long-lived roots first, and do not re-issue an
entire hierarchy before verifiers can parse the new format.

### Code and firmware signing
Signing migrates first in every timeline (CNSA 2.0: support/prefer by 2025,
exclusive by 2030) because a root of trust must be quantum-resistant before
the systems that depend on it. Options: ML-DSA (general purpose), SLH-DSA
(conservative, stateless, large signatures), LMS/XMSS (stateful, CNSA 2.0
requirement for NSS firmware signing — state reuse is catastrophic, so state
management is the whole risk). Long field lifetimes make firmware the
highest-priority signature migration.

### Key derivation and combiners
The combiner is the security-critical part. Use only specified combiners:
TLS 1.3's HKDF-based key schedule over the concatenated shared secrets
(RFC 9954/10024); SP 800-56C Rev. 2 one-step/two-step KDFs; SP 800-227 §4.6
approved key combiners. Never invent a combiner (no XOR of secrets without
domain separation, no ad-hoc concatenation into a hash without analysis).
The combiner's security analysis is protocol-specific — a TLS-proven
combiner does not transfer to another protocol.

## 8. Compliance: what a hybrid does and does not prove

- A hybrid implementation is **not** automatically compliant merely because
  it contains a PQC algorithm. Compliance is a property of the deployment
  against a specific control: the module must be validated (SC-13 / FIPS
  140-3), the negotiated groups must be observed (not merely configured),
  the combiner must be a specified one, and the classical component must
  still be approved (a hybrid with a broken classical half and an unvalidated
  PQC half proves nothing).
- For NSS, a hybrid does **not** satisfy CNSA 2.0: NSA requires pure
  ML-KEM-1024/ML-DSA-87 and does not require hybrids. A vendor selling
  "CNSA 2.0 compliant hybrid" into NSS is misrepresenting the requirement.
- For DORA/NIS2/GDPR/ISO 27001, a hybrid is evidence toward a cryptography
  control, not a tick-box: the evidence is the policy naming the hybrid
  groups, the configuration, and the observed negotiations.
- Composite ML-DSA's EUF-CMA limitation must be recorded in the risk
  assessment wherever composites are used; using a composite where SUF-CMA
  is required is a security regression, not a migration step.

## 9. Cryptographic agility

Hybrids are a means to agility, not agility itself. Agility is the
organisational property of being able to change algorithms without redesign:
algorithm registries, configuration-driven selection, abstraction layers,
tested swap procedures, and a crypto inventory that tells you what to change.
Evidence of agility is a *demonstrated* swap (or a tested rollback), not a
policy sentence. DORA RTS Art. 6(4) is the only destination provision in this
crosswalk that comes close to requiring it (provisions to update/change
cryptographic technology as cryptanalysis develops). Treat hybrid deployment
as one agility exercise; schedule the next one (pure PQC, then the next
algorithm) before the current one finishes.

## 10. Open questions for expert review

1. Whether composite ML-DSA's EUF-CMA limitation should bar its use for
   code-signing roots in the Sindria context, or whether EUF-CMA is
   acceptable there.
2. Whether to recommend X25519MLKEM768 as the universal TLS default for
   clients, given the CNSA 2.0 position (pure ML-KEM-1024 for NSS) and the
   FIPS-certification ordering issue in RFC 10024 §5.
3. VPN migration path while the IKEv2 ML-KEM draft is unfinished — whether to
   recommend RFC 9370 multiple exchanges as an interim, pending verification
   of its status.
4. X-Wing hybrid default: **resolved in A-16 (5 Dec 2026)** — verified live
   against IETF Internet-Draft `draft-connolly-cfrg-xwing-kem-11` (rev. -11,
   September 2026, expires 27 March 2027). It belongs in the
   experimental inventory: an Internet-Draft, not standardised, not an RFC.
   (The OpenSSH default was verified live 5 Dec 2026 against the OpenSSH
   10.0 release notes; that half of this item is resolved.)
5. Constrained-device guidance: the IETF draft is unfinished and no framework
   maps PQC-C22; expert input needed on whether to include device-specific
   recommendations at all.
