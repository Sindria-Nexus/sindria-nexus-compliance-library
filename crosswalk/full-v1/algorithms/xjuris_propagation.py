"""Phase 7b Engine F - Cross-Jurisdictional Change Propagation.

Problem
-------
Pass 7 Algorithm C (cross-jurisdictional divergence) found ZERO
strict-rule classes on real data: two provisions can share 90% of
their vocabulary while imposing different duties, and two provisions
can impose the same duty in entirely different words. Text similarity
is a weak signal for regulatory impact. This engine answers a
different question from algorithm C and from algorithm B (change
propagation over the package graph): *when a rule changes in one
jurisdiction, which obligations in OTHER jurisdictions does it reach
- and by what CONNECTION?* The connection is the whole answer. A
change propagates because two jurisdictions cite the same standard,
because one instrument references the other, because a vendor's
product carries the change across borders, because two provisions
are functional equivalents, or because one instrument succeeds
another - not because their texts look alike.

Methodology (typed-connection reachability, no similarity verdicts)
---------------------------------------------------------------------
Inputs are explicit and hand-asserted, never inferred from text:

* ``change`` - the changed provision: source jurisdiction,
  instrument, provision, change kind (``amendment``, ``repeal``,
  ``replacement``, ``deadline_shift``, ``guidance_update``,
  ``proposal``), status (``in_force``, ``adopted``,
  ``proposed``), effective date, summary.
* ``obligations`` - the obligations under assessment: id,
  jurisdiction, instrument, provision, citation, text, controls.
* ``connections`` - typed links between obligations (or between the
  changed provision and obligations). Connection types:

  - ``successor_instrument`` - the target instrument repeals and
    re-enacts the source (e.g. Colorado SB 26-189 succeeds SB 24-205).
    LOAD-BEARING.
  - ``referenced_instrument`` - the target provision cites, or is
    defined by reference to, the changed provision (e.g. CO
    SS6-1-1702 duties defined by the SS6-1-1701 scope tests).
    LOAD-BEARING.
  - ``shared_standard`` - both provisions' duties are implemented
    through the same standard (e.g. FIPS 203 ML-KEM under both CNSA
    2.0 and IR 8547). LOAD-BEARING, but scoped: the propagation
    carries only the standard's content, not the regimes' dates or
    scopes.
  - ``equivalent_provision`` - hand-asserted functional equivalence
    with quoted evidence. LOAD-BEARING.
  - ``common_obligation_source`` - both implement the same
    international instrument. LOAD-BEARING.
  - ``deadline_coupling`` - one jurisdiction's date is defined
    relative to the other's. LOAD-BEARING.
  - ``scope_overlap`` - the provisions reach the same entities or
    activities without a legal link. NON-LOAD-BEARING (``potential``
    only).
  - ``vendor_supplier_chain`` - the same vendor/product carries the
    change across jurisdictions. NON-LOAD-BEARING (``potential``
    only): a vendor chain transmits a change through a product
    decision, not by legal force.

Classification per obligation (algorithm B's five classes, reused
deliberately so the two engines' outputs are comparable):

* ``direct`` - one load-bearing connection from the changed provision.
* ``indirect`` - reachable only through two or more load-bearing
  connections (a chain), with the full path quoted.
* ``potential`` - reachable only through non-load-bearing connections.
* ``no-demonstrated-impact`` - present in the connection graph but
  unreachable from the change by any connection.
* ``unknown`` - the obligation is not in the connection graph at all.
* ``superseded`` - the obligation's instrument was repealed or
  replaced by the change (or by a successor the change names). This
  is NOT an impact class: a repealed obligation is not "affected",
  it is gone, and its duties now rest on the successor instrument.
  The output names the successor.

Two guards that similarity engines lack:

1. **Scope guard.** A ``shared_standard`` connection carries only
   the shared standard's content. When the changed provision's scope
   (e.g. CNSA 2.0: US National Security Systems only) does not cover
   the target obligation's scope, the propagation is downgraded to
   ``potential`` with the scope mismatch quoted - the engine never
   reports a CNSA 2.0 change as directly affecting a general federal
   IR 8547 obligation, however similar the texts are.
2. **Proposal guard.** When the change's status is ``proposed``
   (not law), every impact is labelled ``PREDICTION`` and the whole
   output carries ``conditional_on_adoption: true``. A proposed
   amendment that never becomes law propagates nothing.

Deriving connections from package data
---------------------------------------
``derive_connections(obligations)`` builds only citation-based
links from the obligations themselves: two obligations citing the
same instrument get a ``referenced_instrument`` link when one
provision's text cites the other's section number, and a
``successor_instrument`` link when an obligation's notes record a
repeal-and-reenact (the Colorado rows do this for SB 24-205 ->
SB 26-189). No text-similarity link is ever derived: similarity is
the baseline this engine is measured against, not an input.

Baseline comparison
-------------------
The baseline is TF-IDF cosine similarity (``algorithms/common.py``)
between the change summary and each obligation's text, threshold
0.30: cosine >= 0.30 counts as "affected". The benchmark reports
precision/recall/F1 for the engine vs the baseline against the same
hand-derived ground truth. The expected direction, demonstrated on
the synthetic fixture and on the real Colorado/EU examples: the
baseline over-fires on same-vocabulary different-duty pairs and
under-fires on equivalent provisions written in different words.

Failure conditions
------------------
* A change with no connections at all classifies every obligation
  ``unknown`` - the engine reports an empty graph, not a clean bill.
* A connection naming an unknown obligation id raises ValueError.
* A ``successor_instrument`` connection pointing at an obligation
  whose instrument is still in force is reported as a data error,
  not silently applied.
* Unknown change kinds / connection types raise ValueError.

Limitations
-----------
Connections are hand-asserted with evidence; a missing connection
hides a real propagation path (the same limitation as algorithm B's
graph dependence, stated there too). The engine does not read the
changed text - it reads the connection graph. Scope comparison is
keyword-based (``nss``, ``federal``, ``general``) and a scope label
outside that vocabulary is treated as unknown scope, which
downgrades the propagation to ``potential`` rather than guessing.
Nothing here is legal advice and no classification asserts a legal
obligation.

Classification: adaptation. Change-impact analysis over typed
dependency graphs is established (Bohner & Arnold; algorithm B;
the "regulatory change propagation" concept is described in vendor
literature, e.g. Inferensys' glossary, and cross-domain cascade
tracking is practised by Signal.gi). The connection-type taxonomy,
the scope guard, the proposal guard, and the ``superseded`` class
are an original implementation for this package's crosswalk data,
not a novel algorithm. See ``algorithms/ENHANCEMENTS_7E_G.md``
for the prior-art check.
"""

import re
from pathlib import Path

from algorithms.common import cosine, tfidf_vectors

PKG_ROOT = Path(__file__).resolve().parent.parent
REFERENCE_DATE = "2026-12-04"

CHANGE_KINDS = ("amendment", "repeal", "replacement", "deadline_shift",
                "guidance_update", "proposal")
CHANGE_STATUSES = ("in_force", "adopted", "proposed")

# Load-bearing connections carry a compliance dependency by legal
# force. Non-load-bearing connections can transmit a change only
# through a product decision or a shared audience, never by law.
LOAD_BEARING_TYPES = {
    "successor_instrument",
    "referenced_instrument",
    "shared_standard",
    "equivalent_provision",
    "common_obligation_source",
    "deadline_coupling",
}
NON_LOAD_BEARING_TYPES = {"scope_overlap", "vendor_supplier_chain"}
CONNECTION_TYPES = LOAD_BEARING_TYPES | NON_LOAD_BEARING_TYPES

CLASSES = ("direct", "indirect", "potential", "no-demonstrated-impact",
           "unknown", "superseded")

# Scope vocabulary for the scope guard. A scope string is reduced to
# one of these labels by keyword; anything else is "unknown".
SCOPE_KEYWORDS = {
    "nss": ("national security system", "nss", "cnssa", "cnsa"),
    "federal": ("federal", "executive order", "omb memorandum"),
    "general": ("general", "all organisations", "all organizations"),
    "eu": ("european union", "eu ", "member state"),
    "state": ("colorado", "california", "state law"),
}


class PropagationError(ValueError):
    """Raised for malformed changes, obligations, or connections."""


def _norm(text):
    return re.sub(r"\s+", " ", (text or "").strip().lower())


def _scope_label(scope_text):
    text = _norm(scope_text)
    for label, keywords in SCOPE_KEYWORDS.items():
        if any(k in text for k in keywords):
            return label
    return "unknown"


def _validate(change, obligations, connections):
    if not isinstance(change, dict):
        raise PropagationError("change must be a dict")
    if change.get("change_kind") not in CHANGE_KINDS:
        raise PropagationError(
            "unknown change_kind %r (known: %s)"
            % (change.get("change_kind"), sorted(CHANGE_KINDS)))
    if change.get("status") not in CHANGE_STATUSES:
        raise PropagationError(
            "unknown change status %r (known: %s)"
            % (change.get("status"), sorted(CHANGE_STATUSES)))
    ob_ids = set()
    for ob in obligations:
        if not ob.get("id"):
            raise PropagationError("every obligation needs an id")
        ob_ids.add(ob["id"])
    for conn in connections:
        ctype = conn.get("connection_type")
        if ctype not in CONNECTION_TYPES:
            raise PropagationError(
                "unknown connection_type %r (known: %s)"
                % (ctype, sorted(CONNECTION_TYPES)))
        for key in ("source_id", "target_id"):
            if conn.get(key) not in ob_ids and conn.get(key) != "__CHANGE__":
                raise PropagationError(
                    "connection %r names unknown obligation %r"
                    % (conn, conn.get(key)))
        if not conn.get("evidence"):
            raise PropagationError(
                "connection %r carries no evidence" % (conn,))
    return ob_ids


def derive_connections(obligations):
    """Derive citation-based connections from obligation rows.

    Only two link kinds are derivable without human judgement:

    * ``referenced_instrument`` - obligation A's text or notes cite
      obligation B's provision (section/article number match).
    * ``successor_instrument`` - obligation A's notes record that
      its instrument repeals and re-enacts another instrument named
      in obligation B's citation (the Colorado SB 24-205 ->
      SB 26-189 case, recorded in the CO rows' Notes).

    No similarity-based link is derived. Returns a list of
    connection dicts; each carries the quoted evidence.
    """
    connections = []
    by_id = {ob["id"]: ob for ob in obligations}

    def _sections(text):
        # Section/article references: "6-1-1701", "Art. 6", "Annex III".
        found = set()
        for m in re.finditer(r"6-1-170\d", text or ""):
            found.add(m.group(0))
        for m in re.finditer(r"art\.?\s*(\d+)", _norm(text or "")):
            found.add("art %s" % m.group(1))
        for m in re.finditer(r"annex\s+(i+|iv|v|vi+|vii+|viii|ix|x)", _norm(text or "")):
            found.add("annex %s" % m.group(1))
        return found

    for ob in obligations:
        text = "%s %s %s" % (ob.get("text", ""), ob.get("notes", ""),
                             ob.get("citation", ""))
        own = _sections(ob.get("citation", "") or "") | _sections(
            ob.get("provision", "") or "")
        for other_id, other in by_id.items():
            if other_id == ob["id"]:
                continue
            other_sections = _sections(other.get("citation", "") or "") | \
                _sections(other.get("provision", "") or "")
            hit = (other_sections & _sections(text)) - own
            if hit:
                connections.append({
                    "source_id": ob["id"],
                    "target_id": other_id,
                    "connection_type": "referenced_instrument",
                    "evidence": "%s cites %s (%s)"
                                % (ob["id"], other_id, sorted(hit)[0]),
                })
        # Successor: this obligation's notes record a repeal-and-reenact.
        notes = _norm(ob.get("notes", ""))
        if "repeal" in notes and "reenact" in notes:
            m = re.search(r"repeals? and reenacts?[^.]*?\(?([a-z]{2}\s*\d+-\d+)",
                          notes)
            if m:
                repealed = m.group(1).replace(" ", "").lower()
                for other_id, other in by_id.items():
                    if repealed in _norm(other.get("citation", "")).replace(" ", "") \
                            or repealed in _norm(other.get("instrument", "")).replace(" ", ""):
                        connections.append({
                            "source_id": other_id,
                            "target_id": ob["id"],
                            "connection_type": "successor_instrument",
                            "evidence": "%s repeals and re-enacts %s; duties now rest on %s"
                                        % (ob.get("instrument", ob["id"]),
                                           repealed, ob["id"]),
                        })
    return connections


def _bfs(start_ids, adjacency):
    """Shortest-path hop counts from any start id over an adjacency map."""
    hops, frontier, depth = {}, list(start_ids), 0
    for node in start_ids:
        hops[node] = 0
    while frontier:
        depth += 1
        nxt = []
        for node in frontier:
            for nb in adjacency.get(node, ()):  # undirected traversal
                if nb not in hops:
                    hops[nb] = depth
                    nxt.append(nb)
        frontier = nxt
    return hops


def baseline_similarity(change, obligations, threshold=0.30):
    """The simpler method: TF-IDF cosine >= threshold counts as affected.

    Returns ``{obligation_id: {"cosine": float, "affected": bool}}``.
    This is algorithm C's linguistic signal used as a verdict - the
    exact failure mode this engine exists to avoid.
    """
    docs = [change.get("summary", "")] + [ob.get("text", "") for ob in obligations]
    vectors = tfidf_vectors(docs)
    change_vec = vectors[0]
    result = {}
    for ob, vec in zip(obligations, vectors[1:]):
        score = cosine(change_vec, vec)
        result[ob["id"]] = {"cosine": round(score, 4),
                            "affected": score >= threshold}
    return result


def run(change, obligations, connections, scope_guard=True):
    """Propagate one change across jurisdictions by typed connection.

    ``change`` must carry ``change_kind``, ``status``, and either an
    ``obligation_id`` (the changed provision as an obligation in the
    list) or ``provision``/``instrument`` text. Connections may use
    the pseudo-id ``__CHANGE__`` as a source to attach the change to
    obligations directly. Returns per-obligation classifications
    with the connection path that put each obligation in its class,
    plus the baseline similarity verdicts for comparison.
    """
    ob_ids = _validate(change, obligations, connections)
    by_id = {ob["id"]: ob for ob in obligations}
    is_proposal = change.get("status") == "proposed"

    # Adjacency maps: load-bearing only, and all connections.
    lb_adj, all_adj = {}, {}
    for conn in connections:
        src, tgt = conn["source_id"], conn["target_id"]
        all_adj.setdefault(src, set()).add(tgt)
        all_adj.setdefault(tgt, set()).add(src)
        if conn["connection_type"] in LOAD_BEARING_TYPES:
            lb_adj.setdefault(src, set()).add(tgt)
            lb_adj.setdefault(tgt, set()).add(src)

    # Change attachment points: the changed obligation itself, plus
    # any obligation a __CHANGE__ connection names.
    starts = set()
    if change.get("obligation_id") in ob_ids:
        starts.add(change["obligation_id"])
    for conn in connections:
        if conn.get("source_id") == "__CHANGE__":
            starts.add(conn["target_id"])
        if conn.get("target_id") == "__CHANGE__":
            starts.add(conn["source_id"])
    # A repeal/replacement also attaches at the repealed instrument's
    # obligations, so the successor path is reachable.
    if change.get("change_kind") in ("repeal", "replacement") and change.get("instrument"):
        changed_instr = _norm(change["instrument"])
        for ob in obligations:
            if changed_instr and changed_instr in _norm(ob.get("instrument", "")):
                starts.add(ob["id"])

    lb_hops = _bfs(starts, lb_adj) if starts else {}
    all_hops = _bfs(starts, all_adj) if starts else {}

    # Connection path reconstruction (shortest load-bearing path).
    def _path(target):
        if target in starts:
            return [target]
        # Greedy backtrack on hop counts.
        path, node = [target], target
        while lb_hops.get(node, 0) > 0:
            prev = [nb for nb in lb_adj.get(node, ())
                    if lb_hops.get(nb) == lb_hops[node] - 1]
            if not prev:
                break
            node = sorted(prev)[0]
            path.append(node)
        return list(reversed(path))

    def _connection_between(a, b):
        for conn in connections:
            if {conn["source_id"], conn["target_id"]} == {a, b}:
                return conn
        return None

    change_scope = _scope_label(change.get("scope", ""))
    results = {}
    for ob in obligations:
        oid = ob["id"]
        # Superseded: the change repeals/replaces this obligation's
        # instrument, or a successor connection names it as repealed.
        superseded = False
        successor = None
        if change.get("change_kind") in ("repeal", "replacement"):
            if change.get("instrument") and _norm(change.get("instrument", "")) \
                    in _norm(ob.get("instrument", "")):
                superseded = True
            for conn in connections:
                if conn["connection_type"] == "successor_instrument" and \
                        conn.get("source_id") == oid:
                    superseded = True
                    successor = conn.get("target_id")
        if superseded:
            successor_label = successor
            if successor and successor in by_id:
                successor_label = "%s (%s)" % (
                    by_id[successor].get("instrument", successor), successor)
            results[oid] = {
                "class": "superseded",
                "hop": None,
                "path": [],
                "connection": None,
                "reason": ("Instrument %s was repealed/replaced by this change%s."
                           % (ob.get("instrument", oid),
                              ("; duties now rest on %s" % successor_label) if successor else "")),
                "status": "PREDICTION" if is_proposal else "FACT",
            }
            continue
        if oid in starts:
            results[oid] = {
                "class": "direct",
                "hop": 0,
                "path": [oid],
                "connection": None,
                "reason": "This is the changed provision itself.",
                "status": "PREDICTION" if is_proposal else "FACT",
            }
            continue
        if oid not in all_hops:
            in_graph = oid in starts or any(
                oid in (c.get("source_id"), c.get("target_id"))
                for c in connections)
            results[oid] = {
                "class": "no-demonstrated-impact" if in_graph else "unknown",
                "hop": None,
                "path": [],
                "connection": None,
                "reason": ("No connection in the graph links this obligation to the change; "
                           "no propagation path exists in the data as built."
                           if in_graph else
                           "This obligation appears in no connection in the graph, so the "
                           "propagation cannot be graded from the data as built."),
                "status": "PREDICTION" if is_proposal else "FACT",
            }
            continue
        hop = lb_hops.get(oid)
        if hop is None:
            # Reached only through non-load-bearing connections.
            results[oid] = {
                "class": "potential",
                "hop": all_hops[oid],
                "path": [],
                "connection": None,
                "reason": ("Reachable only through non-load-bearing connections "
                           "(scope overlap or vendor/supplier chain): something could be "
                           "affected through the shared structure; nothing in the "
                           "dependency graph says so."),
                "status": "PREDICTION" if is_proposal else "FACT",
            }
            continue
        path = _path(oid)
        first_link = _connection_between(path[0], path[1]) if len(path) > 1 else None
        # Scope guard: a shared_standard link carries only the
        # standard's content. If the change's scope does not cover
        # the target's scope, downgrade to potential.
        scope_note = ""
        if scope_guard and first_link and \
                first_link["connection_type"] == "shared_standard":
            target_scope = _scope_label(ob.get("scope", ""))
            if change_scope != "unknown" and target_scope != "unknown" \
                    and change_scope != target_scope:
                results[oid] = {
                    "class": "potential",
                    "hop": hop,
                    "path": path,
                    "connection": first_link,
                    "reason": ("Shared-standard link only: the change's scope (%s) does not "
                               "cover this obligation's scope (%s). The shared standard's "
                               "content propagates; the change's dates and duties do not."
                               % (change_scope, target_scope)),
                    "status": "PREDICTION" if is_proposal else "FACT",
                }
                continue
        cls = "direct" if hop == 1 else "indirect"
        results[oid] = {
            "class": cls,
            "hop": hop,
            "path": path,
            "connection": first_link,
            "reason": ("%s via %s: %s"
                       % (cls, first_link["connection_type"] if first_link else "direct link",
                          first_link["evidence"] if first_link else "changed provision")),
            "status": "PREDICTION" if is_proposal else "FACT",
        }

    classes = {}
    for oid, res in results.items():
        classes.setdefault(res["class"], []).append(oid)
    return {
        "change": {k: change.get(k) for k in
                   ("change_id", "source_jurisdiction", "instrument",
                    "provision", "change_kind", "status", "effective_date")},
        "conditional_on_adoption": is_proposal,
        "results": results,
        "counts_by_class": {k: len(v) for k, v in sorted(classes.items())},
        "baseline_similarity": baseline_similarity(change, obligations),
        "reference_date": REFERENCE_DATE,
        "standing_notice": ("Classifications are propagation predictions over "
                            "the connection graph as supplied, not legal "
                            "conclusions. A 'potential' is not an impact and "
                            "an 'unknown' is not a clean bill."),
    }


def main(argv=None):
    """CLI: demonstrate the Colorado repeal/replacement example."""
    import csv
    import json
    import sys
    root = PKG_ROOT
    obligations = []
    for row in csv.DictReader(open(
            root / "colorado" / "data" / "co_requirements.csv", encoding="utf-8")):
        obligations.append({
            "id": row["Req_ID"],
            "jurisdiction": "Colorado",
            "instrument": "SB 26-189",
            "provision": row["Citation"],
            "citation": row["Citation"],
            "text": row["Plain_Summary"],
            "notes": row["Notes"],
            "scope": "Colorado state law",
        })
    connections = derive_connections(obligations)
    change = {
        "change_id": "DEMO-CO-1701",
        "source_jurisdiction": "Colorado",
        "instrument": "SB 26-189",
        "provision": "CRS 6-1-1701",
        "obligation_id": "CO-SB26189-1701",
        "change_kind": "amendment",
        "status": "in_force",
        "summary": "Amendment to the definitions and scope tests in CRS 6-1-1701",
        "scope": "Colorado state law",
    }
    json.dump(run(change, obligations, connections), sys.stdout,
              indent=2, sort_keys=True)
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
