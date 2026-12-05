"""Build the Sindria Nexus crosswalk knowledge graph (Pass 7, schema v2)
from the Pass 5 package CSVs.

Run from the package root::

    python3 -m graph.build [--pkg-root .] [--out-dir graph]

Build + validate + export. Exits non-zero on any validation failure or
count mismatch. Deterministic: the same input CSVs always produce
byte-identical ``graph.json`` / ``graph.graphml`` (nodes and edges are
sorted; the manifest date is derived from the data, not the clock).

Graph version: ``"6.0.0"`` + build date + SHA-256 of the concatenated
source CSV bytes. The build date is the maximum Snapshot_Date across the
eight source CSVs (2026-12-01 for this package) — a data-derived date,
chosen so that determinism holds across days; the actual run date is
printed to stdout only and never written into the outputs. Schema
version (``meta["schema_version"]``) is ``"2"``; see graph/MIGRATION.md.

Only the eight data CSVs are read. Triage/methodology docs are NOT
parsed: the open-item attribution table lives in ``graph/schema.py``
(OPEN_ITEMS) with its grounding documented in ``graph/README.md``.
The Phase 1 contradiction detector (``algorithms/contradiction.py``)
is run read-only over the mapping rows to mint ``finding`` nodes; it
is loaded by file path (not imported as a package) so the build never
pulls in the ``algorithms`` package, which itself imports ``graph``.
No Pass 5 file is ever modified.
"""

import csv
import hashlib
import importlib.util
import re
import sys
from collections import Counter, defaultdict
from pathlib import Path

if __package__ in (None, ""):
    sys.path.insert(0, str(Path(__file__).resolve().parent.parent))

from graph import schema
from graph.engine import find_orphans, validate
from graph.export import export_graphml, export_json


class BuildError(Exception):
    """Raised when a reconciliation count or structural check fails."""


def _load_contradiction_detector(pkg_root):
    """Load algorithms/contradiction.py read-only, by file path.

    Importing it as ``algorithms.contradiction`` would execute the
    ``algorithms`` package ``__init__``, which imports modules that
    themselves import ``graph`` — a cycle the build must not create.
    The detector module is stdlib-only, so loading the single file is
    equivalent and side-effect free. Raises BuildError if the file is
    missing or fails to load.
    """
    path = Path(pkg_root) / "algorithms" / "contradiction.py"
    if not path.is_file():
        raise BuildError(f"contradiction detector missing: {path}")
    spec = importlib.util.spec_from_file_location(
        "graph_contradiction_detector", path)
    module = importlib.util.module_from_spec(spec)
    try:
        spec.loader.exec_module(module)
    except Exception as exc:  # noqa: BLE001 - build must fail loudly
        raise BuildError(f"contradiction detector failed to load: {exc}")
    if not hasattr(module, "detect_contradictions"):
        raise BuildError("contradiction detector has no detect_contradictions")
    return module


# Cap on a single CSV read (L-5, Pass 6 security review). The shipped
# CSVs are ~100 KB in total; 10 MB per file is a generous bound.
MAX_CSV_BYTES = 10 * 1024 * 1024


# ------------------------------------------------------------- file layout
def csv_paths(pkg_root):
    """The eight source CSVs, in fixed framework order (CA, EU, NIST, CO).

    Returns [(framework, kind, relative_path)] where kind is
    'requirements' or 'mappings'. The same order is used for the manifest
    hash, so the hash is stable.
    """
    out = []
    for fw in schema.FRAMEWORK_ORDER:
        directory = schema.FRAMEWORKS[fw][0]
        out.append((fw, "requirements", f"{directory}/data/{fw.lower()}_requirements.csv"))
        out.append((fw, "mappings", f"{directory}/data/{fw.lower()}_mappings.csv"))
    return out


def _read_csv(pkg_root, rel):
    """Read a CSV, returning [(row_number, row_dict)] (header is row 1)."""
    path = Path(pkg_root) / rel
    # L-5 (Pass 6 security review): refuse an absurdly large local CSV
    # instead of reading it unboundedly. The shipped CSVs are ~100 KB
    # in total; 10 MB per file is a generous bound.
    if path.stat().st_size > MAX_CSV_BYTES:
        raise BuildError(
            f"{rel}: exceeds the {MAX_CSV_BYTES}-byte CSV size cap")
    with open(path, newline="", encoding="utf-8") as fh:
        reader = csv.DictReader(fh)
        return [(i + 2, row) for i, row in enumerate(reader)]


def _norm_text(text):
    return " ".join((text or "").split())


def _sha12(text):
    return hashlib.sha256(text.encode("utf-8")).hexdigest()[:12]


# ------------------------------------------------------- NIST subcategories
# Same parsing as scripts/audit_nist72.py: NIST-<FUNC>-<cat>-<sub>[-<sub_end>]
_NIST_RE = re.compile(r"NIST-(GOVERN|MAP|MEASURE|MANAGE)-(\d+)-(\d+)(?:-(\d+))?")


def parse_nist_subcategories(req_id):
    """NIST Req_ID -> [(function, category, subcategory)] or None."""
    m = _NIST_RE.fullmatch(req_id)
    if not m:
        return None
    func, cat, a, b = m.group(1), int(m.group(2)), int(m.group(3)), m.group(4)
    subs = list(range(a, int(b) + 1)) if b else [a]
    return [(func, cat, s) for s in subs]


# -------------------------------------------------------------------- build
def build_graph(pkg_root):
    """Construct the graph dict from the package CSVs at *pkg_root*.

    Raises BuildError on any reconciliation mismatch (counts, duplicate
    mapping pairs, unknown requirement references, Full strengths, NIST
    subcategory disagreement). Returns the graph dict
    ``{"nodes": [...], "edges": [...], "meta": {...}}``.
    """
    pkg_root = Path(pkg_root)
    failures = []

    # ---- load -------------------------------------------------------
    requirements = {}   # Req_ID -> (framework, row_no, rel_path, row)
    mappings = []       # (framework, row_no, rel_path, row)
    snapshot_dates = set()
    csv_bytes = []
    for fw, kind, rel in csv_paths(pkg_root):
        path = pkg_root / rel
        if path.stat().st_size > MAX_CSV_BYTES:
            raise BuildError(
                f"{rel}: exceeds the {MAX_CSV_BYTES}-byte CSV size cap")
        csv_bytes.append(path.read_bytes())
        rows = _read_csv(pkg_root, rel)
        for row_no, row in rows:
            snapshot_dates.add(row.get("Snapshot_Date", ""))
            if kind == "requirements":
                rid = (row.get("Req_ID") or "").strip()
                if not rid:
                    failures.append(f"{rel}:{row_no}: requirement row with missing Req_ID")
                    continue
                if rid in requirements:
                    failures.append(f"{rel}:{row_no}: duplicate Req_ID {rid!r}")
                    continue
                requirements[rid] = (fw, row_no, rel, row)
            else:
                mappings.append((fw, row_no, rel, row))
    source_sha = hashlib.sha256(b"".join(csv_bytes)).hexdigest()
    build_date = max(d for d in snapshot_dates if d)

    # ---- reconcile counts -------------------------------------------
    exp = schema.EXPECTED
    n_req = len(requirements)
    if n_req != exp["requirements"]:
        failures.append(f"requirement nodes: got {n_req}, expected {exp['requirements']}")
    n_map = len(mappings)
    if n_map != exp["mappings"]:
        failures.append(f"mapping rows: got {n_map}, expected {exp['mappings']}")
    strengths = Counter(row["Match_Strength"] for _, _, _, row in mappings)
    for strength, want in exp["strengths"].items():
        if strengths.get(strength, 0) != want:
            failures.append(f"Match_Strength {strength}: got {strengths.get(strength, 0)}, "
                            f"expected {want}")
    if strengths.get("Full", 0):
        failures.append("Full mappings present: no Partial->Full conversion is allowed")
    confidence = Counter(row["Confidence"] for _, _, _, row in mappings)
    for level, want in exp["confidence"].items():
        if confidence.get(level, 0) != want:
            failures.append(f"Confidence {level}: got {confidence.get(level, 0)}, "
                            f"expected {want}")
    for fw, want in exp["per_framework"].items():
        got_req = sum(1 for fw2, _, _, _ in requirements.values() if fw2 == fw)
        got_map = sum(1 for fw2, _, _, _ in mappings if fw2 == fw)
        if got_req != want["requirements"] or got_map != want["mappings"]:
            failures.append(f"framework {fw}: got {got_req} reqs / {got_map} mappings, "
                            f"expected {want['requirements']} / {want['mappings']}")

    # ---- mapping integrity ------------------------------------------
    pair_rows = {}
    for fw, row_no, rel, row in mappings:
        rid = (row.get("Req_ID") or "").strip()
        cid = (row.get("Control_ID") or "").strip()
        if not rid:
            failures.append(f"{rel}:{row_no}: mapping row with missing Req_ID "
                            f"(Control_ID={cid!r})")
        elif rid not in requirements:
            failures.append(f"{rel}:{row_no}: mapping references unknown Req_ID {rid!r}")
        if not cid:
            failures.append(f"{rel}:{row_no}: mapping row with missing Control_ID "
                            f"(Req_ID={rid!r})")
        key = (cid, rid)
        if key in pair_rows:
            failures.append(f"{rel}:{row_no}: duplicate (Control_ID, Req_ID) pair {key} "
                            f"(first seen {pair_rows[key]})")
        else:
            pair_rows[key] = f"{rel}:{row_no}"

    # ---- ISO items ---------------------------------------------------
    iso_frameworks = defaultdict(set)
    for fw, _, _, row in mappings:
        iso_frameworks[row["Control_ID"]].add(fw)
    iso_ids = sorted(iso_frameworks)
    n_clause = sum(1 for c in iso_ids if not c.startswith("A."))
    n_annex = sum(1 for c in iso_ids if c.startswith("A."))
    if len(iso_ids) != exp["iso_items"]:
        failures.append(f"iso_item nodes: got {len(iso_ids)}, expected {exp['iso_items']}")
    if n_clause != exp["iso_clause"]:
        failures.append(f"clause iso_items: got {n_clause}, expected {exp['iso_clause']}")
    if n_annex != exp["iso_annex_a"]:
        failures.append(f"Annex A iso_items: got {n_annex}, expected {exp['iso_annex_a']}")

    # ---- NIST subcategories ------------------------------------------
    nist_subs = {}  # (func, cat, sub) -> Req_ID
    for rid, (fw, _, _, _) in sorted(requirements.items()):
        if fw != "NIST":
            continue
        parsed = parse_nist_subcategories(rid)
        if parsed is None:
            failures.append(f"nist_requirements.csv: Req_ID {rid!r} does not parse "
                            "as NIST-<FUNC>-<cat>-<sub>[-<sub_end>]")
            continue
        for key in parsed:
            if key in nist_subs:
                failures.append(f"NIST subcategory {key} claimed by both "
                                f"{nist_subs[key]} and {rid}")
            else:
                nist_subs[key] = rid
    if len(nist_subs) != exp["nist_subcategories"]:
        failures.append(f"nist_subcategory nodes: got {len(nist_subs)}, "
                        f"expected {exp['nist_subcategories']}")
    per_func = Counter(func for func, _, _ in nist_subs)
    for func, want in exp["nist_per_function"].items():
        if per_func.get(func, 0) != want:
            failures.append(f"NIST {func} subcategories: got {per_func.get(func, 0)}, "
                            f"expected {want}")

    # Phase-1 failures (CSV-level) raise here, BEFORE the schema-v2
    # derivations: the v2 step loads the contradiction detector from
    # the package, which a bare CSV copy (adversarial build tests) does
    # not have — a CSV defect must report as the CSV defect, not as a
    # missing detector.
    if failures:
        raise BuildError("reconciliation failed:\n  - " + "\n  - ".join(failures))

    # ---- schema v2 derivations (all from data already held) -----------
    # Responsible parties: distinct Applies_To values across requirements.
    party_first_seen = {}   # Applies_To text -> (rel, row_no)
    party_counts = Counter()
    party_frameworks = defaultdict(set)
    for rid, (fw, row_no, rel, row) in sorted(requirements.items()):
        text = row["Applies_To"]
        if text not in party_first_seen:
            party_first_seen[text] = (rel, row_no)
        party_counts[text] += 1
        party_frameworks[text].add(fw)
    exp2 = schema.EXPECTED_V2
    if len(party_first_seen) != exp2["responsible_parties"]:
        failures.append(f"responsible_party nodes: got {len(party_first_seen)}, "
                        f"expected {exp2['responsible_parties']}")

    # Change events: OPEN_ITEMS rows with a trigger_date (derived table).
    if len(schema.CHANGE_EVENTS) != exp2["change_events"]:
        failures.append(f"change_event nodes: got {len(schema.CHANGE_EVENTS)}, "
                        f"expected {exp2['change_events']}")
    n_affects = sum(len(item["requirements"]) for item in schema.CHANGE_EVENTS)
    if n_affects != exp2["edges_by_type_v2"]["AFFECTS"]:
        failures.append(f"AFFECTS edges: got {n_affects}, "
                        f"expected {exp2['edges_by_type_v2']['AFFECTS']}")

    # Findings: Phase 1 contradiction detector, read-only over the rows.
    # The detector is the authority on its own output; the build only
    # reconciles the count against EXPECTED_V2, so a changed finding
    # count (new data, detector change) fails loudly instead of silently
    # minting a different graph.
    detector = _load_contradiction_detector(pkg_root)
    mapping_rows = [row for _, _, _, row in mappings]
    findings = detector.detect_contradictions(mapping_rows)
    if len(findings) != exp2["findings"]:
        failures.append(f"finding nodes: detector returned {len(findings)}, "
                        f"expected {exp2['findings']} "
                        f"(kinds: {dict(Counter(f['kind'] for f in findings))})")

    if failures:
        raise BuildError("reconciliation failed:\n  - " + "\n  - ".join(failures))

    # ---- nodes --------------------------------------------------------
    nodes = []

    def add_node(node_id, ntype, label, provenance, **attrs):
        node = {"id": node_id, "type": ntype, "label": label,
                "provenance": provenance}
        node.update(attrs)
        nodes.append(node)
        return node

    def prov(source_file, ref):
        return {"source_file": source_file, "ref": ref}

    # frameworks + jurisdictions
    for fw in schema.FRAMEWORK_ORDER:
        directory, label, jur_id, ver_date, status = schema.FRAMEWORKS[fw]
        add_node(f"fw-{fw.lower()}", "framework", label,
                 prov("README.md", "Framework table"),
                 name=label, directory=directory, jurisdiction=jur_id,
                 verification_date=ver_date, status=status)
    for jur_id, name in sorted(schema.JURISDICTIONS.items()):
        add_node(jur_id, "jurisdiction", name,
                 prov("README.md",
                      "Framework table (jurisdiction derived per "
                      "graph/schema.py FRAMEWORK_JURISDICTIONS)"),
                 name=name)

    # requirements + obligations + effective dates
    eff_first_seen = {}  # date -> (rel, row_no)
    for rid, (fw, row_no, rel, row) in sorted(requirements.items()):
        add_node(rid, "requirement", row["Citation"],
                 prov(rel, f"row {row_no} (Req_ID={rid})"),
                 framework=fw, citation=row["Citation"],
                 plain_summary=row["Plain_Summary"], theme=row["Theme"],
                 effective_date=row["Effective_Date"],
                 applies_to=row["Applies_To"], status=row["Status"],
                 notes=row["Notes"], snapshot_date=row["Snapshot_Date"])
        add_node(f"obl-{rid}", "obligation", row["Theme"],
                 prov(rel, f"row {row_no} (Req_ID={rid}; obligation derived from "
                           "Plain_Summary/Theme/Applies_To)"),
                 requirement=rid, theme=row["Theme"],
                 plain_summary=row["Plain_Summary"],
                 applies_to=row["Applies_To"], framework=fw)
        eff = row["Effective_Date"]
        if eff not in eff_first_seen:
            eff_first_seen[eff] = (rel, row_no)
    eff_counts = Counter(row["Effective_Date"] for _, _, _, row in requirements.values())
    eff_frameworks = defaultdict(set)
    for rid, (fw, _, _, row) in requirements.items():
        eff_frameworks[row["Effective_Date"]].add(fw)
    for eff in sorted(eff_first_seen):
        rel, row_no = eff_first_seen[eff]
        add_node(f"date-{eff}", "effective_date", eff,
                 prov(rel, f"row {row_no} (first requirement with Effective_Date={eff})"),
                 date=eff, requirement_count=eff_counts[eff],
                 frameworks=sorted(eff_frameworks[eff]),
                 meaning_note=("Meaning varies by framework - see root README: "
                               "CA: date the duty first bites; EU: earliest application "
                               "date; CO: statute effective date; NIST: publication date "
                               "(no duty takes effect)."))

    # iso items
    for cid in iso_ids:
        kind = "annex_a" if cid.startswith("A.") else "clause"
        add_node(f"iso-{cid}", "iso_item", cid,
                 prov("ISO-42001-CONTROLS.md",
                      f"{'Annex A controls' if kind == 'annex_a' else 'Clause 4-10 requirements'} list; "
                      f"used by frameworks {', '.join(sorted(iso_frameworks[cid]))}"),
                 control_id=cid, kind=kind,
                 frameworks=sorted(iso_frameworks[cid]))

    # NIST subcategories
    for (func, cat, sub), rid in sorted(nist_subs.items()):
        fw, row_no, rel, _ = requirements[rid]
        add_node(f"nist-{func}-{cat}.{sub}", "nist_subcategory", f"{func} {cat}.{sub}",
                 prov(rel, f"row {row_no} (Req_ID={rid} groups {func} {cat}.{sub})"),
                 function=func, category=cat, subcategory=sub, requirement=rid)

    # sources + source versions
    url_first_seen = {}   # url -> (rel, row_no, snapshot, source_types, frameworks)
    url_versions = {}     # (url, snapshot) -> (rel, row_no)
    for fw, row_no, rel, row in mappings:
        url = row["Source_URL"]
        entry = url_first_seen.setdefault(
            url, {"rel": rel, "row_no": row_no, "snapshot": row["Snapshot_Date"],
                  "source_types": set(), "frameworks": set(), "rows": 0})
        entry["source_types"].add(row["Source_Type"])
        entry["frameworks"].add(fw)
        entry["rows"] += 1
        key = (url, row["Snapshot_Date"])
        if key not in url_versions:
            url_versions[key] = (rel, row_no)
    source_ids = {}
    for url in sorted(url_first_seen):
        sid = f"source-{_sha12(url)}"
        source_ids[url] = sid
        entry = url_first_seen[url]
        add_node(sid, "source", url,
                 prov(entry["rel"], f"row {entry['row_no']} (first mapping citing this URL)"),
                 url=url, source_types=sorted(entry["source_types"]),
                 frameworks=sorted(entry["frameworks"]),
                 mapping_rows=entry["rows"])
    for (url, snapshot) in sorted(url_versions):
        rel, row_no = url_versions[(url, snapshot)]
        sid = source_ids[url]
        add_node(f"{sid}-{snapshot}", "source_version", f"{url} @ {snapshot}",
                 prov(rel, f"row {row_no} (first mapping with this Source_URL + Snapshot_Date)"),
                 source_id=sid, url=url, snapshot_date=snapshot)

    # evidence artifacts (Partial mappings only; split Evidence_Examples on ';')
    artifact_first_seen = {}  # text -> (rel, row_no, control, req)
    artifact_rows = Counter()
    artifact_frameworks = defaultdict(set)
    for fw, row_no, rel, row in mappings:
        if row["Match_Strength"] != "Partial":
            continue
        for part in row["Evidence_Examples"].split(";"):
            text = _norm_text(part)
            if not text:
                continue
            if text not in artifact_first_seen:
                artifact_first_seen[text] = (rel, row_no, row["Control_ID"], row["Req_ID"])
            artifact_rows[text] += 1
            artifact_frameworks[text].add(fw)
    for text in sorted(artifact_first_seen):
        rel, row_no, cid, rid = artifact_first_seen[text]
        add_node(f"artifact-{_sha12(text)}", "evidence_artifact",
                 text if len(text) <= 80 else text[:77] + "...",
                 prov(rel, f"row {row_no} (Control_ID={cid}, Req_ID={rid}; "
                           "artifact derived from Evidence_Examples text)"),
                 text=text, derived=True,
                 derivation_rule="evidence_examples_split",
                 mapping_rows=artifact_rows[text],
                 frameworks=sorted(artifact_frameworks[text]))

    # enforcement events (triage open items)
    for item in schema.OPEN_ITEMS:
        add_node(item["item_id"], "enforcement_event", item["title"],
                 prov(item["source_file"],
                      f"Open items table, {item['item_id']} row"),
                 item_id=item["item_id"], framework=item["framework"],
                 kind=item["kind"], title=item["title"],
                 what_is_unverified=item["what_is_unverified"],
                 what_to_check=item["what_to_check"],
                 trigger_date=item["trigger_date"],
                 litigation=item["litigation"],
                 evidence_checked=item["evidence_checked"],
                 requirements=sorted(item["requirements"]))

    # ---- schema v2 nodes ----------------------------------------------
    # Assessments: one node per mapping row (the evaluated pair as a
    # first-class entity). The mapping edge remains the authoritative
    # verdict carrier; the assessment node carries the same row's
    # fields so findings and uncertainty can attach to it.
    assessment_ids = {}   # (control_id, req_id) -> node id
    for fw, row_no, rel, row in mappings:
        cid, rid = row["Control_ID"], row["Req_ID"]
        aid = f"assess-{_sha12(cid + '|' + rid)}"
        assessment_ids[(cid, rid)] = aid
        add_node(aid, "assessment", f"{cid} x {rid}",
                 prov(rel, f"row {row_no} (Control_ID={cid}, Req_ID={rid})"),
                 requirement=rid, control_id=cid, framework=fw,
                 match_strength=row["Match_Strength"],
                 confidence=row["Confidence"], gap=row["Gap"],
                 rationale=row["Rationale"],
                 evidence_examples=row["Evidence_Examples"],
                 source_url=row["Source_URL"], source_type=row["Source_Type"],
                 date_accessed=row["Date_Accessed"],
                 snapshot_date=row["Snapshot_Date"],
                 reviewer=row["Reviewer"], last_reviewed=row["Last_Reviewed"])

    # Responsible parties: one node per distinct Applies_To value,
    # copied verbatim (no normalisation or merging).
    party_ids = {}
    for text in sorted(party_first_seen):
        rel, row_no = party_first_seen[text]
        pid = f"party-{_sha12(_norm_text(text))}"
        party_ids[text] = pid
        add_node(pid, "responsible_party",
                 text if len(text) <= 80 else text[:77] + "...",
                 prov(rel, f"row {row_no} (first requirement with this "
                           "Applies_To value)"),
                 text=text, requirement_count=party_counts[text],
                 frameworks=sorted(party_frameworks[text]))

    # Change events: one node per triage open item with a trigger_date.
    for item in schema.CHANGE_EVENTS:
        add_node(f"chg-{item['item_id']}", "change_event", item["title"],
                 prov(item["source_file"],
                      f"Open items table, {item['item_id']} row "
                      f"(trigger_date={item['trigger_date']})"),
                 item_id=item["item_id"], framework=item["framework"],
                 kind=item["kind"], title=item["title"],
                 trigger_date=item["trigger_date"],
                 enforcement_event=item["item_id"],
                 requirements=sorted(item["requirements"]))

    # Findings: one node per Phase 1 contradiction-detector finding.
    # REVIEW ITEMS, not errors: the node records the detector, kind,
    # and quoted sentence; it links to its assessment via HAS_FINDING.
    mapping_row_ref = {(row["Control_ID"], row["Req_ID"]): (rel, row_no)
                       for _, row_no, rel, row in mappings}
    finding_ids = {}
    for finding in findings:
        fid = f"finding-{_sha12(finding['row_id'] + '|' + finding['kind'])}"
        finding_ids[(finding["req_id"], finding["control_id"],
                     finding["kind"])] = fid
        aid = assessment_ids[(finding["control_id"], finding["req_id"])]
        rel, row_no = mapping_row_ref[(finding["control_id"],
                                       finding["req_id"])]
        add_node(fid, "finding",
                 f"{finding['kind']}: {finding['row_id']}",
                 prov("algorithms/contradiction.py",
                      f"detect_contradictions over mapping row {rel}:{row_no} "
                      f"({finding['row_id']}, {finding['kind']})"),
                 kind=finding["kind"], fields=sorted(finding["fields"]),
                 reason=finding["reason"], evidence=finding["evidence"],
                 strength=finding["strength"], row_id=finding["row_id"],
                 req_id=finding["req_id"], control_id=finding["control_id"],
                 assessment=aid,
                 detector="gap-contradiction (algorithms/contradiction.py)")

    # ---- edges --------------------------------------------------------
    edges = []

    def add_edge(src, etype, dst, provenance, evidence, **attrs):
        edge = {"source": src, "type": etype, "target": dst,
                "provenance": provenance, "evidence": evidence}
        edge.update(attrs)
        edges.append(edge)
        return edge

    # mapping edges (one per mapping row: 308 SATISFIES_PART + 59 EVALUATED_NO_MAPPING)
    for fw, row_no, rel, row in mappings:
        cid, rid = row["Control_ID"], row["Req_ID"]
        strength = row["Match_Strength"]
        etype = "SATISFIES_PART" if strength == "Partial" else "EVALUATED_NO_MAPPING"
        add_edge(f"iso-{cid}", etype, rid,
                 prov(rel, f"row {row_no} (Control_ID={cid}, Req_ID={rid})"),
                 f"mapping row {rel}:{row_no} (Control_ID={cid}, Req_ID={rid}, "
                 f"Match_Strength={strength}, Confidence={row['Confidence']})",
                 framework=fw, match_strength=strength,
                 confidence=row["Confidence"], gap=row["Gap"],
                 rationale=row["Rationale"],
                 source_url=row["Source_URL"], source_type=row["Source_Type"],
                 date_accessed=row["Date_Accessed"],
                 snapshot_date=row["Snapshot_Date"],
                 reviewer=row["Reviewer"], last_reviewed=row["Last_Reviewed"])

    # requirement -> framework / obligation / effective date / source
    # (url, snapshot) -> first (rel, row_no) citing it, per requirement:
    # one source URL per requirement is the package's design, so the same
    # (requirement, source) pair recurs on many mapping rows but is ONE edge.
    req_sources = defaultdict(dict)
    for fw, row_no, rel, row in mappings:
        req_sources[row["Req_ID"]].setdefault(
            (row["Source_URL"], row["Snapshot_Date"]), (rel, row_no))
    for rid, (fw, row_no, rel, row) in sorted(requirements.items()):
        add_edge(rid, "DERIVED_FROM", f"fw-{fw.lower()}",
                 prov(rel, f"row {row_no} (Req_ID={rid}; framework section)"),
                 f"derived: requirement_row; requirement {rid} is recorded in the "
                 f"{schema.FRAMEWORKS[fw][1]} section",
                 framework=fw)
        add_edge(rid, "DERIVED_FROM", f"obl-{rid}",
                 prov(rel, f"row {row_no} (Req_ID={rid})"),
                 "derived: obligation_from_requirement_row; the obligation is the "
                 f"duty stated by requirement {rid}",
                 framework=fw)
        add_edge(rid, "APPLIES_FROM", f"date-{row['Effective_Date']}",
                 prov(rel, f"row {row_no} (Req_ID={rid}, Effective_Date={row['Effective_Date']})"),
                 f"requirement row {rel}:{row_no} (Effective_Date={row['Effective_Date']})",
                 framework=fw, effective_date=row["Effective_Date"])
        if fw == "NIST":
            for func, cat, sub in parse_nist_subcategories(rid):
                add_edge(rid, "DERIVED_FROM", f"nist-{func}-{cat}.{sub}",
                         prov(rel, f"row {row_no} (Req_ID={rid} groups {func} {cat}.{sub})"),
                         "derived: nist_subcategory_grouping; requirement groups "
                         f"AI RMF Core subcategory {func} {cat}.{sub}",
                         framework=fw)
        # DEPENDS_ON is one edge per (requirement, source): the same URL cited
        # at two Snapshot_Dates (e.g. EU rows re-verified in Pass 6) must not
        # emit a duplicate edge. SUPPORTS stays per source *version*, so a
        # requirement citing one URL at two snapshots keeps both SUPPORTS edges.
        seen_depends = set()
        for (url, snapshot), (srel, srow) in sorted(req_sources.get(rid, {}).items()):
            if (rid, source_ids[url]) not in seen_depends:
                seen_depends.add((rid, source_ids[url]))
                add_edge(rid, "DEPENDS_ON", source_ids[url],
                         prov(srel, f"row {srow} (Req_ID={rid}, Source_URL cited)"),
                         f"requirement row {srel}:{srow} cites Source_URL {url}",
                         framework=fw)
            add_edge(f"{source_ids[url]}-{snapshot}", "SUPPORTS", rid,
                     prov(srel, f"row {srow} (Req_ID={rid}, Snapshot_Date={snapshot})"),
                     f"source version {url} @ {snapshot} supports requirement {rid} "
                     f"as read (mapping row {srel}:{srow})",
                     framework=fw)

    # source versions -> sources
    for (url, snapshot) in sorted(url_versions):
        rel, row_no = url_versions[(url, snapshot)]
        add_edge(f"{source_ids[url]}-{snapshot}", "DERIVED_FROM", source_ids[url],
                 prov(rel, f"row {row_no} (Source_URL + Snapshot_Date={snapshot})"),
                 f"derived: source_version; version is the {snapshot} snapshot of {url}")

    # frameworks -> jurisdictions
    for fw in schema.FRAMEWORK_ORDER:
        _, label, jur_id, _, _ = schema.FRAMEWORKS[fw]
        add_edge(f"fw-{fw.lower()}", "DEPENDS_ON", jur_id,
                 prov("README.md", "Framework table"),
                 f"derived: framework_jurisdiction; the {label} framework comes from "
                 f"the {schema.JURISDICTIONS[jur_id]} jurisdiction",
                 framework=fw)

    # requirements -> evidence artifacts (Partial mappings only)
    seen_evidenced = set()
    for fw, row_no, rel, row in mappings:
        if row["Match_Strength"] != "Partial":
            continue
        rid = row["Req_ID"]
        for part in row["Evidence_Examples"].split(";"):
            text = _norm_text(part)
            if not text:
                continue
            key = (rid, text)
            if key in seen_evidenced:
                continue
            seen_evidenced.add(key)
            add_edge(rid, "EVIDENCED_BY", f"artifact-{_sha12(text)}",
                     prov(rel, f"row {row_no} (Control_ID={row['Control_ID']}, Req_ID={rid})"),
                     f"Evidence_Examples text from mapping row {rel}:{row_no} "
                     f"(Control_ID={row['Control_ID']}, Req_ID={rid}): {text!r}",
                     framework=fw, control_id=row["Control_ID"])

    # requirements -> enforcement events; frameworks -> enforcement events
    for item in schema.OPEN_ITEMS:
        fw = item["framework"]
        for rid in sorted(item["requirements"]):
            _, row_no, rel, _ = requirements[rid]
            add_edge(rid, "REQUIRES_REVIEW", item["item_id"],
                     prov(item["source_file"],
                          f"Open items table, {item['item_id']} row (bears on {rid})"),
                     f"derived: open_item_attribution; triage item {item['item_id']} "
                     f"bears on requirement {rid} "
                     f"({item['source_file']}, open-items table)",
                     framework=fw)
        add_edge(f"fw-{fw.lower()}", "AFFECTED_BY", item["item_id"],
                 prov(item["source_file"], f"Open items table, {item['item_id']} row"),
                 f"derived: open_item_attribution; triage item {item['item_id']} "
                 f"is an open item in the {schema.FRAMEWORKS[fw][1]} section",
                 framework=fw)

    # ---- schema v2 edges ----------------------------------------------
    # Assessments -> their requirement and ISO item (exactly 2 each).
    for fw, row_no, rel, row in mappings:
        cid, rid = row["Control_ID"], row["Req_ID"]
        aid = assessment_ids[(cid, rid)]
        add_edge(aid, "ASSESSMENT_OF", rid,
                 prov(rel, f"row {row_no} (Control_ID={cid}, Req_ID={rid})"),
                 f"derived: assessment_of_mapping_row; assessment {aid} evaluates "
                 f"requirement {rid} (mapping row {rel}:{row_no})",
                 framework=fw, match_strength=row["Match_Strength"],
                 confidence=row["Confidence"])
        add_edge(aid, "ASSESSMENT_OF", f"iso-{cid}",
                 prov(rel, f"row {row_no} (Control_ID={cid}, Req_ID={rid})"),
                 f"derived: assessment_of_mapping_row; assessment {aid} evaluates "
                 f"ISO item {cid} against requirement {rid} "
                 f"(mapping row {rel}:{row_no})",
                 framework=fw, match_strength=row["Match_Strength"],
                 confidence=row["Confidence"])

    # Requirements -> their responsible party (exactly 1 each).
    for rid, (fw, row_no, rel, row) in sorted(requirements.items()):
        add_edge(rid, "APPLIES_TO", party_ids[row["Applies_To"]],
                 prov(rel, f"row {row_no} (Req_ID={rid}, Applies_To)"),
                 f"requirement row {rel}:{row_no} (Applies_To={row['Applies_To']!r})",
                 framework=fw)

    # Change events -> their enforcement event, and -> each affected
    # requirement (via the enforcement event's attribution).
    for item in schema.CHANGE_EVENTS:
        fw = item["framework"]
        add_edge(f"chg-{item['item_id']}", "DERIVED_FROM", item["item_id"],
                 prov(item["source_file"],
                      f"Open items table, {item['item_id']} row "
                      f"(trigger_date={item['trigger_date']})"),
                 f"derived: change_event; change event {item['item_id']} is the "
                 f"dated trigger ({item['trigger_date']}) of triage item "
                 f"{item['item_id']}",
                 framework=fw, trigger_date=item["trigger_date"])
        for rid in sorted(item["requirements"]):
            _, row_no, rel, _ = requirements[rid]
            add_edge(f"chg-{item['item_id']}", "AFFECTS", rid,
                     prov(item["source_file"],
                          f"Open items table, {item['item_id']} row (bears on {rid})"),
                     f"derived: change_event_attribution; change event "
                     f"{item['item_id']} (trigger {item['trigger_date']}) bears on "
                     f"requirement {rid} "
                     f"({item['source_file']}, open-items table)",
                     framework=fw, trigger_date=item["trigger_date"])

    # Assessments -> their contradiction-detector findings (1 each).
    mapping_framework = {(row["Control_ID"], row["Req_ID"]): fw
                         for fw, _, _, row in mappings}
    for finding in findings:
        key = (finding["control_id"], finding["req_id"])
        aid = assessment_ids[key]
        fid = finding_ids[(finding["req_id"], finding["control_id"],
                           finding["kind"])]
        rel, row_no = mapping_row_ref[key]
        add_edge(aid, "HAS_FINDING", fid,
                 prov("algorithms/contradiction.py",
                      f"detect_contradictions over mapping row {rel}:{row_no} "
                      f"({finding['row_id']}, {finding['kind']})"),
                 f"derived: contradiction_detector; detector finding "
                 f"{finding['kind']} on mapping row {rel}:{row_no} "
                 f"(Control_ID={finding['control_id']}, "
                 f"Req_ID={finding['req_id']}) — review item, not an error",
                 framework=mapping_framework[key],
                 kind=finding["kind"])

    # ---- deterministic ordering + ids ----------------------------------
    nodes.sort(key=lambda n: n["id"])
    edges.sort(key=lambda e: (e["source"], e["type"], e["target"]))
    for i, edge in enumerate(edges):
        edge["id"] = f"e{i:05d}"
    # move "id" first for readability (dict order is preserved by json sort_keys anyway)
    graph = {
        "nodes": nodes,
        "edges": edges,
        "meta": {
            "graph_version": f"{schema.GRAPH_VERSION}+{build_date}+{source_sha}",
            "version": schema.GRAPH_VERSION,
            "schema_version": schema.SCHEMA_VERSION,
            "build_date": build_date,
            "source_sha256": source_sha,
            "source_files": [rel for _, _, rel in csv_paths(pkg_root)],
            "generator": "graph/build.py (Pass 7, schema v2, stdlib only)",
            "counts": {
                "nodes": len(nodes),
                "edges": len(edges),
                "nodes_by_type": dict(sorted(Counter(n["type"] for n in nodes).items())),
                "edges_by_type": dict(sorted(Counter(e["type"] for e in edges).items())),
            },
        },
    }

    # ---- validate -------------------------------------------------------
    errors = validate(graph)
    orph = find_orphans(graph)
    if orph["orphans"]:
        errors.append(f"orphan nodes (degree 0): {orph['orphans']}")
    if orph["unexpected_mapping_orphans"]:
        errors.append(f"unexpected mapping orphans: {orph['unexpected_mapping_orphans']}")
    if sorted(orph["by_design"]) != sorted(schema.BY_DESIGN_ORPHANS):
        errors.append(f"by-design orphans mismatch: got {sorted(orph['by_design'])}, "
                      f"expected {sorted(schema.BY_DESIGN_ORPHANS)}")
    # Schema v2 structural reconciliation: every assessment has exactly
    # two ASSESSMENT_OF edges (one to its requirement, one to its ISO
    # item); every requirement has exactly one APPLIES_TO edge; every
    # finding has exactly one incoming HAS_FINDING edge; totals match
    # EXPECTED_V2.
    counts = graph["meta"]["counts"]
    if counts["nodes"] != schema.EXPECTED_V2["nodes_total"]:
        errors.append(f"nodes total: got {counts['nodes']}, "
                      f"expected {schema.EXPECTED_V2['nodes_total']}")
    if counts["edges"] != schema.EXPECTED_V2["edges_total"]:
        errors.append(f"edges total: got {counts['edges']}, "
                      f"expected {schema.EXPECTED_V2['edges_total']}")
    for etype, want in schema.EXPECTED_V2["edges_by_type_v2"].items():
        got = counts["edges_by_type"].get(etype, 0)
        if got != want:
            errors.append(f"edges {etype}: got {got}, expected {want}")
    for ntype, want in (("assessment", schema.EXPECTED_V2["assessments"]),
                        ("responsible_party",
                         schema.EXPECTED_V2["responsible_parties"]),
                        ("change_event", schema.EXPECTED_V2["change_events"]),
                        ("finding", schema.EXPECTED_V2["findings"])):
        got = counts["nodes_by_type"].get(ntype, 0)
        if got != want:
            errors.append(f"nodes {ntype}: got {got}, expected {want}")
    assess_of = Counter()
    applies_to = Counter()
    has_finding_in = Counter()
    for edge in edges:
        if edge["type"] == "ASSESSMENT_OF":
            assess_of[edge["source"]] += 1
        elif edge["type"] == "APPLIES_TO":
            applies_to[edge["source"]] += 1
        elif edge["type"] == "HAS_FINDING":
            has_finding_in[edge["target"]] += 1
    for aid in assessment_ids.values():
        if assess_of.get(aid, 0) != 2:
            errors.append(f"assessment {aid}: {assess_of.get(aid, 0)} "
                          "ASSESSMENT_OF edges, expected 2")
    for rid in requirements:
        if applies_to.get(rid, 0) != 1:
            errors.append(f"requirement {rid}: {applies_to.get(rid, 0)} "
                          "APPLIES_TO edges, expected 1")
    for fid in finding_ids.values():
        if has_finding_in.get(fid, 0) != 1:
            errors.append(f"finding {fid}: {has_finding_in.get(fid, 0)} "
                          "incoming HAS_FINDING edges, expected 1")
    if errors:
        raise BuildError("graph validation failed:\n  - " + "\n  - ".join(errors))
    return graph


# --------------------------------------------------------------------- CLI
def main(argv=None):
    import argparse
    parser = argparse.ArgumentParser(
        description="Build the Sindria Nexus crosswalk knowledge graph.")
    parser.add_argument("--pkg-root", default=None,
                        help="package root (default: parent of graph/)")
    parser.add_argument("--out-dir", default=None,
                        help="output directory (default: <pkg-root>/graph)")
    parser.add_argument("--no-export", action="store_true",
                        help="build + validate only, do not write files")
    args = parser.parse_args(argv)
    pkg_root = Path(args.pkg_root) if args.pkg_root else Path(__file__).resolve().parent.parent
    out_dir = Path(args.out_dir) if args.out_dir else pkg_root / "graph"
    try:
        graph = build_graph(pkg_root)
    except BuildError as exc:
        print(f"error: {exc}", file=sys.stderr)
        return 1
    counts = graph["meta"]["counts"]
    print(f"graph version: {graph['meta']['graph_version']}")
    print(f"nodes: {counts['nodes']}  edges: {counts['edges']}")
    print(f"nodes by type: {counts['nodes_by_type']}")
    print(f"edges by type: {counts['edges_by_type']}")
    if args.no_export:
        return 0
    json_path = export_json(graph, out_dir / "graph.json")
    graphml_path = export_graphml(graph, out_dir / "graph.graphml")
    print(f"wrote {json_path}")
    print(f"wrote {graphml_path}")
    return 0


if __name__ == "__main__":
    sys.exit(main())
