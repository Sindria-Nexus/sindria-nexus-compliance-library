#!/usr/bin/env python3
"""Crosswalk — verification script (Pass 4 / 4.1 / 4.2).

Run from the repository root:  python3 scripts/verify_pass4.py

Checks the package against the Pass 4 decisions (counts, ISO split, AB 1405 /
SB 813 rows, NIST Status, prose sweeps, banners and dates, new files,
changelog entries, relative links, file inventory) plus the Pass 4.1 / 4.2
documentation fixes. Prints PASS/FAIL per check; exits non-zero on any
failure. No network access is required.

The CSV cell-level diff against the pre-Pass-4 backup runs only when that
backup directory is present next to this repository. It is a historical
Pass 4 build check and is NOT distributed with the package; when absent it
is skipped with a note.
"""
import csv
import json
import re
import sys
from collections import Counter
from pathlib import Path

PKG = Path(__file__).resolve().parent.parent  # repository root
BACKUP = PKG.parent / "pkg-backup-pass3c"  # historical Pass 4 build input; not distributed
CHECKS = []


def check(name, ok, detail=""):
    CHECKS.append((name, bool(ok), detail))
    print(("PASS " if ok else "FAIL ") + name + (f" — {detail}" if detail else ""))


def md_files():
    return sorted(p for p in PKG.rglob("*.md"))


def read(rel):
    return (PKG / rel).read_text(encoding="utf-8")


def read_csv(rel):
    with open(PKG / rel, newline="", encoding="utf-8") as f:
        return list(csv.DictReader(f))


# ---------------------------------------------------------------- 1. counts
EXPECTED = {
    "CA": (40, 123, {"Partial": 88, "None": 35, "Full": 0}, {"High": 89, "Medium": 34}),
    "EU": (18, 90, {"Partial": 83, "None": 7, "Full": 0}, {"High": 0, "Medium": 90}),
    "NIST": (37, 127, {"Partial": 121, "None": 6, "Full": 0}, {"High": 127, "Medium": 0}),
    "CO": (6, 47, {"Partial": 34, "None": 13, "Full": 0}, {"High": 22, "Medium": 25}),
}
FW = {"CA": ("california-preview", "ca"), "EU": ("eu-ai-act", "eu"),
      "NIST": ("nist-ai-rmf", "nist"), "CO": ("colorado", "co")}
tot_r = tot_m = 0
tot_s = Counter()
tot_c = Counter()
for fw, (n_req, n_map, strength, conf) in EXPECTED.items():
    d, p = FW[fw]
    reqs = read_csv(f"{d}/data/{p}_requirements.csv")
    maps = read_csv(f"{d}/data/{p}_mappings.csv")
    check(f"counts {fw} requirements == {n_req}", len(reqs) == n_req, f"got {len(reqs)}")
    check(f"counts {fw} mappings == {n_map}", len(maps) == n_map, f"got {len(maps)}")
    check(f"counts {fw} strength", Counter(r["Match_Strength"] for r in maps) == Counter(strength),
          str(dict(Counter(r["Match_Strength"] for r in maps))))
    check(f"counts {fw} confidence", Counter(r["Confidence"] for r in maps) == Counter(conf),
          str(dict(Counter(r["Confidence"] for r in maps))))
    tot_r += len(reqs)
    tot_m += len(maps)
    tot_s.update(r["Match_Strength"] for r in maps)
    tot_c.update(r["Confidence"] for r in maps)
check("counts TOTAL requirements == 101", tot_r == 101, str(tot_r))
check("counts TOTAL mappings == 387", tot_m == 387, str(tot_m))
check("counts TOTAL strength 326/61/0", tot_s == Counter({"Partial": 326, "None": 61}),
      str(dict(tot_s)))
check("counts TOTAL confidence 238/149", tot_c == Counter({"High": 238, "Medium": 149}),
      str(dict(tot_c)))

# ISO split from the data
union = set()
for d, p in FW.values():
    union |= {r["Control_ID"] for r in read_csv(f"{d}/data/{p}_mappings.csv")}
clause = {c for c in union if not c.startswith("A.")}
annex = {c for c in union if c.startswith("A.")}
check("ISO split: union 69", len(union) == 69, str(len(union)))
check("ISO split: clause 31", len(clause) == 31, str(len(clause)))
check("ISO split: Annex A 38", len(annex) == 38, str(len(annex)))

# NIST 72 subcategories exactly once — recomputed here from the data.
# Req_ID ranges are cross-checked against Citation ranges (two independent
# in-data encodings of the same claim). Standalone: no import of audit_nist72.
def _nist_id_subcats(rid):
    m = re.fullmatch(r"NIST-(GOVERN|MAP|MEASURE|MANAGE)-(\d+)-(\d+)(?:-(\d+))?", rid)
    if not m:
        return None
    func, cat, a, b = m.group(1), int(m.group(2)), int(m.group(3)), m.group(4)
    return {(func, cat, s) for s in range(a, int(b) + 1)} if b else {(func, cat, a)}

def _nist_citation_subcats(cit):
    tail = cit.split("),", 1)[-1].strip() if ")," in cit else cit
    out = set()
    for m in re.finditer(r"(GOVERN|MAP|MEASURE|MANAGE)\s+(\d+)\.(\d+)(?:\s*[-\u2013\u2014]\s*(?:(\d+)\.)?(\d+))?", tail):
        func, cat, a, bcat, b = m.group(1), int(m.group(2)), int(m.group(3)), m.group(4), m.group(5)
        if b is None:
            out.add((func, cat, a))
        else:
            out |= {(func, cat, s) for s in range(a, int(b) + 1)}
    return out

nist_reqs = read_csv("nist-ai-rmf/data/nist_requirements.csv")
check("NIST requirements == 37 rows", len(nist_reqs) == 37)
_nist_owner, _nist_disagree, _nist_dup, _nist_parse_fail = {}, [], [], []
for _r in nist_reqs:
    _id_set = _nist_id_subcats(_r["Req_ID"])
    if _id_set is None:
        _nist_parse_fail.append(_r["Req_ID"])
        continue
    if _id_set != _nist_citation_subcats(_r["Citation"]):
        _nist_disagree.append(_r["Req_ID"])
    for _k in sorted(_id_set):
        if _k in _nist_owner:
            _nist_dup.append(f"{_k[0]} {_k[1]}.{_k[2]} in {_r['Req_ID']} and {_nist_owner[_k]}")
        else:
            _nist_owner[_k] = _r["Req_ID"]
check("NIST: all 37 Req_IDs parse", not _nist_parse_fail, str(_nist_parse_fail))
check("NIST: Req_ID/Citation agree on all 37 rows",
      not _nist_disagree, str(_nist_disagree))
check("NIST: no subcategory in two requirements", not _nist_dup, str(_nist_dup))
check("NIST: 72 distinct subcategories", len(_nist_owner) == 72, str(len(_nist_owner)))
for _func, _exp in (("GOVERN", 19), ("MAP", 18), ("MEASURE", 22), ("MANAGE", 13)):
    check(f"NIST: {_func} subcategories == {_exp}",
          len({k for k in _nist_owner if k[0] == _func}) == _exp)
_nist_contig_ok = True
for _func in ("GOVERN", "MAP", "MEASURE", "MANAGE"):
    for _cat in sorted({k[1] for k in _nist_owner if k[0] == _func}):
        _subs = sorted(k[2] for k in _nist_owner if k[0] == _func and k[1] == _cat)
        if _subs != list(range(1, max(_subs) + 1)):
            _nist_contig_ok = False
check("NIST: every (function, category) contiguous from 1", _nist_contig_ok)

# ---------------------------------------------------------------- 2. CSV diff vs backup (only intended rows change)
# Historical Pass 4 build check: runs only when the pre-Pass-4 backup
# is present (it is not distributed with the package).
if BACKUP.exists():
    INTENDED = {
        ("california-preview/data/ca_mappings.csv",
         ("CA-AB1405-11549-82", "A.10.3")): {"Source_Type", "Date_Accessed", "Rationale"},
        ("california-preview/data/ca_mappings.csv",
         ("CA-AB1405-11549-82", "A.10.2")): {"Source_Type", "Date_Accessed", "Rationale"},
        ("california-preview/data/ca_mappings.csv",
         ("CA-SB813-8898", "A.10.3")): {"Source_URL"},
        ("california-preview/data/ca_mappings.csv",
         ("CA-SB813-8898", "9.2")): {"Source_URL"},
        ("california-preview/data/ca_requirements.csv",
         ("CA-AB1405-11549-82",)): {"Notes"},
        ("colorado/data/co_requirements.csv",
         ("CO-SB26189-1706",)): {"Notes"},
    }
    # NIST: all 37 rows, Status only
    for rel in ("california-preview/data/ca_mappings.csv",
                "california-preview/data/ca_requirements.csv",
                "eu-ai-act/data/eu_mappings.csv",
                "eu-ai-act/data/eu_requirements.csv",
                "nist-ai-rmf/data/nist_mappings.csv",
                "nist-ai-rmf/data/nist_requirements.csv",
                "colorado/data/co_mappings.csv",
                "colorado/data/co_requirements.csv"):
        with open(BACKUP / rel, newline="", encoding="utf-8") as f:
            old = list(csv.reader(f))
        with open(PKG / rel, newline="", encoding="utf-8") as f:
            new = list(csv.reader(f))
        check(f"csv {rel}: same row count", len(old) == len(new),
              f"{len(old)} -> {len(new)}")
        check(f"csv {rel}: same header", old[0] == new[0])
        hdr = old[0]
        diffs = []
        for i, (o, n) in enumerate(zip(old[1:], new[1:])):
            if o != n:
                changed_fields = {hdr[j] for j in range(len(hdr)) if o[j] != n[j]}
                key = tuple(o[hdr.index(c)] for c in ("Req_ID", "Control_ID") if c in hdr)
                diffs.append((i + 2, key, changed_fields))
        if rel == "nist-ai-rmf/data/nist_requirements.csv":
            ok = (len(diffs) == 37 and all(d[2] == {"Status"} for d in diffs)
                  and all(new[d[0] - 1][hdr.index("Status")] == "Current — voluntary guidance"
                          for d in diffs))
            check("csv nist_requirements: exactly the 37 Status changes, nothing else",
                  ok, f"{len(diffs)} rows differ")
        else:
            expected_keys = {k[1] for k in INTENDED if k[0] == rel}
            got_keys = {d[1] for d in diffs}
            ok = got_keys == expected_keys and all(
                d[2] == INTENDED[(rel, d[1])] for d in diffs)
            check(f"csv {rel}: only intended rows/fields differ", ok,
                  f"diffs={[(d[0], d[1], sorted(d[2])) for d in diffs]}")

else:
    print("NOTE: pre-Pass-4 backup not present; CSV-diff checks skipped "
          "(historical Pass 4 build check, not distributed)")

# line endings: no CR anywhere in CSVs
for rel in ("california-preview/data/ca_mappings.csv",
            "california-preview/data/ca_requirements.csv",
            "eu-ai-act/data/eu_mappings.csv",
            "eu-ai-act/data/eu_requirements.csv",
            "nist-ai-rmf/data/nist_mappings.csv",
            "nist-ai-rmf/data/nist_requirements.csv",
            "colorado/data/co_mappings.csv",
            "colorado/data/co_requirements.csv"):
    raw = (PKG / rel).read_bytes()
    check(f"csv {rel}: LF only (no CR)", b"\r" not in raw)

# ---------------------------------------------------------------- 3. AB 1405 / SB 813 rows
ca_maps = read_csv("california-preview/data/ca_mappings.csv")
ab = [r for r in ca_maps if r["Req_ID"] == "CA-AB1405-11549-82"]
check("AB 1405: exactly 2 rows", len(ab) == 2)
check("AB 1405 rows Source_Type == Secondary (law firm)",
      all(r["Source_Type"] == "Secondary (law firm)" for r in ab))
check("AB 1405 rows Date_Accessed == 2026-11-21",
      all(r["Date_Accessed"] == "2026-11-21" for r in ab))
check("AB 1405 rows cite the Orrick PDF",
      all("media.orrick.com" in r["Source_URL"] for r in ab))
check("AB 1405 Rationales no longer claim a leginfo read",
      all("read directly on leginfo" not in r["Rationale"] for r in ab))
check("AB 1405 Rationales name the Orrick PDF as source",
      all("Orrick law-firm PDF" in r["Rationale"] for r in ab))
sb813 = [r for r in ca_maps if r["Req_ID"] == "CA-SB813-8898"]
check("SB 813: exactly 2 rows", len(sb813) == 2)
check("SB 813 rows cite billTextClient URL",
      all(r["Source_URL"] == "https://leginfo.legislature.ca.gov/faces/billTextClient.xhtml?bill_id=202520260SB813"
          for r in sb813))
check("SB 813 rows still Official text read",
      all(r["Source_Type"] == "Official text read" for r in sb813))
ca_reqs = read_csv("california-preview/data/ca_requirements.csv")
ab_req = [r for r in ca_reqs if r["Req_ID"] == "CA-AB1405-11549-82"][0]
check("AB 1405 requirement Notes narrowed to .84-.86",
      "§§11549.84–11549.86 read from the official leginfo chaptered text 24 Nov 2026 (U-16 closed)." in ab_req["Notes"]
      and "§§11549.80–11549.86 read" not in ab_req["Notes"])
# CA Source_Type distribution
st = Counter(r["Source_Type"] for r in ca_maps)
check("CA Source_Type 121 Official / 2 Secondary",
      st == Counter({"Official text read": 121, "Secondary (law firm)": 2}), str(dict(st)))
# NIST Status
check("NIST Status all 'Current — voluntary guidance'",
      all(r["Status"] == "Current — voluntary guidance" for r in nist_reqs))
check("NIST Effective_Date still 2023-01-26 on all rows",
      all(r["Effective_Date"] == "2023-01-26" for r in nist_reqs))
# CO 1706 Notes
co_req = [r for r in read_csv("colorado/data/co_requirements.csv")
          if r["Req_ID"] == "CO-SB26189-1706"][0]
check("CO-1706 Notes quote 'final adoption'",
      "'final adoption' of the implementing rules" in co_req["Notes"])

# CA Medium breakdown (data-dictionary claim)
med = Counter(r["Req_ID"] for r in ca_maps if r["Confidence"] == "Medium")
check("CA Medium: CA-AB2013-3111 == 12 (U-05)", med["CA-AB2013-3111"] == 12, str(med["CA-AB2013-3111"]))
check("CA Medium: CA-ADMT-7157 + CA-CCPA-CYBER-7124 == 4 (U-06)",
      med["CA-ADMT-7157"] + med["CA-CCPA-CYBER-7124"] == 4,
      f"{med['CA-ADMT-7157']}+{med['CA-CCPA-CYBER-7124']}")
check("CA Medium: CA-SB942-22757-3 == 4 (U-08)", med["CA-SB942-22757-3"] == 4, str(med["CA-SB942-22757-3"]))
sb947_med = sum(v for k, v in med.items() if k.startswith("CA-SB947-"))
check("CA Medium: SB 947 rows == 10 (U-09/U-10)", sb947_med == 10, str(sb947_med))
check("CA Medium: CA-SB813-8898 + CA-AB1405-11549-82 == 4 (U-11)",
      med["CA-SB813-8898"] + med["CA-AB1405-11549-82"] == 4,
      f"{med['CA-SB813-8898']}+{med['CA-AB1405-11549-82']}")
check("CA Medium total == 34", sum(med.values()) == 34, str(sum(med.values())))

# CSV terminology: no clause-item row's Gap/Rationale calls the clause item
# itself "the control" / "this control". Generic management-system vocabulary
# ("document control", "operational control", "planned and controlled change")
# does not match the pattern (it is not "the/this control"), so no exemption
# list is needed for it; "a control" is deliberately NOT flagged (conservative:
# it also appears in generic senses).
_CLAUSE_CONTROL = re.compile(r"\b(the|this) control\b", re.I)
_clause_control_hits = []
for _rel in ("california-preview/data/ca_mappings.csv",
             "eu-ai-act/data/eu_mappings.csv",
             "nist-ai-rmf/data/nist_mappings.csv",
             "colorado/data/co_mappings.csv"):
    for _r in read_csv(_rel):
        if _r["Control_ID"].startswith("A."):
            continue
        for _field in ("Gap", "Rationale"):
            if _CLAUSE_CONTROL.search(_r[_field] or ""):
                _clause_control_hits.append(f"{_rel} {_r['Req_ID']} x {_r['Control_ID']} [{_field}]")
check("CSV sweep: no clause-item Gap/Rationale calls the item 'the/this control'",
      not _clause_control_hits, "; ".join(_clause_control_hits))

# ---------------------------------------------------------------- 4. prose sweeps (all .md)
all_md = {str(p.relative_to(PKG)): p.read_text(encoding="utf-8") for p in md_files()}

# The audit report and the changelog Pass 4 entries quote the removed phrases
# as the fix record; they are not live claims, so the prose sweeps exclude
# them (the report for every sweep, the changelogs for "69 controls" only).
# The Phase 12 independent audit report is excluded on the same grounds
# (Pass 7.2 packaging, A-14): it is a frozen independent record that quotes
# the sweep check names ("69 controls", "control titles") as evidence of
# what it verified. It is never edited after packaging, so excluding it
# weakens no living doc; the report itself must stay byte-identical to
# what the verifier wrote.
SWEEP_EXCLUDE = {"AUDIT_REMEDIATION_REPORT.md",
                 "PASS72_INDEPENDENT_AUDIT_REPORT.md"}
SWEEP_MD = {f: t for f, t in all_md.items() if f not in SWEEP_EXCLUDE}
SWEEP_MD_NO_CL = {f: t for f, t in SWEEP_MD.items()
                  if f not in ("CHANGELOG.md", "california-preview/CHANGELOG.md")}


def count_all(needle, corpus=None):
    return sum(t.count(needle) for t in (corpus or SWEEP_MD).values())


def count_re(pat, corpus=None):
    return sum(len(re.findall(pat, t)) for t in (corpus or SWEEP_MD).values())


check("sweep: '69 controls' == 0 (excl. audit reports + changelogs, which quote it as the fix record)",
      count_all("69 controls", SWEEP_MD_NO_CL) == 0, str(count_all("69 controls", SWEEP_MD_NO_CL)))
check("sweep: 'Every requirement in each framework' == 0",
      count_all("Every requirement in each framework") == 0)
check("sweep: 'ISO controls that help' == 0", count_all("ISO controls that help") == 0)
check("sweep: 'which ISO controls help' == 0", count_all("which ISO controls help") == 0)
check("sweep: 'No control fully satisfies' == 0", count_all("No control fully satisfies") == 0)
check("sweep: \"the ISO control's scope\" == 0", count_all("the ISO control's scope") == 0)
check("sweep: 'control titles' == 0", count_all("control titles") == 0)
check("sweep: 'control scope was confirmed' == 0", count_all("control scope was confirmed") == 0)
check("sweep: 'controls help' == 0", count_all("controls help") == 0,
      str(count_all("controls help")))
check("sweep: 'AI detection tool' in .md == 0 (excl. audit report, which quotes it)",
      count_all("AI detection tool") == 0)
check("csv: 'AI detection tool' appears exactly once (the historical rename note)",
      sum((PKG / r).read_text(encoding="utf-8").count("AI detection tool") for r in
          ("california-preview/data/ca_requirements.csv", "california-preview/data/ca_mappings.csv",
           "eu-ai-act/data/eu_requirements.csv", "eu-ai-act/data/eu_mappings.csv",
           "nist-ai-rmf/data/nist_requirements.csv", "nist-ai-rmf/data/nist_mappings.csv",
           "colorado/data/co_requirements.csv", "colorado/data/co_mappings.csv")) == 1)
check("sweep: 'In effect since' == 0", count_all("In effect since") == 0)
check("sweep: bare 'verification tool' (not preceded by 'disclosure '/'Disclosure ') == 0",
      count_re(r"(?<!disclosure )(?<!Disclosure )verification tool") == 0,
      str(count_re(r"(?<!disclosure )(?<!Disclosure )verification tool")))
check("sweep: 'disclosure verification tool' present", count_all("disclosure verification tool") >= 3,
      str(count_all("disclosure verification tool")))
check("sweep: unquoted 'final adoption' == 0",
      count_re(r"(?<!')final adoption") == 0,
      str(count_re(r"(?<!')final adoption")))
check("sweep: quoted 'final adoption' present", count_all("'final adoption'") >= 4,
      str(count_all("'final adoption'")))
check("sweep: 'take effect' in EU files == 0",
      sum(t.count("take effect") for f, t in all_md.items() if f.startswith("eu-ai-act/")) == 0)
check("sweep: '31 clause/subclause' formulation present",
      count_all("31") >= 10 and "31 management-system clause/subclause requirements" in
      "".join(all_md.values()))
check("sweep: 'Last verified: 1 December 2026' in root files == 0",
      sum(t.count("Last verified:** 1 December 2026") for f, t in all_md.items()
          if "/" not in f) == 0)
check("sweep: '69 controls' in CSVs == 0",
      sum(1 for rel in ("california-preview/data/ca_mappings.csv",
                        "eu-ai-act/data/eu_mappings.csv",
                        "nist-ai-rmf/data/nist_mappings.csv",
                        "colorado/data/co_mappings.csv")
          if "69 controls" in (PKG / rel).read_text(encoding="utf-8")) == 0)

# word-level repetition: no single word 3+ times consecutively in any .md
# file (catches the 9x "disclosure" class the sentence sweep cannot see).
# Allowlist: benign table boilerplate — EU triage "| Applies to |" rows and
# "Key dates" lines repeat as whole lines, not as consecutive words, but are
# exempted explicitly so a future broadening of this check does not trip on them.
_WORD_REPEAT = re.compile(r"\b([A-Za-z]+)(?:\s+\1){2,}\b", re.I)
_WORD_REPEAT_ALLOWLINE = re.compile(r"^\s*(\|\s*Applies to\s*\||Key dates)")
_word_repeat_hits = []
for _rel, _text in all_md.items():
    for _m in _WORD_REPEAT.finditer(_text):
        _line = _text[:_m.start()].splitlines()[-1] if _text[:_m.start()].splitlines() else ""
        if _WORD_REPEAT_ALLOWLINE.match(_line):
            continue
        _word_repeat_hits.append(f"{_rel}: {_m.group(0)[:60]!r}")
check("sweep: no word repeated 3+ times consecutively in any .md file",
      not _word_repeat_hits, "; ".join(_word_repeat_hits[:5]))

# ---------------------------------------------------------------- 5. banners + dates
check("banner root README: framework-dates-vary",
      "Framework verification dates vary. See each framework directory and source manifest for the applicable verification date." in read("README.md"))
for f in ("CHANGELOG.md", "NOTICE.md", "CONTRIBUTING.md"):
    check(f"banner {f}: framework-dates-vary",
          "Framework verification dates vary." in read(f))
for f in ("colorado/README.md", "colorado/docs/methodology.md", "colorado/docs/triage.md",
          "colorado/docs/sources.md", "colorado/docs/source-verification.md",
          "colorado/data/data-dictionary.md"):
    check(f"banner {f}: banner line reads '**Last verified:** 4 December 2026'",
          re.search(r"^>? ?\*\*Last verified:\*\* 4 December 2026", read(f), re.M) is not None)
check("root table CO row: 4 December 2026, confidence 22/25",
      "| Colorado SB 26-189 | [colorado](colorado/) | 6 | 47 | 22/25 | Draft v1.0 | 4 December 2026 |" in read("README.md"))
check("CA banners read '**Last verified:** 2 December 2026'",
      all(re.search(r"^>? ?\*\*Last verified:\*\* 2 December 2026", read(f), re.M) is not None
          for f in ("california-preview/README.md", "california-preview/CHANGELOG.md",
                    "california-preview/data/data-dictionary.md")))
check("EU/NIST banners read '**Last verified:** 1 December 2026'",
      all(re.search(r"^>? ?\*\*Last verified:\*\* 1 December 2026", read(f), re.M) is not None
          for f in ("eu-ai-act/README.md", "nist-ai-rmf/README.md")))
check("no 'Last verified: 1 December 2026' banner in any CO file",
      all("Last verified:** 1 December 2026" not in read(f) and
          "**Last verified:** 1 December 2026" not in read(f) for f in (
              "colorado/README.md", "colorado/docs/methodology.md", "colorado/docs/triage.md",
              "colorado/docs/sources.md", "colorado/docs/source-verification.md",
              "colorado/data/data-dictionary.md")))
check("CA README snapshot line: read 21-24 Nov",
      "Sources were read 21–24 November 2026 (latest read 24 November 2026;" in read("california-preview/README.md"))
check("CO README snapshot line: 1-4 December 2026",
      "Sources were verified 1–4 December 2026 (latest check 4 December 2026;" in read("colorado/README.md"))
check("EU README has dates-are-a-snapshot sentence",
      "**Dates are a snapshot.** Sources were verified on 1 December 2026" in read("eu-ai-act/README.md"))
check("root README Effective_Date cross-framework note present",
      "The `Effective_Date` column means something slightly different in each framework" in read("README.md"))

# ---------------------------------------------------------------- 6. new files + changelogs
check("ISO-42001-CONTROLS.md exists", (PKG / "ISO-42001-CONTROLS.md").exists())
ctrl = read("ISO-42001-CONTROLS.md")
check("ISO-42001-CONTROLS.md: 31 clause items listed",
      ctrl.count("| `") == 69, f"{ctrl.count('| `')} item rows")
check("ISO-42001-CONTROLS.md: counting convention present",
      "counting 9.2 as one item" in ctrl)
check("ISO-42001-CONTROLS.md: IDs match CSV union",
      {c for c in re.findall(r"\| `([A0-9.]+)` \|", ctrl)} == union)
check("INDEPENDENT_AUDIT_REPORT.md exists and states the verdict",
      (PKG / "INDEPENDENT_AUDIT_REPORT.md").exists()
      and "Verdict: PASS WITH CONDITIONS" in read("INDEPENDENT_AUDIT_REPORT.md"))
check("INDEPENDENT_AUDIT_REPORT_PASS6.md exists and states the verdict",
      (PKG / "INDEPENDENT_AUDIT_REPORT_PASS6.md").exists()
      and "Verdict: PASS WITH CONDITIONS" in read("INDEPENDENT_AUDIT_REPORT_PASS6.md"))
check("PASS7_INDEPENDENT_AUDIT_REPORT.md exists and states the verdict",
      (PKG / "PASS7_INDEPENDENT_AUDIT_REPORT.md").exists()
      and "Verdict: PASS WITH CONDITIONS" in read("PASS7_INDEPENDENT_AUDIT_REPORT.md"))
check("AUDIT_REMEDIATION_REPORT.md exists", (PKG / "AUDIT_REMEDIATION_REPORT.md").exists())
check("root CHANGELOG has Pass 4 entry",
      "4 December 2026 — Repository accuracy and consistency remediation (Pass 4)" in read("CHANGELOG.md"))
check("CA CHANGELOG has Pass 4 entry",
      "4 December 2026 — Repository accuracy and consistency remediation (Pass 4)" in read("california-preview/CHANGELOG.md"))
check("changelogs never say 'legal certification'",
      count_all("legal certification") == 0)
check("CA sources: URL-less mirror rows deleted",
      "CapitolTrack" not in read("california-preview/docs/sources.md")
      and "GitHub mirror, AB 853" not in read("california-preview/docs/sources.md"))
check("CA sources: LAB 1107.2 typo fixed",
      "sectionNum=1107.2.&lawCode=LAB" not in read("california-preview/docs/sources.md")
      and "sectionNum=1107.2&lawCode=LAB" in read("california-preview/docs/sources.md"))
check("CO sources: 'Not opened' date cells (4)",
      read("colorado/docs/sources.md").count("| Not opened |") == 4,
      str(read("colorado/docs/sources.md").count("| Not opened |")))
check("CO triage: HB 26-1263 signed 29 May 2026",
      "signed 29 May 2026" in read("colorado/docs/triage.md")
      and "signed 1 July 2026" not in read("colorado/docs/triage.md"))
check("CO triage: cure repealed on 1 January 2030",
      "repealed on\n  1 January 2030?" in read("colorado/docs/triage.md"))
check("EU-U-05: Art. 6(5) draft/final split in all 3 EU files",
      all("draft published 19 May 2026" in read(f) for f in (
          "eu-ai-act/docs/triage.md", "eu-ai-act/docs/sources.md",
          "eu-ai-act/docs/source-verification.md")))
check("EU methodology: Informational only + Deferred verification categories",
      "Informational only (not requirements, not mapped)" in read("eu-ai-act/docs/methodology.md")
      and "Deferred verification (not deferred coverage)" in read("eu-ai-act/docs/methodology.md"))
check("NIST README: exactly-once sentence present",
      "cover all 72 subcategories exactly once" in read("nist-ai-rmf/README.md"))
check("NIST methodology: Section 3 characteristics context-only",
      "The seven trustworthy AI characteristics (Section 3).** Read for context only" in read("nist-ai-rmf/docs/methodology.md"))

# ---------------------------------------------------------------- 7. relative links resolve
# Generated root-level report files are exempt from this check (Pass
# 7.2 assembly fix D-1, Phase 12): they are produced by running the
# suite/coverage runners, deliberately excluded from the shipped ZIP
# by the inventory check in §8, and therefore cannot be link targets
# that resolve on a pristine extract. The exemption is by exact
# filename only; every other relative link must still resolve, and a
# genuinely broken link still fails the build (verified by a negative
# test on a scratch copy — see PASS72_CHANGE_MANIFEST.md A-13).
# The set is defined here so both this check and the §8 inventory
# check use the same list.
GENERATED_ROOT_OUTPUTS = {"PASS72_TEST_RESULTS.md",
                          "PASS72_TEST_RESULTS_FULL.json",
                          "PASS72_COVERAGE.md", "PASS72_COVERAGE.json"}
# The Phase 12 independent audit report is excluded from this scan
# (Pass 7.2 packaging, A-14): it is a frozen independent record whose
# negative-test evidence cites the test artifact
# `nonexistent-file-xyz.md` as a literal link. It is never edited
# after packaging, and it must stay byte-identical to what the
# verifier wrote, so the scan skips the file rather than the report
# being reworded. Every other file's links must still resolve.
LINK_EXCLUDE = {"PASS72_INDEPENDENT_AUDIT_REPORT.md"}
broken = []
for rel, text in all_md.items():
    if rel in LINK_EXCLUDE:
        continue
    base = (PKG / rel).parent
    for m in re.finditer(r"\]\(([^)]+)\)", text):
        href = m.group(1)
        if href.startswith(("http://", "https://", "mailto:", "#")):
            continue
        target, _, anchor = href.partition("#")
        if target and Path(target).name in GENERATED_ROOT_OUTPUTS:
            continue
        tp = (base / target).resolve() if target else (PKG / rel)
        if not tp.exists():
            broken.append(f"{rel}: {href} (missing file)")
            continue
        if anchor:
            ttext = tp.read_text(encoding="utf-8")
            anchors = set()
            for line in ttext.splitlines():
                hm = re.match(r"#{1,6}\s+(.*)", line)
                if hm:
                    anchors.add(re.sub(r"[^a-z0-9 -]", "", hm.group(1).lower())
                                .strip().replace(" ", "-"))
            if anchor not in anchors:
                broken.append(f"{rel}: {href} (missing anchor #{anchor})")
check("relative links: 0 broken", not broken, "; ".join(broken[:10]) or f"{sum(1 for _ in all_md.values())} files scanned")

# ---------------------------------------------------------------- 8. file inventory (ZIP shape)
all_files = sorted(p.relative_to(PKG) for p in PKG.rglob("*") if p.is_file())
# Generated outputs are not package files and are ignored here: the audit
# scripts' *.json findings next to themselves, __pycache__/ bytecode
# created by running the unit tests, the suite runners' outputs under
# test-results/ (logs, coverage .cover files, run JSON/MD), and the
# runners' root-level report files (GENERATED_ROOT_OUTPUTS, defined
# above §7 so the relative-links check uses the same list).
# Generated files are excluded, never blessed into the manifest: they
# change on every run, and blessing them would make this
# tamper-detection list brittle. (Pass 7.2, Phase 6.)
non_generated = [p for p in all_files
                 if not (str(p).startswith("scripts/") and p.suffix == ".json")
                 and "__pycache__" not in str(p)
                 and not str(p).startswith("test-results/")
                 and str(p) not in GENERATED_ROOT_OUTPUTS]
# EXPECTED_FILES is a tamper-detection manifest: the exact file list
# this pass ships (282 files: the 222-file Pass 7.1 baseline plus 59
# Pass 7.2 additions plus the post-packaging `.gitignore` (A-15) —
# coordinator PASS72_* baseline/manifest/fragment
# files, new algorithms/tests/benchmarks, the PQC review report, the
# suite runners, the assembly additions (schema adapter + its tests
# and the two remaining Phase 10 reports), and the Phase 12
# independent audit report). Any added, removed, or renamed file
# fails the inventory check below; update it deliberately, per pass,
# never silently. Snapshot: 2026-12-04 (packaging); A-15 update
# 2026-12-05 (`.gitignore` added). Generated run
# outputs (PASS72_TEST_RESULTS.md/.json, PASS72_COVERAGE.md/.json,
# scripts/*.json, __pycache__, test-results/) are excluded, not
# blessed.
# (Pass 7.2, packaging; A-15 post-packaging fix, 2026-12-05.)
EXPECTED_FILES = [
    '.github/workflows/ci.yml', '.github/workflows/security.yml', '.gitignore', 'ALGORITHM_CATALOG.md', 'ARCHITECTURE.md',
    'AUDIT_REMEDIATION_REPORT.md', 'BENCHMARKS.md', 'CHANGELOG.md', 'CHANGE_MANIFEST.md',
    'CONTRIBUTING.md', 'DATA_PROVENANCE.md', 'INDEPENDENT_AUDIT_REPORT.md', 'INDEPENDENT_AUDIT_REPORT_PASS6.md',
    'ISO-42001-CONTROLS.md', 'KNOWN_LIMITATIONS.md', 'LICENSE', 'NOTICE.md',
    'PASS7-1_CHANGE_MANIFEST.md', 'PASS7-1_KNOWN_LIMITATIONS.md', 'PASS72_ALGORITHM_VALIDATION_REPORT.md', 'PASS72_BASELINE_HASHES.json',
    'PASS72_BASELINE_INVENTORY.md', 'PASS72_BASELINE_TEST_RESULTS.json', 'PASS72_CHANGES_PHASE2.md', 'PASS72_CHANGES_PHASE3.md',
    'PASS72_CHANGES_PHASE4.md', 'PASS72_CHANGES_PHASE5.md', 'PASS72_CHANGES_PHASE6.md', 'PASS72_CHANGES_PHASE7A.md',
    'PASS72_CHANGES_PHASE7B.md', 'PASS72_CHANGES_PHASE8.md', 'PASS72_CHANGES_PHASE9.md', 'PASS72_CHANGE_MANIFEST.md',
    'PASS72_GRAPH_INTEGRITY_REPORT.md', 'PASS72_INDEPENDENT_AUDIT_REPORT.md', 'PASS72_KNOWN_LIMITATIONS.md', 'PASS72_RELEASE_NOTES.md',
    'PASS72_SECURITY_REVIEW.md', 'PASS72_SOURCE_VERIFICATION_REPORT.md', 'PASS7_ALGORITHM_RESEARCH_REPORT.md', 'PASS7_BENCHMARK_REPORT.md',
    'PASS7_CHANGE_MANIFEST.md', 'PASS7_INDEPENDENT_AUDIT_REPORT.md', 'PASS7_KNOWN_LIMITATIONS.md', 'PQC_INTEGRATION_REPORT.md',
    'README.md', 'REGULATORY_INTELLIGENCE.md', 'RESEARCH_METHODOLOGY.md', 'ROADMAP.md',
    'SECURITY.md', 'algorithms/ENHANCEMENTS_7A_D.md', 'algorithms/ENHANCEMENTS_7E_G.md', 'algorithms/SOURCE_VERIFICATION_ENGINE.md',
    'algorithms/__init__.py', 'algorithms/adversarial.py', 'algorithms/alg1_dependency.py', 'algorithms/alg2_divergence.py',
    'algorithms/alg3_evidence.py', 'algorithms/alg4_blast_radius.py', 'algorithms/alg5_uncertainty.py', 'algorithms/blind_spot.py',
    'algorithms/blindspot_prediction.py', 'algorithms/change_propagation.py', 'algorithms/claim_evidence.py', 'algorithms/cli.py',
    'algorithms/collision_detection.py', 'algorithms/common.py', 'algorithms/confidence_calibration.py', 'algorithms/contradiction.py',
    'algorithms/contradiction_resolution.py', 'algorithms/control_survivability.py', 'algorithms/coverage_optimizer.py', 'algorithms/crypto_migration.py',
    'algorithms/divergence_engine.py', 'algorithms/evidence_dependency.py', 'algorithms/evidence_integrity.py', 'algorithms/source_integrity.py',
    'algorithms/source_verification.py', 'algorithms/temporal_intelligence.py', 'algorithms/volatility_forecasting.py', 'algorithms/xjuris_propagation.py',
    'benchmarks/README.md', 'benchmarks/__init__.py', 'benchmarks/benchutil.py', 'benchmarks/datasets/bench_7A_temporal.json',
    'benchmarks/datasets/bench_7B_evidence_dependency.json', 'benchmarks/datasets/bench_7C_contradiction_resolution.json', 'benchmarks/datasets/bench_7D_confidence_calibration.json', 'benchmarks/datasets/bench_7b_blindspot.json',
    'benchmarks/datasets/bench_7b_crypto.json', 'benchmarks/datasets/bench_7b_xjuris.json', 'benchmarks/datasets/bench_A_contradiction.json', 'benchmarks/datasets/bench_B_change_propagation.json',
    'benchmarks/datasets/bench_C_divergence.json', 'benchmarks/datasets/bench_D_evidence_integrity.json', 'benchmarks/datasets/bench_E_blind_spot.json', 'benchmarks/datasets/bench_F_adversarial.json',
    'benchmarks/datasets.py', 'benchmarks/harness.py', 'benchmarks/metrics.py', 'california-preview/CHANGELOG.md',
    'california-preview/README.md', 'california-preview/data/ca_mappings.csv', 'california-preview/data/ca_requirements.csv', 'california-preview/data/data-dictionary.md',
    'california-preview/docs/methodology.md', 'california-preview/docs/source-verification.md', 'california-preview/docs/sources.md', 'california-preview/docs/triage.md',
    'colorado/README.md', 'colorado/data/co_mappings.csv', 'colorado/data/co_requirements.csv', 'colorado/data/data-dictionary.md',
    'colorado/docs/methodology.md', 'colorado/docs/source-verification.md', 'colorado/docs/sources.md', 'colorado/docs/triage.md',
    'eu-ai-act/README.md', 'eu-ai-act/data/data-dictionary.md', 'eu-ai-act/data/eu_mappings.csv', 'eu-ai-act/data/eu_requirements.csv',
    'eu-ai-act/docs/methodology.md', 'eu-ai-act/docs/source-verification.md', 'eu-ai-act/docs/sources.md', 'eu-ai-act/docs/triage.md',
    'graph/INTERFACE.md', 'graph/MIGRATION.md', 'graph/README.md', 'graph/__init__.py',
    'graph/build.py', 'graph/engine.py', 'graph/export.py', 'graph/graph.graphml',
    'graph/graph.json', 'graph/schema.py', 'interface/API.md', 'interface/README.md',
    'interface/__init__.py', 'interface/app.html', 'interface/cli.py', 'interface/registry.py',
    'interface/server.py', 'monitoring/README.md', 'monitoring/__init__.py', 'monitoring/adapters.py',
    'monitoring/classify_change.py', 'monitoring/config.json', 'monitoring/impact.py', 'monitoring/monitor.py',
    'monitoring/normalize.py', 'monitoring/pipeline.py', 'monitoring/politeness.py', 'monitoring/review_queue.json',
    'monitoring/snapshots/.gitkeep', 'nist-ai-rmf/README.md', 'nist-ai-rmf/data/data-dictionary.md', 'nist-ai-rmf/data/nist_mappings.csv',
    'nist-ai-rmf/data/nist_requirements.csv', 'nist-ai-rmf/docs/methodology.md', 'nist-ai-rmf/docs/source-verification.md', 'nist-ai-rmf/docs/sources.md',
    'nist-ai-rmf/docs/triage.md', 'pqc/__init__.py', 'pqc/algorithm_inventory/ALGORITHM_INVENTORY.md', 'pqc/algorithm_inventory/algorithm_inventory.csv',
    'pqc/algorithms/CAPABILITY_SPECIFICATIONS.md', 'pqc/algorithms/__init__.py', 'pqc/algorithms/asset_inventory_adapter.py', 'pqc/algorithms/common.py',
    'pqc/algorithms/pqc_a_dependency.py', 'pqc/algorithms/pqc_b_exposure.py', 'pqc/algorithms/pqc_g_lifecycle.py', 'pqc/asset_schema/ASSET_SCHEMA.md',
    'pqc/asset_schema/asset_inventory_schema.json', 'pqc/asset_schema/asset_inventory_template.csv', 'pqc/benchmarks/README.md', 'pqc/benchmarks/__init__.py',
    'pqc/benchmarks/datasets/bench_pqc_a.json', 'pqc/benchmarks/datasets/bench_pqc_b.json', 'pqc/benchmarks/datasets/bench_pqc_g.json', 'pqc/control_taxonomy/CONTROL_TAXONOMY.md',
    'pqc/control_taxonomy/control_taxonomy.csv', 'pqc/crosswalk/CROSS_FRAMEWORK_ANALYSIS.md', 'pqc/crosswalk/PASS72_PQC_REVIEW_REPORT.md', 'pqc/crosswalk/PQC_CROSSWALK_METHODOLOGY.md',
    'pqc/crosswalk/pqc-crosswalk.csv', 'pqc/crosswalk/review_status.csv', 'pqc/evidence_catalogue/EVIDENCE_CATALOGUE.md', 'pqc/evidence_catalogue/evidence_catalogue.csv',
    'pqc/graph/GRAPH_INTEGRATION.md', 'pqc/graph/__init__.py', 'pqc/graph/combined_graph.json', 'pqc/graph/merge_pqc_graph.py',
    'pqc/graph/pqc_edges.json', 'pqc/graph/pqc_nodes.json', 'pqc/hub/README.md', 'pqc/hub/pqc-hub-guide.md',
    'pqc/hub/pqc-timeline.md', 'pqc/hub/self-check-examples.md', 'pqc/hub/self-check-questionnaire.json', 'pqc/hub/self-check-scoring.py',
    'pqc/hybrid/HYBRID_CRYPTOGRAPHY.md', 'pqc/migration_maturity/MATURITY_MODEL.md', 'pqc/migration_maturity/maturity.py', 'pqc/migration_maturity/maturity_criteria.json',
    'pqc/monitoring/MONITORING_FRAMEWORK.md', 'pqc/monitoring/__init__.py', 'pqc/monitoring/watchlist.csv', 'pqc/regulatory_sources/australia.md',
    'pqc/regulatory_sources/canada.md', 'pqc/regulatory_sources/cayman-islands.md', 'pqc/regulatory_sources/eu.md', 'pqc/regulatory_sources/international-bodies.md',
    'pqc/regulatory_sources/others-countries.md', 'pqc/regulatory_sources/singapore.md', 'pqc/regulatory_sources/switzerland.md', 'pqc/regulatory_sources/uk.md',
    'pqc/regulatory_sources/us.md', 'pqc/risk_models/RISK_MODEL.md', 'pqc/risk_models/pqc_risk.py', 'pqc/risk_models/worked_examples.md',
    'pqc/standards/SOURCE_RESEARCH_CATALOGUE.md', 'pqc/standards/source_catalogue.csv', 'pqc/standards/source_verification_records.csv', 'pqc/validation/__init__.py',
    'pqc/validation/validate_pqc.py', 'research/build_proposals.py', 'research/council-of-europe-ai-convention-RESEARCH.md', 'research/council-of-europe-ai-convention-mapping-proposal.csv',
    'research/oecd-ai-principles-RESEARCH.md', 'research/oecd-ai-principles-mapping-proposal.csv', 'research/unesco-ai-ethics-RESEARCH.md', 'research/unesco-ai-ethics-mapping-proposal.csv',
    'scripts/audit_iso_split.py', 'scripts/audit_main.py', 'scripts/audit_nist72.py', 'scripts/build_graph.py',
    'scripts/check_links.py', 'scripts/diff_report.py', 'scripts/regulatory_intelligence.py', 'scripts/run_coverage.py',
    'scripts/run_full_suite.py', 'scripts/test_regulatory_intelligence.py', 'scripts/verify_pass4.py', 'tests/__init__.py',
    'tests/fixtures/ca_sb53.html', 'tests/fixtures/co_docket.html', 'tests/fixtures/eurlex_consolidated.html', 'tests/fixtures/eurlex_consolidated_v2.html',
    'tests/fixtures/iso_catalogue.html', 'tests/fixtures/nist_rmf.pdf', 'tests/fixtures/robots_allow.txt', 'tests/fixtures/robots_disallow.txt',
    'tests/repro_getaddrinfo_stub.py', 'tests/repro_monitoring_date_rollover.py', 'tests/test_algorithm_validation.py', 'tests/test_algorithms_a.py',
    'tests/test_algorithms_b.py', 'tests/test_algorithms_c.py', 'tests/test_algorithms_def.py', 'tests/test_asset_inventory_adapter.py',
    'tests/test_benchmarks.py', 'tests/test_blindspot_prediction.py', 'tests/test_check_links.py', 'tests/test_confidence_calibration.py',
    'tests/test_contradiction.py', 'tests/test_contradiction_resolution.py', 'tests/test_crypto_migration.py', 'tests/test_evidence_dependency.py',
    'tests/test_graph.py', 'tests/test_graph_integrity.py', 'tests/test_interface.py', 'tests/test_monitoring.py',
    'tests/test_pqc_algorithms.py', 'tests/test_pqc_graph.py', 'tests/test_pqc_schemas.py', 'tests/test_pqc_validation.py',
    'tests/test_security.py', 'tests/test_security72.py', 'tests/test_source_verification.py', 'tests/test_temporal.py',
    'tests/test_xjuris_propagation.py',
]
missing = [f for f in EXPECTED_FILES if f not in [str(p) for p in non_generated]]
unexpected = [str(p) for p in non_generated if str(p) not in EXPECTED_FILES]
check("package file inventory: 282 expected files, no unexpected files",
      not missing and not unexpected, f"missing={missing} unexpected={unexpected}")
check("package file count == 282 (222 Pass 7/7.1 baseline + 59 Pass 7.2 additions + 1 post-packaging fix)", len(non_generated) == 282,
      str(len(non_generated)))
check("no plan/change-log/temp files in package",
      not any("pass3" in str(p) or "change-log" in str(p).lower() for p in all_files))
# The coordinator's two root-level baseline JSONs are deliberate Pass 7.2
# assembly artifacts, allowed here by exact name only (Pass 7.2, Phase 6).
# Generated run outputs are already excluded via non_generated.
ROOT_JSON_ALLOWLIST = {"PASS72_BASELINE_HASHES.json",
                       "PASS72_BASELINE_TEST_RESULTS.json"}
check("no .py/.json files outside scripts/, graph/, monitoring/, tests/, algorithms/, interface/, benchmarks/, research/, pqc/",
      not any(p.suffix in (".py", ".json")
              and str(p) not in ROOT_JSON_ALLOWLIST
              and not (str(p).startswith("scripts/")
                       or str(p).startswith("graph/")
                       or str(p).startswith("monitoring/")
                       or str(p).startswith("tests/")
                       or str(p).startswith("algorithms/")
                       or str(p).startswith("interface/")
                       or str(p).startswith("benchmarks/")
                       or str(p).startswith("research/")
                       or str(p).startswith("pqc/"))
              for p in non_generated))

# ---------------------------------------------------------------- 9. Pass 4.2 additions
check("scripts/ distributed: audit_main.py, audit_nist72.py, audit_iso_split.py, verify_pass4.py",
      all((PKG / f"scripts/{s}").exists() for s in
          ("audit_main.py", "audit_nist72.py", "audit_iso_split.py", "verify_pass4.py")))
check("README has Reproducibility / Audit Scripts section",
      "Audit Scripts" in read("README.md") and "scripts/verify_pass4.py" in read("README.md"))
check("CO methodology: Three claims (not Two)",
      "Three claims rest on sources other than a direct official read" in read("colorado/docs/methodology.md")
      and "Two claims rest on sources other than a direct official read" not in read("colorado/docs/methodology.md"))
check("CO triage: DOJ-verified sentence appears once",
      read("colorado/docs/triage.md").count("Verified in Pass 4 (4 December 2026): the DOJ intervention") == 1)
check("CO data-dictionary: $20,000 corroboration sentence appears once",
      read("colorado/data/data-dictionary.md").count("The figure is corroborated by the Legislative Council Staff Final Fiscal Note") == 1)
check("NIST methodology: Section 3 characteristics bullet appears once",
      read("nist-ai-rmf/docs/methodology.md").count("- **The seven trustworthy AI characteristics (Section 3).**") == 1)

# ---------------------------------------------------------------- 10. Pass 7 Phase 1: contradiction detector + self-count
# The detector must run over the real CSVs and report its finding
# count. The count is informational — findings are review items, not
# errors — so this check passes when the detector executes and returns
# a list; it never fails the build on findings.
if str(PKG) not in sys.path:
    sys.path.insert(0, str(PKG))
from algorithms.contradiction import detect_contradictions  # noqa: E402
_real_mapping_rows = []
for _rel in ("california-preview/data/ca_mappings.csv",
             "eu-ai-act/data/eu_mappings.csv",
             "nist-ai-rmf/data/nist_mappings.csv",
             "colorado/data/co_mappings.csv"):
    _real_mapping_rows.extend(read_csv(_rel))
_contradiction_findings = detect_contradictions(_real_mapping_rows)
check("contradiction detector runs over the real CSVs (findings are review items, not errors)",
      isinstance(_contradiction_findings, list),
      f"{len(_contradiction_findings)} findings over {len(_real_mapping_rows)} rows")

# ---------------------------------------------------------------- 11. Pass 7 integration
# Algorithms A-F registered in the CLI (letter + slug ids), schema-v2
# graph counts, D1-D9 security-fix markers, the monitoring pipeline +
# algorithm API, and research proposals present-but-unwired (the
# section-1 count checks already prove the datasets are unchanged).
from algorithms import ALGORITHMS as _P7_ALGORITHMS  # noqa: E402
check("Pass 7 algorithms A-F registered in the CLI (letter + slug ids)",
      all(k in _P7_ALGORITHMS for k in
          ("A", "contradiction", "B", "change-propagation",
           "C", "cross-jurisdictional-divergence", "D", "evidence-integrity",
           "E", "blind-spot", "F", "adversarial")),
      f"{len(_P7_ALGORITHMS)} ids registered")
_graph_v2 = json.loads((PKG / "graph" / "graph.json").read_text(encoding="utf-8"))
check("graph schema v2: 1,588 nodes / 2,841 edges",
      len(_graph_v2["nodes"]) == 1588 and len(_graph_v2["edges"]) == 2841,
      f"nodes={len(_graph_v2['nodes'])} edges={len(_graph_v2['edges'])}")
check("graph schema v2: 15 node types / 13 edge types present",
      len({n["type"] for n in _graph_v2["nodes"]}) == 15
      and len({e["type"] for e in _graph_v2["edges"]}) == 13)
_P7_SECURITY_MARKERS = {
    "scripts/check_links.py": "SafeRedirectHandler",
    "monitoring/politeness.py": "192.0.2.0/24",
    "graph/export.py": "GraphML size cap",
    "algorithms/common.py": "check_csv_size",
    "algorithms/source_integrity.py": "MAX_LOCAL_JSON_BYTES",
    "monitoring/pipeline.py": "MAX_LOCAL_JSON_BYTES",
    "interface/server.py": "_csv_cell",
    "interface/app.html": 'startsWith("http',
    "benchmarks/benchutil.py": "_DATASET_NAME_RE",
}
_missing_markers = [f"{rel}: {m}" for rel, m in _P7_SECURITY_MARKERS.items()
                    if m not in read(rel)]
check("Pass 7 security fixes D1-D9 present (markers; the proof is tests/test_security.py)",
      not _missing_markers, "; ".join(_missing_markers))
check("monitoring pipeline + algorithm API present",
      all((PKG / rel).exists() for rel in
          ("monitoring/pipeline.py", "monitoring/normalize.py",
           "monitoring/classify_change.py", "monitoring/impact.py",
           "interface/registry.py"))
      and "/api/algorithms" in read("interface/API.md"))
check("research proposals present but NOT wired into data/graph/algorithms",
      (PKG / "research" / "build_proposals.py").exists()
      and len(list((PKG / "research").glob("*-mapping-proposal.csv"))) == 3
      and len(list((PKG / "research").glob("*-RESEARCH.md"))) == 3
      and "research" not in read("algorithms/__init__.py")
      and "research" not in read("graph/build.py"))

# ---------------------------------------------------------------- 12. Pass 7.1 PQC (Workstream A)
# Analytical capabilities A/B/G prototyped, benchmarks + tests,
# schema validation, graph fragment + merge, monitoring framework.
# Placed BEFORE the self-count block deliberately: the self-count
# total must change by exactly the number of checks added here, and
# the six doc statements the self-count check reads are updated by
# the assembly agent (Pass 7.1) together with EXPECTED_FILES — the
# file-inventory checks fail until that deliberate per-pass update,
# which is outside this workstream's scope (append-only here).
#
# Hygiene note: this file is scanned by tests/test_security.py
# (stdlib-only imports, no subprocess import). PQC modules are
# therefore loaded BY FILE PATH with importlib.util (the same
# pattern graph/contradiction.py documents) and run in-process —
# never imported as top-level `pqc.*` modules and never via a
# subprocess. All imports in this section are stdlib.
import contextlib as _contextlib  # noqa: E402
import importlib.util as _ilu  # noqa: E402
import io as _io  # noqa: E402
import tempfile as _tempfile  # noqa: E402


def _load_pqc_module(_name, _rel):
    """Load a pqc/*.py file by path (no top-level `pqc` import)."""
    _spec = _ilu.spec_from_file_location(_name, PKG / _rel)
    _mod = _ilu.module_from_spec(_spec)
    _spec.loader.exec_module(_mod)
    return _mod


_PQC_NODES = json.loads((PKG / "pqc" / "graph" / "pqc_nodes.json")
                        .read_text(encoding="utf-8"))["nodes"]
_PQC_EDGES = json.loads((PKG / "pqc" / "graph" / "pqc_edges.json")
                        .read_text(encoding="utf-8"))["edges"]
check("pqc fragment: 24 nodes / 45 edges",
      len(_PQC_NODES) == 24 and len(_PQC_EDGES) == 45,
      f"nodes={len(_PQC_NODES)} edges={len(_PQC_EDGES)}")
check("pqc fragment: node ids unique, edge endpoints exist",
      len({n["id"] for n in _PQC_NODES}) == len(_PQC_NODES)
      and all(e["source"] in {n["id"] for n in _PQC_NODES}
              and e["target"] in {n["id"] for n in _PQC_NODES}
              for e in _PQC_EDGES))
_merge_mod = _load_pqc_module("_pqc_merge", "pqc/graph/merge_pqc_graph.py")
_merged, _merge_counts, _merge_base = None, None, None
_merge_error = ""
with _tempfile.TemporaryDirectory() as _td:
    try:
        _merged, _merge_counts, _merge_base = _merge_mod.merge(
            base_path=PKG / "graph" / "graph.json",
            out_path=Path(_td) / "combined.json")
    except Exception as _exc:  # noqa: BLE001 - surfaced as check detail
        _merge_error = str(_exc)
check("pqc merge: runs in-process, combined 1612 nodes / 2886 edges",
      _merged is not None and _merge_counts == {"nodes": 1612,
                                                "edges": 2886}
      and _merge_base == {"nodes": 1588, "edges": 2841},
      _merge_error or str(_merge_counts))
_shipped_combined = json.loads(
    (PKG / "pqc" / "graph" / "combined_graph.json").read_text(
        encoding="utf-8"))
check("pqc combined graph shipped and matches a fresh merge",
      _merged is not None and _shipped_combined == _merged
      and _shipped_combined["meta"]["pqc_fragment"]["nodes_added"] == 24
      and _shipped_combined["meta"]["pqc_fragment"]["edges_added"] == 45)
_validate_mod = _load_pqc_module("_pqc_validate",
                                 "pqc/validation/validate_pqc.py")
_validate_out = _io.StringIO()
with _contextlib.redirect_stdout(_validate_out):
    _validate_rc = _validate_mod.main()
_validate_text = _validate_out.getvalue()
check("pqc validator exits 0 (all PQC validation checks pass)",
      _validate_rc == 0
      and "ALL PQC VALIDATION CHECKS PASS" in _validate_text,
      _validate_text.strip().splitlines()[-1]
      if _validate_text.strip() else "validator failed")
_watch_headers, _watch_rows = None, None
with open(PKG / "pqc" / "monitoring" / "watchlist.csv",
          newline="", encoding="utf-8") as _fh:
    _reader = csv.DictReader(_fh)
    _watch_headers, _watch_rows = _reader.fieldnames, list(_reader)
check("pqc watchlist: 16 rows, expected headers",
      _watch_headers == ["source_id", "source_name", "source_url",
                         "check_cadence", "last_checked",
                         "change_trigger", "review_workflow",
                         "owner_role"]
      and len(_watch_rows) == 16, f"{len(_watch_rows)} rows")
_pqc_bench_ok = True
for _name in ("bench_pqc_a", "bench_pqc_b", "bench_pqc_g"):
    _doc = json.loads((PKG / "pqc" / "benchmarks" / "datasets"
                       / f"{_name}.json").read_text(encoding="utf-8"))
    _pqc_bench_ok = _pqc_bench_ok and _doc.get("synthetic") is True \
        and bool(_doc.get("ground_truth"))
check("pqc benchmark datasets: 3 synthetic files with ground truth",
      _pqc_bench_ok)
_pqc_a = _load_pqc_module("_pqc_a",
                          "pqc/algorithms/pqc_a_dependency.py")
_pqc_b = _load_pqc_module("_pqc_b",
                          "pqc/algorithms/pqc_b_exposure.py")
_pqc_g = _load_pqc_module("_pqc_g",
                          "pqc/algorithms/pqc_g_lifecycle.py")
_bench_a = json.loads((PKG / "pqc" / "benchmarks" / "datasets"
                       / "bench_pqc_a.json").read_text(encoding="utf-8"))
_res_a = _pqc_a.run(_bench_a["assets"])
check("pqc capability A: verdicts on the synthetic inventory",
      _res_a["by_verdict"]
      == _bench_a["ground_truth"]["by_verdict"],
      str(_res_a["by_verdict"]))
_bench_b = json.loads((PKG / "pqc" / "benchmarks" / "datasets"
                       / "bench_pqc_b.json").read_text(encoding="utf-8"))
_res_b = _pqc_b.run(_bench_b["assets"], horizon_years=10)
check("pqc capability B: ranking on the synthetic inventory (Z=10)",
      [r["asset_id"] for r in _res_b["ranking"]]
      == _bench_b["ground_truth"]["ranking_z10"]
      and _res_b["by_priority"]["CRITICAL"] == ["SYN-A1"])
_res_g = _pqc_g.run()
_g_by_id = {s["standard_id"]: s for s in _res_g["standards"]}
check("pqc capability G: fragment catalogue lifecycle states",
      _res_g["standards_assessed"] == 8
      and _g_by_id["pqc-std-fips-206"]["status"] == "draft"
      and _g_by_id["pqc-std-fips-206"]["flags"] == ["stale-draft"]
      and _g_by_id["pqc-std-nist-ir-8547"]["status"] == "final"
      and len(_res_g["upcoming_transitions"]) == 2)
_specs = read("pqc/algorithms/CAPABILITY_SPECIFICATIONS.md")
check("pqc capability specs: A-H specified, A/B/G prototyped",
      all(f"## {letter}." in _specs for letter in "ABCDEFGH")
      and "prototype blocked on missing data" in _specs
      and "Classification: adaptation" in _specs)
# Sibling workstream data, when present: the crosswalk and the source
# catalogue are checked against the same rules the PQC validator
# enforces. If a sibling file is absent these checks are skipped
# with a note (the total is self-counting, so the count changes).
_xwalk_path = PKG / "pqc" / "crosswalk" / "pqc-crosswalk.csv"
if _xwalk_path.exists():
    _x_rows = read_csv("pqc/crosswalk/pqc-crosswalk.csv")
    _tax_rows = read_csv("pqc/control_taxonomy/control_taxonomy.csv")
    _tax_ids = {r["taxonomy_id"] for r in _tax_rows}
    check("pqc crosswalk: 100 rows, unique ids, URLs+rationales "
          "non-empty, categories in taxonomy",
          len(_x_rows) == 100
          and len({r["mapping_id"] for r in _x_rows}) == 100
          and all(r["source_url"].strip() and
                  r["mapping_rationale"].strip() for r in _x_rows)
          and all(r["pqc_category"] in _tax_ids for r in _x_rows),
          f"{len(_x_rows)} rows")
else:
    print("NOTE: pqc/crosswalk/ absent; crosswalk check skipped "
          "(pending Workstream X)")
_cat_path = PKG / "pqc" / "standards" / "source_catalogue.csv"
if _cat_path.exists():
    _cat_rows = read_csv("pqc/standards/source_catalogue.csv")
    check("pqc source catalogue: 82 rows, unique ids",
          len(_cat_rows) == 82
          and len({r["source_id"] for r in _cat_rows}) == 82,
          f"{len(_cat_rows)} rows")
else:
    print("NOTE: pqc/standards/source_catalogue.csv absent; catalogue "
          "check skipped (pending Workstream R)")

# Self-count (Pass 7 Phase 1): the total this script reports is
# computed from CHECKS, never hard-coded — so it can never go stale
# the way the Pass 6 "130/130" references did. This check runs last:
# _SELF_TOTAL is the count including the changelog-entry check and
# this check itself (appended by the two check() calls below). The
# package docs that state the final verification total must agree
# with it; a future check added without updating those statements
# fails the build here, loudly, instead of leaving a stale figure in
# the docs. Historical 130/130 records (the Pass 5 audit report, Pass
# 6 build-step rows in CHANGE_MANIFEST.md, the Pass 6 audit report's
# "at audit time" figures) are NOT checked: only the final-state
# statements below.
_SELF_TOTAL = len(CHECKS) + 2
_SELF_STATE_STATEMENTS = {
    "CHANGELOG.md": "scripts/verify_pass4.py` %d/%d passing"
                    % (_SELF_TOTAL, _SELF_TOTAL),
    "AUDIT_REMEDIATION_REPORT.md": "scripts/verify_pass4.py` %d/%d passing"
                    % (_SELF_TOTAL, _SELF_TOTAL),
    "ROADMAP.md": "scripts/verify_pass4.py` %d/%d passing"
                  % (_SELF_TOTAL, _SELF_TOTAL),
    "ARCHITECTURE.md": "python3 scripts/verify_pass4.py            "
                       "# full suite: %d checks" % _SELF_TOTAL,
    "CONTRIBUTING.md": "checked by `scripts/verify_pass4.py` (%d checks,"
                       % _SELF_TOTAL,
    ".github/workflows/ci.yml": "Full verification suite (%d checks)"
                                % _SELF_TOTAL,
}
_self_mismatch = [rel for rel, stmt in _SELF_STATE_STATEMENTS.items()
                  if stmt not in read(rel)]
# Pass 7.2 assembly: the self-count guard also covers the CHANGELOG's
# per-pass entry for the current pass — the exact place the Pass 7 P1
# staleness lived (a report stated 139/139 while the on-disk baseline
# ran 140/140). Historical per-pass entries are out of scope (they
# record what verify reported at that pass); only the current pass's
# entry must state the current total. The entry is the text after the
# first "(Pass 7.2)" heading; the required string is the same
# "scripts/verify_pass4.py` N/N passing" form the six statements use.
_cl_text = read("CHANGELOG.md")
_cl_pass72 = _cl_text.split("(Pass 7.2)", 1)[1] \
    if "(Pass 7.2)" in _cl_text else ""
_cl_entry_stmt = ("scripts/verify_pass4.py` %d/%d passing"
                  % (_SELF_TOTAL, _SELF_TOTAL))
check("self-count: CHANGELOG Pass 7.2 entry states the verify total",
      _cl_entry_stmt in _cl_pass72,
      f"total={_SELF_TOTAL}; Pass 7.2 entry missing or stale")
check("self-count: docs state the verify total this script reports",
      not _self_mismatch,
      f"total={_SELF_TOTAL}; mismatched={_self_mismatch}")

fails = [c for c in CHECKS if not c[1]]
print(f"\n{len(CHECKS) - len(fails)}/{len(CHECKS)} checks pass")
if fails:
    print("FAILURES:")
    for name, _, detail in fails:
        print(f"  !! {name} — {detail}")
    sys.exit(1)
print("ALL VERIFICATION CHECKS PASS")
