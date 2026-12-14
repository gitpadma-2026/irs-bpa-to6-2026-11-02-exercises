"""Given code for exercise 2: read the saved answers and show one of them.

The notebook's cells call these functions. You do not need to read this file to do the exercise.

- load() takes the rows that cell 1 read from course.procedures.saved_answers, or None, and returns
  the course's saved answers. When the table is not there, or holds other rows, it uses the course's
  copy beside this file, saved_answers.json, and says so. Outside Databricks it always does.
- show() returns one answer as cell 2 prints it: its question, expected passage, expected answer,
  the sections of the top 3 the search returned, the answer's claims and the text of each passage
  it cites. Every passage of the course is from one document, Publication 556.
"""
from __future__ import annotations

import json
import pathlib

HERE = pathlib.Path(__file__).resolve().parent
EXERCISE = 5  # answers 1 to 5 are the exercise; answers 6 and 7 are the optional part


def course_copy() -> list[dict]:
    """Return the course's saved answers from saved_answers.json, in their order.

    Returns:
        One dictionary per answer, with answer_id, question, expected_passage, expected_answer,
        top3, answer and cited.
    """
    return json.loads((HERE / "saved_answers.json").read_text(encoding="utf-8"))["answers"]


def _plain(value: object) -> object:
    """Return a table value as the course's copy holds it: a JSON text becomes a list or a dictionary,
    and a Spark row becomes a dictionary."""
    if isinstance(value, str) and value.strip()[:1] in "[{":
        return json.loads(value)
    if hasattr(value, "asDict"):
        return _plain(value.asDict(recursive=True))
    if isinstance(value, dict):
        return {k: _plain(v) for k, v in value.items()}
    if isinstance(value, list):
        return [_plain(v) for v in value]
    return value


def _same(rows: list[dict], copy: list[dict]) -> bool:
    """Return True when the table's rows hold the same answers as the course's copy."""
    def key(row: dict) -> tuple:
        return (int(row["answer_id"]), " ".join(str(row["answer"]).split()))
    try:
        return sorted(key(r) for r in rows) == sorted(key(r) for r in copy)
    except (KeyError, TypeError, ValueError):
        return False


def load(rows: list[dict] | None, table: str) -> list[dict]:
    """Return the saved answers, from the table's rows when they match the course's copy.

    Args:
        rows: the rows cell 1 read from the table, or None when it could not read them.
        table: the table's name, for the line this prints.

    Returns:
        The saved answers, in the order of their answer_id.
    """
    copy = course_copy()
    rows = [_plain(r) for r in rows] if rows else None
    if rows and _same(rows, copy):
        answers = sorted(rows, key=lambda r: int(r["answer_id"]))
        print(f"Read the saved answers from {table}.")
    else:
        answers = copy
        print(f"These are the course's saved answers, from saved_answers.json: {table} is not there yet, "
              "or holds other answers.")
    for a in answers[:EXERCISE]:
        print(f"{a['answer_id']}. {a['question']}")
    return answers


def _label(passage: dict) -> str:
    """Return a passage's document and section, as a citation names them."""
    return f"{passage['document']}, {passage['section']}"


def show(answers: list[dict], number: int) -> str:
    """Return one saved answer as cell 2 prints it.

    Args:
        answers: the saved answers from load().
        number: the answer's number, 1 to 7.

    Returns:
        The answer's lines, or a line that says which numbers there are.
    """
    found = [a for a in answers if str(a["answer_id"]) == str(number).strip()]
    if not found:
        return f"There is no answer {number}. Type a number from 1 to {len(answers)}."
    a = found[0]
    lines = [f"Answer {a['answer_id']}. Question: {a['question']}",
             f"Expected passage: {_label(a['expected_passage'])}",
             f"Expected answer: {a['expected_answer']}",
             "Top 3 the search returned, nearest first: "
             + " | ".join(p["section"] for p in a["top3"]),
             "The answer's claims, one on each line:"]
    lines += ["  " + line for line in str(a["answer"]).splitlines()]
    for p in a["cited"]:
        lines.append(f"Its cited passage, {p['section']}: " + " ".join(str(p["text"]).split()))
    return "\n".join(lines)
