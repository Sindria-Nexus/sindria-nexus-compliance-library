"""Formal schema for the Sindria Nexus crosswalk knowledge graph (Pass 7).

Schema version 2 (see graph/MIGRATION.md for the v1 -> v2 change log).
Pass 6 built schema v1; Pass 7 adds four node types and five edge types,
all derived from data the package already holds (the eight CSVs, the
triage attribution table, and the Phase 1 contradiction detector run
read-only over the mapping rows). No new external data is introduced,
no existing node/edge type changes meaning, and the node-link JSON /
GraphML structure is unchanged, so v1 consumers keep working.

Design notes (see graph/README.md for the full rationale):

* ``iso_item`` covers all 69 ISO/IEC 42001 mapped items; the ``kind``
  attribute distinguishes the 31 Clause 4-10 items (``kind="clause"``)
  from the 38 Annex A controls (``kind="annex_a"``).
* ``obligation`` is the duty a requirement states (one per requirement
  row). The requirement node is the citable row (citation, status,
  dates); the obligation node carries the duty content (plain summary,
  theme, applies-to). They are linked by DERIVED_FROM.
* ``evidence_artifact`` nodes are DERIVED from the ``Evidence_Examples``
  text of Partial mappings only (rule ``evidence_examples_split``:
  split on ``;``, strip, dedupe by normalised text). None rows carry no
  artifact nodes: their Evidence_Examples text states that no artefact
  exists (or names only the control-side record that would evidence the
  control itself), so minting artifact nodes from it would invent
  evidence. The None verdict itself is preserved as an
  EVALUATED_NO_MAPPING edge carrying the Gap text as its evidence.
* ``SUPERSEDES`` and ``CONFLICTS_WITH`` are defined in the schema but
  have ZERO edges in this build: no supersession is recorded in the
  Pass 5 data, and the Obligation Collision Detector was
  designed-not-implemented (REGULATORY_INTELLIGENCE.md) because no
  conduct taxonomy or conflict rule exists. Inventing either would be
  inventing legal facts. (Pass 7 adds ``finding`` nodes and
  ``detect_conflicts()`` for the Phase 1 lexical contradiction
  detector's REVIEW findings; those findings are not confirmed
  conflicts, so they still mint no CONFLICTS_WITH edge.)
* ``assessment`` (v2) is one node per mapping row: the evaluated pair
  (requirement x ISO item) as a first-class entity, so algorithmic
  findings can attach to an assessment instead of floating on an edge.
  The mapping edge (SATISFIES_PART / EVALUATED_NO_MAPPING) is unchanged
  and remains the authoritative verdict carrier.
* ``responsible_party`` (v2) is one node per distinct ``Applies_To``
  value: the organisational class a requirement's duty falls on. The
  text is copied verbatim from the CSV; no party is normalised, merged,
  or inferred beyond the distinct string.
* ``change_event`` (v2) is one node per triage open item that carries a
  ``trigger_date``: a dated future regulatory event (a court deadline,
  a rules-filing date, a guidance re-check). It is derived from the
  OPEN_ITEMS table, never from a new source.
* ``finding`` (v2) is one node per finding of the Phase 1
  Gap/Strength Contradiction Detector run read-only over the 387
  mapping rows. Findings are REVIEW ITEMS, not errors and not legal
  conclusions; the node records the detector, the kind, and the quoted
  sentence, and links to its assessment via HAS_FINDING.
* Every node and edge carries ``provenance`` (``source_file`` + ``ref``)
  and every edge carries ``evidence`` (the mapping row id, or
  ``derived: <rule name>`` + grounding).
"""

GRAPH_VERSION = "6.0.0"

# Schema version, independent of GRAPH_VERSION (the package release line).
# v1 = Pass 6 schema; v2 = Pass 7 additions (see graph/MIGRATION.md).
SCHEMA_VERSION = "2"

# ---------------------------------------------------------------- node types
NODE_TYPES = (
    "framework",
    "jurisdiction",
    "requirement",
    "iso_item",
    "nist_subcategory",
    "source",
    "source_version",
    "evidence_artifact",
    "obligation",
    "enforcement_event",
    "effective_date",
    "assessment",
    "responsible_party",
    "change_event",
    "finding",
)

NODE_MEANINGS = {
    "framework": "One of the four mapped frameworks (California, EU AI Act, NIST AI RMF, Colorado).",
    "jurisdiction": "The jurisdiction whose law or guidance a framework comes from.",
    "requirement": "One citable requirement row from a framework requirements CSV.",
    "iso_item": "One ISO/IEC 42001:2023 mapped item: a Clause 4-10 requirement or an Annex A control.",
    "nist_subcategory": "One of the 72 AI RMF Core subcategories (GOVERN/MAP/MEASURE/MANAGE) that a NIST requirement groups. These are the graph's subrequirements: a NIST requirement node groups its subcategories via DERIVED_FROM (see graph.engine.subrequirements).",
    "source": "One distinct Source_URL cited by mapping rows (the document a requirement's text was read from).",
    "source_version": "One (source, Snapshot_Date) pair: the version of a source as snapshotted on that date.",
    "evidence_artifact": "One record an auditor would look for, derived from Evidence_Examples text of a Partial mapping (derived=True).",
    "obligation": "The duty a requirement states, in plain language (one per requirement row).",
    "enforcement_event": "One open triage item (litigation, pending rules, verification gap, guidance gap, or revision watch).",
    "effective_date": "One distinct Effective_Date value carried by requirement rows.",
    "assessment": "One evaluated (requirement x ISO item) pair: a mapping row as a first-class node (one per mapping row). Carries the verdict (match_strength), confidence, Gap, Rationale, and Evidence_Examples so findings and uncertainty can attach to the assessment, and so the contradiction detector can be re-run from the graph alone.",
    "responsible_party": "One distinct Applies_To value: the organisational class a requirement's duty falls on, copied verbatim from the requirements CSV (no normalisation or merging).",
    "change_event": "One dated future regulatory event derived from a triage open item's trigger_date (a court deadline, a rules-filing date, a guidance re-check).",
    "finding": "One review finding of the Phase 1 Gap/Strength Contradiction Detector run read-only over the mapping rows. A REVIEW ITEM, not an error and not a legal conclusion; the quoted sentence and detector id are on the node.",
}

# Attributes every node must carry (in addition to id/type/label/provenance).
REQUIRED_NODE_ATTRS = {
    "framework": ("name", "directory", "jurisdiction", "verification_date", "status"),
    "jurisdiction": ("name",),
    "requirement": ("framework", "citation", "plain_summary", "theme",
                    "effective_date", "applies_to", "status", "snapshot_date"),
    "iso_item": ("control_id", "kind"),
    "nist_subcategory": ("function", "category", "subcategory", "requirement"),
    "source": ("url",),
    "source_version": ("source_id", "url", "snapshot_date"),
    "evidence_artifact": ("text", "derived", "derivation_rule"),
    "obligation": ("requirement", "theme", "plain_summary", "applies_to", "framework"),
    "enforcement_event": ("item_id", "framework", "kind", "title",
                          "what_is_unverified", "what_to_check", "evidence_checked"),
    "effective_date": ("date",),
    "assessment": ("requirement", "control_id", "framework", "match_strength",
                   "confidence", "gap", "rationale", "evidence_examples",
                   "source_url", "source_type",
                   "date_accessed", "snapshot_date"),
    # NOTE: "reviewer" / "last_reviewed" are NOT required for assessment:
    # only the 28 reviewed CA rows carry them; the other 359 rows are
    # unreviewed and the attributes are present but empty (""). An empty
    # reviewer means "not yet reviewed", never a hidden reviewer.
    "responsible_party": ("text", "requirement_count", "frameworks"),
    "change_event": ("item_id", "framework", "kind", "title", "trigger_date",
                     "enforcement_event"),
    "finding": ("kind", "fields", "reason", "evidence", "strength", "row_id",
                "req_id", "control_id", "assessment", "detector"),
}

# Attributes every edge must carry (in addition to id/source/target/type/provenance).
REQUIRED_EDGE_ATTRS = ("evidence",)

# ---------------------------------------------------------------- edge types
EDGE_TYPES = (
    "SATISFIES_PART",
    "EVALUATED_NO_MAPPING",
    "SUPPORTS",
    "DEPENDS_ON",
    "DERIVED_FROM",
    "SUPERSEDES",
    "CONFLICTS_WITH",
    "APPLIES_FROM",
    "EVIDENCED_BY",
    "REQUIRES_REVIEW",
    "AFFECTED_BY",
    "ASSESSMENT_OF",
    "APPLIES_TO",
    "AFFECTS",
    "HAS_FINDING",
)

# One-sentence defined meaning per edge type. The direction is part of the
# meaning: "A --TYPE--> B" reads as the sentence with A as subject.
EDGE_MEANINGS = {
    "SATISFIES_PART": "The ISO item partially satisfies the requirement (a Partial mapping row); the Gap states what remains.",
    "EVALUATED_NO_MAPPING": "The ISO item was evaluated against the requirement and does not help at all (a None mapping row); an evaluated non-mapping, not missing data.",
    "SUPPORTS": "The source version lends support to the requirement text as it was read on the snapshot date.",
    "DEPENDS_ON": "The source node cannot be established without the target node (a requirement depends on the source it was read from; a framework depends on its jurisdiction).",
    "DERIVED_FROM": "The source node was derived from the target node (a requirement record from its obligation, its framework, or its NIST subcategories; a source version from its source; a change event from its enforcement event).",
    "SUPERSEDES": "The source node replaces the target node as the operative version or text (no such edge exists in this build: no supersession is recorded in the Pass 5 data).",
    "CONFLICTS_WITH": "The source node imposes a duty incompatible with the target node's duty (no such edge exists in this build: no conflict rule or conduct taxonomy exists in the Pass 5 data; the Phase 1 lexical contradiction findings are review items, not confirmed conflicts, so they mint finding nodes, not CONFLICTS_WITH edges).",
    "APPLIES_FROM": "The requirement's duty applies from the target date (per the framework's own Effective_Date definition).",
    "EVIDENCED_BY": "The requirement's partial coverage is evidenced by the target artifact (a record an auditor would look for).",
    "REQUIRES_REVIEW": "The requirement requires expert review because of the target open item (enforcement event).",
    "AFFECTED_BY": "The framework is affected by the target open item (enforcement event).",
    "ASSESSMENT_OF": "The assessment node evaluates the target: its requirement (what was assessed) or its ISO item (what was assessed against). One assessment has exactly two ASSESSMENT_OF edges, one of each.",
    "APPLIES_TO": "The requirement's duty applies to the target organisational class (the Applies_To value, copied verbatim from the requirements CSV).",
    "AFFECTS": "The change event affects the target requirement: the dated regulatory event bears on that requirement's duty (via the enforcement event it derives from).",
    "HAS_FINDING": "The assessment carries the target review finding: the Phase 1 contradiction detector flagged this assessment's prose against its verdict.",
}

# Allowed (source node type, edge type, target node type) triples.
ALLOWED_EDGES = frozenset({
    ("iso_item", "SATISFIES_PART", "requirement"),
    ("iso_item", "EVALUATED_NO_MAPPING", "requirement"),
    ("source_version", "SUPPORTS", "requirement"),
    ("requirement", "DEPENDS_ON", "source"),
    ("framework", "DEPENDS_ON", "jurisdiction"),
    ("requirement", "DERIVED_FROM", "obligation"),
    ("requirement", "DERIVED_FROM", "nist_subcategory"),
    ("requirement", "DERIVED_FROM", "framework"),
    ("source_version", "DERIVED_FROM", "source"),
    ("change_event", "DERIVED_FROM", "enforcement_event"),
    ("source_version", "SUPERSEDES", "source_version"),
    ("requirement", "SUPERSEDES", "requirement"),
    ("requirement", "CONFLICTS_WITH", "requirement"),
    ("obligation", "CONFLICTS_WITH", "obligation"),
    ("requirement", "APPLIES_FROM", "effective_date"),
    ("requirement", "EVIDENCED_BY", "evidence_artifact"),
    ("requirement", "REQUIRES_REVIEW", "enforcement_event"),
    ("framework", "AFFECTED_BY", "enforcement_event"),
    ("assessment", "ASSESSMENT_OF", "requirement"),
    ("assessment", "ASSESSMENT_OF", "iso_item"),
    ("requirement", "APPLIES_TO", "responsible_party"),
    ("change_event", "AFFECTS", "requirement"),
    ("assessment", "HAS_FINDING", "finding"),
})

# Edge types that express a dependency (a node cannot be established, or
# cannot be re-checked, without the target). Used by
# graph.engine.dependency_analysis; the mapping subgraph is NOT a
# dependency relation (a requirement does not depend on its ISO items),
# so SATISFIES_PART / EVALUATED_NO_MAPPING are deliberately excluded.
DEPENDENCY_EDGE_TYPES = ("DEPENDS_ON", "DERIVED_FROM", "ASSESSMENT_OF")

# Edge types followed upstream by graph.engine.provenance_chain: the
# derivation / support links that lead from a node back to the sources
# its content rests on.
PROVENANCE_EDGE_TYPES = ("DERIVED_FROM", "DEPENDS_ON", "SUPPORTS",
                         "ASSESSMENT_OF")

# Edge types used by impact() by default: the mapping subgraph only, so
# impact() reproduces the REGULATORY_INTELLIGENCE.md section 9 traversal
# (requirement -> its ISO items -> requirements sharing those items).
DEFAULT_IMPACT_EDGE_TYPES = ("SATISFIES_PART", "EVALUATED_NO_MAPPING")

# ------------------------------------------------------------- frameworks
# Framework code -> (directory, framework label as in the requirements CSVs,
# jurisdiction node id, verification date, status). Verification dates and
# statuses are from the root README framework table.
FRAMEWORKS = {
    "CA": ("california-preview", "California", "jur-california", "2026-12-02",
           "Published v0.1-preview"),
    "EU": ("eu-ai-act", "EU AI Act", "jur-european-union", "2026-12-01",
           "Draft v1.0"),
    "NIST": ("nist-ai-rmf", "NIST AI RMF", "jur-united-states", "2026-12-01",
             "Draft v1.0"),
    "CO": ("colorado", "Colorado", "jur-colorado", "2026-12-04", "Draft v1.0"),
}
FRAMEWORK_ORDER = ("CA", "EU", "NIST", "CO")

JURISDICTIONS = {
    "jur-california": "California",
    "jur-colorado": "Colorado",
    "jur-european-union": "European Union",
    "jur-united-states": "United States",
}

# ------------------------------------------------------- reconciliation counts
# Asserted in the build; any mismatch fails loudly (see graph/build.py).
EXPECTED = {
    "requirements": 101,
    "mappings": 387,
    "strengths": {"Partial": 326, "None": 61, "Full": 0},
    "confidence": {"High": 238, "Medium": 149},
    "iso_items": 69,
    "iso_clause": 31,
    "iso_annex_a": 38,
    "nist_subcategories": 72,
    "nist_per_function": {"GOVERN": 19, "MAP": 18, "MEASURE": 22, "MANAGE": 13},
    "per_framework": {
        "CA": {"requirements": 40, "mappings": 123},
        "EU": {"requirements": 18, "mappings": 90},
        "NIST": {"requirements": 37, "mappings": 127},
        "CO": {"requirements": 6, "mappings": 47},
    },
}

# Schema v2 additions (Pass 7). Same rule: asserted in the build, any
# mismatch fails loudly. All four are derived from data the package
# already holds, so these counts are predictions the build must meet,
# not inputs it reads.
EXPECTED_V2 = {
    "nodes_total": 1588,          # v1 1145 + 387 assessments + 41 parties
                                  # + 9 change events + 6 findings
    "edges_total": 2841,          # v1 1887 + 774 ASSESSMENT_OF + 101 APPLIES_TO
                                  # + 64 AFFECTS + 9 DERIVED_FROM + 6 HAS_FINDING
    "assessments": 387,           # one per mapping row
    "responsible_parties": 41,    # distinct Applies_To values
    "change_events": 9,           # OPEN_ITEMS rows with a trigger_date
    "findings": 6,                # Phase 1 detector findings on the 387 rows
    "edges_by_type_v2": {
        "ASSESSMENT_OF": 774,     # 2 per assessment
        "APPLIES_TO": 101,        # 1 per requirement
        "AFFECTS": 64,            # change-event requirements (2+4+4+2+3+1+6+5+37)
        "HAS_FINDING": 6,         # 1 per finding
        "DERIVED_FROM": 297,      # v1 288 + 9 change_event -> enforcement_event
    },
}

# The six intentionally unmapped California requirements (five FEHA rows +
# CA-SB947-1520). They have no SATISFIES_PART / EVALUATED_NO_MAPPING edges
# BY DESIGN (INDEPENDENT_AUDIT_REPORT.md section 6). find_orphans() flags
# them as by-design, never as errors.
BY_DESIGN_ORPHANS = frozenset({
    "CA-FEHA-11016",
    "CA-FEHA-11016-1",
    "CA-FEHA-11016-2",
    "CA-FEHA-11017-1",
    "CA-FEHA-11072",
    "CA-SB947-1520",
})

# ------------------------------------------------- triage open items (events)
# One enforcement_event node per open triage item (15). The
# "requirements" list is the per-item attribution used for REQUIRES_REVIEW
# edges. Attribution rule per item (see graph/README.md for the full audit
# trail): the framework data dictionary's explicit per-requirement row
# counts where they exist; otherwise the triage row's own scoping text.
# Where REGULATORY_INTELLIGENCE.md's WATCH_ITEMS blast radius disagrees
# with the data dictionary, the data dictionary wins and the disagreement
# is documented in graph/README.md.
#
# kind values: litigation | pending_rules | verification_gap |
#              guidance_gap | revision_watch
OPEN_ITEMS = [
    {
        "item_id": "CA-U-05", "framework": "CA", "kind": "litigation",
        "title": "Ninth Circuit decision No. 26-1591 (AB 2013)",
        "what_is_unverified": "Ninth Circuit decision, No. 26-1591 - argued 18 Nov 2026; no decision found as of 21 Nov 2026.",
        "what_to_check": "Check the Ninth Circuit opinions page before attorney review.",
        "trigger_date": None, "litigation": True,
        "evidence_checked": "2026-11-21",
        "source_file": "california-preview/docs/triage.md",
        "requirements": ["CA-AB2013-3111"],
    },
    {
        "item_id": "CA-U-06", "framework": "CA", "kind": "guidance_gap",
        "title": "Section 7157 / 7124 submission portals live",
        "what_is_unverified": "Section 7157 / 7124 submission portals live - searched cppa.ca.gov 24 Nov 2026, no live portal URLs found; first Section 7157 submissions and phased Section 7124 certifications from 1 Apr 2028.",
        "what_to_check": "Re-check the CPPA website for the submission and certification portals before 1 Apr 2028.",
        "trigger_date": "2028-04-01", "litigation": False,
        "evidence_checked": "2026-11-24",
        "source_file": "california-preview/docs/triage.md",
        "requirements": ["CA-ADMT-7157", "CA-CCPA-CYBER-7124"],
    },
    {
        "item_id": "CA-U-08", "framework": "CA", "kind": "verification_gap",
        "title": "AG Section 22757.3(c) report-receipt mechanism exists",
        "what_is_unverified": "Whether the AG Section 22757.3(c) report-receipt mechanism exists - not found on oag.ca.gov, 21 Nov 2026.",
        "what_to_check": "Search oag.ca.gov and leginfo for the mechanism.",
        "trigger_date": None, "litigation": False,
        "evidence_checked": "2026-11-21",
        "source_file": "california-preview/docs/triage.md",
        "requirements": ["CA-SB942-22757-3"],
    },
    {
        "item_id": "CA-U-09", "framework": "CA", "kind": "verification_gap",
        "title": "Codified Lab. Code Sections 1520-1526.7 display",
        "what_is_unverified": "Codified Lab. Code Sections 1520-1526.7 display - no codified mirror found as of 21 Nov 2026; code pages opened 24 Nov 2026 but body text did not render, so no direct codified read.",
        "what_to_check": "Open the leginfo code-section pages in a browser.",
        "trigger_date": "2027-07-01", "litigation": False,
        "evidence_checked": "2026-11-24",
        "source_file": "california-preview/docs/triage.md",
        "requirements": ["CA-SB947-1520", "CA-SB947-1522", "CA-SB947-1524", "CA-SB947-1526"],
    },
    {
        "item_id": "CA-U-10", "framework": "CA", "kind": "guidance_gap",
        "title": "Labor Commissioner guidance on SB 947",
        "what_is_unverified": "Labor Commissioner guidance on SB 947 - none found; re-checked 21 Nov 2026.",
        "what_to_check": "Check dir.ca.gov / Labor Commissioner publications before publication and before 1 Jul 2027.",
        "trigger_date": "2027-07-01", "litigation": False,
        "evidence_checked": "2026-11-21",
        "source_file": "california-preview/docs/triage.md",
        "requirements": ["CA-SB947-1520", "CA-SB947-1522", "CA-SB947-1524", "CA-SB947-1526"],
    },
    {
        "item_id": "CA-U-11", "framework": "CA", "kind": "verification_gap",
        "title": "Codified Gov. Code Sections 8898-8898.4 / 11549.80-11549.86 re-check",
        "what_is_unverified": "Codified Gov. Code Sections 8898-8898.4 and Sections 11549.80-11549.86 - code pages opened 24 Nov 2026 but body text truncated; chapters take effect 1 Jan 2027 and are not yet codified as active law.",
        "what_to_check": "Re-check the leginfo code-section pages on or after 1 Jan 2027 and read the remaining sections.",
        "trigger_date": "2027-01-01", "litigation": False,
        "evidence_checked": "2026-11-24",
        "source_file": "california-preview/docs/triage.md",
        "requirements": ["CA-SB813-8898", "CA-AB1405-11549-82"],
    },
    {
        "item_id": "CO-U-01", "framework": "CO", "kind": "pending_rules",
        "title": "Attorney General rules (4 CCR 904-6) not final",
        "what_is_unverified": "Attorney General rules (4 CCR 904-6) not final - adopted 19 Nov 2026; AG opinion requested 20 Nov 2026; eDocket Tracking No. 2026-00360 'Filing pending' as checked 23 Nov 2026; no version published in the Code of Colorado Regulations, no effective date published.",
        "what_to_check": "Check the Secretary of State eDocket (Tracking No. 2026-00360) and coag.gov/ai for the AG opinion, filing and publication; re-map CO-SB26189-1701, CO-SB26189-1704 and CO-SB26189-1705 once the rules are final.",
        "trigger_date": "2027-01-01", "litigation": False,
        "evidence_checked": "2026-11-23",
        "source_file": "colorado/docs/triage.md",
        "requirements": ["CO-SB26189-1701", "CO-SB26189-1704", "CO-SB26189-1705"],
    },
    {
        "item_id": "CO-U-02", "framework": "CO", "kind": "litigation",
        "title": "Enforcement stay in X. AI LLC v. Weiser (PI motion)",
        "what_is_unverified": "Enforcement stay in X. AI LLC v. Weiser, No. 1:26-cv-01515 (D. Colo.) - whether any PI motion has been filed is unverified; if the 19 Nov 2026 adoption date counts as 'final adoption', the motion would be due 17 Dec 2026.",
        "what_to_check": "Open the CourtListener docket and confirm the docket position; re-check after the rules are finally adopted.",
        "trigger_date": "2026-12-17", "litigation": True,
        "evidence_checked": "2026-11-23",
        "source_file": "colorado/docs/triage.md",
        "requirements": ["CO-SB26189-1706"],
    },
    {
        "item_id": "CO-U-03", "framework": "CO", "kind": "verification_gap",
        "title": "$20,000 civil penalty figure - direct codified read outstanding",
        "what_is_unverified": "CCPA civil penalty figure - up to $20,000 per violation under CRS Section 6-1-112(1)(a) - read via the Justia mirror of the 2025 CRS, not a direct codified read; corroborated by the Legislative Council Staff Final Fiscal Note (8 Sep 2026, LLS 26-0974), p. 5.",
        "what_to_check": "Read the official CRS text of Section 6-1-112.",
        "trigger_date": None, "litigation": False,
        "evidence_checked": "2026-12-03",
        "source_file": "colorado/docs/triage.md",
        "requirements": ["CO-SB26189-1706"],
    },
    {
        "item_id": "CO-U-04", "framework": "CO", "kind": "pending_rules",
        "title": "Adopted rules text (4 CCR 904-6) not read",
        "what_is_unverified": "Adopted rules text (4 CCR 904-6) not read - the text has not been read and the rules are not final, so no requirement rests on them.",
        "what_to_check": "Read the adopted rules text on coag.gov once filed and published; re-map CO-SB26189-1701, CO-SB26189-1704 and CO-SB26189-1705 against the final text.",
        "trigger_date": None, "litigation": False,
        "evidence_checked": "2026-11-23",
        "source_file": "colorado/docs/triage.md",
        "requirements": ["CO-SB26189-1701", "CO-SB26189-1704", "CO-SB26189-1705"],
    },
    {
        "item_id": "CO-U-05", "framework": "CO", "kind": "litigation",
        "title": "Enforcement stay: 14-day bar, 28-day PI-motion clock, PI-motion-filed",
        "what_is_unverified": "Enforcement stay: the court order (27 Apr 2026 minute order) and the CourtListener docket have not been opened directly, so the 14-day bar, the 28-day PI-motion clock, and whether any PI motion has been filed still rest on secondary reporting only. (DOJ intervention verified 4 Dec 2026 from the Complaint in Intervention on justice.gov.)",
        "what_to_check": "Open the CourtListener docket and confirm the 14-day bar, the 28-day PI-motion clock, and whether any PI motion has been filed.",
        "trigger_date": "2026-12-17", "litigation": True,
        "evidence_checked": "2026-11-16",
        "source_file": "colorado/docs/triage.md",
        "requirements": ["CO-SB26189-1701", "CO-SB26189-1702", "CO-SB26189-1703",
                         "CO-SB26189-1704", "CO-SB26189-1705", "CO-SB26189-1706"],
    },
    {
        "item_id": "EU-U-01", "framework": "EU", "kind": "verification_gap",
        "title": "Consolidated EUR-Lex text is not the authentic Official Journal text",
        "what_is_unverified": "The consolidated EUR-Lex text (CELEX 02024R1689-20260727) is a documentation tool, not the authentic Official Journal text; no article-by-article spot-check against the OJ PDFs has been done. EU-U-01 bears on every row.",
        "what_to_check": "Spot-check the cited articles against the Official Journal PDFs (Reg. (EU) 2024/1689, OJ L 12 July 2024; Reg. (EU) 2026/1744, OJ L 24 July 2026) before attorney review.",
        "trigger_date": None, "litigation": False,
        "evidence_checked": "2026-12-01",
        "source_file": "eu-ai-act/docs/triage.md",
        "requirements": ["EU-AIA-ART4", "EU-AIA-ART5", "EU-AIA-ART6", "EU-AIA-ART9",
                         "EU-AIA-ART10", "EU-AIA-ART11", "EU-AIA-ART12", "EU-AIA-ART13",
                         "EU-AIA-ART14", "EU-AIA-ART15", "EU-AIA-ART17", "EU-AIA-ART20",
                         "EU-AIA-ART26", "EU-AIA-ART27", "EU-AIA-ART43", "EU-AIA-ART50",
                         "EU-AIA-ART53", "EU-AIA-ART72"],
    },
    {
        "item_id": "EU-U-02", "framework": "EU", "kind": "verification_gap",
        "title": "EN 18286:2026 standard text not read",
        "what_is_unverified": "EN 18286:2026 is the only harmonised standard with a published OJ reference, but the standard's text itself was not read (paid CEN standard). Its scope is stated from Implementing Decision (EU) 2026/2274 and the Commission announcement only.",
        "what_to_check": "Confirm the Annex ZA coverage of EN 18286 before advising any provider to rely on it for a presumption of conformity.",
        "trigger_date": None, "litigation": False,
        "evidence_checked": "2026-12-01",
        "source_file": "eu-ai-act/docs/triage.md",
        # Only EU-AIA-ART17 names EN 18286 (its Notes cite the Art. 40
        # presumption of conformity); the triage/methodology docs scope
        # EU-U-02 to no other requirement row.
        "requirements": ["EU-AIA-ART17"],
    },
    {
        "item_id": "EU-U-05", "framework": "EU", "kind": "guidance_gap",
        "title": "Commission deliverables publication status unverified",
        "what_is_unverified": "Commission deliverables - publication status as of 1 Dec 2026: Art. 6(5) classification guidelines (final not verified as published); Art. 11(1) simplified technical documentation form; Art. 27(5) FRIA template/questionnaire; Art. 53(1)(d) AI Office training-data summary template; Art. 72(3) PMM guidance and template; Art. 73(7) serious-incident guidance.",
        "what_to_check": "Verify each deliverable's publication status at the next check (18 February 2027) and update the affected rows.",
        "trigger_date": "2027-02-18", "litigation": False,
        "evidence_checked": "2026-12-01",
        "source_file": "eu-ai-act/docs/triage.md",
        "requirements": ["EU-AIA-ART6", "EU-AIA-ART11", "EU-AIA-ART27",
                         "EU-AIA-ART53", "EU-AIA-ART72"],
    },
    {
        "item_id": "N-02", "framework": "NIST", "kind": "revision_watch",
        "title": "Whether a revised AI RMF has been published",
        "what_is_unverified": "Whether a revised AI RMF has been published. NIST states AI RMF 1.0 'is being revised as part of the White House AI Action Plan' (nist.gov, checked 1 Dec 2026). No revised version, draft, or publication date was found. A revision changes the requirement text itself.",
        "what_to_check": "Re-check the NIST AI RMF page at the next check (18 February 2027); if a revision is published, run a new pass over the changed subcategories rather than a spot-check.",
        "trigger_date": "2027-02-18", "litigation": False,
        "evidence_checked": "2026-12-01",
        "source_file": "nist-ai-rmf/docs/triage.md",
        "requirements": ["NIST-GOVERN-1-1", "NIST-GOVERN-1-2", "NIST-GOVERN-1-3-4",
                         "NIST-GOVERN-1-5", "NIST-GOVERN-1-6", "NIST-GOVERN-1-7",
                         "NIST-GOVERN-2-1-3", "NIST-GOVERN-3-1-2", "NIST-GOVERN-4-1-2",
                         "NIST-GOVERN-4-3", "NIST-GOVERN-5-1-2", "NIST-GOVERN-6-1-2",
                         "NIST-MAP-1-1", "NIST-MAP-1-2-4", "NIST-MAP-1-5", "NIST-MAP-1-6",
                         "NIST-MAP-2-1-3", "NIST-MAP-3-1-2", "NIST-MAP-3-3-5",
                         "NIST-MAP-4-1-2", "NIST-MAP-5-1-2", "NIST-MEASURE-1-1-2",
                         "NIST-MEASURE-1-3", "NIST-MEASURE-2-1-3", "NIST-MEASURE-2-4-5",
                         "NIST-MEASURE-2-6", "NIST-MEASURE-2-7", "NIST-MEASURE-2-8-9",
                         "NIST-MEASURE-2-10-11", "NIST-MEASURE-2-12-13",
                         "NIST-MEASURE-3-1-3", "NIST-MEASURE-4-1-3",
                         "NIST-MANAGE-1-1-4", "NIST-MANAGE-2-1-2", "NIST-MANAGE-2-3-4",
                         "NIST-MANAGE-3-1-2", "NIST-MANAGE-4-1-3"],
    },
]

# Change events (schema v2): the OPEN_ITEMS rows that carry a trigger_date.
# Derived, not a second table: any OPEN_ITEMS edit changes this list, and
# the build reconciles the count against EXPECTED_V2["change_events"].
CHANGE_EVENTS = [item for item in OPEN_ITEMS if item.get("trigger_date")]
