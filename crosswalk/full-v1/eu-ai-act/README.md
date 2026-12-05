# EU AI Act × ISO/IEC 42001 Controls

> **NOT YET ATTORNEY-REVIEWED.** This is a public crosswalk, not legal advice.
> It maps the EU AI Act's requirements against the 69 ISO/IEC 42001 mapped items (31 management-system clause/subclause requirements plus 38 Annex A reference controls) so you
> can see where they help and where they don't. It is not a compliance
> opinion, and it is not a substitute for advice from a licensed attorney.

**Version:** Draft v1.0
**Last verified:** 1 December 2026
**Next check:** 18 February 2027
**License:** CC BY 4.0 (see [../LICENSE](../LICENSE))

## Status

**Draft v1.0 — 18 requirements, 70 mappings** (65 Partial / 5 None / 0 Full).
Confidence: 0 High / 70 Medium. All rows rest on the consolidated EUR-Lex text read
directly (Regulation (EU) 2024/1689 as amended by Regulation (EU)
2026/1744; CELEX 02024R1689-20260727) — a
documentation tool, not the authentic Official Journal text (EU-U-01). No
article-by-article spot-check against the Official Journal has been
documented (EU-U-01), so all 70 mappings are Medium. Three open items
(EU-U-01, EU-U-02, EU-U-05) are listed in
[docs/triage.md](docs/triage.md#open-items) and
[docs/source-verification.md](docs/source-verification.md).

**Dates are a snapshot.** Sources were verified on 1 December 2026 (see `Snapshot_Date` in the data files). The Act changes; the next check is 18 February 2027.

## The framework

The EU AI Act (Regulation (EU) 2024/1689), as amended by the Digital Omnibus
Regulation (EU) 2026/1744:

- **Annex III high-risk** obligations apply from **2 December 2027**; **Annex I**
  from **2 August 2028**.
- **EN 18286** is the only harmonised standard published for the Act
  (Commission Implementing Decision (EU) 2026/2274, 12 October 2026,
  checked 1 December 2026). The standard text itself was not read
  (EU-U-02, paid CEN standard).
- **Article 50** (transparency: AI-generated content must be marked as
  machine-readable) applies since 2 August 2026; providers of generative systems placed
  on the market before 2 August 2026 must comply with the Art. 50(2)
  marking duty by **2 December 2026** (Art. 111(4)). Article 5 prohibitions
  (including non-consensual intimate deepfakes and AI-generated CSAM) apply
  from the same day. Fines up to **€15M or 3% of global turnover**.
- **ISO 42001 certification alone buys no EU AI Act presumption of
  conformity.** The Act's presumption runs through harmonised standards, and
  ISO 42001 is not one.

## What this section contains

- `data/eu_requirements.csv` — 18 requirements, same columns as the
  California preview (`Req_ID, Framework, Citation, Plain_Summary, Theme,
  Effective_Date, Applies_To, Status, Notes, Snapshot_Date`).
- `data/eu_mappings.csv` — mappings of those requirements to ISO/IEC 42001
  mapped items, same columns as the California preview (`Control_ID, Req_ID,
  Match_Strength, Gap, Evidence_Examples, Rationale, Source_URL, Source_Type,
  Date_Accessed, Snapshot_Date, Confidence, Reviewer, Last_Reviewed`).
- `data/data-dictionary.md` — what each column means.
- `docs/methodology.md`, `docs/sources.md`, `docs/triage.md`,
  `docs/source-verification.md` — how the mapping was built, where each
  requirement's text was read, who each duty binds, and which sources are
  still open items.

## Disclaimer

This is a mapping aid, not legal advice or a compliance guarantee. ISO 42001
evidence does not equal legal compliance. Applicability of each
control is set in your Statement of Applicability and tested by your auditor.
