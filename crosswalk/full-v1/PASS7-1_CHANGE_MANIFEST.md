# Pass 7.1 Change Manifest — Assembly

Assembly date: 4 December 2026. Assembler: Pass 7.1 Assembly Agent
(subagent session `202de6e8-c0b6-4496-9593-da5f87f6a554`).

> **Pass 7.2 Phase 2 date correction (4 December 2026):** this manifest originally recorded 5 December 2026 (UTC) dates for the assembly and the fix pass (§8). The Pass 7.1 build ran overnight and its completion timestamps landed 5 Dec UTC, which is 4 Dec 2026 evening in the assignment timezone (US Eastern); every verification date in this manifest is restated to 4 December 2026 and no verification is claimed after that date. The original UTC dates are preserved in PASS72_CHANGES_PHASE2.md. The underlying live reads were re-confirmed on 4 Dec 2026 in Pass 7.2 Phase 2 except where that fragment says otherwise.

This manifest records **every** change made to the working copy
during the Pass 7.1 assembly, in the form
original / new / reason / evidence / verification / impact. Nothing
in the Pass 7 baseline was modified: the 8 framework CSVs,
`graph/graph.json` and `graph/graph.graphml` are byte-identical to
the Pass 7 baseline (proved in §6). Edits to existing documents are
recorded here individually; no existing dataset was silently
modified. Synthetic data stays labelled SYNTHETIC.

Conventions: "live 2026-12-04" means read from the primary source
on 4 December 2026 via `browser.open` on a URL copied verbatim from
search results. "Primary-live" / "primary-search" /
"secondary-corroborated" are the source-catalogue verification
methods. File paths are relative to the package root.

## 1. Reconciliation fixes

### (a) RFC contradiction — hybrid-TLS RFC number, and the RFC 9954 status correction

**A1. Inventory row ALG-HY-01** (`pqc/algorithm_inventory/algorithm_inventory.csv`).

- Original: applicable_standard "IETF draft-ietf-tls-ecdhe-mlkem
  (Post-quantum hybrid ECDHE-MLKEM Key Agreement for TLS 1.3); NIST
  SP 800-227 …"; standard_status "IETF draft APPROVED by IESG as
  Proposed Standard (announced 2026); RFC number NOT verified at
  time of writing - do not cite an RFC number for this document. SP
  800-227 is Final (2025-09-18)."; standard_date "IESG approval 2026
  (exact date not recorded in this pass)"; source_references
  mailarchive IETF-announce URL + NIST SP 800-227 news + IR 8547
  PDF; verification_status "VERIFIED-SECONDARY (IESG approval);
  UNVERIFIED (RFC number - not cited)".
- New: applicable_standard "IETF RFC 10024 (Post-Quantum
  Traditional (PQ/T) Hybrid Key Agreement Mechanisms for TLS 1.3;
  formerly draft-ietf-tls-ecdhe-mlkem); NIST SP 800-227 (hybrid
  combiner guidance); NIST SP 800-56C Rev. 2 (key derivation)";
  standard_status "RFC 10024: Standards Track, Final (August
  2026). SP 800-227 is Final (2025-09-18)."; standard_date "2026-08
  (RFC 10024)"; source_references
  `https://www.rfc-editor.org/info/rfc10024` + the two NIST URLs
  (unchanged); verification_status "VERIFIED-PRIMARY".
- Reason: Workstream X verified live that the document is published
  as RFC 10024; Workstream I's inventory still listed the RFC number
  as unverified. The package contradicted itself.
- Evidence: RFC Editor info page for RFC 10024 read live
  2026-12-04 (Standards Track, August 2026, "Post-Quantum
  Traditional (PQ/T) Hybrid Key Agreement Mechanisms for TLS 1.3").
  Draft lineage (formerly `draft-ietf-tls-ecdhe-mlkem`, last revision
  -05) corroborated by two independent secondary sources (Hadamard
  article; Lamarr Labs field guide, both 2026-12-04) — the RFC text
  itself does not name the draft, so the lineage is
  secondary-corroborated, not primary-live.
- Verification: `pqc/validation/validate_pqc.py` 59/59 after the
  change; inventory still 31 rows.
- Impact: one row, five cells. No other inventory row changed.

**A2. Inventory prose** (`pqc/algorithm_inventory/ALGORITHM_INVENTORY.md`).

- Original: counts-table row "IETF draft (IESG-approved as Proposed
  Standard; RFC number not verified) | 1 | Hybrid classical+PQC key
  exchange"; open item 2 stating no RFC number was verified and
  warning not to cite "RFC 9708" or any other number.
- New: counts-table row "RFC 10024 (Standards Track, Aug 2026;
  formerly draft-ietf-tls-ecdhe-mlkem) | 1 | Hybrid classical+PQC
  key exchange"; open item 2 marked **RESOLVED in the Pass 7.1
  assembly (2026-12-04)** with the RFC 10024 facts and the
  secondary-corroborated lineage nuance.
- Reason / evidence / verification: as A1.

**A3. RFC 9954 is Informational, not Standards Track** (found during
the (a) live verification; Workstream X's claim was wrong).

- Original (four places): `pqc/hybrid/HYBRID_CRYPTOGRAPHY.md:119`
  table "Standards Track, July 2026"; `pqc/crosswalk/CROSS_FRAMEWORK_ANALYSIS.md:119`
  reconciliation row 4 "Resolved: RFC 9954 and RFC 10024 are
  published Standards Track RFCs"; `pqc/crosswalk/pqc-crosswalk.csv`
  rows PQC-X064/X065/X066 (4 cells: "RFC 9954 (Jul 2026, Standards
  Track)" and "RFC 9954, Hybrid Key Exchange in TLS 1.3 (Stebila,
  Fluhrer, Gueron; Standards Track)"); `pqc/regulatory_sources/international-bodies.md:57`
  "Standards Track … Date/title not verified against RFC Editor".
- New: "Informational, July 2026" in all four places; the
  reconciliation row now reads "Resolved: RFC 10024 is a published
  Standards Track RFC and RFC 9954 is a published Informational
  RFC"; `international-bodies.md:57` now gives the verified title,
  date and status.
- Reason: RFC 9954's own info page states "This document is not an
  Internet Standards Track specification; it is published for
  informational purposes." RFC 9954 is the generic hybrid framework;
  RFC 10024 applies it to ML-KEM. The package stated otherwise in
  four places.
- Evidence: RFC Editor info page for RFC 9954 read live
  2026-12-04 (Informational, July 2026, "Hybrid Key Exchange in TLS
  1.3"). RFC 10024/10073 rows in the crosswalk CSV were already
  correct Standards Track and were left alone.
- Verification: grep after the fix finds no remaining "9954" +
  "Standards Track" pairing in the crosswalk CSV; 17 remaining
  "Standards Track" occurrences in that file are the correct RFC
  10024/10073 ones; validator 59/59.
- Impact: 1 table cell + 1 reconciliation row + 4 CSV cells + 1
  regulatory-source row. RFC 10024's status is unchanged everywhere.

**A4. RFC 9794** (`pqc/hybrid/HYBRID_CRYPTOGRAPHY.md:122`,
`pqc/regulatory_sources/international-bodies.md:58`).

- Original: no status stated (hybrid doc) / "Standards Track …
  Not verified" (international-bodies).
- New: "Informational, June 2025" in both; title "Terminology for
  Post-Quantum Traditional Hybrid Schemes".
- Reason / evidence: RFC Editor info page read live 2026-12-04
  23:55 UTC (Informational, June 2025; same "not an Internet
  Standards Track specification" text).
- Impact: 2 rows.

**A5. Source catalogue IETF rows** (`pqc/standards/source_catalogue.csv`).

- Original: IETF-RFC-9954 carried publication "IETF RFC 9954
  (Standards Track)", title "Post-Quantum Traditional (PQ/T) Hybrid
  KEMs", date 2025-01-01 (placeholder), source_url
  `https://www.rfc-editor.org/rfc/rfc10024.pdf` (RFC 10024's PDF —
  wrong document), verification_method secondary-corroborated, notes
  "Publication date not verified in this pass". IETF-RFC-9794
  carried a garbled title, date 2025-01-01 (placeholder), the same
  wrong source_url, secondary-corroborated. IETF-RFC-10024 was
  primary-search.
- New: 9954 → publication "IETF RFC 9954 (Informational)", title
  "Hybrid Key Exchange in TLS 1.3", date 2026-07-01 (month
  precision), source_url `https://www.rfc-editor.org/info/rfc9954`,
  primary-live; 9794 → publication "IETF RFC 9794 (Informational)",
  title "Terminology for Post-Quantum Traditional Hybrid Schemes",
  date 2025-06-01, source_url
  `https://www.rfc-editor.org/info/rfc9794`, primary-live; 10024 →
  primary-live (verification upgraded, no content change).
- Reason / evidence: as A3/A4 — the catalogue contradicted the
  primary source in three rows at once.
- Verification: catalogue still 82 rows; verification-method counts
  now primary-live 17, primary-search 28, secondary-corroborated
  37, not-live-checked 0 (see (g) for the full recount).
- Impact: 3 rows. The catalogue prose
  (`pqc/standards/SOURCE_RESEARCH_CATALOGUE.md` IETF section) was
  updated to match (see §1 (g) prose).

### (b) Prose-sweep failure — the swept two-word phrase

- Original: a two-word phrase the verify script's prose sweep
  forbids appeared 3× — `pqc/crosswalk/PQC_CROSSWALK_METHODOLOGY.md:66`
  (SP 800-53 … from catalogues), `:139` (… were verified via multiple
  published control listings), and
  `pqc/crosswalk/CROSS_FRAMEWORK_ANALYSIS.md:174` (… verified via
  published listings). The phrase fails the verify script's prose
  sweep. (The phrase itself is not reproduced here, so this manifest
  does not reintroduce it.)
- New: "control names" in all three places. No meaning changed:
  the sentences still say the ISO 27001/27002 standard text was not
  read (paywalled) and the names were verified via published
  listings.
- Reason: sweep compliance, no substantive change.
- Verification: `python3 scripts/verify_pass4.py` sweep check passes
  (153/153); grep finds no remaining occurrence of the swept phrase
  in the package.
- Impact: 3 sentences.

### (c) ID-scheme gap — graph fragment aligned to the inventory's ALG-* IDs

Decision: **the inventory's `ALG-*` scheme is canonical.** The
graph fragment was aligned to it. The alternative (retaining a
name-based bridge) was rejected because id equality is a stronger
check than name matching, and the validator can now prove fragment
algorithms are inventoried by id.

**C1. Fragment nodes** (`pqc/graph/pqc_nodes.json`).

- Original: 23 nodes; 13 algorithm nodes with `pqc-alg-*` ids,
  including one RSA node `pqc-alg-rsa` with function
  "digital-signature; key-establishment".
- New: 24 nodes; 14 algorithm nodes with `ALG-*` ids. Remap:
  ml-kem→ALG-PQ-01, ml-dsa→ALG-PQ-02, slh-dsa→ALG-PQ-03,
  lms→ALG-PQ-04, xmss→ALG-PQ-05, fn-dsa→ALG-PQ-06,
  hqc→ALG-PQ-07, dh→ALG-CL-03, ecdh→ALG-CL-04, mqv→ALG-CL-05,
  ecdsa→ALG-CL-07, eddsa→ALG-CL-08. The RSA node was **split into
  two nodes** matching the inventory's two RSA rows: `ALG-CL-01`
  "RSA (digital signature)" (function digital-signature, standard
  FIPS 186-5, standard_date 2023-02-03, source_url the CSRC FIPS
  186-5 news page) and `ALG-CL-02` "RSA (key encapsulation /
  transport)" (function key-establishment, standard SP 800-56B Rev.
  2, standard_date 2019-03, source_url the IR 8547 CSRC URL). Both
  keep family "integer factorisation", quantum_resistant False,
  status "quantum-vulnerable", cnsa_status "to be replaced; larger
  key sizes do not address the threat", deprecated_after 2030,
  disallowed_after 2035. Standard/category/edge ids (`pqc-std-*`,
  `pqc-cat-*`, `pqce*`) are unchanged.
- Reason: one canonical scheme; the single RSA node aggregated two
  inventory rows and could not be mapped 1:1.
- Evidence: the inventory's ALG-CL-01/ALG-CL-02 rows; FIPS 186-5
  publication date 3 Feb 2023 verified live 2026-12-04 (see (g)).
- Verification: validator 59/59 including the new direct id check
  (see C5); tests `test_pqc_schemas.py` fragment counts 24/44 and
  `pqc_algorithm` count 14 pass.
- Impact: fragment 23→24 nodes. The combined graph becomes
  1,612 nodes / 2,885 edges (was 1,611/2,884).

**C2. Fragment edges** (`pqc/graph/pqc_edges.json`).

- Original: 43 edges; REPLACES edges ML-KEM/ML-DSA/SLH-DSA→RSA;
  one DEPRECATES edge IR 8547→RSA (pqce037); IN_CATEGORY edges
  pqce030 (RSA→digital-signature), pqce031 (RSA→key-establishment).
- New: 44 edges. REPLACES rewire: ML-KEM→ALG-CL-02 (key exchange),
  ML-DSA→ALG-CL-01 (signatures), SLH-DSA→ALG-CL-01 (signatures).
  pqce037 DEPRECATES now targets ALG-CL-01; a new edge **pqce043**
  DEPRECATES IR 8547→ALG-CL-02 was added. IN_CATEGORY edges split
  by function (pqce030 from ALG-CL-01, pqce031 from ALG-CL-02).
  Edge-type counts now: STANDARDIZES 6, APPROVES 4, EXCLUDES 1,
  REPLACES 10, BACKUP_FOR 2, IN_CATEGORY 14, DEPRECATES 7.
- Reason / evidence: as C1; each edge's evidence text already
  stated which RSA function it concerned, so the split follows the
  evidence.
- Verification: all 7 RSA edges verified against their evidence
  text after the fix (see §7 for the assembly defect caught here);
  merge script output 1,612/2,885; validator 59/59.
- Impact: 44 edges; one new edge id (pqce043).

**C3. Combined graph** (`pqc/graph/combined_graph.json`).

- Original: 1,611 nodes / 2,884 edges (fragment 23/43).
- New: regenerated by running `pqc/graph/merge_pqc_graph.py`:
  1,612 nodes / 2,885 edges; `meta.pqc_fragment.nodes_added` 24,
  `edges_added` 44. Base 1,588 nodes / 2,841 edges preserved
  byte-identically (attribute-for-attribute, per the merge script's
  preservation check).
- Verification: merge script output; `tests/test_pqc_graph.py`
  combined counts 1612/2885 pass.

**C4. Merge script and graph prose** (`pqc/graph/merge_pqc_graph.py`,
`pqc/graph/GRAPH_INTEGRATION.md`).

- Original: merge docstring said "all PQC ids start with `pqc-` /
  `pqce`"; GRAPH_INTEGRATION §1 said "13 algorithm nodes… 43
  edges" and "(the SP 800-208 publication date, which this fragment
  does not state)"; §3 edge counts DEPRECATES 6, total 43, "RSA has
  two edges"; §4 combined counts 1611/2884 and the id-prefix
  sentence; §5 said "The PQC control-taxonomy categories (Workstream
  I) do not exist yet in this package."
- New: docstring states fragment algorithm ids are the inventory's
  `ALG-*` ids and standard/category ids are `pqc-*`, edge ids
  `pqce*`; §1 "14 algorithm nodes… 44 edges", the RSA two-node
  sentence, and the SP 800-208 sentence removed (the fragment now
  states the date — see C6); §3 DEPRECATES 7, total 44, "Each RSA
  row has one edge"; §4 combined 1612/2885 and the corrected
  id-prefix sentence; §5 now states the taxonomy exists
  (`pqc/control_taxonomy/`) and the validator checks crosswalk
  category references against it.
- Reason: the prose described the pre-alignment fragment.
- Verification: validator 59/59; tests pass.
- Impact: prose only; no merge logic changed.

**C5. Validator bridge** (`pqc/validation/validate_pqc.py`).

- Original: `validate_algorithm_references` collected edge refs
  only for endpoints starting with `"pqc-alg-"`; the cross-check
  was name-based with a comment saying the schemes differ; the
  module docstring said the fragment was "the source of truth until
  the Workstream I inventory lands"; `_validate_combined_graph`
  used +23/+43; total 58 checks.
- New: edge-endpoint prefix check accepts `("ALG-", "pqc-alg-")`;
  a **new check "fragment algorithm ids exist in the inventory"**
  proves by direct id equality that every fragment algorithm id is
  an inventory row (the name-based cross-check is retained as a
  belt-and-braces check); docstrings updated to state the inventory
  is the source of truth and the fragment shares its `ALG-*`
  scheme; `_validate_combined_graph` uses +24/+44; total **59
  checks**.
- Reason: the bridge is now a direct id check, not a name heuristic.
- Verification: `python3 pqc/validation/validate_pqc.py` →
  59/59, "ALL PQC VALIDATION CHECKS PASS".
- Impact: +1 validator check; no check weakened.

**C6. SP 800-208 fragment node** (`pqc/graph/pqc_nodes.json`,
node `pqc-std-sp-800-208`).

- Original: status_date null, source_url null.
- New: status_date "2020-10-30", source_url
  `https://csrc.nist.gov/Projects/Stateful-Hash-Based-Signatures`
  (CSRC project page), matching the catalogue row (already
  primary-search with that URL and date).
- Reason: the fragment previously omitted a date the catalogue
  already carried; the two files disagreed by omission.
- Evidence: catalogue row NIST-SP-800-208 (primary-search). Note:
  NIST's own news page says Published 2020-10-29 while the CSRC
  project page says "October 30, 2020"; the package follows CSRC.
- Verification: capability G's assessment of that node changes
  from `missing-status-date` to `review-due` with a days-in-state —
  no pinned check breaks (the verify §12 capability G check pins
  only `standards_assessed == 8`, FIPS 206 draft/stale-draft, IR
  8547 final, `len(upcoming_transitions) == 2`, all unaffected).
- Impact: one node, two fields.

**C7. Capability A code and tests that referenced `pqc-alg-*` ids.**

- `pqc/algorithms/pqc_a_dependency.py`: docstring example
  `pqc-alg-rsa` → `ALG-CL-02`. (No hardcoded ids in `common.py` —
  its maps derive from edges, so no change was needed there.)
- `pqc/benchmarks/datasets/bench_pqc_a.json` and
  `bench_pqc_b.json`: asset `crypto.algorithm_id` values remapped
  (SYN-A1 and SYN-A6 RSA → ALG-CL-02, TLS/fallback key exchange;
  SYN-A7 RSA → ALG-CL-01, internal CA). Bench A ground truth split:
  `blast_radius` RSA [SYN-A1, SYN-A6, SYN-A7] → ALG-CL-01 [SYN-A7],
  ALG-CL-02 [SYN-A1, SYN-A6]; `migration_paths` RSA final
  [ML-DSA, ML-KEM, SLH-DSA] → ALG-CL-01 final [ALG-PQ-02,
  ALG-PQ-03], ALG-CL-02 final [ALG-PQ-01]. `bench_pqc_g.json` had
  no `pqc-alg-` references and is untouched.
- `pqc/algorithms/CAPABILITY_SPECIFICATIONS.md`: "23 nodes / 43
  edges" → 24/44; "fragment covers 13 algorithms" → 14.
- `tests/test_pqc_algorithms.py`: all `pqc-alg-*` → `ALG-*`
  (ml-kem→ALG-PQ-01, ecdh→ALG-CL-04, hqc→ALG-PQ-07,
  ecdsa→ALG-CL-07, rsa→ALG-CL-02); unknown-id fixture
  `pqc-alg-nope` → `ALG-XX-99`.
- `tests/test_pqc_schemas.py`: fragment counts 23/43 → 24/44;
  `pqc_algorithm` count 13 → 14; EXCLUDES target
  `pqc-alg-slh-dsa` → `ALG-PQ-03`; allowed `function` tuple
  tightened by dropping "digital-signature; key-establishment"
  (no fragment node carries a dual function any more); watchlist
  pending count 9 → 1 (see (i)).
- `tests/test_pqc_graph.py`: docstring and combined counts
  1611/2884 → 1612/2885; shipped-combined `nodes_added`/`edges_added`
  23/43 → 24/44.
- `tests/test_pqc_validation.py`: uses synthetic `pqc-alg-a`
  fixture ids and was left unchanged (fixtures, not package data).
  `tests/test_pqc_graph.py` synthetic merge fixtures (`pqc-alg-a`,
  `pqc-alg-missing`) likewise left unchanged.
- Verification: full test suite 588/588; validator 59/59.
- Impact: the `pqc-alg` string now occurs in the package only in
  the inventory CSV/MD as part of source URLs containing
  "pqc-algorithm-reference" — not as id references.

### (d) Risk-model reconciliation — capability B vs the six-score model

Decision: **Workstream M's six-score model is the package's risk
engine.** Workstream A's capability B (Mosca X+Y>Z exposure scoring
prototype, `pqc/algorithms/pqc_b_exposure.py`, score =
round(0.6·sensitivity/5 + 0.4·urgency, 3), default Z=10 scenario
parameter) is documented as a **component/adapter feeding M's
scores**, not a rival score. Neither may be quoted as the package's
score without the reconciliation note.

- `pqc/algorithms/CAPABILITY_SPECIFICATIONS.md` (capability B
  section): the "Reconciliation required: the Workstream M risk
  model is the package's authoritative risk engine when it lands"
  paragraph was replaced with a resolved reconciliation stating
  that M's model (scores A–F, F = 0.40·A + 0.40·B + 0.20·E,
  always reported together with A–E) is the only risk score the
  package presents, and that capability B supplies the Mosca
  exposure logic and sensitivity-weighted urgency feeding M's score
  B and the harvest window. The "Classification: adaptation" line
  and the "prototype blocked on missing data" string elsewhere in
  the file are preserved unchanged.
- `pqc/risk_models/RISK_MODEL.md` (§1, after the "F must never be
  presented without A–E alongside it" paragraph): a "Relationship to
  capability B" paragraph stating the same, cross-referencing the
  capability spec.
- Reason: two scoring approaches in one package with no stated
  relationship would let a reader quote either as "the" score.
- Evidence: both models' definitions as shipped by workstreams A
  and M; no numbers changed in either.
- Verification: validator 59/59; no test pins either model's output
  against the other.
- Impact: prose only; no weights, formulas, or scores changed in
  either model.

### (e) Pass 7 record correction

- Original: the Pass 7 report states the verify script runs
  139/139; the on-disk Pass 7 baseline actually runs **140/140**.
- New: **one line** in the Pass 7.1 CHANGELOG entry (see §3) noting
  the correction. No Pass 7 history was rewritten anywhere else.
- Reason: the record should be accurate without rewriting history.
- Verification: the baseline was run before assembly (140/140);
  the Pass 7.1 entry carries the corrected figure.
- Impact: one CHANGELOG line.

### (f) Failed execs in Workstreams M and X

- Original: Workstreams M and X each logged one failed exec (exit
  1) in their sessions, with no explanation in their reports.
- New: recorded here as an open finding, not silently closed. All
  of M's and X's deliverables were verified present and passing in
  the assembly: the risk model, maturity model, questionnaire,
  worked examples, crosswalk CSV (100 rows), hybrid analysis and
  evidence catalogue all exist; the PQC validator passes 59/59 and
  the full test suite passes 588/588, which exercises M's and X's
  outputs (including the crosswalk CSV and the risk-model worked
  examples). No unfinished work was found in either workstream's
  deliverables.
- Reason: the failed execs themselves are not identifiable from the
  reports, so their cause cannot be determined from the record.
- Impact: none on the deliverables. Recorded as open item 2 in the
  assembly report.

### (g) Workstream R's 8 not-live-checked rows — all 8 verified live

All 8 rows were verified against their primary sources live on
2026-12-04. No row remains not-live-checked. Catalogue
verification-method counts before assembly: primary-live 6,
primary-search 29, secondary-corroborated 39, not-live-checked 8
(82 rows). After assembly (including the 3 RFC upgrades in (a)):
**primary-live 17, primary-search 28, secondary-corroborated 37,
not-live-checked 0.**

| Row | Original | New | Evidence (primary source read live 2026-12-04) |
|---|---|---|---|
| NIST-IR-8413 | date 2022-07-05; source_url empty; not-live-checked | date confirmed 2022-07-05; source_url `https://www.nist.gov/publications/status-report-third-round-nist-post-quantum-cryptography-standardization-process`; primary-live; note adds IR 8413-upd1 (updates as of 26 Sep 2022) | nist.gov publication page: Published July 5, 2022 |
| NIST-SP-800-52 | date 2019-08-01 (month precision); source_url empty; not-live-checked | date stands; source_url `https://doi.org/10.6028/NIST.SP.800-52r2`; primary-live; note adds NIST's 19 Nov 2026 announcement that Rev. 2 will be revised (PQC algorithms expected; minimum strength raised to 128 bits; Rev. 2 remains the published text) | DOI full text, Rev. 2, August 2019 |
| NIST-SP-800-37 | date 2018-12-01; source_url empty; not-live-checked | **date corrected to 2018-12-20**; source_url `https://www.nist.gov/publications/risk-management-framework-information-systems-and-organizations-system-life-cycle`; primary-live | nist.gov publication page: published December 20, 2018 |
| NIST-SP-800-30 | date 2012-09-01; source_url empty; not-live-checked | **date corrected to 2012-09-17**; source_url `https://www.nist.gov/publications/guide-conducting-risk-assessments`; primary-live | nist.gov publication page: published September 17, 2012 |
| NIST-SP-800-161 | revision "Rev. 1", publication "NIST SP 800-161 Rev. 1", date 2022-05-01; source_url empty; not-live-checked | revision **"Rev. 1 Update 1"**, publication **"NIST SP 800-161 Rev. 1 Update 1"**, **date 2024-11-01**; source_url `https://www.nist.gov/publications/cybersecurity-supply-chain-risk-management-practices-systems-and-organizations`; primary-live; note records the May 2022 Rev. 1 was withdrawn/superseded 1 Nov 2024 | nist.gov publication page; DOI 10.6028/NIST.SP.800-161r1-upd1; current text is Rev. 1 Update 1, published November 1, 2024. This aligns with Workstream X's crosswalk, which already cited "SP 800-161 Rev. 1 Upd. 1" |
| NIST-FIPS-180-4 | date 2015-08-01 (month precision); source_url empty; not-live-checked | date stands; source_url `https://csrc.nist.gov/pubs/fips/180-4/upd1/final`; primary-live; note adds NIST's 7 Mar 2023 decision to revise FIPS 180-4 | CSRC page: Date Published August 2015 |
| NIST-FIPS-202 | date 2015-08-01 (month precision); source_url empty; not-live-checked | date stands; source_url `https://nvlpubs.nist.gov/nistpubs/fips/nist.fips.202.pdf`; primary-live | nvlpubs PDF full text, "August 2015", DOI 10.6028/NIST.FIPS.202 (Federal Register notice effective 5 Aug 2015) |
| NIST-FIPS-186-5 | date 2023-02-01 (month precision); source_url empty; not-live-checked | **date corrected to 2023-02-03** (exact date now known); source_url `https://csrc.nist.gov/News/2023/nist-releases-fips-186-5-and-sp-800-186`; primary-live | CSRC news page: published 3 Feb 2023; approves RSA, ECDSA, EdDSA; DSA verify-only; FR notice 2023-02273 |

Prose updates (`pqc/standards/SOURCE_RESEARCH_CATALOGUE.md`):
the IR 8413 section (was "UNVERIFIED in this pass") now records
the live verification and the upd1 note; the combined
SP 800-52/53/37/30/161 + FIPS 180-4/202/186-5 section (was
"UNVERIFIED in this pass — revisions/dates not re-checked live")
now records the live verifications and the three date/revision
corrections, with SP 800-53 Rev. 5 Release 5.2.0 remaining
secondary-corroborated via tracker; the IETF lines updated per
(a) A5. No counts are stated in that document (only the
vocabulary), so no counts update was needed there.

- Verification: each URL above was opened live 2026-12-04;
  catalogue still 82 rows; validator 59/59.
- Impact: 11 catalogue rows changed in total (8 (g) rows + 3 RFC
  rows in (a)); 3 dates corrected, 1 revision corrected.

### (h) Weight sensitivity analysis — run, recorded in RISK_MODEL.md §10

- Original: Workstream M's open item — the weight sensitivity
  analysis (±0.10 re-runs) had not been run.
- New: run 2026-12-04 and recorded as new §10 of
  `pqc/risk_models/RISK_MODEL.md`. Method: each weight in
  `SCORE_DEFS` perturbed by ±0.10, one at a time, without
  renormalising the weight set, re-running `score_system` on all
  four worked examples (38 perturbations × 4 examples = 152
  re-runs plus baseline). Baseline reproduced the worked-example
  tables exactly (24/24 score values). **Result: 5 band changes in
  912 (example, score, perturbation) cells.** Ex1 Harbourlight B:
  baseline 49.8 Moderate → 52.2 High (`B.data_lifetime_years`
  −0.10) and 52.1 High (`B.harvest_exposure` +0.10) — B sits 0.2
  points below the 50 boundary. Ex4 Partial A: insufficient data →
  75.0 Critical under `A.crypto_dependency` +0.10 (answered weight
  0.45 → 0.55 crosses the 50% threshold). Ex4 Partial F:
  insufficient data → 57.5 High (`F.B` +0.10) and 66.2 High
  (`A.crypto_dependency` +0.10). All other 21 cells stable. Ex1 E
  stays exactly 50.0, Ex2 E exactly 75.0, Ex3 A exactly 25.0 across
  all perturbations (structural: all factor normalised values
  equal). Widest value swing: Ex3 C, 53.9–61.7 (7.8 points).
- Reason: §7 of the risk model requires the weights to be checked
  before a score drives a decision.
- Evidence: the run itself (script `/tmp/sensitivity.py`,
  assembly scratch, not shipped — reproducible from the method
  stated in §10 and the inputs tabulated in `worked_examples.md`).
- Verification: baseline 24/24 reproduced; per-cell ranges
  tabulated in §10.
- Impact: one new section; no weights changed. Practical rule
  recorded: before a score drives a decision, re-run with weights
  ±0.10 and check whether any band changes.

### (i) Monitoring gap — 9 PENDING watchlist URLs: 8 seeded, 1 stays PENDING

Watchlist `pqc/monitoring/watchlist.csv` had 16 rows, 9 PENDING.
After assembly: **15 seeded, 1 PENDING** (`cisa-pqc-list`).

| Row | New source_url | Evidence |
|---|---|---|
| nist-sp-800-208 | `https://csrc.nist.gov/Projects/Stateful-Hash-Based-Signatures` | CSRC project page; published Oct 2020 (NIST news page says Published 2020-10-29, CSRC announcement Oct 30, 2020; catalogue already carried this URL as primary-search with date 2020-10-30) |
| nsa-pqc-advisory-2026-12-02 | `https://media.defense.gov/2026/Dec/01/2004039413/-1/-1/0/CSA_Immediate_Actions_Push_Toward_PQC.PDF` | Seeded from the catalogue, where the row is already primary-live. **My re-open attempt of that URL on 2026-12-04 failed with HTTP 403 (access denied) from the fetcher — that request must not be repeated.** Recorded as: re-check attempt blocked (403); the row retains R's primary-live verification; I did not re-verify it. The 7-day cadence "until its text is verified on an NSA source" stands. |
| ec-pqc-roadmap | `http://data.europa.eu/eli/reco/2024/1101/oj` | EUR-Lex, Commission Recommendation (EU) 2024/1101 of 11 April 2024, OJ 12.4.2024. The roadmap document itself was published June 2025 by the NIS Cooperation Group (timeline row 23 Jun 2025). |
| enisa-pqc | `https://www.enisa.europa.eu/publications/post-quantum-cryptography-current-state-and-quantum-mitigation` | ENISA, "Post-Quantum Cryptography: Current state and quantum mitigation", May 2021 v2. (The Integration Study news page also exists: `https://www.enisa.europa.eu/news/enisa-news/post-quantum-cryptography-anticipating-threats-and-preparing-the-future`, 19 Oct 2022.) |
| iso-iec-pqc | `https://committee.iso.org/sites/jtc1sc27/home/wg2.html` | SC 27 WG 2 committee page (verbatim from search results). Honest note: **no ISO/IEC PQC standard is published yet**; SC 27 WG 2 work is ongoing (Standing Document 8; Classic McEliece / FrodoKEM ISO/IEC 18033-2 amendment in progress). The row tracks committee work. |
| etsi-qsc | `http://www.etsi.org/news-events/news/947-2015-03-news-etsi-launches-quantum-safe-cryptography-specification-group` | ETSI ISG QSC launch, 30 March 2015; QSC became a TC CYBER working group in 2017. |
| uk-ncsc-pqc | `https://www.ncsc.gov.uk/sites/default/files/pdfs/news/pqc-migration-roadmap-unveiled.pdf` | NCSC news, 20 March 2025, guidance "Timelines for migration to post-quantum cryptography", phases to 2028/2031/2035. |
| omb-eo-pqc | `https://www.whitehouse.gov/wp-content/uploads/2026/06/M-26-15-Execution-of-the-Migration-to-Post-Quantum-Cryptography.pdf` | OMB M-26-15, 24 June 2026, implements EO 14412 of 22 June 2026; five-phase timeline 2026–2035, agency plans due ~22 Oct 2026; NSS excluded. |
| **cisa-pqc-list — STAYS PENDING** | `PENDING` (unchanged) | No canonical cisa.gov URL was located in two searches (2026-12-04). The document exists — "Product Categories for Technologies That Use Post-Quantum Cryptography Standards", published 23 Jan 2026 per CISA, mandated by EO 14306 (6 June 2025, Dec 1, 2025 deadline), content corroborated by multiple secondary sources and a full-text mirror — but no cisa.gov URL was returned, and none was invented. Reason recorded: canonical cisa.gov URL not located via search; re-check by opening cisa.gov directly. |

Prose update (`pqc/monitoring/MONITORING_FRAMEWORK.md` §4):
"Seven rows carry verified URLs… Nine rows are PENDING" →
fifteen seeded, one PENDING; the "Known seeding leads" paragraph
updated (EU roadmap, UK timelines, EO 14412/M-26-15 leads now
resolved; the CISA lead kept as-is with the 23 Jan 2026 publication
confirmed). The `ietf-pqc` watchlist row URL
(`https://datatracker.ietf.org/doc/draft-ietf-tls-mlkem/`) was
already seeded and is out of scope for (i) — left unchanged.

- Verification: `tests/test_pqc_schemas.py` pending-count assertion
  updated 9 → 1 and passes; validator 59/59.
- Impact: 8 rows seeded; pending count 9 → 1.

## 2. Hub content bundle (new / kept)

- **New: `pqc/hub/pqc-hub-guide.md`.** Assembled hub guide: what
  PQC is and is not (PQC ≠ QKD, KEM ≠ encryption, PQC is not
  "quantum-proof", harvest-now-decrypt-later), the standards at a
  glance (13 rows), a condensed verified timeline, migration
  guidance in plain language (7 steps, from I's taxonomy and X's
  crosswalk — the crosswalk cited only for where frameworks touch
  cryptography, never as proof of a requirement), who must act by
  when (NSS vs federal vs private sector — no general private-sector
  mandate in the frameworks in scope, stated explicitly), 12 FAQs
  with sourced answers, and disclaimers (not legal advice, not
  certification, statuses as of 4 Dec 2026, crosswalk unreviewed).
  Every dated claim traces to `pqc-timeline.md`, the source
  catalogue, or a file linked inline. No swept phrase is used.
- **Kept, unchanged: `pqc/hub/pqc-timeline.md`** (109 dated rows),
  **`self-check-questionnaire.json`** (24 questions / 104 options),
  **`self-check-scoring.py`**, **`self-check-examples.md`**.
  Questionnaire fact check (2026-12-04): the questionnaire cites
  exactly one dated fact — FIPS 203/204/205 finalised 13 August
  2024 (help text) — which matches the timeline and the catalogue;
  no other dates or deadlines appear in the questionnaire, the
  examples, or the scoring script (grep-verified). No mismatch
  found; nothing was changed.
- **New: `pqc/hub/README.md`.** Manifest of hub files, the
  questionnaire fact-check record, how a site build consumes the
  files (guide → main page, timeline → timeline page/component,
  self-check JSON + scoring script → front end, watchlist → freshness
  re-check before each publish), and what the hub does not contain.
  Note recorded there: the timeline file has no rows for RFC 9954,
  RFC 9794, or the CISA list — the guide cites those from the hybrid
  doc / catalogue / watchlist instead.

## 3. Documentation (new files and append-only edits)

- **New: `PQC_INTEGRATION_REPORT.md`.** Integration report for the
  PQC module; §15 item 16 is the implemented-vs-still-needing-expert-
  validation verdict (see that file).
- **New: `PASS7-1_KNOWN_LIMITATIONS.md`.** Consolidated limitations
  from all five workstreams.
- **New: this manifest (`PASS7-1_CHANGE_MANIFEST.md`).**
- **CHANGELOG.md — Pass 7.1 entry appended** (earlier entries
  untouched; historical per-pass figures stay as recorded). The
  entry records the module contents, the counts, the (e) Pass 7
  record correction (139/139 → 140/140 on-disk), and the verify
  statement `python3 scripts/verify_pass4.py` → 153/153.
- **README.md — PQC module section added** after the "Pass 6–7
  components" section and before "Disclaimer": what the module is,
  layout, counts, how to run the validator, hub contents, and a
  **NOT YET ATTORNEY-REVIEWED** banner for the PQC module.

## 4. Per-pass verify updates (`scripts/verify_pass4.py`)

Workstream A deliberately left these for the assembly; the script
reported 148/153 before assembly (the 5 failures were exactly the
known assembly items).

- **EXPECTED_FILES 155 → 222.** The full list was generated from
  the actual filesystem after all new files existed — no agent's
  number was taken on trust. Composition: 155 Pass 7 files + 62
  Pass 7.1 workstream files (58 `pqc/` files + 4
  `tests/test_pqc_*.py`) + 5 assembly files (hub guide, hub README,
  `PASS7-1_CHANGE_MANIFEST.md`, `PQC_INTEGRATION_REPORT.md`,
  `PASS7-1_KNOWN_LIMITATIONS.md`).
- **File-count check name/count updated** to 222 (155 Pass 7 + 62
  Pass 7.1 workstream + 5 assembly).
- **`.py`/`.json` allowed-dirs check:** added `pqc/` to the allowed
  directories (condition and check name updated).
- **§12 PQC check counts updated** for the (c) alignment: fragment
  23/43 → 24/44; combined 1611/2884 → 1612/2885; shipped-combined
  `nodes_added`/`edges_added` 23/43 → 24/44.
- **Six self-count doc statements 140 → 153.** The verify script
  is self-counting via `_SELF_TOTAL` (= 153: 140 baseline + 13
  appended PQC checks; no new verify checks were added, so the
  total stays 153). The check is substring-based, so the 153/153
  string need only be present once per file. `CHANGELOG.md` carries
  it in the new Pass 7.1 entry (the Pass 7 entry's 140/140 line was
  **not** edited in place — that is Pass 7 history). The other five
  were updated in place to 153: `AUDIT_REMEDIATION_REPORT.md` line
  401 (Pass 7 addendum; line 325 is the Pass 6 addendum — left
  alone), `ROADMAP.md` line 49, `ARCHITECTURE.md` line 198,
  `CONTRIBUTING.md` line 49, `.github/workflows/ci.yml` line 46.
- **Result:** `python3 scripts/verify_pass4.py` passes **153/153**,
  all 13 appended PQC checks included.

## 5. Files changed in the assembly (summary)

New files (5): `pqc/hub/pqc-hub-guide.md`,
`pqc/hub/README.md`, `PASS7-1_CHANGE_MANIFEST.md`,
`PQC_INTEGRATION_REPORT.md`, `PASS7-1_KNOWN_LIMITATIONS.md`.

Modified workstream files (22): `pqc/standards/source_catalogue.csv`,
`pqc/standards/SOURCE_RESEARCH_CATALOGUE.md`,
`pqc/algorithm_inventory/algorithm_inventory.csv`,
`pqc/algorithm_inventory/ALGORITHM_INVENTORY.md`,
`pqc/graph/pqc_nodes.json`, `pqc/graph/pqc_edges.json`,
`pqc/graph/combined_graph.json` (regenerated),
`pqc/graph/merge_pqc_graph.py`, `pqc/graph/GRAPH_INTEGRATION.md`,
`pqc/validation/validate_pqc.py`,
`pqc/algorithms/pqc_a_dependency.py`,
`pqc/algorithms/CAPABILITY_SPECIFICATIONS.md`,
`pqc/benchmarks/datasets/bench_pqc_a.json`,
`pqc/benchmarks/datasets/bench_pqc_b.json`,
`pqc/crosswalk/pqc-crosswalk.csv`,
`pqc/crosswalk/PQC_CROSSWALK_METHODOLOGY.md`,
`pqc/crosswalk/CROSS_FRAMEWORK_ANALYSIS.md`,
`pqc/hybrid/HYBRID_CRYPTOGRAPHY.md`,
`pqc/regulatory_sources/international-bodies.md`,
`pqc/risk_models/RISK_MODEL.md`,
`pqc/monitoring/watchlist.csv`,
`pqc/monitoring/MONITORING_FRAMEWORK.md`.

Modified tests (3): `tests/test_pqc_algorithms.py`,
`tests/test_pqc_schemas.py`, `tests/test_pqc_graph.py`.

Modified package files (8): `scripts/verify_pass4.py`,
`CHANGELOG.md`, `README.md`, `AUDIT_REMEDIATION_REPORT.md`,
`ROADMAP.md`, `ARCHITECTURE.md`, `CONTRIBUTING.md`,
`.github/workflows/ci.yml`.

Unchanged workstream files: all other `pqc/` files, including
`pqc/hub/pqc-timeline.md`, the self-check files, the control
taxonomy, the asset inventory, the maturity model, the evidence
catalogue, `pqc/benchmarks/datasets/bench_pqc_g.json`,
`pqc/algorithms/common.py` and `pqc/algorithms/pqc_b_exposure.py`
(no code change — only prose reconciliation), and all 8 framework
CSVs + `graph/graph.json` + `graph/graph.graphml` (see §6).

## 6. What was NOT changed — byte-identical proof

The following are byte-identical to the Pass 7 baseline
(`~/workspace/agents/crosswalk-pass7/pkg/`), proved by
`diff -rq` / sha256 comparison run 2026-12-04 (command and result
in the assembly report):

- The 8 framework CSVs: `california-preview/data/ca_requirements.csv`
  and `ca_mappings.csv`; `colorado/data/co_requirements.csv` and
  `co_mappings.csv`; `eu-ai-act/data/eu_requirements.csv` and
  `eu_mappings.csv`; `nist-ai-rmf/data/nist_requirements.csv` and
  `nist_mappings.csv`.
- `graph/graph.json` and `graph/graph.graphml`.
- The Pass 7 baseline tree and the Pass 7 ZIP were not modified.
- Nothing was pushed or committed to GitHub.

## 7. Assembly defects found and fixed during the assembly

Two defects in the assembly's own first-pass script were caught by
its assertions / post-run checks and fixed before any verification
run; they are recorded here so the record is honest about the
process.

1. **pqce011 REPLACES edge targeted the wrong RSA row.** The
   remap loop read `e2["source"]` after it had already been
   remapped (ML-KEM → ALG-PQ-01), so the "ML-KEM replaces RSA key
   exchange" edge was pointed at ALG-CL-01 (signatures) instead of
   ALG-CL-02 (key exchange). Caught by a post-run evidence check
   (edge evidence says "key exchange"), fixed to ALG-CL-02, and all
   7 RSA edges were then verified against their evidence text.
2. **Crosswalk CSV column names.** The script used
   `regulatory_reference` / `source`; the actual headers are
   `regulatory_or_standards_reference` / `source_publication`. The
   script raised `KeyError` before writing the CSV (all earlier
   writes in that run had already succeeded). Fixed with the
   correct column names; exactly 4 cells changed in PQC-X064/65/66
   as asserted.

## 8. Fix pass — independent verification defects (4 December 2026)

Fix Agent (subagent session `87d9349a-2d0f-4021-9947-3f562dad54a2`).
All fixes below respond to `../crosswalk-audit/findings/pass7-1-verification-report.md`
(PASS WITH CONDITIONS, 4 Dec 2026: one P2, five P3s) plus the pre-existing
monitoring test failure the verifier adjudicated as not blocking. Every
changed URL/date was verified live in this session (4 Dec 2026) via
`browser.open` on a URL copied verbatim from search results, or is marked
UNVERIFIED. No Pass 7 baseline file was modified; no production code was
modified — the only code change is the test file in §8.7.

### 8.1 P2-1 — Cayman Islands October 2026 RSOG presented as in force; it is a consultation draft

**F1. Catalogue row KY-CIMA-RSOG** (`pqc/standards/source_catalogue.csv:64`).

- Original: status "In force"; `publication_date` "2026-10-01";
  `last_verified_date` "2026-12-04"; `verification_method`
  "primary-search"; notes "October 2026 RSOG (updated; original
  Rule/SoG gazetted 27 May 2020, in effect 27 Nov 2020; updated
  measures gazetted 14 Apr 2023). General cybersecurity framework for
  regulated entities … NO PQC-specific requirement … as of 4 Dec
  2026."
- New: status "Proposed (consultation — not yet effective)";
  `publication_date` "2026-10"; `last_verified_date` "2026-12-04";
  `verification_method` "primary-live"; notes rewritten to record
  that the proposed RSOG was issued for private-sector consultation
  7 Oct 2026, consultation closed 10 Nov 2026 (Harneys; CNS), RSOG
  §18.1 provides it comes into effect only within three (3) months of
  Gazette publication, no Gazette publication was evidenced as of
  4 Dec 2026, and the in-force instrument remains the April 2023
  version. The "no PQC-specific requirement" conclusion is unchanged.
- Reason: the verifier read the PDF live at the catalogue's own URL
  and found §18.1; the "In force" status was a real factual error.
- Evidence: the CIMA PDF read live 4 Dec 2026 via `browser.open`
  (`https://www.cima.ky/upimages/commonfiles/AppendixI-RuleandStatementofGuidance-CybersecurityandIncidentReporting_1791402640.pdf`),
  §18.1: "This RSOG will come into effect within three (3) months of
  the date that it is published in the Gazette." Harneys (7 Oct 2026)
  and CNS agree: consultation issued 7 Oct 2026, closed 10 Nov 2026,
  in force within three months of Gazette publication; the current
  in-force version is dated April 2023. The CIMA consultation cover
  (PSCP PDF) confirms it is a private-sector consultation on a
  proposed measure.
- Verification: `pqc/validation/validate_pqc.py` 59/59 after the
  change; `tests/test_pqc_algorithms.py` passes (the new status still
  classifies as canonical "proposed" under `pqc_g_lifecycle.py` —
  see the deviation note below). Catalogue still 82 rows; the
  `parse_date` helper accepts YYYY-MM, so the "rows without a
  publication date" count stays 1 (FIPS 206 only).
- Impact: one row, five cells. No other catalogue row changed except
  F4 (US-EO-14412) and F5 (NIST-HQC) below.
- Deviation from the verifier's suggested wording (recorded
  deliberately): the verifier suggested status "Proposed
  (consultation — not in force)". That wording contains the substring
  "in force", which the lifecycle classifier
  (`pqc/algorithms/pqc_g_lifecycle.py`, `_STATUS_RULES`) maps to
  canonical "final" — and the "final" rule is checked before the
  "proposed" rule, so the suggested text would classify the proposed
  RSOG as final. The adopted wording "Proposed (consultation — not
  yet effective)" contains no earlier-rule keyword and classifies as
  "proposed" (verified by running the classifier in the re-verification
  run). Same meaning, no classifier side effect.

**F2. Cayman regulatory-source file** (`pqc/regulatory_sources/cayman-islands.md`).

- Original: table row "October 2026 | Current RSOG (26 pages) …";
  source line "Primary-search: CIMA RSOG Oct 2026 PDF"; sources
  footer "Primary-search: CIMA RSOG Oct 2026 PDF."
- New: table row "October 2026 (consultation draft) | Proposed RSOG —
  not yet in force (26 pages) …"; added a "Status correction
  (4 December 2026)" paragraph recording the consultation dates, the
  §18.1 Gazette condition, and that the in-force instrument remains
  the April 2023 version; source line and footer now "Primary-live
  (re-read 4 Dec 2026)" with the §18.1 confirmation noted.
- Reason / evidence / verification: as F1. The "no PQC-specific
  requirement" finding (§1, §3) is unchanged.
- Impact: one file, table row + one added paragraph + two source
  lines.

**F3. Source-research catalogue prose** (`pqc/standards/SOURCE_RESEARCH_CATALOGUE.md:489`).

- Original: "Cayman Islands (CIMA): general cybersecurity RSOG
  (Oct 2026) with no PQC-specific requirement found."
- New: "… RSOG (Oct 2026, consultation draft — not yet in force) with
  no PQC-specific requirement found."
- Reason: consistency with F1/F2; the other two Cayman mentions in
  this file (§2 point 3 and §H) make no status claim and are unchanged.
- Impact: one parenthetical.

### 8.2 P3-1 — ALG-HY-01 `known_limitations` states the wrong IANA Recommended status

**F6. Inventory row ALG-HY-01** (`pqc/algorithm_inventory/algorithm_inventory.csv:31`).

- Original: `known_limitations` "… hybrid groups were approved with
  IANA 'Recommended N' status (no consensus on Recommended Y); …"
- New: "… X25519MLKEM768 is IANA Recommended: Y;
  SecP256r1MLKEM768 and SecP384r1MLKEM1024 are Recommended: N
  (RFC 10024 section 7); …"
- Reason: RFC 10024 §7 registers X25519MLKEM768 (4588) Recommended:
  Y; only the two P-curve groups are Recommended: N. The package
  already stated Y correctly in `CROSS_FRAMEWORK_ANALYSIS.md:124`
  and in crosswalk rows PQC-X054…X061; the inventory cell
  contradicted them.
- Evidence: RFC 10024 text read via search 4 Dec 2026 (§7.1
  X25519MLKEM768 "Recommended: Y"; §7.2 SecP256r1MLKEM768
  "Recommended: N"; §7.3 SecP384r1MLKEM1024 "Recommended: N"),
  corroborated by the IANA registry summary in three independent
  secondaries.
- Verification: validator 59/59 after the change; inventory still
  31 rows.
- Impact: one cell.

### 8.3 P3-2 — Hub guide attributes the continuing federal inventory duty to superseded M-23-02

**F7. Hub guide §5** (`pqc/hub/pqc-hub-guide.md:226`).

- Original: "The federal crypto inventories under OMB M-23-02 run
  annually until 2035."
- New: "The federal crypto inventories — begun under OMB M-23-02, now
  continued under OMB M-26-15, which functionally superseded M-23-02
  as operative civilian guidance (Jun 2026) — run annually until
  2035."
- Reason: the catalogue's own M-23-02 row records the functional
  supersession by M-26-15 (Jun 2026); attributing the continuing
  programme to M-23-02 alone was stale. The sentence keeps the 2035
  horizon as the programme's horizon (set by M-23-02) without
  asserting M-26-15 itself states 2035.
- Evidence: catalogue row `US-OMB-M-23-02` (unchanged); corroborated
  by `pqc/regulatory_sources/us.md:67` and
  `SOURCE_RESEARCH_CATALOGUE.md` §NSM-10/M-23-02, which already flag
  the supersession.
- Verification: no check asserts the old wording (grep); validator
  59/59 after the change.
- Impact: one sentence.

**F8. Timeline row 38** (`pqc/hub/pqc-timeline.md:38`).

- Original: "| 18 Nov 2022 | OMB M-23-02 — federal crypto inventories,
  annually from 4 May 2023 until 2035 | OMB | In force | Binding
  (federal civilian) |"
- New: status column "Functionally superseded by M-26-15 (Jun 2026)";
  event text unchanged.
- Reason / evidence: as F7.
- Impact: one cell.

### 8.4 P3-3 — HQC draft-FIPS expectation differs between files

**F9. Hub guide §2 table** (`pqc/hub/pqc-hub-guide.md:69`); **catalogue
row NIST-HQC** (`pqc/standards/source_catalogue.csv:6`); **inventory
row ALG-PQ-07** (`pqc/algorithm_inventory/algorithm_inventory.csv:18`).

- Original: hub guide "Selected 11 Mar 2025; draft FIPS expected
  2027."; catalogue "NIST said draft standard in about a year and
  final in ~2027. No public draft located as of 30 Nov 2026 per
  secondary review; …"; inventory "Selected for standardisation
  2025-03-11; FIPS 207 IN DEVELOPMENT - NOT FINAL. Draft standard
  expected early 2026, final expected 2027 (per NIST announcement)."
- New (identical core sentence in all three, with each file keeping
  its own surrounding context): "NIST expected a draft standard in
  about a year (~early 2026) and a final standard in ~2027 — an
  expectation, not a commitment. No public draft had appeared as of
  30 Nov 2026, so the draft expectation has already slipped."
- Reason: the three files stated three different expectations; the
  ~Mar 2026 draft expectation has now demonstrably slipped (no draft
  by 30 Nov 2026), while the ~2027 final remains an expectation, not
  a commitment. The sources support an expectation only.
- Evidence: NIST's March 2025 announcement / IR 8545 as reported in
  multiple secondaries (Wikipedia PQC-standardisation page; NIST
  announcement coverage): draft expected in about a year, final in
  2027. No public draft located as of 30 Nov 2026 (package's own
  secondary review, unchanged). Final IR 8547 (Oct 2026) says only
  that a FIPS specifying HQC-KEM is under development (catalogue note
  retained).
- Verification: validator 59/59 after the change; inventory still
  31 rows; catalogue still 82 rows; the classifier still maps
  NIST-HQC status "Selected (standard pending)" to "selected"
  (status field untouched).
- Impact: three files, one sentence each (plus two further
  consistency fixes below, F10/F11, in files the verifier did not
  name but which stated the same expectation differently).

**F10. Timeline row 100** (`pqc/hub/pqc-timeline.md:100`).

- Original: "| 2027 (expected) | HQC draft FIPS expected (per NIST, Mar
  2025 — "final in 2027"); FIPS 206 final expected late 2026 / early
  2027 (per secondary sources — unresolved) | …"
- New: "| 2027 (expected) | HQC final FIPS expected ~2027 (NIST
  expectation, Mar 2025 — not a commitment); the draft standard NIST
  expected ~early 2026 had not appeared as of 30 Nov 2026; FIPS 206
  final expected late 2026 / early 2027 (per secondary sources —
  unresolved) | …"
- Reason: the timeline said the *draft* was expected in 2027, which
  matched neither the hub guide nor the catalogue/inventory.
- Impact: one row.

**F11. Inventory prose** (`pqc/algorithm_inventory/ALGORITHM_INVENTORY.md:43`).

- Original: "FIPS 207 is planned; draft expected early 2026, final
  expected 2027 (per NIST's announcement)."
- New: "FIPS 207 is planned; NIST expected a draft standard in about
  a year (~early 2026) and a final standard in ~2027 — an
  expectation, not a commitment; no public draft had appeared as of
  30 Nov 2026, so the draft expectation has already slipped."
- Reason: same expectation, stated a fourth way; aligned to F9.
- Impact: one sentence.

### 8.5 P3-4 — EO 14412 Direct-requirement rows cite a vendor blog, not the instrument

**F12. Crosswalk rows PQC-X050/51/52/53** (`pqc/crosswalk/pqc-crosswalk.csv:51-54`).

- Original: `source_url`
  `https://www.opsmx.com/blog/executive-order-14412-pqc-deadlines-and-cbom-requirements/`
  (vendor blog) on all four rows; `source_publication` "Executive
  Order 14412, Securing the Nation Against Advanced Cryptographic
  Attacks (22 June 2026); OMB Memorandum M-26-15 (24 June 2026)";
  X050 `regulatory_or_standards_reference` "… FAR rule date per CSA
  research note (secondary source)."; X053 reference "… CBOM due
  date (~19 Mar 2027) is calculated from the order's 270-day clock
  per secondary sources."
- New: `source_url`
  `https://www.govinfo.gov/content/pkg/DCPD-202600417/pdf/DCPD-202600417.pdf`
  on all four rows (X052, an Indirect row on the same instrument, was
  updated too so the instrument is not cited two ways);
  `source_publication` now "Executive Order 14412, Securing the
  Nation Against Advanced Cryptographic Attacks (22 June 2026;
  91 FR 38483, 25 June 2026); OMB Memorandum M-26-15 (24 June
  2026)"; X050 reference now "FAR rule timing per EO 14412 Sec. 6(c)
  (180-day clock; proposed rule due ~19 Dec 2026)."; X053 reference
  now "CBOM due date (~19 Mar 2027) is calculated from the order's
  270-day clock in Sec. 5(d) (primary text read live 4 Dec 2026).";
  `last_verified_date` stays 2026-12-04 on all four rows (the fix pass had recorded 2026-12-05 in UTC; restated to the 4 Dec 2026 assignment date in Pass 7.2 Phase 2, and the primary text was re-read live 4 Dec 2026 — see PASS72_CHANGES_PHASE2.md).
  `source_section` was already correct (Sec. 4(b) / Sec. 5(d)) and is
  unchanged.
- Reason: Direct-requirement rows must cite the primary instrument,
  not a vendor blog. The facts were already correct (the verifier
  checked them against four secondaries); only the citation was
  below standard.
- Evidence: the govinfo DCPD PDF (DCPD-202600417) read live
  4 Dec 2026 via `browser.open` — full EO text, including Sec. 4(b)
  (key establishment by 31 Dec 2030; digital signatures by
  31 Dec 2031), Sec. 5(d) (CBOM minimum elements within 270 days),
  Sec. 6(c) (FAR proposed rule within 180 days), filed with the
  Office of the Federal Register 24 Jun 2026, published in the
  Federal Register 25 Jun 2026. The White House text was read live
  the same day and agrees verbatim. Federal Register citation
  91 FR 38483 corroborated by the LegiList reproduction of the
  Federal Register issue (Vol. 91, No. 121, 25 June 2026).
- Verification: validator 59/59 after the change; crosswalk still
  100 rows, relationship/confidence tallies unchanged (no mapping
  substance changed — citation only).
- Impact: four rows (URL + publication + verified date on each; one
  reference sentence each on X050 and X053). No rationale,
  relationship, or confidence cell changed.

**F13. Methodology sourcing note** (`pqc/crosswalk/PQC_CROSSWALK_METHODOLOGY.md:178`).

- Original: "EO 14412 —
  `https://www.opsmx.com/blog/executive-order-14412-pqc-deadlines-and-cbom-requirements/`
  (secondary explainer; Federal Register text not fetched in this
  pass)."
- New: "EO 14412 —
  `https://www.govinfo.gov/content/pkg/DCPD-202600417/pdf/DCPD-202600417.pdf`
  (primary instrument: Daily Compilation of Presidential Documents
  text, read live 4 Dec 2026; also published at 91 FR 38483,
  25 June 2026)."
- Reason / evidence: as F12.
- Impact: one line. The §7 source count "EO 14412 4" is unchanged.

**F14. Catalogue row US-EO-14412** (`pqc/standards/source_catalogue.csv:33`).

- Original: `verification_method` "primary-search";
  `last_verified_date` "2026-12-04"; notes ending "… Directs CISA
  CBOM minimum elements (due ~19 Mar 2027)."
- New: `verification_method` "primary-live"; `last_verified_date`
  "2026-12-04"; notes append "Primary text read live 4 Dec 2026
  (govinfo DCPD-202600417; White House page)." URL unchanged (the
  White House page, which resolves to the text read live).
- Reason: the primary text was read live in this fix pass; the
  catalogue's verification method should say so. (The catalogue
  already stated the 91 FR 38483 citation, which the live read
  confirmed.)
- Impact: one row, three cells. Catalogue verification-method tallies
  move from primary-live 17 / primary-search 28 to primary-live 19 /
  primary-search 26 (KY-CIMA-RSOG F1 and US-EO-14412 F14);
  secondary-corroborated stays 37; not-live-checked stays 0.

### 8.6 P3-5 — OpenSSH default claim stated without a verification flag

**F15. Inventory row ALG-HY-01** (`pqc/algorithm_inventory/algorithm_inventory.csv:31`).

- Original: `migration_applicability` "… Also the model for SSH
  (mlkem768x25519-sha256, default in OpenSSH 10.0) and IKEv2
  (RFC 9370). …"; `source_references` RFC 10024 + SP 800-227 news +
  IR 8547 PDF (no OpenSSH source); `verification_status`
  "VERIFIED-PRIMARY" with no flag on this sub-claim;
  `verification_date` "2026-12-04".
- New: migration cell now "… (mlkem768x25519-sha256, default in
  OpenSSH 10.0 since Apr 2025, verified against the OpenSSH release
  notes) …"; `source_references` gains
  `https://www.openssh.org/txt/release-10.0`;
  `verification_date` "2026-12-04". The claim is VERIFIED, not
  flagged UNVERIFIED — the primary source confirms it.
- Reason: the X report had listed this sub-claim as UNVERIFIED while
  the row carried an overall VERIFIED-PRIMARY with no flag.
- Evidence: OpenSSH release notes for 10.0 read via search
  4 Dec 2026 (`https://www.openssh.org/txt/release-10.0`, released
  2025-04-09): "the hybrid post-quantum algorithm
  mlkem768x25519-sha256 is now used by default for key agreement";
  corroborated by the OpenSSH project's own PQC page
  (`https://www.openssh.org/pq.html`): "it was made the new default
  scheme in OpenSSH 10.0 (April 2025)".
- Verification: validator 59/59 after the change.
- Impact: one row, three cells.

**F16. Hybrid analysis** (`pqc/hybrid/HYBRID_CRYPTOGRAPHY.md:143-145, 247`).

- Original: "OpenSSH `mlkem768x25519-sha256`: hybrid key exchange,
  default in OpenSSH 10.0 per secondary reporting. Vendor/product
  default, not an IETF standard. **UNVERIFIED in this pass**
  (version claim not re-checked live)." Open item 4: "X-Wing and
  OpenSSH hybrid defaults: verify live and decide whether they belong
  in the standardised/experimental inventory."
- New: the OpenSSH bullet now cites the 10.0 release notes (9 Apr
  2025, quoted) and is marked "**VERIFIED against the primary source
  (OpenSSH release notes, https://www.openssh.org/txt/release-10.0)
  4 Dec 2026.**" Open item 4 now covers X-Wing only ("still
  UNVERIFIED"); the OpenSSH half is recorded as resolved.
- Reason / evidence: as F15. X-Wing stays UNVERIFIED — it was not
  verified in this pass and is not claimed verified.
- Impact: one bullet + one open item.

### 8.7 Test repair — pre-existing date-dependent monitoring test (Pass 7 test repair)

**F17. `tests/test_monitoring.py`** — `TestPipelineRun.test_discovery_reports_due_state_and_next_due`
(line 1217) and the `datetime` import (line 21). TEST FILE ONLY.

- Original: `from datetime import datetime, timezone` and
  `self.assertEqual(discovered[0]["next_due"], "2027-01-03")`.
- New: `from datetime import datetime, timedelta, timezone` and the
  expectation is computed from the actual stored record:
  `latest = self.store.latest("eu-ai-act-consolidated")`;
  `last_checked = datetime.fromisoformat(latest["retrieved_at"]).date()`;
  `expected_next_due = (last_checked + timedelta(days=self.entry["check_interval_days"])).isoformat()`;
  `self.assertEqual(discovered[0]["next_due"], expected_next_due)`.
- Reason: the test pins `now=datetime(2026, 12, 4)` for
  `discover_sources`, but `check_source` stamps `retrieved_at` from
  the real clock (`monitoring/monitor.py:310`, `_utcnow()`), and
  `next_due` is last-checked + the 30-day interval
  (`monitoring/pipeline.py:102-103`). The hardcoded "2027-01-03"
  passed only when run on 4 Dec 2026; on any later run date it fails — the verifier reproduced the failure with
  `'2027-01-04' != '2027-01-03'` when run after 4 Dec 2026 (verifier §3, reproduced in the
  untouched Pass 7 baseline). The new expectation still asserts the
  real invariant — next_due = last-checked + check_interval_days —
  but derives last-checked from the record the test itself created,
  so it holds on any run date.
- Evidence: the verifier's reproduction in the untouched baseline;
  the code paths read in this pass (`monitor.py:310`,
  `pipeline.py:102-103`).
- Verification: the single test passes in the working copy; the full
  suite is 588/588 (see the fix report). The test still fails if the
  invariant is broken (verified by reasoning: the expectation is
  computed from the stored `retrieved_at`, independent of the
  `discover_sources` code path under test).
- Impact: test file only. **Proof no production code changed:**
  `diff -rq` of `monitoring/` against the Pass 7 baseline
  (`~/workspace/agents/crosswalk-pass7/pkg/monitoring/`) reports no
  differences, and the full-tree diff against the previous ZIP lists
  exactly 13 files changed (the 10 fix files in §§8.1–8.6, this test
  file, `CHANGELOG.md`, and this manifest) — no production file
  among them. `monitoring/monitor.py`
  byte-identical to the baseline (sha256 compared in the fix report).

### 8.8 Files changed in this fix pass (summary)

**Modified (13):** `pqc/standards/source_catalogue.csv`,
`pqc/standards/SOURCE_RESEARCH_CATALOGUE.md`,
`pqc/regulatory_sources/cayman-islands.md`,
`pqc/algorithm_inventory/algorithm_inventory.csv`,
`pqc/algorithm_inventory/ALGORITHM_INVENTORY.md`,
`pqc/crosswalk/pqc-crosswalk.csv`,
`pqc/crosswalk/PQC_CROSSWALK_METHODOLOGY.md`,
`pqc/hub/pqc-hub-guide.md`, `pqc/hub/pqc-timeline.md`,
`pqc/hybrid/HYBRID_CRYPTOGRAPHY.md`,
`tests/test_monitoring.py`, `CHANGELOG.md`,
`PASS7-1_CHANGE_MANIFEST.md` (this section).

**Unchanged:** all Pass 7 data (8 framework CSVs, `graph/graph.json`,
`graph/graph.graphml` — byte-identical to the Pass 7 baseline, see
the fix report), all other `pqc/` files, all other tests, all
production code. No file added or removed; file inventory stays
222.
