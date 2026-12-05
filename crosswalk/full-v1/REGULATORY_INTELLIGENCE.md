# Regulatory intelligence — algorithm catalog

Derived scores computed from this package's own data by
`scripts/regulatory_intelligence.py` (Python 3, standard library only, no
network). Run from the repository root:

```
python3 scripts/regulatory_intelligence.py [--json out.json]
python3 scripts/regulatory_intelligence.py --impact CA-SB53-22757-12
python3 scripts/regulatory_intelligence.py --reference-date 2026-12-01
```

**What these scores are.** Analytic summaries of the crosswalk's mappings
and dates: which controls cover the most requirements, how much the four
frameworks overlap, how much evidence each requirement carries, which dated
items need attention first. **What they are not.** Legal conclusions. No
score in this document says whether a mapping is correct, whether a duty is
satisfied, or whether an organisation is compliant — the ISO/IEC 42001
standard text itself was never read for any row in this package, and there
has been no independent expert review (see "What High confidence means" in
the root README).

**On novelty.** Nothing here is patented or protected, and nothing is
claimed to be. A weighted average is not novel and is not presented as one.
The two constructions that do the differentiating work are the **greedy
marginal set cover** (Control Leverage) and the **Jaccard construction over
ISO-item sets** (Regulatory Convergence Index); everything else is a direct
count, ratio, or lexicographic sort over data this package already holds.
The value is that the scores are computed from the package's own verified
counts rather than asserted.

**Reproduction notes.** Every worked example below uses the script's actual
output on this package's data (run 4 December 2026, reference date
4 December 2026 unless stated). Where the script's numbers differ from the
independent audit's worked examples, the difference is stated in the
algorithm's section and in "Discrepancies vs the audit" at the end — the
script is the authority for the numbers in this document, not the audit.

---

## Implemented algorithms

### 1. Control Leverage (naive + greedy marginal set cover)

**Purpose.** Answer "which ISO/IEC 42001 items buy the most coverage?"
two ways: how many requirements each control Partially covers on its own
(naive), and how many *not-yet-covered* requirements each control adds
when controls are taken in the best order (greedy marginal).

**Inputs.** The four mappings CSVs. `Match_Strength` (exists),
`Control_ID` (exists), `Req_ID` (exists), framework of each row (exists).
The leverage weight per framework is a stated prior, not a measurement:
binding law (CA, EU, CO) = 1.0, voluntary guidance (NIST AI RMF) = 0.5.

**Formula / pseudocode.**
```
coverage[c] = {(framework, requirement) : mapping (c, requirement) is Partial}
CLS_naive(c) = sum(framework_weight(f) for (f, _) in coverage[c])
uncovered = union of all coverage sets
order = []
while uncovered:
    pick the control with the largest |coverage[c] ∩ uncovered|
    (ties: first appearance in the mappings CSVs, scanned CA, EU, NIST, CO
     in row order — this tie-break reproduces the audit's ordering exactly)
    uncovered -= coverage[picked]; order.append(picked)
```

**Output.** Per control: Partial-requirement count, framework breakdown,
CLS. Plus the greedy ordering with marginal gain and cumulative coverage
after each pick.

**Interpretation.** The naive count says how broad a control is; the
greedy order says how much *new* coverage each control adds once the
earlier picks are in place. A control with a high naive count but a low
marginal gain is redundant with the earlier picks. CLS weights binding-law
coverage over voluntary-guidance coverage.

**Edge cases.** Controls with zero Partial mappings (7.5.2, 9.3.3) never
appear in the greedy order. Requirements with no Partial mapping at all
(13 of 101) are never covered by any control. A tie between two controls
with equal marginal gain is decided by first appearance, not by CLS —
documented so the order is reproducible.

**False positives / negatives.** FP: a control looks high-leverage because
it Partially touches many requirements, but every one of those Partials
may be a thin thematic overlap (a Partial is not a pass). FN: a control
that is the *only* Partial for a requirement looks low-leverage by count
while being load-bearing for that requirement — the naive ranking hides
uniqueness. The greedy order is not the minimum set cover; it is a
greedy approximation, and its length depends on the tie-break (see the
worked example).

**Explainability.** Every number traces to named mappings: for any control,
`--impact` is not needed — the naive table lists the exact requirement
count per framework, and the greedy step lists exactly which requirements
were still uncovered when the control was picked.

**Worked example (this package).** 88 Partial-covered requirements,
67 controls with ≥1 Partial. Naive top 5: 9.1 = 14 (CA 5, EU 2, NIST 6,
CO 1; CLS 11.0); A.7.5 = 12 (CA 5, EU 3, NIST 1, CO 3; CLS 11.5);
6.1.2 = 12 (CA 3, EU 4, NIST 5, CO 0; CLS 9.5); A.8.2 = 11 (CA 5, EU 2,
NIST 1, CO 3; CLS 10.5); A.6.2.4 = 11 (CA 1, EU 3, NIST 7, CO 0;
CLS 7.5). Greedy
order, first eight: 9.1 (+14 → 14) → A.7.5 (+12 → 26) → A.5.4 (+8 → 34)
→ 6.1.2 (+7 → 41) → A.6.2.4 (+6 → 47) → A.8.2 (+6 → 53) → A.9.2 (+5 →
58) → A.8.4 (+4 → 62). Five controls cover 47/88 (53%); eight cover
62/88 (70%). The full greedy run takes 22 controls to cover all 88. The
audit's worked example (first five covering 47, eight covering 62) is
reproduced in order and in final totals; the step-1/2 cumulatives moved
(13 → 14, 25 → 26) because EU-AIA-ART17 gained a Partial on 9.1 in
Pass 6 (M-3: twenty new ART17 Partial rows).

### 2. Regulatory Convergence Index (RCI)

**Purpose.** Measure how much any two frameworks draw on the same ISO/IEC
42001 items — a single number per framework pair for "do these two
regimes ask for the same management-system evidence?"

**Inputs.** The four mappings CSVs: `Control_ID` per framework (exists).
No strength, confidence, or date input.

**Formula / pseudocode.**
```
S(f) = {Control_ID used in framework f's mappings, any Match_Strength}
RCI(a, b) = |S(a) ∩ S(b)| / |S(a) ∪ S(b)|     (Jaccard similarity)
mean RCI = average over the 6 framework pairs
```

**Output.** Six pair values (intersection / union / Jaccard) plus the mean.

**Interpretation.** 1.0 would mean two frameworks use identical ISO-item
sets; 0.0 means disjoint sets. High RCI means evidence built for one
framework transfers to the other; low RCI marks an outlier framework
whose duties reach items the others do not use.

**Edge cases.** The sets are built from ALL mappings, including None
rows: a None row still records that the framework's authors considered
the item against the requirement. Using Partial-only sets instead gives
lower values (mean 0.53 vs 0.61) — the all-mappings construction is the
one documented here and the one that reproduces the audit. Two empty sets
would give Jaccard 1.0 by definition (identical); that case does not occur
in this package.

**False positives / negatives.** FP: a high RCI can hide strength
differences — two frameworks may use the same item while one maps it
Partial and the other None (see Divergence Index, designed). FN: RCI
says nothing about requirements the frameworks do not share; two
frameworks can have RCI 0.94 while covering different duties.

**Explainability.** Each pair value is a fraction of two countable sets;
the sets themselves are listed in the JSON output.

**Worked example (this package).** Item-set sizes: CA 69, EU 47,
NIST 65, CO 31. CA–NIST 65/69 = 0.942; CA–EU 47/69 = 0.681; EU–NIST
45/67 = 0.672; EU–CO 26/52 = 0.500; CA–CO 31/69 = 0.449; NIST–CO 29/67
= 0.433. Mean 0.613. Reading: California and NIST are near-identical in
the items they draw on; Colorado is the outlier (0.43–0.50 against every
other framework). The audit's values (0.94, 0.68, 0.67, 0.50, 0.45, 0.43,
mean 0.61) are reproduced exactly.

### 3. Compliance Compression Ratio (CCR)

**Purpose.** Say how many requirements each control carries, so a reader
can see whether the crosswalk compresses (few controls, many requirements)
or spreads (many controls, few requirements each).

**Inputs.** Mappings CSVs (`Match_Strength`, `Control_ID`, `Req_ID`) and
requirements CSVs (counts per framework). All exist.

**Formula / pseudocode.**
```
effective CCR = (# requirements with ≥1 Partial) / (# controls with ≥1 Partial)
greedy CCR(k) = (requirements covered by the first k greedy picks) / k
gross CCR(f)  = (# requirements in framework f) / (# ISO items used by f)
```

**Output.** The effective ratio, the greedy ratios at k=5 and k=8, the
gross ratio per framework, and the per-control distribution (how many
controls cover 1 requirement, 2, …).

**Interpretation.** Effective CCR 1.31 means the average Partial-carrying
control covers 1.31 requirements — the crosswalk is close to one-to-one
at the margin, and the compression comes from the greedy head (9.4
requirements per control at k=5), not from the average control. A gross
ratio below 1 means the framework uses more ISO items than it has
requirements.

**Edge cases.** None-only controls and uncovered requirements are
excluded from the effective ratio by design — including them would
understate the compression (they contribute nothing to coverage). The
gross ratio uses ALL requirements in the framework, including the 6
unmapped California requirements, matching the audit's construction.

**False positives / negatives.** FP: a high greedy CCR(k) at small k
invites reading "five controls cover half the law" — they cover half the
*Partial-covered* requirements, and every one of those Partials still
leaves a Gap. FN: the effective ratio averages over controls that cover
one requirement and controls that cover thirteen; the distribution, not
the ratio, shows that spread.

**Explainability.** All three ratios are divisions of counts printed
alongside them.

**Worked example (this package).** Effective: 88 covered requirements /
67 controls with ≥1 Partial = 1.31. Greedy marginal: k=5 → 47/5 = 9.4;
k=8 → 62/8 = 7.75. Gross: CA 40/69 = 0.58, EU 18/47 = 0.38, NIST 37/65
= 0.57, CO 6/31 = 0.19. Per-control distribution (Partial requirements
per control): 1→6 controls, 2→8, 3→17, 4→9, 5→7, 6→7, 7→3, 8→2, 9→2,
10→2, 11→2, 12→1, 13→1; 2 controls (7.5.2, 9.3.3) have zero Partial.
Mean Partial mappings per control 4.6. All figures reproduce the audit.

### 4. Evidence Burden Index (EBI)

**Purpose.** Rank requirements by how much evidence an auditor would
have to look at: the number of Partial mappings plus the volume of the
evidence examples written for them.

**Inputs.** Mappings CSVs: `Match_Strength` and `Evidence_Examples`
(both exist). Only Partial mappings count — None mappings carry no
evidence artifacts by construction.

**Formula / pseudocode.**
```
EBI(req) = n_partial(req) + ceil(total Evidence_Examples characters
                                  across req's Partial mappings / 500)
```
Characters are counted as stored (including spaces).

**Output.** Top-10 highest-burden requirements, the full distribution of
EBI values, max and median.

**Interpretation.** A high EBI means the requirement's evidence is spread
across many controls and long evidence text — the most expensive
requirements to evidence, and the ones where a single control's evidence
gap hurts most. The median requirement is cheap (EBI 4); the tail is
long (max 32).

**Edge cases.** A requirement with many short evidence examples can score
below one with few long ones; the 500-character divisor is a stated
convention, not a measurement of reading time. Requirements with no
Partial mapping have no EBI (they carry no evidence artifacts).

**False positives / negatives.** FP: long evidence text may be
repetitive rather than substantive — character count measures volume, not
quality. FN: a requirement whose evidence is a single dense paragraph
scores low while being hard to satisfy.

**Explainability.** Each EBI decomposes into its two addends, both
printed: the Partial count and the character count.

**Worked example (this package).** Top 10: CA-SB53-22757-12 = 32 (26
Partial, 2,851 chars); EU-AIA-ART17 = 28 (24, 1,729); CO-SB26189-1702 =
17 (13, 1,631); CA-ADMT-7150 = 16 (13, 1,497); CA-AB2013-3111 = 13 (10,
1,429); CO-SB26189-1705 = 11 (9, 944); CO-SB26189-1704 = 8 (6, 713);
NIST-GOVERN-2-1-3 = 7 (6, 482); NIST-MAP-2-1-3 = 7 (6, 421);
NIST-MAP-5-1-2 = 7 (6, 384). Distribution: EBI 2→15 requirements, 3→18,
4→27, 5→12, 6→4, 7→5, 8→1, 11→1, 13→1, 16→1, 17→1, 28→1, 32→1; median 4.
EU-AIA-ART17 enters at #2 in Pass 6 (M-3: twenty new Partial rows).
Two of the audit's five worked examples reproduce exactly (CA-ADMT-7150
= 16; NIST-GOVERN-1-1 = 4, from 3 Partial and 323 chars). Three do not —
see "Discrepancies vs the audit".

### 5. Exposure Momentum (REM)

**Purpose.** Show how the package's dated exposure grows: how many
requirements are already effective versus how many become effective in
the next 12 and 13 months.

**Inputs.** Requirements CSVs: `Effective_Date` (exists for all 101
rows). Reference date: the package's latest verification date
(4 December 2026) unless `--reference-date` overrides it.

**Formula / pseudocode.**
```
stock = #{req : Effective_Date <= ref}
new_12m = #{req : ref < Effective_Date <= ref + 12 months}
new_13m = #{req : ref < Effective_Date <= ref + 13 months}   (cumulative)
REM(12m) = new_12m / stock;  REM(13m) = new_13m / stock
```

**Output.** Counts per bucket (already effective, +12 months, +13 months
cumulative, beyond 13 months), both REM ratios, and the per-framework
breakdown.

**Interpretation.** REM is a growth rate on the already-effective stock:
REM(13m) = 0.49 means dated exposure grows by about half again within 13
months. The per-framework breakdown shows where the growth sits.

**Edge cases.** `Effective_Date` means different things per framework
(California: the date the duty first bites; EU: earliest application
date; Colorado: the statute's effective date; NIST: publication date,
where no duty takes effect). The buckets compare dates, not duties — the
script prints that caveat with every run. A requirement with a missing
`Effective_Date` would raise; none is missing in this package.

**False positives / negatives.** FP: the 13-month jump is dominated by
one day (2 December 2027, the EU Annex III application date — 14 of the
33 newly effective requirements), so REM(13m) overstates a steady
growth rate. FN: phased duties whose later phases fall outside the
window are invisible to REM.

**Explainability.** Every bucket is a count of named requirements; the
per-framework table shows which framework contributes what.

**Worked example (this package, reference 4 December 2026).**
Already effective: 68. Within 12 months: +32 (REM 0.47). Within 13
months (cumulative): +33 (REM 0.49). Beyond 13 months: 0. Per framework:
CA 27 already effective, +12 within 12 months, +1 in the 13th month;
EU 4 already effective, +14 within 12 months (all 2 Dec 2027); NIST 37
already effective; CO 0 already effective, +6 within 12 months (all
1 Jan 2027). The 13-month figure (33, REM 0.49) reproduces the audit.
The 12-month figure does not — see "Discrepancies vs the audit": the
audit used the 1 December 2026 snapshot as its reference, which puts the
2 Dec 2027 Annex III batch outside the 12-month window (+18, REM 0.26);
the script's 4 December 2026 reference puts it inside (+32, REM 0.47).
`--reference-date 2026-12-01` reproduces the audit's numbers exactly.

### 6. Evidence Decay

**Purpose.** Say, per framework, whether the evidence the package rests
on is fresh, due for re-check, or stale — as of the run date (or
`--reference-date`).

**Inputs.** `Snapshot_Date` and `Last_Reviewed` from the requirements and
mappings CSVs (both exist). Per-source-class thresholds, stated in the
code: statute 365 days, regulation 180 days, court docket 30 days,
guidance 180 days, standards documentation 365 days, secondary
commentary 90 days. Governing class per framework: CA statute, EU
regulation, NIST standards documentation, CO statute.

**Formula / pseudocode.**
```
last_checked(f) = max(Snapshot_Date, Last_Reviewed) over f's rows
age(f) = reference_date - last_checked(f)     (days)
status(f) = FRESH if age <= threshold
            DUE   if age <= 2 * threshold
            STALE otherwise
```
The 2x DUE boundary is a stated convention of this script, not a legal
rule. Colorado's docket-dependent items are additionally scored against
the court-docket threshold (30 days), using the last recorded docket
position (16 Nov 2026).

**Output.** Per framework: governing class, threshold, last-checked date,
age in days, status; plus the Colorado docket-class line.

**Interpretation.** FRESH means the framework was checked inside its
class threshold; DUE means it is past the threshold but inside twice it
— schedule the re-check; STALE means the evidence is older than twice
the threshold and should not be relied on without re-verification.

**Edge cases.** A framework whose rows carry mixed classes is scored on
its governing class only; the Colorado docket line exists because CO's
open items genuinely rest on a different class (court docket) with a much
shorter threshold. `Last_Reviewed` is mostly blank, so the score usually
falls back to `Snapshot_Date`.

**False positives / negatives.** FP: a framework can read FRESH while a
single open item inside it rests on stale evidence (the framework score
is an aggregate — the Early-Warning list carries the per-item ages).
FN: a framework can read DUE/STALE while its individual sources are
unchanged since the check — decay measures time since verification, not
whether the law changed.

**Explainability.** Each status shows its threshold, last-checked date,
and age, so any reader can recompute it from the CSVs.

**Worked example (this package, as of 4 December 2026).** CA: FRESH
(statute, 365d, last checked 2 Dec 2026 — the CPPA `Last_Reviewed` —
age 2d). EU: FRESH (regulation, 180d, last checked 4 Dec 2026, age 0d).
NIST: FRESH (standards documentation, 365d, last checked 1 Dec 2026,
age 3d). CO: FRESH (statute, 365d, last checked 1 Dec 2026, age 3d);
CO docket class: FRESH (court docket, 30d, last checked 16 Nov 2026,
age 18d). Every framework is FRESH at the package date, as expected —
the package was verified days before.

### 7. Source Authority Score (SAS)

**Purpose.** Rank the authority of the sources the mappings rest on, and
show — per requirement — the weakest source any of its mappings rests on.

**Inputs.** Mappings CSVs: `Source_Type` (exists). Rank order (lower is
stronger): 1 Official text read; 2 Official URL cited, direct read not
confirmed; 3 Government document; 4 Court/docket record directly read;
5 Secondary (law firm); 6 Mirror. Ranks 3–4 do not occur as `Source_Type`
values in this package; they are listed so the ordering is complete if
they appear. Citation count is deliberately excluded — a much-cited
secondary source is still secondary.

**Formula / pseudocode.**
```
rank(t) = the rank above, or None if t is unlisted
Authority(requirement) = max rank over its mappings (the WEAKEST link)
```

**Output.** Per-framework counts of each `Source_Type`; the distribution
of weakest rank per requirement; any unranked `Source_Type` values.

**Interpretation.** A requirement whose weakest rank is 1 rests entirely
on directly read official text. A weakest rank of 5 means at least one of
its mappings rests on a law-firm secondary source — the mapping is only
as strong as that source.

**Edge cases.** Requirements with no mappings (6 California rows) carry
no rank and are counted separately. An unlisted `Source_Type` is reported
as unranked rather than silently dropped.

**False positives / negatives.** FP: a requirement can score rank 1 while
its mapping is wrong — authority of source is not correctness of mapping
(see the README's "What High confidence means"). FN: a secondary source
can be accurate (the Orrick PDF for AB 1405 was the best available
source when leginfo returned 403) while scoring 5.

**Explainability.** The rank table is printed in full; any requirement's
weakest rank traces to the named mapping rows carrying that source type.

**Worked example (this package).** Per-framework counts: CA 121
Official text read / 2 Secondary (law firm); EU 90 Official; NIST 127
Official; CO 47 Official. Weakest rank per requirement: 94 requirements
at rank 1, 1 requirement at rank 5 (CA-AB1405-11549-82, whose two
mappings rest on the Orrick PDF), 6 requirements without mappings carry
no rank. No unranked `Source_Type` values. The audit's SAS rank order
(1 primary authority directly read … 6 mirror) is the same ordering.

### 8. Early-Warning list (REWS)

**Purpose.** Order the package's dated watch items so the next check
looks at the most urgent first — by a lexicographic sort, not a weighted
score, so the ordering rule is auditable.

**Inputs.** The watch items are encoded as data in the script
(`WATCH_ITEMS`), drawn ONLY from the package's triage/methodology docs:
CO-U-01…CO-U-05, EU-U-05, CA U-05/U-06/U-08/U-09/U-10/U-11, N-02, plus
the 17 Dec 2026 PI-motion date (carried by CO-U-02 and CO-U-05), the
1 Jan 2027 CO effective date (CO-EFF-2027), and the 2 Dec 2027 EU Annex
III date (EU-ANNEX-III-2027). Each item carries a trigger date (or
none), a litigation flag, a blast radius (requirements affected), the
date its underlying evidence was last checked, and its source file ref.

**Formula / pseudocode.**
```
sort key, in order:
  (1) dated trigger within 30 days of the reference date first
      (an overdue trigger counts as within-window)
  (2) litigation pending first
  (3) blast radius (requirements affected) descending
  (4) evidence freshness ascending (stalest evidence first)
```

**Output.** The ordered list (15 items) with, per item, the reasons its
position follows from the sort keys.

**Interpretation.** The list is a work queue for the next check, not a
risk ranking: position 1 is "look at this first", not "this is the most
dangerous". The reasons printed per item make the order checkable by
hand.

**Edge cases.** Items with no dated trigger can never satisfy key (1);
they sort on litigation, blast radius, and freshness. Two items with the
same trigger, litigation flag, and blast radius sort on evidence age;
identical ages keep insertion order (stable sort).

**False positives / negatives.** FP: an item can rank high on a near
trigger that turns out to be a non-event (e.g. the PI motion may not be
filed on 17 Dec 2026 — the date is conditional on 'final adoption'
meaning 19 Nov 2026). FN: an item with no trigger date and no litigation
can sit low while its evidence quietly ages — key (4) only breaks ties
within the same blast radius.

**Explainability.** The sort is lexicographic, so any item's position is
explained by at most four comparisons, all printed.

**Worked example (this package, reference 4 December 2026).**
1. CO-U-05 — PI motion / docket position (trigger 17 Dec 2026, 13d away;
litigation; blast 6; evidence 18d old). 2. CO-U-02 — enforcement stay
(same trigger; litigation; blast 6; evidence 11d old). 3. CO-EFF-2027 —
SB 26-189 remaining sections take effect (trigger 1 Jan 2027, 28d away;
blast 6). 4. CO-U-01 — AG rules not final (same trigger; blast 3).
5. CA-U-11 — codified Gov. Code re-check (same trigger; blast 2).
6. CA-U-05 — Ninth Circuit decision No. 26-1591 (no trigger; litigation;
blast 7). 7. N-02 — AI RMF revision (blast 37). 8. EU-ANNEX-III-2027
(blast 14). 9. CO-U-03 — $20,000 penalty codified read (blast 6).
10. EU-U-05 — Commission deliverables (blast 5). 11. CA-U-10 — Labor
Commissioner guidance on SB 947 (blast 4; evidence 13d old). 12. CA-U-08
— AG §22757.3(c) mechanism (blast 4; evidence 13d old). 13. CA-U-09 —
codified Lab. Code display (blast 4; evidence 10d old). 14. CO-U-04 —
adopted rules text not read (blast 3). 15. CA-U-06 — §7157/§7124
portals (blast 2).

### 9. Change-Impact Propagation — `impact(requirement_id)`

**Purpose.** Answer "if this requirement changes, what else moves?"
by traversing the mapping graph two hops out.

**Inputs.** The four mappings CSVs: `Req_ID`, `Control_ID`,
`Match_Strength` (all exist). No other input.

**Formula / pseudocode.**
```
controls(req) = {Control_ID : mapping (c, req) exists}
affected(req) = {Req_ID : mapping (c, r) exists for some c in controls(req)}
frameworks(req) = {framework of r : r in affected(req)}
```
Both the all-strengths traversal and the Partial-only traversal are
reported; the all-strengths traversal is the primary result.

**Output.** For a requirement: its control set, the affected-requirement
set (including itself), the count of other requirements, and the
frameworks touched. CLI: `python3 scripts/regulatory_intelligence.py
--impact CA-SB53-22757-12`.

**Interpretation.** A requirement with a large affected set is a hub: a
change to its text (or to any of its controls' scope) ripples across
many requirements in several frameworks. A requirement whose affected set
is itself alone is isolated.

**Edge cases.** An unknown `Req_ID` returns no result (exit 1). A
requirement with no mappings (the 6 unmapped California rows) has an
empty control set and an affected set of itself alone. The traversal is
two hops, not transitive closure — it answers "what shares my controls",
not "what shares my controls' controls".

**False positives / negatives.** FP: sharing a control does not mean two
requirements impose the same duty — the traversal is structural, and a
shared thin Partial can inflate the affected set. FN: two requirements
can be substantively linked (same underlying duty, different controls)
and the traversal will miss the link entirely.

**Explainability.** The affected set is a list of named requirements and
the controls that connect them; any reader can verify one hop by
filtering the CSVs.

**Worked example (this package).** `impact(CA-SB53-22757-12)`:
31 controls, 66 requirements affected (65 others), frameworks CA, CO,
EU, NIST — the largest hub in the package. Partial-only: 26 controls,
61 requirements affected. `impact(CO-SB26189-1702)`: 16 controls, 56
requirements affected, all four frameworks. The audit's blast-radius
figure for CA-SB53-22757-12 was 62 nodes; the script's traversal gives
66 requirements (97 nodes counting requirement + controls + others, or
87 on the Partial-only traversal). The audit's node-counting convention
was not stated, so the 62 is not reproduced — see "Discrepancies vs the
audit".

### 10. Dependency concentration

**Purpose.** Name the load-bearing controls and requirements: the few
items the package leans on most.

**Inputs.** The four mappings CSVs (`Control_ID`, `Req_ID`,
`Match_Strength`). All exist.

**Formula / pseudocode.**
```
top controls = the 5 controls with the most distinct Partial requirements
top requirements = the 5 requirements with the largest control fan-out
                   (distinct controls, all strengths and Partial-only)
```

**Output.** Both top-5 lists with their counts.

**Interpretation.** Concentration is a single-point-of-failure warning:
if the scope of 9.1 were read differently, 14 requirements' Partial
coverage would move at once. The fan-out list is the mirror image: the
requirements whose evidence is spread thinnest across controls.

**Edge cases.** Ties at the 5th position are broken by requirement/control
ID order (deterministic, documented in the code's sort). A control that
covers many requirements all in one framework looks concentrated
globally while being narrow in practice — the framework breakdown in the
leverage table shows that.

**False positives / negatives.** FP: a control can top the list through
many thin Partials rather than deep coverage. FN: a control that is the
sole Partial for several requirements will not top the list, while being
irreplaceable for them.

**Explainability.** Both lists are counts of named rows.

**Worked example (this package).** Top 5 controls by distinct Partial
requirements: 9.1 (14), A.7.5 (12), 6.1.2 (12), A.8.2 (11), A.6.2.4 (11).
Top 5 requirements by control fan-out (all strengths / Partial only):
CA-SB53-22757-12 (31 / 26), EU-AIA-ART17 (25 / 24), CO-SB26189-1702
(16 / 13), CA-ADMT-7150 (13 / 13), CA-AB2013-3111 (12 / 10).

---

## Designed, not implemented

The following concepts are specified here with their formulas and the
exact missing inputs that block implementation. None of them is computed
by `scripts/regulatory_intelligence.py`, and none of the numbers below
should be quoted as package outputs. The audit's worked figures are
quoted for the design only, where the audit gave them.

**Pass 6 implementation status (4 December 2026).** The ten Part 3
algorithms in `algorithms/` now implement or partially implement most of
these concepts; the notes below are the honest status per concept (see
`ALGORITHM_CATALOG.md` and `algorithms/` for the full record):

- Requirement Volatility → Algorithm 7 (Regulatory Volatility
  Forecasting) implements a rule-based prototype only: ordinal
  LOW / ELEVATED / HIGH bands from observable inputs (open items,
  phase-in dates, litigation flags). The RVS formula itself is NOT
  implemented — its priors are unmeasured and there is no version
  history to validate against (backtest: NOT VALIDATED, 0 genuine
  amendment events).
- Compliance Friction → folded into Algorithm 10's cost model as the
  effort term (CFS is not computed as a standalone score; the
  per-requirement open-item term is still hand-derived via the graph's
  OPEN_ITEMS, not stored per requirement).
- Blast-Radius (source-level) → Algorithm 4 implements the
  requirement/control traversal with a stated node-counting convention
  (CONFIRMED = hop 1, POSSIBLE = hop ≥ 2). The source-level half is
  still blocked on the canonical source registry.
- Claim-Evidence Consistency Engine → implemented as the
  `claim_evidence` heuristic (keyword overlap between a mapping's Gap /
  Rationale and its requirement text). It is a heuristic, NOT the
  predicate engine designed here: there is still no machine-readable
  claim registry, and on real data it flags 300/387 rows
  "inconsistent" — a method needing recalibration, not 300 wrong
  mappings.
- Dependency Graph → Algorithm 1 (Obligation Dependency Engine)
  implements the requirement/control half (betweenness, articulation
  points, conditional dependencies). The source half is still blocked
  on the canonical source registry.
- Divergence Index → Algorithm 2 implements `RDI_presence` (1 − RCI)
  and TF-IDF cosine similarity over provision text; `RDI_strength`
  is NOT COMPUTED (the per-(control, framework) strength aggregation
  is still undefined). No automatic equivalence verdict is emitted.
- Legal Uncertainty Gradient → Algorithm 5 implements ordinal
  propagation (VERIFIED / PARTIAL / UNKNOWN labels only, weakest-link
  with a stated raise exception). The per-row uncertainty-bucket
  assignment designed here is NOT implemented — no per-row
  uncertainty-cause field exists in the CSVs.
- Obligation Collision Detector → Algorithm 6 implements a rule-based
  candidate screen (4 honesty classes; 0 confirmed textual conflicts
  on real data). It does NOT declare two laws legally incompatible;
  classes 2–3 are review queues.
- Control Survivability → Algorithm 8 implements descriptive
  ROBUST / MIXED / FRAGILE bands from observable factors only. The
  CSS formula itself is NOT computed — its RVS factor is omitted
  (see Algorithm 7), and no survival probability is emitted.

### Requirement Volatility (RVS)

**Formula.** `RVS(req) = 1 − Π(1 − pᵢ)` over the risk factors bearing on
the requirement, with stated priors p_phased = 0.30, p_openitem = 0.40,
p_imminent = 0.20, p_amended = 0.30. The priors are stated, not measured.

**What blocks implementation.** (1) The pᵢ are priors, not measurements:
the package holds no observed base rates for phase-in, amendment, or
litigation events, so RVS would be arithmetic on guesses. (2) There is no
time series of requirement texts — no versioned history of any
requirement against which volatility could be observed. (3) The
per-requirement risk-factor assignment (which factors bear on which
requirement) is not recorded in the data; open items are recorded at
framework level, not mapped to requirements.

### Compliance Friction (CFS)

**Formula.** `CFS(req) = ln(1 + n_partial) + n_none + n_open_items +
n_future_phase_dates`.

**What blocks implementation.** `n_partial` and `n_none` exist per
requirement; `n_future_phase_dates` is derivable from `Effective_Date`.
`n_open_items` does not exist per requirement: the triage records open
items (U-05, CO-U-01, …) at framework level without a per-requirement
mapping, so the term would have to be hand-derived for each of the 101
requirements before the formula could run.

### Blast-Radius (source-level)

**Formula.** A bipartite graph source → requirement → control, with the
blast radius of a source (or a control, or a requirement) as the count of
nodes reached within the declared traversal. The audit's worked examples:
the NIST PDF (127 mappings) → 229 nodes (34.6% of mappings); the
EUR-Lex consolidated text (70 mappings) → 135 nodes; the CO signed act
(47 mappings) → 84 nodes; the SB 53 chaptered text (46 mappings) → ~96
nodes; A.8.2 → 34 nodes; CA-SB53-22757-12 → 62 nodes; CO-U-01 closing →
25 nodes (22 mappings: CO-1701 ×4, CO-1704 ×8, CO-1705 ×10).

**What blocks implementation.** (1) No declared node-counting
convention: the audit's examples do not share one obvious counting rule
(22 mappings + 3 requirements = 25 for CO-U-01, but no consistent rule
reproduces 62 for CA-SB53-22757-12 and 34 for A.8.2 from the same
definition — the implemented `impact()` traversal gives 66 requirements
for CA-SB53-22757-12). (2) No canonical source registry: `Source_URL`
values must be normalised to source identities (several URLs point at the
same document) and that mapping exists only as prose in `sources.md`.

### Claim-Evidence Consistency Engine

**Formula.** For each prose claim in the triage/methodology/README
("all 70 EU mappings are Medium", "the 28 CPPA rows were filled
2 December 2026", …), evaluate the claim as a predicate over the CSVs
and report match / mismatch.

**What blocks implementation.** There is no machine-readable claim
registry: claims live as prose sentences with no structured statement of
the exact predicate each asserts (which column, which value, which rows).
Building the engine first requires extracting every verifiable claim
into a structured list — that extraction is manual judgment, not
computation. Mapping-correctness claims are additionally blocked by the
standard text never having been read.

### Dependency Graph (source concentration)

**Formula.** The graph requirement → control → requirement (implemented
as `impact()`) extended with source → requirement edges, so source
concentration can be measured: the audit's figures are that the top 3
sources underpin 66.5% of mappings and the top 5 underpin 87.7%, and
that 24 controls span all four frameworks.

**What blocks implementation.** The requirement/control half is
implemented. The source half needs the canonical source registry
described under Blast-Radius (each `Source_URL` mapped to one source
identity); without it, "top 3 sources" cannot be computed from the CSVs
alone.

### Divergence Index (RDI)

**Formula.** `RDI_presence(a, b) = 1 − RCI(a, b)`; `RDI_strength(a, b) =
(shared controls with differing strength) / (shared controls)`.

**What blocks implementation.** `RDI_presence` is computable today (it
is 1 − RCI). `RDI_strength` is blocked by the absence of a defined
aggregation of per-mapping strength to per-(control, framework) strength:
a control used by a framework has many mappings with mixed strengths
(Partial and None), and the audit defines no rule for whether the control
"has" a strength in that framework (any Partial? majority? the strength
on the shared requirement — which does not exist, since requirements
differ across frameworks?). Until that aggregation is defined,
`RDI_strength` has no determinate value.

### Legal Uncertainty Gradient (LUG)

**Formula.** Each Medium-confidence row is assigned one uncertainty
bucket: UNAVAILABLE_PRIMARY, LITIGATION, PENDING_RULES,
INCOMPLETE_GUIDANCE, AMBIGUOUS_LANGUAGE, CONFLICTING_AUTHORITIES. The
audit's counts over the 129 Medium rows: UNAVAILABLE_PRIMARY 74 (all 70
EU rows + 2 AB 1405 + 2 SB 813), LITIGATION 15 (CA-AB2013-3111 ×12 +
CO-1706 ×3), PENDING_RULES 22 (CO-1701 ×4 + CO-1704 ×8 + CO-1705 ×10),
INCOMPLETE_GUIDANCE 18 (CA-ADMT-7157 ×2 + CA-CCPA-CYBER-7124 ×2 +
SB 947 ×10 + CA-SB942-22757-3 ×4), AMBIGUOUS_LANGUAGE 0,
CONFLICTING_AUTHORITIES 0.

**What blocks implementation.** No per-row uncertainty-cause field
exists in the CSVs: the bucket assignment is a manual judgment per
mapping row, recorded only in the audit's prose. Implementing LUG
requires adding that field (or a mapping from each row to its bearing
open item) to the data — a data change, not a computation.

### Obligation Collision Detector

**Formula.** Two requirements from different frameworks collide when
they govern the same conduct and impose incompatible duties; the detector
would report each colliding pair with the conduct and the two duties.

**What blocks implementation.** (1) No conduct/subject taxonomy: the
data records requirement text, not a structured statement of what conduct
each requirement governs, so "same conduct" cannot be computed.
(2) No conflict rule: what counts as incompatible (direct contradiction?
different thresholds? different timing?) is undefined. Both are
judgment inputs, not data the package holds.

### Control Survivability (CSS)

**Formula.** `CSS(control) = (frameworks / 4) × (Partial reqs / total
reqs) × (1 − RVS_mean)`, where RVS_mean is the mean Requirement
Volatility of the requirements the control Partially covers. Audit
examples: 9.1 ≈ 0.70, A.8.2 ≈ 0.45, 7.5.2 = 0.00, A.6.2.4 ≈ 0.73.

**What blocks implementation.** The first two factors are computable
today (framework span and Partial ratio per control). The third factor
depends on RVS, which is itself blocked (see Requirement Volatility).
CSS is implementable the moment RVS is; until then it is a formula
waiting on its input.

---

## Discrepancies vs the audit

Recorded so a reader comparing this document with the independent audit
is not surprised. In every case the script's number is the one quoted in
this document.

1. **EBI worked examples (3 of 5).** The audit's examples:
CA-SB53-22757-12 = 33 (26 + 7); CO-SB26189-1702 = 16 (13 + 3);
EU-AIA-ART27 = 8 (6 + 2). The script, implementing the stated formula
`EBI = n_partial + ceil(Evidence_Examples chars across Partial mappings
/ 500)`, gives 32 (26 Partial, 2,851 chars → ceil 6), 17 (13, 1,631 →
ceil 4), and 7 (5 Partial, 526 chars → ceil 2). No defensible variant
reproduces the audit's figures: for CA-SB53-22757-12 the all-rows
character count gives ceil 8 and the no-space count gives ceil 6
(neither is 7); for EU-AIA-ART27 the audit's 6 is the total row count
(5 Partial + 1 None), not the Partial count the formula specifies; for
CO-SB26189-1702 the no-space count would give 3, but that variant
contradicts the CA example. The audit's EBI examples appear to have been
hand-computed inconsistently. CA-ADMT-7150 = 16 and NIST-GOVERN-1-1 = 4
reproduce exactly.
2. **Exposure Momentum, 12-month bucket.** The audit's +18 (REM 0.26)
was computed from the 1 December 2026 snapshot as its reference date,
which puts the 2 Dec 2027 EU Annex III batch (14 requirements) outside
the 12-month window. The script anchors Exposure Momentum to the
package's latest verification date, 4 December 2026, per the brief,
which puts that batch inside (+32, REM 0.47). The 13-month figure
(+33, REM 0.49) is the same under either reference. Run with
`--reference-date 2026-12-01` to reproduce the audit's numbers exactly.
3. **Greedy set-cover length.** The audit's worked example (first five
covering 47, eight covering 62) is reproduced in order and in final
totals. The step-1/2 cumulatives moved in Pass 6 (13 → 14, 25 → 26)
because EU-AIA-ART17 gained a Partial on 9.1 (M-3); the first-eight
cumulative numbers are otherwise identical under either tie-break.
The full greedy run takes 22 controls to cover all 88 Partial-covered
requirements under the script's first-appearance tie-break; an
alternative tie-break (weighted marginal, then control ID) reaches full
coverage in 20 controls. Only the tail differs.
4. **Blast-radius node counts.** The audit's 62 nodes for
CA-SB53-22757-12 and 34 for A.8.2 could not be reproduced from any
counting rule consistent with the audit's other examples (see
Blast-Radius, designed). The implemented `impact()` traversal is
documented instead, with its own counts (66 requirements for
CA-SB53-22757-12, all strengths; 61 Partial-only).
5. **RCI construction.** The audit's pair values reproduce exactly under
the all-mappings construction documented in §2. A Partial-only
construction gives lower values (mean 0.53); it is not used.
