# Complete Source Verification Engine — Phase 3 (Pass 7.2)

Module: `algorithms/source_verification.py` · Tests: `tests/test_source_verification.py`
(36 tests) · Reference date: **2026-12-04** (package `common.REFERENCE_DATE`).

## 1. What it does

The engine consumes a Phase 2 verification record (18 contract fields —
see §3) and evaluates each record on **four separate dimensions** —
authority, freshness, independence, completeness — plus eight checks:
version/revision tracking, authenticity signals, citation/evidence
traceability, duplicate-source detection, contradictory-source
identification, superseded-source detection, broken-link detection,
jurisdiction applicability, and publication-vs-effective-date
validation. **There is no composite score anywhere in the module.**
A record can be authoritative and stale, fresh and derivative,
complete and unverified; collapsing those into one number would hide
exactly the failure a reviewer needs to see. This follows Algorithm
D's precedent (expose components, never hide them in one number).

## 2. The eight authority classes (A–H)

| Class | Label | Authority score | Freshness threshold |
|---|---|---|---|
| A | Primary authoritative source (law, regulation, directive, executive order, rule) | 1.00 | 365 d |
| B | Official government guidance (agency FAQ, advisory, memorandum) | 0.85 | 180 d |
| C | Official standards publication (FIPS, RFC, ISO/IEC standard, guideline) | 0.95 | 365 d |
| D | Regulatory interpretation (law firm / counsel) | 0.60 | 180 d |
| E | Secondary research (research body / study, incl. fallback) | 0.45 | 90 d |
| F | Industry publication (association / working group) | 0.35 | 90 d |
| G | Vendor publication (commercial issuer) | 0.20 | 90 d |
| H | Unverified / inaccessible source | 0.00 | — (null) |

Classification order: unverified/inaccessible status or method (or no
URL and no passage) → H, regardless of issuer. Then the record's own
`Primary_or_Secondary` flag, the issuing authority's kind, and the
publication kind. A and C are deliberately close: a final published
standard from its standards body is near-authoritative for what the
standard *says*; only the legislature/regulator is authoritative for
whether a *duty* exists. A primary read of a vendor blog is still a
vendor publication (class G) — the issuer, not the reading, decides
the class. Scores and thresholds are **stated conventions, not
measurements**: no calibration data exists. Every classification
carries a reason string naming the deciding signal. Vendor /
industry / interpretation signals are read from the **issuing
authority only**, never the title: a title names the subject, so an
independent assessment *of Anthropic's* work is secondary research
(class E), not a vendor publication — a distinction the test suite
pins as a regression (CIRG's assessment was initially misclassified
G on its title).

## 3. Contract schema (Phase 2 record file)

`pqc/standards/source_verification_records.csv` — 18 fields:
`Source_ID, Source_Title, Issuing_Authority, Original_URL,
Canonical_URL, Publication_Date, Effective_Date, Revision_or_Version,
Retrieval_Timestamp, Verification_Timestamp, Verification_Method,
Primary_or_Secondary, Source_Status,
Quoted_Passage_or_Evidence_Locator, Jurisdiction,
Applicability_Limitations, Confidence,
Outstanding_Verification_Requirements`.

**Missing record file:** `load_verification_records` returns zero
records plus a coverage report (`coverage: 0.0`, gap named); `run()`
never crashes and never claims full coverage. That file does not exist
yet at the time of writing (Phase 2 is building it concurrently), so
all real-data results below come from the adapted catalogue (§5).

## 4. Methodology

### 4.1 Freshness
Age = reference date minus the latest of `Verification_Timestamp` /
`Retrieval_Timestamp` / `Publication_Date`. Score 1.00 within the
class threshold, 0.50 within 2×, 0.25 within 3×, 0.00 beyond. Missing
dates → `null` with the reason stated, never scored 0. A latest date
after the reference date → `null` (future-dated record).

### 4.2 Completeness
Share of the 18 contract fields present and non-empty, with the
missing fields listed by name. The five traceability-critical fields
(`Original_URL`, `Canonical_URL`,
`Quoted_Passage_or_Evidence_Locator`, `Verification_Timestamp`,
`Verification_Method`) are reported separately as
`traceability_fields_missing`, so a record "complete" only on
administrative fields cannot hide a missing locator.

### 4.3 Independence — evaluated, never assumed
Records sharing a claim form a claim group. The claim key is the
quoted-passage fingerprint (word multiset, stop-words removed) or,
failing that, normalised title + issuing authority. Within a group a
pair is **independent** only when the two records have different
registrable domains AND different passage fingerprints AND neither
names the other as its origin. Same canonical URL → **duplicate**.
Same passage fingerprint, or same domain → **derivative**. Group
verdicts: `independent_corroboration` (≥2 mutually independent
records), `single_source`, `derivative_only`, `mixed`. Per-record
independence: 1.00 member of an independent pair, 0.50 sole source /
origin of a derivative group, 0.00 duplicate or derivative copy (the
copy is the later-retrieved, or secondary, record). **Two websites
repeating the same original claim are derivative, not corroboration**
— this is the rule the whole engine is built around, and the
synthetic fixtures in the test file prove it both ways (same passage
on two vendor blogs → `derivative_only`, copy scores 0.00; same claim
on two different domains with no shared passage → independent
corroboration, both score 1.00).

A shared URL across *different* claims is reported separately by
`detect_shared_urls`: it is a shared source, not a duplicate claim
(e.g. FIPS 204 and FIPS 205 legitimately cite the same Federal
Register notice). It caps the joint independence of the records that
share it, but each record is still a different publication.

### 4.4 Contradictory sources — both positions preserved
Records in a claim group disagreeing on `Source_Status`,
`Effective_Date`, or `Confidence` form a dispute. A dispute records
both positions verbatim, the exact disputed point(s), a
publication/effective-date comparison, the higher-authority position
(noted as the one to weigh, **not** as the winner), and the practical
implication (do not cite the claim as settled; cite both positions
with dates and authorities). `resolution` is always
`"unresolved — requires authority evaluation"`. **The newest source
is never automatically selected**: recency is one input to a human
authority evaluation, not a tie-breaker. The synthetic fixture
(Final vs Draft on the same claim) proves both positions survive and
no selection is made.

### 4.5 Superseded sources
Detected by (a) an explicit marker in status/notes, or (b) a later
record with the same normalised title + authority and a later
publication date. The flagged record is never deleted; the
superseding record is named where known. **Known weakness:** a marker
in the notes often describes a *prior version* being superseded while
the record itself is the current, superseding text. The flag means
"supersession mentioned — reviewer must confirm whether it is this
record or a prior version". All three catalogue flags (§5) are of
this kind.

### 4.6 Broken links, authenticity, dates, jurisdiction
- **Links (offline):** `broken_syntax` (no URL, or not http(s) with a
  host), `suspect` (record text reports dead/removed), or
  `not_live_checked` (valid syntax; liveness NOT re-checked). Liveness
  is never asserted offline. `live_check()` is opt-in, reuses the
  `check_links.py` vocabulary, and is never called by `run()`.
- **Authenticity:** offline signals only (official domain +
  primary method + passage present). The result is always
  `"unconfirmed"` with the missing signals named — this module never
  asserts authenticity from offline data. Per
  `verify_regulatory_status_claims`, only a direct live read of the
  authoritative source counts as verification of a status claim.
- **Dates:** flags effective-before-publication; status "in force"
  with an effective date after the reference date; publication after
  the reference date; effective date with no publication date.
- **Jurisdiction:** `applicable` / `mismatch` / `unknown` (no
  jurisdiction recorded, or a global/international record). A
  mismatch is a flag, not a deletion.

### 4.7 Missing-data treatment
A missing field makes the affected dimension `null` with a reason,
and the field is named in `missing_fields`. `null` is never silently
scored 0 — except class-H authority (0.00: an unverified source
contributes no authority) and a duplicate/derivative copy's
independence (0.00: the copy adds no independent support), both
definitional, not missing-data penalties.

## 5. Measured output on the real catalogue (baseline copy)

Run: `run_catalogue('<path-to-frozen-baseline-copy>')` — the frozen Pass 7.1
baseline copy, because the live file was **mid-edit by Phase 2**
during this run (its distribution shifted between two runs an hour
apart: B 15→16, C 25→26, E 33→31, shared URLs 14→13). The live file
is Phase 2's; the baseline numbers below are the stable, citable
measurement. All figures are engine output, not hand counts.

- **Records assessed:** 82. **Authority distribution:** A 3, B 15,
  C 25, D 0, E 34, F 3, G 2, H 0.
- **Why E is the largest class (34):** every one of the 34 E rows is
  `verification_method = secondary-corroborated` (33 of them) or a
  secondary research assessment (CIRG's independent assessment of
  Anthropic's lattice findings — classified E on its issuer, not G
  on its title, which merely names Anthropic as the subject). The
  catalogue adapter infers `Primary_or_Secondary` from that column,
  so a NIST standard whose primary text was not read in that pass is
  graded as the secondary evidence it actually rests on —
  conservative, and correct for the record as written. When Phase 2
  records mark such rows primary, they will move to B/C. The three A
  rows are the legislative/regulatory instruments (US EO 14412, EU
  Recommendation 2024/1101, CIMA RSOG); the two G rows are the vendor
  publications (Google Chrome, Anthropic); F covers the NIS
  Cooperation Group roadmap, the G7 call to action, and GSMA PQ.03;
  D is empty because no catalogue row is a law-firm interpretation.
- **Freshness:** 79 × 1.00, 3 × `null`. The three nulls
  (`NIST-HQC`, `US-EO-14412`, `KY-CIMA-RSOG`) were verified
  2026-12-05 — one day *after* the package reference date
  2026-12-04 — so freshness is null (future-dated), not scored.
  This is a real finding: three catalogue rows carry a verification
  date later than the package's reference date.
- **Independence:** 0.50 × 82. Every claim group is `single_source`
  (82 groups, 0 independent corroboration, 0 derivative-only). No
  two catalogue rows share a passage fingerprint, because each row's
  notes are unique prose. **The catalogue as recorded cannot
  demonstrate independent corroboration for any claim** — that is a
  property of the catalogue's notes-as-locator adaptation, and it
  will change only when Phase 2 records carry real quoted passages
  that can match across records.
- **Completeness:** 0.778 × 60 rows, 0.833 × 22 rows. Missing fields
  are structural, not sloppy: 59 rows lack `Effective_Date`,
  `Revision_or_Version`, `Jurisdiction`, `Confidence`; 22 lack
  `Effective_Date`, `Jurisdiction`, `Confidence`; 1 row
  (`NIST-FIPS-206`) additionally lacks `Publication_Date`. The
  catalogue has no columns for `Jurisdiction`, `Effective_Date`, or
  `Confidence` at all, so no adapted row can score above 0.833.
- **Shared URLs:** 14 canonical URLs cited by 2+ rows, covering 34
  records. Six of the 14 are secondary aggregator pages
  (`provendiligence.com`, `postquantum.com`, `qhquantumdoc.com` ×2,
  `qunoq.com`, `nhimg.org`) cited as the URL for official
  publications — e.g. all three NSA CNSA rows cite the Proven
  Diligence blog, and both EU CRA/DORA rows cite a QunoQ blog post.
  Those rows' traceability rests on a vendor/aggregator page, not
  on the official text; Phase 2's records should carry the official
  URL as `Canonical_URL` and the aggregator as provenance, not the
  other way round.
- **Superseded (flagged, scope to confirm):** 3 —
  `NIST-SP-800-161` (notes: Rev. 1 withdrawn/superseded 1 Nov 2024;
  the record itself is the current Rev. 1 Update 1 — the flag
  describes the prior version), `NSA-CNSA-2022-ADV` (its timetable
  superseded, not necessarily the advisory), `US-OMB-M-23-02`
  (functionally superseded as operative civilian guidance by
  OMB M-26-15, per secondary sources — the most genuinely
  superseded of the three).
- **Disputes:** 0. **Date conflicts:** 0. **Broken/suspect links:**
  0 (all 82 URLs are `not_live_checked` — syntactically valid,
  liveness never asserted offline). **Jurisdiction mismatches:** 0
  (no jurisdiction recorded on any adapted row, so every check is
  `unknown`). **Flagged records:** 3 (the three supersession flags
  above). **Class H:** 0.

### Worked examples (real catalogue rows)
- `NIST-FIPS-203` — class C (0.95), freshness 1.00, independence
  0.50 (sole source), completeness 0.833. Authoritative and fresh,
  but uncorroborated in this catalogue: no second independent source
  evidences the same claim.
- `NIST-FIPS-206` — class C, freshness 1.00 (verification date
  drives it), completeness 0.778, missing `Publication_Date`. Its
  notes record an unresolved conflict (secondary sources disagree
  on whether an initial public draft exists; the NIST project page
  read live 4 Dec 2026 lists no draft). The engine does **not**
  surface this as a dispute, because the disagreement lives in the
  notes prose, not in the status/effective-date/confidence fields —
  see Limitations.
- `GOOGLE-CHROME-P256` — class G (0.20). A vendor announcement,
  however fresh and however widely reported, contributes vendor-grade
  authority only. Its 15 Mar 2027 date is recorded as a future
  browser-policy intention, not as a verified regulatory deadline.
- `KY-CIMA-RSOG` — class A (1.00) as a law-kind instrument, but
  freshness `null` (verified 2026-12-05, after the reference date)
  and status "Proposed (consultation — not yet effective)". High
  authority does not make a proposal in force.

## 6. Relationship to Algorithm D and the source-integrity engine
- **Algorithm D** (`evidence_integrity.py`) is untouched. This engine
  is a separate, source-level module; it does not re-implement D's
  per-requirement composite and it produces no composite at all.
- **Algorithm 9** (`source_integrity.py`, Pass 6) tracks per-source
  integrity from monitoring snapshots (broken/redirected/changed
  documents). This engine is complementary: it classifies authority,
  evaluates independence, and adjudicates disputes — none of which
  Algorithm 9 does. Where they overlap (superseded, broken links),
  this engine works from the verification record fields, Algorithm 9
  from snapshots; a future pass could cross-check the two.
- The Pass 7 real-data finding that motivated this work (Algorithm D:
  93/101 rows flagged, driven by missing `verification_status`)
  is consistent with what this engine finds at source level: the
  catalogue's verification record is thin in exactly the fields
  this engine needs (`Jurisdiction`, `Effective_Date`, `Confidence`
  absent on all 82 rows; real quoted passages absent, notes used as
  a proxy).

## 7. Known limitations
1. All checks are offline and deterministic over recorded fields.
   No live liveness, redirect, or content-drift detection without a
   live check; `link_status` says so explicitly.
2. Passage fingerprints are lexical (word multisets), not semantic.
   A paraphrase of the same claim with different words is NOT
   detected as derivative; two different passages that share a
   fingerprint exactly would be grouped, though the full-fingerprint
   key makes that unlikely.
3. Contradiction detection compares recorded status / effective-date
   / confidence fields, not the substance of quoted passages. The
   FIPS-206 notes conflict (§5) is invisible to it. Passage-substance
   comparison is out of scope for this pass.
4. Catalogue adaptation is INFERRED: `Primary_or_Secondary` from
   `verification_method`; `Jurisdiction`, `Effective_Date`, and
   `Confidence` have no catalogue column and are empty; notes text
   stands in for the quoted passage. The E=33 reading (§5) is an
   artefact of that inference, and independence 0.50 × 82 is an
   artefact of unique notes prose. Re-run against the Phase 2 record
   file when it lands; expect the distribution to move.
5. Freshness thresholds and authority scores are stated conventions
   borrowed from `common.DECAY_THRESHOLDS_DAYS`; no calibration data
   exists. The module reports every dimension so any reader can
   re-weight; it does not claim its scores are "the" measure.
6. Supersession markers in notes are ambiguous about scope (§4.5):
   all three catalogue flags need a human to confirm whether the
   record or a prior version is the superseded one.
7. Authenticity is never asserted offline; a record on an official
   domain with a primary method and a passage is "consistent with
   authenticity", not authentic. Regulatory status claims in any
   output built on this engine must still be checked live against
   the authoritative source before being presented as settled (see
   `verify_regulatory_status_claims`).

## 8. Usage
```python
from algorithms import source_verification as sv
# Phase 2 records (missing file -> coverage gap, no crash):
result = sv.run()                                   # default record path
result = sv.run(records_path="pqc/standards/source_verification_records.csv")
# Catalogue (adapted, INFERRED):
result = sv.run_catalogue()                         # live catalogue
result = sv.run_catalogue("<path-to-frozen-baseline-copy>")   # frozen baseline copy
# Opt-in live liveness (never called by run()):
status, detail = sv.live_check("https://www.nist.gov/...")
```
`run()` returns a JSON-serialisable dict: `coverage`,
`authority_class_distribution`, `link_status_distribution`,
`claim_group_verdicts`, `claim_groups` (with derivation edges),
`disputes`, `superseded`, `shared_urls`, per-record `records`
(dimensions + reasons + flags), and `summary_counts`.
