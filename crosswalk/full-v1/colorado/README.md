# Colorado SB 26-189 × ISO/IEC 42001 Controls

> **NOT YET ATTORNEY-REVIEWED.** This is a public crosswalk, not legal advice.
> It maps Colorado SB 26-189's requirements against the 69 ISO/IEC 42001 mapped items (31 management-system clause/subclause requirements plus 38 Annex A reference controls) so
> you can see where they help and where they don't. It is not a
> compliance opinion, and it is not a substitute for advice from a licensed
> attorney.

**Version:** Draft v1.0
**Last verified:** 4 December 2026
**Next check:** 18 February 2027
**License:** CC BY 4.0 (see [../LICENSE](../LICENSE))

## Does this apply to you?

| Requirement | Screening result | Who it covers | Key date |
|---|---|---|---|
| §6-1-1701 — Definitions and scope | The coverage test: apply it first | Developers and deployers of covered ADMT | Effective 1 Jan 2027 |
| §6-1-1702 — Developer documentation to deployers | Likely applies if you make a covered ADMT commercially available | Developers of covered ADMT | Duties from 1 Jan 2027; records kept 3 years |
| §6-1-1703 — Deployer record keeping | Applies if you deploy a covered ADMT | Deployers of covered ADMT | Duties from 1 Jan 2027; records kept 3 years from the decision |
| §6-1-1704 — Deployer disclosures | Applies if you deploy a covered ADMT; 30-day disclosure only after an adverse outcome | Deployers of covered ADMT | Duties from 1 Jan 2027; 30 days after the decision |
| §6-1-1705 — Consumer rights | Applies when a consumer has an adverse outcome from a consequential decision a covered ADMT materially influenced | Deployers of covered ADMT | Duties from 1 Jan 2027; no response deadline stated |
| §6-1-1706 — Enforcement | The enforcement consequence, not a duty you perform | Attorney General enforces; developers and deployers are the subjects | Enforcement from 1 Jan 2027, subject to the stay; 60-day cure until 1 Jan 2030 |

The screening result is a starting point, not a verdict. [Read the full
triage](docs/triage.md) for who each duty binds, the questions to ask
yourself, key dates, and which ISO/IEC 42001 items help.

## The framework

Colorado SB 26-189 is the statute that replaced SB 24-205. SB 24-205 never
took effect — it was repealed and replaced. SB 26-189 is **effective 1 January 2027 for its remaining sections** (the deployer-disclosure, consumer-rights and AG-enforcement sections took effect on signing, 14 May 2026) and governs automated decision-making technology (ADMT)
used to materially influence consequential decisions, and the transparency
and consumer-rights duties around it. The 2024 act's duty of reasonable
care, risk management programme, impact assessments and AG disclosure
duties are gone; in their place are developer documentation, deployer
notice and disclosure, data correction, and meaningful human review.

Two things make Colorado the most volatile section of this crosswalk:

- The Attorney General's implementing rules (4 CCR 904-6, covering automated
  decision tools and chatbot safety) were **adopted 19 November 2026 but
  are NOT final** — the filing is still pending (eDocket 2026-00360), a
  formal Attorney General opinion has been requested, and the rules become
  final 20 days after publication (§24-4-103(5)). The rules may change before they take
  effect, including the content of post-adverse-outcome disclosures and
  presumptions for what counts as "materially influence".
- Enforcement is **stayed** in *X. AI LLC v. Weiser* (No. 1:26-cv-01515,
  D. Colo.): the 27 April 2026 order bars the Attorney General from
  initiating enforcement, including investigations, for violations
  occurring on or before 14 days after the court rules on xAI's forthcoming
  preliminary-injunction motion, which xAI must file within 28 days after
  'final adoption' of the rules (the order's term — it does not define whether the 19 Nov 2026 adoption date or the publication date controls; see CO-U-02).

The re-check runs early for Colorado if the AG rules finalize or
the stay lifts.

## What this section is

- **6 requirements** from SB 26-189, mapped to ISO/IEC 42001 mapped items in
  **47 mappings**: 34 Partial, 13 None, 0 Full. No single ISO/IEC 42001 mapped item fully
  satisfies a Colorado requirement on its own — the law and the standard
  do different jobs.
- **22 High / 25 Medium confidence.** High means the requirement's text
  was read directly in an official source, the ISO/IEC 42001 item's scope was
  confirmed from a public description, and no open item bears on that
  requirement. Medium covers everything else: reads through a mirror or a
  secondary document, official sources whose direct read is not confirmed,
  and official reads where an open item bears on the requirement. Here
  all 25 Medium rows are the last case: the pending AG rules bear on the
  scope test (4 rows), the disclosure content (8 rows) and the
  consumer-rights implementation (10 rows), and the enforcement stay bears
  on the enforcement requirement (3 rows). See
  [methodology](docs/methodology.md).
- **5 open items.** Five things are still unverified — the AG rules'
  final status, the stay's docket position, the penalty figure's direct
  codified read, the adopted rules' text, and the stay's secondary-only
  sourcing (the court order and docket have not been opened directly —
  CO-U-05; the DOJ intervention limb of CO-U-05 was verified 4 December 2026, see triage). They are listed openly in
  [triage](docs/triage.md#open-items) and
  [source verification](docs/source-verification.md). Nothing is hidden
  behind a confidence score.

## How to use it

1. **Start with the triage** ([docs/triage.md](docs/triage.md)) — it tells
   you which duties are likely to apply to you and what to ask yourself.
2. **Check the data** ([data/co_requirements.csv](data/co_requirements.csv),
   [data/co_mappings.csv](data/co_mappings.csv)) — the 6 requirements and
   their 47 mappings, with the gap each mapping leaves and the evidence
   examples an auditor would look for.
3. **Check the sources** ([docs/sources.md](docs/sources.md)) — every
   official source used, with the date it was checked and what could not be
   confirmed.
4. **Read the method** ([docs/methodology.md](docs/methodology.md)) —
   how the mappings were built, what the confidence ratings mean, and what
   this section does not do.

## Limits

- **SB 26-189 only.** This section covers CRS §§6-1-1701–6-1-1706. It does
  not map §6-1-1707 (liability and fault allocation) or §6-1-1708 (sector
  carve-outs), which impose no standalone compliance duty, and it does not
  cover HB 26-1263, the Chatbot Safety Act — a separate act that shares
  the AG rulemaking. See [methodology](docs/methodology.md#colorado-scope).
- **Not attorney-reviewed.** The contents have not been reviewed by a
  Colorado-licensed attorney.
- **Not yet in effect.** All six duties take effect 1 January 2027. The
  rules that would clarify two of them are not final, and enforcement is
  stayed. Do not treat this section as a statement of what is enforceable
  today.
- **The ISO/IEC 42001 item scope was confirmed from public descriptions, not from the paid standard.** No text from the standard
  is reproduced here — only clause numbers, item titles, and original
  summaries.
- **Dates are a snapshot.** Sources were verified 1–4 December 2026 (latest check 4 December 2026;
  see `Snapshot_Date` in the data files). Laws change; the next check is
  18 February 2027, sooner if the AG rules finalize or the stay lifts.

## How to cite this section

> Colorado SB 26-189 × ISO/IEC 42001 Controls, Sindria Nexus,
> CC BY 4.0 — sindrianexus.com

## Found an error?

Open an issue at
[github.com/Sindria-Nexus/sindria-nexus-compliance-library/issues](https://github.com/Sindria-Nexus/sindria-nexus-compliance-library/issues)
with the law, the section, an official link, and the date you checked it.
See [../CONTRIBUTING.md](../CONTRIBUTING.md) for what a correction needs.

## Disclaimer

This section is provided for general information only. It is not legal
advice, and it does not create any attorney–client relationship. Colorado
AI law is changing quickly; check the official sources linked in
[docs/sources.md](docs/sources.md) and get advice from a Colorado-licensed
attorney before acting on anything here. Sindria Nexus is not affiliated
with ISO, IEC, or any government body.

## What's in this folder

| File | What it is |
|---|---|
| [README.md](README.md) | This file |
| [data/co_requirements.csv](data/co_requirements.csv) | The 6 Colorado requirements |
| [data/co_mappings.csv](data/co_mappings.csv) | The 47 mappings to ISO/IEC 42001 mapped items |
| [data/data-dictionary.md](data/data-dictionary.md) | What every column in the CSVs means |
| [docs/triage.md](docs/triage.md) | Per-requirement screening, key dates, ISO/IEC 42001 items that help, open items |
| [docs/methodology.md](docs/methodology.md) | How the mappings were built and what the ratings mean |
| [docs/source-verification.md](docs/source-verification.md) | What was verified, what was not, and what to check |
| [docs/sources.md](docs/sources.md) | Every official source used, with links and dates checked |

## The full crosswalk

This section is the Colorado module of a larger crosswalk (ISO/IEC 42001
against the EU AI Act, the NIST AI Risk Management Framework, Colorado
SB 26-189, and California). The California module is published as a
standalone preview at
[../california-preview/](../california-preview/). The full crosswalk is published free under CC BY 4.0.
