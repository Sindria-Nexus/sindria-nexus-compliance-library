# PQC Risk Model — Worked Examples

> **ALL EXAMPLES ON THIS PAGE ARE SYNTHETIC.** The organisations are
> invented, the inputs are invented, and the scores are the output of
> [`pqc_risk.py`](pqc_risk.py) run on those invented inputs. Nothing
> here describes a real organisation. Scores were produced by running
> the module (not hand-computed) and are reproduced verbatim below.
>
> Method: [`RISK_MODEL.md`](RISK_MODEL.md). Evidence key: V = verified,
> R = reported, E = estimated (see RISK_MODEL.md §5).

## Example 1 — Harbourlight Analytics (synthetic)

A small B2B SaaS company: customer PII, 7-year retention, TLS with
RSA, cloud-hosted, moderate supplier dependence. Inputs mostly
reported; complexity and lead time estimated.

| Factor | Value | Evidence |
|---|---|---|
| data_sensitivity | 2 (confidential / personal data) | reported |
| data_lifetime_years | 7 | reported |
| harvest_exposure | 3 (public internet / cloud, routine) | reported |
| crypto_dependency | 2 (moderate) | verified |
| business_criticality | 2 | reported |
| regulatory_significance | 1 (general expectation) | estimated |
| system_exposure | 3 (internet-facing) | verified |
| third_party_dependency | 2 | reported |
| migration_complexity | 2 | estimated |
| replacement_lead_time_years | 2 | estimated |
| pqc_alternatives_available | 3 | reported |
| operational_disruption | 2 | estimated |
| crypto_agility | 2 | estimated |
| supplier_pqc_readiness | 2 | reported |

**Output (verbatim from the module):**

| Score | Value | Band | Basis | Confidence |
|---|---|---|---|---|
| A — Cryptographic quantum exposure | 63.7 | High | mixed | 0.93 |
| B — Data confidentiality urgency | 49.8 | Moderate | mixed | 0.70 |
| C — Migration readiness | 63.2 | Developing | estimated | 0.57 |
| D — Migration complexity | 41.0 | Moderate | estimated | 0.40 |
| E — Third-party dependency risk | 50.0 | High | estimated | 0.64 |
| F — Overall PQC transition priority | 55.4 | High | estimated | 0.78 |

Harvest window (Mosca X + Y): **9.0 years**. Overall confidence 0.67;
limiting score D.

**Reading.** A High priority driven about equally by exposure and
urgency, with readiness Developing and complexity Moderate — this is
a "start planning now, migration is feasible" profile. But note the
bases: C, D, E and F are all `estimated`, because the complexity,
lead-time, disruption and agility inputs are estimates. The honest
next step is to verify those four inputs (ask engineering for a
migration estimate; ask suppliers for roadmaps) before the F score
is quoted to anyone. The 0.93 confidence on A is real — its inputs
are verified/reported — but it does not rescue the estimated scores.

## Example 2 — Meridian Health Records (synthetic)

A health-records platform: regulated health data, 25-year retention,
extensive PKI including long-lived roots, internet-facing, heavy
supplier dependence, low agility. Exposure and urgency inputs
verified from inventory and retention schedules; readiness and
complexity inputs estimated.

| Factor | Value | Evidence |
|---|---|---|
| data_sensitivity | 3 (regulated health data) | verified |
| data_lifetime_years | 25 | verified |
| harvest_exposure | 4 (high-value target) | verified |
| crypto_dependency | 4 (pervasive, incl. long-lived roots) | verified |
| business_criticality | 4 | reported |
| regulatory_significance | 3 (explicit expectation) | reported |
| system_exposure | 3 | verified |
| third_party_dependency | 3 | reported |
| migration_complexity | 4 (very high) | estimated |
| replacement_lead_time_years | 5 | estimated |
| pqc_alternatives_available | 2 | reported |
| operational_disruption | 3 | estimated |
| crypto_agility | 1 | estimated |
| supplier_pqc_readiness | 1 | reported |

**Output (verbatim from the module):**

| Score | Value | Band | Basis | Confidence |
|---|---|---|---|---|
| A — Cryptographic quantum exposure | 92.5 | Critical | evidence-based | 1.00 |
| B — Data confidentiality urgency | 91.2 | Critical | evidence-based | 1.00 |
| C — Migration readiness | 37.5 | Early | estimated | 0.57 |
| D — Migration complexity | 78.8 | Very high | estimated | 0.40 |
| E — Third-party dependency risk | 75.0 | Critical | estimated | 0.64 |
| F — Overall PQC transition priority | 88.5 | Critical | estimated | 0.93 |

Harvest window (Mosca X + Y): **30.0 years**. Overall confidence 0.76;
limiting score D.

**Reading.** This is the profile the model is built to surface: A
and B are Critical *and evidence-based* (verified inputs), while C
is Early and D is Very high — highest priority, hardest to do, least
ready. The 30-year harvest window is the starkest number on the
page: data that must stay secret for 25 years plus a 5-year
migration spans three decades. Whether that exceeds the time until a
CRQC is the assessor's judgement (the model supplies no Z), but any
plausible Z under 30 years makes X + Y > Z. Note also that F is
labelled `estimated` despite its 0.93 confidence, because E (one of
its components) rests on estimated inputs — the basis label is
deliberately stricter than the confidence number. The first action
here is not migration; it is verifying the D inputs (can the
5-year lead time and Very-high complexity be evidenced, or are they
worse?) and opening supplier engagement, because E is Critical and
its supplier-readiness input is only reported.

## Example 3 — Pine Street Bakery POS (synthetic)

A small retail point-of-sale system: low-sensitivity transaction
data, 2-year retention, minimal public-key crypto (one TLS endpoint
via a managed provider). Almost everything estimated — a
back-of-envelope assessment.

| Factor | Value | Evidence |
|---|---|---|
| data_sensitivity | 1 (internal business data) | reported |
| data_lifetime_years | 2 | reported |
| harvest_exposure | 1 (internal network only) | estimated |
| crypto_dependency | 1 (limited) | reported |
| business_criticality | 1 | reported |
| regulatory_significance | 0 (none) | reported |
| system_exposure | 1 | reported |
| third_party_dependency | 1 | estimated |
| migration_complexity | 1 | estimated |
| replacement_lead_time_years | 0.5 | estimated |
| pqc_alternatives_available | 3 | estimated |
| operational_disruption | 1 | estimated |
| crypto_agility | 1 | estimated |
| supplier_pqc_readiness | 2 | estimated |

**Output (verbatim from the module):**

| Score | Value | Band | Basis | Confidence |
|---|---|---|---|---|
| A — Cryptographic quantum exposure | 25.0 | Moderate | estimated | 0.62 |
| B — Data confidentiality urgency | 19.1 | Low | estimated | 0.61 |
| C — Migration readiness | 58.0 | Developing | estimated | 0.40 |
| D — Migration complexity | 19.0 | Low | estimated | 0.40 |
| E — Third-party dependency risk | 32.5 | Moderate | estimated | 0.40 |
| F — Overall PQC transition priority | 24.1 | Low | estimated | 0.57 |

Harvest window (Mosca X + Y): **2.5 years**. Overall confidence 0.50;
limiting score C (tied with D and E at 0.40 — the module names the
first lowest, C).

**Reading.** Low priority, and the model is explicit that this is a
low-confidence estimate: every score is `estimated`, overall
confidence 0.50. The correct conclusion is not "no action" but "no
action *on this evidence* — and the evidence is thin". For a system
like this, the proportionate next step is a single verification pass
(confirm the managed provider handles TLS; confirm the 2-year
retention in the retention schedule), which would convert the key
inputs to verified and either confirm the Low priority or revise it.
Note A sits exactly on the Low/Moderate boundary at 25.0 — a one-step
change in any A input would move the band, which is why band edges
should never be quoted without the numeric value.

## Example 4 — Partial answers (synthetic)

The same model run with only three inputs answered — sensitivity,
lifetime, and crypto dependency — to show missing-data treatment.

| Factor | Value | Evidence |
|---|---|---|
| data_sensitivity | 3 | verified |
| data_lifetime_years | 10 | verified |
| crypto_dependency | 3 | reported |
| *(all other factors)* | *(unanswered)* | — |

**Output (verbatim from the module):**

| Score | Value | Band | Basis | Confidence |
|---|---|---|---|---|
| A — Cryptographic quantum exposure | *insufficient data* | — | insufficient data | — |
| B — Data confidentiality urgency | 57.5 | High | evidence-based | 1.00 |
| C — Migration readiness | *insufficient data* | — | insufficient data | — |
| D — Migration complexity | *insufficient data* | — | insufficient data | — |
| E — Third-party dependency risk | *insufficient data* | — | insufficient data | — |
| F — Overall PQC transition priority | *insufficient data* | — | insufficient data | — |

Harvest window: **unknown** (lead time not answered). Overall
confidence 1.00; limiting score B.

**Reading.** A is `None` even though crypto_dependency (weight 0.45)
was answered, because 0.45 < 0.50 — the 50% answered-weight rule.
B computes (0.70 of its weight answered: sensitivity + lifetime,
harvest exposure missing and its weight renormalised away) at 57.5,
High, evidence-based. F is `None` because only B of its three
components is available (0.40 < 0.50). The overall confidence of
1.00 is *not* a claim that the assessment is complete — it is the
mean confidence of the scores that could be computed, of which there
is exactly one. This is why the output always names missing inputs
alongside any number: a High B with five `insufficient data` scores
is a prompt to answer the missing questions, not a result to act on.

## Reproducing these examples

From the package root:

```python
from pqc.risk_models import pqc_risk as r
r.score_system({...})   # assessment dict as tabulated above
```

The module's `__main__` block (`python3 pqc/risk_models/pqc_risk.py`)
runs a separate synthetic smoke-check assessment.
