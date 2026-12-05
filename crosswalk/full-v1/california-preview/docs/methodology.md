# Methodology

> **NOT YET ATTORNEY-REVIEWED.** This is a public preview, not legal advice.
> **Last verified:** 2 December 2026. **Next check:** 18 February 2027.

## What this preview does

It maps seven California AI laws against the 69 ISO/IEC 42001 mapped items (31 management-system clause/subclause requirements plus 38 Annex A reference controls): 40
requirements, 123 mappings (88 Partial, 35 None, 0 Full). A Partial means
the mapped item helps with part of the requirement and leaves a gap, stated in
the mapping's Gap field. A None means the mapped item does not help at all. No
single ISO/IEC 42001 mapped item fully satisfies a California requirement on its own — the laws and
the standard do different jobs, and the preview says so rather than
forcing a fit.

## Sources — official first

Official sources come first: the California Legislative Information
system (leginfo) for chaptered bill text and codified sections, the
California Privacy Protection Agency for the CCPA regulations, the Civil
Rights Department for the FEHA regulations, the Office of Administrative
Law for the register entry, the Governor's office and the Government
Operations Agency for executive orders and reports, and the Attorney
General's office for SB 53.

One claim still rests on a secondary document as its sole source,
because the official page could not be read directly:

- **AB 1405 §11549.83.5 advertising claim** — Orrick law-firm PDF (not yet read from the official source).

The claim is flagged in the Notes on its row. It is not presented as if the official text had been read.
Every other row's source route is recorded the same way: `Source_Type` is
"Official text read", "Official URL cited; direct read not confirmed",
"Mirror", or "Secondary (law firm)". See [sources.md](sources.md) for the
full source table and [source-verification.md](source-verification.md) for
what is still open.

## Confidence

- **High** — the requirement's text was read directly in an official
  source, the ISO/IEC 42001 item's scope was confirmed from a public description,
  and no open item bears on that requirement. 89 of the 123 mappings are
  High: 28 rows resting on the official CPPA approved text, 5 rows
  resting on the official CRD Final Text, 46 rows resting on the SB 53
  chaptered text read directly on leginfo 24 November 2026, and 10 rows
  resting on the SB 942 codified sections and chaptered texts read
  directly on leginfo 24 November 2026. The 28 CPPA rows were held at
  Medium pending a spot-check; they were compared by Johnathan Payne on
  2 December 2026 and they upgraded to High.
- **Medium** — everything else. Medium explicitly covers four cases: a
  text read through a mirror, a text read through a secondary document
  (such as a law-firm PDF), an official source whose direct read is not
  confirmed, and an official read where an open item bears on the
  requirement. The last case covers four rows: the two mappings of
  CA-ADMT-7157 and the two of CA-CCPA-CYBER-7124, where the submission
  portals (U-06) are part of the requirement and could not be found.
  Medium does not mean the mapping is wrong; it means the underlying text
  was not read directly in the official source, or an open item still
  bears on it, so the mapping should be checked against the official text
  before it is relied on. 34 of the 123 mappings are Medium.

## How a requirement was built

Each requirement states the duty in plain language, cites the exact
section, and records its effective or operative date. Each mapping states
the mapped item, the match (Partial or None), the gap the item leaves, and
evidence examples — the records an auditor would look for. The ISO/IEC
42001 item scope was confirmed from public descriptions, not from the paid standard. No text from the standard is
reproduced here — only clause numbers, item titles, and original
summaries.

## California scope

The preview covers seven laws: AB 2013, SB 942, the CCPA ADMT /
risk-assessment / cybersecurity-audit regulations, the FEHA employment ADS
regulations (2 CCR §§11008–11017.1, plus conforming amendment §11038 —
§11038 repeats the §11009(f) formula and creates no separate duty row),
SB 947, SB 53, and SB 813 / AB 1405. It does not cover any other
California AI-related law. Six requirements have no ISO mapping yet
(CA-FEHA-11016, CA-FEHA-11016-1, CA-FEHA-11016-2, CA-FEHA-11017-1,
CA-FEHA-11072, CA-SB947-1520) — they are requirements without a mapping row.

How a section becomes a requirement row: a section that states one duty is one row; a section stating several distinct duties is split — SB 53 §22757.12 is three rows (12, 12D, 12EF) and FEHA §11016 is three rows. Sections considered and set aside without a row: Civ. Code §3110 (scope context only; no requirement row — see the changelog, U-04) and Lab. Code §1107.2 (a single interpretive sentence with no standalone affirmative developer duty — see triage, U-01). The five FEHA rows with no ISO mapping state employment duties on the employer — anti-discrimination and accommodation duties in hiring, and the individualized-assessment rule (see the row Notes) — and the package treats them as outside the management-system scope of ISO/IEC 42001, so they carry no mapping row rather than a forced one. (CA-SB947-1520 is a definitions provision with no mapping.)

## What "last verified" means

"Last verified: 2 December 2026" is the date of the last verification
event — the CPPA spot-check recorded in [the changelog](../CHANGELOG.md). The full source
read was 24 November 2026: the latest source was opened that day. The
data files carry a `Snapshot_Date` of 2026-11-24 on every row.
`Date_Accessed` in the mappings file is the date a source was actually
read; it is filled on all 123 rows.

## Maintenance

This preview is re-checked next on 18 February 2027, and sooner
if any of these happen:

- **A dated re-check comes due:** U-05 (Ninth Circuit decision in
  No. 26-1591) and U-10 (Labor Commissioner guidance on SB 947).
- **The SB 813 / AB 1405 chapters take effect** (1 January 2027) — the
  codified display (U-11) is best checked on or after that date.
- **The §7157 / §7124 portals go live** (U-06) — the first submission
  deadline is 1 April 2028.
- **Any California amendment** to one of the seven laws, or a new
  regulation or guidance under one of them.
- **A court decision** affecting one of the seven laws — including any
  decision in X.AI v. Bonta (AB 2013) or any federal preemption ruling.

## Limits

- This preview is not attorney-reviewed and is not legal advice.
- It does not assess whether any organisation is compliant.
- It does not cover federal law except for the preemption position in
  [triage.md](triage.md#federal-preemption), which is a watch item, not a
  legal conclusion.
- The ISO/IEC 42001 control descriptions are original summaries, not
  quotations from the standard.
