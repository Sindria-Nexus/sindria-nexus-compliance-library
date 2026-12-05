# PQC Migration Maturity Model

> **A maturity level is NOT proof of legal compliance, NOT a
> certification, and NOT proof of cryptographic security.** It is a
> statement about how organised and evidenced an organisation's PQC
> migration work is — nothing else. This sentence is repeated in the
> machine-readable criteria file and in every output of the rubric
> implementation, because it is the easiest sentence in this package
> to forget.

Machine-readable criteria: [`maturity_criteria.json`](maturity_criteria.json)
(the single source of truth — this document summarises it; the JSON
governs). Rubric implementation: [`maturity.py`](maturity.py).

## 1. The levels

| Level | Name | In one line |
|---|---|---|
| 0 | Unknown | No reliable crypto inventory or PQC awareness |
| 1 | Awareness | Quantum risk identified, initial ownership established |
| 2 | Discovery | Assets, dependencies, risk exposure inventoried |
| 3 | Planning | Roadmap, prioritisation, supplier engagement, agility strategy |
| 4 | Implementation | Approved PQC tech introduced and tested in prioritised systems |
| 5 | Operational maturity | Migration monitored, evidence maintained, legacy exposure controlled, governance continuously improved |

Levels are **cumulative**: attaining level N requires every criterion
at every level up to and including N to be met. A level-4 deployment
does not compensate for a missing level-2 inventory — if the
inventory is incomplete, the organisation cannot know what it has
not yet migrated, and the level stays at 1.

Level 0 is the default state, not a failure to be ashamed of: most
organisations that have never inventoried their cryptography are at
level 0, including well-run ones. The model exists to say where to
start, not to hand out grades.

## 2. Criteria (16, measurable)

Each criterion has a **measurement** — a checkable test — and a
**rubric** (0 = no evidence, 1 = partial evidence, 2 = met). The
full text, evidence lists, and rubrics live in
`maturity_criteria.json`; the summary below states the measurement
for each.

### Level 1 — Awareness

| ID | Criterion | Measurement (score 2 requires) |
|---|---|---|
| M1.1 | Quantum risk formally recognised | A dated record names the quantum threat and the cryptography in scope |
| M1.2 | Ownership established | A named, documented owner has accepted accountability for PQC migration |
| M1.3 | Initial scope defined | A complete high-level list of in-scope systems and data, naming where public-key crypto is used |

### Level 2 — Discovery

| ID | Criterion | Measurement (score 2 requires) |
|---|---|---|
| M2.1 | Cryptographic inventory | Inventory covers ≥90% of in-scope systems, is dated, has a named maintainer |
| M2.2 | Data and lifetime register | Sensitivity and required confidentiality lifetime recorded for the most sensitive assets; register dated |
| M2.3 | Dependency map | Critical-path suppliers listed with a PQC status (none / planned / shipping); list dated |

### Level 3 — Planning

| ID | Criterion | Measurement (score 2 requires) |
|---|---|---|
| M3.1 | Prioritised roadmap | Roadmap covers all in-scope systems, sequenced by a stated prioritisation, with dates and owners |
| M3.2 | Supplier engagement | Critical-path suppliers contacted, roadmaps recorded, disclosure covered or requested |
| M3.3 | Crypto-agility strategy | Strategy names the abstraction approach and the swap test plan, and has an owner |

### Level 4 — Implementation

| ID | Criterion | Measurement (score 2 requires) |
|---|---|---|
| M4.1 | Approved PQC deployed in priority systems | At least one highest-priority system runs an approved PQC algorithm (e.g. FIPS 203 ML-KEM, FIPS 204 ML-DSA, FIPS 205 SLH-DSA) in production or pilot, evidenced by configuration or deployment record |
| M4.2 | Interoperability tested | Tests cover the key partners/dependents of migrated systems; failures recorded with owners and dates (or none found) |
| M4.3 | Hybrid / coexistence and rollback managed | Rollback plan tested, or a documented reason rollback is not needed (e.g. greenfield) |

### Level 5 — Operational maturity

| ID | Criterion | Measurement (score 2 requires) |
|---|---|---|
| M5.1 | Continuous monitoring | Inventory re-verified at least annually with dated records and a drift log |
| M5.2 | Evidence maintained | Migration evidence retrievable; every exception has an expiry date and an owner |
| M5.3 | Legacy exposure controlled | Every known remaining instance of quantum-vulnerable cryptography in scope is listed with a plan and a date |
| M5.4 | Governance continuously improved | A recorded policy or approach change in the last review cycle traces to a lesson learned |

## 3. Scoring rubric

**Criterion scores.** 0 = no evidence (nothing produced, or the
claim is contradicted by what was produced). 1 = partial evidence
(something exists — a draft, an informal list, an assertion — but it
does not meet the measurement). 2 = met (evidence exists and meets
the measurement). The distinction between 1 and 2 is the whole
rubric: a claim without the artifact the measurement asks for is a 1,
however confidently it is asserted.

**Level attainment.** The attained level is the highest level L such
that every criterion at every level up to and including L scores 2.

**Numeric maturity score.** `100 × (sum of criterion scores) /
(2 × number of criteria)`, range 0–100. It is a progress indicator,
not a grade: a score of 62 with level 2 attained and level 3 half-met
is a different state from a score of 62 with level 1 unmet. Always
report the level alongside the number; the number alone is
meaningless.

**Approaching.** If the attained level is L and at least half of the
criteria at level L+1 score 1 or more, the organisation is
"approaching level L+1". This is a progress note, not an attained
level.

**What counts as evidence.** Each criterion lists the artifacts that
count (`evidence_required` in the JSON): inventory extracts, risk
register entries, roadmaps, supplier letters, test reports,
configuration records, exception registers. An assessor's say-so is
not evidence for a score of 2. Where the evidence is a document, the
assessor records its date and location; undated evidence cannot
support a score of 2 for any criterion whose measurement requires a
date.

## 4. Attained vs indicated levels

A level is **attained** only when the evidence for its criteria has
been verified — artifacts seen by the assessor. A self-assessment
(such as the hub self-check) produces an **indicated** level: the
same rubric applied to self-reported answers, without artifact
verification. An indicated level must be labelled as such and must
not be presented as attained. To convert indicated to attained,
verify each criterion's `evidence_required` artifacts.

This distinction exists because self-assessment systematically
overstates maturity: the person answering usually believes the
inventory is "mostly done" and the roadmap "basically exists". The
rubric's 1-vs-2 line (artifact or it didn't happen) is the
counterweight, and it only bites when someone actually asks for the
artifact.

## 5. Relationship to the risk model

The maturity model and the risk model
(`../risk_models/RISK_MODEL.md`) answer different questions and must
not be merged:

- The **risk model** prioritises *systems* (which system migrates
  first).
- The **maturity model** describes the *organisation's* migration
  capability (how ready the organisation is to migrate anything).

A high-priority system (risk F = 88) in a level-1 organisation is a
common and dangerous combination: the organisation knows what
matters most and has no machinery to act on it. Conversely, a
level-4 organisation with only low-priority systems has machinery
with little to do. The hub self-check reports both, side by side, so
neither number is mistaken for the other.

The risk model's readiness score (C) and the maturity level overlap
deliberately but measure different things: C scores whether the
*pieces* for migrating a given system are in place (approved
alternatives, agility, supplier readiness); the maturity level scores
whether the *organisation* has the inventory, roadmap, and
governance to run a migration programme. They will usually move
together and will sometimes disagree; disagreement is information,
not an error.

## 6. Limitations

1. **Not compliance, certification, or security.** Restated because
   it matters most: a level-5 organisation can still hold
   unmigrated systems, and a level-1 organisation can still be
   compliant with a particular duty. The model measures organisation
   of the migration, nothing else.
2. **Thresholds are judgement calls.** The 90% inventory coverage in
   M2.1, the annual re-verification in M5.1, and the "at least half"
   approaching rule are the author's choices, stated in the JSON so
   they can be challenged. They are not derived from any standard.
3. **The model does not assess cryptographic correctness.** A
   level-4 deployment of a misconfigured PQC algorithm scores the
   same as a correct one; configuration quality is outside this
   model (it belongs in the evidence catalogue / testing work).
4. **Self-reported levels overstate.** See §4. An indicated level is
   a starting point for verification, not a result.
5. **No sector adjustments.** The same criteria apply to a SaaS
   startup and a hospital. Sector-specific evidence expectations
   (e.g. regulated-industry documentation standards) are for the
   assessor to layer on, not for this model to invent.
