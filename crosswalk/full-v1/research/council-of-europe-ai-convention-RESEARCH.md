# Council of Europe Framework Convention on AI — mapping proposal research note (Pass 7)

> **NOT YET ATTORNEY-REVIEWED. PROPOSAL ONLY — not wired into the
> verified datasets.** See "Decision: proposal, not wired in" below.

## Authoritative source

**Council of Europe Framework Convention on Artificial Intelligence
and Human Rights, Democracy and the Rule of Law**, Council of Europe
Treaty Series **No. 225**, adopted by the Committee of Ministers on
17 May 2024, opened for signature in Vilnius on **5 September 2024**.

Source URL (read directly, 4 December 2026):
`https://rm.coe.int/1680afae3c`

The Convention is a **legally binding treaty — for its Parties
(states), not for companies**. It binds a Party to adopt or maintain
legislative, administrative or other measures giving effect to its
provisions; private actors are reached through national
implementation (Article 3(1)(b) expressly leaves each Party to
specify, by declaration, how it implements the private-actor limb).
**It is not yet in force**: entry into force (Article 30) requires
five ratifications including at least three Council of Europe member
states. As of the verification date, secondary reporting (not the
Treaty Office chart itself, which was not opened in this pass)
records two ratifications — the European Union (15 May 2026) and
Bosnia and Herzegovina (28 October 2026) — against the five required.
That status is therefore reported as secondary-source, not verified
against the depositary.

Verification date: **2026-12-04**. Source type on every proposal row:
"Official text read" (the treaty text itself was read directly; the
entry-into-force status was not).

## What is covered

`council-of-europe-ai-convention-mapping-proposal.csv`: **49 rows, 15
requirements, 49 Partial / 0 None**, all Medium confidence.

Operative articles only (Chapters II–VI), each mapped **as the
article would land on an organisation** (provider, deployer, or
public authority) through national implementation — the proposal does
not pretend the treaty binds companies directly:

| Req_ID | Article | Rows |
|---|---|---|
| COE-ART4 | Protection of human rights | 3 |
| COE-ART5 | Integrity of democratic processes and rule of law | 3 |
| COE-ART7 | Human dignity and individual autonomy | 2 |
| COE-ART8 | Transparency and oversight (incl. AI-generated content) | 4 |
| COE-ART9 | Accountability and responsibility | 4 |
| COE-ART10 | Equality and non-discrimination | 3 |
| COE-ART11 | Privacy and personal data protection | 4 |
| COE-ART12 | Reliability | 3 |
| COE-ART13 | Safe innovation (controlled environments) | 2 |
| COE-ART14 | Remedies | 5 |
| COE-ART15 | Procedural safeguards (incl. interaction notice) | 3 |
| COE-ART16 | Risk and impact management framework | 8 |
| COE-ART19 | Public consultation | 1 |
| COE-ART20 | Digital literacy and skills | 1 |
| COE-ART26 | Effective oversight mechanisms | 3 |

Every row carries the requirement text (abridged from the treaty,
faithful to its wording), the source article, the ISO item, strength,
Gap, Evidence_Examples, rationale, source URL and verification date.
ISO item meanings are used ONLY as established in this package's
existing mappings; the ISO/IEC 42001 standard text was never read
(see Limitations).

Two gaps are called out explicitly on their rows rather than hidden:
Article 16(4)'s moratorium-or-ban assessment has **no counterpart**
in the 69 mapped items (recorded on the COE-ART16 x 6.1.3 row), and
Article 26's independent, impartial oversight mechanism with powers
and resources is only analogised by internal audit (9.2), with the
independence gap stated. The Phase 1 contradiction detector was run
over all 139 proposal rows across the three frameworks: **0
findings**.

## What is NOT covered and why

* **Chapter I (Articles 1–3) is not mapped.** Object and purpose,
  the definition of an AI system, and scope are framework provisions,
  not duties that an organisation can satisfy in part.
* **Chapter VII (Articles 23–26 except Article 26) is not mapped as
  requirements.** The Conference of the Parties, reporting
  obligation, and international co-operation are Party-level
  machinery. Article 26 (oversight mechanisms) IS mapped because it
  is the provision an organisation would feel as an oversight duty.
* **Chapter VIII (final clauses, Articles 27–36) is not mapped.**
  Effects, amendments, dispute settlement, signature and entry into
  force, reservations and denunciation are treaty mechanics.
* **Articles 17, 18, 21, 22 are not mapped.** Non-discrimination in
  implementation, rights of persons with disabilities and children,
  the safeguard for existing human rights, and wider protection are
  interpretive/safeguard clauses, not operational duties with an
  organisational counterpart.
* **No Full strengths.** The Convention states Party-level
  obligations; no single ISO item fully satisfies any article as it
  would land on an organisation. Every Partial carries its Gap.
* **No None rows.** Every evaluated article had at least a partial
  organisational counterpart. That is a property of the articles
  selected (operative, duty-bearing), not a claim that the treaty is
  fully covered — see the exclusions above.

## Limitations

* **Confidence is Medium on every row.** Two reasons: (1) the ISO/IEC
  42001 standard text was never read — ISO-side meanings rest on this
  package's prior use of each item in the verified mappings, not on a
  fresh read; (2) the treaty binds states, so "Partial" here means
  "the ISO item helps an organisation meet the corresponding
  national-law duty once a Party implements the article", a
  translation that itself needs a lawyer's confirmation for any given
  Party's implementation.
* **Not yet in force.** The Convention creates no operative duty
  anywhere until it enters into force and a Party implements it. The
  proposal maps the text as adopted, not law in effect.
* **Entry-into-force status is secondary-source.** The Treaty Office
  chart was not opened in this pass. The two-ratifications figure
  rests on secondary reporting dated November 2026; re-check the
  depositary before citing the status.
* **Private-actor scope is Party-dependent.** Article 3(1)(b) lets
  each Party choose between applying Chapters II–VI to private actors
  directly or taking other appropriate measures. The same article
  will therefore land differently in different Parties; the proposal
  maps the direct-application reading.
* **No claim of legal equivalence from semantic similarity.** Rows
  rest on the overlap between the article's text (read directly) and
  the package-established meaning of the ISO item. A human reviewer
  who has read ISO/IEC 42001 must confirm each row before it is used
  for anything beyond a proposal.
* **Builder:** `research/build_proposals.py` (deterministic;
  re-running it regenerates the CSV byte-identically from the row
  data in the script).

## Decision: proposal, not wired in

This framework is **kept as a proposal under `research/`** and is NOT
wired into the verified datasets (no new framework directory, no
requirements/mappings CSVs, no count or README changes). Reasons:

1. **The wiring bar is not met by construction.** Wiring in requires
   updating files outside this pass's scope: the root README framework
   table, CHANGELOG.md, CHANGE_MANIFEST.md, and
   `scripts/verify_pass4.py` (EXPECTED counts and EXPECTED_FILES).
   The decision rule requires all dependent counts/docs to be updated
   consistently and the full suite to stay green; those updates belong
   to the parent, so this pass cannot complete them.
2. **Not yet in force, and binds states.** Wiring a not-yet-in-force
   treaty into a verified dataset of operative requirements would
   misstate its status. The verified datasets map requirements that
   bite (or, for NIST, a published framework); CETS 225 bites nowhere
   yet.
3. **ISO text never read.** Every row is Medium and ISO-side meanings
   are second-hand (package use). A wired-in framework should rest on
   a read of the standard, or at minimum on his explicit acceptance
   of that limitation.
