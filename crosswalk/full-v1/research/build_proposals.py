"""Build the Pass 7 framework mapping proposals (research-only).

Writes three CSVs under research/:
  research/oecd-ai-principles-mapping-proposal.csv
  research/council-of-europe-ai-convention-mapping-proposal.csv
  research/unesco-ai-ethics-mapping-proposal.csv

Each row is one proposed (requirement x ISO/IEC 42001 item) evaluation:
requirement text + source article/section + ISO item + strength +
gap + evidence + rationale + source URL + verification date.

Grounding rules (see the per-framework RESEARCH.md notes):
* Framework text was read directly from the authoritative source
  (OECD C/MIN(2024)16/FINAL; CETS 225 on rm.coe.int; UNESCO
  Recommendation on the Ethics of AI on unesco.org) on 2026-12-04.
* ISO item meanings are used ONLY as established in this package's
  existing mappings (Gap/Rationale/Evidence text). The ISO/IEC 42001
  standard text was never read; no control title is reproduced from
  the standard. Confidence is Medium on every row for that reason,
  and because these frameworks state principles (or Party duties),
  not binding organisational duties.
* No row claims legal equivalence from semantic similarity. Partial
  means the ISO item helps with part of the requirement as it would
  land on an organisation; the Gap states what remains.
* These are PROPOSALS. Nothing here is wired into the verified
  datasets (see the RESEARCH.md notes for the decision and reasons).
"""

import csv
from pathlib import Path

OUT = Path(__file__).resolve().parent
VERIFICATION_DATE = "2026-12-04"

COLUMNS = [
    "Req_ID", "Requirement_Text", "Source_Article", "Theme",
    "Applies_To", "Control_ID", "Match_Strength", "Gap",
    "Evidence_Examples", "Rationale", "Source_URL", "Source_Type",
    "Verification_Date", "Confidence",
]

OECD_URL = "https://one.oecd.org/document/C/MIN(2024)16/FINAL/en/pdf"
COE_URL = "https://rm.coe.int/1680afae3c"
UNESCO_URL = ("https://www.unesco.org/en/legal-affairs/"
              "recommendation-ethics-artificial-intelligence")


def row(req_id, text, article, theme, applies_to, control, strength,
        gap, evidence, rationale, url):
    return {
        "Req_ID": req_id, "Requirement_Text": text,
        "Source_Article": article, "Theme": theme,
        "Applies_To": applies_to, "Control_ID": control,
        "Match_Strength": strength, "Gap": gap,
        "Evidence_Examples": evidence, "Rationale": rationale,
        "Source_URL": url, "Source_Type": "Official text read",
        "Verification_Date": VERIFICATION_DATE, "Confidence": "Medium",
    }


# ============================================================ OECD (2024)
# Revised Recommendation of the Council on Artificial Intelligence,
# C/MIN(2024)16/FINAL, adopted 3 May 2024. Section 1 only (principles
# for responsible stewardship of trustworthy AI, addressed to AI
# actors). Section 2 (national policies, addressed to governments) is
# NOT mapped; see oecd-ai-principles-RESEARCH.md.

OECD_REQS = {
    "OECD-1.1": (
        "Inclusive growth, sustainable development and well-being",
        "Stakeholders should proactively engage in responsible stewardship "
        "of trustworthy AI in pursuit of beneficial outcomes for people and "
        "the planet, such as augmenting human capabilities and enhancing "
        "creativity, advancing inclusion of underrepresented populations, "
        "reducing economic, social, gender and other inequalities, and "
        "protecting natural environments, thus invigorating inclusive "
        "growth, well-being, sustainable development and environmental "
        "sustainability.",
        "Section 1, principle 1.1",
        "Inclusive growth and sustainability",
        "All AI actors"),
    "OECD-1.2a": (
        "Respect for the rule of law, human rights and democratic values",
        "AI actors should respect the rule of law, human rights, democratic "
        "and human-centred values throughout the AI system lifecycle. These "
        "include non-discrimination and equality, freedom, dignity, autonomy "
        "of individuals, privacy and data protection, diversity, fairness, "
        "social justice, and internationally recognised labour rights. This "
        "also includes addressing misinformation and disinformation "
        "amplified by AI, while respecting freedom of expression and other "
        "rights and freedoms protected by applicable international law.",
        "Section 1, principle 1.2(a)",
        "Human rights and democratic values",
        "All AI actors"),
    "OECD-1.2b": (
        "Mechanisms and safeguards, including human agency and oversight",
        "AI actors should implement mechanisms and safeguards, such as "
        "capacity for human agency and oversight, including to address "
        "risks arising from uses outside of intended purpose, intentional "
        "misuse, or unintentional misuse in a manner appropriate to the "
        "context and consistent with the state of the art.",
        "Section 1, principle 1.2(b)",
        "Human oversight and safeguards",
        "All AI actors"),
    "OECD-1.3": (
        "Transparency and explainability",
        "AI actors should commit to transparency and responsible disclosure "
        "regarding AI systems, providing meaningful information, appropriate "
        "to the context and consistent with the state of art: (i) to foster "
        "a general understanding of AI systems, including their capabilities "
        "and limitations; (ii) to make stakeholders aware of their "
        "interactions with AI systems, including in the workplace; (iii) "
        "where feasible and useful, to provide plain and easy-to-understand "
        "information on the sources of data/input, factors, processes "
        "and/or logic that led to the prediction, content, recommendation "
        "or decision, to enable those affected by an AI system to "
        "understand the output; and (iv) to provide information that "
        "enables those adversely affected by an AI system to challenge "
        "its output.",
        "Section 1, principle 1.3",
        "Transparency and explainability",
        "All AI actors"),
    "OECD-1.4a": (
        "Robustness, security and safety",
        "AI systems should be robust, secure and safe throughout their "
        "entire lifecycle so that, in conditions of normal use, foreseeable "
        "use or misuse, or other adverse conditions, they function "
        "appropriately and do not pose unreasonable safety and/or security "
        "risks.",
        "Section 1, principle 1.4(a)",
        "Robustness, security and safety",
        "All AI actors"),
    "OECD-1.4b": (
        "Override, repair and decommissioning",
        "Mechanisms should be in place, as appropriate, to ensure that if "
        "AI systems risk causing undue harm or exhibit undesired behaviour, "
        "they can be overridden, repaired, and/or decommissioned safely as "
        "needed.",
        "Section 1, principle 1.4(b)",
        "Robustness, security and safety",
        "All AI actors"),
    "OECD-1.4c": (
        "Information integrity",
        "Mechanisms should also, where technically feasible, be in place to "
        "bolster information integrity while ensuring respect for freedom "
        "of expression.",
        "Section 1, principle 1.4(c)",
        "Robustness, security and safety",
        "All AI actors"),
    "OECD-1.5a": (
        "Accountability",
        "AI actors should be accountable for the proper functioning of AI "
        "systems and for the respect of the above principles, based on "
        "their roles, the context, and consistent with the state of the art.",
        "Section 1, principle 1.5(a)",
        "Accountability",
        "All AI actors"),
    "OECD-1.5b": (
        "Traceability",
        "AI actors should ensure traceability, including in relation to "
        "datasets, processes and decisions made during the AI system "
        "lifecycle, to enable analysis of the AI system's outputs and "
        "responses to inquiry, appropriate to the context and consistent "
        "with the state of the art.",
        "Section 1, principle 1.5(b)",
        "Accountability",
        "All AI actors"),
    "OECD-1.5c": (
        "Systematic risk management and responsible business conduct",
        "AI actors should, based on their roles, the context, and their "
        "ability to act, apply a systematic risk management approach to "
        "each phase of the AI system lifecycle on an ongoing basis and "
        "adopt responsible business conduct to address risks related to AI "
        "systems, including, as appropriate, via co-operation between "
        "different AI actors, suppliers of AI knowledge and AI resources, "
        "AI system users, and other stakeholders. Risks include those "
        "related to harmful bias, human rights including safety, security, "
        "and privacy, as well as labour and intellectual property rights.",
        "Section 1, principle 1.5(c)",
        "Accountability",
        "All AI actors"),
}


def oecd(req_id, control, strength, gap, evidence, rationale):
    text, article, theme, applies_to = OECD_REQS[req_id][1:5]
    return row(req_id, text, article, theme, applies_to, control,
               strength, gap, evidence, rationale, OECD_URL)


OECD_ROWS = [
    oecd("OECD-1.1", "6.1.4", "Partial",
         "Clause 6.1.4 is an AI system impact-assessment process; it can "
         "surface societal and environmental impacts of a system, but it "
         "does not require the organisation to pursue beneficial outcomes, "
         "advance inclusion, or reduce inequalities - assessment is not a "
         "mandate to do good.",
         "AI system impact assessment covering societal and environmental "
         "impacts; assessment record of benefits and harms considered.",
         "Principle 1.1 asks stakeholders to pursue beneficial outcomes "
         "for people and the planet, including inclusion and environmental "
         "sustainability; an impact-assessment process partly evidences "
         "that stewardship by forcing the organisation to identify and "
         "weigh those impacts before deployment."),
    oecd("OECD-1.1", "A.5.5", "Partial",
         "A.5.5 is the package's society-scale impact lens; it covers "
         "assessing broad societal impacts but not the affirmative pursuit "
         "of inclusive growth or environmental sustainability.",
         "Society-scale impact analysis record; sustainability "
         "considerations in the impact assessment.",
         "Principle 1.1's outcomes (inclusion, reduced inequalities, "
         "environmental protection) are society-scale impacts; A.5.5 "
         "partly evidences attention to them."),
    oecd("OECD-1.1", "4.1", "Partial",
         "Clause 4.1 is understanding the organisation and its context; "
         "context-understanding can include societal and environmental "
         "context, but it imposes no duty to advance inclusive growth or "
         "sustainability.",
         "Context analysis covering societal and environmental factors; "
         "interested-party expectations on sustainability.",
         "Principle 1.1 is framed as stewardship in pursuit of beneficial "
         "outcomes; understanding the external context in which the "
         "system operates is the management-system starting point for "
         "that stewardship."),
    oecd("OECD-1.1", "6.2", "Partial",
         "Clause 6.2 requires setting AI objectives and planning to "
         "achieve them; objectives could be set toward inclusive growth "
         "and sustainability, but the clause is neutral as to content and "
         "does not require it.",
         "Documented AI objectives addressing inclusion or environmental "
         "impact; planning records.",
         "An organisation pursuing 1.1 would express it as AI "
         "objectives; 6.2 partly evidences that the objectives exist and "
         "are planned for."),
    oecd("OECD-1.2a", "4.2", "Partial",
         "Clause 4.2 requires identifying the people and groups with a "
         "stake in the organisation's AI use and which of their needs must "
         "be addressed; identification does not itself ensure respect for "
         "their rights.",
         "Interested-party register including affected persons and "
         "rights-holders; needs and expectations record.",
         "Principle 1.2(a) centres on human rights, fairness and privacy "
         "for affected people; identifying those people and their needs "
         "is the first step, and 4.2 partly evidences it."),
    oecd("OECD-1.2a", "6.1.2", "Partial",
         "Clause 6.1.2 is the AI risk assessment process; human-rights "
         "risks (including discrimination and privacy) can be assessed "
         "within it, but assessment does not itself guarantee respect for "
         "rights.",
         "AI risk assessment covering human-rights, fairness and privacy "
         "risks; risk register entries.",
         "Principle 1.2(a) names non-discrimination, privacy, dignity "
         "and labour rights as values to respect throughout the "
         "lifecycle; the risk assessment process is where an "
         "organisation identifies threats to them."),
    oecd("OECD-1.2a", "6.1.4", "Partial",
         "Clause 6.1.4 is an impact-assessment process; it can assess "
         "impacts on rights and democratic values, but it is a process "
         "duty, not a duty to respect the rights themselves.",
         "AI system impact assessment covering human-rights impacts; "
         "fundamental-rights considerations recorded.",
         "Principle 1.2(a) requires respect for rights throughout the "
         "lifecycle; an impact assessment partly evidences that the "
         "organisation examined the rights effects of its systems."),
    oecd("OECD-1.2a", "A.5.4", "Partial",
         "A.5.4 is the documented per-system impact analysis; it records "
         "impacts but does not itself secure compliance with "
         "human-rights law.",
         "Per-system impact analysis documenting rights and fairness "
         "impacts.",
         "Principle 1.2(a) is outcome-oriented (respect for rights); a "
         "documented per-system analysis partly evidences that rights "
         "impacts were considered for the system in question."),
    oecd("OECD-1.2b", "5.3", "Partial",
         "Clause 5.3 is about assigning organisational roles, "
         "responsibilities and authorities; it can place human-oversight "
         "responsibility with a named role, but assignment alone is not "
         "a safeguard mechanism.",
         "Role chart assigning human-oversight responsibility for AI "
         "systems; responsibility matrix.",
         "Principle 1.2(b) requires mechanisms and safeguards such as "
         "capacity for human agency and oversight; assigning that "
         "oversight to a responsible role is the organisational core of "
         "the safeguard."),
    oecd("OECD-1.2b", "8.1", "Partial",
         "Clause 8.1 is operational planning and control; operational "
         "controls can embed human-oversight checkpoints, but the clause "
         "does not prescribe them.",
         "Operational procedures with human-oversight checkpoints; "
         "override procedures.",
         "Principle 1.2(b) is about safeguards in operation, including "
         "for off-label use and misuse; operational planning and control "
         "is where those safeguards live."),
    oecd("OECD-1.2b", "A.4.6", "Partial",
         "A.4.6, as used in this package, is human corroboration and "
         "oversight data for AI-supported decisions; it covers oversight "
         "of decisions, not safeguards against misuse or off-label use "
         "generally.",
         "Human-oversight records for AI-supported decisions; "
         "corroboration logs.",
         "Principle 1.2(b) names capacity for human agency and oversight "
         "as the safeguard; A.4.6 partly evidences human involvement in "
         "AI-supported decisions."),
    oecd("OECD-1.2b", "A.9.4", "Partial",
         "A.9.4, as used in this package, constrains how an AI system may "
         "be used in decisions affecting people; it covers use "
         "constraints, not the full range of misuse safeguards.",
         "AI use policy constraining reliance on AI outputs; "
         "use-limitation records.",
         "Principle 1.2(b) covers risks from uses outside intended "
         "purpose and intentional misuse; constraints on how AI outputs "
         "may be used are a partial counterpart."),
    oecd("OECD-1.3", "7.4", "Partial",
         "Clause 7.4 is the communication duty; a communication plan can "
         "carry transparency disclosures, but it does not prescribe what "
         "must be disclosed about an AI system's logic or data.",
         "Communication plan covering AI-system disclosures; user "
         "notification templates.",
         "Principle 1.3 requires transparency and responsible disclosure, "
         "including making stakeholders aware of interactions with AI "
         "systems; the communication duty is the management-system "
         "channel for that disclosure."),
    oecd("OECD-1.3", "A.8.5", "Partial",
         "A.8.5, as used in this package, is sharing defined AI-system "
         "information with interested parties; sharing is not the same as "
         "plain, easy-to-understand explanations of the factors and logic "
         "behind a specific output.",
         "Published AI-system information for interested parties; "
         "disclosure records.",
         "Principle 1.3(i)-(ii) requires general understanding of AI "
         "systems and awareness of interaction with them; sharing "
         "AI-system information partly evidences that transparency."),
    oecd("OECD-1.3", "A.8.2", "Partial",
         "A.8.2, as used in this package, is providing information to "
         "users of an AI system; it covers user-facing information, not "
         "the explanation of a specific prediction, recommendation or "
         "decision.",
         "User-facing AI information notices; interaction disclosures.",
         "Principle 1.3(ii) requires making stakeholders aware of their "
         "interactions with AI systems; user-facing information is the "
         "direct counterpart."),
    oecd("OECD-1.3", "A.6.2.2", "Partial",
         "A.6.2.2, as used in this package, is a documented requirements "
         "specification for the AI system; it records data sources, "
         "inputs and logic internally, but it is internal documentation, "
         "not a plain-language explanation to affected persons.",
         "AI system requirements specification documenting data sources, "
         "inputs, factors and logic.",
         "Principle 1.3(iii) requires information on the sources of "
         "data/input, factors, processes and/or logic behind an output; "
         "a requirements specification is where that information is "
         "documented."),
    oecd("OECD-1.3", "7.3", "None",
         "Clause 7.3 is staff awareness - staff understanding the AI "
         "policy and their contribution; principle 1.3 is about "
         "transparency to stakeholders and affected persons, including "
         "the ability to challenge an output, which staff awareness does "
         "not address.",
         "None - no evidence from this control; staff awareness material "
         "does not evidence transparency to affected persons.",
         "Principle 1.3(iv) requires information enabling adversely "
         "affected persons to challenge an AI system's output; staff "
         "awareness is a different audience and a different duty, so "
         "there is no partial satisfaction to record."),
    oecd("OECD-1.4a", "8.1", "Partial",
         "Clause 8.1 is operational planning and control; it can embed "
         "safety and security controls in operation, but it does not "
         "itself define robustness or safety levels.",
         "Operational procedures with safety and security controls; "
         "operating criteria for AI systems.",
         "Principle 1.4(a) requires AI systems to be robust, secure and "
         "safe throughout their lifecycle in normal use, foreseeable "
         "misuse and adverse conditions; operational planning and "
         "control is where those properties are maintained in operation."),
    oecd("OECD-1.4a", "8.2", "Partial",
         "Clause 8.2 is the operational AI risk assessment; it assesses "
         "risks including safety and security risks, but assessment is "
         "not itself robustness.",
         "Operational AI risk assessments covering safety and security "
         "risks.",
         "Principle 1.4(a) is a safety outcome; the operational risk "
         "assessment is the process that identifies safety and security "
         "risks to be managed."),
    oecd("OECD-1.4a", "A.6.2.4", "Partial",
         "A.6.2.4, as used in this package, is validation - independent "
         "assessment against thresholds; validation can evidence "
         "robustness and safety at a point in time, but it does not cover "
         "the whole lifecycle.",
         "AI system validation records; independent assessment against "
         "safety thresholds.",
         "Principle 1.4(a) requires systems to function appropriately "
         "and not pose unreasonable safety or security risks; validation "
         "partly evidences that the system was checked against those "
         "expectations."),
    oecd("OECD-1.4a", "9.1", "Partial",
         "Clause 9.1 is monitoring, measurement, analysis and evaluation; "
         "monitoring can detect safety or security degradation in "
         "operation, but it does not make the system robust.",
         "Monitoring and measurement records for AI system safety and "
         "security performance.",
         "Principle 1.4(a) applies throughout the entire lifecycle; "
         "ongoing monitoring is the management-system mechanism for "
         "detecting when a system stops being safe or secure."),
    oecd("OECD-1.4b", "10.2", "Partial",
         "Clause 10.2 is nonconformity and corrective action; it covers "
         "repairing undesired behaviour after it is found, but it does "
         "not cover overriding a system in operation or decommissioning "
         "it safely.",
         "Nonconformity and corrective action records for AI system "
         "undesired behaviour.",
         "Principle 1.4(b) requires mechanisms so systems that risk "
         "undue harm or exhibit undesired behaviour can be overridden, "
         "repaired and/or decommissioned; corrective action is the "
         "repair limb."),
    oecd("OECD-1.4b", "A.6.2.6", "Partial",
         "A.6.2.6, as used in this package, covers operation-stage duties "
         "for AI systems; operation includes monitoring for undesired "
         "behaviour and acting on it, but it does not prescribe override "
         "or decommissioning mechanisms.",
         "Operation records showing monitoring for undesired behaviour "
         "and response actions.",
         "Principle 1.4(b) is an operational safeguard; the "
         "operation-stage control is where override and decommissioning "
         "would be exercised."),
    oecd("OECD-1.4b", "6.1.3", "Partial",
         "Clause 6.1.3 is the AI risk treatment process; treatment can "
         "include decommissioning as a risk response, but the clause does "
         "not require override or decommissioning mechanisms.",
         "Risk treatment plans including decommissioning as a response "
         "option.",
         "Principle 1.4(b) names decommissioning as a safety mechanism; "
         "risk treatment planning is where decommissioning is chosen as "
         "a response to unacceptable risk."),
    oecd("OECD-1.4c", "A.7.5", "Partial",
         "A.7.5, as used in this package, is data provenance - sources, "
         "first-use dates and collection periods; provenance helps trace "
         "the origins of data and synthetic content, but it is not an "
         "information-integrity mechanism.",
         "Data provenance records for training and input data; source "
         "documentation for generated content.",
         "Principle 1.4(c) requires mechanisms to bolster information "
         "integrity; knowing the provenance of the data behind an AI "
         "system's outputs is a partial foundation for that integrity."),
    oecd("OECD-1.4c", "A.8.5", "Partial",
         "A.8.5 is sharing defined AI-system information with interested "
         "parties; sharing information about a system does not itself "
         "bolster the integrity of the information environment.",
         "Disclosures identifying AI-generated content and its origins.",
         "Principle 1.4(c) concerns information integrity in the face of "
         "AI-generated content at scale; sharing information about AI "
         "systems and their outputs partly evidences transparency about "
         "that content."),
    oecd("OECD-1.5a", "5.1", "Partial",
         "Clause 5.1 is top-management leadership and commitment; "
         "leadership commitment can establish accountability, but it does "
         "not itself make any actor accountable for a specific system's "
         "functioning.",
         "Top-management accountability statements for AI systems; "
         "leadership review records.",
         "Principle 1.5(a) requires AI actors to be accountable for the "
         "proper functioning of AI systems; top-management leadership "
         "and commitment is the management-system anchor for that "
         "accountability."),
    oecd("OECD-1.5a", "5.3", "Partial",
         "Clause 5.3 assigns roles, responsibilities and authorities; "
         "assignment makes accountability attributable, but it does not "
         "cover accountability for respect of the principles as a whole.",
         "Role chart with named accountability for each AI system; "
         "responsibility matrix.",
         "Principle 1.5(a) ties accountability to roles and context; "
         "assigning responsibility for each system to a named role "
         "partly evidences it."),
    oecd("OECD-1.5a", "9.3.1", "Partial",
         "Clause 9.3.1 is top-management review of the management system "
         "at planned intervals; review can hold the organisation to "
         "account for its AI systems, but it is a periodic review, not "
         "continuous accountability.",
         "Management review records covering AI system performance and "
         "principle compliance.",
         "Principle 1.5(a) requires accountability for proper "
         "functioning; management review is the mechanism by which top "
         "management examines whether systems are functioning properly."),
    oecd("OECD-1.5b", "7.5.1", "Partial",
         "Clause 7.5.1 is documented information in general; "
         "documentation can record datasets, processes and decisions, "
         "but the clause does not require traceability of a specific "
         "output to its data and decisions.",
         "Documented information covering datasets, processes and "
         "decisions in the AI lifecycle.",
         "Principle 1.5(b) requires traceability of datasets, processes "
         "and decisions to enable analysis of outputs and responses to "
         "inquiry; documented information is the substrate of that "
         "traceability."),
    oecd("OECD-1.5b", "7.5.3", "Partial",
         "Clause 7.5.3 is control of documented information; controlled "
         "records support traceability, but control of documents is not "
         "itself an output-to-data trace.",
         "Document control records; versioned datasets and decision "
         "records.",
         "Principle 1.5(b) requires traceability appropriate to context; "
         "controlled documented information partly evidences that "
         "records exist and can be retrieved for analysis."),
    oecd("OECD-1.5b", "A.6.2.8", "Partial",
         "A.6.2.8, as used in this package, covers logging and incident "
         "records; logs support tracing decisions and outputs, but "
         "logging is not a full traceability chain from dataset to output.",
         "AI system logs; decision records linking outputs to inputs "
         "and model versions.",
         "Principle 1.5(b) requires traceability of processes and "
         "decisions; logging is the operational record that makes such "
         "tracing possible."),
    oecd("OECD-1.5b", "A.7.5", "Partial",
         "A.7.5 is data provenance; provenance traces datasets, but "
         "traceability under 1.5(b) also covers processes and decisions, "
         "which provenance alone does not.",
         "Data provenance records; dataset lineage documentation.",
         "Principle 1.5(b) names datasets first among the things to be "
         "traceable; data provenance partly evidences dataset "
         "traceability."),
    oecd("OECD-1.5c", "6.1.2", "Partial",
         "Clause 6.1.2 is the AI risk assessment process; a systematic "
         "risk management approach starts with assessment, but "
         "assessment alone is not the full lifecycle-wide approach "
         "1.5(c) requires.",
         "AI risk assessments per lifecycle phase; risk register.",
         "Principle 1.5(c) requires a systematic risk management "
         "approach to each phase of the lifecycle on an ongoing basis; "
         "the risk assessment process is its core."),
    oecd("OECD-1.5c", "6.1.3", "Partial",
         "Clause 6.1.3 is the AI risk treatment process; treatment is "
         "one half of risk management, but 1.5(c) also requires ongoing "
         "application across phases and responsible business conduct.",
         "Risk treatment plans per lifecycle phase; treatment records.",
         "Principle 1.5(c) requires risk management on an ongoing basis; "
         "treatment planning partly evidences that risks are not only "
         "assessed but acted on."),
    oecd("OECD-1.5c", "8.2", "Partial",
         "Clause 8.2 is the operational AI risk assessment; it applies "
         "risk assessment in operation, but 1.5(c) requires the approach "
         "at each phase, including design and development.",
         "Operational AI risk assessments; risk reviews at phase gates.",
         "Principle 1.5(c) requires risk management at each phase of "
         "the lifecycle; the operational assessment is the in-operation "
         "limb."),
    oecd("OECD-1.5c", "8.3", "Partial",
         "Clause 8.3 is operational AI risk treatment; it treats risks "
         "found in operation, but 1.5(c) also covers design, development "
         "and deployment phases.",
         "Operational risk treatment records; mitigation implementation "
         "logs.",
         "Principle 1.5(c) requires ongoing risk management; operational "
         "treatment partly evidences that risks found in operation are "
         "addressed."),
    oecd("OECD-1.5c", "9.1", "Partial",
         "Clause 9.1 is monitoring, measurement, analysis and evaluation; "
         "monitoring sustains risk management over time, but it is not "
         "itself the risk management approach.",
         "Monitoring records tracking risk indicators over the AI "
         "lifecycle.",
         "Principle 1.5(c) requires the risk management approach to be "
         "applied on an ongoing basis; monitoring is what makes it "
         "ongoing rather than one-off."),
]


# ============================================ Council of Europe (CETS 225)
# Framework Convention on Artificial Intelligence and Human Rights,
# Democracy and the Rule of Law, Vilnius, 5 September 2024 (CETS No.
# 225). Operative articles only (Chapters II-VI). The Convention binds
# Parties (states), not companies: each row maps the article as it
# would land on an organisation (provider, deployer, or public
# authority) through national implementation. Chapter I (object,
# definition, scope) and Chapters VII-VIII (follow-up, final clauses)
# are NOT mapped; see council-of-europe-ai-convention-RESEARCH.md.

COE_REQS = {
    "COE-ART4": (
        "Protection of human rights",
        "Each Party shall adopt or maintain measures to ensure that the "
        "activities within the lifecycle of artificial intelligence systems "
        "are consistent with obligations to protect human rights, as "
        "enshrined in applicable international law and in its domestic law.",
        "Chapter II, Article 4",
        "Human rights",
        "Parties (states); organisations via national implementation"),
    "COE-ART5": (
        "Integrity of democratic processes and respect for the rule of law",
        "Each Party shall adopt or maintain measures that seek to ensure "
        "that artificial intelligence systems are not used to undermine the "
        "integrity, independence and effectiveness of democratic "
        "institutions and processes, including the principle of the "
        "separation of powers, respect for judicial independence and access "
        "to justice; and measures that seek to protect democratic processes, "
        "including individuals' fair access to and participation in public "
        "debate, as well as their ability to freely form opinions.",
        "Chapter II, Article 5",
        "Democracy and rule of law",
        "Parties (states); organisations via national implementation"),
    "COE-ART7": (
        "Human dignity and individual autonomy",
        "Each Party shall adopt or maintain measures to respect human "
        "dignity and individual autonomy in relation to activities within "
        "the lifecycle of artificial intelligence systems.",
        "Chapter III, Article 7",
        "Human dignity",
        "Parties (states); organisations via national implementation"),
    "COE-ART8": (
        "Transparency and oversight",
        "Each Party shall adopt or maintain measures to ensure that "
        "adequate transparency and oversight requirements tailored to the "
        "specific contexts and risks are in place in respect of activities "
        "within the lifecycle of artificial intelligence systems, including "
        "with regard to the identification of content generated by "
        "artificial intelligence systems.",
        "Chapter III, Article 8",
        "Transparency and oversight",
        "Parties (states); organisations via national implementation"),
    "COE-ART9": (
        "Accountability and responsibility",
        "Each Party shall adopt or maintain measures to ensure accountability "
        "and responsibility for adverse impacts on human rights, democracy "
        "and the rule of law resulting from activities within the lifecycle "
        "of artificial intelligence systems.",
        "Chapter III, Article 9",
        "Accountability",
        "Parties (states); organisations via national implementation"),
    "COE-ART10": (
        "Equality and non-discrimination",
        "Each Party shall adopt or maintain measures with a view to "
        "ensuring that activities within the lifecycle of artificial "
        "intelligence systems respect equality, including gender equality, "
        "and the prohibition of discrimination, as provided under "
        "applicable international and domestic law; and undertakes to adopt "
        "or maintain measures aimed at overcoming inequalities to achieve "
        "fair, just and equitable outcomes.",
        "Chapter III, Article 10",
        "Equality and non-discrimination",
        "Parties (states); organisations via national implementation"),
    "COE-ART11": (
        "Privacy and personal data protection",
        "Each Party shall adopt or maintain measures to ensure that, with "
        "regard to activities within the lifecycle of artificial "
        "intelligence systems: (a) privacy rights of individuals and their "
        "personal data are protected, including through applicable domestic "
        "and international laws, standards and frameworks; and (b) "
        "effective guarantees and safeguards have been put in place for "
        "individuals, in accordance with applicable domestic and "
        "international legal obligations.",
        "Chapter III, Article 11",
        "Privacy and data protection",
        "Parties (states); organisations via national implementation"),
    "COE-ART12": (
        "Reliability",
        "Each Party shall take, as appropriate, measures to promote the "
        "reliability of artificial intelligence systems and trust in their "
        "outputs, which could include requirements related to adequate "
        "quality and security throughout the lifecycle of artificial "
        "intelligence systems.",
        "Chapter III, Article 12",
        "Reliability",
        "Parties (states); organisations via national implementation"),
    "COE-ART13": (
        "Safe innovation",
        "With a view to fostering innovation while avoiding adverse impacts "
        "on human rights, democracy and the rule of law, each Party is "
        "called upon to enable, as appropriate, the establishment of "
        "controlled environments for developing, experimenting and testing "
        "artificial intelligence systems under the supervision of its "
        "competent authorities.",
        "Chapter III, Article 13",
        "Safe innovation",
        "Parties (states); organisations using controlled environments"),
    "COE-ART14": (
        "Remedies",
        "Each Party shall, to the extent remedies are required by its "
        "international obligations and consistent with its domestic legal "
        "system, adopt or maintain measures to ensure the availability of "
        "accessible and effective remedies for violations of human rights "
        "resulting from activities within the lifecycle of artificial "
        "intelligence systems, including measures to ensure that relevant "
        "information regarding AI systems which have the potential to "
        "significantly affect human rights and their relevant usage is "
        "documented, provided to bodies authorised to access that "
        "information and, where appropriate, made available or communicated "
        "to affected persons; that the information is sufficient for "
        "affected persons to contest the decision(s) made or substantially "
        "informed by the use of the system; and an effective possibility "
        "for persons concerned to lodge a complaint to competent "
        "authorities.",
        "Chapter IV, Article 14",
        "Remedies",
        "Parties (states); organisations via national implementation"),
    "COE-ART15": (
        "Procedural safeguards",
        "Each Party shall ensure that, where an artificial intelligence "
        "system significantly impacts upon the enjoyment of human rights, "
        "effective procedural guarantees, safeguards and rights, in "
        "accordance with applicable international and domestic law, are "
        "available to persons affected thereby; and shall seek to ensure "
        "that, as appropriate for the context, persons interacting with "
        "artificial intelligence systems are notified that they are "
        "interacting with such systems rather than with a human.",
        "Chapter IV, Article 15",
        "Procedural safeguards",
        "Parties (states); organisations via national implementation"),
    "COE-ART16": (
        "Risk and impact management framework",
        "Each Party shall, taking into account the principles in Chapter "
        "III, adopt or maintain measures for the identification, "
        "assessment, prevention and mitigation of risks posed by artificial "
        "intelligence systems by considering actual and potential impacts "
        "to human rights, democracy and the rule of law. Such measures "
        "shall be graduated and differentiated, take due account of context "
        "and intended use, severity and probability of potential impacts, "
        "and the perspectives of relevant stakeholders; apply iteratively "
        "throughout the lifecycle; include monitoring for risks and adverse "
        "impacts; include documentation of risks, actual and potential "
        "impacts, and the risk management approach; and require, where "
        "appropriate, testing of AI systems before first use and when "
        "significantly modified. Each Party shall also assess the need for "
        "a moratorium or ban or other appropriate measures in respect of "
        "certain uses of AI systems where it considers such uses "
        "incompatible with respect for human rights, democracy or the rule "
        "of law.",
        "Chapter V, Article 16",
        "Risk and impact management",
        "Parties (states); organisations via national implementation"),
    "COE-ART19": (
        "Public consultation",
        "Each Party shall seek to ensure that important questions raised in "
        "relation to artificial intelligence systems are, as appropriate, "
        "duly considered through public discussion and multistakeholder "
        "consultation in the light of social, economic, legal, ethical, "
        "environmental and other relevant implications.",
        "Chapter VI, Article 19",
        "Public consultation",
        "Parties (states); organisations via national implementation"),
    "COE-ART20": (
        "Digital literacy and skills",
        "Each Party shall encourage and promote adequate digital literacy "
        "and digital skills for all segments of the population, including "
        "specific expert skills for those responsible for the "
        "identification, assessment, prevention and mitigation of risks "
        "posed by artificial intelligence systems.",
        "Chapter VI, Article 20",
        "Digital literacy",
        "Parties (states); organisations via national implementation"),
    "COE-ART26": (
        "Effective oversight mechanisms",
        "Each Party shall establish or designate one or more effective "
        "mechanisms to oversee compliance with the obligations in this "
        "Convention, exercising their duties independently and impartially, "
        "with the necessary powers, expertise and resources to effectively "
        "fulfil their tasks.",
        "Chapter VII, Article 26",
        "Oversight",
        "Parties (states)"),
}


def coe(req_id, control, strength, gap, evidence, rationale):
    text, article, theme, applies_to = COE_REQS[req_id][1:5]
    return row(req_id, text, article, theme, applies_to, control,
               strength, gap, evidence, rationale, COE_URL)


COE_ROWS = [
    coe("COE-ART4", "6.1.2", "Partial",
        "Clause 6.1.2 is the AI risk assessment process; human-rights "
        "risks can be assessed within it, but assessment does not itself "
        "ensure consistency with human-rights obligations.",
        "AI risk assessment covering human-rights risks; risk register "
        "entries.",
        "Article 4 requires measures ensuring AI lifecycle activities are "
        "consistent with human-rights obligations; the risk assessment "
        "process is where an organisation identifies threats to those "
        "rights."),
    coe("COE-ART4", "6.1.4", "Partial",
        "Clause 6.1.4 is an impact-assessment process; it can assess "
        "impacts on human rights, but it is a process duty, not a duty "
        "to comply with human-rights law.",
        "AI system impact assessment covering human-rights impacts.",
        "Article 4 is about consistency with human-rights obligations; "
        "an impact assessment partly evidences that the organisation "
        "examined the rights effects of its systems."),
    coe("COE-ART4", "4.2", "Partial",
        "Clause 4.2 requires identifying the people and groups with a "
        "stake in the organisation's AI use and which of their needs must "
        "be addressed; identification does not itself protect their rights.",
        "Interested-party register including affected persons and "
        "rights-holders.",
        "Article 4 centres on the rights of persons affected by AI "
        "systems; identifying those persons and their needs is the "
        "first step, and 4.2 partly evidences it."),
    coe("COE-ART5", "6.1.4", "Partial",
        "Clause 6.1.4 is an impact-assessment process; it can assess "
        "impacts on democratic processes and the rule of law, but an "
        "organisation's assessment does not itself protect democratic "
        "institutions.",
        "AI system impact assessment covering impacts on democratic "
        "processes, public debate and access to justice.",
        "Article 5 requires measures against AI uses that undermine "
        "democratic institutions and processes; an impact assessment "
        "partly evidences that those effects were examined."),
    coe("COE-ART5", "A.5.5", "Partial",
        "A.5.5 is the package's society-scale impact lens; it covers "
        "assessing broad societal impacts, including on democratic "
        "processes, but not measures to protect them.",
        "Society-scale impact analysis covering democratic-process "
        "impacts.",
        "Article 5's object (democratic institutions, public debate, "
        "free formation of opinions) is a society-scale impact; A.5.5 "
        "partly evidences attention to it."),
    coe("COE-ART5", "6.1.2", "Partial",
        "Clause 6.1.2 is the AI risk assessment process; risks to "
        "democratic processes can be assessed within it, but assessment "
        "is not protection.",
        "AI risk assessment covering risks to democratic processes and "
        "the rule of law.",
        "Article 5 requires measures against AI uses that undermine "
        "democratic processes; the risk assessment process is where an "
        "organisation identifies those risks."),
    coe("COE-ART7", "6.1.4", "Partial",
        "Clause 6.1.4 is an impact-assessment process; it can assess "
        "impacts on dignity and autonomy, but it does not itself respect "
        "them.",
        "AI system impact assessment covering dignity and autonomy "
        "impacts.",
        "Article 7 requires measures to respect human dignity and "
        "individual autonomy; an impact assessment partly evidences "
        "that those effects were examined."),
    coe("COE-ART7", "A.5.4", "Partial",
        "A.5.4 is the documented per-system impact analysis; it records "
        "impacts on dignity and autonomy but does not itself secure "
        "respect for them.",
        "Per-system impact analysis documenting dignity and autonomy "
        "impacts.",
        "Article 7 is about dignity and autonomy in relation to AI "
        "lifecycle activities; a documented per-system analysis partly "
        "evidences that those impacts were considered for the system."),
    coe("COE-ART8", "7.4", "Partial",
        "Clause 7.4 is the communication duty; a communication plan can "
        "carry transparency disclosures, but it does not prescribe "
        "identification of AI-generated content or oversight "
        "requirements.",
        "Communication plan covering AI-system transparency disclosures; "
        "AI-generated content identification notices.",
        "Article 8 requires adequate transparency and oversight "
        "requirements, including identification of AI-generated content; "
        "the communication duty is the management-system channel for "
        "that disclosure."),
    coe("COE-ART8", "A.8.5", "Partial",
        "A.8.5, as used in this package, is sharing defined AI-system "
        "information with interested parties; sharing is not the same as "
        "oversight requirements tailored to context and risk.",
        "Published AI-system information for interested parties; "
        "transparency disclosures.",
        "Article 8 requires transparency tailored to context and risk; "
        "sharing AI-system information partly evidences that "
        "transparency."),
    coe("COE-ART8", "A.8.2", "Partial",
        "A.8.2, as used in this package, is providing information to "
        "users of an AI system; it covers user-facing information, "
        "including identification of AI-generated content, but not "
        "oversight requirements.",
        "User-facing notices identifying AI-generated content.",
        "Article 8 expressly includes identification of content "
        "generated by AI systems; user-facing information is the direct "
        "counterpart for that limb."),
    coe("COE-ART8", "A.6.2.7", "Partial",
        "A.6.2.7, as used in this package, covers public documentation "
        "for AI systems; public documentation supports transparency but "
        "is not an oversight requirement.",
        "Public documentation for the AI system; transparency records.",
        "Article 8 requires transparency requirements tailored to "
        "context and risk; public documentation partly evidences that "
        "transparency."),
    coe("COE-ART9", "5.1", "Partial",
        "Clause 5.1 is top-management leadership and commitment; "
        "leadership commitment can establish accountability, but it does "
        "not itself make any actor accountable for a specific adverse "
        "impact.",
        "Top-management accountability statements for AI systems.",
        "Article 9 requires measures ensuring accountability and "
        "responsibility for adverse impacts; top-management leadership "
        "is the management-system anchor for that accountability."),
    coe("COE-ART9", "5.3", "Partial",
        "Clause 5.3 assigns roles, responsibilities and authorities; "
        "assignment makes accountability attributable, but it does not "
        "cover responsibility for adverse impacts as such.",
        "Role chart with named accountability for adverse impacts of "
        "each AI system.",
        "Article 9 ties accountability to adverse impacts; assigning "
        "responsibility for each system to a named role partly "
        "evidences it."),
    coe("COE-ART9", "10.2", "Partial",
        "Clause 10.2 is nonconformity and corrective action; it covers "
        "correcting nonconformities after they are found, but it is not "
        "a responsibility regime for adverse impacts on rights, "
        "democracy or the rule of law.",
        "Nonconformity and corrective action records for AI system "
        "adverse impacts.",
        "Article 9 requires responsibility for adverse impacts; "
        "corrective action is the mechanism by which an organisation "
        "responds to an impact once found."),
    coe("COE-ART9", "9.3.1", "Partial",
        "Clause 9.3.1 is top-management review of the management system "
        "at planned intervals; review can hold the organisation to "
        "account, but it is a periodic review, not continuous "
        "accountability for adverse impacts.",
        "Management review records covering AI system adverse impacts.",
        "Article 9 requires accountability for adverse impacts; "
        "management review is the mechanism by which top management "
        "examines whether adverse impacts are being addressed."),
    coe("COE-ART10", "6.1.2", "Partial",
        "Clause 6.1.2 is the AI risk assessment process; discrimination "
        "and bias risks can be assessed within it, but assessment does "
        "not itself ensure equality or overcome inequalities.",
        "AI risk assessment covering discrimination, bias and equality "
        "risks; risk register entries.",
        "Article 10 requires measures ensuring AI activities respect "
        "equality and non-discrimination; the risk assessment process "
        "is where an organisation identifies discrimination risks."),
    coe("COE-ART10", "A.7.4", "Partial",
        "A.7.4, as used in this package, is data quality; data quality "
        "work can surface bias in training data, but it does not itself "
        "ensure fair outcomes or overcome inequalities.",
        "Data quality assessments covering bias in training data; "
        "data-quality requirements.",
        "Article 10 covers equality and non-discrimination, including "
        "overcoming inequalities; biased data is a principal source of "
        "discriminatory outcomes, and data quality work partly "
        "evidences attention to it."),
    coe("COE-ART10", "6.1.4", "Partial",
        "Clause 6.1.4 is an impact-assessment process; it can assess "
        "equality impacts, but it does not itself secure fair, just and "
        "equitable outcomes.",
        "AI system impact assessment covering equality and "
        "non-discrimination impacts.",
        "Article 10 requires measures for fair, just and equitable "
        "outcomes; an impact assessment partly evidences that equality "
        "effects were examined."),
    coe("COE-ART11", "A.7.2", "Partial",
        "A.7.2, as used in this package, is data management for "
        "development; managing data supports privacy protection, but it "
        "is not itself a privacy-rights regime.",
        "Data management procedures covering personal data; dataset "
        "inventory with privacy flags.",
        "Article 11 requires privacy rights and personal data to be "
        "protected in AI lifecycle activities; data management is the "
        "operational core of that protection."),
    coe("COE-ART11", "A.7.3", "Partial",
        "A.7.3, as used in this package, covers data sources and owners; "
        "knowing sources and owners supports privacy safeguards, but it "
        "does not itself protect privacy rights.",
        "Data source and ownership records; personal-data source "
        "register.",
        "Article 11 requires effective guarantees and safeguards for "
        "individuals; knowing where personal data comes from and who "
        "owns it partly evidences those safeguards."),
    coe("COE-ART11", "A.7.5", "Partial",
        "A.7.5, as used in this package, is data provenance; provenance "
        "traces personal data, but it does not itself protect privacy "
        "rights or provide safeguards.",
        "Data provenance records for personal data; lineage "
        "documentation.",
        "Article 11 requires privacy protection throughout AI lifecycle "
        "activities; data provenance partly evidences traceability of "
        "personal data."),
    coe("COE-ART11", "6.1.2", "Partial",
        "Clause 6.1.2 is the AI risk assessment process; privacy risks "
        "can be assessed within it, but assessment is not protection.",
        "AI risk assessment covering privacy and personal-data risks.",
        "Article 11 requires measures ensuring privacy rights and "
        "personal data are protected; the risk assessment process is "
        "where an organisation identifies privacy risks."),
    coe("COE-ART12", "A.6.2.4", "Partial",
        "A.6.2.4, as used in this package, is validation - independent "
        "assessment against thresholds; validation can evidence quality "
        "and reliability at a point in time, but it does not cover the "
        "whole lifecycle.",
        "AI system validation records; quality and security assessment "
        "records.",
        "Article 12 promotes reliability and trust in outputs, "
        "including quality and security throughout the lifecycle; "
        "validation partly evidences that the system was checked "
        "against those expectations."),
    coe("COE-ART12", "9.1", "Partial",
        "Clause 9.1 is monitoring, measurement, analysis and evaluation; "
        "monitoring can detect reliability degradation in operation, but "
        "it does not make outputs reliable.",
        "Monitoring records for AI system quality and output "
        "reliability.",
        "Article 12 applies throughout the lifecycle; ongoing monitoring "
        "is the mechanism for detecting when a system stops being "
        "reliable."),
    coe("COE-ART12", "8.1", "Partial",
        "Clause 8.1 is operational planning and control; operational "
        "controls can embed quality and security requirements, but the "
        "clause does not itself define reliability.",
        "Operational procedures with quality and security criteria for "
        "AI systems.",
        "Article 12 could include requirements on adequate quality and "
        "security throughout the lifecycle; operational planning and "
        "control is where those requirements are applied in operation."),
    coe("COE-ART13", "8.1", "Partial",
        "Clause 8.1 is operational planning and control; controlled "
        "operation can include a controlled environment for testing, but "
        "the clause does not require one or supervision by a competent "
        "authority.",
        "Controlled-environment procedures for developing, experimenting "
        "and testing AI systems; test plans.",
        "Article 13 calls for controlled environments for developing, "
        "experimenting and testing AI systems under supervision; "
        "operational planning and control is where such an environment "
        "is run."),
    coe("COE-ART13", "A.6.2.5", "Partial",
        "A.6.2.5, as used in this package, is release confirmation - a "
        "pre-deployment gate; a release gate can be the exit from a "
        "controlled environment, but it is not the environment itself.",
        "Release confirmation records; pre-release test completion "
        "checklists.",
        "Article 13 is about testing before wider use under "
        "supervision; a release confirmation partly evidences that "
        "testing was completed before the system was made available."),
    coe("COE-ART14", "A.8.3", "Partial",
        "A.8.3, as used in this package, covers reporting AI system "
        "problems; reporting problems is a precondition for remedy, but "
        "it is not itself an accessible and effective remedy.",
        "AI system problem reports; incident reporting records.",
        "Article 14 requires accessible and effective remedies for "
        "human-rights violations, supported by documented information; "
        "reporting problems is the first step toward a remedy."),
    coe("COE-ART14", "A.8.4", "Partial",
        "A.8.4, as used in this package, covers communicating incidents "
        "to defined recipients with deadlines; communicating to affected "
        "persons supports their ability to seek a remedy, but it is not "
        "the remedy itself.",
        "Incident communications to affected persons; complaint "
        "acknowledgement records.",
        "Article 14(2) requires information to be made available or "
        "communicated to affected persons so they can contest "
        "decisions; communicating incidents partly evidences that."),
    coe("COE-ART14", "A.8.5", "Partial",
        "A.8.5, as used in this package, is sharing defined AI-system "
        "information with interested parties; sharing supports an "
        "affected person's ability to contest a decision, but it is not "
        "a remedy or a complaint mechanism.",
        "AI-system information shared with affected persons; disclosure "
        "records.",
        "Article 14(2)(a)-(b) requires documented information sufficient "
        "for affected persons to contest decisions; sharing that "
        "information partly evidences it."),
    coe("COE-ART14", "A.3.3", "Partial",
        "A.3.3, as used in this package, is an internal reporting channel; "
        "a channel for raising concerns is a partial counterpart to a "
        "complaint mechanism, but it is internal, not a complaint to a "
        "competent authority.",
        "Reporting channel records; complaint handling log.",
        "Article 14(2)(c) requires an effective possibility to lodge a "
        "complaint to competent authorities; an internal reporting "
        "channel partly evidences that concerns can be raised."),
    coe("COE-ART14", "7.4", "Partial",
        "Clause 7.4 is the communication duty; communication can carry "
        "the information Article 14 requires, but it does not itself "
        "provide a remedy.",
        "Communication plan covering remedy information for affected "
        "persons.",
        "Article 14 requires information to be documented and, where "
        "appropriate, made available or communicated to affected "
        "persons; the communication duty is the channel for that."),
    coe("COE-ART15", "A.8.2", "Partial",
        "A.8.2, as used in this package, is providing information to "
        "users of an AI system; it covers notifying persons that they "
        "are interacting with an AI system, but not the procedural "
        "guarantees and rights for significantly affected persons.",
        "User-facing notices that the person is interacting with an AI "
        "system rather than a human.",
        "Article 15(2) requires persons interacting with AI systems to "
        "be notified that they are doing so; user-facing information is "
        "the direct counterpart."),
    coe("COE-ART15", "7.4", "Partial",
        "Clause 7.4 is the communication duty; communication can carry "
        "interaction notices and procedural information, but it does not "
        "itself provide procedural guarantees.",
        "Communication plan covering interaction notices and procedural "
        "safeguard information.",
        "Article 15 requires procedural guarantees and notification of "
        "interaction; the communication duty is the channel for the "
        "notification limb."),
    coe("COE-ART15", "A.9.4", "Partial",
        "A.9.4, as used in this package, constrains how an AI system may "
        "be used in decisions affecting people; use constraints support "
        "procedural safeguards, but they are not the safeguards "
        "themselves.",
        "AI use policy constraining reliance on AI outputs in decisions "
        "significantly affecting persons.",
        "Article 15(1) requires effective procedural guarantees where a "
        "system significantly impacts human rights; constraints on how "
        "AI outputs may be used in such decisions partly evidence "
        "them."),
    coe("COE-ART16", "6.1.2", "Partial",
        "Clause 6.1.2 is the AI risk assessment process; Article 16 "
        "requires identification, assessment, prevention and mitigation "
        "of risks to human rights, democracy and the rule of law, and "
        "assessment is the first of those steps.",
        "AI risk assessments covering human-rights, democracy and "
        "rule-of-law risks; risk register.",
        "Article 16(1)-(2) requires measures for the identification, "
        "assessment, prevention and mitigation of risks; the risk "
        "assessment process is the core of that framework."),
    coe("COE-ART16", "6.1.3", "Partial",
        "Clause 6.1.3 is the AI risk treatment process; treatment covers "
        "prevention and mitigation, but it does not cover the "
        "moratorium-or-ban assessment in Article 16(4), which has no "
        "counterpart in the 69 mapped items.",
        "Risk treatment plans; prevention and mitigation measures "
        "recorded.",
        "Article 16 requires prevention and mitigation of risks; risk "
        "treatment planning partly evidences that risks are acted on. "
        "The Article 16(4) moratorium/ban assessment is recorded here "
        "as having no counterpart."),
    coe("COE-ART16", "6.1.4", "Partial",
        "Clause 6.1.4 is an impact-assessment process; it can assess "
        "actual and potential impacts on human rights, democracy and the "
        "rule of law, but it is one process, not the graduated, "
        "iterative framework Article 16 requires.",
        "AI system impact assessments covering human-rights, democracy "
        "and rule-of-law impacts.",
        "Article 16 requires measures considering actual and potential "
        "impacts; an impact assessment partly evidences that those "
        "impacts were identified and assessed."),
    coe("COE-ART16", "8.2", "Partial",
        "Clause 8.2 is the operational AI risk assessment; it applies "
        "risk assessment in operation, but Article 16 requires the "
        "framework at every lifecycle phase and iteratively.",
        "Operational AI risk assessments; risk reviews at phase gates.",
        "Article 16(2)(d) requires the framework to apply iteratively "
        "throughout the lifecycle; the operational assessment is the "
        "in-operation limb."),
    coe("COE-ART16", "8.3", "Partial",
        "Clause 8.3 is operational AI risk treatment; it treats risks "
        "found in operation, but Article 16 also requires prevention "
        "and mitigation at design and development.",
        "Operational risk treatment records; mitigation implementation "
        "logs.",
        "Article 16 requires prevention and mitigation of risks; "
        "operational treatment partly evidences that risks found in "
        "operation are addressed."),
    coe("COE-ART16", "9.1", "Partial",
        "Clause 9.1 is monitoring, measurement, analysis and evaluation; "
        "monitoring is required by Article 16(2)(e), but monitoring "
        "alone is not the risk and impact management framework.",
        "Monitoring records for risks and adverse impacts to human "
        "rights, democracy and the rule of law.",
        "Article 16(2)(e) requires monitoring for risks and adverse "
        "impacts; 9.1 partly evidences that monitoring."),
    coe("COE-ART16", "A.5.3", "Partial",
        "A.5.3, as used in this package, is the documented, approved "
        "assessment report; Article 16(2)(f) requires documentation of "
        "risks, impacts and the risk management approach, which a "
        "documented report partly evidences.",
        "Documented risk and impact assessment reports, approved and "
        "retained.",
        "Article 16(2)(f) requires documentation of risks, actual and "
        "potential impacts, and the risk management approach; a "
        "documented assessment report is the record of that."),
    coe("COE-ART16", "A.5.4", "Partial",
        "A.5.4 is the documented per-system impact analysis; it records "
        "impacts per system, but Article 16 requires a graduated, "
        "differentiated framework across the lifecycle, not only "
        "per-system analysis.",
        "Per-system impact analyses documenting actual and potential "
        "impacts.",
        "Article 16 requires measures considering actual and potential "
        "impacts to human rights, democracy and the rule of law; a "
        "per-system analysis partly evidences that consideration."),
    coe("COE-ART19", "4.2", "Partial",
        "Clause 4.2 requires identifying the people and groups with a "
        "stake in the organisation's AI use; identifying stakeholders "
        "is a precondition for consulting them, but it is not public "
        "discussion or multistakeholder consultation.",
        "Interested-party register; stakeholder consultation lists.",
        "Article 19 requires important questions to be considered "
        "through public discussion and multistakeholder consultation; "
        "identifying the stakeholders to consult partly evidences the "
        "consultation limb."),
    coe("COE-ART20", "7.2", "Partial",
        "Clause 7.2 is competence, and as used in this package it covers "
        "AI literacy of staff; digital literacy and expert skills for "
        "risk work are a competence matter, but 7.2 covers staff "
        "competence, not digital literacy for all segments of the "
        "population.",
        "Competence records for AI risk roles; AI literacy training "
        "records; digital skills training records.",
        "Article 20 requires digital literacy and specific expert "
        "skills for those responsible for risk identification, "
        "assessment, prevention and mitigation; competence partly "
        "evidences the expert-skills limb."),
    coe("COE-ART26", "9.2", "Partial",
        "Clause 9.2 is internal audit; internal audit is an oversight "
        "mechanism, but it is internal, not the independent and "
        "impartial mechanism Article 26 requires, and it lacks the "
        "powers of a competent oversight body.",
        "Internal audit programme and reports for the AI management "
        "system.",
        "Article 26 requires effective mechanisms to oversee compliance, "
        "exercised independently and impartially; internal audit is "
        "the closest organisational analogue, with the independence gap "
        "stated."),
    coe("COE-ART26", "5.3", "Partial",
        "Clause 5.3 assigns roles, responsibilities and authorities; "
        "assigning oversight responsibility to a role partly evidences "
        "an oversight mechanism, but a role assignment is not an "
        "independent mechanism with powers and resources.",
        "Role chart assigning oversight responsibility; oversight role "
        "descriptions.",
        "Article 26 requires mechanisms with powers, expertise and "
        "resources; assigning oversight to a named role partly "
        "evidences that a mechanism exists."),
    coe("COE-ART26", "9.3.1", "Partial",
        "Clause 9.3.1 is top-management review of the management system "
        "at planned intervals; review is an oversight activity, but it "
        "is periodic and internal, not an independent oversight "
        "mechanism.",
        "Management review records covering compliance oversight.",
        "Article 26 requires effective oversight of compliance; "
        "management review partly evidences that compliance is "
        "examined at the top of the organisation."),
]


# ==================================================== UNESCO (2021)
# Recommendation on the Ethics of Artificial Intelligence, adopted by
# the UNESCO General Conference on 23 November 2021 (41st session).
# Principles (paras 25-47) and Policy Areas 1-3 (paras 50-77) only.
# The values (paras 13-24) are aspirational ideals that the principles
# operationalise, so they are NOT mapped as requirements. Policy Area 4
# and the remaining policy areas after Policy Area 3 are state-level
# and sectoral, so they are NOT mapped; see
# unesco-ai-ethics-RESEARCH.md.

UNESCO_REQS = {
    "UN-P25": (
        "Proportionality and Do No Harm",
        "No process related to the AI system lifecycle shall exceed what "
        "is necessary to achieve legitimate aims or objectives and should "
        "be appropriate to the context. In the event of possible harm to "
        "human beings, human rights and fundamental freedoms, communities "
        "and society at large or the environment and ecosystems, procedures "
        "for risk assessment and measures to preclude such harm should be "
        "ensured. The AI method chosen should be appropriate and "
        "proportional to achieve a given legitimate aim, should not "
        "infringe upon the foundational values, and should be based on "
        "rigorous scientific foundations. In scenarios where decisions have "
        "an irreversible or difficult-to-reverse impact or may involve life "
        "and death decisions, final human determination should apply. AI "
        "systems should not be used for social scoring or mass "
        "surveillance purposes.",
        "Section III.2, paras 25-26",
        "Proportionality and Do No Harm",
        "All AI actors; Member States"),
    "UN-P27": (
        "Safety and security",
        "Unwanted harms (safety risks), as well as vulnerabilities to "
        "attack (security risks) should be avoided and should be addressed, "
        "prevented and eliminated throughout the lifecycle of AI systems to "
        "ensure human, environmental and ecosystem safety and security. "
        "Safe and secure AI will be enabled by sustainable, "
        "privacy-protective data access frameworks that foster better "
        "training and validation of AI models utilizing quality data.",
        "Section III.2, para 27",
        "Safety and security",
        "All AI actors; Member States"),
    "UN-P28": (
        "Fairness and non-discrimination",
        "AI actors should promote social justice and safeguard fairness "
        "and non-discrimination of any kind in compliance with "
        "international law, ensuring benefits are available and accessible "
        "to all, taking into consideration the specific needs of different "
        "age groups, cultural systems, language groups, persons with "
        "disabilities, girls and women, and disadvantaged, marginalized "
        "and vulnerable people. AI actors should make all reasonable "
        "efforts to minimize and avoid reinforcing or perpetuating "
        "discriminatory or biased applications and outcomes throughout "
        "the lifecycle. Effective remedy should be available against "
        "discrimination and biased algorithmic determination. Digital and "
        "knowledge divides within and between countries need to be "
        "addressed throughout an AI system lifecycle.",
        "Section III.2, paras 28-30",
        "Fairness and non-discrimination",
        "All AI actors; Member States"),
    "UN-P31": (
        "Sustainability",
        "The continuous assessment of the human, social, cultural, "
        "economic and environmental impact of AI technologies should be "
        "carried out with full cognizance of the implications of AI "
        "technologies for sustainability as a set of constantly evolving "
        "goals across a range of dimensions, such as currently identified "
        "in the Sustainable Development Goals (SDGs) of the United "
        "Nations.",
        "Section III.2, para 31",
        "Sustainability",
        "All AI actors; Member States"),
    "UN-P32": (
        "Right to Privacy, and Data Protection",
        "Privacy, a right essential to the protection of human dignity, "
        "human autonomy and human agency, must be respected, protected "
        "and promoted throughout the lifecycle of AI systems. Data for AI "
        "systems should be collected, used, shared, archived and deleted "
        "in ways consistent with international law and relevant legal "
        "frameworks. Adequate data protection frameworks and governance "
        "mechanisms should be established, protected by judicial systems. "
        "Algorithmic systems require adequate privacy impact assessments, "
        "which also include societal and ethical considerations, and an "
        "innovative use of the privacy by design approach.",
        "Section III.2, paras 32-34",
        "Privacy and data protection",
        "All AI actors; Member States"),
    "UN-P35": (
        "Human oversight and determination",
        "Member States should ensure that it is always possible to "
        "attribute ethical and legal responsibility for any stage of the "
        "lifecycle of AI systems, as well as in cases of remedy related "
        "to AI systems, to physical persons or to existing legal entities. "
        "Humans may choose to rely on AI systems for reasons of efficacy, "
        "but the decision to cede control in limited contexts remains "
        "that of humans. An AI system can never replace ultimate human "
        "responsibility and accountability. As a rule, life and death "
        "decisions should not be ceded to AI systems.",
        "Section III.2, paras 35-36",
        "Human oversight and determination",
        "All AI actors; Member States"),
    "UN-P37": (
        "Transparency and explainability",
        "The transparency and explainability of AI systems are often "
        "essential preconditions to ensure the respect, protection and "
        "promotion of human rights, fundamental freedoms and ethical "
        "principles. Transparency is necessary for relevant national and "
        "international liability regimes to work effectively. People should "
        "be fully informed when a decision is informed by or is made on "
        "the basis of AI algorithms, including when it affects their "
        "safety or human rights, and should have the opportunity to "
        "request explanatory information. Individuals should be able to "
        "access the reasons for a decision affecting their rights and "
        "freedoms, and have the option of making submissions to a "
        "designated staff member able to review and correct the decision. "
        "AI actors should inform users when a product or service is "
        "provided directly or with the assistance of AI systems. "
        "Explainability refers to making intelligible and providing "
        "insight into the outcome of AI systems, including the "
        "understandability of the input, output and the functioning of "
        "each algorithmic building block.",
        "Section III.2, paras 37-41",
        "Transparency and explainability",
        "All AI actors; Member States"),
    "UN-P42": (
        "Responsibility and accountability",
        "AI actors and Member States should respect, protect and promote "
        "human rights and fundamental freedoms, and promote the protection "
        "of the environment and ecosystems, assuming their respective "
        "ethical and legal responsibility in accordance with national and "
        "international law. The ethical responsibility and liability for "
        "decisions and actions based in any way on an AI system should "
        "always ultimately be attributable to AI actors corresponding to "
        "their role in the lifecycle. Appropriate oversight, impact "
        "assessment, audit and due diligence mechanisms, including "
        "whistle-blowers' protection, should be developed to ensure "
        "accountability for AI systems and their impact throughout their "
        "lifecycle. Both technical and institutional designs should ensure "
        "auditability and traceability of AI systems.",
        "Section III.2, paras 42-43",
        "Responsibility and accountability",
        "All AI actors; Member States"),
    "UN-P44": (
        "Awareness and literacy",
        "Public awareness and understanding of AI technologies and the "
        "value of data should be promoted through open and accessible "
        "education, civic engagement, digital skills and AI ethics "
        "training, media and information literacy and training led jointly "
        "by governments, intergovernmental organizations, civil society, "
        "academia, the media, community leaders and the private sector, "
        "so that all members of society can take informed decisions about "
        "their use of AI systems and be protected from undue influence. "
        "Learning about the impact of AI systems should include learning "
        "about, through and for human rights and fundamental freedoms.",
        "Section III.2, paras 44-45",
        "Awareness and literacy",
        "All AI actors; Member States"),
    "UN-P46": (
        "Multi-stakeholder and adaptive governance and collaboration",
        "Participation of different stakeholders throughout the AI system "
        "lifecycle is necessary for inclusive approaches to AI governance, "
        "enabling the benefits to be shared by all, and to contribute to "
        "sustainable development. Stakeholders include governments, "
        "intergovernmental organizations, the technical community, civil "
        "society, researchers and academia, media, education, "
        "policy-makers, private sector companies, human rights "
        "institutions and equality bodies, anti-discrimination monitoring "
        "bodies, and groups for youth and children. The adoption of open "
        "standards and interoperability to facilitate collaboration should "
        "be in place. Measures should be adopted to take into account "
        "shifts in technologies, the emergence of new groups of "
        "stakeholders, and to allow meaningful participation by "
        "marginalized groups, communities and individuals.",
        "Section III.2, paras 46-47",
        "Multi-stakeholder governance",
        "All AI actors; Member States"),
    "UN-PA1": (
        "Ethical Impact Assessment",
        "Member States should introduce frameworks for impact assessments, "
        "such as ethical impact assessment, to identify and assess "
        "benefits, concerns and risks of AI systems, as well as "
        "appropriate risk prevention, mitigation and monitoring measures. "
        "Such impact assessments should identify impacts on human rights "
        "and fundamental freedoms, in particular the rights of marginalized "
        "and vulnerable people, labour rights, the environment and "
        "ecosystems and ethical and social implications, and facilitate "
        "citizen participation. Member States and private sector companies "
        "should develop due diligence and oversight mechanisms to identify, "
        "prevent, mitigate and account for how they address the impact of "
        "AI systems on human rights, rule of law and inclusive societies. "
        "Member States and business enterprises should implement "
        "appropriate measures to monitor all phases of an AI system "
        "lifecycle, including the functioning of algorithms used for "
        "decision-making, the data, and the AI actors involved. Governments "
        "should adopt a regulatory framework setting out a procedure, "
        "particularly for public authorities, to carry out ethical impact "
        "assessments on AI systems to predict consequences, mitigate "
        "risks, avoid harmful consequences, facilitate citizen "
        "participation and address societal challenges, with appropriate "
        "oversight mechanisms including auditability, traceability and "
        "explainability.",
        "Section IV, Policy Area 1, paras 50-53",
        "Ethical impact assessment",
        "Member States; private sector companies"),
    "UN-PA2": (
        "Ethical Governance and Stewardship",
        "Member States should ensure that AI governance mechanisms are "
        "inclusive, transparent, multidisciplinary, multilateral and "
        "multi-stakeholder, including anticipation, effective protection, "
        "monitoring of impact, enforcement and redress. Harms caused "
        "through AI systems should be investigated and redressed through "
        "strong enforcement mechanisms and remedial actions, with the "
        "auditability and traceability of AI systems promoted to this end. "
        "Member States are encouraged to develop national and regional AI "
        "strategies and soft-governance certification mechanisms with "
        "different levels of audit of systems, data and adherence to "
        "ethical guidelines, including regular monitoring and "
        "re-certification. Member States should encourage public entities, "
        "private sector companies and civil society organisations to "
        "involve different stakeholders in AI governance and to consider "
        "adding the role of an independent AI Ethics Officer or other "
        "mechanism to oversee ethical impact assessment, auditing and "
        "continuous monitoring. Member States should develop, review and "
        "adapt regulatory frameworks to achieve accountability and "
        "responsibility for the content and outcomes of AI systems at the "
        "different phases of their lifecycle, including liability "
        "frameworks, with ultimate responsibility always lying with "
        "natural or legal persons and never with AI systems themselves. "
        "Member States should set clear requirements for AI system "
        "transparency and explainability to help ensure trustworthiness "
        "of the full AI system lifecycle.",
        "Section IV, Policy Area 2, paras 54-70",
        "Ethical governance and stewardship",
        "Member States; public entities; private sector companies"),
    "UN-PA3": (
        "Data Policy",
        "Member States should work to develop data governance strategies "
        "that ensure the continual evaluation of the quality of training "
        "data for AI systems, including the adequacy of data collection "
        "and selection processes, proper data security and protection "
        "measures, and feedback mechanisms. Member States should put in "
        "place appropriate safeguards to protect the right to privacy, "
        "adopt or enforce legislative frameworks providing appropriate "
        "protection, strongly encourage all AI actors to carry out "
        "adequate privacy impact assessments as part of ethical impact "
        "assessments and to apply privacy by design, and ensure "
        "individuals retain rights over their personal data, including "
        "transparency, safeguards for sensitive data, data protection, "
        "accountability schemes, enjoyment of data subjects' rights and "
        "access to and erasure of personal data, and effective independent "
        "oversight. Member States should promote open data, quality and "
        "robust datasets for training, development and use of AI systems, "
        "and exercise vigilance in overseeing their collection and use.",
        "Section IV, Policy Area 3, paras 71-77",
        "Data policy",
        "Member States; all AI actors"),
}


def unesco(req_id, control, strength, gap, evidence, rationale):
    text, article, theme, applies_to = UNESCO_REQS[req_id][1:5]
    return row(req_id, text, article, theme, applies_to, control,
               strength, gap, evidence, rationale, UNESCO_URL)


UNESCO_ROWS = [
    unesco("UN-P25", "6.1.4", "Partial",
           "Clause 6.1.4 is an AI system impact-assessment process; it can "
           "assess whether a use is proportionate and what harm it may "
           "cause, but it does not itself prohibit disproportionate uses, "
           "social scoring or mass surveillance.",
           "AI system impact assessment covering proportionality and harm; "
           "assessment record of legitimate aims and less harmful "
           "alternatives.",
           "Paras 25-26 require risk assessment procedures and measures "
           "to preclude harm, and that the AI method be appropriate and "
           "proportional; an impact assessment partly evidences that "
           "proportionality was examined."),
    unesco("UN-P25", "A.5.4", "Partial",
           "A.5.4 is the documented per-system impact analysis; it records "
           "impacts per system, but it does not itself enforce "
           "proportionality or bar prohibited uses.",
           "Per-system impact analysis documenting proportionality and "
           "harm.",
           "Paras 25-26 require procedures to preclude harm from AI "
           "uses; a documented per-system analysis partly evidences that "
           "harm was considered for the system."),
    unesco("UN-P25", "5.3", "Partial",
           "Clause 5.3 assigns roles, responsibilities and authorities; "
           "it can place final human determination with a named role for "
           "life-and-death or irreversible decisions, but assignment alone "
           "does not guarantee human determination.",
           "Role chart assigning final human determination for "
           "high-stakes decisions; responsibility matrix.",
           "Para 26 requires final human determination for decisions with "
           "irreversible impact or life-and-death consequences; assigning "
           "that determination to a human role partly evidences it."),
    unesco("UN-P25", "A.9.4", "Partial",
           "A.9.4, as used in this package, constrains how an AI system "
           "may be used in decisions affecting people; use constraints can "
           "bar social scoring or mass surveillance uses, but the control "
           "is a use constraint, not a prohibition regime.",
           "AI use policy prohibiting social scoring and mass "
           "surveillance uses; use-limitation records.",
           "Para 26 states AI systems should not be used for social "
           "scoring or mass surveillance; constraints on how AI systems "
           "may be used are the direct organisational counterpart."),
    unesco("UN-P27", "8.1", "Partial",
           "Clause 8.1 is operational planning and control; it can embed "
           "safety and security controls in operation, but it does not "
           "itself define safety or security levels.",
           "Operational procedures with safety and security controls for "
           "AI systems.",
           "Para 27 requires safety risks and security vulnerabilities "
           "to be avoided, addressed, prevented and eliminated throughout "
           "the lifecycle; operational planning and control is where "
           "those properties are maintained in operation."),
    unesco("UN-P27", "8.2", "Partial",
           "Clause 8.2 is the operational AI risk assessment; it assesses "
           "risks including safety and security risks, but assessment is "
           "not itself safety.",
           "Operational AI risk assessments covering safety and security "
           "risks.",
           "Para 27 is a safety and security outcome; the operational "
           "risk assessment is the process that identifies safety and "
           "security risks to be managed."),
    unesco("UN-P27", "A.6.2.4", "Partial",
           "A.6.2.4, as used in this package, is validation - independent "
           "assessment against thresholds; validation can evidence safety "
           "and security at a point in time, including through quality "
           "data, but it does not cover the whole lifecycle.",
           "AI system validation records; validation against safety and "
           "security criteria using quality data.",
           "Para 27 links safe and secure AI to better training and "
           "validation of models utilising quality data; validation "
           "partly evidences that check."),
    unesco("UN-P27", "9.1", "Partial",
           "Clause 9.1 is monitoring, measurement, analysis and "
           "evaluation; monitoring can detect safety or security "
           "degradation in operation, but it does not make the system "
           "safe.",
           "Monitoring records for AI system safety and security "
           "performance.",
           "Para 27 applies throughout the lifecycle; ongoing monitoring "
           "is the mechanism for detecting when a system stops being "
           "safe or secure."),
    unesco("UN-P28", "6.1.2", "Partial",
           "Clause 6.1.2 is the AI risk assessment process; discrimination "
           "and bias risks can be assessed within it, but assessment does "
           "not itself ensure fairness or close digital divides.",
           "AI risk assessment covering discrimination, bias and fairness "
           "risks; risk register entries.",
           "Paras 28-30 require AI actors to minimise and avoid "
           "reinforcing discriminatory or biased outcomes; the risk "
           "assessment process is where an organisation identifies those "
           "risks."),
    unesco("UN-P28", "A.7.4", "Partial",
           "A.7.4, as used in this package, is data quality; data quality "
           "work can surface bias in training data, but it does not itself "
           "ensure fair outcomes or inclusive access.",
           "Data quality assessments covering bias in training data; "
           "data-quality requirements.",
           "Paras 28-29 require minimising discriminatory outcomes and "
           "inclusive access; biased data is a principal source of "
           "discriminatory outcomes, and data quality work partly "
           "evidences attention to it."),
    unesco("UN-P28", "10.2", "Partial",
           "Clause 10.2 is nonconformity and corrective action; it covers "
           "correcting a discriminatory outcome after it is found, but it "
           "is not itself an effective remedy regime against "
           "discrimination.",
           "Nonconformity and corrective action records for discriminatory "
           "outcomes; remedy records.",
           "Para 29 requires effective remedy against discrimination and "
           "biased algorithmic determination; corrective action is the "
           "mechanism by which an organisation responds once a "
           "discriminatory outcome is found."),
    unesco("UN-P28", "4.2", "Partial",
           "Clause 4.2 requires identifying the people and groups with a "
           "stake in the organisation's AI use; identifying affected "
           "groups is a precondition for inclusive access, but it does "
           "not itself provide it.",
           "Interested-party register including disadvantaged, "
           "marginalized and vulnerable groups; accessibility "
           "requirements.",
           "Paras 28-30 require benefits to be available and accessible "
           "to all, including vulnerable people; identifying those groups "
           "and their needs partly evidences inclusive access."),
    unesco("UN-P31", "A.5.5", "Partial",
           "A.5.5 is the package's society-scale impact lens; it covers "
           "assessing broad societal impacts, including sustainability "
           "impacts, but not the continuous assessment of sustainability "
           "across all dimensions that para 31 requires.",
           "Society-scale impact analysis covering sustainability "
           "dimensions; SDG considerations recorded.",
           "Para 31 requires continuous assessment of the human, social, "
           "cultural, economic and environmental impact of AI "
           "technologies against sustainability goals; A.5.5 partly "
           "evidences that assessment."),
    unesco("UN-P31", "6.1.4", "Partial",
           "Clause 6.1.4 is an impact-assessment process; it can assess "
           "sustainability impacts, but a single assessment is not the "
           "continuous assessment para 31 requires.",
           "AI system impact assessments covering sustainability impacts; "
           "periodic reassessment records.",
           "Para 31 requires continuous assessment of sustainability "
           "impacts; an impact-assessment process partly evidences that "
           "assessment."),
    unesco("UN-P32", "A.7.2", "Partial",
           "A.7.2, as used in this package, is data management for "
           "development; managing data supports privacy protection, but "
           "it is not itself a data protection framework or governance "
           "mechanism.",
           "Data management procedures covering personal data; dataset "
           "inventory with privacy flags.",
           "Paras 32-34 require data to be collected, used, shared, "
           "archived and deleted consistently with privacy law; data "
           "management is the operational core of that protection."),
    unesco("UN-P32", "A.7.3", "Partial",
           "A.7.3, as used in this package, covers data sources and "
           "owners; knowing sources and owners supports privacy "
           "safeguards, but it does not itself protect privacy rights.",
           "Data source and ownership records; personal-data source "
           "register.",
           "Paras 32-34 require adequate data protection frameworks; "
           "knowing where personal data comes from and who owns it "
           "partly evidences those safeguards."),
    unesco("UN-P32", "A.7.5", "Partial",
           "A.7.5, as used in this package, is data provenance; provenance "
           "traces personal data, but it does not itself protect privacy "
           "rights or provide safeguards.",
           "Data provenance records for personal data; lineage "
           "documentation.",
           "Paras 32-34 require privacy to be respected, protected and "
           "promoted throughout the lifecycle; data provenance partly "
           "evidences traceability of personal data."),
    unesco("UN-P32", "6.1.4", "Partial",
           "Clause 6.1.4 is an impact-assessment process; it can host a "
           "privacy impact assessment, including societal and ethical "
           "considerations, but it is not itself a data protection "
           "framework.",
           "Privacy impact assessments as part of AI system impact "
           "assessments; privacy-by-design records.",
           "Para 34 expressly requires adequate privacy impact "
           "assessments and privacy by design; an impact-assessment "
           "process partly evidences them."),
    unesco("UN-P35", "5.3", "Partial",
           "Clause 5.3 assigns roles, responsibilities and authorities; "
           "it can place ultimate human responsibility with a named role "
           "or legal entity, but assignment alone does not guarantee that "
           "responsibility is exercised.",
           "Role chart assigning ultimate human responsibility for each "
           "AI system; responsibility matrix.",
           "Para 35 requires ethical and legal responsibility to always "
           "be attributable to physical persons or existing legal "
           "entities; assigning that responsibility partly evidences it."),
    unesco("UN-P35", "A.4.6", "Partial",
           "A.4.6, as used in this package, is human corroboration and "
           "oversight data for AI-supported decisions; it covers human "
           "involvement in decisions, but not the attribution of ultimate "
           "responsibility for the whole lifecycle.",
           "Human-oversight records for AI-supported decisions; "
           "corroboration logs for high-stakes decisions.",
           "Para 36 requires the decision to cede control to remain "
           "human and ultimate responsibility to stay human; human "
           "corroboration partly evidences that human determination."),
    unesco("UN-P35", "5.1", "Partial",
           "Clause 5.1 is top-management leadership and commitment; "
           "leadership commitment can establish that responsibility stays "
           "human, but it does not itself attribute responsibility for a "
           "specific system.",
           "Top-management statements that ultimate responsibility for AI "
           "systems lies with natural or legal persons, never with the "
           "system itself.",
           "Paras 35-36 require responsibility to be attributable to "
           "persons or legal entities and never to the AI system; "
           "top-management commitment partly evidences that stance."),
    unesco("UN-P37", "7.4", "Partial",
           "Clause 7.4 is the communication duty; a communication plan can "
           "carry transparency disclosures, but it does not prescribe "
           "explainability of a specific decision or the reasons behind "
           "it.",
           "Communication plan covering AI-system transparency and "
           "explainability disclosures; user notification templates.",
           "Paras 37-41 require transparency and explainability as "
           "preconditions for rights protection and liability; the "
           "communication duty is the management-system channel for that "
           "disclosure."),
    unesco("UN-P37", "A.8.5", "Partial",
           "A.8.5, as used in this package, is sharing defined AI-system "
           "information with interested parties; sharing supports "
           "transparency, but it is not the same as explainability of a "
           "specific outcome.",
           "Published AI-system information for interested parties; "
           "transparency disclosures.",
           "Paras 37-39 require transparency to enable understanding and "
           "trust, including insight into how each stage of an AI system "
           "is put in place; sharing AI-system information partly "
           "evidences that."),
    unesco("UN-P37", "A.8.2", "Partial",
           "A.8.2, as used in this package, is providing information to "
           "users of an AI system; it covers informing users that a "
           "product or service is provided with AI assistance, but not "
           "the reasons behind a decision affecting their rights.",
           "User-facing notices that a product or service is provided "
           "with AI assistance; decision-explanation templates.",
           "Paras 38-39 require people to be informed when a decision is "
           "informed by or made on the basis of AI algorithms, and to be "
           "able to access the reasons; user-facing information is the "
           "direct counterpart."),
    unesco("UN-P37", "A.6.2.2", "Partial",
           "A.6.2.2, as used in this package, is a documented requirements "
           "specification for the AI system; it records inputs, outputs "
           "and the functioning of algorithmic building blocks internally, "
           "but it is internal documentation, not an explanation to the "
           "affected person.",
           "AI system requirements specification documenting inputs, "
           "outputs and algorithmic building blocks.",
           "Para 40 defines explainability as understandability of the "
           "input, output and functioning of each algorithmic building "
           "block; a requirements specification is where that "
           "understandability is documented."),
    unesco("UN-P42", "5.1", "Partial",
           "Clause 5.1 is top-management leadership and commitment; "
           "leadership commitment can establish responsibility and "
           "accountability, but it does not itself attribute liability "
           "for a specific decision based on an AI system.",
           "Top-management responsibility statements for AI systems.",
           "Para 42 requires ethical responsibility and liability for "
           "decisions based on an AI system to be attributable to AI "
           "actors; top-management commitment partly evidences that "
           "stance."),
    unesco("UN-P42", "9.2", "Partial",
           "Clause 9.2 is internal audit; internal audit is an oversight "
           "and audit mechanism, but it is internal, not the full set of "
           "oversight, impact assessment, audit and due diligence "
           "mechanisms para 43 requires.",
           "Internal audit programme and reports for the AI management "
           "system.",
           "Para 43 requires oversight, impact assessment, audit and due "
           "diligence mechanisms to ensure accountability; internal audit "
           "partly evidences the audit limb."),
    unesco("UN-P42", "9.3.1", "Partial",
           "Clause 9.3.1 is top-management review of the management system "
           "at planned intervals; review can hold the organisation to "
           "account, but it is a periodic review, not continuous "
           "accountability.",
           "Management review records covering AI system accountability "
           "and impacts.",
           "Para 42 requires responsibility and accountability throughout "
           "the lifecycle; management review partly evidences that the "
           "organisation examines its accountability."),
    unesco("UN-P42", "A.3.3", "Partial",
           "A.3.3, as used in this package, is an internal reporting "
           "channel; a reporting channel partly evidences "
           "whistle-blowers' protection, but it is a channel, not a "
           "protection regime.",
           "Reporting channel records; whistle-blower protection "
           "procedure.",
           "Para 43 expressly includes whistle-blowers' protection among "
           "the accountability mechanisms; an internal reporting channel "
           "partly evidences it."),
    unesco("UN-P42", "A.6.2.8", "Partial",
           "A.6.2.8, as used in this package, covers logging and incident "
           "records; logs support auditability and traceability, but "
           "logging is not the full accountability mechanism para 43 "
           "requires.",
           "AI system logs; audit trails linking outputs to inputs and "
           "decisions.",
           "Para 43 requires technical and institutional designs to "
           "ensure auditability and traceability of AI systems; logging "
           "partly evidences that."),
    unesco("UN-P42", "7.5.1", "Partial",
           "Clause 7.5.1 is documented information in general; "
           "documentation supports auditability, but it is not itself an "
           "oversight or due diligence mechanism.",
           "Documented information covering AI system decisions, "
           "assessments and audits.",
           "Para 43 requires auditability and traceability; documented "
           "information is the substrate that makes audit possible."),
    unesco("UN-P44", "7.2", "Partial",
           "Clause 7.2 is competence, and as used in this package it "
           "covers AI literacy of staff; AI ethics training for staff "
           "partly evidences literacy, but 7.2 covers staff competence, "
           "not public awareness.",
           "AI literacy and AI ethics training records for staff; "
           "training needs assessments.",
           "Para 44 requires awareness and understanding of AI "
           "technologies and the value of data through education and "
           "training; staff competence partly evidences the training "
           "limb."),
    unesco("UN-P44", "7.3", "Partial",
           "Clause 7.3 is staff awareness - staff understanding the AI "
           "policy and their contribution; awareness of the AI policy "
           "partly evidences awareness of AI technologies, but it is "
           "staff-facing, not public.",
           "Staff awareness communications on AI technologies and the AI "
           "policy.",
           "Para 44 requires public awareness and understanding of AI "
           "technologies; staff awareness partly evidences awareness "
           "within the organisation."),
    unesco("UN-P46", "4.2", "Partial",
           "Clause 4.2 requires identifying the people and groups with a "
           "stake in the organisation's AI use; identifying stakeholders "
           "is a precondition for multi-stakeholder participation, but it "
           "is not participation itself.",
           "Interested-party register including civil society, academia, "
           "human rights institutions and marginalized groups.",
           "Para 47 requires participation of different stakeholders "
           "throughout the lifecycle; identifying those stakeholders "
           "partly evidences inclusive governance."),
    unesco("UN-P46", "5.3", "Partial",
           "Clause 5.3 assigns roles, responsibilities and authorities; "
           "it can assign responsibility for stakeholder engagement, but "
           "assignment is not multi-stakeholder governance.",
           "Role chart assigning stakeholder engagement responsibility.",
           "Para 47 requires multi-stakeholder participation; assigning "
           "responsibility for engagement partly evidences that the "
           "organisation organises for it."),
    unesco("UN-P46", "7.4", "Partial",
           "Clause 7.4 is the communication duty; communication can carry "
           "multi-stakeholder engagement, but a communication plan is not "
           "a governance mechanism.",
           "Communication plan covering stakeholder engagement on AI "
           "governance.",
           "Para 47 requires participation of different stakeholders; "
           "communication is the channel through which participation "
           "happens."),
    unesco("UN-PA1", "6.1.4", "Partial",
           "Clause 6.1.4 is an AI system impact-assessment process; it can "
           "host an ethical impact assessment, but it is a general "
           "impact process, not an ethical impact assessment with citizen "
           "participation and public transparency.",
           "Ethical impact assessments for AI systems; impact assessment "
           "records covering human-rights, labour, environmental and "
           "ethical implications.",
           "Paras 50-53 require frameworks for impact assessments such "
           "as ethical impact assessment, identifying benefits, concerns "
           "and risks; the impact-assessment process is the direct "
           "counterpart."),
    unesco("UN-PA1", "A.5.2", "Partial",
           "A.5.2, as used in this package, is the impact-assessment "
           "process analogue; it compels assessment before specified AI "
           "processing, but its scope in this package is narrower than a "
           "full ethical impact assessment.",
           "Impact-assessment trigger checklists; pre-deployment "
           "assessment records.",
           "Para 50 requires impact assessment frameworks to identify "
           "and assess benefits, concerns and risks; A.5.2 partly "
           "evidences the assessment trigger."),
    unesco("UN-PA1", "A.5.3", "Partial",
           "A.5.3, as used in this package, is the documented, approved "
           "assessment report; a documented report partly evidences an "
           "ethical impact assessment, but the report alone is not the "
           "assessment framework.",
           "Documented, approved ethical impact assessment reports.",
           "Paras 50-53 require impact assessments with prevention, "
           "mitigation and monitoring measures; a documented report is "
           "the record of that assessment."),
    unesco("UN-PA1", "A.5.4", "Partial",
           "A.5.4 is the documented per-system impact analysis; it records "
           "impacts per system, but it does not itself provide citizen "
           "participation or public transparency.",
           "Per-system ethical impact analyses.",
           "Para 50 requires impact assessments to facilitate citizen "
           "participation and identify ethical and social implications; "
           "a per-system analysis partly evidences the assessment."),
    unesco("UN-PA1", "9.1", "Partial",
           "Clause 9.1 is monitoring, measurement, analysis and "
           "evaluation; monitoring supports the monitoring measures an "
           "ethical impact assessment requires, but it is not the "
           "assessment itself.",
           "Monitoring records for AI system impacts across lifecycle "
           "phases.",
           "Paras 50-53 require risk prevention, mitigation and "
           "monitoring measures, and monitoring of all lifecycle phases; "
           "9.1 partly evidences that monitoring."),
    unesco("UN-PA2", "5.1", "Partial",
           "Clause 5.1 is top-management leadership and commitment; "
           "leadership commitment can establish inclusive, transparent "
           "governance, but it is not itself a multi-stakeholder "
           "governance mechanism.",
           "Top-management governance statements for AI; governance "
           "review records.",
           "Para 54 requires AI governance mechanisms that are inclusive, "
           "transparent, multidisciplinary and multi-stakeholder; "
           "top-management leadership partly evidences that governance."),
    unesco("UN-PA2", "5.3", "Partial",
           "Clause 5.3 assigns roles, responsibilities and authorities; "
           "it can create the independent AI Ethics Officer role para 58 "
           "encourages, but a role assignment is not the governance "
           "mechanism itself.",
           "Role chart including an independent AI Ethics Officer; "
           "oversight role descriptions.",
           "Para 58 encourages an independent AI Ethics Officer or other "
           "mechanism to oversee ethical impact assessment, auditing and "
           "continuous monitoring; assigning that role partly evidences "
           "it."),
    unesco("UN-PA2", "9.2", "Partial",
           "Clause 9.2 is internal audit; internal audit partly evidences "
           "the audit levels a certification mechanism would require, but "
           "it is internal audit, not a certification mechanism with "
           "re-certification.",
           "Internal audit programme and reports; audit level records.",
           "Para 56 encourages certification mechanisms with different "
           "levels of audit of systems, data and adherence to ethical "
           "guidelines, including regular monitoring and re-certification; "
           "internal audit partly evidences the audit limb."),
    unesco("UN-PA2", "A.3.3", "Partial",
           "A.3.3, as used in this package, is an internal reporting "
           "channel; a reporting channel supports investigation of harms, "
           "but it is not an enforcement or remedial mechanism.",
           "Reporting channel records; harm investigation logs.",
           "Para 55 requires harms to be investigated and redressed "
           "through strong enforcement mechanisms and remedial actions; "
           "a reporting channel partly evidences the investigation limb."),
    unesco("UN-PA2", "10.1", "Partial",
           "Clause 10.1, as used in this package, is continual "
           "improvement via a recurring review-and-update cycle; it "
           "supports regular monitoring and re-certification, but it is "
           "not a certification mechanism.",
           "Review-and-update cycle records for AI systems and "
           "governance; re-certification records.",
           "Para 56 requires regular monitoring to ensure continued "
           "integrity and adherence to ethical guidelines, requiring "
           "re-certification if necessary; a recurring review cycle "
           "partly evidences that monitoring."),
    unesco("UN-PA2", "7.4", "Partial",
           "Clause 7.4 is the communication duty; communication can carry "
           "transparency requirements, but it does not itself set clear "
           "requirements for transparency and explainability.",
           "Communication plan covering transparency and explainability "
           "requirements.",
           "Para 70 requires clear requirements for AI system "
           "transparency and explainability; the communication duty is "
           "the channel for meeting them."),
    unesco("UN-PA3", "A.7.2", "Partial",
           "A.7.2, as used in this package, is data management for "
           "development; managing data supports data governance, but it "
           "is not itself a data governance strategy.",
           "Data management procedures; dataset inventory with quality "
           "and privacy flags.",
           "Para 71 requires data governance strategies ensuring continual "
           "evaluation of training data quality; data management partly "
           "evidences that evaluation."),
    unesco("UN-PA3", "A.7.3", "Partial",
           "A.7.3, as used in this package, covers data sources and "
           "owners; knowing sources and owners supports data governance, "
           "but it does not itself ensure quality or protection.",
           "Data source and ownership records; dataset provenance "
           "summaries.",
           "Para 71 requires evaluation of data collection and selection "
           "processes; knowing sources and owners partly evidences that "
           "evaluation."),
    unesco("UN-PA3", "A.7.4", "Partial",
           "A.7.4, as used in this package, is data quality; data quality "
           "work directly addresses the continual evaluation of training "
           "data quality para 71 requires, but it does not cover the full "
           "data governance strategy.",
           "Data quality assessments for training data; data-quality "
           "requirements and test records.",
           "Para 71 requires continual evaluation of the quality of "
           "training data; data quality work is the direct counterpart."),
    unesco("UN-PA3", "A.7.5", "Partial",
           "A.7.5, as used in this package, is data provenance; provenance "
           "traces data origins, but it does not itself ensure data "
           "security, protection or quality.",
           "Data provenance records; lineage documentation for training "
           "data.",
           "Paras 71-77 require evaluation of data collection and "
           "selection and oversight of collection and use; provenance "
           "partly evidences traceability of training data."),
    unesco("UN-PA3", "6.1.4", "Partial",
           "Clause 6.1.4 is an impact-assessment process; it can host a "
           "privacy impact assessment as part of an ethical impact "
           "assessment, but it is not itself a data protection framework.",
           "Privacy impact assessments as part of ethical impact "
           "assessments; privacy-by-design records.",
           "Para 72 requires privacy impact assessments as part of "
           "ethical impact assessments and privacy by design; an "
           "impact-assessment process partly evidences them."),
]


# ------------------------------------------------------------------ writer
def write_csv(path, rows):
    with open(path, "w", newline="", encoding="utf-8") as fh:
        writer = csv.DictWriter(fh, fieldnames=COLUMNS)
        writer.writeheader()
        writer.writerows(rows)
    return path


def main():
    outputs = [
        (OUT / "oecd-ai-principles-mapping-proposal.csv", OECD_ROWS),
        (OUT / "council-of-europe-ai-convention-mapping-proposal.csv",
         COE_ROWS),
        (OUT / "unesco-ai-ethics-mapping-proposal.csv", UNESCO_ROWS),
    ]
    for path, rows in outputs:
        write_csv(path, rows)
        strengths = {}
        for r in rows:
            strengths[r["Match_Strength"]] = \
                strengths.get(r["Match_Strength"], 0) + 1
        reqs = sorted({r["Req_ID"] for r in rows})
        print(f"{path.name}: {len(rows)} rows, {len(reqs)} requirements, "
              f"strengths={strengths}")
    total = sum(len(rows) for _, rows in outputs)
    print(f"total proposal rows: {total}")


if __name__ == "__main__":
    main()
