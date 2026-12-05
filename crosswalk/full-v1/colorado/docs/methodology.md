# Methodology

> **NOT YET ATTORNEY-REVIEWED.** This is a public crosswalk, not legal advice.
> **Last verified:** 4 December 2026. **Next check:** 18 February 2027.

## What this section does

It maps Colorado SB 26-189 against the 69 ISO/IEC 42001 mapped items (31 management-system clause/subclause requirements plus 38 Annex A reference controls): 6
requirements, 47 mappings (34 Partial, 13 None, 0 Full). A Partial means
the mapped item helps with part of the requirement and leaves a gap, stated in
the mapping's Gap field. A None means the mapped item does not help at all. No
single ISO/IEC 42001 mapped item fully satisfies a Colorado requirement on its own — the law and the
standard do different jobs, and this section says so rather than
forcing a fit.

## Sources — official first

Official sources come first: the Colorado General Assembly
(leg.colorado.gov) for the signed act text, and the Colorado Attorney
General's rulemaking page (coag.gov/ai) for the status of the implementing
rules. Every mapping row rests on the SB 26-189 signed act, read directly
on leg.colorado.gov on 1 December 2026.

Three claims rest on sources other than a direct official read, and all three are
flagged in the Notes of the affected requirement row rather than presented
as if the official text had been read:

- **The CCPA civil penalty figure ($20,000 per violation)** in the Notes
  of CO-SB26189-1706 — read via a Justia mirror of CRS §6-1-112 (2025
  edition), not a direct codified read (CO-U-03).
- **The enforcement stay in X. AI LLC v. Weiser** (CO-U-02) — verified
  through secondary reporting (legal-news trackers), not by a
  direct read of the court order.
- **The eDocket status of the adopted rules** (CO-U-01) — verified
  through secondary reporting (legal-news trackers), not by a
  direct read of the Secretary of State's eDocket.

The adopted rules text itself (4 CCR 904-6) was deliberately NOT used as a
source for any requirement: the rules were adopted 19 November 2026 but are
not final, are not published in the Code of Colorado Regulations, and have
no published effective date, so their content may change before they bind
anyone. The requirements rest on the statute only. Re-reading the rules
once final and re-mapping §§6-1-1704 and 6-1-1705 is open item CO-U-04.

Every row's source route is recorded the same way: `Source_Type` is
"Official text read", "Official URL cited; direct read not confirmed",
"Mirror", or "Secondary (law firm)". See [sources.md](sources.md) for the
full source table and [source-verification.md](source-verification.md) for
what is still open.

## Confidence

- **High** — the requirement's text was read directly in an official
  source, the ISO/IEC 42001 item's scope was confirmed from a public description,
  and no open item bears on that requirement. 22 of the 47 mappings are
  High: the 16 mappings of CO-SB26189-1702 and the 6 mappings of
  CO-SB26189-1703, resting on the signed act read directly on
  leg.colorado.gov 1 December 2026.
- **Medium** — everything else. Medium explicitly covers four cases: a
  text read through a mirror, a text read through a secondary document
  (such as a legal-news tracker), an official source whose direct read is not
  confirmed, and an official read where an open item bears on the
  requirement. The last case covers all 25 Medium rows here: the 4
  mappings of CO-SB26189-1701 (the pending rules may add "materially
  influence" presumptions, examples and objective indicators under
  §6-1-1706(5)(b), which bear on the scope test — CO-U-01); the 8
  mappings of CO-SB26189-1704 and the 10 mappings of CO-SB26189-1705
  (the adopted-but-not-final rules would clarify the post-adverse-outcome
  disclosure content and the consumer-rights implementation — CO-U-01);
  and the 3 mappings of CO-SB26189-1706 (enforcement is stayed in
  X. AI LLC v. Weiser — CO-U-02). Medium does not mean the mapping is
  wrong; it means an open item still bears on it, so the mapping should
  be checked against the official text before it is relied on. 25 of the
  47 mappings are Medium.

## How a requirement was built

Each requirement states the duty in plain language, cites the exact
section, and records its effective date (1 January 2027 for all six; the
rulemaking directions in §§6-1-1704(4) and 6-1-1705(3) took effect upon
passage, 14 May 2026, and are noted as such). Each mapping states the
mapped item, the match (Partial or None), the gap the item leaves, and
evidence examples — the records an auditor would look for. The ISO/IEC
42001 item scope was confirmed from public descriptions, not from the paid
standard. No text from the standard is
reproduced here — only clause numbers, item titles, and original
summaries.

## Colorado scope

This section covers SB 26-189 only: CRS §§6-1-1701–6-1-1706, the repeal
and reenactment of part 17 of article 1 of title 6. No grouping was applied: each section is one requirement row. Two sections of the
reenacted part 17 are deliberately NOT mapped as requirements, and one
neighbouring act is out of scope:

- **§6-1-1707 (liability, fault allocation, indemnification ban)** — this
  section allocates fault between developers and deployers in actions
  alleging unlawful discrimination under existing anti-discrimination law
  and voids contract terms indemnifying a party for its own discrimination
  liability. It imposes no standalone compliance duty mappable to an
  ISO 42001 control; it is a liability rule for litigation, not an
  operational duty. It is described in [triage.md](triage.md) so the
  omission is visible.
- **§6-1-1708 (compliance with other legal obligations — insurers,
  HIPAA covered entities, FDA medical devices)** — this section sets
  scope carve-outs (insurers subject to §10-3-1104.9 are deemed in
  compliance for insurance practice; HIPAA covered entities and their
  business associates are outside §§6-1-1701–6-1-1706 except for
  employment decisions; FDA-regulated medical devices and related R&D are
  outside the part). A carve-out narrows who the duties bind; it is not
  itself a duty. The carve-outs are recorded in the Applies_To and Notes
  context in [triage.md](triage.md).
- **HB 26-1263, the Chatbot Safety Act** — a separate act (conversational
  AI services: age estimation, AI-identity disclosure, teen safeguards,
  suicide and self-harm protocols, annual reporting to the Attorney
  General), act effective 12 August 2026; operator duties begin 1 January 2027; covered by the same AG rulemaking
  (4 CCR 904-6). It is not part of SB 26-189 and is not mapped here.

## What "last verified" means

"Last verified: 4 December 2026" is the date of the latest source check in
[sources.md](sources.md) (the DOJ Complaint in Intervention, verified 4 December 2026; the Final Fiscal Note was checked 3 December 2026); the section's data snapshot is 1 December 2026. The data files carry a
`Snapshot_Date` of 2026-12-01 on every row. `Date_Accessed` in the
mappings file is the date a source was actually read, where one is
established; it is blank where no real access date is established — a blank
is not a missing value to be filled in from the snapshot date.

## Maintenance

This section is re-checked next on 18 February 2027, and sooner
if any of these happen:

- **The Attorney General rules (4 CCR 904-6) are filed and published**
  (CO-U-01, CO-U-04) — re-read the final rules and re-map
  CO-SB26189-1701 (scope test), CO-SB26189-1704 (disclosure content) and
  CO-SB26189-1705 (consumer rights) against them.
- **The stay lifts or the court rules in X. AI LLC v. Weiser** (CO-U-02)
  — the preliminary-injunction motion is due within 28 days after 'final
  adoption' of the rules (the order's term — it does not define whether the 19 Nov 2026 adoption date or the publication date controls; see CO-U-02), and enforcement is barred until 14 days after
  the court rules on it.
- **The §6-1-112 penalty figure is confirmed against the official CRS
  text** (CO-U-03).
- **Any Colorado amendment** to SB 26-189, or a new regulation or guidance
  under it.
- **A court decision** affecting SB 26-189.

## Limits

- This section is not attorney-reviewed and is not legal advice.
- It does not assess whether any organisation is compliant.
- It does not cover federal law except for the stay and the federal
  preemption position noted in [triage.md](triage.md), which are watch
  items, not legal conclusions.
- The ISO/IEC 42001 control descriptions are original summaries, not
  quotations from the standard.
