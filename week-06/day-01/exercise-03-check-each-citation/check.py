"""The done check for exercise 3. In Databricks, cell 7 of the notebook runs it: it reads your question,
the top 3 that cell 2 found, the answer that cell 3 saved and your marks in cells 4 and 6, and compares
the planted answer's marks with the course's. It never calls the model or the index. Without Databricks,
from the course folder:

    python3 week-06/day-01/exercise-03-check-each-citation/check.py --start
    python3 week-06/day-01/exercise-03-check-each-citation/check.py <values.json>

reads the same values from a JSON file (or the notebook's starting state).
"""
from __future__ import annotations

import json
import pathlib
import re
import sys

HERE = pathlib.Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))
import grounded  # noqa: E402

MARKS = ("found", "not found", "not returned")
PLANTED_MARKS = ["found", "not found", "not returned"]  # the course's marks for the planted answer's 3 claims
FAILURES = {"failure_not_found": ("4", "not found"),        # "The model answers beyond the passages."
            "failure_not_returned": ("5", "not returned")}  # "A citation names a passage the search never returned."
START = {"question": "", "top3": [], "answer": "", "my_marks": ["", ""], "planted_marks": ["", "", ""],
         "failure_not_found": "", "failure_not_returned": ""}


def plain(value: object) -> str:
    """Return a typed value as plain text: no quotes, spaces or full stop around it, in lower case."""
    return " ".join(str(value).strip().strip("'\"`").strip().rstrip(".").lower().replace("_", " ").split())


def place(cites: str) -> str:
    """Return a citation's document and section in one form, to compare it with a passage's."""
    return plain(cites).replace(" ,", ",")


def returned(cites: str, top3: set[str]) -> bool:
    """Return True when every passage a claim cites is in the top 3. A claim that cites two passages,
    "document, section; document, section", is not returned when either one is not."""
    return all(place(c) in top3 for c in cites.split(";"))


def left(f: dict) -> list[str]:
    """Return what is left: one line for each thing that is not yet right.

    Args:
        f: the values: question (cell 2), top3 (cell 2's passages, nearest first), answer (cell 3),
            my_marks (cell 4), planted_marks, failure_not_found and failure_not_returned (cell 6).

    Returns:
        One line per problem; an empty list when the exercise is done.
    """
    out = []
    if not str(f.get("question", "")).strip():
        out.append("In cell 2, type a question between the quotes. Then run cells 2 and 3. Step 2.")
    elif not str(f.get("answer", "")).strip() or not f.get("top3"):
        out.append("Run cell 2. Then run cell 3, so that the model answers your question. Step 3.")
    else:
        top3 = {place(f"{p['document']}, {p['section']}") for p in f["top3"]}
        mine = grounded.claims(f["answer"], f["top3"])
        marks = [plain(m) for m in f.get("my_marks", [])]
        if len(marks) != len(mine):
            out.append(f"In cell 4, type {grounded.count(len(mine), 'mark')}, one for each claim cell 3 printed. "
                       f"Cell 4 has {len(marks)}. Step 4.")
        for n, (claim, mark) in enumerate(zip(mine, marks), 1):
            if mark not in MARKS:
                out.append(f"In cell 4, mark {n} is empty or not one of: found, not found, not returned. Step 4.")
            elif claim["cites"] == "none" and mark == "found":
                out.append(f"In cell 4, claim {n} cites no passage, so no passage says it. Read the table again. "
                           "Step 4.")
            elif claim["cites"] != "none" and returned(claim["cites"], top3) != (mark != "not returned"):
                out.append(f"In cell 4, check mark {n} against cell 2's top 3: is the passage that claim {n} "
                           "cites among them? Read the table again. Step 4.")
    record = grounded.planted()
    given = [plain(m) for m in f.get("planted_marks", [])]
    if len(given) != len(PLANTED_MARKS):
        out.append(f"In cell 6, type {len(PLANTED_MARKS)} marks, one for each claim of the planted answer. Step 6.")
    else:
        for n, (mark, kept) in enumerate(zip(given, PLANTED_MARKS), 1):
            if mark not in MARKS:
                out.append(f"In cell 6, mark {n} is empty or not one of: found, not found, not returned. Step 6.")
            elif mark != kept:
                out.append(f"In cell 6, mark {n} is not right. Look for the passage that planted claim {n} cites "
                           "in cell 5's top 3. Then use the table in step 4. Step 6.")
    for name, (kept, mark) in FAILURES.items():
        if re.sub(r"^(failure|number)\s*", "", plain(f.get(name, ""))) != kept:
            out.append(f"In cell 6, {name} is empty or not right. It is the number of the failure that the planted "
                       f"claim you marked {mark} shows. Read the five failures in step 6 again. Step 6.")
    return out


def report(f: dict) -> str:
    """Return what the check cell prints: Done, or Not yet with each thing left."""
    out = left(f)
    if not out:
        n = len(grounded.claims(f["answer"], f["top3"]))
        return (f"Done: {grounded.count(n, 'claim')} of your answer marked, and the planted claim 3 caught: it cites "
                "Publication 556, Recordings, which the search did not return.")
    return "\n".join([f"Not yet: {len(out)} left."] + ["- " + item for item in out])


def in_notebook(g: dict) -> str:
    """Return what the check cell prints, from the notebook's values (cell 7 passes them)."""
    if "INDEX" not in g:  # cell 1 not run since the last restart
        return "Not yet: 1 left.\n- Run cell 1 first, then each cell after it in order. Step 1."
    values = {"question": str(g.get("QUESTION", "")), "top3": g.get("top3") or [],
              "answer": str(g.get("answer", "")), "my_marks": list(g.get("my_marks", [])),
              "planted_marks": list(g.get("planted_marks", [])),
              **{name: str(g.get(name, "")) for name in FAILURES}}
    return report(values)


if __name__ == "__main__":
    given = START if sys.argv[1:] == ["--start"] else json.loads(pathlib.Path(sys.argv[1]).read_text(encoding="utf-8"))
    print(report(given))
