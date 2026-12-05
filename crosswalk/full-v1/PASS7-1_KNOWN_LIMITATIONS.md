# Pass 7.1 Known Limitations

Consolidated from all five workstreams (research, inventory,
risk/maturity, crosswalk, algorithms/benchmarks) plus the assembly.
This file is the honest list of what this pass does **not** do, does
not know, or has not verified. It is not a disclaimer to be skimmed:
each item is a real constraint on how the package may be used.

## Research (Workstream R)

- **CNSA 2.0 FAQ v2.2 (Oct 2026) was not fetched live from a primary
  source.** Its contents were used via secondary reporting. The
  CNSA 2.0 dates in this package (1 Jan 2027 new-acquisition gate;
  31 Dec 2030 phase-out; 31 Dec 2031 mandated) should be re-checked
  against the primary FAQ before being quoted to a client.
- **FIPS 206 (FN-DSA) and HQC drafts were not located.** FIPS 206
  is a draft; secondary reporting conflicts on its final date (late
  2026 / early 2027). No date is asserted for either. The catalogue
  row NIST-FIPS-206 carries no publication date — that is correct,
  not an omission.
- **NCCoE project start date is a placeholder.** The catalogue row
  NIST-NCCOE-PQC carries 2024-01-01. It must not be cited as a real
  date.
- **No PQC-specific requirement was found in NIS2, DORA, or the CRA
  as enacted**, and none in the Cayman Islands regime checked. That
  is a finding about the texts as enacted, not a prediction: a
  regulator or customer can still impose a PQC expectation through
  general cryptography language.
- **No publicly reported fine or examination finding tied to a PQC
  requirement as of 10 Oct 2026.** Absence of enforcement to date
  is not evidence it will not come.
- **The NSA advisory PDF (2 Dec 2026) was not re-opened in the
  assembly**: the re-check attempt returned HTTP 403 from the
  fetcher. The watchlist row retains Workstream R's primary-live
  verification; the 7-day cadence "until its text is verified on an
  NSA source" stands.

## Inventory and taxonomy (Workstream I)

- **The inventory is a reference list, not a real inventory.** Its
  31 rows cover the algorithms the package knows about; a real
  organisation's inventory will name more (AES, SHA-2/3, and
  vendor-specific schemes are deliberately out of the graph
  fragment's scope). Undocumented crypto is invisible to every
  tool in this package.
- **The asset-schema template row is SYNTHETIC.** It demonstrates
  the schema; it is not data.
- **The control taxonomy (PQC-C01…C32) is the workstream's
  construction.** It has not been validated against any
  organisation's control set.

## Risk, maturity, self-check (Workstream M)

- **The risk-model weights are judgement, not calibration.** The
  ±0.10 sensitivity analysis was run in the assembly (5 band
  changes in 912 cells), but no weight has been empirically
  calibrated. Scores within ~2.5 points of a band edge can flip
  under a ±0.10 re-weighting, and "insufficient data" verdicts are
  themselves weight-sensitive near the 50% answered-weight
  threshold. No score should drive a decision without the §10
  re-run rule in `pqc/risk_models/RISK_MODEL.md`.
- **`business_criticality` and `regulatory_significance` are
  collected but used by no score's weights.** They are recorded
  inputs, not scored factors.
- **The maturity model (16 criteria, 6 levels) is unvalidated.**
  It has not been tested against any organisation's actual
  migration. Maturity levels and risk scores are self-assessment
  aids: never compliance, certification, or proof of security.
- **All four worked examples are SYNTHETIC.** Harbourlight,
  Meridian, Pine Street Bakery and the partial-answers example are
  illustrations, not case studies.

## Crosswalk and hybrid (Workstream X)

- **All 100 crosswalk rows (PQC-X001…PQC-X100) are unreviewed.**
  Reviewer status is "Unreviewed — expert review required" on every
  row. No row may be quoted as a verified requirement.
- **ISO 27001/27002 destination text was not read.** The standards
  are paywalled; control names were verified via published listings
  only, and rows depending on them are capped at Medium confidence.
- **SP 800-53 CM-8's title and GDPR Art. 25(1)'s text were not
  re-verified live**; the affected rows are flagged Low confidence.
- **FIPS 206 date claims rest on conflicting secondary reporting**
  and are recorded as such; no date is asserted.
- **DORA RTS Arts. 6–7 text was verified via secondary explainers
  quoting the RTS**, not from EUR-Lex directly.
- **The hybrid-vs-pure recommendations are judgement**, not tested
  against a real deployment.

## Algorithms, benchmarks, graph, monitoring (Workstream A)

- **Capabilities C, D, E, F and H are specified, not implemented.**
  Only A (dependency / blast radius / migration paths), B (Mosca
  exposure scoring) and G (standards lifecycle) are prototyped.
- **Capability B is a prototype blocked on missing data.** Its
  output is only as good as its inputs (migration-time estimates,
  sensitivity judgements, the unknown Z). It is reconciled with the
  risk model as a component, not a rival score — but it has not been
  run against a real inventory.
- **Benchmarks run on SYNTHETIC data only.** The 45 PASS / 0 FAIL /
  1 INCONCLUSIVE result measures the prototypes against 7 synthetic
  assets per dataset; it says nothing about performance on a real
  inventory.
- **The graph fragment's node/edge types are proposals for a future
  schema v3**, not schema v2 types. The combined graph is a
  schema-v2 base plus a labelled proposal fragment.
- **No PQC node links to a base-graph node yet.** Cross-links to
  ISO items / requirements were expected to arrive with the
  crosswalk rows, which are unreviewed.
- **One watchlist row stays PENDING** (`cisa-pqc-list`): no
  canonical cisa.gov URL was located for CISA's PQC product-
  categories list (published 23 Jan 2026 per CISA). The URL was not
  invented; re-check by opening cisa.gov directly.
- **Workstreams M and X each logged one failed exec (exit 1)** in
  their sessions, with no explanation in their reports. All of
  their deliverables were verified present and passing in the
  assembly; the cause of the two failed execs is not determinable
  from the record.

## Assembly

- **The sensitivity-analysis script is assembly scratch, not
  shipped** (`/tmp/sensitivity.py`). The run is reproducible from
  the method stated in `RISK_MODEL.md` §10 and the inputs tabulated
  in `worked_examples.md`.
- **The draft lineage of RFC 10024 is secondary-corroborated, not
  primary-live.** The RFC text itself does not name
  `draft-ietf-tls-ecdhe-mlkem`; two independent secondary sources
  confirm the lineage.
- **The SP 800-208 publication day differs between NIST sources**
  (news page: 29 Oct 2020; CSRC project page: 30 Oct 2020). The
  package follows CSRC (2020-10-30).
- **No attorney review.** The PQC module — including the hub guide
  — has not been reviewed by an attorney. Do not publish the hub or
  use the module to advise a client until that review happens.

## Pass 7.2 Phase 2 update (4 December 2026)

- **OMB M-26-15 is now primary-live.** The primary PDF was read live
  on 4 Dec 2026 in Pass 7.2 Phase 2 (see PASS72_CHANGES_PHASE2.md);
  the catalogue row US-OMB-M-26-15 and `pqc/regulatory_sources/us.md`
  are updated. The M-23-02 functional-supersession note is unchanged.
- **CNSA 2.0 FAQ v2.2 primary fetch was retried on 4 Dec 2026:** the
  media.defense.gov PDF returned HTTP 403 again (not re-requested).
  The FAQ stays secondary-corroborated; its dates and algorithms
  were re-corroborated against four independent secondaries on
  4 Dec 2026. A concurrent Pass 7.2 review file
  (`pqc/crosswalk/review_status.csv`, not a Phase 2 file) reports
  that the cited NSA URL served FAQ v2.1 (Dec 2024) when fetched
  5 Dec 2026, not v2.2 — Phase 2 could not independently confirm
  that fetch (403), so it is recorded as reported, not verified.
- **CISA PQC product-categories URL:** OMB M-26-15 footnote 8 cites
  a cisa.gov URL for the list; a direct fetch of that URL returned
  HTTP 403 on 4 Dec 2026, so the watchlist row `cisa-pqc-list`
  stays PENDING and no URL was seeded.
- **The NSA Dec 2 2026 advisory PDF was NOT re-requested in
  Phase 2** (per the Phase 2 directive, following the earlier 403).
  Its live verification still rests on Workstream R's primary read
  and the NSA press release read live 4 Dec 2026.
- **All 5 December 2026 (UTC) verification dates were restated to
  the 4 December 2026 assignment date** (US Eastern); see
  PASS72_CHANGES_PHASE2.md. Five occurrences in files outside
  Phase 2 ownership (algorithm inventory, crosswalk methodology,
  hybrid analysis) still carry the 5 Dec 2026 date and are flagged
  for their owners. One hub-timeline row misdates RFC 9909 as
  Dec 2026 (it is Dec 2025) and is flagged for the site build —
  the hub files were not edited.
