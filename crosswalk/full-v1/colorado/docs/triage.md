# Triage — does Colorado SB 26-189 apply to you?

> **NOT YET ATTORNEY-REVIEWED.** This is a public crosswalk, not legal advice.
> **Last verified:** 4 December 2026. **Next check:** 18 February 2027.

Start here. Each requirement below gives a screening result, who it
covers, the questions to ask yourself, key dates, and the ISO/IEC 42001 mapped items that partly help. The data behind every line is in
[data/co_requirements.csv](../data/co_requirements.csv) and
[data/co_mappings.csv](../data/co_mappings.csv).

A "Partial" mapped item helps with part of a requirement and leaves a gap; a
"None" mapped item does not help at all. No single ISO/IEC 42001 mapped item fully satisfies a Colorado
requirement on its own.

**Read the status warning first.** SB 26-189 is signed and takes effect
1 January 2027, but two things are unresolved as of 1 December 2026: the
Attorney General's implementing rules (4 CCR 904-6) were adopted
19 November 2026 but are NOT final (filing pending, eDocket 2026-00360),
and enforcement is STAYED in X. AI LLC v. Weiser. The duties in this
section are the statute's duties as written; the rules may change how
they apply in practice, and no enforcement can start until the stay lifts.
See [open items](#open-items).

---

## CO-SB26189-1701 — Definitions and scope (CRS §6-1-1701)

**Screening result:** This is the coverage test, not a duty. Apply it
first: if you are not a developer or deployer of a covered ADMT used to
materially influence a consequential decision in one of seven domains,
nothing else in this section binds you.

**Who it covers:** Developers and deployers of "covered ADMT" — ADMT used
to materially influence a consequential decision. A consequential decision
concerns a consumer's access to, eligibility for, selection for or
compensation for education, employment, residential real estate in
Colorado, a financial or lending service, insurance, health-care services,
or essential government services and public benefits — or differentiated
price, cost sharing, compensation or other material terms reasonably likely
to materially limit, delay, effectively deny or otherwise fundamentally
alter that access. "Consumer" includes employees and Colorado-resident job
applicants. Excluded: low-stakes or routine decisions, advertising,
marketing, search and content moderation, summarisation-only tools, and
the listed baseline technologies (anti-malware, calculators, databases,
firewalls, spell-checking, non-ML spreadsheets, web hosting, and others).

**Questions to ask yourself:**
- Does our technology process personal data and use computation to
  generate predictions, recommendations, classifications, rankings, scores
  or other output used to make, guide or assist a decision about an
  individual?
- Is that output a non-de minimis factor that affects the outcome of a
  decision in one of the seven covered domains?
- Are we a developer (we make a covered ADMT commercially available, or
  intentionally and substantially modify an ADMT so it becomes one) or a
  deployer (we deploy one) — or both?
- Does an exclusion apply — a summarisation-only tool, a general-purpose
  language model not configured or marketed for consequential decisions and
  covered by an acceptable use policy prohibiting such use, or a routine
  or low-stakes use?

**Key dates:** Definitions take effect with the act, 1 January 2027. The
Attorney General may adopt rules clarifying "materially influence" with
presumptions, illustrative examples and objective indicators
(§6-1-1706(5)(b)); the adopted rules are not final (CO-U-01).

**ISO/IEC 42001 items that help (2):** 4.3, A.4.2. They help with applying the
coverage test and inventorying which systems are covered ADMT; neither
imposes the test itself.

---

## CO-SB26189-1702 — Developer documentation to deployers (CRS §6-1-1702)

**Screening result:** Likely applies if you develop, sell, lease, license
or otherwise make commercially available a covered ADMT, or intentionally
and substantially modify an ADMT so it becomes one.

**Who it covers:** Developers of covered ADMT — a person doing business in
Colorado. Excluded: research-only developers (ADMT not used in a
consequential decision in the research), internal-only developers (use and
development by affiliates and commercial support functions, not made
available to another person for use in a consequential decision), a
preceding developer whose ADMT an unaffiliated person modifies, and a
component maker whose component is integrated without actual knowledge.
The disclosure duties apply only where the ADMT was marketed, advertised,
configured, contracted, sold or licensed to be used to materially influence
a consequential decision.

**Questions to ask yourself:**
- For each covered ADMT we make available, do we give each deployer the
  five-item package: intended uses and known harmful or inappropriate uses;
  training-data categories (to the extent known); known limitations,
  risks and non-use circumstances; instructions for appropriate use,
  monitoring and meaningful human review; and the information the deployer
  needs to comply with §6-1-1704?
- Is the package in a form a deployer can reasonably understand, and do we
  notify the deployer when we withhold trade-secret or legally protected
  information?
- Do we notify each deployer of material updates, intentional and
  substantial modifications, and changes to intended use, limitations or
  risk mitigation within a reasonable time — and if we use public release
  notes, do we give direct notice of the release to each deployer?
- Are we keeping the compliance records (version identifiers, changelogs,
  material-update documentation and notices) for at least three years
  after creation?

**Key dates:** Duties apply on and after 1 January 2027. Three-year
retention runs from creation of the record.

**ISO/IEC 42001 items that help (13):** 7.5.1, 7.5.3, A.6.2.3, A.6.2.5, A.6.2.7,
A.7.2, A.7.3, A.7.5, A.8.2, A.8.5, A.9.4, A.10.2, A.10.4. They help with
documenting the system, its data and its intended use, and with telling
the deployer about it; none of them produces the five-item package the
statute prescribes, and none of them is the three-year retention duty.

---

## CO-SB26189-1703 — Deployer record keeping (CRS §6-1-1703)

**Screening result:** Applies if you deploy a covered ADMT.

**Who it covers:** Deployers of covered ADMT — a person doing business in
Colorado that deploys one.

**Questions to ask yourself:**
- Are we keeping, for at least three years after the date of each
  consequential decision, the records reasonably necessary to demonstrate
  compliance with part 17 — including version identifiers, changelogs and
  documentation of material mitigation changes?
- Does our retention clock run from the decision date (not the record
  creation date, which is the developer's clock under §6-1-1702(4))?

**Key dates:** Duties apply on and after 1 January 2027. Three-year
retention runs from the date of the consequential decision.

**ISO/IEC 42001 items that help (4):** 7.5.1, 7.5.3, 9.1, A.6.2.8. They help
with keeping and controlling the records; none of them sets the three-year
retention duty or the compliance-demonstration standard.

---

## CO-SB26189-1704 — Deployer disclosures: pre-use notice and post-adverse-outcome disclosure (CRS §6-1-1704)

**Screening result:** Applies if you deploy a covered ADMT to materially
influence a consequential decision. The 30-day disclosure applies only
where the decision results in an adverse outcome for the consumer.

**Who it covers:** Deployers of covered ADMT. Creditors that give a
federal Equal Credit Opportunity Act / Regulation B notice (and, where
applicable, a Fair Credit Reporting Act notice) that also satisfies this
section need not give a separate or duplicative notice. FERPA-subject
deployers satisfy the education-decision duties through FERPA-consistent
processes. Insurers subject to §10-3-1104.9 are deemed in compliance for
insurance practice (§6-1-1708(1)); HIPAA covered entities and their
business associates are outside §§6-1-1701–6-1-1706 except for employment
decisions (§6-1-1708(3)).

**Questions to ask yourself:**
- Before we use a covered ADMT, do we give the consumer a clear and
  conspicuous notice that we used or will use one, with instructions on
  how to get more information — or maintain a prominent public notice
  reasonably accessible at points of consumer interaction?
- When a covered ADMT materially influences a decision with an adverse
  outcome, do we provide within 30 days a plain-language description of
  the decision and the ADMT's role, a simple process to request more
  information (system name, version, developer, personal-data types,
  categories and sources), and an explanation of the §6-1-1705 rights?
- Are our notices accessible to consumers with disabilities and consumers
  with limited English proficiency?
- Are we tracking the Attorney General rules that will clarify the
  post-adverse-outcome disclosure content? They are adopted but NOT final
  (CO-U-01) — the content may change.

**Key dates:** Duties apply on and after 1 January 2027. 30 days after
the decision for the adverse-outcome disclosure. The AG rulemaking
direction (§6-1-1704(4)) took effect upon passage, 14 May 2026; the rules
were adopted 19 November 2026 and are not final.

**ISO/IEC 42001 items that help (6):** A.7.5, A.8.2, A.8.3, A.8.4, A.8.5, A.9.4.
They help with telling the consumer what the system did and what data it
used; none of them is the pre-use notice or the 30-day disclosure the
statute requires, and none of them tracks the pending rules.

---

## CO-SB26189-1705 — Consumer rights: data correction and meaningful human review (CRS §6-1-1705)

**Screening result:** Applies if you deploy a covered ADMT and a consumer
experiences an adverse outcome from a consequential decision it materially
influenced.

**Who it covers:** Deployers of covered ADMT. FERPA-subject deployers
comply for education decisions through existing student-record inspection,
review and amendment procedures and district complaint or appeal
processes, if they offer a reasonable mechanism to request correction and
reconsideration.

**Questions to ask yourself:**
- When a consumer asks after an adverse outcome, do we give instructions
  for requesting personal data and correcting factually incorrect or
  materially inaccurate personal data used in the decision, consistent
  with §6-1-1306?
- Do we offer an opportunity for meaningful human review and
  reconsideration — review by a designated, trained individual with
  authority to approve, modify or override, who considers relevant primary
  evidence, does not default to the system output, and has access to the
  output's intended use, limitations, inputs and principal factors?
- Do we know the limits: correction is not required for opinions,
  predictions, scores or protected evaluations, and human review is owed
  only to the extent commercially reasonable?
- Is there a deadline for our response? No deadline is stated in the
  statute — and the Attorney General rules that would clarify and
  implement this section are adopted but NOT final (CO-U-01).

**Key dates:** Duties apply on and after 1 January 2027. No response
deadline is stated. The AG rulemaking direction (§6-1-1705(3)) took effect
upon passage, 14 May 2026; the rules were adopted 19 November 2026 and
are not final.

**ISO/IEC 42001 items that help (9):** 5.3, 7.5.3, 10.2, A.7.4, A.7.5, A.8.2,
A.8.3, A.9.2, A.9.4. They help with the reviewer role, the correction
process and the human-review step; none of them is the consumer-rights
regime the statute requires, and none of them supplies the missing
response deadline.

---

## CO-SB26189-1706 — Enforcement: Attorney General only, cure period, no private right of action (CRS §6-1-1706)

**Screening result:** This is the enforcement consequence, not a duty you
perform. It matters because it sets who can act, the cure period, and the
fact that enforcement is currently stayed.

**Who it covers:** The Attorney General enforces part 17 exclusively
through the Colorado Consumer Protection Act; developers and deployers are
the subjects of enforcement. There is no new private right of action.
Existing rights under state or federal law (including the Colorado
Anti-Discrimination Act, the CCPA and product liability law) are preserved.

**Questions to ask yourself:**
- If the Attorney General issues a notice of violation where a cure is
  deemed possible, can we cure within 60 days?
- Do we know the cure period is unavailable for knowing or repeated
  violations, and that the cure provision is repealed on
  1 January 2030?
- Do we know enforcement is currently stayed (CO-U-02) — the Attorney
  General may not initiate enforcement, including investigations, for
  violations occurring on or before 14 days after the court rules on xAI's
  forthcoming preliminary-injunction motion?

**Key dates:** Enforcement from 1 January 2027, subject to the stay.
60-day cure (repealed 1 January 2030). First Attorney General enforcement
report in January 2028. The AG's general rulemaking authority took effect
upon passage, 14 May 2026. Civil penalty: up to $20,000 per violation
under CRS §6-1-112(1)(a), each consumer or transaction a separate
violation — read via a Justia mirror, not a direct codified read (CO-U-03).

**ISO/IEC 42001 items that help (0):** None. Enforcement is a regulator's action,
not a management-system control. The three mappings on this requirement
(9.1, 10.1, 10.2) are all None.

---

## Not mapped: §6-1-1707 and §6-1-1708

- **§6-1-1707 (liability, fault allocation, indemnification ban).** A
  developer or deployer may be held liable in an action alleging unlawful
  discrimination under state anti-discrimination law arising from a
  consequential decision materially influenced by a covered ADMT; fault is
  allocated by relative fault; there is no joint and several liability
  beyond existing law; a developer is liable only to the extent its covered
  ADMT was used as intended, documented, marketed, advertised, configured
  or contracted and materially influenced the decision; and contract terms
  indemnifying a party for its own discrimination liability are contrary to
  public policy and void. This is a liability rule for litigation, not an
  operational duty — no ISO control maps to it, so it has no requirement
  row. Note for developers: §6-1-1707(6)–(7) ties the liability shield to
  compliance with §6-1-1702.
- **§6-1-1708 (compliance with other legal obligations).** Insurers
  subject to §10-3-1104.9 are deemed in compliance for insurance practice
  (but the part still applies to insurer employment decisions); HIPAA
  covered entities and their business associates are outside
  §§6-1-1701–6-1-1706 except for employment decisions (with a general
  patient notice of advanced technologies and a financial-assistance
  disclosure duty); FDA-regulated medical devices and related R&D are
  outside the part; and nothing requires disclosure of protected health
  information or nonpublic personal information in violation of federal
  law. These are scope carve-outs, not duties.

## HB 26-1263 — Chatbot Safety Act (out of scope for this section)

A separate act, signed 29 May 2026 (act effective 12 August 2026; operator duties begin 1 January 2027), covering
operators of conversational AI services: age estimation, disclosure that
the user is interacting with AI, safeguards for teen users, suicide and
self-harm response protocols, a ban on representing chatbot outputs as
equivalent to licensed professional services, and an annual report to the
Attorney General. It shares the AG rulemaking (4 CCR 904-6) with SB 26-189
but is not part of SB 26-189 and is not mapped here.

---

## Open items

Five things are still unverified. They are listed here so the section
can be corrected in public. "What to check" is the exact step that would
close the item.

| ID | What is unverified | What to check |
|---|---|---|
| CO-U-01 | Attorney General rules (4 CCR 904-6) not final — adopted 19 Nov 2026; AG opinion requested 20 Nov 2026 under §24-4-103(8)(b); eDocket Tracking No. 2026-00360 "Filing pending" as checked 23 Nov 2026; no version published in the Code of Colorado Regulations, no effective date published. The rules would clarify post-adverse-outcome disclosure content (§6-1-1704(4)), consumer-rights implementation (§6-1-1705(3)) and "materially influence" presumptions (§6-1-1706(5)(b)). | Check the Secretary of State eDocket (Tracking No. 2026-00360) and coag.gov/ai for the AG opinion, filing and publication; re-map CO-SB26189-1701, CO-SB26189-1704 and CO-SB26189-1705 once the rules are final |
| CO-U-02 | Enforcement stay in X. AI LLC v. Weiser, No. 1:26-cv-01515 (D. Colo.) — 27 Apr 2026 minute order (ECF No. 24) bars the AG from initiating enforcement, including investigations, for violations occurring on or before 14 days after the court rules on xAI's forthcoming preliminary-injunction motion; xAI must file that motion within 28 days after 'final adoption' of the rules (the order's term; it does not define whether the 19 Nov 2026 adoption date or the publication date controls). Verified via secondary reporting only; whether any PI motion has been filed is unverified — the only recorded support for the docket position through the 16 Nov 2026 entry was a secondary source removed in this pass (see CO-U-05). | Open the CourtListener docket (https://www.courtlistener.com/docket/73171074/x-ai-llc-v-weiser/) and confirm the docket position; re-check after the rules are finally adopted. Dated watch (secondary reporting): if the 19 Nov 2026 adoption date counts as 'final adoption', the motion would be due 17 Dec 2026. |
| CO-U-03 | CCPA civil penalty figure — up to $20,000 per violation under CRS §6-1-112(1)(a) (which opens 'Except as provided in subsections (3) and (4)'), each consumer or transaction a separate violation — read via the Justia mirror of the 2025 CRS, not a direct codified read. Corroborated (not closed) by the Legislative Council Staff Final Fiscal Note (8 September 2026, LLS 26-0974), p. 5, which states the $20,000-per-violation figure; a direct codified read is still outstanding. | Read the official CRS text of §6-1-112 |
| CO-U-04 | Adopted rules text (4 CCR 904-6) not read — the text has not been read and the rules are not final, so no requirement rests on them | Read the adopted rules text on coag.gov once filed and published; re-map CO-SB26189-1701, CO-SB26189-1704 and CO-SB26189-1705 against the final text |
| CO-U-05 | Enforcement stay: the court order (27 Apr 2026 minute order, ECF No. 24) and the CourtListener docket have not been opened directly, so the 14-day bar, the 28-day PI-motion clock, and whether any PI motion has been filed still rest on secondary reporting only. The DOJ intervention was verified in Pass 4 (4 December 2026) from the United States' Complaint in Intervention (Doc. 12-2, filed 24 Apr 2026) on justice.gov. The Legislative Council Staff Final Fiscal Note (8 September 2026, LLS 26-0974) has been opened and cited: p. 5, 'Legal Proceedings', records the 27 April 2026 order barring enforcement of SB 24-205 or any legislation amending SB 24-205 until rulemaking completes and the court rules in X. AI LLC v. Weiser — confirming the order and its coverage of SB 26-189 as replacement legislation. The note does not record the 14-day bar, the 28-day PI-motion clock, or the DOJ intervention. Verified in Pass 4 (4 December 2026): the DOJ intervention — the United States' Complaint in Intervention (Doc. 12-2, filed 24 Apr 2026) is published on justice.gov; the 14-day bar, the 28-day PI-motion clock, and whether any PI motion has been filed remain open. | Open the CourtListener docket (https://www.courtlistener.com/docket/73171074/x-ai-llc-v-weiser/) and confirm the 14-day bar, the 28-day PI-motion clock, and whether any PI motion has been filed. (The DOJ intervention was verified in Pass 4, 4 December 2026; see the 'What is open' cell.) Dated watch (secondary reporting): if the 19 Nov 2026 adoption date counts as 'final adoption', xAI's PI motion would be due 17 Dec 2026. Fiscal note done: Legislative Council Staff, Final Fiscal Note for SB 26-189 (8 September 2026, LLS 26-0974), https://leg.colorado.gov/bill_files/117715/download — p. 5, 'Legal Proceedings', confirms the 27 April 2026 order and its coverage of SB 26-189 as replacement legislation |

## Closed

No items closed yet. This is the first pass on Colorado.

---

## Notes on the verification behind this triage

- **SB 26-189, signed act:** the 24-page signed act (Session Laws
  ch. 131) was read in full on leg.colorado.gov, 1 December 2026. All six
  requirements rest on that read.
- **SB 24-205 repeal:** SB 26-189 §1 repeals and reenacts part 17 of
  article 1 of title 6. SB 24-205 never took effect — its effective date
  had been delayed to 30 June 2026 (SB 25B-004). The 2024 act's duty of
  reasonable care, risk management programme, impact assessments and AG
  disclosure duties are gone; do not map them.
- **Section 5(2) cross-reference quirk:** the act provides that
  §§6-1-1704(4), 6-1-1705(3) and 6-1-1706(6) took effect upon passage,
  but the rulemaking authority itself sits in §6-1-1706(5) as printed —
  the §5(2) reference to §6-1-1706(6) does not match the printed
  numbering. Flagged for an attorney; it does not change any duty.
- **AG rules, adopted vs final:** adoption on 19 November 2026 is not
  the last step. Under §24-4-103 the Department requested a formal AG
  opinion; on receipt, the rules and the opinion are filed with the
  Secretary of State and become final 20 days after publication. Until
  then nothing in 4 CCR 904-6 binds anyone.
- **Stay scope:** the 27 April 2026 order covers SB 26-189 as replacement legislation — confirmed by the Legislative Council Staff Final Fiscal Note (8 September 2026, LLS 26-0974), p. 5, 'Legal Proceedings', which records the order barring enforcement of SB 24-205 or any legislation amending SB 24-205 until rulemaking completes and the court rules in X. AI LLC v. Weiser. The bar is defined by when
  the alleged violation occurred, not by when the state might act, and it
  covers investigations as well as enforcement actions.
