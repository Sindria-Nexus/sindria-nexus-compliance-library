# Singapore — PQC regulatory sources

**Status date:** 4 December 2026. Verification method per item is given in
`../standards/source_catalogue.csv`.

## 1. CSA quantum-safe migration timeline (14 Oct 2026)

**Instrument:** Cyber Security Agency of Singapore (CSA) — press release
"CSA Sets Out Quantum-Safe Migration Timeline for Organisations and Launches
New Grant" (14 Oct 2026), plus CSA quantum-safe migration guidance to CII
owners (Jun 2026) and a CSA advisory for other organisations.
**Legal character:** guidance with dated milestones; CII-owner milestones are
framed as requirements on CII owners under the existing CII regime, while the
milestones for other organisations are expressly **encouraged**, not mandated.

**Milestones:**
| Who | Milestone |
|---|---|
| CII owners | Quantum-safe migration guidance issued Jun 2026 |
| CII owners | Submit quantum-safe migration plans to CSA by **31 Mar 2027** |
| CII owners | New CII procurement must factor in quantum-safe considerations from **1 Jan 2028** |
| CII owners | Complete migration of CII systems by **31 Dec 2031** |
| Other organisations exposed to quantum risk | Migration plan in place by **end 2027** (encouraged) |
| Other organisations exposed to quantum risk | Complete migration by **2035** (encouraged, in line with international guidance) |

**Support:** Quantum-Safe Migration Handbook v1.0 and Quantum Readiness Index
(QRI) (Jul 2026, updated after public consultation); Quantum-Safe Kickstarter
Grant — open 1 Nov 2026 to 31 Oct 2027, pilots up to six months, up to 70% of
eligible project costs, priority to CII owners.

**Source (primary-search):** https://www.csa.gov.sg/news-events/press-releases/csa-sets-out-quantum-safe-migration-timeline-for-organisations-and-launches-new-grant/

## 2. CSA advisory AD-2026-020 (after the 30 Nov 2026 lattice papers)

CSA's advisory on the Anthropic research (30 Nov 2026 papers) states:
- **Migration timelines remain unchanged** (CII by end-2031; others encouraged
  by 2035); complete migration ahead of the timelines where feasible.
- Continue migrating to recommended PQC standards, including **ML-KEM and
  ML-DSA**; prioritise CII systems, long-lived sensitive data, internet-facing
  systems (web/email servers, VPN gateways), and long-lifespan equipment.
- Build crypto-agility into migration; treat quantum-safe migration as an
  ongoing process, not a one-off exercise.
- CSA will monitor advances in quantum computing and AI-enabled cryptanalysis
  and update recommendations as necessary.

**Source (primary-search):** https://www.csa.gov.sg/alerts-and-advisories/advisories/ad-2026-020/

## 3. MAS financial-sector consultation (6 Nov 2026) — PROPOSED, NOT FINAL

**Instrument:** Monetary Authority of Singapore consultation paper on
quantum-safe migration guidance and timelines for the financial sector.
Comments closed 23 Nov 2026.
**Proposed supervisory expectations (do NOT cite as MAS expectations until
finalised):**
- CIIOs, D-SIBs and NETS: plan to MAS by 30 Jun 2027; CIIOs complete CII
  migration by 31 Dec 2029.
- All financial institutions: plan by 31 Dec 2027; critical systems by
  31 Dec 2030; all remaining systems by 31 Dec 2034.
**Source (secondary in this pass):** https://cpl.thalesgroup.com/blog/data-security/building-an-evidence-based-quantum-safe-migration-plan
— primary MAS consultation paper not fetched live.

## 4. What Singapore does NOT have (as of 4 Dec 2026)
- No PQC statute; the binding force runs through the CII regime (Cybersecurity
  Act) for CII owners and through MAS supervisory expectations (proposed) for
  financial institutions.
- No Singapore-specific algorithm list identified — CSA points to the NIST
  PQC standards (ML-KEM, ML-DSA) in its advisory.

## 5. Sources
`../standards/source_catalogue.csv` (rows SG-*). Primary-search: CSA press
release, CSA advisory AD-2026-020. Secondary: Thales, TechDirectory, DIGICONAsia.
