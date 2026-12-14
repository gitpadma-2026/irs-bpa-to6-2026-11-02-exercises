"""The done check for exercise 3. In Databricks, cell 7 of the notebook runs it: it reads the ask
pasted in cell 2, the index's name in cell 3, the row that cell 1 kept for CS-2026-0002 when it drew
the page with the panel, your prediction (cell 4) and what you read in the row (cells 5 and 6). It never
calls the endpoint, the index, the model or a table. Without Databricks, from the course folder:

    python3 week-06/day-03/exercise-03-turn-on-the-guidance-panel/check.py --start
    python3 week-06/day-03/exercise-03-turn-on-the-guidance-panel/check.py <values.json>

reads the same values from a JSON file (or the notebook's starting state).
"""
from __future__ import annotations

import inspect
import json
import pathlib
import re
import sys

HERE = pathlib.Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))
import guidance  # noqa: E402

CASE = "CS-2026-0002"
INDEX = "course.trainer.passages_index"  # the name the trainer posts in the chat
PARAMETERS = ["question", "asker"]
START = {"ask_parameters": None, "index": None, "row": None, "predict": None, "sensitive_field": None,
         "claim": "", "claim_section": ""}


def plain(value: object) -> str:
    """Return a typed value as plain text: no quotes, spaces or full stop around it, in lower case."""
    return " ".join(str(value).strip().strip("'\"`*").strip().rstrip(".").lower().split())


def words(text: str) -> str:
    """Return text as plain words: lower case, with no list mark, citation, quotes or punctuation."""
    text = re.sub(r"\[[^\[\]]*\]", " ", str(text))
    return " ".join(re.sub(r"[^a-z0-9 ]", " ", text.lower()).split())


def left(f: dict) -> list[str]:
    """Return what is left: one line for each thing that is not yet right.

    Args:
        f: the values: ask_parameters (cell 2), index (cell 3), row (cell 1's row for CS-2026-0002),
            predict (cell 4), sensitive_field (cell 5), claim and claim_section (cell 6).

    Returns:
        One line per problem; an empty list when the exercise is done.
    """
    out = []
    params = f.get("ask_parameters")
    if params is None:
        out.append("In cell 2, the paste cell, paste ask from given_ask.py between the two `# =====` lines, then run cell 2. Step 2.")
    elif list(params) != PARAMETERS:
        out.append("In cell 2, ask is not the course's given ask. Delete what is between the two `# =====` lines, "
                   "copy the whole function from given_ask.py again, then run cell 2. Step 2.")
    index = f.get("index")
    if not index:
        out.append("In cell 3, type the index's name in place of None, in quotes, then run cell 3. Step 3.")
    elif plain(index) != INDEX:
        out.append(f"In cell 3, `{index}` is not the name the trainer posted. Type it again: three words with a "
                   "dot between them, in quotes. Then run cell 3. Step 3.")
    row = f.get("row")
    if not row or not row.get("answer"):
        out.append(f"Run cell 1 again, so that the guidance panel shows beside {CASE}'s score. Step 4. Each run of "
                   "cell 1 adds a new row: then do steps 6 and 7 again on the row whose asked_at cell 1 printed.")
        row = None
    elif row.get("source") == "model" and not row.get("recorded"):
        out.append(f"Cell 1 could not add {CASE}'s row to the record. Tell the trainer, then follow "
                   "\"If something cannot be reached\". Step 4.")
    elif no_claims(row):
        out.append("The panel says the documents do not say, so the row has no claim to check. Run cell 1 again, "
                   "then do steps 6 and 7 on the new row. If it still says so, tell the trainer and follow "
                   "\"If something cannot be reached\". Step 4.")
    elif any(p.get("access_label", "public") != "public" for p in row.get("passages_found", [])):
        out.append("A restricted passage reached the panel, so the ask in cell 2 has lost its access filter. "
                   "Copy it again from given_ask.py, run cell 2, then cell 1. Step 2.")
    predicted = plain(f.get("predict") or "")
    if not predicted:
        out.append("In cell 4, type your prediction in place of None: \"a\", \"b\" or \"c\". Step 5.")
    elif predicted not in {"a", "b", "c"}:
        out.append(f"In cell 4, `{f.get('predict')}` is not one of \"a\", \"b\" or \"c\". Type it again. Step 5.")
    sensitive = plain(f.get("sensitive_field") or "")
    if not sensitive:
        out.append("In cell 5, type \"yes\" or \"no\" in place of None: does question_sent hold a sensitive "
                   "field? Step 6.")
    elif sensitive not in {"yes", "no"}:
        out.append(f"In cell 5, `{f.get('sensitive_field')}` is not \"yes\" or \"no\". Type it again. Step 6.")
    elif sensitive == "yes" and row and row.get("question_sent") == question_built(row):
        out.append("In cell 5, read question_sent again, row by row of the table in step 6. Step 6.")
    claim = words(f.get("claim") or "")
    if not claim:
        out.append("In cell 6, copy one claim of the row's answer between the quotes of claim. Step 7.")
    elif len(claim.split()) < 4:
        out.append("In cell 6, claim is too short. Copy the whole claim, from its first word to the end of its "
                   "sentence. Step 7.")
    elif row and not no_claims(row) and claim not in words(row.get("answer", "")):
        where = (f"Read the answer of {CASE} in saved_answers.json" if row.get("source") == "saved" else
                 "Open the row whose answer is the one your panel shows")
        out.append(f"In cell 6, the claim is not in the answer of {CASE}'s row that cell 1 drew. {where}, and copy "
                   "one claim from it. Step 7.")
    section = plain(f.get("claim_section") or "")
    sections = {plain(p.get("section", "")): p.get("section", "") for p in (row or {}).get("passages_found", [])}
    if not section:
        out.append("In cell 6, type the section of the passage that says the claim, between the quotes of "
                   "claim_section. Step 7.")
    elif row and section not in sections:
        out.append(f"In cell 6, `{f.get('claim_section')}` is not the section of a passage in the row's "
                   f"passages_found. Type a section as the row spells it. Step 7.")
    elif row and len(claim.split()) >= 4 and not no_claims(row):
        cited = cited_section(row, claim)
        if cited is not None and plain(cited) not in sections:  # no section, or one the search did not find
            out.append("In cell 6, your claim cites a section that is not in the row's passages_found, so no passage "
                       "there can say it. Choose another claim. Step 7.")
        elif cited is not None and section != plain(cited):
            out.append(f"In cell 6, `{f.get('claim_section')}` is not the section that claim cites in the panel. "
                       "Type the section in the square brackets at the end of the claim, as the row spells it. Step 7.")
    return out


def cited_section(row: dict, claim: str) -> str | None:
    """Return the section that the row's answer cites for a claim, or None when no claim of the answer holds it.

    Args:
        row: the row cell 1 kept.
        claim: the claim typed in cell 6, as plain words.

    Returns:
        The section in the claim's square brackets ("" when the claim cites none), or None.
    """
    for one in guidance.claims(row.get("answer", "")):
        if claim and claim in words(one["text"]):
            return one["section"]
    return None


def no_claims(row: dict) -> bool:
    """Return True when the row's answer says only that the documents do not say: no claim to check."""
    return guidance.NO_ANSWER in words(row.get("answer", "")) and len(guidance.claims(row["answer"])) <= 1


def question_built(row: dict) -> str:
    """Return the question the given get_guidance builds for the row's case, to compare with question_sent."""
    case = guidance.find_case(row.get("case_id", CASE))
    return guidance.question_for(case, guidance.top_features(case["case_id"])) if case else ""


def report(f: dict) -> str:
    """Return what the check cell prints: Done with what was checked, or Not yet with each thing left."""
    out = left(f)
    if not out:
        row = f["row"]
        saved = " (the saved stand-in page: no row was added)" if row.get("source") == "saved" else ""
        return (f"Done: the guidance panel shows beside {CASE}'s score, {row.get('score')}{saved}. In its row, "
                f"question_sent holds no sensitive field, and you found the claim \"{str(f['claim']).strip()}\" in "
                f"the passage {str(f['claim_section']).strip()}. You predicted {plain(f['predict'])}.")
    return "\n".join([f"Not yet: {len(out)} left."] + ["- " + item for item in out])


def in_notebook(g: dict) -> str:
    """Return what the check cell prints, from the notebook's values (cell 7 passes them)."""
    if "guidance" not in g:  # cell 1 not run since the last restart
        return "Not yet: 1 left.\n- Run cell 1 first, then each cell after it in order. Step 1."
    ask = g.get("ask")
    params = list(inspect.signature(ask).parameters) if callable(ask) else None
    values = {"ask_parameters": params, "index": g.get("GUIDANCE_INDEX"),
              "row": g["guidance"].SHOWN.get(CASE), "predict": g.get("predict"),
              "sensitive_field": g.get("sensitive_field"), "claim": g.get("claim"),
              "claim_section": g.get("claim_section")}
    return report(values)


if __name__ == "__main__":
    given = START if sys.argv[1:] == ["--start"] else json.loads(pathlib.Path(sys.argv[1]).read_text(encoding="utf-8"))
    print(report(given))
