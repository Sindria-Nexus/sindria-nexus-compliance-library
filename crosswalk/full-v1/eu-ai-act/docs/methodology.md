# Methodology

> **NOT YET ATTORNEY-REVIEWED.** This is a public crosswalk, not legal advice.
> **Last verified:** 1 December 2026. **Next check:** 18 February 2027.

## What this section does

It maps the EU AI Act against the 69 ISO/IEC 42001 mapped items (31 management-system clause/subclause requirements plus 38 Annex A reference controls): 18
requirements, 70 mappings (65 Partial, 5 None, 0 Full). A Partial means
the mapped item helps with part of the requirement and leaves a gap, stated in
the mapping's Gap field. A None means the mapped item does not help at all. No
single ISO/IEC 42001 mapped item fully satisfies an EU AI Act requirement on its own — the law and
the standard do different jobs, and the section says so rather than
forcing a fit.

## Sources — official first

Official sources come first: the consolidated text of Regulation (EU)
2024/1689 as amended by Regulation (EU) 2026/1744 (CELEX
02024R1689-20260727) on EUR-Lex, read directly on 1 December 2026,
including the articles behind every requirement and the annexes they turn
on (Annexes II, III, IV, V, VI, VII, VIII, IX, XI, XII and XIII); the
Official Journal text of the Digital Omnibus, Regulation (EU) 2026/1744
(OJ L, 24 July 2026; entered into force 27 July 2026), which corroborates the
amendments marked ▼M1 in the consolidated text; and Commission
Implementing Decision (EU) 2026/2274 of 12 October 2026, which published
the reference to EN 18286:2026 in the Official Journal on 14 October
2026.

Two qualifications are recorded openly rather than hidden:

- **The consolidated text is a documentation tool, not the authentic
  text.** EUR-Lex says so on the page: the authentic versions are those
  published in the Official Journal. The articles in this section were
  read in the consolidated text, and the key amended provisions (the new
  Art. 5 prohibitions, the Art. 113 application dates, the Art. 50(2)
  marking duty) were corroborated against the Digital Omnibus Official
  Journal text. That corroboration is not a spot-check. A spot-check of
  the cited articles against the Official Journal PDFs is the remaining
  step before attorney review (EU-U-01). That caveat bears on every row:
  no article-by-article spot-check against the Official Journal text
  has been documented, so all 70 mappings are Medium — but the
  spot-check should still happen.
- **EN 18286 itself was not read.** The standard is a paid CEN document.
  What is stated about it — that it is the only harmonised standard whose
  reference has been published in the Official Journal, that it covers
  the Art. 17 quality management system, and that the presumption runs
  only to the provisions in its Annex ZA — rests on Commission
  Implementing Decision (EU) 2026/2274 and the Commission's announcement
  of the publication, not on the standard's text (EU-U-02).

Every row's source route is recorded the same way: `Source_Type` is
"Official text read", "Official URL cited; direct read not confirmed",
"Mirror", or "Secondary (law firm)". See [sources.md](sources.md) for the
full source table and [source-verification.md](source-verification.md) for
what is still open.

## Confidence

- **High** — the requirement's text was read directly in an official
  source, the ISO/IEC 42001 item's scope was confirmed from a public description,
  and no open item bears on that requirement. No mapping in this section
  is High: EU-U-01 bears on every row, so all 70 mappings are Medium.
- **Medium** — everything else. Medium explicitly covers four cases: a
  text read through a mirror, a text read through a secondary document
  (such as a law-firm document), an official source whose direct read is
  not confirmed, and an official read where an open item bears on the
  requirement. All 70 rows fall in the last case — an official read where
  an open item (EU-U-01) bears on the requirement — so there are 70
  Medium rows and 0 High rows. Medium does not mean the mapping is wrong; it
  means the underlying text was not read directly in the official source,
  or an open item still bears on it, so the mapping should be checked
  against the official text before it is relied on.

## How a requirement was built

Each requirement states the duty in plain language, cites the exact
article (and annex where the requirement turns on one), and records its
effective or operative date. Each mapping states the mapped item, the match
(Partial or None), the gap the item leaves, and evidence examples —
the records an auditor would look for. The ISO/IEC 42001 item scope
was confirmed from public descriptions, not from the paid
standard. No text from the standard is reproduced here — only clause
numbers, item titles, and original summaries.

## EU scope

The section covers the operative duties of the Act for providers and
deployers: AI literacy (Art. 4); prohibited practices (Art. 5);
high-risk classification (Art. 6 with Annexes I and III); the Section 2
requirements for high-risk systems (Arts. 9–15); provider obligations
and the quality management system (Arts. 16–17); corrective actions and
cooperation (Arts. 20–21); deployer obligations (Art. 26, with Art. 86
folded in); the fundamental rights impact assessment (Art. 27);
conformity assessment, the EU declaration of conformity, the CE marking
and registration (Arts. 43, 47, 48, 49); transparency obligations
(Art. 50); general-purpose AI models, including systemic-risk models
(Arts. 51–55); and post-market monitoring and serious-incident reporting
(Arts. 72–73). It does not cover the Act's governance chapters, the notifying-authority / notified-body machinery (Arts. 28–39), the EU database as a subject (Art. 71; registration under Art. 49 is covered), the AI regulatory sandboxes (Arts. 57–60) or the other Chapter VI innovation measures (Arts. 56, 61–63), the market-surveillance and enforcement machinery (Arts. 74–85, 87–94), codes of conduct (Art. 95), delegation and committee procedure (Arts. 96–98), the amendments to other Union acts (Arts. 102–110), or the review clause (Art. 112), except where a duty in those chapters is the consequence of a requirement mapped here (notably the
penalty tiers in Art. 99, covered in [triage.md](triage.md)). The Art. 111 transitional provisions are recorded in requirement Notes where they set a compliance deadline; they have no standalone row.

Informational only (not requirements, not mapped): the Art. 99 penalty tiers and the Art. 101 GPAI fines in [triage.md](triage.md); the Art. 40–42 presumption-of-conformity discussion in [triage.md](triage.md); and the Art. 111 transitional dates recorded in requirement Notes. Informational material states the law as read; it carries no mapping and no confidence rating.

Deferred verification (not deferred coverage): the six Commission deliverables in EU-U-05 (Art. 6(5) guidelines, Art. 11(1) form, Art. 27(5) FRIA template, Art. 53(1)(d) training-data summary template, Art. 72(3) PMM guidance/template, Art. 73(7) serious-incident guidance) were searched on 1 December 2026 and not verified as published. Their publication status is re-checked on 18 February 2027; a deliverable found published is then read and the affected rows updated. Deferred verification does not change any mapping's scope.

This section does not claim article-by-article coverage of the Act; it covers the operative provider/deployer duties listed above.

Three deliberate scope decisions are recorded here so they can be
revisited. They are scope decisions, not open items:

- **Art. 86 is folded into the Art. 26 row** (EU-U-03): the right to
  explanation is a deployer duty, same actor and same application date as
  Art. 26, so it is mapped there rather than standing alone.
- **Art. 99 has no standalone row** (EU-U-04): it sets Member State
  penalty rules and is an enforcement consequence, not a substantive
  operator duty. The fine tiers are given in triage.
- **Arts. 22–25 have no standalone rows** (EU-U-06): the authorised
  representative, importer and distributor duties bind those operators
  rather than the provider/deployer audience, and Art. 25 reclassifies
  them as providers where its conditions are met. Their exclusion is
  noted in the Art. 17 row.

## What "last verified" means

"Last verified: 1 December 2026" is the date the sources in
[sources.md](sources.md) were checked. The data files carry a
`Snapshot_Date` of 2026-12-01 on every row. `Date_Accessed` in the
mappings file is the date a source was actually read, where one is
established; it is blank where no real access date is established — a blank
is not a missing value to be filled in from the snapshot date.

## Maintenance

This section is re-checked next on 18 February 2027, and sooner
if any of these happen:

- **A dated re-check comes due:** the Art. 111(4) compliance deadline for the Art. 50(2) marking duty falls on
  2 December 2026 (EU-U-05 covers the pending Commission deliverables).
- **The Art. 5(ba)/(bb) prohibitions apply from** 2 December 2026.
- **A harmonised standard is published** for any Section 2 requirement
  beyond EN 18286, or a common specification is adopted under Art. 41.
- **The Commission publishes guidance or templates** (EU-U-05): the
  Art. 6(5) classification guidelines, the Art. 11 simplified technical
  documentation form, the Art. 27(5) FRIA template, the Art. 53(1)(d)
  training-data summary template, or the Art. 72(3) post-market
  monitoring guidance and template.
- **Any amendment** to the Act, including a delegated act amending
  Annex III under Art. 7, or a new harmonised standard or common
  specification.
- **A court decision** affecting the Act, including any CJEU ruling on
  its scope or application.

## Limits

- This section is not attorney-reviewed and is not legal advice.
- It does not assess whether any organisation is compliant.
- It does not cover the Act's governance, sandbox or enforcement
  chapters except as noted above.
- The ISO/IEC 42001 control descriptions are original summaries, not
  quotations from the standard.
