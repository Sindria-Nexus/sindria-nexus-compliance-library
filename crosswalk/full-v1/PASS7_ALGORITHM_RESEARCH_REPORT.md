# Pass 7 Algorithm Research Report

> **NOT YET ATTORNEY-REVIEWED.** This is a public crosswalk, not legal advice.

Algorithms A–F (Phase 2), plus the Phase 4 intelligence-expansion research (OECD, Council of Europe, UNESCO proposals). For each algorithm: mathematical / computational foundation, what existing approaches fail to do, the novel contribution with a literature comparison and an honest classification (original / adaptation / baseline — per the Pass 6 standard, do not claim originality merely from a new name), real-data results, and limitations. None of the six is claimed novel. The harness benchmark figures and full metric tables are in [PASS7_BENCHMARK_REPORT.md](PASS7_BENCHMARK_REPORT.md); the user-facing catalog is [ALGORITHM_CATALOG.md](ALGORITHM_CATALOG.md).

**Reading note.** "Foundation" states the rule the code implements. "Literature" states what the same idea looks like elsewhere, so the classification is defensible. "What existing approaches fail to do" states the gap this algorithm fills *inside this package* — it is a statement about the package's prior state, not a claim that no one else has ever done the thing.

## A. Contradiction Intelligence Engine (`algorithms/contradiction.py`)

**Foundation.** Deterministic lexical rules over the five fields that carry a mapping's argument: Match_Strength, Gap, Rationale, Evidence_Examples, and Source references. Each rule is a pattern family with a severity and a kind: (a) a None verdict whose Gap/Rationale text describes partial help (`none_strength_partial_help`); (b) a Partial verdict whose Gap/Rationale concedes no help (`partial_strength_total_denial`); (c) Evidence_Examples that contradict the verdict ("None — no evidence" on a Partial row, or substantive evidence on a None row — `none_strength_substantive_evidence`); (d) Rationale that contradicts Gap on the same row (`gap_rationale_disagreement`); (e) overstated equivalence claims in prose (`overstated_equivalence`). Every finding carries the row id, the fields involved, and the reason — an explainable report, not a score. The Phase 1 detector (the F-3 fix) is the core; Pass 7 adds `check_row_extended` (per-row extended checks), `detect_cross_row_contradictions` (two rows whose verdicts disagree about the same control), and `contradiction_report` (a rendered report with source references). The public API is unchanged by the extension.

**What existing approaches fail to do.** Before Phase 1, no algorithm in this package read Gap/Rationale against Match_Strength at all — the benchmark F-3 failure was exactly that coverage gap. Keyword-based checks (the three harness PASSes on dataset (h)) could not see a Gap/strength contradiction either.

**Literature comparison.** Contradiction detection between a structured verdict and its supporting prose is an instance of *natural-language inference* (NLI): premise (Gap/Rationale) vs hypothesis (the verdict). Classical NLI (Bowman et al., SNLI, 2015) uses learned models over general text; rule-based contradiction checks are the standard approach in requirements-engineering consistency checking (e.g. conflict detection in regulatory requirements, and the "inconsistent requirements" literature in software engineering). This implementation is a hand-written pattern set over a closed vocabulary — far narrower than NLI, and deliberately so: it is deterministic, explainable, and runs offline with no model. Cross-row contradiction detection is the same idea applied to pairs of rows, which is the standard treatment of *inter-requirement consistency*.

**Classification: lexical extension.** An extension of the Phase 1 detector (itself a rule-based consistency check), with a cross-row layer and a reporting layer added. Not original; not a baseline — the Phase 1 detector is the baseline it extends.

**Real-data results.** 6 findings on the 387 real rows, all `none_strength_substantive_evidence`, all LOW. Findings are review items, not errors. The two preserved questionable mappings are not flagged. Benchmark: P/R/F1 1/1/1 on the hand-built dataset, vs the Phase 1 baseline F1 1/2.

**Limitations.** Lexical, not semantic: contradiction expressed without the pattern vocabulary is invisible. The first version fired 48 false positives on scoping language ("does not apply to…", "limited to…") before the rules were tightened; the episode is recorded in PASS7_BENCHMARK_REPORT.md. A finding says "these words disagree" — it does not say which field is right.

## B. Change Propagation Engine (`algorithms/change_propagation.py`)

**Foundation.** Two breadth-first searches over the knowledge graph: a forward BFS from the changed node (what the change reaches) and a reverse BFS (what reaches the changed node). Every reached node is classified into five classes: **direct** (the changed node itself and its immediate neighbours in the change's own framework), **indirect** (reachable through one or more mapping edges), **potential** (reachable only through an unmapped or None edge — the change *could* matter here, with no demonstrated mapping), **no-demonstrated-impact** (reachable only through paths that the data shows do not carry the change), and **unknown** (a path exists but the evidence on file does not decide it). Every output is marked "PREDICTION, NOT A LEGAL CONCLUSION". The engine never asserts that a change *does* affect a requirement — it asserts reachability in the graph as built.

**What existing approaches fail to do.** The Pass 6 `graph/engine.py:impact` answers "what does this node affect" as a single reachability set. It does not distinguish direct from indirect from merely-potential reachability, and it does not say "unknown" — it silently returns whatever the graph contains. The propagation engine is the classified version of that question, with the uncertainty made explicit.

**Literature comparison.** Graph reachability and change-impact analysis are established: BFS reachability is the standard technique; change-impact analysis in software engineering (e.g. dependency-based impact sets) classifies affected elements by distance and dependency type. The five-class scheme is an adaptation of that practice to a regulatory crosswalk, where "potential" and "unknown" carry the epistemic load that a code dependency graph does not need (because a code dependency is either real or not, while a regulatory mapping is a judgement with a confidence level).

**Classification: adaptation.** Established reachability + established change-impact classification, adapted to a crosswalk graph with confidence-aware classes. Not original.

**Real-data results.** For a change to the CA-SB53-22757-12 provision: 88 direct / 854 indirect / 635 potential / 0 no-demonstrated / 6 unknown, 1,583 candidates. Benchmark: 11/11 exact on the hand-built graph.

**Limitations.** The classes are only as good as the graph: a missing mapping edge hides a real propagation path (false "no-demonstrated-impact"), and a None edge makes a path "potential" even when the change is plainly irrelevant. The engine does not read the changed text — it reads the graph. Predictions are not legal conclusions.

## C. Cross-Jurisdictional Divergence Engine (`algorithms/divergence_engine.py`)

**Foundation.** An ordered-rule classifier over requirement pairs. Inputs, in rule order: control-set Jaccard (which ISO/NIST controls the two requirements share), TF-IDF cosine over the requirement texts (one input only, never the verdict), deontic modality (the operative verbs — "must", "shall", "should", "may" — extracted and compared), actor Jaccard (who the requirement binds), and date deltas (effective-date differences). The rules are ordered: a pair is classified by the first rule whose conditions it meets, and no rule ever returns an equivalence verdict — the engine reports divergence classes (aligned / partial / divergent / incomparable) with the rule that fired and the evidence for it. TF-IDF cosine is a similarity input, not a conclusion.

**What existing approaches fail to do.** Pure semantic similarity (embedding cosine, or TF-IDF cosine alone) answers "do these two texts look alike" and says nothing about whether they *require the same thing*. Two requirements can share vocabulary and impose different duties (different actors, different modalities, different dates), or use different vocabulary for the same duty. The naive baseline's F1 of 2/5 on the benchmark dataset is the measurement of that failure.

**Literature comparison.** Cross-jurisdictional comparison of legal texts is a long-standing problem (comparative law; legal-text similarity in NLP). The standard modern approach is embedding similarity; the standard critique is that similarity conflates textual resemblance with substantive alignment. The ordered-rule approach here is a *rule-based classifier over structured features* — the same family as decision-list classifiers (Rivest, 1987) and as the feature-based legal-alignment work that adds modality and actor structure on top of text similarity. It is deliberately not a learned model: the training data does not exist (the real data has no ground truth for divergence), so a learned model would be untestable here.

**Classification: adaptation.** Decision-list classification over established features (Jaccard, TF-IDF cosine, modality, actor sets, dates), adapted to the crosswalk's requirement-pair problem. Not original.

**Real-data results.** 101 requirements / 3,436 pairs; ZERO strict-rule classes fire on the real data; the maximum real cross-framework cosine is 0.2683; no Theme is shared across frameworks. That is a calibration finding — the strict rules require evidence the data does not carry — not a verdict that the frameworks are identical or divergent. Benchmark: 7/7 exact; binary aligned F1 1/1 vs the naive cosine baseline's 2/5.

**Limitations.** The engine is calibrated to be conservative: on the real data it mostly says "cannot distinguish" rather than "divergent". That is honest but not very useful yet — the strict rules need richer structured input (aligned control sets, identified actors) than the current CSVs carry. TF-IDF cosine over short requirement texts is a weak signal and is used as one input among five for exactly that reason.

## D. Evidence Integrity and Confidence Engine (`algorithms/evidence_integrity.py`)

**Foundation.** Eight component scores per requirement, each in [0, 1], published with its construction: **authority** (the standing of the source — official text vs secondary), **completeness** (how much of the requirement's evidence fields are populated), **traceability** (whether each claim points at a citable source), **recency** (whether the verification date is current against the next-check schedule), **directness** (whether the source was read directly or cited through another source), **coverage** (the share of the requirement's mappings that carry evidence), **contradictions** (the Algorithm A finding count for the requirement's rows), and **verification** (whether a verification_status field exists and what it says). The composite is a labelled weighted mean of the components, published with its weights; it is an *evidence-quality* composite and is never presented as a compliance percentage. Evidence quality ≠ legal compliance, and the module says so in its docstring and in every output.

**What existing approaches fail to do.** The Pass 6 claim-evidence heuristic returns a single label ("consistent" / "inconsistent" / "unsupported") per row, and its "inconsistent" label fires on 300/387 rows — a method flaw (the heuristic treats any Gap text as inconsistency). It gives no decomposition: a user cannot see *which* aspect of the evidence is weak. The integrity engine decomposes the judgement into eight named components with their own scores, so a weak composite is diagnosable.

**Literature comparison.** Evidence-quality scoring is the standard practice in systematic reviews (GRADE: risk of bias, inconsistency, indirectness, imprecision, publication bias) and in information-quality assessment (accuracy, completeness, timeliness, traceability). This engine is a domain-specific instance of that family: the eight components map onto GRADE-style dimensions (authority ≈ risk of bias; directness ≈ indirectness; recency ≈ timeliness; completeness/traceability/coverage ≈ the evidence base). The weighting is the builder's judgement, published and therefore contestable — which is the point.

**Classification: original implementation.** The component set and the weighting are built for this crosswalk's data model; the underlying idea (decomposed evidence-quality scoring) is established. "Original implementation" per the Pass 6 standard, not a novel algorithm.

**Real-data results.** Package composite 0.676; 93/101 requirements flagged. The flag rate is driven by verification_status = 0 and completeness = 0 — most rows carry no verification_status field. That is a statement about the data's evidence fields, not about the law. Benchmark: flag P/R/F1 1.000 on the hand-built dataset.

**Limitations.** The weights are the builder's judgement, not calibrated against any external standard (no ground truth exists). The composite is sensitive to missing fields: a requirement with no verification_status field scores 0 on that component regardless of how good its evidence actually is. The engine must not be quoted as a compliance score.

## E. Blind Spot Discovery (`algorithms/blind_spot.py`)

**Foundation.** Seven categories of gap, each defined as a checkable property of the data as built: (1) unmapped requirements (no Partial mapping), (2) evidence-less mappings (a Partial with no evidence artifact), (3) orphan controls (an ISO/NIST control invoked by no requirement), (4) inadequate coverage (a requirement whose mappings cover fewer controls than its peers in the same framework), (5) inconsistent jurisdictional treatment (the same control treated differently across frameworks), (6) unresolved dependencies (a DEPENDS_ON edge whose target is unmapped or missing), (7) missing responsibilities (a requirement with no responsible_party node). Every finding is labelled **CONFIRMED** (the gap is a property of the data on file) or **HYPOTHESIS** (the gap is inferred and needs a source check). The two labels are never mixed.

**What existing approaches fail to do.** The Pass 6 `find_orphans` answers one of the seven categories (orphan nodes) and nothing else. There was no systematic gap inventory: a user could not ask "what is unmapped, unevidenced, or unowned across the whole crosswalk" and get a single answer. The blind-spot engine is that inventory.

**Literature comparison.** Coverage analysis and gap analysis are standard in requirements engineering and in compliance mapping (a coverage matrix's empty cells are the gaps). The CONFIRMED/HYPOTHESIS distinction is the standard epistemic split between *observed* and *inferred* gaps (cf. the distinction between a missing data point and a hypothesised missing requirement). The seven categories are a checklist, not a theory.

**Classification: original implementation.** A checklist engine built for this crosswalk's schema; the gap-analysis idea is established. "Original implementation" per the Pass 6 standard.

**Real-data results.** 447 CONFIRMED + 10 HYPOTHESIS findings. Includes 2 uninvoked controls (7.5.2, 9.3.3) and 122 unresolved dependencies. Benchmark: P/R/F1 1.000 on the hand-built dataset.

**Limitations.** The findings are gaps in the data as built, not gaps in the law — an "evidence-less mapping" may have evidence that was never entered as an artifact, and an "orphan control" may be uninvoked because no requirement in scope touches it. The HYPOTHESIS label exists for exactly this reason; the 10 hypotheses need source checks before they are acted on.

## F. Adversarial Crosswalk Validation (`algorithms/adversarial.py`)

**Foundation.** Nine adversarial case types, each a hand-built input designed to break a naive crosswalk: (1) keyword similarity without substantive overlap, (2) jurisdictional misattribution (a requirement cited to the wrong framework), (3) ambiguous terminology (the same term meaning different things), (4) a None verdict with partial-help prose, (5) a Partial verdict with total-denial prose, (6) evidence that contradicts the verdict, (7) a mapping whose source does not support it, (8) a duplicate requirement under a different id, (9) a date-gated claim presented as settled. Each case is run against the real detectors (Algorithms A–E and the graph checks); the verdict is "caught" or "missed" with the detector that caught it named. The test cases are independent — the system never validates its own conclusions; the fixtures and the expected verdicts were written before the detectors were run against them.

**What existing approaches fail to do.** The Pass 6 benchmark suite tests algorithms on synthetic graphs with known answers, which is necessary but not sufficient: it does not test whether the *platform as a whole* catches the ways a crosswalk can be wrong in practice. Adversarial validation is the red-team layer — it asks "what would a hostile or careless input do to this system" rather than "does this algorithm implement its rule".

**Literature comparison.** Adversarial testing / red-teaming is the standard practice in security (penetration testing) and in ML evaluation (adversarial examples, Goodfellow et al., 2014; red-teaming of language models). Applied to a compliance crosswalk, it is a *test-suite design* practice: the cases are the analogue of a security test suite's attack cases. The nine types are drawn from the failure modes this project has actually met (the FuseAI unverified-claim episode, the Tivara down-site episode, the stale-snapshot episode) plus the classic ones (keyword similarity, misattribution).

**Classification: adaptation.** Adversarial / red-team testing, adapted from security and ML evaluation to a regulatory crosswalk. Not original.

**Real-data results.** 18/18 fixtures match their expected verdicts; P/R/F1 1.000. Three known misses by design: keyword similarity, jurisdictional attribution, and ambiguous terminology are not caught by the detectors — they are recorded as misses, not tuned away.

**Limitations.** 18 fixtures is a small set; it covers the nine types once or twice each. A "caught" verdict means the detector fired on the fixture, not that it would fire on every real instance of the type. The three known misses are the honest boundary of the current detectors.

## Phase 4 — Intelligence expansion: the three proposals

All three frameworks were researched from authoritative public text. None is wired into the package: the proposal rows live in `research/` only, and the counts stay 101/387. The wiring decision — including the substantive question of whether non-binding / soft-law / not-yet-in-force instruments belong in the same strength vocabulary as binding requirements — belongs to Johnathan (ROADMAP F-19).

### OECD AI Principles

- **Source.** OECD Recommendation of the Council on Artificial Intelligence, C/MIN(2024)16/FINAL, adopted 3 May 2024 (the 2019 principles as updated in 2024). Authoritative OECD source text was read.
- **What was mapped.** Section 1 (values-based principles) only: 10 requirements, 38 rows, 37 Partial / 1 None, all Medium.
- **What is NOT covered, and why.** Section 2 (national policies and international cooperation) is addressed to governments, not to the organisations the crosswalk serves; mapping it would conflate a policy recommendation to states with an obligation on a deployer. The 2024 update's changes to the principles are reflected in the source text used.
- **Character.** A Recommendation of the OECD Council — non-binding (soft law). A Partial here means "the principle is relevant to this control", not "this control satisfies a legal duty".

### Council of Europe Framework Convention on AI

- **Source.** Council of Europe Framework Convention on Artificial Intelligence and Human Rights, Democracy and the Rule of Law (CETS 225), opened for signature 5 September 2024. **Not yet in force** — 2 of the 5 ratifications required for entry into force at the time of writing. The mapping rests on the treaty text; where the full text was not directly accessible, the status is disclosed as secondary-source and the rows are marked accordingly in the RESEARCH.md.
- **What was mapped.** 15 requirements, 49 rows, all Partial.
- **What is NOT covered, and why.** The Convention's obligations bind Parties (states), and its scope provisions are still to be given effect through national implementation; a control-level mapping of state obligations onto organisational controls is necessarily approximate, and the rows say so.
- **Character.** A binding treaty once in force — but not in force. Presenting its rows at the same strength as in-force law would mislead; that is the central reason the proposals are not wired in.

### UNESCO Recommendation on the Ethics of AI

- **Source.** UNESCO Recommendation on the Ethics of AI, adopted 23 November 2021. Authoritative UNESCO text was read.
- **What was mapped.** Values, Principles, and Policy Areas 1–3 only: 13 requirements, 52 rows, all Partial.
- **What is NOT covered, and why.** Policy Areas 4–11 were not mapped in this pass: they are addressed to Member States and to specific sectors, and mapping them without a sectoral scope decision would over-claim. The RESEARCH.md records the cut explicitly.
- **Character.** A UNESCO Recommendation — non-binding (soft law), addressed primarily to Member States. Same strength-vocabulary caveat as the OECD principles.

### What was NOT attempted

- **ISO/IEC 42001 standard text.** Still not reviewed (paywalled). The ISO column continues to rest on the official Annex A control names and Annex B / Clause 9 titles, which are public. Nothing in the proposals changes that limitation.
- **No other framework** was researched in this pass. A framework that cannot be mapped from public authoritative text is recorded as proposed, not implemented — and in this pass, all three researched frameworks are recorded as proposed.
