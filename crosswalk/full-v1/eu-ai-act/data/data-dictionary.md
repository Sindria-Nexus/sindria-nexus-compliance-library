# Data dictionary

> **NOT YET ATTORNEY-REVIEWED.** This is a public crosswalk, not legal advice.
> **Last verified:** 1 December 2026. **Next check:** 18 February 2027.

## The files

- `eu_requirements.csv` — 18 requirements from the EU AI Act
  (Regulation (EU) 2024/1689 as amended by Regulation (EU) 2026/1744).
- `eu_mappings.csv` — 70 mappings of those requirements to ISO/IEC 42001
  mapped items: 65 Partial, 5 None, 0 Full. Confidence: 0 High, 70 Medium.
- 3 open items (EU-U-01, EU-U-02, EU-U-05) are listed in
  [triage.md](../docs/triage.md#open-items) and
  [source-verification.md](../docs/source-verification.md).

## `eu_requirements.csv`

| Column | What it means |
|---|---|
| Req_ID | Stable ID for the requirement, e.g. `EU-AIA-ART9`. IDs never change. |
| Framework | Always `EU AI Act` in this section. |
| Citation | The exact article(s) the requirement comes from, e.g. `Regulation (EU) 2024/1689, Art. 9`. Annexes are named where the requirement turns on one. |
| Plain_Summary | The duty in plain language, written from the article text. |
| Theme | A short label for the duty (e.g. "Risk management system", "Human oversight"). |
| Effective_Date | The date the duty applies from (its application date under Art. 113), YYYY-MM-DD. For phased duties this is the earliest application date for the row (2 Dec 2027 for Annex III high-risk systems); the Notes field gives the other dates (2 Aug 2028 for Annex I systems). This is not the Regulation's entry-into-force date (1 August 2024) and, for the Art. 50(2) grace period, not the Art. 111(4) compliance deadline (2 December 2026). |
| Applies_To | Who the duty binds. |
| Status | `In effect` (3), or `Phased` (15 — the duty has later phase-in dates, given in Notes). |
| Notes | Context: related rows, amendments, verification notes, and open-item IDs where a source is a mirror, secondary, or unconfirmed. |
| Snapshot_Date | 2026-12-01 on every row — the date the data was snapshotted. See below. |

This file has no Reviewer column. Review of a requirement is recorded in
the open-items list, not on the row.

## `eu_mappings.csv`

| Column | What it means |
|---|---|
| Control_ID | The ISO/IEC 42001 mapped item: a Clause 4–10 requirement (e.g. `7.5.1`) or an Annex A control (e.g. `A.6.2.3`). The column name is retained for stability; only `A.`-prefixed values are Annex A controls. In `Gap` and `Rationale` text the word 'control' is used loosely for the mapped item; only `A.`-prefixed `Control_ID` values are Annex A controls. |
| Req_ID | The requirement this mapping is about (matches `eu_requirements.csv`). |
| Match_Strength | `Partial` — the mapped item helps with part of the requirement; the Gap field says what is left. `None` — the mapped item does not help at all. There are no Full matches in this section. |
| Gap | What the mapped item leaves uncovered. This is the most important column: it is why a Partial is not a pass. |
| Evidence_Examples | Records an auditor would look for. |
| Rationale | Why the mapped item maps to the requirement the way it does. |
| Source_URL | The source the mapping's requirement text rests on. |
| Source_Type | How that source was read. See below. |
| Date_Accessed | The date the source was actually read, where one is established (YYYY-MM-DD). Blank where no real access date is established — a blank is not a missing value to be filled in from the snapshot date. |
| Snapshot_Date | 2026-12-01 on most rows; 2026-12-04 on the 23 rows added or re-verified in Pass 6 (see below). |
| Confidence | `High` or `Medium`. See below. |
| Reviewer | Blank by design. Filled only by an expert reviewer. |
| Last_Reviewed | Blank by design. Filled only by an expert reviewer. |

## Source_Type

| Value | What it means | Rows |
|---|---|---|
| Official text read | The text was read directly in an official source (for this section: the consolidated EUR-Lex text; see EU-U-01). | 70 |
| Official URL cited; direct read not confirmed | The URL is the official location of the text, but no direct read of the official page is established. The text behind the row was checked another way (a mirror or a cross-check). Each such source group has an open item. | 0 |
| Mirror | The text was read through a mirror of the official text. | 0 |
| Secondary (law firm) | The text was read through a law-firm document. | 0 |

Values with 0 rows are defined for future passes; a 0 does not mean the route was never considered.

## Confidence

- **High** — the requirement's text was read directly in an official
  source, the ISO/IEC 42001 item's scope was confirmed from a public description,
  and no open item bears on that requirement. No row in this section is
  High: EU-U-01 bears on every row (see below), so all 70 mappings are
  Medium.
- **Medium** — everything else. Medium explicitly covers four cases: a
  text read through a mirror, a text read through a secondary document,
  an official source whose direct read is not confirmed, and an official
  read where an open item bears on the requirement. All 70 rows in this
  section fall in the last case. The articles behind every requirement,
  and the annexes they turn on (Annexes II, III, IV, V, VI, VII, VIII,
  IX, XI, XII and XIII), were read directly in the consolidated text of
  Regulation (EU) 2024/1689 as amended by Regulation (EU) 2026/1744
  (CELEX 02024R1689-20260727) on EUR-Lex on 1 December 2026 — but the
  consolidated text is a documentation tool rather than the authentic
  Official Journal text, and no article-by-article spot-check against
  the Official Journal PDFs has been documented (EU-U-01). EU-U-01
  therefore bears on every row, and all 70 mappings are Medium. The key
  amended provisions were corroborated against the Digital Omnibus
  Official Journal text; that corroboration is a fact, not a spot-check,
  and it does not close EU-U-01. EU-U-02 (the EN 18286 standard text
  itself was not read) and EU-U-05 (Commission guidance and templates
  were not verified as published) also bear on the rows they touch.
  EU-U-03, EU-U-04 and EU-U-06 are scope decisions, not open items:
  Art. 86 is folded into the Art. 26 row; Art. 99 has no standalone
  row; and Arts. 22–25 have no standalone rows. Medium does not mean
  the mapping is wrong; it means the underlying text was not read
  directly in the official source, or an open item still bears on it, so
  the mapping should be checked against the official text before it is
  relied on.

This definition is the same in the README, the methodology, and this file.

## Snapshot_Date and Date_Accessed

- **Snapshot_Date (2026-12-01, except 23 rows at 2026-12-04)** is the date this data was frozen. It is
  the same on every row of both files except the 23 EU mapping rows added or re-verified in Pass 6: the 20 EU-AIA-ART17 rows added per the Pass 6 mapping review, and EU-AIA-ART5 × 6.1.4, EU-AIA-ART5 × A.5.4 and EU-AIA-ART17 × A.7.5 re-verified 4 December 2026 — all three carry Snapshot_Date 2026-12-04.
- **Date_Accessed** is the date a source was actually read, where one is
  established. It is filled on 90 mapping rows and blank
  on 0. A blank Date_Accessed means the real access date is unknown — it
  must not be filled in from the snapshot date.
