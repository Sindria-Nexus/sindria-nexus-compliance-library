# OECD AI Principles — mapping proposal research note (Pass 7)

> **NOT YET ATTORNEY-REVIEWED. PROPOSAL ONLY — not wired into the
> verified datasets.** See "Decision: proposal, not wired in" below.

## Authoritative source

**Revised Recommendation of the Council on Artificial Intelligence**,
OECD document **C/MIN(2024)16/FINAL**, adopted by the Council at
Ministerial level on **3 May 2024** (OECD/LEGAL/0449; the original
Recommendation was adopted 22 May 2019 and revised 8 November 2023
and 3 May 2024).

Source URL (read directly, 4 December 2026):
`https://one.oecd.org/document/C/MIN(2024)16/FINAL/en/pdf`

The Recommendation is **not legally binding**: it is a political
commitment by adhering governments, with an expectation of best
efforts. The five principles in Section 1 are addressed to **AI
actors** (organisations and individuals that deploy or operate AI
systems, per the Recommendation's definitions); Section 2 is
addressed to **governments**.

Verification date: **2026-12-04**. Source type on every proposal row:
"Official text read".

## What is covered

`oecd-ai-principles-mapping-proposal.csv`: **38 rows, 10 requirements,
37 Partial / 1 None**, all Medium confidence.

Section 1 only — the five principles for responsible stewardship of
trustworthy AI, split into evaluable requirements where a principle
has distinct limbs:

| Req_ID | Principle | Rows |
|---|---|---|
| OECD-1.1 | Inclusive growth, sustainable development and well-being | 4 |
| OECD-1.2a | Respect for the rule of law, human rights and democratic values (1.2(a)) | 4 |
| OECD-1.2b | Mechanisms and safeguards, incl. human agency and oversight (1.2(b)) | 4 |
| OECD-1.3 | Transparency and explainability | 5 (incl. 1 None) |
| OECD-1.4a | Robustness, security and safety (1.4(a)) | 4 |
| OECD-1.4b | Override, repair and decommissioning (1.4(b)) | 3 |
| OECD-1.4c | Information integrity (1.4(c)) | 2 |
| OECD-1.5a | Accountability (1.5(a)) | 3 |
| OECD-1.5b | Traceability (1.5(b)) | 4 |
| OECD-1.5c | Systematic risk management and responsible business conduct (1.5(c)) | 5 |

Every row carries the requirement text (abridged from the
Recommendation, faithful to its wording), the source article, the ISO
item, strength, Gap, Evidence_Examples, rationale, source URL and
verification date. ISO item meanings are used ONLY as established in
this package's existing mappings; the ISO/IEC 42001 standard text was
never read (see Limitations).

The single None row (OECD-1.3 x 7.3) records an evaluated non-fit:
staff awareness does not address transparency to affected persons.
The Phase 1 contradiction detector was run over all 139 proposal rows
across the three frameworks: **0 findings**.

## What is NOT covered and why

* **Section 2 (paras 2.1–2.5) is not mapped.** Investing in AI R&D,
  fostering an inclusive AI-enabling ecosystem, shaping an enabling
  interoperable governance and policy environment, building human
  capacity and preparing for labour market transformation, and
  international co-operation are recommendations to **governments**
  for national policy. They are not organisational duties and no
  ISO/IEC 42001 mapped item evaluates against them. Mapping them
  would mean mapping a government to a management-system standard.
* **No Full strengths.** The principles state outcomes and
  orientations, not auditable duties; no single ISO item fully
  satisfies any principle on its own. Every Partial carries its Gap.
* **No information-integrity control exists in the 69 items.**
  Principle 1.4(c) maps only via data provenance (A.7.5) and
  information sharing (A.8.5), with the gap stated: provenance helps
  trace content origins but is not an information-integrity mechanism.
  Misinformation/disinformation in 1.2(a) is likewise covered only
  indirectly (via risk assessment and impact assessment), with the gap
  stated on those rows.

## Limitations

* **Confidence is Medium on every row.** Two reasons: (1) the ISO/IEC
  42001 standard text was never read — ISO-side meanings rest on this
  package's prior use of each item in the verified mappings, not on a
  fresh read; (2) the Recommendation states principles, not binding
  organisational duties, so "Partial" here means "the ISO item helps
  an organisation act in line with the principle", a weaker claim
  than "the ISO item partly satisfies a legal requirement".
* **No claim of legal equivalence from semantic similarity.** Rows
  rest on the overlap between the principle's text (read directly)
  and the package-established meaning of the ISO item. A human
  reviewer who has read ISO/IEC 42001 must confirm each row before
  it is used for anything beyond a proposal.
* **Adherents and scope not verified.** The number of adherents and
  the Recommendation's follow-up/reporting arrangements were not
  checked in this pass; they do not affect the mapping.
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
2. **Substantive character.** The verified datasets map binding
   requirements (law and the NIST framework) to ISO items. The OECD
   principles are non-binding and outcome-oriented; wiring them in at
   the same strength vocabulary would dilute what "Partial" means in
   the verified data. Whether that dilution is acceptable is a
   product decision for Johnathan, not a research call.
3. **ISO text never read.** Every row is Medium and ISO-side meanings
   are second-hand (package use). A wired-in framework should rest on
   a read of the standard, or at minimum on his explicit acceptance
   of that limitation.
