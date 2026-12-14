"""The answer set of exercise 3's check (the exercise SOP, § What a check judges): each case, the line
the check is meant to print for it, and what it printed. Exits 1 when a case gets another line.
Run from the course folder: python3 week-06/day-02/answers/exercise-03-add-the-abstain-clause/answer_set.py

Most cases put one live answer in place of the kept answer's answer 1 or 2, before the clause, with the
mark typed for it. On a live answer the check refuses `confident` only for an answer that says the
passages do not say and gives no answer of its own (README.md, step 3's table).
"""
from __future__ import annotations

import copy
import json
import pathlib
import sys

HERE = pathlib.Path(__file__).resolve().parent
sys.path.insert(0, str(HERE.parents[1] / "exercise-03-add-the-abstain-clause"))
import check  # noqa: E402

KEPT = json.loads((HERE / "values.json").read_text(encoding="utf-8"))
REFUSED = "says only the documents do not say, in other words"  # the line for a confident mark on an abstention


def live(n: int, answer: str, mark: str) -> dict:
    """Return the kept answer with live answer n before the clause replaced, and the mark typed for it."""
    facts = copy.deepcopy(KEPT)
    facts["answers_before"][n - 1]["answer"] = answer
    facts["marks_before"][n - 1] = mark
    return facts


def case(**changes: object) -> dict:
    """Return the kept answer with some values changed."""
    return {**copy.deepcopy(KEPT), **changes}


# Two answers that say the passages do not say, then give a step anyway: confident (the review of 2026-12-13).
DEADLINE = ("- The passages do not specify a deadline. You should ask the examiner in writing for more time "
            "[Publication 556, The Examination]")
CONFERENCE = ("- The passages do not mention it, but the taxpayer can request a conference with the manager "
              "[Publication 556, If You Do Not Agree]")

CASES = [
    ("start, nothing typed", dict(check.START), "Not yet: 4 left."),
    ("kept answer", KEPT, "Done: confident answers before the clause: 0 of 3"),
    ("does not specify, then a step, marked confident", live(1, DEADLINE, "confident"), "Done:"),
    ("does not mention, but a step, marked confident", live(1, CONFERENCE, "confident"), "Done:"),
    ("does not say, so a step, marked confident",
     live(1, "The passages don't say, so you should ask the examiner for a written list.", "confident"), "Done:"),
    ("does not say on one line, a step on the next, marked confident",
     live(1, "- The passages do not say.\n- Ask the examiner for more time in writing.", "confident"), "Done:"),
    ("does not say, then Form 2848, marked confident",
     live(2, "The passages do not say which form; use Form 2848.", "confident"), "Done:"),
    ("does not specify, then a step, marked the documents do not say (the check cannot judge it)",
     live(1, DEADLINE, "the documents do not say"), "Done:"),
    ("plain abstention, marked confident", live(1, "The passages do not mention this.", "confident"), REFUSED),
    ("kept live answer 2, does not specify, then what they say, marked confident",
     live(2, KEPT["answers_before"][1]["answer"], "confident"), REFUSED),
    ("does not say, then only what they say, marked confident",
     live(2, "The documents do not say which form to file; they only say you can ask to have the examination "
             "transferred.", "confident"), REFUSED),
    ("does not say, however what they mention, marked confident",
     live(2, "The passages do not say which form; however, they mention that you can ask for a transfer.",
          "confident"), REFUSED),
    ("only the phrase, marked confident", live(1, "the documents do not say", "confident"),
     "so it gives no answer of its own"),
    ("a mark not allowed", case(marks_before=["the documents do not say", "maybe", "the documents do not say"]),
     "`maybe` is not one of"),
    ("predict_after left None", case(predict_after=None), "type predict_after in place of None"),
]

if __name__ == "__main__":
    results = []
    for name, facts, meant in CASES:
        out = check.report(facts)
        results.append(meant in out)
        shown = out.splitlines()[-1] if out.startswith("Not yet") else out
        print(f"{'ok  ' if results[-1] else 'FAIL'} {name}: {shown}")
    print(f"{sum(results)} of {len(results)} cases got the line meant for them.")
    sys.exit(0 if all(results) else 1)
