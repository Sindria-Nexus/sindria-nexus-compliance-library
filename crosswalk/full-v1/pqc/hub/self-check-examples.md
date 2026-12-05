# PQC Readiness Self-Check — Worked Examples

> **ALL EXAMPLES ON THIS PAGE ARE SYNTHETIC.** The three organisations
> are invented and the answer sets are invented. Results were produced
> by running [`self-check-scoring.py`](self-check-scoring.py) on the
> answer sets defined in its `EXAMPLE_ANSWER_SETS` and are reproduced
> verbatim. Reproduce them with:
>
> ```sh
> python3 pqc/hub/self-check-scoring.py
> ```
>
> All risk inputs derived from questionnaire answers carry evidence
> level `reported` (self-reported, no artifact seen), so every score
> below has basis `mixed` and confidence 0.70. No self-check score is
> ever `evidence-based` — that basis requires verified artifacts.
> Every maturity level below is **indicated (self-reported,
> unverified)**, never attained.

## Example 1 — Low readiness (synthetic)

A small company at the beginning: no inventory, no owner, no
roadmap. It protects confidential customer data (7-year retention)
over routine cloud transit, with moderate supplier dependence and
suppliers that have no PQC plans.

Answers (question → option): INV-1 a, INV-2 c, INV-3 a, DAT-1 c,
DAT-2 d, DAT-3 b, EXP-1 d, EXP-2 d, EXP-3 c, RDY-1 c, RDY-2 c,
RDY-3 b, RDY-4 a, RDY-5 a, SUP-1 c, SUP-2 a, SUP-3 a, GOV-1 c,
GOV-2 b, GOV-3 b, GOV-4 b, GOV-5 a, GOV-6 a, GOV-7 a.

**Result band: Starting out.** "You are at the beginning. The single
most valuable next step is a cryptographic inventory: list what
public-key cryptography you use, where it lives, and what data it
protects. Without that, every other decision is guesswork."

**Priority callout:** ELEVATED PRIORITY — overall transition
priority is High. Plan this migration in the current cycle.

| Score | Value | Band | Basis | Confidence |
|---|---|---|---|---|
| A — Cryptographic quantum exposure | 63.7 | High | mixed | 0.70 |
| B — Data confidentiality urgency | 49.8 | Moderate | mixed | 0.70 |
| C — Migration readiness | 21.5 | Not ready | mixed | 0.70 |
| D — Migration complexity | 39.5 | Moderate | mixed | 0.70 |
| E — Third-party dependency risk | 65.0 | High | mixed | 0.70 |
| F — Overall PQC transition priority | 58.4 | High | mixed | 0.70 |

Harvest window (Mosca X + Y): **8.5 years**.

**Maturity: level 0 (Unknown) — indicated, numeric score 18.8/100,
approaching level 1.** Level 1: 0/3 met, 3 partial. Level 2: 0/3 met,
2 partial, 1 unmet. Levels 3–5: nothing met.

**Reading.** High priority (F 58.4) with readiness Not ready
(C 21.5) is exactly the combination the six-score split exists to
show: this organisation should start planning now, but it cannot
yet set migration dates — there is no inventory, no owner, and the
suppliers have no plans. The first actions are the band's next
steps (name an owner, start the inventory), not a migration. Note
the maturity score of 18.8 with level 0: the partial credits (level 1
is 3/3 partial) show work has started informally, but no criterion
is met because no artifact exists.

## Example 2 — Medium readiness (synthetic)

A mid-size company that has inventoried its cryptography and is
planning: verified inventory, named owner, roadmap drafted, PQC
alternatives available but untested in its stack, suppliers with
dated roadmaps for some systems. It protects regulated data with a
15-year confidentiality horizon.

Answers: INV-1 d, INV-2 d, INV-3 c, DAT-1 d, DAT-2 e, DAT-3 c,
EXP-1 c, EXP-2 d, EXP-3 b, RDY-1 b, RDY-2 b, RDY-3 d, RDY-4 b,
RDY-5 b, SUP-1 d, SUP-2 c, SUP-3 b, GOV-1 b, GOV-2 d, GOV-3 c,
GOV-4 c, GOV-5 b, GOV-6 b, GOV-7 b.

**Result band: Discovery done — now plan.** "You know what you have.
The next step is to turn the inventory into a plan: prioritise
systems by risk, talk to your suppliers about their PQC roadmaps,
and decide your crypto-agility approach."

**Priority callout:** ELEVATED PRIORITY — overall transition
priority is High. Plan this migration in the current cycle.

| Score | Value | Band | Basis | Confidence |
|---|---|---|---|---|
| A — Cryptographic quantum exposure | 75.0 | Critical | mixed | 0.70 |
| B — Data confidentiality urgency | 69.7 | High | mixed | 0.70 |
| C — Migration readiness | 65.1 | Developing | mixed | 0.70 |
| D — Migration complexity | 19.8 | Low | mixed | 0.70 |
| E — Third-party dependency risk | 57.5 | High | mixed | 0.70 |
| F — Overall PQC transition priority | 69.4 | High | mixed | 0.70 |

Harvest window (Mosca X + Y): **15.8 years**.

**Maturity: level 2 (Discovery) — indicated, numeric score 68.8/100,
approaching level 3.** Levels 1–2: 3/3 met each. Level 3: 0/3 met,
3 partial. Level 4: 0/3 met, 3 partial. Level 5: 0/4 met, 4 partial.

**Reading.** The profile the self-check is built to reward:
exposure Critical and urgency High, but complexity Low and readiness
Developing — a high-priority migration that is feasible. The
15.8-year harvest window against a 15-year data lifetime is the
number to sit with: even a short migration leaves data exposed for
over a decade and a half. Maturity level 2 with level 3 fully
partial shows a planning phase genuinely under way but not yet
evidenced as complete — the roadmap exists as a draft, suppliers
have been asked, the agility approach is mixed. The next step is
finishing level 3 with artifacts (dated roadmap with owners,
recorded supplier roadmaps, a complete agility strategy), which
would move the indicated level to 3.

## Example 3 — High readiness (synthetic)

A company operating a migration: comprehensive verified inventory,
named owner, approved PQC tested in its stack and with key partners,
rollback tested, evidence retained, lessons fed back into policy.
Its data is regulated (7-year horizon) and its systems are
internet-facing, so risk is real — but the machinery to act exists.

Answers: INV-1 d, INV-2 d, INV-3 e, DAT-1 d, DAT-2 d, DAT-3 a,
EXP-1 a, EXP-2 d, EXP-3 a, RDY-1 d, RDY-2 d, RDY-3 e, RDY-4 d,
RDY-5 c, SUP-1 d, SUP-2 e, SUP-3 c, GOV-1 a, GOV-2 d, GOV-3 c,
GOV-4 c, GOV-5 c, GOV-6 c, GOV-7 c.

**Result band: Operating.** "You are operating a migration, not
starting one. The work now is keeping it honest: re-verify the
inventory on schedule, keep the evidence retrievable, control what
is left, and feed lessons back into policy."

**Priority callout:** Priority is Low or Moderate on current
evidence. Revisit if the data, the exposure, or the supplier picture
changes.

| Score | Value | Band | Basis | Confidence |
|---|---|---|---|---|
| A — Cryptographic quantum exposure | 56.2 | High | mixed | 0.70 |
| B — Data confidentiality urgency | 36.0 | Moderate | mixed | 0.70 |
| C — Migration readiness | 94.8 | Ready | mixed | 0.70 |
| D — Migration complexity | 44.2 | Moderate | mixed | 0.70 |
| E — Third-party dependency risk | 37.5 | Moderate | mixed | 0.70 |
| F — Overall PQC transition priority | 44.4 | Moderate | mixed | 0.70 |

Harvest window (Mosca X + Y): **10.5 years**.

**Maturity: level 5 (Operational maturity) — indicated, numeric score
100.0/100.** All 16 criteria met (3/3, 3/3, 3/3, 3/3, 4/4).

**Reading.** This example exists to demonstrate that the two models
measure different things: maturity level 5 (indicated) with an
overall priority of only Moderate (F 44.4). The organisation is
good at migrating and its remaining risk is moderate — the machinery
is ahead of the risk, which is the right way round. Two cautions
belong with this result. First, the level is *indicated*, not
attained: a 100.0 numeric score from self-reported answers means
"you report everything is in place", and converting it to attained
requires verifying the 16 criteria's artifacts (inventory extracts,
test reports, exception register). Second, A is still High (56.2):
maturity does not make exposure disappear; it means the exposure is
being managed. A level-5 organisation quoting this result as proof
of security would be misreading it — the disclaimers say so, and
this paragraph says so again.

## What partial answers do

Answering only the two data-lifetime questions (DAT-1 d, DAT-2 e)
produces B = 67.5 (High, basis `mixed` — the inputs are
self-reported, so the score can never be `evidence-based` through
the self-check), A = insufficient data, F = insufficient data, and maturity level 0 with numeric score 6.2. The self-check
does not invent the missing answers. A result with five
"insufficient data" scores is a prompt to answer the missing
questions, not a result to act on.
