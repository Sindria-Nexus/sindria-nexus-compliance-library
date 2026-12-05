# Data dictionary

> **NOT YET ATTORNEY-REVIEWED.** This is a public crosswalk, not legal advice.
> **Last verified:** 1 December 2026. **Next check:** 18 February 2027.

## The files

- `nist_requirements.csv` — 37 requirements from the NIST AI Risk
  Management Framework 1.0 (NIST AI 100-1, January 2023), derived from the
  72 subcategories of the AI RMF Core (GOVERN 19, MAP 18, MEASURE 22,
  MANAGE 13).
- `nist_mappings.csv` — 127 mappings of those requirements to ISO/IEC 42001
  mapped items: 121 Partial, 6 None, 0 Full. Confidence: 127 High, 0 Medium.
- 1 open item (N-02) is listed in
  [triage.md](../docs/triage.md#open-items) and
  [source-verification.md](../docs/source-verification.md).

## `nist_requirements.csv`

| Column | What it means |
|---|---|
| Req_ID | Stable ID for the requirement, e.g. `NIST-GOVERN-1-1` or `NIST-MAP-3-3-5`. The numbers name the AI RMF function, category, and subcategory range the requirement covers, e.g. `NIST-GOVERN-2-1-3` covers GOVERN 2.1–2.3. IDs never change. |
| Framework | Always `NIST AI RMF` in this section. |
| Citation | The exact AI RMF location the requirement comes from, e.g. `NIST AI RMF 1.0 (NIST AI 100-1), GOVERN 1.1` or a subcategory range such as `MAP 3.3–3.5`. |
| Plain_Summary | The outcome in plain language, written from the subcategory text. Where a requirement covers more than one subcategory, the summary follows the framework's own wording for each subcategory in the range. |
| Theme | A short label for the outcome (e.g. "AI system inventory", "Safety evaluation"). |
| Effective_Date | 2023-01-26 on every row — the publication date of AI RMF 1.0 (released 26 January 2023). The AI RMF is voluntary guidance, not a binding duty: no duty takes effect on any date. The date is recorded so the row is traceable to the version read, and the Notes field says so on every row. |
| Applies_To | Who the framework is written for: all AI actors — any organization that designs, develops, deploys, uses, or evaluates an AI system. The AI RMF is voluntary; "applies to" means "written for", not "legally bound". |
| Status | `Current — voluntary guidance` (37) — AI RMF 1.0 is the current version; the framework is voluntary, so no duty takes effect on any date. NIST states it is being revised as part of the White House AI Action Plan; we found no revised version as of 1 December 2026 (N-02). |
| Notes | Context: the table and pages the text was read from, the grouping rule where subcategories were combined, the voluntary status of the framework, and open-item IDs. |
| Snapshot_Date | 2026-12-01 on every row — the date the data was snapshotted. See below. |

This file has no Reviewer column. Review of a requirement is recorded in
the open-items list, not on the row.

## `nist_mappings.csv`

| Column | What it means |
|---|---|
| Control_ID | The ISO/IEC 42001 mapped item: a Clause 4–10 requirement (e.g. `7.5.1`) or an Annex A control (e.g. `A.6.2.3`). The column name is retained for stability; only `A.`-prefixed values are Annex A controls. In `Gap` and `Rationale` text the word 'control' is used loosely for the mapped item; only `A.`-prefixed `Control_ID` values are Annex A controls. |
| Req_ID | The requirement this mapping is about (matches `nist_requirements.csv`). |
| Match_Strength | `Partial` — the mapped item helps with part of the requirement; the Gap field says what is left. `None` — the mapped item does not help at all. There are no Full matches in this section. |
| Gap | What the mapped item leaves uncovered. This is the most important column: it is why a Partial is not a pass. |
| Evidence_Examples | Records an auditor would look for. |
| Rationale | Why the mapped item maps to the requirement the way it does. |
| Source_URL | The source the mapping's requirement text rests on: the official NIST PDF, `https://nvlpubs.nist.gov/nistpubs/ai/NIST.AI.100-1.pdf`. |
| Source_Type | How that source was read. See below. |
| Date_Accessed | The date the source was actually read, where one is established (YYYY-MM-DD). 2026-12-01 on every row: the official PDF was downloaded and read that day. |
| Snapshot_Date | 2026-12-01 on every row — the date the data was snapshotted. See below. |
| Confidence | `High` or `Medium`. See below. |
| Reviewer | Blank by design. Filled only by an expert reviewer. |
| Last_Reviewed | Blank by design. Filled only by an expert reviewer. |

## Source_Type

| Value | What it means | Rows |
|---|---|---|
| Official text read | The text was read directly in an official source. | 127 |
| Official URL cited; direct read not confirmed | The URL is the official location of the text, but no direct read of the official page is established. | 0 |
| Mirror | The text was read through a mirror of the official text. | 0 |
| Secondary (law firm) | The text was read through a law-firm document. | 0 |

Values with 0 rows are defined for future passes; a 0 does not mean the route was never considered.

Every mapping row rests on the official NIST PDF, downloaded from
nvlpubs.nist.gov via the DOI (10.6028/NIST.AI.100-1) and read directly on
1 December 2026. No row rests on a mirror or a secondary source.

## Confidence

- **High** — the requirement's text was read directly in an official
  source, the ISO/IEC 42001 item's scope was confirmed from a public description,
  and no open item bears on that requirement. 127 rows.
- **Medium** — everything else. Medium explicitly covers four cases: a
  text read through a mirror, a text read through a secondary document,
  an official source whose direct read is not confirmed, and an official
  read where an open item bears on the requirement. None of the 127 rows
  falls in any of those cases: the underlying subcategory text was read
  directly in the official PDF, the ISO/IEC 42001 item scopes were confirmed
  from public descriptions, and no open item genuinely bears on any row —
  N-02 is a watch item only (no revised version exists yet).
  High reflects source reading and scope confirmation, not expert review.

This definition is the same in the README, the methodology, and this file.

## Snapshot_Date and Date_Accessed

- **Snapshot_Date (2026-12-01)** is the date this data was frozen. It is
  the same on every row of both files.
- **Date_Accessed** is the date a source was actually read, where one is
  established. It is filled on 127 mapping rows and blank
  on 0. A blank Date_Accessed means the real access date is unknown — it
  must not be filled in from the snapshot date.
