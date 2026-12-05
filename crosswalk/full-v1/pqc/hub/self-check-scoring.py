"""Hub PQC readiness self-check — scoring engine (Pass 7.1, Workstream M).

Consumes answers to ``self-check-questionnaire.json`` and returns the
six risk scores, the maturity level, and plain-English guidance.

This module contains NO scoring maths of its own. It translates
questionnaire answers into the two models' inputs and reuses them:

* risk scores — ``pqc/risk_models/pqc_risk.py`` (``score_system``);
* maturity level — ``pqc/migration_maturity/maturity.py``
  (``assess_maturity``), applied to the criteria in
  ``maturity_criteria.json``.

Aggregation rules (also stated in the questionnaire's scoring_notes):

* Risk inputs: where two questions feed the same risk field, take the
  MOST CONSERVATIVE value (the highest risk). The questionnaire is
  designed so every multi-fed field shares direction (higher raw
  value = higher risk); if a future question broke that, this rule
  would need revisiting.
* Maturity evidence: where two questions feed the same criterion,
  take the LOWEST value (the least evidence). A self-check must not
  over-claim maturity.
* Every questionnaire-derived risk input carries evidence level
  ``"reported"`` (self-reported, no artifact seen). Scores can
  therefore be "mixed" or "estimated", never "evidence-based".
* Unanswered questions are unknown: excluded from scores and named
  in the output.

The maturity level returned here is INDICATED (self-reported,
unverified), never attained. The output labels it as such and carries
the questionnaire disclaimers in full.

Standard library only, no network, deterministic. The sibling modules
are loaded by file path (importlib) rather than by package import so
this file runs standalone from the package root without ``__init__``
files in ``pqc/``.
"""

import importlib.util
import json
from pathlib import Path

__version__ = "1.0"

# P72-4 (Phase 9): the questionnaire is a small package file
# (~24 questions). Refuse an oversized file instead of reading
# unbounded input into memory — same bound class as the
# monitoring local-JSON cap (5 MB).
MAX_QUESTIONNAIRE_BYTES = 5 * 1024 * 1024

HERE = Path(__file__).resolve().parent
QUESTIONNAIRE_PATH = HERE / "self-check-questionnaire.json"
_RISK_PATH = HERE.parent / "risk_models" / "pqc_risk.py"
_MATURITY_PATH = HERE.parent / "migration_maturity" / "maturity.py"


def _load_module(name, path):
    spec = importlib.util.spec_from_file_location(name, path)
    module = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(module)
    return module


pqc_risk = _load_module("pqc_risk", _RISK_PATH)
maturity = _load_module("maturity", _MATURITY_PATH)


def load_questionnaire(path=None):
    """Load and lightly validate the questionnaire JSON."""
    qpath = Path(path or QUESTIONNAIRE_PATH)
    if qpath.stat().st_size > MAX_QUESTIONNAIRE_BYTES:
        raise ValueError(
            f"{qpath}: exceeds the {MAX_QUESTIONNAIRE_BYTES}-byte "
            "questionnaire size cap; refusing to load it")
    with open(qpath, encoding="utf-8") as fh:
        data = json.load(fh)
    qids = set()
    for question in data["questions"]:
        if question["id"] in qids:
            raise ValueError(f"duplicate question id {question['id']}")
        qids.add(question["id"])
        opt_ids = {o["id"] for o in question["options"]}
        if len(opt_ids) != len(question["options"]):
            raise ValueError(f"{question['id']}: duplicate option ids")
    return data


def _answers_to_inputs(answers, questionnaire):
    """Translate {question_id: option_id} into model inputs.

    Returns ``(assessment, criterion_scores, answered, unanswered)``.
    Raises ValueError on unknown question or option ids.
    """
    questions = {q["id"]: q for q in questionnaire["questions"]}
    unknown_q = sorted(set(answers) - set(questions))
    if unknown_q:
        raise ValueError(f"unknown question ids: {unknown_q}")
    risk_values = {}   # field -> list of (value, question_id)
    maturity_values = {}  # criterion -> list of (value, question_id)
    answered = []
    for qid, opt_id in answers.items():
        question = questions[qid]
        option = next((o for o in question["options"] if o["id"] == opt_id),
                      None)
        if option is None:
            raise ValueError(f"{qid}: unknown option id {opt_id!r}")
        answered.append(qid)
        for field, value in option.get("risk_inputs", {}).items():
            risk_values.setdefault(field, []).append((value, qid))
        for crit, value in option.get("maturity_evidence", {}).items():
            maturity_values.setdefault(crit, []).append((value, qid))
    # Risk: most conservative (highest) value across feeding questions.
    assessment = {}
    for field, values in risk_values.items():
        best = max(values, key=lambda kv: kv[0])
        assessment[field] = {"value": best[0], "evidence": "reported"}
    # Maturity: least evidence (lowest) across feeding questions.
    criterion_scores = {}
    for crit, values in maturity_values.items():
        worst = min(values, key=lambda kv: kv[0])
        criterion_scores[crit] = worst[0]
    unanswered = sorted(set(questions) - set(answered))
    return assessment, criterion_scores, sorted(answered), unanswered


def score_answers(answers, questionnaire=None):
    """Score one self-check submission.

    ``answers``: ``{question_id: option_id}``. Returns a result dict
    with the six risk scores, the maturity assessment, the result
    band, per-score guidance, and the disclaimers.
    """
    # P72-6 (Phase 9): ``answers`` must be a dict. Before this fix a
    # list raised a bare AttributeError (``.items``) and None a bare
    # TypeError; a questionnaire whose result bands cover no level
    # raised a bare StopIteration from ``next(...)``. All three are
    # now ValueError (a caller-visible input error).
    if not isinstance(answers, dict):
        raise ValueError(
            f"answers must be a dict {{question_id: option_id}}, "
            f"got {type(answers).__name__}")
    questionnaire = questionnaire or load_questionnaire()
    assessment, criterion_scores, answered, unanswered = \
        _answers_to_inputs(answers, questionnaire)
    risk = pqc_risk.score_system(assessment)
    mat = maturity.assess_maturity(criterion_scores, verified=False)
    band = next((b for b in questionnaire["result_bands"]
                 if mat["level"] in b["maturity_levels"]), None)
    if band is None:
        raise ValueError(
            "no result band covers maturity level "
            f"{mat['level']!r}: questionnaire result_bands are "
            "incomplete")
    # Priority callout from the overall priority score (F).
    f_score = risk["scores"]["F"]
    if f_score["value"] is None:
        priority_callout = ("Priority could not be determined — too many "
                            "questions left unanswered to compute an "
                            "overall priority. Answer the exposure and "
                            "data questions first.")
    elif f_score["value"] >= 75:
        priority_callout = ("HIGH PRIORITY: your overall transition "
                            "priority is Critical. Start planning now, "
                            "even if the migration itself is hard — "
                            "difficulty changes sequencing, not priority.")
    elif f_score["value"] >= 50:
        priority_callout = ("ELEVATED PRIORITY: your overall transition "
                            "priority is High. Plan this migration in the "
                            "current cycle.")
    else:
        priority_callout = ("Priority is Low or Moderate on current "
                            "evidence. Revisit if the data, the exposure, "
                            "or the supplier picture changes.")
    guidance = questionnaire["score_guidance"]
    per_score_guidance = {}
    for key in ("A", "B", "C", "D", "E", "F"):
        score = risk["scores"][key]
        per_score_guidance[key] = guidance[key].get(score["band"]) \
            if score["value"] is not None else \
            "Insufficient data — too many contributing questions unanswered."
    return {
        "questionnaire_id": questionnaire["questionnaire_id"],
        "questionnaire_version": questionnaire["version"],
        "risk": risk,
        "maturity": mat,
        "result_band": {
            "id": band["id"],
            "title": band["title"],
            "guidance": band["guidance"],
            "next_steps": band["next_steps"],
        },
        "priority_callout": priority_callout,
        "per_score_guidance": per_score_guidance,
        "questions_answered": len(answered),
        "questions_total": len(questionnaire["questions"]),
        "unanswered_questions": unanswered,
        "disclaimers": questionnaire["disclaimers"],
    }


def summarise(result):
    """Plain-English summary lines for display or logging."""
    lines = [f"Result band: {result['result_band']['title']} — "
             f"{result['result_band']['guidance']}"]
    lines.append(result["priority_callout"])
    lines.extend(pqc_risk.summarise(result["risk"]))
    lines.extend(maturity.summarise(result["maturity"]))
    lines.append(f"Questions answered: {result['questions_answered']}/"
                 f"{result['questions_total']}.")
    if result["unanswered_questions"]:
        lines.append("Unanswered: " + ", ".join(result["unanswered_questions"]))
    for disclaimer in result["disclaimers"]:
        lines.append("Disclaimer: " + disclaimer)
    return lines


# ---------------------------------------------------------------------------
# Example answer sets (SYNTHETIC — also used in self-check-examples.md).
# Low: an organisation at the beginning. Medium: inventoried and
# planning. High: operating a migration. Option ids refer to
# self-check-questionnaire.json.
# ---------------------------------------------------------------------------
EXAMPLE_ANSWER_SETS = {
    "low": {
        "INV-1": "inv-1-a", "INV-2": "inv-2-c", "INV-3": "inv-3-a",
        "DAT-1": "dat-1-c", "DAT-2": "dat-2-d", "DAT-3": "dat-3-b",
        "EXP-1": "exp-1-d", "EXP-2": "exp-2-d", "EXP-3": "exp-3-c",
        "RDY-1": "rdy-1-c", "RDY-2": "rdy-2-c", "RDY-3": "rdy-3-b",
        "RDY-4": "rdy-4-a", "RDY-5": "rdy-5-a",
        "SUP-1": "sup-1-c", "SUP-2": "sup-2-a", "SUP-3": "sup-3-a",
        "GOV-1": "gov-1-c", "GOV-2": "gov-2-b", "GOV-3": "gov-3-b",
        "GOV-4": "gov-4-b", "GOV-5": "gov-5-a", "GOV-6": "gov-6-a",
        "GOV-7": "gov-7-a",
    },
    "medium": {
        "INV-1": "inv-1-d", "INV-2": "inv-2-d", "INV-3": "inv-3-c",
        "DAT-1": "dat-1-d", "DAT-2": "dat-2-e", "DAT-3": "dat-3-c",
        "EXP-1": "exp-1-c", "EXP-2": "exp-2-d", "EXP-3": "exp-3-b",
        "RDY-1": "rdy-1-b", "RDY-2": "rdy-2-b", "RDY-3": "rdy-3-d",
        "RDY-4": "rdy-4-b", "RDY-5": "rdy-5-b",
        "SUP-1": "sup-1-d", "SUP-2": "sup-2-c", "SUP-3": "sup-3-b",
        "GOV-1": "gov-1-b", "GOV-2": "gov-2-d", "GOV-3": "gov-3-c",
        "GOV-4": "gov-4-c", "GOV-5": "gov-5-b", "GOV-6": "gov-6-b",
        "GOV-7": "gov-7-b",
    },
    "high": {
        "INV-1": "inv-1-d", "INV-2": "inv-2-d", "INV-3": "inv-3-e",
        "DAT-1": "dat-1-d", "DAT-2": "dat-2-d", "DAT-3": "dat-3-a",
        "EXP-1": "exp-1-a", "EXP-2": "exp-2-d", "EXP-3": "exp-3-a",
        "RDY-1": "rdy-1-d", "RDY-2": "rdy-2-d", "RDY-3": "rdy-3-e",
        "RDY-4": "rdy-4-d", "RDY-5": "rdy-5-c",
        "SUP-1": "sup-1-d", "SUP-2": "sup-2-e", "SUP-3": "sup-3-c",
        "GOV-1": "gov-1-a", "GOV-2": "gov-2-d", "GOV-3": "gov-3-c",
        "GOV-4": "gov-4-c", "GOV-5": "gov-5-c", "GOV-6": "gov-6-c",
        "GOV-7": "gov-7-c",
    },
}


if __name__ == "__main__":
    # Smoke check: score the three synthetic example answer sets.
    # Run from the package root with:
    # python3 pqc/hub/self-check-scoring.py
    for name, answers in EXAMPLE_ANSWER_SETS.items():
        print(f"===== {name} readiness (SYNTHETIC) =====")
        for line in summarise(score_answers(answers)):
            print(line)
        print()
