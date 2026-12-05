# PQC Risk Prioritisation Model — Methodology

> **NOT legal advice. NOT a certification. NOT proof of security.**
> This model prioritises *where to start* a post-quantum cryptography
> (PQC) migration. It does not predict when a cryptanalytically
> relevant quantum computer (CRQC) will arrive, and no score in it
> depends on such a prediction.

Implementation: [`pqc_risk.py`](pqc_risk.py) (stdlib-only, deterministic).
Worked examples on synthetic data: [`worked_examples.md`](worked_examples.md).

## 1. Why six scores, not one

A single "PQC risk score" cannot distinguish "urgent data, easy fix"
from "low urgency, impossible fix". The model therefore keeps six
separate scores and always reports them together:

| Score | Question it answers | Higher means |
|---|---|---|
| **A — Cryptographic quantum exposure** | How much quantum-vulnerable public-key crypto is in use, and how reachable is it? | More exposed |
| **B — Data confidentiality urgency** | How much is at stake if data captured today is decrypted later? | More urgent |
| **C — Migration readiness** | How far are the pieces for migration in place? | More ready (higher is *better*) |
| **D — Migration complexity** | How hard will the migration be? | More complex |
| **E — Third-party dependency risk** | How much of the transition is outside direct control? | More dependent |
| **F — Overall PQC transition priority** | Where should this system sit in the migration queue? | Higher priority |

**F is not an opaque roll-up.** F = 0.40·A + 0.40·B + 0.20·E, computed
from the three risk-side scores only, with the formula printed in
every output. Readiness (C) and complexity (D) are deliberately
*excluded* from F's arithmetic: they change *sequencing* (when and
how a system migrates), not whether the risk matters. A system with
F = 80, C = 20, D = 85 is "high priority, hard to do, not ready" —
and that three-part reading is the whole point. **F must never be
presented without A–E alongside it.**

**Relationship to capability B (exposure scoring prototype).**
Workstream A's capability B (`pqc/algorithms/pqc_b_exposure.py`,
Mosca X+Y>Z exposure scoring) is a *component* of this model, not
a rival score: it supplies the Mosca exposure logic and the
sensitivity-weighted urgency that feed score B (data confidentiality
urgency) and the harvest window. The two must never be quoted as
agreeing or as alternative package scores — capability B is the
exposure-ranking prototype this model builds on, and this six-score
output is the only risk score the package presents. Neither score
is compliance, certification, or proof of security. (Reconciliation
resolved in the Pass 7.1 assembly; see also
`pqc/algorithms/CAPABILITY_SPECIFICATIONS.md` §B.)

## 2. Inputs (14 factors)

Twelve factors are the directive §6 list; two more
(`crypto_agility`, `supplier_pqc_readiness`) are added as separate
inputs because readiness (C) and third-party risk (E) cannot be
computed honestly without them — folding them into "availability of
alternatives" or "third-party dependencies" would conflate distinct
facts. Each factor is answered with a value **and** an evidence level
(see §5).

### Ordinal factors (0–4)

| Factor | 0 | 1 | 2 | 3 | 4 |
|---|---|---|---|---|---|
| `data_sensitivity` | Public / no personal data | Internal business data | Confidential commercial or personal data | Regulated personal data (health, financial) or trade secrets | Highly sensitive: safety-critical, national-security-adjacent, or long-lived secrets |
| `harvest_exposure` | Data never leaves controlled systems; no external transit | Internal network only | Public internet, occasional, low value | Public internet / cloud, routine | Internet-facing, high-value target, or known adversary interest |
| `crypto_dependency` | No public-key crypto in scope (symmetric only, or already PQC) | Limited (a few TLS endpoints) | Moderate (TLS + signatures in core workflows) | Extensive (PKI, code signing, VPN, auth across the estate) | Pervasive, incl. long-lived roots (root CA, firmware signing, embedded) |
| `business_criticality` | Non-critical | Useful | Important to operations | Critical to operations | Existential / safety-critical |
| `regulatory_significance` | No applicable regulation or expectation | General good-practice expectation | Sector guidance or contractual PQC clauses | Explicit regulatory expectation or deadline in scope | Binding deadline with enforcement |
| `system_exposure` | Isolated / air-gapped | Internal only | Partner-connected | Internet-facing services | Internet-facing, high-value, long-lived endpoints |
| `third_party_dependency` | No third-party cryptography | Minor (one library) | Some (several vendors) | Heavy (core crypto via vendors / cloud) | Critical-path dependency on vendors with no PQC roadmap visibility |
| `migration_complexity` | Trivial (configuration change) | Low | Moderate (several systems) | High (legacy, embedded, protocol constraints) | Very high (long-lived hardware, certified systems, custom protocols) |
| `pqc_alternatives_available` | No approved alternative for the needed use | Draft / early standard only | Approved standard exists, no implementation in our stack | Implementations available, untested here | Approved and tested in our stack |
| `operational_disruption` | None | Minimal | Moderate (planned downtime) | Significant (service interruption, re-issuance) | Severe (safety / recall-level, customer-facing breakage) |
| `crypto_agility` | Crypto hard-coded throughout | Mostly hard-coded, some abstraction | Mixed; key systems abstracted | Largely abstracted; swap tested once | Full agility: abstracted, swap tested, hybrid-capable |
| `supplier_pqc_readiness` | Suppliers have no PQC plans | Plans announced, no dates | Roadmaps with dates for some suppliers | PQC shipping from key suppliers | PQC shipping and tested with our systems |

### Numeric factors (years)

| Factor | Meaning | Normalisation |
|---|---|---|
| `data_lifetime_years` | Years the most sensitive data must remain confidential (Mosca's X) | min(years, 25) / 25 |
| `replacement_lead_time_years` | Years a full migration of the system would take (Mosca's Y) | min(years, 10) / 10 |

The caps (25 and 10 years) are **judgement calls**: urgency saturates
beyond a 25-year confidentiality horizon, and a migration longer than
a decade is treated as maximally long. They are stated here so they
can be challenged; they are not derived from data.

## 3. How each score is computed

Every factor is normalised to [0, 1] (ordinal: value/4; years: as
above). Each score is the weighted mean of its factors, scaled to
0–100. Weights are published below and in the code (`SCORE_WEIGHTS`);
they are judgement calls, not calibrated values — no calibration
dataset exists for PQC migration outcomes, and claiming one would be
fabrication.

| Score | Weights |
|---|---|
| A — Exposure | crypto_dependency 0.45, system_exposure 0.30, harvest_exposure 0.25 |
| B — Urgency | data_sensitivity 0.35, data_lifetime_years 0.35, harvest_exposure 0.30 |
| C — Readiness | pqc_alternatives_available 0.35, crypto_agility 0.30, supplier_pqc_readiness 0.20, replacement_lead_time_years 0.15 (inverted: a shorter lead time raises readiness) |
| D — Complexity | migration_complexity 0.45, replacement_lead_time_years 0.30, operational_disruption 0.25 |
| E — Third-party risk | third_party_dependency 0.50, supplier_pqc_readiness 0.30 (inverted: a ready supplier lowers the risk), operational_disruption 0.20 |
| F — Priority | 0.40·A + 0.40·B + 0.20·E (renormalised over available components; C and D excluded by design) |

**Why these weights (honest account).** A weights crypto
dependency heaviest because exposure is first a fact about what
cryptography is in use; exposure and harvestability modulate it. B
weights sensitivity and lifetime equally because urgency is the
product of *what* is at stake and *how long* it must stay secret,
with harvest exposure as the mechanism. C weights approved
alternatives heaviest because without an approved algorithm to move
to, agility and supplier readiness are moot. D weights inherent
complexity heaviest because lead time and disruption partly follow
from it. E weights the dependency itself heaviest because the risk is
fundamentally about control. F weights A and B equally because
priority is exposure × urgency, with third-party risk as a smaller
amplifier. All of this is arguable — that is why the weights are
published rather than buried.

**Bands.** A, B, E, F: 0–24 Low, 25–49 Moderate, 50–74 High, 75–100
Critical. C (higher is better): 0–24 Not ready, 25–49 Early, 50–74
Developing, 75–100 Ready. D: 0–24 Low, 25–49 Moderate, 50–74 High,
75–100 Very high.

## 4. Mosca's inequality and the harvest window

Harvest-now-decrypt-later (HNDL) is the mechanism that makes the
quantum threat a present-day risk: data captured today can be stored
and decrypted later, once a CRQC exists. Mosca's inequality states
the condition:

> **X + Y > Z** — if the years data must stay secret (X) plus the
> years migration takes (Y) exceed the years until a CRQC exists (Z),
> the data is already exposed.

The model reports **X + Y as the "harvest window"** — plain arithmetic
on the assessor's own inputs. It **never supplies Z**. Z is unknown;
published estimates of Z disagree widely, and any Z the assessor uses
must be stated as their own assumption. A harvest window of 17 years
does not mean "you have 17 years" or "you are 17 years late" — it
means "your data and migration horizon together span 17 years;
compare that with whatever CRQC horizon you are willing to assume,
and say which one you assumed."

Relatedly, the model says nothing about *signature* forgery risk
("trust now, forge later"): long-lived signatures made today could
be forged after a CRQC arrives. That risk is real and is *not*
captured by these six scores; it belongs in the asset-level
assessment (long-lived signed artifacts raise `crypto_dependency`
and `data_lifetime_years`, which is the model's only channel for it).
This is a stated limitation, not an oversight to be quietly fixed
by reinterpreting a score.

## 5. Evidence, estimates, and confidence

Every input carries an evidence level:

| Level | Meaning | Confidence strength |
|---|---|---|
| `verified` | Documented evidence seen (inventory extract, contract, test report, configuration) | 1.0 |
| `reported` | A stakeholder asserted it; no artifact seen | 0.7 |
| `estimated` | Analyst judgement; no source | 0.4 |
| `unknown` | Not answered (or explicitly unknown) | excluded |

A bare value with no evidence level defaults to `estimated` — the
conservative default: an unattributed number is a judgement, not a
finding.

Each score carries a **basis** label:

- `evidence-based` — every answered input verified.
- `mixed` — verified and/or reported inputs, no estimates.
- `estimated` — at least one estimated input. **An "estimated" score
  is an estimate, not a risk finding.** It is a prompt to go and
  gather evidence, not a number to quote.
- `insufficient data` — too little answered to compute the score at all.

**Confidence** per score is the weight-averaged evidence strength
over answered inputs (0–1). The overall confidence is the mean of
the six score confidences, and the output names the **limiting
score** (lowest confidence) — the place where evidence-gathering
most improves the assessment. To raise confidence, replace
`estimated` inputs with `reported` ones (ask the owner) and
`reported` inputs with `verified` ones (ask for the artifact):
inventory extract for `crypto_dependency`, retention schedule for
`data_lifetime_years`, supplier roadmap letters for
`supplier_pqc_readiness`, and so on.

## 6. Missing-data treatment

An input that is `None` or `unknown` is excluded and the remaining
weights are renormalised over answered inputs — so a partially
answered assessment still scores, but with lower confidence and with
the missing inputs named in the output. A score is computed only if
at least **50% of its nominal weight** is answered; below that the
score is `None` ("insufficient data") rather than a misleading
number. F is `None` unless at least 50% of its nominal component
weight (A/B/E) is available, and it renormalises over the available
components.

Unknown field names, out-of-range ordinals, and negative or
non-finite year values raise `ValueError` — a typo must not silently
drop an input.

## 7. Limitations (read before quoting any score)

1. **No CRQC prediction.** The model contains no estimate of when a
   CRQC will exist and must not be cited as predicting one.
2. **Not compliance, certification, or proof of security.** Scores
   describe *reported* exposure, urgency, readiness, complexity, and
   dependency. They say nothing about whether a legal duty is met.
3. **Weights are judgement calls**, published for challenge, not
   calibrated against outcomes. Different weights give different
   scores; sensitivity to weights should be checked before a score
   drives a decision (re-run with weights ±0.10 and see whether any
   band changes).
4. **Garbage in, garbage out.** The model scores what it is told. A
   low A score on an un-inventoried estate means "nothing reported",
   not "nothing exposed". This is why inventory (maturity level 2)
   must precede reliance on any score.
5. **Signature-forgery risk is not separately scored** (see §4).
6. **No cross-system aggregation rule is defined.** Averaging scores
   across systems hides the worst system; portfolio reporting should
   show the distribution and the maximum, not a mean.
7. **Regulatory significance is assessor-supplied.** The model does
   not assert any regulatory obligation. The assessor must name the
   instrument (law, regulation, contract clause) behind any
   `regulatory_significance` value above 0, and the instrument's
   scope determines whether the value is defensible.

## 8. Verified background facts used

These are the only external facts the model relies on; each was
verified live on 2026-12-04. Nothing else dated is asserted.

- **FIPS 203 (ML-KEM), FIPS 204 (ML-DSA), FIPS 205 (SLH-DSA)** —
  the first three NIST PQC standards, finalised **13 August 2024**
  (NIST announcement). These are the "approved PQC alternatives"
  the `pqc_alternatives_available` scale refers to. FIPS 206
  (FN-DSA) was draft, not final, at the time of writing.
- **NIST IR 8547, *Transition to Post-Quantum Cryptography
  Standards*, final published 27 October 2026** — quantum-vulnerable
  public-key algorithms are deprecated after 2030 and disallowed
  under NIST standards and guidelines after 2035. Federal high-value
  assets and high-impact systems must use PQC for key establishment
  by 31 December 2030 and for digital signatures by 31 December 2031
  (Executive Order 14412 / OMB Memorandum M-26-15). **Those
  2030/2031 deadlines bind federal systems, not organisations in
  general** — they are cited here as the existence of dated
  expectations in one scope, not as obligations on the reader.
- **CNSA 2.0 (NSA, for US National Security Systems only)** —
  required in new NSS acquisitions from 1 January 2027; legacy NSS
  that cannot support it phased out by 31 December 2030; mandated
  by 31 December 2031. NSS scope only.
- **Mosca's inequality (X + Y > Z)** — Michele Mosca's framing of
  HNDL urgency. The inequality is the model's conceptual basis for
  score B and the harvest window; Z is left to the assessor.

No other dates, deadlines, or standards are asserted in this model.
Where the hub or other workstreams cite further timelines, they must
verify them separately.

## 9. Classification (Pass 7 honesty standard)

Weighted multi-criteria scoring over normalised ordinal/numeric
inputs is an established technique (evidence-quality composites,
ordinal vulnerability scoring). This model is an **original
implementation** of that established idea for PQC transition
prioritisation — the factor set, the six-score split, and the weights
are built for this problem. It is **not a novel algorithm**, and
nothing here claims otherwise.

## 10. Weight sensitivity analysis (run 2026-12-04, Pass 7.1 assembly)

§7 item 3 requires the weights to be checked before a score drives a
decision. This section records that check, run on the four worked
examples in [`worked_examples.md`](worked_examples.md) (all
SYNTHETIC). Method: each weight in `SCORE_DEFS` was perturbed by
±0.10, one weight at a time, without renormalising the weight set
(the model's weighted mean renormalises over answered inputs
itself), and `score_system` was re-run on all four examples — 38
perturbations × 4 examples = 152 re-runs, plus the baseline. The
baseline reproduced the worked-example tables exactly (24/24 score
values). Script: `/tmp/sensitivity.py` (assembly scratch, not
shipped — the run is reproducible from the method stated here and
the inputs tabulated in `worked_examples.md`).

**Result: 5 band changes in 912 (example, score, perturbation)
cells.** Bands are stable to ±0.10 weight changes except where a
score sits within ~2.5 points of a band edge, or where the answered
weight sits near the 50% threshold in §6:

| Example | Score | Baseline | Perturbed range | Band changes |
|---|---|---|---|---|
| Harbourlight (Ex1) | B — Urgency | 49.8 (Moderate) | 47.0–52.2 | 2: `B.data_lifetime_years −0.10` → 52.2 (High); `B.harvest_exposure +0.10` → 52.1 (High) |
| Harbourlight (Ex1) | A, C, D, E, F | 63.7 / 63.2 / 41.0 / 50.0 / 55.4 | 62.5–65.3 / 61.4–64.8 / 39.1–43.3 / 50.0–50.0 / 54.3–56.4 | 0 |
| Meridian (Ex2) | A–F | 92.5 / 91.2 / 37.5 / 78.8 / 75.0 / 88.5 | 90.9–94.4 / 89.8–93.1 / 36.1–38.9 / 76.1–81.9 / 75.0–75.0 / 87.3–90.0 | 0 |
| Pine Street (Ex3) | A–F | 25.0 / 19.1 / 58.0 / 19.0 / 32.5 / 24.1 | 25.0–25.0 / 18.0–20.3 / 53.9–61.7 / 17.7–20.6 / 30.6–34.1 / 23.2–24.9 | 0 |
| Partial (Ex4) | A | insufficient data | 75.0 (in 1 of 38) | 1: `A.crypto_dependency +0.10` → 75.0 (Critical) — answered weight 0.45 → 0.55 crosses the §6 50% threshold, so A becomes computable |
| Partial (Ex4) | F | insufficient data | 57.5–66.2 (in 2 of 38) | 2: `F.B +0.10` → 57.5 (High) — component weight 0.40 → 0.50 crosses the threshold; `A.crypto_dependency +0.10` → 66.2 (High) via A becoming computable |
| Partial (Ex4) | B, C, D, E | 57.5 / — / — / — | 54.6–60.4 / — / — / — | 0 |

**Reading.** Three things follow. First, Ex1's B sits 0.2 points
below the Moderate/High edge (50), so a ±0.10 re-weighting can flip
its band — a band within ~2.5 points of an edge should never be
quoted without the numeric value (the worked examples already warn
about this for Ex3's A at 25.0, which did not flip here only because
all its A inputs normalise to the same value). Second, the
insufficient-data verdicts in Ex4 are themselves weight-sensitive:
when the answered weight is near 50%, a re-weighting can make a
score computable, so "insufficient data" is a property of the
weights as well as the answers. Third, several scores do not move
at all under any perturbation (Ex1 E stays 50.0, Ex2 E stays 75.0,
Ex3 A stays 25.0) — that is structural, not a bug: when every
answered factor in a score normalises to the same value, the
weights cannot change the mean. The largest value swing was Ex3's
C (53.9–61.7, 7.8 points), which has the most spread-out inputs of
any score; no band changed there.

**Practical rule (unchanged from §7.3).** Before a score drives a
decision, re-run with weights ±0.10 and check whether any band
changes; if one does, the decision must rest on the numeric values
and the inputs behind them, not on the band label alone.
