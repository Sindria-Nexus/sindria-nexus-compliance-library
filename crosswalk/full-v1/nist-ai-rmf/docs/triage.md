# Triage — which NIST AI RMF function applies to you?

> **NOT YET ATTORNEY-REVIEWED.** This is a public crosswalk, not legal advice.
> **Last verified:** 1 December 2026. **Next check:** 18 February 2027.

Start here. Each function below gives what it covers, who it is for, the
questions to ask yourself, and the ISO/IEC 42001 mapped items that partly help. The data behind every line is in
[data/nist_requirements.csv](../data/nist_requirements.csv) and
[data/nist_mappings.csv](../data/nist_mappings.csv).

A "Partial" mapped item helps with part of a requirement and leaves a gap; a
"None" mapped item does not help at all. No single ISO/IEC 42001 mapped item fully satisfies an AI RMF
requirement on its own.

The AI RMF is **voluntary guidance**, not law. Nothing in this section
states a legal duty, and no function "applies" to you in the way a
statute applies. What follows is a screening guide: which function covers
the work you are already doing with AI, and where an ISO 42001 control
helps you do it.

---

## GOVERN — culture, structures, and processes for AI risk management

**What it covers:** Policies, processes, and practices for AI risk
management across the organization; accountability structures; workforce
diversity and human-AI oversight roles; a safety-first culture that
documents and communicates AI risk; engagement with relevant AI actors;
and third-party AI risk. 12 requirements, from 19 subcategories.

**Who it is for:** Any organization that designs, develops, deploys, uses,
or evaluates an AI system — GOVERN is the function that has to exist
before the other three can work. If nobody owns AI risk in your
organization, start here.

**Questions to ask yourself:**
- Is there a documented AI policy, and does it carry the seven
  trustworthy AI characteristics (valid and reliable; safe; secure and
  resilient; accountable and transparent; explainable and interpretable;
  privacy-enhanced; fair with harmful bias managed)?
- Who takes responsibility for decisions about AI risk — and is that
  written down, with executive ownership?
- Do we keep an inventory of our AI systems, and do we have a safe way
  to retire one?
- Do we hear from people outside the team that built the system — and
  does what they tell us change the design?

**Key dates:** AI RMF 1.0 published 26 January 2023. No duty takes effect
on any date — the framework is voluntary. NIST states AI RMF 1.0 is being
revised as part of the White House AI Action Plan; we found no revised version as of 1 December 2026 (N-02).

**ISO/IEC 42001 items that help (33):** 4.1, 4.2, 4.3, 4.4, 5.1, 5.2, 5.3, 6.1.1,
6.1.2, 6.1.4, 7.2, 7.3, 7.4, 9.1, 9.3.1, 10.1, A.2.2, A.2.3, A.2.4,
A.3.2, A.4.2, A.4.5, A.4.6, A.6.1.2, A.6.2.4, A.6.2.5, A.6.2.6, A.8.4,
A.8.5, A.9.2, A.9.4. They help with policy, roles, training, and
communication; none of them is the governance culture itself — an AI
policy is not a safety-first mindset, and a role matrix is not executive
ownership of AI risk decisions.

---

## MAP — the context, purposes, and risks of an AI system are established

**What it covers:** Intended purposes, users, and deployment settings;
mission, business value, and interdisciplinary context; risk tolerance;
system requirements and socio-technical design; categorization of the AI
system, its knowledge limits, and the integrity of its evaluation;
benefits and costs; application scope, operator proficiency, and human
oversight; component and third-party risk mapping; and impact
characterization with engagement. 9 requirements, from 18 subcategories.

**Who it is for:** Anyone deciding whether to build, buy, or deploy an AI
system — and anyone re-examining a system already in use. MAP is the
go/no-go function's evidence base: without context, risk management is
guesswork.

**Questions to ask yourself:**
- Can we write down, for each AI system, what it is for, who uses it,
  where it will run, and what could go wrong — including the assumptions
  we are making?
- Have we set a risk tolerance, in writing, that the rest of the work is
  measured against?
- Do we know the system's knowledge limits, and what happens when it is
  used beyond them?
- Have we weighed the benefits against the costs — including non-monetary
  costs of errors — and set the application's scope accordingly?

**Key dates:** AI RMF 1.0 published 26 January 2023. No duty takes effect
on any date — the framework is voluntary.

**ISO/IEC 42001 items that help (27):** 4.1, 4.2, 6.1.2, 6.1.3, 6.1.4, 6.2, 7.2,
8.2, 8.4, 9.3.2, A.4.3, A.5.2, A.5.3, A.5.4, A.5.5, A.6.1.3, A.6.2.2,
A.6.2.3, A.6.2.4, A.7.2, A.7.5, A.7.6, A.9.2, A.9.3, A.9.4, A.10.3,
A.10.4. They help with context, requirements, and impact assessment; none
of them produces the per-system documented context the MAP function
requires — an organizational context analysis is not a system context,
and an impact assessment is not a likelihood-and-magnitude
characterization.

---

## MEASURE — AI risks are analysed, assessed, benchmarked, and tracked

**What it covers:** Measurement approaches and metrics, and keeping them
honest; independent and external assessment; TEVV documentation and
performance measurement; production monitoring and validity/reliability;
evaluation of safety, security and resilience, transparency and
accountability, explainability, privacy, fairness and bias, environmental
impact, and TEVV effectiveness; risk tracking over time with feedback and
appeal processes; and measurement feedback and validation against the
deployment context. 11 requirements, from 22 subcategories.

**Who it is for:** Anyone testing an AI system before deployment or
watching one in operation — and anyone who has to show that a system is
safe, fair, or reliable rather than assert it.

**Questions to ask yourself:**
- Did we choose what to measure starting with the most significant
  risks — and write down what we will not or cannot measure?
- Who assesses the system: the team that built it, or someone
  independent — and do affected communities get consulted?
- Is the system demonstrated valid and reliable for conditions like the
  deployment setting, with its generalizability limits documented?
- Can an end user report a problem and appeal an outcome — and does that
  feed back into our evaluation metrics?

**Key dates:** AI RMF 1.0 published 26 January 2023. No duty takes effect
on any date — the framework is voluntary.

**ISO/IEC 42001 items that help (23):** 6.1.2, 7.2, 8.2, 9.1, 9.2, 9.3.2, 10.1,
A.2.3, A.3.3, A.4.4, A.4.5, A.5.4, A.5.5, A.6.2.3, A.6.2.4, A.6.2.6,
A.6.2.7, A.6.2.8, A.7.2, A.7.4, A.8.2, A.8.3, A.8.5. They help with
verification and validation, monitoring, and documentation; none of them
is the evaluation itself — V&V criteria are not a safety evaluation with
a fail-safe demonstration, and an internal audit is not independent
assessment.

---

## MANAGE — AI risks are prioritised and acted on

**What it covers:** Go/no-go determinations, risk prioritization and
treatment, and residual risk; resources and non-AI alternatives;
response to unknown risks and deactivation of misbehaving systems;
third-party and pre-trained-model monitoring; and post-deployment
monitoring plans, continual improvement, and incident communication.
5 requirements, from 13 subcategories.

**Who it is for:** Anyone running an AI system in production — and anyone
who has to decide what to do when a risk materialises, a new one appears,
or a system stops behaving as intended.

**Questions to ask yourself:**
- Have we decided, in writing, whether the system should proceed — and
  what risk remains after treatment, including for downstream acquirers
  and end users?
- If a previously unknown risk appears, is there a procedure to respond
  and recover — and can we supersede, disengage, or deactivate the
  system?
- Are third-party components and pre-trained models monitored in
  operation, not just checked at onboarding?
- When an incident or error happens, who is told — including affected
  communities — and is the recovery tracked and documented?

**Key dates:** AI RMF 1.0 published 26 January 2023. No duty takes effect
on any date — the framework is voluntary.

**ISO/IEC 42001 items that help (12):** 6.1.2, 6.1.3, 6.3, 7.1, 8.1, 8.3, 10.1,
10.2, A.6.2.6, A.7.3, A.8.4, A.10.3. They help with risk treatment,
operation, and corrective action; none of them is the risk response
itself — a treatment plan is not a prioritization by impact, likelihood,
and resources, and corrective action on a nonconformity is not a response
to a previously unknown AI risk.

---

## The Generative AI Profile is out of scope

NIST-AI-600-1, the Generative AI Profile (July 2024), proposes actions for
generative-AI risk management aligned to the AI RMF Core. It is a
companion profile, not part of AI RMF 1.0, and it is not mapped in this
section. If you work with generative AI, read the profile alongside this
section — but do not treat anything in it as a requirement here. Whether
it belongs in a later version is an open decision for the expert reviewer.

---

## Open items

One thing is still unverified. It is listed here so the section can
be corrected in public. "What to check" is the exact step that would
close the item.

| ID | What is unverified | What to check |
|---|---|---|
| N-02 | Whether a revised AI RMF has been published. NIST states AI RMF 1.0 "is being revised as part of the White House AI Action Plan" (nist.gov, checked 1 Dec 2026). No revised version, draft, or publication date was found. A revision changes the requirement text itself. | Re-check the NIST AI RMF page (nist.gov/itl/ai-risk-management-framework) at the next check (18 February 2027); if a revision is published, run a new pass over the changed subcategories rather than a spot-check. |

## Closed

None yet — this is the first build of the NIST section. Items close here
as they are verified, with the date.
