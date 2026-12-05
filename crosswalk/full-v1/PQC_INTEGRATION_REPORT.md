# PQC Integration Report — Pass 7.1

Assembly date: 4 December 2026. *(Pass 7.2 Phase 2 date correction: originally recorded as 5 December 2026 (UTC); restated to the 4 December 2026 assignment date, US Eastern. No verification is claimed after 4 Dec 2026 — see PASS72_CHANGES_PHASE2.md.)* This report describes how the
post-quantum cryptography (PQC) module built by the five Pass 7.1
workstreams was integrated into the Sindria Nexus crosswalk package,
what was verified, and — in §15 — what is implemented versus what
still needs expert validation. The module is **not yet
attorney-reviewed** and the crosswalk rows are **unreviewed**; this
report states both plainly and repeatedly rather than burying them.

## 1. Scope

The PQC module (`pqc/`) adds a research base, an algorithm
inventory, a control taxonomy, an asset schema, a risk model, a
maturity model, a self-check, a 100-row crosswalk, a hybrid
analysis, an evidence catalogue, a graph fragment merged with the
Pass 7 base graph, three prototype algorithm capabilities with
benchmarks, a validator, a monitoring watchlist, and a website-ready
hub bundle. It does not change the Pass 7 crosswalk data: the 8
framework CSVs and the base graph are byte-identical (see §14).

## 2. Research base (`pqc/standards/`, `pqc/regulatory_sources/`)

82-row source catalogue (`source_catalogue.csv`) with a verification
method per row; 10 regulatory-source files (US, EU, UK, Canada,
Australia, Singapore, Switzerland, Cayman Islands, other countries,
international bodies). After assembly: primary-live 17,
primary-search 28, secondary-corroborated 37, not-live-checked 0.
The 8 rows Workstream R had not live-checked were all verified live
in the assembly (see the change manifest §1(g)); 3 dates and 1
revision were corrected in the process. Known gaps carried forward:
the primary CNSA 2.0 FAQ v2.2 was not fetched live; FIPS 206 / HQC
drafts were not located; the NCCoE project start date in the CSV is
a placeholder (2024-01-01) and must not be cited as a real date; no
PQC-specific requirement was found in NIS2 / DORA / CRA as enacted;
no publicly reported fine or examination finding tied to a PQC
requirement as of 10 Oct 2026.

## 3. Algorithm inventory (`pqc/algorithm_inventory/`)

31 rows with `ALG-*` ids (classical, post-quantum, hybrid, QKD,
related, not-standardised, and algorithm-standard rows). The
hybrid-TLS row ALG-HY-01 now cites RFC 10024 (Standards Track, Aug
2026) after the assembly's live verification; the inventory's open
item on the RFC number is marked resolved. The inventory is the
canonical id scheme for the package: the graph fragment was aligned
to it in the assembly (see §11).

## 4. Control taxonomy and asset schema (`pqc/control_taxonomy/`, `pqc/asset_schema/`)

32 categories (PQC-C01…C32); asset schema with 41 properties, 11
required, and a template row labelled SYNTHETIC. The taxonomy is
the reference for crosswalk category checks in the validator.

## 5. Risk model (`pqc/risk_models/`)

Six scores (A–F; F = 0.40·A + 0.40·B + 0.20·E), with worked examples
(Harbourlight, Meridian, Pine Street Bakery, Partial — all
SYNTHETIC) and a weight sensitivity analysis run in the assembly
(§10 of `RISK_MODEL.md`): 5 band changes in 912 cells under ±0.10
weight perturbations, concentrated at band edges and at the 50%
answered-weight threshold. Scores are prioritisation aids, never
compliance or certification. Reconciled with capability B (see §12).

## 6. Maturity model and self-check (`pqc/migration_maturity/`, `pqc/hub/`)

Maturity model: 16 criteria, 6 levels. Self-check: 24 questions /
104 options, a deterministic scoring script, and worked examples.
The questionnaire's single dated fact (FIPS 203/204/205 finalised
13 Aug 2024) was verified against the timeline in the assembly; no
mismatch. Maturity levels and risk scores are self-assessment aids,
never compliance or certification.

## 7. Crosswalk (`pqc/crosswalk/`)

100 rows, PQC-X001…PQC-X100, mapping PQC requirements and
considerations against ISO 27001, SOC 2, NIST CSF 2.0, SP 800-53,
GDPR, NIS2, DORA and related frameworks. **All 100 rows carry
reviewer status "Unreviewed — expert review required".** Headline
finding (Workstream X): no general framework in scope explicitly
requires PQC for the private sector; binding PQC duties are narrow
(CNSA 2.0 for NSS; EO 14412 / OMB M-26-15 for federal high-value
assets and high-impact systems). Methodology and a
cross-framework reconciliation analysis are included; the
reconciliation now correctly states RFC 10024 is Standards Track
and RFC 9954 is Informational (corrected in the assembly).

## 8. Hybrid cryptography (`pqc/hybrid/`)

Analysis of hybrid vs pure PQC deployment, standardised hybrid
constructions (RFC 10024, RFC 9954, RFC 10073, RFC 9794, SP
800-227), and the trade-offs per use case. The RFC 9954 status
error (previously "Standards Track") was corrected to Informational
in the assembly, in the hybrid doc, the crosswalk, the catalogue and
the regulatory-source files.

## 9. Evidence catalogue (`pqc/evidence_catalogue/`)

22-row catalogue of the evidence types a PQC migration should
produce, tied to the control taxonomy.

## 10. Graph (`pqc/graph/`)

Fragment: 24 nodes (14 algorithm, 8 standard, 2 category) and 44
edges, merged with the Pass 7 base graph (1,588 nodes / 2,841
edges) into `combined_graph.json` (1,612 nodes / 2,885 edges) by
`merge_pqc_graph.py`, which never touches `graph/graph.json` or
`graph/graph.graphml`. Fragment algorithm ids are the inventory's
`ALG-*` ids (aligned in the assembly; RSA split into ALG-CL-01
signatures and ALG-CL-02 key encapsulation). Fragment node/edge
types are proposals for a future schema v3, not schema v2 types;
the combined graph's `meta` says so explicitly.

## 11. Algorithm capabilities and benchmarks (`pqc/algorithms/`, `pqc/benchmarks/`)

Capabilities A–H specified; A (dependency / blast radius /
migration paths), B (Mosca X+Y>Z exposure scoring) and G
(standards lifecycle) prototyped — stdlib-only, deterministic.
Benchmarks: 45 PASS / 0 FAIL / 1 INCONCLUSIVE, exit 0, over three
SYNTHETIC datasets (7 assets each). Capability B is reconciled
with the risk model: it is a component feeding M's scores, not a
rival score (see the change manifest §1(d)). Capabilities C–F and
H are specified, not implemented.

## 12. Validation (`pqc/validation/`)

`validate_pqc.py`: **59 checks, all passing** ("ALL PQC VALIDATION
CHECKS PASS"). The assembly added a 59th check proving by direct id
equality that every fragment algorithm id exists in the inventory
(the name-based cross-check is retained as well). The validator
checks the catalogue, inventory, taxonomy, asset schema, maturity
criteria, crosswalk references, benchmark datasets, graph integrity
and file references.

## 13. Monitoring (`pqc/monitoring/`)

Watchlist: 16 rows; after the assembly, 15 carry verified URLs and
1 remains PENDING (`cisa-pqc-list` — no canonical cisa.gov URL was
located; the document's existence is corroborated but the URL was
not invented). The framework document records the honest-inventory
rule: a PENDING row is a manual check, not a monitored source.

## 14. Hub (`pqc/hub/`)

Guide (`pqc-hub-guide.md`), verified timeline (109 rows),
self-check questionnaire / scoring script / examples, and a README
manifest with consumption instructions for a later site build. The
hub is usable even though the crosswalk mappings remain unreviewed:
it never presents an unreviewed mapping as a requirement.

## 15. Implemented vs still needing expert validation

1. **Implemented and verified:** the 82-row source catalogue
   (not-live-checked 0 after assembly; 3 dates and 1 revision
   corrected live); the 31-row algorithm inventory with RFC 10024
   resolved; the 32-category taxonomy; the asset schema; the graph
   fragment aligned to the inventory's `ALG-*` ids (24 nodes / 44
   edges) and merged (1,612 / 2,885) with the base preserved
   byte-identically; capabilities A/B/G prototyped with benchmarks
   45/0/1; the 59-check validator; the watchlist at 15/16 seeded;
   the hub bundle with the questionnaire fact-checked.
2. **Implemented, needs expert validation — all 100 crosswalk rows
   (PQC-X001…PQC-X100).** Every row is "Unreviewed — expert review
   required". No row may be quoted as a verified requirement until
   a named expert reviewer signs it. This is the module's largest
   open item.
3. **Implemented, needs expert validation — the ISO 27001/27002
   destination text.** The standards are paywalled; control names
   were verified via published listings only, and rows depending on
   them are capped at Medium confidence. The underlying control
   wording was not read from the official text.
4. **Implemented, needs expert validation — the risk-model weights.**
   The ±0.10 sensitivity analysis was run (5 band changes in 912
   cells, concentrated at band edges and the 50% answered-weight
   threshold), but the weights themselves are the workstream's
   judgement, not an empirically calibrated set. No score should
   drive a decision without the §10 re-run rule.
5. **Implemented, needs expert validation — the maturity model.**
   16 criteria and 6 levels are the workstream's construction;
   they have not been validated against any organisation's actual
   migration, and maturity levels must never be presented as
   compliance or certification.
6. **Implemented, needs expert validation — capability B's
   scenario parameters.** The Mosca X+Y>Z prototype's output is
   only as good as its inputs (migration-time estimates, sensitivity
   judgements, and the unknown Z). It is a prioritisation aid, and
   its reconciliation with the risk model is documented, but the
   prototype has not been run against a real inventory.
7. **Implemented, needs expert validation — the hybrid analysis.**
   The RFC statuses are now verified live, but the per-use-case
   hybrid-vs-pure recommendations are the workstream's judgement
   and have not been tested against a real deployment.
8. **Not implemented — capabilities C, D, E, F, H.** Specified in
   `CAPABILITY_SPECIFICATIONS.md`, not built. C (contradiction),
   D (change propagation), E (blind spot), F (adversarial) and H
   exist as specifications only.
9. **Not implemented — cross-links from the PQC fragment to base
   graph nodes.** No PQC node links to a base-graph node yet; the
   crosswalk rows were expected to supply those links and are
   unreviewed (item 2).
10. **Unresolved dates — FIPS 206 (FN-DSA) and HQC.** FIPS 206 is
    a draft with conflicting secondary reporting on its final date
    (late 2026 / early 2027); the HQC draft FIPS is expected in
    2027. No date is asserted for either in this package. The
    catalogue row NIST-FIPS-206 carries no publication date (the
    validator notes this; it is correct, not an omission).
11. **Unresolved dates — CBOM / FAR.** The FAR rule directed by EO
    14412 (covered federal contractors to comply with the NIST PQC
    FIPS) is directed but not final; no CBOM-related date is
    asserted. Both are tracked on the watchlist.
12. **Unresolved — ISO/IEC PQC standardisation.** SC 27 WG 2 work
    is ongoing (Standing Document 8; Classic McEliece / FrodoKEM
    ISO/IEC 18033-2 amendment in progress); no ISO/IEC PQC standard
    is published. The watchlist row tracks the committee page.
13. **Unresolved — CISA PQC product-categories URL.** The document
    exists (published 23 Jan 2026 per CISA) but no canonical
    cisa.gov URL was located; the watchlist row stays PENDING with
    the reason recorded.
14. **Unresolved — primary CNSA 2.0 FAQ v2.2 fetch.** The FAQ's
    contents were used via secondary reporting; the primary PDF was
    not fetched live in this pass.
15. **Unresolved — the NCCoE placeholder date.** The catalogue row
    NIST-NCCOE-PQC carries 2024-01-01 as a placeholder project
    start date. It must not be cited as a real date.
16. **Overall verdict: IMPLEMENTED, NOT YET VALIDATED.** The module
    is complete as a research and tooling package: every file the
    five workstreams promised exists, the validator passes 59/59,
    the test suite passes 588/588, the benchmarks match Pass 7
    (45/0/1), and the base data is untouched. But the package must
    not be presented as expert-validated: all 100 crosswalk rows are
    unreviewed, the ISO destination text is paywalled and unread,
    the risk and maturity models are uncalibrated judgement, and
    the module has had **no attorney review**. The next steps, in
    order, are: (1) expert review of the 100 crosswalk rows with
    named reviewers; (2) attorney review of the module and the hub
    guide before any public use; (3) resolution of the FIPS 206 /
    HQC / FAR / ISO watchlist items as they publish; (4) a real-
    inventory pilot of capabilities A/B/G and the risk model before
    either is used to advise a client.
