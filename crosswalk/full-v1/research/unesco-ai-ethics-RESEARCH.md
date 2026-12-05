# UNESCO Recommendation on the Ethics of Artificial Intelligence — mapping proposal research note (Pass 7)

> **NOT YET ATTORNEY-REVIEWED. PROPOSAL ONLY — not wired into the
> verified datasets.** See "Decision: proposal, not wired in" below.

## Authoritative source

**Recommendation on the Ethics of Artificial Intelligence**, adopted
by the UNESCO General Conference at its 41st session on **23
November 2021**.

Source URL (read directly, 4 December 2026):
`https://www.unesco.org/en/legal-affairs/recommendation-ethics-artificial-intelligence`

The Recommendation is **not legally binding**: it is a soft-law
instrument of Member States, addressed to Member States (and, through
them, to all actors involved in AI systems — "AI actors" as defined
in the text). Member States are called on to implement it through
law and regulation, policies, or other mechanisms. The text read was
the Recommendation itself as published on UNESCO's site (Preamble,
Scope, Values, Principles, and the Policy Areas read below).

Verification date: **2026-12-04**. Source type on every proposal row:
"Official text read".

## What is covered

`unesco-ai-ethics-mapping-proposal.csv`: **52 rows, 13 requirements,
52 Partial / 0 None**, all Medium confidence.

Covered: the Values (Chapter III, paras 13–24) and Principles
(paras 25–47) in §III, and Policy Areas 1–3 in §IV, split into
evaluable requirements where a paragraph has distinct limbs:

| Req_ID | Source | Rows |
|---|---|---|
| UN-P25 | Proportionality and do no harm | 5 |
| UN-P27 | Safety and security | 4 |
| UN-P28 | Right to privacy and data protection | 4 |
| UN-P31 | Responsibility and accountability | 5 |
| UN-P32 | Transparency and explainability | 5 |
| UN-P35 | Human oversight and determination | 3 |
| UN-P37 | Sustainability | 4 |
| UN-P42 | Fairness and non-discrimination | 5 |
| UN-P44 | Awareness and literacy | 3 |
| UN-P46 | Diversity and inclusiveness | 4 |
| UN-PA1 | Ethical impact assessment (Policy Area 1) | 4 |
| UN-PA2 | Ethical governance and stewardship (Policy Area 2) | 3 |
| UN-PA3 | Data policy (Policy Area 3) | 3 |

Every row carries the requirement text (abridged from the
Recommendation, faithful to its wording), the source article, the ISO
item, strength, Gap, Evidence_Examples, rationale, source URL and
verification date. ISO item meanings are used ONLY as established in
this package's existing mappings; the ISO/IEC 42001 standard text was
never read (see Limitations).

The text is the most demanding of the three frameworks on one point:
the Values (e.g. paras 13–24) contain duties that the Principles
sometimes restate — para 25 ("values should be respected… by all
AI actors") is the operative bridge. Where a Principle maps only to
the same ISO items as its underlying Value, the row's Gap says so
rather than claiming a separate fit. The Phase 1 contradiction
detector was run over all 139 proposal rows across the three
frameworks: **0 findings**.

## What is NOT covered and why

* **The remaining policy areas after Policy Area 3 were not
  read/mapped.** Policy Area 4 was read only through its title
  ("Development and international cooperation"); the policy areas
  after it were not read from authoritative text in this pass and are
  not named or counted here. The proposal covers only the text that
  was actually read: Preamble, §I Scope, §III Values and Principles,
  and §IV Policy Areas 1–3. This is deliberate partial coverage of
  the instrument, and the gap is stated plainly rather than filled
  from secondary summaries.
* **No Full strengths.** The Recommendation states values, principles
  and policy expectations, not auditable duties; no single ISO item
  fully satisfies any of them on its own. Every Partial carries its
  Gap.
* **No None rows.** Every evaluated paragraph had at least a partial
  organisational counterpart. That is a property of the paragraphs
  selected (values, principles, and the first three policy areas),
  not a claim that the Recommendation is fully covered — see the
  exclusions above.

## Limitations

* **Confidence is Medium on every row.** Two reasons: (1) the ISO/IEC
  42001 standard text was never read — ISO-side meanings rest on this
  package's prior use of each item in the verified mappings, not on a
  fresh read; (2) the Recommendation is soft law addressed to Member
  States, so "Partial" here means "the ISO item helps an organisation
  act in line with the value/principle", a weaker claim than "the ISO
  item partly satisfies a legal requirement".
* **Partial coverage of the instrument.** The Recommendation has more
  policy areas than the three mapped. The proposal does not cover
  them, does not count them, and does not claim to. Anyone extending
  the proposal must read the remaining text from UNESCO's site first.
* **No claim of legal equivalence from semantic similarity.** Rows
  rest on the overlap between the paragraph's text (read directly)
  and the package-established meaning of the ISO item. A human
  reviewer who has read ISO/IEC 42001 must confirm each row before
  it is used for anything beyond a proposal.
* **Builder:** `research/build_proposals.py` (deterministic;
  re-running it regenerates the CSV byte-identically from the row
  data in the script).

## Decision: proposal, not wired in

This framework is **kept as a proposal under `research/`** and is NOT
wired into the verified datasets (no new framework directory, no
requirements/mappings CSVs, no count or README changes). Reasons:

1. **The wiring bar is not met by construction.** Wiring in requires
   updating files outside this pass's scope: the root README framework
   table, CHANGELOG.md, CHANGE_MANIFEST.md, and
   `scripts/verify_pass4.py` (EXPECTED counts and EXPECTED_FILES).
   The decision rule requires all dependent counts/docs to be updated
   consistently and the full suite to stay green; those updates belong
   to the parent, so this pass cannot complete them.
2. **Soft law, and incomplete read.** The verified datasets map binding
   requirements (law and the NIST framework) to ISO items. UNESCO's
   Recommendation is non-binding, and this pass read only part of it
   (Values, Principles, Policy Areas 1–3). Wiring in a partial,
   soft-law read at the same strength vocabulary would dilute what
   "Partial" means in the verified data. Whether that dilution is
   acceptable is a product decision for Johnathan, not a research
   call.
3. **ISO text never read.** Every row is Medium and ISO-side meanings
   are second-hand (package use). A wired-in framework should rest on
   a read of the standard, or at minimum on his explicit acceptance
   of that limitation.
