# Data dictionary

> **NOT YET ATTORNEY-REVIEWED.** This is a public crosswalk, not legal advice.
> **Last verified:** 4 December 2026. **Next check:** 18 February 2027.

## The files

- `co_requirements.csv` — 6 requirements from Colorado SB 26-189.
- `co_mappings.csv` — 47 mappings of those requirements to ISO/IEC 42001
  mapped items: 34 Partial, 13 None, 0 Full. Confidence: 22 High, 25 Medium.
- 5 open items (CO-U-01–CO-U-05) are listed in
  [triage.md](../docs/triage.md#open-items) and
  [source-verification.md](../docs/source-verification.md).

## `co_requirements.csv`

| Column | What it means |
|---|---|
| Req_ID | Stable ID for the requirement, e.g. `CO-SB26189-1704`. IDs never change. |
| Framework | Always `Colorado` in this section. |
| Citation | The exact section the requirement comes from, e.g. `SB 26-189, CRS §6-1-1704`. |
| Plain_Summary | The duty in plain language, written from the section text. |
| Theme | A short label for the duty (e.g. "Developer documentation to deployers", "Consumer rights — data correction and meaningful human review"). |
| Effective_Date | The date the duty takes effect, YYYY-MM-DD. All six duties take effect 1 January 2027; the Notes field gives the earlier effective dates of the rulemaking directions (§§6-1-1704(4), 6-1-1705(3)), which took effect upon passage, 14 May 2026. |
| Applies_To | Who the duty binds. |
| Status | `Not yet in effect` (6) — the act is signed but its duties take effect 1 January 2027. |
| Notes | Context: related rows, the repeal of SB 24-205, verification notes, and open-item IDs where a source is a mirror, secondary, or unconfirmed. |
| Snapshot_Date | 2026-12-01 on every row — the date the data was snapshotted. See below. |

This file has no Reviewer column. Review of a requirement is recorded in
the open-items list, not on the row.

## `co_mappings.csv`

| Column | What it means |
|---|---|
| Control_ID | The ISO/IEC 42001 mapped item: a Clause 4–10 requirement (e.g. `7.5.1`) or an Annex A control (e.g. `A.6.2.3`). The column name is retained for stability; only `A.`-prefixed values are Annex A controls. In `Gap` and `Rationale` text the word 'control' is used loosely for the mapped item; only `A.`-prefixed `Control_ID` values are Annex A controls. |
| Req_ID | The requirement this mapping is about (matches `co_requirements.csv`). |
| Match_Strength | `Partial` — the mapped item helps with part of the requirement; the Gap field says what is left. `None` — the mapped item does not help at all. There are no Full matches in this section. |
| Gap | What the mapped item leaves uncovered. This is the most important column: it is why a Partial is not a pass. |
| Evidence_Examples | Records an auditor would look for. |
| Rationale | Why the mapped item maps to the requirement the way it does. |
| Source_URL | The source the mapping's requirement text rests on. |
| Source_Type | How that source was read. See below. |
| Date_Accessed | The date the source was actually read, where one is established (YYYY-MM-DD). Blank where no real access date is established — a blank is not a missing value to be filled in from the snapshot date. |
| Snapshot_Date | 2026-12-01 on every row — the date the data was snapshotted. See below. |
| Confidence | `High` or `Medium`. See below. |
| Reviewer | Blank by design. Filled only by an expert reviewer. |
| Last_Reviewed | Blank by design. Filled only by an expert reviewer. |

## Source_Type

| Value | What it means | Rows |
|---|---|---|
| Official text read | The text was read directly in an official source. | 47 |
| Official URL cited; direct read not confirmed | The URL is the official location of the text, but no direct read of the official page is established. The text behind the row was checked another way (a mirror or a cross-check). Each such source group has an open item. | 0 |
| Mirror | The text was read through a mirror of the official text (e.g. Justia). | 0 |
| Secondary (law firm) | The text was read through a law-firm document. | 0 |

Values with 0 rows are defined for future passes; a 0 does not mean the route was never considered.

The $20,000-per-violation penalty figure in the Notes of CO-SB26189-1706
rests on a Justia mirror of CRS §6-1-112 (open item CO-U-03); it is a
note on the requirement, not a mapping source, so no mapping row carries
a Mirror Source_Type. The figure is corroborated by the Legislative Council Staff Final Fiscal Note (8 September 2026, LLS 26-0974), p. 5, which states the same $20,000-per-violation figure; the direct codified read (CO-U-03) is still outstanding.

## Confidence

- **High** — the requirement's text was read directly in an official
  source, the ISO/IEC 42001 item's scope was confirmed from a public description,
  and no open item bears on that requirement. 22 rows: the 16 mappings of
  CO-SB26189-1702 (developer documentation) and the 6 mappings of
  CO-SB26189-1703 (deployer record keeping), both resting on the SB 26-189
  signed act read directly on leg.colorado.gov 1 December 2026.
- **Medium** — everything else. Medium explicitly covers four cases: a
  text read through a mirror, a text read through a secondary document,
  an official source whose direct read is not confirmed, and an official
  read where an open item bears on the requirement. The last case covers
  all 25 Medium rows here: the 4 mappings of CO-SB26189-1701, where the
  pending Attorney General rules may add presumptions, illustrative
  examples and objective indicators for "materially influence"
  (§6-1-1706(5)(b)) and so bear on the scope test (CO-U-01); the 8
  mappings of CO-SB26189-1704 and the 10 mappings of CO-SB26189-1705,
  where the adopted-but-not-final rules (4 CCR 904-6) would clarify the
  post-adverse-outcome disclosure content and the consumer-rights
  implementation (CO-U-01); and the 3 mappings of CO-SB26189-1706, where
  enforcement is stayed in X. AI LLC v. Weiser (CO-U-02). Medium does
  not mean the mapping is wrong; it means an open item still bears on it,
  so the mapping should be checked against the official text before it is
  relied on. 25 rows.

This definition is the same in the README, the methodology, and this file.

## Snapshot_Date and Date_Accessed

- **Snapshot_Date (2026-12-01)** is the date this data was frozen. It is
  the same on every row of both files.
- **Date_Accessed** is the date a source was actually read, where one is
  established. It is filled on 47 mapping rows and blank
  on 0. A blank Date_Accessed means the real access date is unknown — it
  must not be filled in from the snapshot date.
