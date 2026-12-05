# Methodology

> **NOT YET ATTORNEY-REVIEWED.** This is a public crosswalk, not legal advice.
> **Last verified:** 1 December 2026. **Next check:** 18 February 2027.

## What this section does

It maps the NIST AI Risk Management Framework 1.0 (AI RMF 1.0, NIST AI
100-1, January 2023) against the 69 ISO/IEC 42001 mapped items (31 management-system clause/subclause requirements plus 38 Annex A reference controls): 37 requirements, 127
mappings (121 Partial, 6 None, 0 Full). A Partial means the mapped item helps
with part of the requirement and leaves a gap, stated in the mapping's Gap
field. A None means the mapped item does not help at all. No single ISO/IEC 42001 mapped item fully
satisfies an AI RMF requirement on its own — the framework and the
standard do different jobs, and this section says so rather than forcing
a fit.

## Sources — official first

There is one source for the requirement text: the official NIST publication
itself, NIST AI 100-1, read directly from the PDF published by NIST at
`https://nvlpubs.nist.gov/nistpubs/ai/NIST.AI.100-1.pdf` (DOI
10.6028/NIST.AI.100-1), downloaded and read 1 December 2026. The NIST
AI RMF web page (`https://www.nist.gov/itl/ai-risk-management-framework`)
was read the same day to confirm the release date (26 January 2023), the
voluntary status, and the revision notice. No mirror and no secondary
source was used for any requirement. See [sources.md](sources.md) for the
full source table and [source-verification.md](source-verification.md) for
what is still open.

The NIST AI RMF is **not** ISO 42001. They are separate frameworks from
separate bodies: the AI RMF is voluntary guidance from the U.S. National
Institute of Standards and Technology; ISO/IEC 42001 is a management-system
standard from ISO and IEC. The crosswalk maps one against the other. Do
not read any requirement here as an ISO 42001 requirement, or any control
as a NIST requirement.

## How a requirement was built

The AI RMF Core (Part 2, Section 5 of NIST AI 100-1) states 72
subcategories across four functions — GOVERN 19, MAP 18, MEASURE 22,
MANAGE 13 — each stating an outcome to be achieved (Tables 1–4, pp.
22–33). This section states 37 requirements, so subcategories were
grouped into requirements under one rule:

- **Adjacent subcategories within one category were combined into a
  single requirement where they state one coherent outcome; a subcategory
  stands alone where it states a distinct duty. No requirement crosses a
  category boundary.**

Examples: GOVERN 1.3–1.4 form one requirement (risk management calibrated
to risk tolerance and established transparently); GOVERN 1.6 (AI system
inventory) and GOVERN 1.7 (safe decommissioning) stand alone because each
states a distinct duty. Every requirement's Notes field records which
subcategories it covers, and the coverage was checked mechanically: the
37 requirements cover all 72 subcategories exactly once — none missing,
none repeated, none crossing a category boundary.

The grouping is this build's derivation. The subcategory text was read
directly in the official PDF, and no open item bears on any
requirement's identity.

Each requirement states the outcome in plain language, cites the exact
AI RMF location, and records the publication date (26 January 2023) as
its Effective_Date, with a note that the framework is voluntary guidance
and no duty takes effect on any date. Each mapping states the mapped item, the
match (Partial or None), the gap the item leaves, and evidence
examples — the records an auditor would look for. The ISO/IEC 42001
item scope was confirmed from public descriptions, not
from the paid standard. No text from the standard is reproduced here —
only clause numbers, item titles, and original summaries.

## Confidence

- **High** — the requirement's text was read directly in an official
  source, the ISO/IEC 42001 item's scope was confirmed from a public description,
  and no open item bears on that requirement. All 127 mappings are High.
- **Medium** — everything else. Medium explicitly covers four cases: a
  text read through a mirror, a text read through a secondary document,
  an official source whose direct read is not confirmed, and an official
  read where an open item bears on the requirement. None of the 127 rows
  falls in any of those cases: the underlying subcategory text was read
  directly in the official PDF, the ISO control scopes were confirmed
  from public descriptions, and no open item genuinely bears on any row —
  N-02 is a watch item only (no revised version exists yet).
  High reflects source reading and scope confirmation, not expert review.

## Scope

This section covers AI RMF 1.0 (NIST AI 100-1) only — the four functions
and their categories and subcategories. It does not cover:

- **The NIST-AI-600-1 Generative AI Profile** (July 2024). The profile
  proposes actions for generative-AI risk management that align to the
  AI RMF Core; it is a companion profile, not part of AI RMF 1.0, and it
  is out of scope for this section. Whether it belongs in a later version
  is an open decision for the expert reviewer.
- **The AI RMF Playbook.** The Playbook suggests ways to achieve the
  Core's outcomes; it is implementation guidance, not requirements, and
  no requirement here rests on it.
- **The seven trustworthy AI characteristics (Section 3).** Read for context only; they are characteristics of trustworthy AI, not Core subcategories, and no requirement rests on them.
- **Any revision of AI RMF 1.0.** NIST states AI RMF 1.0 is being revised
  as part of the White House AI Action Plan; we found no revised version
  as of 1 December 2026 (N-02). This section maps AI RMF 1.0
  as published.

## Mapped items not used

65 of the 69 ISO/IEC 42001 mapped items (31 clause/subclause requirements plus 38 Annex A controls) appear in at least one mapping. Four
do not, deliberately:

- **7.5.1, 7.5.2, 7.5.3** (documented information — general, creating and
  updating, control of documented information) and **9.3.3** (management
  review results). These are generic document-control and record-keeping
  plumbing: they say how documents are identified, formatted, approved,
  stored, and how review outputs are recorded. They support every
  documented duty in the framework and none in particular, so mapping
  them per requirement would add noise, not signal. They are not mapped
  to any requirement, and that is a decision, not an omission.

## What "last verified" means

"Last verified: 1 December 2026" is the date the sources in
[sources.md](sources.md) were checked. The data files carry a
`Snapshot_Date` of 2026-12-01 on every row. `Date_Accessed` in the
mappings file is the date a source was actually read (2026-12-01 on every
row); it is blank where no real access date is established — a blank is
not a missing value to be filled in from the snapshot date.

## Maintenance

This section is re-checked next on 18 February 2027, and sooner
if any of these happen:

- **A revised AI RMF is published (N-02):** NIST publishes a revision of
  AI RMF 1.0 under the White House AI Action Plan. A revision changes
  the requirement text itself and needs a new pass, not a spot-check.
- **The GenAI Profile decision is made:** if NIST-AI-600-1 is brought
  into scope, its profile actions need requirements and mappings of their
  own.
- **A new NIST AI RMF resource changes the reading of a subcategory:**
  a new Playbook entry or Crosswalk that bears on a mapping's rationale.

## Limits

- This section is not attorney-reviewed and is not legal advice. The
  AI RMF is voluntary guidance; nothing here states a legal duty.
- It does not assess whether any organisation is compliant with anything.
- It does not cover the Generative AI Profile, the Playbook, or any
  revision of AI RMF 1.0.
- The ISO/IEC 42001 control descriptions are original summaries, not
  quotations from the standard.
