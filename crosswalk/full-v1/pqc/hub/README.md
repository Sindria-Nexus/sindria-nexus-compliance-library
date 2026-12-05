# PQC Hub — file manifest

The hub is the website-ready PQC content of this package: a guide,
a verified timeline, and a self-check. It is complete and usable by
a later site build even though the crosswalk mappings in this
package remain unreviewed — the hub never presents an unreviewed
mapping as a requirement, and every dated claim traces to the
verified timeline or the source catalogue.

## Dated 5 December 2026 — hub content verified 4 December 2026

The dates below were verified 4 December 2026; this note is dated
5 December 2026 and does not imply re-verification.

## Upcoming dates

Near-term first, then the major horizons. Each entry says what it
binds — none of these is a general private-sector obligation.

- **~19 Dec 2026 — FAR Council proposed rule due** (EO 14412 §6(c),
  180-day clock from 22 Jun 2026). A *proposed* rule requiring covered
  federal contractors to meet NIST PQC standards (FIPS) by 31 Dec 2030.
  Due, not issued, not in force. Binds: federal contractors, once final.
- **1 Jan 2027 — CNSA 2.0 required in all new NSS acquisitions**
  (CNSSP 15, per FAQ v2.2 Oct 2026). Binds: National Security Systems
  only.
- **15 Mar 2027 — Chrome stops trusting ECDSA P-256 CA keys.** The
  rule covers CA keys in the certificate chain, not a site's own leaf
  key. Binds: browsers (Chrome).
- **~19 Mar 2027 — CISA/NIST CBOM minimum elements due, and second FAR proposed rule due** (EO 14412
  §5(d) and §6(d), 270-day clocks). The minimum elements for a cryptographic bill
  of materials; not yet published, so no CBOM compliance claim is
  possible today. The second FAR rule would amend FAR requirements and contract
  clauses so contractor vulnerability disclosure programs cover cryptographic
  vulnerabilities, including testing for lack of encryption and the use of
  non-FIPS approved algorithms. Binds: federal agencies (and contractors preparing
  for federal procurement).
- **27 Mar 2027 — X-Wing Internet-Draft expires**
  (`draft-connolly-cfrg-xwing-kem-11`). A draft expiry, not an
  obligation — the draft lapses unless revised or advanced.
- **31 Dec 2030 — three horizons converge:** NSS equipment/services
  unable to support CNSA 2.0 are phased out; federal HVAs/high-impact
  systems move to PQC key establishment (EO 14412), and covered federal
  contractors must comply with NIST PQC FIPS under the FAR rule; NIST
  IR 8547 deprecates classical public-key algorithms at all strengths.
  Binds: NSS / federal / standards schedule respectively.
- **31 Dec 2031 — CNSA 2.0 mandated for NSS use; EO 14412 digital
  signatures for federal HVAs/high-impact systems.** Binds: NSS /
  federal.
- **After 2035 — NIST IR 8547 disallows classical public-key
  algorithms** under NIST standards and guidelines. A standards
  schedule, not a legal deadline.

## Files

| File | What it is | Status |
|---|---|---|
| [`pqc-hub-guide.md`](pqc-hub-guide.md) | The hub guide: what PQC is and is not (PQC ≠ QKD, KEM ≠ encryption), the standards at a glance, a condensed verified timeline, migration guidance in plain language, who must act by when (NSS vs federal vs private sector), 12 FAQs with sourced answers, and disclaimers. | New in Pass 7.1 assembly |
| [`pqc-timeline.md`](pqc-timeline.md) | The full verified timeline: 109 dated rows from NSM-10 (May 2022) to the 2035 horizons, with a "How to read the deadlines" section correcting common misstatements. | Workstream R |
| [`self-check-questionnaire.json`](self-check-questionnaire.json) | 24-question self-check (104 options) with scoring weights and help text. | Workstream M |
| [`self-check-scoring.py`](self-check-scoring.py) | Scores questionnaire answers; deterministic, stdlib-only. | Workstream M |
| [`self-check-examples.md`](self-check-examples.md) | Worked self-check examples. | Workstream M |

## Fact check on the questionnaire (Pass 7.1 assembly, 2026-12-04)

The questionnaire cites exactly one dated fact: FIPS 203/204/205
finalised 13 August 2024 (`self-check-questionnaire.json`, help
text). That date matches the verified timeline
(`pqc-timeline.md`, 13 Aug 2024 row) and the source catalogue
(`../standards/source_catalogue.csv`, NIST-FIPS-203/204/205 rows,
primary-live). No other dates or deadlines appear in the
questionnaire, the examples, or the scoring script (grep-verified
2026-12-04). No mismatch was found; nothing was changed.

Note for the site build: the timeline file does **not** contain
rows for RFC 9954 (Informational, Jul 2026), RFC 9794
(Informational, Jun 2025), or the CISA PQC product-categories list
(23 Jan 2026). The hub guide cites those from the hybrid analysis
([`../hybrid/HYBRID_CRYPTOGRAPHY.md`](../hybrid/HYBRID_CRYPTOGRAPHY.md)),
the source catalogue, and the monitoring watchlist
([`../monitoring/watchlist.csv`](../monitoring/watchlist.csv))
instead. If the site renders the timeline as the single source of
dates, add those three rows from the cited sources — do not invent
others.

## How a site build consumes these files

1. **Guide** — render `pqc-hub-guide.md` as the hub's main page.
   It is self-contained prose with relative links into the package;
   a site build should rewrite the `../` links to the site's own
   pages or drop them (the guide reads standalone without them).
   Keep the status banner at the top: statuses as of 4 December
   2026, not legal advice, not certification.
2. **Timeline** — render `pqc-timeline.md` as the hub's timeline
   page, or consume its dated rows into a timeline component. Keep
   the "How to read the deadlines" section with it — it is the
   part that stops readers misquoting dates.
3. **Self-check** — serve `self-check-questionnaire.json` to the
   front end (or render it server-side) and score with
   `self-check-scoring.py` (or a port of it — it is deterministic
   and stdlib-only, so a port is mechanical). Show
   `self-check-examples.md` alongside as worked examples. The
   self-check's maturity levels and risk scores are self-assessment
   aids: never present them as compliance or certification.
4. **Freshness** — the watchlist
   ([`../monitoring/watchlist.csv`](../monitoring/watchlist.csv))
   is the package's mechanism for tracking new PQC developments
   (FIPS 206 finalisation, the FAR rule, ISO/IEC SC 27 WG 2 work).
   Re-check the hub's dates against it before each site publish;
   the guide's "Statuses as of 4 December 2026" line must be
   updated whenever the hub is re-verified.

## What the hub does not contain

- No crosswalk mapping is reproduced as a requirement: all 100
  crosswalk rows are unreviewed (expert review required) and the
  hub does not depend on them.
- No legal interpretation: the "who must act" section states what
  the published instruments say and their scope; it does not advise
  any organisation on its obligations.
- No QKD content beyond the distinction in the guide (PQC ≠ QKD).
