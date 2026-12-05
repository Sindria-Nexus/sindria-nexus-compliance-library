# Switzerland — PQC regulatory sources

**Status date:** 4 December 2026. Verification method per item is given in
`../standards/source_catalogue.csv`.

## 1. Position in brief
Switzerland is **outside NIS2** and was not among the 21 European states that
signed the "Securing Tomorrow, Today" joint statement. It has **no binding
PQC deadline**. The instrument that matters is sectoral supervisory guidance
from FINMA (below). Switzerland publishes no independent algorithm list of its
own; FINMA guidance scopes itself by reference to NIST standards.

## 2. FINMA Guidance 05/2026 (9 Jul 2026)

**Instrument:** FINMA Guidance 05/2026 on quantum-safe cryptography.
**Legal character:** supervisory communication, **not new law**. FINMA's view
is that Switzerland's principles-based operational-risk requirements already
cover quantum risk.
**What it expects:**
- Supervised financial institutions to have a **board-adopted PQC strategy /
  migration roadmap by mid-2027** at the latest.
- Institutions to keep a cryptographic inventory.
- The topic to feature more prominently in ongoing supervision.
**Evidence base:** FINMA surveyed 60 Swiss financial institutions at the end
of 2025; only ~8% had a specific quantum-safe roadmap and ~43% had taken no
decision at all (figures per secondary reporting — verify against the FINMA
publication before citing).
**Algorithms:** FINMA names no independent list; guidance is scoped by NIST
citation (ML-KEM, ML-DSA, SLH-DSA as the reference suite). Hybrid position
not specified in the sources read.
**Source (secondary in this pass):** https://panop.io/blog/post-quantum-cryptography-swiss-eu-deadlines/
— primary FINMA publication not fetched live; re-fetch before citing as
primary-verified.

## 3. Federal cybersecurity office (NCSC / BACS)
The federal National Cyber Security Centre (Bundesamt für Cybersicherheit,
BACS) published a paper in December 2026 saying AI-assisted codebreaking now
matters as much as, or more than, quantum computers (per secondary reporting
on https://www.pqc-security.org/deadlines). Details, title and URL were not
verified in this pass — do not cite beyond this note.

## 4. What Switzerland does NOT have (as of 4 Dec 2026)
- No binding PQC deadline, no PQC-specific statute, no national PQC roadmap
  with dated milestones identified.
- No Swiss algorithm list; no Swiss position on hybrids identified.
- EU roadmap milestones do not apply directly (Switzerland is not an EU
  Member State), though Swiss institutions serving EU clients will feel them
  through procurement and counterparty expectations.

## 5. Sources
`../standards/source_catalogue.csv` (rows CH-*). Secondary: panop.io,
pqc-security.org, postquantum.com, exequantum.com.
