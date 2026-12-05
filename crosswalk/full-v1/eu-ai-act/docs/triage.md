# Triage — EU AI Act

> **NOT YET ATTORNEY-REVIEWED.** This is a public crosswalk, not legal advice.
> **Last verified:** 1 December 2026. **Next check:** 18 February 2027.

## At a glance

18 requirements (Regulation (EU) 2024/1689 as amended by Regulation (EU)
2026/1744), mapped to ISO/IEC 42001 mapped items in 70 mappings: 65 Partial, 5 None, 0
Full. The 70 mappings use 47 distinct mapped items (17 Clause 4–10 requirements + 30 Annex A controls). Confidence: 0 High, 70 Medium. 3 requirements are in effect now;
15 are phased. The bulk of the duties — the high-risk obligations in
Chapter III — applies from 2 Dec 2027 (Annex III systems) and 2 Aug 2028
(Annex I systems).

## Key dates

- 2 Feb 2025 — Chapters I–II apply (incl. Art. 4 AI literacy). Art. 5
  prohibitions apply from 2 Feb 2025 except the new points (ba)/(bb) and
  Art. 5(1a)/(1b), which apply from 2 Dec 2026.
- 2 Aug 2025 — Chapter V applies (general-purpose AI models).
- 2 Aug 2026 — The Regulation generally applies (incl. Art. 50
  transparency). Providers of systems placed on the market before
  2 Aug 2026 must comply with Art. 50(2) by 2 Dec 2026 (Art. 111(4)).
  GPAI models placed on the market before 2 Aug 2025 must comply by
  2 Aug 2027 (Art. 111(3)).
- 2 Dec 2026 — New Art. 5 prohibitions apply from this date: non-consensual
  intimate deepfakes (ba) and AI-generated CSAM (bb), with the Art. 5(1a)
  intended-purpose / reasonably-foreseeable-and-reproducible-outcome test.
  Providers of systems placed on the market before 2 August 2026 must comply with the Art. 50(2) marking duty by 2 December 2026 (Art. 111(4)); Art. 50 itself applies from 2 August 2026.
- 2 Dec 2027 — Chapter III, Sections 1–3 apply for Art. 6(2) /
  Annex III systems: the high-risk duties (Arts. 9–15, 16–27, 72–73) take
  effect for those systems.
- 2 Aug 2028 — Chapter III, Sections 1–3 apply for Art. 6(1) /
  Annex I systems.

## Fines (Art. 99)

- Breaches of the Art. 5 prohibitions: up to €35 million or 7% of total
  worldwide annual turnover, whichever is higher (Art. 99(4)).
- Breaches of Arts. 16, 22, 23, 24, 26, 50 and related duties: up to
  €15 million or 3% (Art. 99(5)). The same €15 million / 3% tier applies
  to Art. 16(1)(a)-(g) breaches and to failures under Art. 50.
- Supplying incorrect, incomplete or misleading information to
  authorities: up to €7.5 million or 1% (Art. 99(6)).
- GPAI providers (Art. 101): up to 3% of worldwide annual turnover or
  €15 million, whichever is higher, for breaches of Arts. 53 and 54.

## Presumption of conformity (Arts. 40–42)

- Conformity is presumed where a high-risk system complies with a
  harmonised standard whose reference is published in the Official
  Journal (Art. 40). **ISO/IEC 42001 certification alone buys NO
  presumption of conformity** — it is not a harmonised standard.
- As of 1 December 2026, **EN 18286:2026** ("Artificial intelligence —
  Quality management system for EU AI Act regulatory purposes") is the
  only harmonised standard whose reference has been published
  (Commission Implementing Decision (EU) 2026/2274, 12 October 2026,
  published 14 October 2026). The presumption runs only to the Art. 17
  provisions covered in the standard's Annex ZA — the standard's text
  itself was not read (EU-U-02).
- The Commission states further harmonised standards are expected.
  Where a common specification is adopted under Art. 41, conformity
  with it also gives a presumption.
- Where the Annex III status is disputed, a voluntary certification
  body may certify conformity with the applicable Art. 43 criteria
  (Art. 43(2) third paragraph).

## Screening by duty

The 18 requirements grouped thematically. "ISO/IEC 42001 items that help" are
the Partial mappings for that row; the Gap column in each mapping states
what the mapped item leaves uncovered. A Partial is not a pass.

### 1. AI literacy — Art. 4

| | |
|---|---|
| Requirement | `EU-AIA-ART4` — Art. 4, AI literacy, in effect since 2 Feb 2025. Providers and deployers of AI systems must take measures to ensure, to their best extent, a sufficient level of AI literacy of their staff and other persons dealing with the operation and use of AI systems on their behalf, taking into account their technical knowledge, experience, education and training and the context the systems are to be used in, and the persons and groups on whom the systems are to be used. |
| Applies to | Providers and deployers of AI systems. |
| ISO/IEC 42001 items that help | 7.2 (Competence), 7.3 (Awareness), A.4.6 (Human resources). |
| The gap to mind | None of the controls is framed as a duty on the provider/deployer to ensure a sufficient level of AI literacy across all staff and other persons dealing with operation and use, scaled to the context and the affected persons. Training records prove delivery; they do not prove sufficiency. |

### 2. Prohibited practices — Art. 5

| | |
|---|---|
| Requirement | `EU-AIA-ART5` — Art. 5, prohibited AI practices. Eight prohibitions: manipulative techniques (Art. 5(1)(a)); exploiting vulnerabilities (b); social scoring (c); crime-risk inference (d); untargeted facial scraping (e); emotion inference in work and education (f); biometric categorisation from biometric data (g); real-time remote biometric identification in publicly accessible spaces for law enforcement (h), with narrowly drawn law-enforcement exceptions. New from 2 Dec 2026: non-consensual intimate deepfakes (ba) and AI-generated CSAM (bb), subject to the Art. 5(1a) intended-purpose / reasonably-foreseeable-and-reproducible-outcome test and the Art. 5(1b) carve-out. |
| Applies to | Anyone placing on the market, putting into service or using an AI system (prohibitions are actor-neutral). |
| ISO/IEC 42001 items that help | A.9.4 (Responsible use). None: 6.1.4 (AI system impact assessment), A.5.4 (AI system impact assessments), A.2.3 (Alignment with other organizational policies). |
| The gap to mind | ISO 42001 has no concept of a per-se prohibition. A risk assessment can surface a prohibited practice, but only a legal determination that a use falls inside Art. 5(1) — and, from 2 Dec 2026, inside (ba) or (bb) — answers it. The €35M/7% tier applies to breaches. |

### 3. High-risk classification — Art. 6

| | |
|---|---|
| Requirement | `EU-AIA-ART6` — Art. 6 with Annexes I and III. An AI system is high-risk where it is a product (or safety component) covered by Annex I harmonisation legislation requiring third-party conformity assessment, or where it is intended to be used in one of the eight Annex III areas (biometrics; critical infrastructure; education and vocational training; employment, workers' management and access to self-employment; essential private services and essential public services and benefits; law enforcement; migration, asylum and border control; administration of justice and democratic processes). Art. 6(2a) exempts a system that does not pose a significant risk of harm (narrowing an intended purpose, not influencing decisions, preparatory tasks, or improving completed human activity) — unless it profiles natural persons. Art. 6(3) lets a provider consider a system not high-risk where it falls within the Art. 6(2a) criteria, with registration under Art. 49(2) where it considers the system not high-risk. |
| Applies to | Providers (and, via Art. 25, certain deployers/importers/distributors reclassified as providers). |
| ISO/IEC 42001 items that help | 4.1 (Understanding the organisation and its context), A.6.2.2 (AI system requirements and specification), 6.1.2 (AI risk assessment). |
| The gap to mind | Classification is a legal determination against Annexes I and III, not a risk score. The Art. 6(2a) exemption turns on "significant risk of harm" and the profiling carve-out — neither is a concept in ISO 42001. A misclassification removes the whole of Chapter III. |

### 4. Risk management system — Art. 9

| | |
|---|---|
| Requirement | `EU-AIA-ART9` — Art. 9. Providers of high-risk systems must establish, implement, document and maintain a risk management system (RMS) throughout the lifecycle, iterative, identifying and analysing known and reasonably foreseeable risks to health, safety and fundamental rights, evaluating and adopting risk management measures, testing (pre-market and, where appropriate, post-market), and considering risks from reasonably foreseeable misuse. The RMS must consider the interactions between the system and its environment. |
| Applies to | Providers of high-risk AI systems (Art. 6(2) / Annex III from 2 Dec 2027; Art. 6(1) / Annex I from 2 Aug 2028). |
| ISO/IEC 42001 items that help | 6.1.2 (AI risk assessment), 6.1.3 (AI risk treatment), 8.2 (AI risk assessment), 8.3 (AI system risk treatment). |
| The gap to mind | ISO 42001's risk process is organisation- and AI-system-oriented; Art. 9 is a lifecycle RMS tied to health, safety and fundamental rights, with pre-market and post-market testing and a specific duty to consider reasonably foreseeable misuse and environment interactions. |

### 5. Data and data governance — Arts. 10 and 4a

| | |
|---|---|
| Requirement | `EU-AIA-ART10` — Arts. 10 and 4a. Training, validation and testing data sets for high-risk systems must be subject to data governance practices appropriate for the intended purpose (design choices, data collection processes, examination for bias, data preparation, assumptions, evaluation, and measures to detect and mitigate bias). Art. 4a (inserted by the Digital Omnibus) supplies the legal basis for processing special categories of personal data for bias detection and correction. Former Art. 10(5) was deleted by the Omnibus — do not rely on pre-Omnibus summaries of it. |
| Applies to | Providers of high-risk AI systems. |
| ISO/IEC 42001 items that help | A.7.2 (Data for development and use of AI systems), A.7.4 (Data quality), A.7.5 (Data provenance), A.7.6 (Data preparation), A.5.4 (AI system impact assessments). |
| The gap to mind | The controls cover data quality and provenance; the Act additionally requires bias examination and mitigation across the data lifecycle and a lawful basis for processing special-category data under Art. 4a. |

### 6. Technical documentation — Arts. 11 and 18

| | |
|---|---|
| Requirement | `EU-AIA-ART11` — Arts. 11 and 18 with Annex IV. Providers of high-risk systems must draw up technical documentation in accordance with Annex IV before placing on the market or putting into service, and keep it (and the documentation referred to in Art. 17(1)) available to national competent authorities for 10 years after the system is placed on the market or put into service. Art. 11(1) requires a simplified form for SMEs, start-ups and small mid-caps (Commission to establish — see EU-U-05). |
| Applies to | Providers of high-risk AI systems. |
| ISO/IEC 42001 items that help | A.6.2.7 (AI system documentation), 7.5.1 (Documented information — general), 7.5.3 (Control of documented information), A.6.2.3 (AI system design and development). None: A.4.4 (Tooling resources). |
| The gap to mind | Annex IV prescribes the documentation's content (system description, data, design, testing, monitoring, human oversight, and more). ISO 42001 requires documented information; it does not prescribe Annex IV's contents, and the 10-year keeping duty has no ISO equivalent. |

### 7. Record-keeping: automatic logs — Arts. 12 and 19

| | |
|---|---|
| Requirement | `EU-AIA-ART12` — Arts. 12 and 19. High-risk systems must automatically record events (logs) while operating, to a standard appropriate to the intended purpose, enabling traceability. Providers must keep logs under their control for at least 6 months; deployers must keep logs under their control for at least 6 months (Art. 26(6)). |
| Applies to | Providers and deployers of high-risk AI systems. |
| ISO/IEC 42001 items that help | A.6.2.8 (AI system logging), A.6.2.6 (AI system operation and monitoring), 7.5.3 (Control of documented information). |
| The gap to mind | The Act fixes the log content (events relevant to traceability, and the Art. 12(2) list) and the 6-month retention floor. A.6.2.8 covers logging as a control; the floor and the traceability standard are statutory. |

### 8. Transparency to deployers — Art. 13

| | |
|---|---|
| Requirement | `EU-AIA-ART13` — Art. 13. Providers of high-risk systems must design them so their operation is sufficiently transparent to enable deployers to interpret the system's output and use it appropriately, and must provide instructions for use containing the Art. 13(3) information (intended purpose, accuracy/robustness/cybersecurity levels, circumstances that may affect performance, human oversight measures, input data specifications, and more). |
| Applies to | Providers of high-risk AI systems. |
| ISO/IEC 42001 items that help | A.8.2 (AI system user information), A.8.5 (AI system communication), A.6.2.2 (AI system requirements and specification). |
| The gap to mind | The Act prescribes the instructions-for-use contents and ties transparency to the deployer's ability to interpret output. A.8.2/A.8.5 cover user information and communication generally; neither prescribes the Art. 13(3) list. |

### 9. Human oversight — Art. 14

| | |
|---|---|
| Requirement | `EU-AIA-ART14` — Art. 14. High-risk systems must be designed and developed so they can be effectively overseen by natural persons while in use, with human oversight measures (including human-machine interface tools) that enable the overseer to understand capabilities and limitations, monitor operation, detect anomalies, and intervene or interrupt. For biometric identification systems, the Art. 14(5) two-person verification rule applies. |
| Applies to | Providers of high-risk AI systems. |
| ISO/IEC 42001 items that help | A.9.2 (Processes for responsible use of AI systems), 5.3 (Organisational roles, responsibilities and authorities), A.6.2.5 (AI system deployment). |
| The gap to mind | Art. 14 requires oversight measures designed into the system (interface tools, intervention capability) and, for biometric identification, two-person verification. A.9.2 is the closest control; the design-in and two-person requirements are statutory. |

### 10. Accuracy, robustness and cybersecurity — Art. 15

| | |
|---|---|
| Requirement | `EU-AIA-ART15` — Art. 15. High-risk systems must achieve an appropriate level of accuracy, robustness and cybersecurity, and perform consistently in those respects throughout their lifecycle. Accuracy levels and metrics must be declared in the instructions for use. Robustness includes resilience to errors, faults and inconsistencies; cybersecurity includes resilience to attempts to alter use, behaviour, outputs or performance by third parties exploiting vulnerabilities. Art. 42(2)–(3) gives a presumption/deeming route for the cybersecurity requirement via Regulation (EU) 2019/881 schemes and Regulation (EU) 2024/2847. |
| Applies to | Providers of high-risk AI systems. |
| ISO/IEC 42001 items that help | A.6.2.4 (AI system verification and validation — performance), A.4.5 (System and computing resources), A.6.2.6 (AI system operation and monitoring). |
| The gap to mind | The Act sets the outcome (appropriate levels, consistent throughout the lifecycle, declared metrics) and the cybersecurity resilience duty. The controls cover verification and validation; they do not set the levels or the resilience standard. |

### 11. Provider obligations and QMS — Arts. 16–17

| | |
|---|---|
| Requirement | `EU-AIA-ART17` — Arts. 16 and 17. Providers of high-risk systems must comply with the Art. 16 obligations (including ensuring the system meets the Section 2 requirements, having a QMS under Art. 17, drawing up technical documentation, keeping logs, taking corrective action, cooperating with authorities, and registering the system) and must establish, implement, document and maintain a quality management system covering the Art. 17(1) aspects (regulatory compliance strategy, design control, data management, risk management, post-market monitoring, incident reporting, communication, record keeping, resource management, and accountability). |
| Applies to | Providers of high-risk AI systems (and, via Art. 25, certain deployers/importers/distributors reclassified as providers). |
| ISO/IEC 42001 items that help | 4.4 (AI management system), A.2.2 (AI policy — objectives), 9.2 (Internal audit), A.3.2 (AI roles and responsibilities), 6.1.2 (AI risk assessment), 6.1.3 (AI risk treatment), 8.2 (AI risk assessment), 8.3 (AI system risk treatment), 9.1 (Monitoring, measurement, analysis and evaluation), A.6.2.6 (AI system operation and monitoring), 10.1 (Continual improvement), A.8.4 (AI system incident management), A.6.2.2 (AI system requirements and specification), A.6.2.3 (AI system design and development), A.6.2.4 (AI system verification and validation), A.7.2 (Data for development and use of AI systems), A.7.3 (Acquisition of data), A.7.4 (Data quality), A.7.6 (Data preparation), A.8.3 (External reporting), A.8.5 (AI system communication), 7.5.1 (Documented information — general), 7.5.3 (Control of documented information), 5.3 (Organisational roles, responsibilities and authorities). None: A.7.5 (Data provenance — does not establish a QMS). |
| The gap to mind | Art. 17 prescribes the QMS's contents; an ISO 42001 management system is the closest vehicle for building one, but the Act's QMS aspects (notably the regulatory compliance strategy and the post-market/incident duties) are statutory, and EN 18286 — not ISO 42001 — is the harmonised standard giving a presumption of conformity for the QMS. |

### 12. Corrective actions and cooperation — Arts. 20–21

| | |
|---|---|
| Requirement | `EU-AIA-ART20` — Arts. 20 and 21. Where a provider considers or has reason to consider a high-risk system not in conformity, it must immediately take corrective action (bring into conformity, withdraw, disable or recall) and inform the relevant authorities. Where a system presents a risk, the provider must immediately inform the market surveillance authorities of the Member States where it was made available and, where applicable, the notified body. Providers must, upon a reasoned request, give competent authorities all information and documentation necessary to demonstrate conformity, in an easily understandable language. |
| Applies to | Providers of high-risk AI systems. |
| ISO/IEC 42001 items that help | 10.2 (Nonconformity and corrective action), A.8.4 (AI system incident management), A.8.3 (External reporting), 8.1 (Operational planning and control). |
| The gap to mind | The Act fixes the triggers (non-conformity, risk), the immediacy, and the notification duties to named authorities. The controls cover corrective action and incident management as internal processes; the statutory notification duties are additional. |

### 13. Deployer obligations — Art. 26 (Art. 86 folded in)

| | |
|---|---|
| Requirement | `EU-AIA-ART26` — Art. 26, with Art. 86 folded in. Deployers of high-risk systems must use them in accordance with the instructions for use, assign human oversight to competent persons, ensure input data is relevant and representative, monitor operation, keep logs for at least 6 months, and inform workers and their representatives before putting a system into service or using it at work. Art. 86 gives any person affected by a decision taken on the basis of a high-risk system's output the right to a clear and meaningful explanation of the deployer's role and the main elements of the decision. |
| Applies to | Deployers of high-risk AI systems. |
| ISO/IEC 42001 items that help | A.9.2 (Processes for responsible use of AI systems), A.9.3 (Responsible AI use — deployer duties), A.9.4 (Responsible use), 5.3 (Organisational roles, responsibilities and authorities). |
| The gap to mind | The deployer duties are statutory and specific (input-data relevance, 6-month log keeping, worker notification, the Art. 86 explanation right). The controls cover human oversight and responsible use generally. |

### 14. Fundamental rights impact assessment — Art. 27

| | |
|---|---|
| Requirement | `EU-AIA-ART27` — Art. 27. Before putting a high-risk system into use, deployers that are public bodies (or private entities providing public services, or deploying systems for creditworthiness or pricing of life and health insurance) must perform a fundamental rights impact assessment (FRIA): a description of the deployer's processes, the period and frequency of use, the categories of persons and groups likely to be affected, the specific risks of harm to fundamental rights, the human oversight measures, and the measures to be taken if the risks materialise. The FRIA must be notified to the market surveillance authority (and, where applicable, the data protection authority). The Commission is to provide a template/questionnaire (Art. 27(5) — see EU-U-05). |
| Applies to | Deployers of high-risk AI systems in the Art. 27(1) categories. |
| ISO/IEC 42001 items that help | 6.1.4 (AI system impact assessment), A.5.2 (AI system impact assessments — fundamental rights), A.5.3 (AI system impact assessments — process), A.5.5 (AI system impact assessments — review), A.5.4 (AI system impact assessments). None: A.7.3 (Acquisition of data). |
| The gap to mind | The FRIA is a specific, pre-use, notified assessment with prescribed contents and a defined deployer population. The A.5 controls cover impact assessments generally; none produces the Art. 27 FRIA or the notification duty. |

### 15. Conformity assessment, declaration, CE marking and registration — Arts. 43, 47, 48, 49

| | |
|---|---|
| Requirement | `EU-AIA-ART43` — Arts. 43, 47, 48, 49 with Annexes V–IX. Before placing a high-risk system on the market or putting it into service, the provider must subject it to a conformity assessment (internal control under Annex VI, or assessment of the QMS and technical documentation under Annex VII, with the Annex V/VIII routes where applicable), draw up an EU declaration of conformity (Art. 47, Annex V), affix the CE marking (Art. 48), and register the system in the EU database (Art. 49, Annex VIII). |
| Applies to | Providers of high-risk AI systems. |
| ISO/IEC 42001 items that help | A.6.2.4 (AI system verification and validation — performance), 9.2 (Internal audit), A.8.3 (External reporting). |
| The gap to mind | Conformity assessment, the EU declaration, the CE marking and registration are statutory acts with prescribed forms (Annexes V–IX) and a database. No ISO 42001 control performs them. |

### 16. Transparency for certain AI systems — Art. 50

| | |
|---|---|
| Requirement | `EU-AIA-ART50` — Art. 50. Providers of AI systems intended to interact directly with natural persons must ensure they are designed so persons are informed they are interacting with an AI system. Providers of systems generating synthetic content (including deep fakes) must ensure outputs are marked in a machine-readable format and detectable as artificially generated or manipulated. Deployers of emotion recognition or biometric categorisation systems must inform exposed persons; deployers of deep fakes or text that informs the public on matters of public interest must disclose artificial generation. Applies since 2 Aug 2026; providers of systems placed on the market before 2 Aug 2026 must comply with the Art. 50(2) marking duty by 2 Dec 2026 (Art. 111(4)). |
| Applies to | Providers and deployers of the Art. 50 systems (interactive, generative/synthetic, emotion recognition, biometric categorisation, deep fakes, public-interest text). |
| ISO/IEC 42001 items that help | A.8.2 (AI system user information), A.8.5 (AI system communication), A.7.5 (Data provenance). |
| The gap to mind | The Act requires machine-readable marking and detectability of synthetic outputs and specific disclosures to exposed persons. The controls cover user information and communication; machine-readable marking is a technical statutory requirement. |

### 17. General-purpose AI models — Arts. 51–55

| | |
|---|---|
| Requirement | `EU-AIA-ART53` — Arts. 51, 52, 53, 54, 55 with Annexes XI–XIII. Providers of GPAI models must comply with the Art. 53 duties (technical documentation under Annex XI, information to downstream providers under Annex XII, a policy to comply with EU copyright law, and a publicly available summary of the content used for training — template per Art. 53(1)(d), see EU-U-05) and the Art. 52 classification procedure; providers of GPAI models with systemic risk (Art. 51, including the >10^25 FLOPs cumulative training compute presumption in Art. 51(2)) must additionally perform model evaluations, assess and mitigate systemic risks, keep track of and report serious incidents, and ensure adequate cybersecurity (Arts. 54–55, Annex XIII). Applies since 2 Aug 2025. |
| Applies to | Providers of general-purpose AI models (and, for Arts. 54–55, providers of GPAI models with systemic risk). |
| ISO/IEC 42001 items that help | A.6.2.7 (AI system documentation), A.7.5 (Data provenance), 6.1.2 (AI risk assessment), A.8.3 (External reporting). |
| The gap to mind | The GPAI duties are model-level and downstream-facing (Annex XI/XII documentation, copyright policy, training-data summary, systemic-risk evaluation and incident reporting). ISO 42001 is system-level and organisation-facing; the GPAI regime has no ISO equivalent. |

### 18. Post-market monitoring and serious incidents — Arts. 72–73

| | |
|---|---|
| Requirement | `EU-AIA-ART72` — Arts. 72 and 73 with Art. 3(49). Providers of high-risk systems must establish and document a post-market monitoring system (PMM) proportionate to the nature of the system and the risks it poses, collecting and analysing data on performance throughout the lifetime, including from deployers. Serious incidents (Art. 3(49): death or serious harm to health; serious and irreversible disruption of critical infrastructure; infringement of Union law obligations protecting fundamental rights; serious damage to property or the environment) must be reported to the market surveillance authority: within 15 days generally, within 2 days for widespread infringements or Art. 3(49)(b) incidents, and within 10 days for deaths. The Commission is to issue PMM guidance and a template (Art. 72(3), due by 2 Sep 2027) and serious-incident guidance (Art. 73(7), due by 2 Aug 2025) — see EU-U-05. |
| Applies to | Providers of high-risk AI systems. |
| ISO/IEC 42001 items that help | 9.1 (Monitoring, measurement, analysis and evaluation), A.8.4 (AI system incident management), 10.1 (Continual improvement), A.6.2.6 (AI system operation and monitoring). None: A.4.3 (Data resources). |
| The gap to mind | The Act fixes the PMM system's purpose (lifetime performance data, deployer input), the serious-incident definition, the reporting addressee, and the 2/10/15-day clocks. The controls cover monitoring and incident management as internal processes; the statutory definition, addressee and clocks are additional. |

## Open items

| ID | What is open | What would close it |
|---|---|---|
| EU-U-01 | The consolidated EUR-Lex text (CELEX 02024R1689-20260727) is a documentation tool, not the authentic Official Journal text. Articles were read in the consolidated text; the key amended provisions were corroborated against the Digital Omnibus OJ text, but no article-by-article spot-check against the OJ PDFs has been done. EU-U-01 bears on every row, so all 70 mappings are Medium. | Spot-check the cited articles against the Official Journal PDFs (Reg. (EU) 2024/1689, OJ L 12 July 2024; Reg. (EU) 2026/1744, OJ L 24 July 2026) before attorney review. |
| EU-U-02 | EN 18286:2026 is the only harmonised standard with a published OJ reference, but the standard's text itself was not read (paid CEN standard). Its scope is stated from Implementing Decision (EU) 2026/2274 and the Commission announcement only. | Confirm the Annex ZA coverage of EN 18286 before advising any provider to rely on it for a presumption of conformity. |
| EU-U-05 | Commission deliverables — publication status as of 1 Dec 2026: Art. 6(5) classification guidelines — draft published 19 May 2026 (three documents; consultation to 23 July 2026, per secondary reporting); final version not verified as published as of 1 Dec 2026 (due by 2 Feb 2026); Art. 11(1) simplified technical documentation form for SMEs/start-ups/SMCs; Art. 27(5) FRIA template/questionnaire; Art. 53(1)(d) AI Office training-data summary template; Art. 72(3) PMM guidance and template (due by 2 Sep 2027); Art. 73(7) serious-incident guidance (due by 2 Aug 2025). New 2 Dec 2026: Commission consultation on a draft addendum to the Guidelines on prohibited AI practices (covering the two new Art. 5 prohibitions) opened 2 Dec 2026, closes 8 Jan 2027 (per secondary reporting 3 Dec 2026). | Verify each deliverable's publication status at the next check (18 February 2027) and update the affected rows. |

EU-U-03, EU-U-04 and EU-U-06 are scope decisions, not open items (Art. 86 folded into the Art. 26 row; Art. 99 has no standalone row; Arts. 22–25 have no standalone rows) — see methodology.md §'EU scope'.

## What to do next

1. If you are a provider of a high-risk system, start with the
   classification (Art. 6) — a misclassification removes the whole of
   Chapter III.
2. If you are a deployer, start with Art. 26 and Art. 27 — the deployer
   duties and the FRIA are the parts ISO 42001 covers least.
3. If you are a GPAI provider, start with Arts. 51–55 — the regime is
   already in effect (since 2 Aug 2025).
4. If you place a generative or interactive system on the market, check
   Art. 50 now — it is in effect, and the Art. 50(2) marking duty applies from
   2 Dec 2026.
