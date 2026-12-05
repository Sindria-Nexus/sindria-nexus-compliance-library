# Australia — PQC regulatory sources

**Status date:** 4 December 2026. Verification method per item is given in
`../standards/source_catalogue.csv`.

## 1. ASD/ACSC — "Planning for post-quantum cryptography"

**Instrument:** Australian Signals Directorate / Australian Cyber Security
Centre, "Planning for post-quantum cryptography" (first published Jul 2022;
last updated Sep 2025).
**Legal character:** guidance / recommendation in the ASD Information Security
Manual (ISM) framework — not a statute.
**Core recommendation:** cease the use of traditional asymmetric cryptography
(RSA, Diffie-Hellman, ECDH, ECDSA) **by the end of 2030**, replacing it with
ASD-approved post-quantum algorithms.
**Milestones:**
- **By end 2026** — refined PQC transition plan in place (security goals,
  risk tolerances, dependencies, data value).
- **By end 2028** — transition commenced, starting with critical systems and
  data (systems critical to the organisation's function; highly sensitive,
  classified or long-lived data; systems likely to be difficult or slow to update).
- **By end 2030** — transition complete.
- **Post-2030** — continually monitor and validate PQC implementations.
The 2030 target already includes contingencies for disruptive technology
breakthroughs and external factors; organisations should add their own
contingencies for internal delays.

**Framework:** ASD encourages the **LATICE** framework — Locate and inventory
traditional asymmetric cryptography; Assess value/sensitivity; Triage and
prioritise; Implement PQC algorithms; Communicate and Educate (including a
Cryptographic Bill of Materials, CBOM).

**Position on hybrids:** ASD does **not recommend** hybrid schemes, does not
prohibit them, and expects organisations to move to purely post-quantum
algorithms, with traditional asymmetric cryptography retired by end-2030.
(Secondary-sourced; verify against ASD text before citing.)

**Source:** https://www.cyber.gov.au/sites/default/files/2026-10/Planning%20for%20post-quantum%20cryptography%20%28September%202025%29.pdf

## 2. ASD Information Security Manual — Guidelines for cryptography (Sep 2026 edition)

- **Control ISM-2073:** a post-quantum cryptography transition plan is
  developed, implemented and maintained.
- **Control ISM-1917:** development/procurement of new cryptographic
  equipment, applications and libraries ensures support for **ML-DSA-87,
  ML-KEM-1024, SHA-384, SHA-512 and AES-256 by no later than 2030**.
- RSA, DH, ECDH and ECDSA will not be approved beyond 2030.
- New equipment/applications/libraries intended for use beyond 2030 should be
  procured with the goal of supporting ASD-approved PQC algorithms by 2030.
- Note the symmetric point: SHA-384/SHA-512 and AES-256 are required
  alongside the PQC algorithms — symmetric crypto is upgraded in key size,
  not replaced.

**Source:** https://www.cyber.gov.au/sites/default/files/2026-08/23. ISM - Guidelines for cryptography (September 2026).pdf

## 3. Related ASD/ACSC publications
- "Post-quantum questions to ask your vendors" (Jul 2026) — vendor-facing
  guidance, recognising crypto is often embedded in industrial control,
  access control and network devices with long asset lifecycles.
- ACSC annual cyber threat reporting (2025–26) notes the same 2030 target
  and urges earlier completion where AI accelerates quantum-computing
  developments.

## 4. What Australia does NOT have (as of 4 Dec 2026)
- No PQC-specific statute; the 2030 date is an ISM recommendation, applied
  through the ISM's normal government/compliance channels rather than a
  standalone PQC law.
- No Australian algorithm selection distinct from the NIST suite (ML-KEM,
  ML-DSA; SLH-DSA position in the ISM not separately confirmed in this pass).

## 5. Sources
`../standards/source_catalogue.csv` (rows AU-*). Primary-search: ASD planning
guidance PDF, ISM Guidelines for cryptography (Sep 2026).
