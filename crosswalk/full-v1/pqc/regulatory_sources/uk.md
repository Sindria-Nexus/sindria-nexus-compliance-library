# United Kingdom — PQC regulatory sources

**Status date:** 4 December 2026. Verification method per item is given in
`../standards/source_catalogue.csv`.

## 1. NCSC migration timelines (20 Mar 2025)

**Instrument:** NCSC, "Timelines for migration to post-quantum cryptography"
(published 20 Mar 2025).
**Legal character:** guidance — advisory milestones, **not statutory deadlines**.
**The three phases:**
- **By 2028** — discovery and assessment: identify cryptographic services
  needing upgrades; build an initial migration plan (including highest-priority
  activities, supplier dependencies, investment, long-lived hardware roots of
  trust); communicate needs to suppliers.
- **By 2031** — execute highest-priority upgrades; refine the plan so there is
  a thorough roadmap to full migration; ready infrastructure to support PQC.
- **By 2035** — complete migration to PQC of all systems, services and products.
  (NCSC notes a limited number of less commonly used technologies may face
  greater challenges migrating by 2035.)

**Audience:** primarily technical decision-makers and risk owners of large
organisations, operators of critical national infrastructure (including
industrial control systems), and companies with bespoke IT. For many SMEs the
NCSC expects migration to arrive via managed security service providers.

**Position on hybrids:** hybrid accepted as an interim step; long-term target
is post-quantum only. (Secondary-sourced; verify against the NCSC guidance
text before citing as NCSC's position.)

**Position on harvest-now-decrypt-later:** NCSC has warned sensitive encrypted
data should be assumed already collected.

**Source:** https://www.ncsc.gov.uk/sites/default/files/pdfs/news/pqc-migration-roadmap-unveiled.pdf
(announcement) and the NCSC guidance page "Timelines for migration to
post-quantum cryptography". The NCSC also publishes "Next steps in preparing
for post-quantum cryptography" guidance (referenced by ASD Australia for
hybrid-scheme information).

## 2. NCSC statement on the November 2026 lattice research (1 Dec 2026)

NCSC Chief Technology Officer Ollie Whitehouse published a statement on
1 Dec 2026 (secondary-sourced in this pass; primary ncsc.gov.uk page not
fetched): the Anthropic lattice research is significant theoretical work but
does not threaten ML-KEM or ML-DSA as deployed; the computing resources
required are far beyond reach; organisations should keep migrating on the
NCSC timelines, with focus on 2031 for high-priority systems and services.
NCSC guidance is unchanged.

## 3. What the UK does NOT have (as of 4 Dec 2026)
- No statutory PQC deadline and no PQC-specific legislation identified.
- No UK-specific algorithm list — the NCSC adopts NIST/ENISA positioning
  (no unique algorithms).
- The 2028/2031/2035 dates are indicative targets for industry, government
  and regulators, not enforceable duties. Sectoral regulators (e.g. Ofwat
  price-review cycles, NIS Regulations 2018, NCSC CAF v4.0 — Aug 2025) may
  make them bite in practice for regulated operators, but that is
  sector-specific, not a general PQC law.

## 4. Sources
`../standards/source_catalogue.csv` (rows UK-*). Primary: NCSC announcement
PDF. Secondary: techUK, Computer Weekly, Infosecurity Magazine,
redtigersecurity.com (1 Dec 2026 statement summary).
