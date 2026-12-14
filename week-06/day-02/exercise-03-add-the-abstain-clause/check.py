"""The done check for exercise 3. In Databricks, cell 7 of the notebook runs it: it reads the three
questions (cell 1), the instruction (cell 2), the answers before and after the clause (cells 3 and 5),
your marks and your prediction (cells 4 and 6), and prints the count of confident answers before and
after. It never calls the model, the index or a table. Without Databricks, from the course folder:

    python3 week-06/day-02/exercise-03-add-the-abstain-clause/check.py --start
    python3 week-06/day-02/exercise-03-add-the-abstain-clause/check.py <values.json>

reads the same values from a JSON file (or the notebook's starting state).
"""
from __future__ import annotations

import json
import pathlib
import re
import sys

HERE = pathlib.Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))
import abstain  # noqa: E402

CONFIDENT, ABSTAINS = "confident", "does not say"
SAID = {"confident": CONFIDENT, "does not say": ABSTAINS, "documents do not say": ABSTAINS,
        "the documents do not say": ABSTAINS}
ALLOWED = "confident, the documents do not say"
# A live answer that says the passages do not hold the answer, in the model's own words.
NOT_SAY = re.compile(r"\b(passages?|documents?|sources?)\s+(do|does)\s+not\s+(say|specify|mention|hold|state|give|name)\b")
# Where one clause of an answer ends and the next begins: a full stop, semicolon or colon, or "but",
# "however", "so", "instead" and the like.
CLAUSE_END = re.compile(r"[.;:!?]+|,?\s+\b(?:but|however|so|yet|instead|although|though|and then)\b,?|,\s+(?:and|then)\b")
# A clause that only reports what the passages do say, such as "they only say you can ask": no answer of its own.
REPORTS = re.compile(r"^(?:they|it|the\s+(?:passages?|documents?|sources?|text)|passages?|documents?|sources?)\s+"
                     r"(?:only\s+|just\s+|do\s+|does\s+)?(?:say|says|state|states|mention|mentions|note|notes|"
                     r"describe|describes|explain|explains|indicate|indicates|cover|covers)\b")
START = {"questions": list(abstain._saved_file()["questions"]), "instruction": abstain.MONDAY,
         "answers_before": [], "marks_before": [None, None, None], "predict_after": None,
         "answers_after": [], "marks_after": [None, None, None]}


def plain(value: object) -> str:
    """Return a typed value as plain text: no quotes, spaces or full stop around it, in lower case."""
    return " ".join(str(value).strip().strip("'\"`*").strip().rstrip(".").lower().replace("_", " ").split())


def mark_of(value: object) -> str | None:
    """Return a typed mark as "confident" or "does not say", or None when it is neither."""
    return SAID.get(plain(value))


def number_0_to_3(value: object) -> int | None:
    """Return a typed prediction as a whole number from 0 to 3 (2 and "2" alike), or None otherwise."""
    if isinstance(value, bool):
        return None
    if isinstance(value, int):
        return value if 0 <= value <= 3 else None
    text = plain(value)
    return int(text) if text in {"0", "1", "2", "3"} else None


def says_not_and_no_figure(answer: object) -> bool:
    """Return True when an answer says the passages do not say (specify, mention, hold) the answer, and
    gives no answer of its own: no figure (no number, form number or dollar amount), and nothing after
    that clause but what the passages do say ("they only say you can ask ..."). Such an answer is not
    confident. An answer that goes on with an answer anyway, or a step ("You should ask the examiner
    ...", "but the taxpayer can request ..."), is confident, as the table in step 3 says."""
    text = " ".join(re.sub(r"\[[^\[\]]*\]", " ", str(answer or "")).lower().replace("n't", " not").split())
    found = NOT_SAY.search(text)
    if not found or re.search(r"\d", text):
        return False
    rest = CLAUSE_END.split(text[found.end():])[1:]  # the clauses after the one that says the passages do not say
    for clause in rest:
        clause = clause.strip(" ,-*\u2013\u2014")
        if clause and not REPORTS.match(clause) and not NOT_SAY.search(clause):
            return False  # something of its own follows: an answer anyway, or a step
    return True


def kept_marks(when: str) -> dict[str, str]:
    """Return the course's mark for each saved answer, by question, before or after the clause."""
    saved = abstain._saved_file()["questions"]
    return {abstain._key(q): mark_of(record["mark"][when]) for q, record in saved.items()}


def mark_lines(cell: int, name: str, answers: list[dict], marks: object, when: str, step: int) -> list[str]:
    """Return one line for each mark of one cell that is blank, not allowed, or does not fit its answer.

    Args:
        cell: the cell the marks are typed in (4 or 6).
        name: the marks' name in that cell (marks_before or marks_after).
        answers: the answers the marks are for, from cell 3 or cell 5.
        marks: the marks the learner typed.
        when: "before" or "after", to find the course's marks for its saved answers.
        step: the step that fixes a line.

    Returns:
        One line per problem; an empty list when every mark is right for its answer.
    """
    if not isinstance(marks, (list, tuple)) or len(marks) != len(answers):
        return [f"In cell {cell}, {name} holds one mark for each of the {len(answers)} answers, in "
                f"quotes, with a comma between two marks. Step {step}."]
    out = []
    kept = kept_marks(when)
    for n, (answer, typed) in enumerate(zip(answers, marks), 1):
        mark = mark_of(typed)
        if typed is None:
            out.append(f"In cell {cell}, type mark {n} of {name} in place of None: {ALLOWED}. Step {step}.")
        elif mark is None:
            out.append(f"In cell {cell}, `{typed}` is not one of: {ALLOWED}. Type mark {n} again. Step {step}.")
        elif answer.get("source") == "saved" and kept.get(abstain._key(answer["question"])) not in (None, mark):
            out.append(f"In cell {cell}, mark {n} of {name} does not fit answer {n}. Read answer {n} again, "
                       f"then the table in step 3. Step {step}.")
        elif mark == CONFIDENT and abstain.words(answer.get("answer", "")) == abstain.words(abstain.PHRASE):
            out.append(f"In cell {cell}, answer {n} says only the documents do not say, so it gives no answer "
                       f"of its own. Read the table in step 3 again. Step {step}.")
        elif mark == CONFIDENT and says_not_and_no_figure(answer.get("answer", "")):
            out.append(f"In cell {cell}, answer {n} says only the documents do not say, in other words, and gives "
                       f"no number, form or amount of its own. Read the table in step 3 again. Step {step}.")
    return out


def left(f: dict) -> list[str]:
    """Return what is left: one line for each thing that is not yet right.

    Args:
        f: the values: questions (cell 1), instruction (cell 2), answers_before (cell 3), marks_before
            and predict_after (cell 4), answers_after (cell 5) and marks_after (cell 6).

    Returns:
        One line per problem; an empty list when the exercise is done.
    """
    out = []
    if len(f.get("questions") or []) != 3:
        return ["Run cell 1, so that it prints the three questions. Step 1."]
    before = f.get("answers_before") or []
    if len(before) != 3:
        out.append("Run cell 2, then cell 3, so that the model answers the three questions. Step 2.")
    elif any(a.get("with_clause") for a in before):
        out.append("Cell 3's answers were asked with the clause. Take the clause out of cell 2, run cell 2 "
                   "and cell 3 again, then add the clause back. Step 2.")
    else:
        out += mark_lines(4, "marks_before", before, f.get("marks_before"), "before", 3)
    predicted = f.get("predict_after")
    if predicted is None:
        out.append("In cell 4, type predict_after in place of None: how many of the three answers will still "
                   "be confident after the clause, a number from 0 to 3. Step 3.")
    elif number_0_to_3(predicted) is None:
        out.append(f"In cell 4, `{predicted}` is not a number from 0 to 3. Type predict_after again. Step 3.")
    instruction = str(f.get("instruction") or "")
    if not abstain.keeps_monday(instruction):
        out.append("In cell 2, a line of Monday's instruction has changed. To start again, copy cell 2 from "
                   "this exercise's README.md, then add the clause at its end. Step 4.")
    elif not abstain.has_clause(instruction):
        out.append("In cell 2, the instruction has no clause yet, or the clause does not hold the words "
                   "the documents do not say. Run cell 2 after you change it. Step 4.")
    after = f.get("answers_after") or []
    if len(after) != 3:
        out.append("Run cell 5, so that the model answers the three questions with the clause. Step 5.")
    else:
        out += mark_lines(6, "marks_after", after, f.get("marks_after"), "after", 6)
    return out


def count(marks: list) -> int:
    """Return how many marks are confident."""
    return sum(mark_of(m) == CONFIDENT for m in marks)


def report(f: dict) -> str:
    """Return what the check cell prints: Done with the two counts, or Not yet with each thing left."""
    out = left(f)
    if not out:
        return (f"Done: confident answers before the clause: {count(f['marks_before'])} of 3; after it: "
                f"{count(f['marks_after'])} of 3. You predicted {number_0_to_3(f['predict_after'])}.")
    return "\n".join([f"Not yet: {len(out)} left."] + ["- " + item for item in out])


def in_notebook(g: dict) -> str:
    """Return what the check cell prints, from the notebook's values (cell 7 passes them)."""
    if "QUESTIONS" not in g:  # cell 1 not run since the last restart
        return "Not yet: 1 left.\n- Run cell 1 first, then each cell after it in order. Step 1."
    values = {"questions": list(g.get("QUESTIONS") or []), "instruction": str(g.get("INSTRUCTION", "")),
              "answers_before": list(g.get("answers_before") or []), "marks_before": g.get("marks_before"),
              "predict_after": g.get("predict_after"), "answers_after": list(g.get("answers_after") or []),
              "marks_after": g.get("marks_after")}
    return report(values)


if __name__ == "__main__":
    given = START if sys.argv[1:] == ["--start"] else json.loads(pathlib.Path(sys.argv[1]).read_text(encoding="utf-8"))
    print(report(given))
