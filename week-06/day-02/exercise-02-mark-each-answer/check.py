"""The done check for exercise 2. In Databricks, cell 5 of the notebook runs it: it reads your marks in
cell 3 and your trace in cell 4, and compares them with the course's marks for the saved answers. It
never calls the model, the index or a table. Without Databricks, from the course folder:

    python3 week-06/day-02/exercise-02-mark-each-answer/check.py --start
    python3 week-06/day-02/exercise-02-mark-each-answer/check.py <values.json>

reads the same values from a JSON file (or the notebook's starting state).
"""
from __future__ import annotations

import json
import pathlib
import sys

HERE = pathlib.Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))
import marking  # noqa: E402

# The course's mark for each saved answer: yes is right and supported, no is not. Answers 6 and 7 are
# the optional part. The reason for each is in the answer folder's decisions.md.
KEPT = {1: "yes", 2: "yes", 3: "no", 4: "no", 5: "no", 6: "yes", 7: "no"}
EXERCISE = [1, 2, 3, 4, 5]
OPTIONAL = [6, 7]
START = {"marks": [None, None, None, None, None], "trace_answer": None, "trace_row": None,
         "trace_failed": None, "more_marks": [None, None]}
CELLS = {"marks": 3, "trace_answer": 4, "trace_row": 4, "trace_failed": 4}


def plain(value: object) -> str:
    """Return a typed value as plain text: no quotes, spaces or full stop around it, in lower case."""
    return " ".join(str(value).strip().strip("'\"`").strip().rstrip(".").lower().split())


def row_of(answer: dict) -> str:
    """Return "hit" when the answer's expected passage is among its top 3, else "miss"."""
    expected = (answer["expected_passage"]["document"], answer["expected_passage"]["section"])
    return "hit" if expected in [(p["document"], p["section"]) for p in answer["top3"]] else "miss"


def number(value: object) -> int | None:
    """Return a typed answer number as a whole number, or None when it is not one."""
    if isinstance(value, bool):
        return None
    try:
        return int(plain(value))
    except ValueError:
        return None


def left(f: dict, answers: list[dict]) -> list[str]:
    """Return what is left: one line for each thing that is not yet right.

    Args:
        f: the values: marks (cell 3), trace_answer, trace_row and trace_failed (cell 4).
        answers: the saved answers, as cell 1 read them.

    Returns:
        One line per problem; an empty list when the exercise is done.
    """
    out = []
    by_id = {int(a["answer_id"]): a for a in answers}
    marks = f.get("marks")
    mine: dict[int, str] = {}
    if not isinstance(marks, (list, tuple)) or len(marks) != len(EXERCISE):
        out.append(f"In cell 3, marks holds {len(EXERCISE)} marks, one for each of answers 1 to 5. "
                   "Copy cell 3 again from the README. Step 3.")
    else:
        for n, mark in zip(EXERCISE, marks):
            if mark is None:
                out.append(f"In cell 3, type the mark for answer {n}: \"yes\" or \"no\". Step 3.")
            elif plain(mark) not in ("yes", "no"):
                out.append(f"In cell 3, `{mark}` for answer {n} is not one of: \"yes\", \"no\". Step 3.")
            else:
                mine[n] = plain(mark)
                if mine[n] != KEPT[n]:
                    out.append(f"In cell 3, the mark for answer {n} is not right. Show answer {n} in cell 2. "
                               "Compare it with its expected answer. Then read each claim word by word in its "
                               "cited passage. Step 3.")
    chosen = f.get("trace_answer")
    n = number(chosen)
    if chosen is None:
        out.append("In cell 4, type trace_answer: the number of an answer you marked \"no\". Step 4.")
        return out
    if n not in EXERCISE:
        out.append(f"In cell 4, `{chosen}` is not one of the answers 1 to 5. Type the number of an answer you "
                   "marked \"no\". Step 4.")
        return out
    if mine.get(n) != "no":
        out.append(f"In cell 4, trace_answer is answer {n}, and cell 3 does not mark it \"no\". Trace an "
                   "answer you marked \"no\". Step 4.")
        return out
    row = f.get("trace_row")
    actual = row_of(by_id[n])
    if row is None:
        out.append(f"In cell 4, type trace_row: \"hit\" or \"miss\" for answer {n}. Step 4.")
    elif plain(row) not in ("hit", "miss"):
        out.append(f"In cell 4, `{row}` is not one of: \"hit\", \"miss\". Step 4.")
    elif plain(row) != actual:
        out.append(f"In cell 4, trace_row is not right for answer {n}. Show answer {n} in cell 2. Is its "
                   "expected passage among its top 3? Step 4.")
    failed = f.get("trace_failed")
    if failed is None:
        out.append("In cell 4, type trace_failed: \"search\" or \"answer\". Step 4.")
    elif plain(failed) not in ("search", "answer"):
        out.append(f"In cell 4, `{failed}` is not one of: \"search\", \"answer\". Step 4.")
    elif plain(row) in ("hit", "miss") and plain(failed) != {"miss": "search", "hit": "answer"}[plain(row)]:
        out.append(f"In cell 4, trace_failed does not follow from trace_row, \"{plain(row)}\". Read the table "
                   "in step 4 again. Step 4.")
    return out


def optional(f: dict) -> str:
    """Return a line on the optional marks for answers 6 and 7, or nothing when none is typed."""
    more = f.get("more_marks")
    if not isinstance(more, (list, tuple)) or all(m is None for m in more):
        return ""
    said = []
    for n, mark in zip(OPTIONAL, more):
        if mark is None:
            continue
        verdict = "as the course marks it" if plain(mark) == KEPT[n] else "not as the course marks it"
        said.append(f"answer {n} {verdict}")
    return "Optional part: " + "; ".join(said) + "."


def report(f: dict, answers: list[dict] | None = None) -> str:
    """Return what the check cell prints: Done, or Not yet with each thing left."""
    answers = answers or marking.course_copy()
    out = left(f, answers)
    extra = optional(f)
    if not out:
        n = number(f["trace_answer"])
        row = plain(f["trace_row"])
        failed = plain(f["trace_failed"])
        right = sum(1 for k in EXERCISE if KEPT[k] == "yes")
        text = (f"Done: 5 answers marked, {right} right and supported and {5 - right} not. "
                f"Answer {n} traced: a {row}, so the {failed} failed.")
    else:
        text = "\n".join([f"Not yet: {len(out)} left."] + ["- " + item for item in out])
    return text + ("\n" + extra if extra else "")


def in_notebook(g: dict) -> str:
    """Return what the check cell prints, from the notebook's values (cell 5 passes them)."""
    if "answers" not in g:  # cell 1 not run since the last restart
        return "Not yet: 1 left.\n- Run cell 1 first, then each cell after it in order. Step 1."
    missing = [name for name in CELLS if name not in g]
    if missing:
        return (f"Not yet: {missing[0]} has no value yet. Run each cell above this one, from cell 1 down, "
                "then this one.")
    values = {name: g.get(name) for name in START}
    return report(values, g["answers"])


if __name__ == "__main__":
    given = START if sys.argv[1:] == ["--start"] else json.loads(pathlib.Path(sys.argv[1]).read_text(encoding="utf-8"))
    print(report(given))
