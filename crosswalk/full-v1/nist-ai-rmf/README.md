# NIST AI Risk Management Framework × ISO/IEC 42001 Controls

> **NOT YET ATTORNEY-REVIEWED.** This is a public crosswalk, not legal advice.
> It maps the NIST AI Risk Management Framework's requirements against
> the 69 ISO/IEC 42001 mapped items (31 management-system clause/subclause requirements plus 38 Annex A reference controls) so you can see where they help and where
> they don't. It is not a compliance opinion, and it is not a substitute for
> advice from a licensed attorney.

**Version:** Draft v1.0
**Last verified:** 1 December 2026
**Next check:** 18 February 2027
**License:** CC BY 4.0 (see [../LICENSE](../LICENSE))

## Does this apply to you?

| Function | Screening result | Who it is for |
|---|---|---|
| Govern | Applies if anyone in your organization has to own AI risk — it is the function that has to exist before the other three can work | Any organization that designs, develops, deploys, uses, or evaluates an AI system |
| Map | Applies if you are deciding whether to build, buy, or deploy an AI system — or re-examining one already in use | Anyone who has to write down what a system is for, who uses it, and what could go wrong |
| Measure | Applies if you test an AI system before deployment or watch one in operation — and have to show it is safe, fair, or reliable rather than assert it | Anyone who evaluates AI systems, including independent assessors |
| Manage | Applies if you run an AI system in production and have to act when a risk materialises, a new one appears, or a system misbehaves | Anyone operating deployed AI systems, including third-party components and pre-trained models |

The AI RMF is voluntary guidance, not law — no function "applies" to you
in the way a statute applies. The screening result is a starting point,
not a verdict. [Read the full triage](docs/triage.md) for what each
function covers, the questions to ask yourself, and which ISO/IEC 42001 items
help.

## What this section is

- **37 requirements** from the NIST AI Risk Management Framework 1.0
  (NIST AI 100-1, January 2023), derived from the 72 subcategories of the
  AI RMF Core (GOVERN 19, MAP 18, MEASURE 22, MANAGE 13), mapped to
  ISO/IEC 42001 mapped items in **127 mappings**: 121 Partial, 6 None,
  0 Full. The 37 requirements cover all 72 subcategories exactly once — none missing, none repeated — under the grouping rule in [methodology](docs/methodology.md#how-a-requirement-was-built). No single ISO/IEC 42001 mapped item fully satisfies an AI RMF requirement on its own —
  the framework and the standard do different jobs.
- **127 High / 0 Medium confidence.** Every mapping row rests on the
  official NIST PDF read directly, and every ISO control scope was
  confirmed from a public description. The grouping of the 72
  subcategories into 37 requirements is this build's derivation, and no
  open item genuinely bears on any row — N-02 is a watch item only (no
  revised version exists yet), so it does not downgrade confidence.
  High reflects source reading and scope confirmation, not expert review.
  See [methodology](docs/methodology.md).
- **1 open item.** The AI RMF revision watch (N-02 — NIST states AI RMF
  1.0 is being revised as part of the White House AI Action Plan; we
  found no revised version as of 1 December 2026). It is listed openly in
  [triage](docs/triage.md#open-items) and
  [source verification](docs/source-verification.md). Nothing is hidden
  behind a confidence score.

## The framework

The NIST AI Risk Management Framework (AI RMF 1.0, January 2023) is the
U.S. National Institute of Standards and Technology's voluntary framework
for managing risk from AI systems. It is organised around four functions:

- **Govern** — the culture, structures, and processes for AI risk management.
- **Map** — the context, purposes, and risks of an AI system are established.
- **Measure** — AI risks are analysed, assessed, benchmarked, and tracked.
- **Manage** — AI risks are prioritised and acted on.

It is a risk framework, not a management-system standard: it tells you
what good risk management looks like, not how to run a certified
management system. That is exactly why the crosswalk is useful — ISO 42001
is the management system that operationalises the RMF's functions, and the
mappings show where the controls cover a function and where they leave a
gap.

Note: the NIST AI RMF is **not** ISO 42001. They are separate frameworks
from separate bodies; the crosswalk maps one against the other.

Out of scope for this section: the NIST-AI-600-1 Generative AI Profile
(July 2024) and the AI RMF Playbook — see
[methodology](docs/methodology.md#scope).

## How to use it

1. **Start with the triage** ([docs/triage.md](docs/triage.md)) — it tells
   you which function covers the work you are doing and what to ask
   yourself.
2. **Check the data** ([data/nist_requirements.csv](data/nist_requirements.csv),
   [data/nist_mappings.csv](data/nist_mappings.csv)) — the 37 requirements
   and their 127 mappings, with the gap each mapping leaves and the
   evidence examples an auditor would look for.
3. **Check the sources** ([docs/sources.md](docs/sources.md)) — every
   official source used, with the date it was checked and what could not
   be confirmed.
4. **Read the method** ([docs/methodology.md](docs/methodology.md)) —
   how the requirements were built from the 72 subcategories, what the
   confidence ratings mean, and what this section does not do.

## Limits

- **AI RMF 1.0 only.** This section covers NIST AI 100-1 as published in
  January 2023. It does not cover the Generative AI Profile
  (NIST-AI-600-1), the Playbook, or any revision of AI RMF 1.0.
- **Not attorney-reviewed.** The contents have not been reviewed by a
  licensed attorney. The AI RMF is voluntary guidance; nothing here states
  a legal duty.
- **The grouping is this build's derivation.** The 37 requirements group
  the 72 Core subcategories under a stated rule (see
  [methodology](docs/methodology.md#how-a-requirement-was-built)).
- **The ISO/IEC 42001 item scope was confirmed from public descriptions, not from the paid standard.** No text from
  the standard is reproduced here — only clause numbers, item titles,
  and original summaries.
- **Four Clause 4–10 requirements are deliberately unmapped** (7.5.1, 7.5.2, 7.5.3,
  9.3.3) — generic document-control and record-keeping plumbing that
  supports every documented duty and none in particular. See
  [methodology](docs/methodology.md#mapped-items-not-used).
- **Dates are a snapshot.** Sources were verified on 1 December 2026
  (see `Snapshot_Date` in the data files). The framework changes; the next
  check is 18 February 2027.

## How to cite this section

> NIST AI Risk Management Framework × ISO/IEC 42001 Controls, Sindria
> Nexus, CC BY 4.0 — sindrianexus.com

## Found an error?

Open an issue at
[github.com/Sindria-Nexus/sindria-nexus-compliance-library/issues](https://github.com/Sindria-Nexus/sindria-nexus-compliance-library/issues)
with the AI RMF subcategory, an official link, and the date you checked
it. See [CONTRIBUTING.md](../CONTRIBUTING.md) for what a correction needs.

## Disclaimer

This is a mapping aid, not legal advice or a compliance guarantee. ISO 42001
evidence does not equal legal compliance. Applicability of each
control is set in your Statement of Applicability and tested by your auditor.
Sindria Nexus is not affiliated with ISO, IEC, NIST, or any government body.

## What's in this folder

| File | What it is |
|---|---|
| [README.md](README.md) | This file |
| [data/nist_requirements.csv](data/nist_requirements.csv) | The 37 NIST AI RMF requirements |
| [data/nist_mappings.csv](data/nist_mappings.csv) | The 127 mappings to ISO/IEC 42001 mapped items |
| [data/data-dictionary.md](data/data-dictionary.md) | What every column in the CSVs means |
| [docs/triage.md](docs/triage.md) | Per-function screening, key dates, ISO/IEC 42001 items that help, open items |
| [docs/methodology.md](docs/methodology.md) | How the requirements were built and what the ratings mean |
| [docs/source-verification.md](docs/source-verification.md) | What was verified, what was not, and what to check |
| [docs/sources.md](docs/sources.md) | Every official source used, with links and dates checked |

## The full crosswalk

This section is the NIST AI RMF module of a larger crosswalk (ISO/IEC
42001 against the EU AI Act, the NIST AI Risk Management Framework,
Colorado SB 26-189, and California). The California module is published as
a standalone preview; the full crosswalk is published free under CC BY 4.0.

## Changelog

See [CHANGELOG.md](../CHANGELOG.md).
