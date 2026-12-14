"""The done check for exercise 1. In Databricks, cell 7 of the notebook runs it: it reads your two
questions (cell 2), the measure (cell 3), your five marks (cell 4), how you sorted each miss (cell 5)
and the run (cell 6). It never calls the model, the index or a table. Without Databricks, from the
course folder:

    python3 week-06/day-04/exercise-01-measure-the-whole-assistant/check.py --start
    python3 week-06/day-04/exercise-01-measure-the-whole-assistant/check.py <values.json>

reads the same values from a JSON file (or the notebook's starting state).
"""
from __future__ import annotations

import json
import pathlib
import sys

HERE = pathlib.Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))
import lab  # noqa: E402

RIGHT, NOT = "right and supported", "not"
SAID = {"right and supported": RIGHT, "not": NOT}  # the week marks right AND supported; one alone is not a mark
SECTIONS = {p["section"] for book in lab.saved()["top"].values() for ranked in book.values() for p in ranked}
START = {"own": [{"question": None, "expected_section": None}, {"question": None, "expected_section": None}],
         "result": None, "marks": {n: None for n in lab.marked()}, "search_part": [], "answer_part": [],
         "kept": False}
# The course's marks for its saved answers, read against each answer's passage and expected answer.
KEPT_MARKS = {1: RIGHT, 4: RIGHT, 6: RIGHT, 11: NOT, 15: RIGHT}


def plain(value: object) -> str:
    """Return a typed value as plain text: no quotes or full stop around it, in lower case."""
    return " ".join(str(value).strip().strip("'\"`*").strip().rstrip(".").lower().split())


def mark_of(value: object) -> str | None:
    """Return a typed mark as "right and supported" or "not", or None when it is neither."""
    return SAID.get(plain(value))


def marked_share(marks: dict) -> float | None:
    """Return the share of the five marked answers that are right and supported, or None if one is blank."""
    values = [mark_of(v) for v in (marks or {}).values()]
    if len(values) != 5 or None in values:
        return None
    return round(sum(v == RIGHT for v in values) / 5, 2)


def lab_twin(question: object) -> int | None:
    """Return the number of the lab's question that a typed question copies word for word, or None.

    Case, spaces and punctuation are ignored.
    """
    typed = lab.words(question)
    for q in lab.questions():
        if lab.words(q["question"]) == typed:
            return q["question_id"]
    return None


def measured_own(result: dict) -> list[tuple]:
    """Return the own questions a measure ran, each as (question, expected section)."""
    return [(r["question"], r.get("expected_section")) for r in result["rows"] if r.get("own")]


def misses(result: dict, marks: dict) -> dict[int, str]:
    """Return each miss and the part it belongs to, by the rule of step 5.

    The search's: the expected passage is not among the passages returned. The answer's: the passage
    was returned and the answer you marked is not right and supported; or a question the documents
    cannot answer got an answer of its own.
    """
    out = {}
    for r in result["rows"]:
        n = r["question_id"]
        if r.get("hit") is False:
            out[n] = "search"
        elif r.get("hit") and n in marks and mark_of(marks[n]) == NOT:
            out[n] = "answer"
        elif r.get("abstained") is False:
            out[n] = "answer"
    return out


def numbers(values: object) -> list[int] | None:
    """Return a typed list of question numbers as whole numbers, or None if it is not one."""
    if not isinstance(values, (list, tuple)):
        return None
    out = []
    for v in values:
        try:
            out.append(int(str(v).strip()))
        except ValueError:
            return None
    return out


def left(f: dict) -> list[str]:
    """Return what is left: one line for each thing that is not yet right."""
    out = []
    own = f.get("own") or []
    if not isinstance(own, (list, tuple)) or len(own) != 2:
        out.append("In cell 2, MY_QUESTIONS holds two questions, each with its expected section. Step 2.")
    else:
        for n, row in enumerate(own, 1):
            if not isinstance(row, dict) or not str(row.get("question") or "").strip():
                out.append(f"In cell 2, type question {n} in place of None, in quotes. Step 2.")
            elif lab_twin(row["question"]) is not None:
                out.append(f"In cell 2, question {n} is the lab's question {lab_twin(row['question'])}, word for word. "
                           "Write a question of your own, in your own words. Step 2.")
            elif not str(row.get("expected_section") or "").strip():
                out.append(f"In cell 2, type the expected section of question {n}: the section of Publication 556 "
                           "that holds its answer. Step 2.")
            elif row.get("expected_section") not in SECTIONS and plain(row["expected_section"]) not in {plain(s) for s in SECTIONS}:
                out.append(f"In cell 2, `{row['expected_section']}` is not a section of Publication 556 as the index "
                           f"holds it. Copy the section's name from a passage the measure printed. Step 2.")
    result = f.get("result")
    if not result:
        return out + ["Run cell 3, so that it measures the assistant. Step 3."]
    if (isinstance(own, (list, tuple)) and not lab.saved_in_use(result)
            and measured_own(result) != [(q["question"], q["expected_section"]) for q in lab.own_questions(own)]):
        out.append("Run cell 3 again: it measured different questions than cell 2 holds now. Run cell 2, then "
                   "cell 3. Step 3.")
    marks = f.get("marks") or {}
    for n in lab.marked():
        typed = marks.get(n, marks.get(str(n)))
        if typed is None:
            out.append(f"In cell 4, type the mark of question {n} in place of None: right and supported, or not. Step 4.")
        elif mark_of(typed) is None:
            out.append(f"In cell 4, `{typed}` is not one of the two marks: \"right and supported\" or \"not\". An answer "
                       f"that is right but not supported is \"not\". Type question {n}'s mark again. Step 4.")
        elif lab.saved_in_use(result) and KEPT_MARKS.get(n) != mark_of(typed):
            out.append(f"In cell 4, the mark of question {n} does not fit its answer. Read its answer and its passages "
                       "again, then the table in step 4. Step 4.")
    marks = {int(k): v for k, v in marks.items()}
    found = misses(result, marks) if not any("Step 4." in line for line in out) else {}
    search_part, answer_part = numbers(f.get("search_part")), numbers(f.get("answer_part"))
    if search_part is None or answer_part is None:
        out.append("In cell 5, search_part and answer_part are lists of question numbers, such as [11, 12]. Step 5.")
    elif found:
        for n, part in sorted(found.items()):
            typed = "search" if n in search_part else "answer" if n in answer_part else None
            if typed is None:
                out.append(f"In cell 5, question {n} is a miss: put its number in search_part or answer_part. Step 5.")
            elif typed != part:
                out.append(f"In cell 5, question {n} is in {typed}_part. Read its passages again: is its expected "
                           "passage among them? Step 5.")
        for n in set(search_part + answer_part) - set(found):
            out.append(f"In cell 5, question {n} is not a miss. Take it out. Step 5.")
    if not f.get("kept"):
        out.append("Run cell 6, so that the numbers are kept as a run. Step 6.")
    return out


def report(f: dict) -> str:
    """Return what the check cell prints: Done with the three numbers, or Not yet with each thing left."""
    out = left(f)
    if not out:
        r = f["result"]
        return (f"Done: hit rate {r['hit_rate']:.2f}; marked right and supported {marked_share(f['marks']):.2f}; "
                f"says \"the documents do not say\" {r['abstain_share']:.2f}. "
                f"Misses: {len(f['search_part'])} the search's, {len(f['answer_part'])} the answer's.")
    return "\n".join([f"Not yet: {len(out)} left."] + ["- " + item for item in out])


def in_notebook(g: dict) -> str:
    """Return what the check cell prints, from the notebook's values (cell 7 passes them)."""
    if "QUESTIONS" not in g:
        return "Not yet: 1 left.\n- Run cell 1 first, then each cell after it in order. Step 1."
    values = {"own": g.get("MY_QUESTIONS"), "result": g.get("RESULT"), "marks": g.get("MARKS") or {},
              "search_part": g.get("search_part"), "answer_part": g.get("answer_part"),
              "kept": "RUN" in g and (g.get("RUN") is not None or lab.saved_in_use(g.get("RESULT") or {}))}
    return report(values)


if __name__ == "__main__":
    if sys.argv[1:] == ["--start"]:
        given = START
    else:
        given = json.loads(pathlib.Path(sys.argv[1]).read_text(encoding="utf-8"))
        given["marks"] = {int(k): v for k, v in (given.get("marks") or {}).items()}
        if given.get("result") == "saved":  # the kept answer measures from the saved copy
            given["result"] = lab.measure(dict(lab.WORKING), lab.questions(), marked=lab.marked(),
                                          use_saved=True, show=False)
    print(report(given))
