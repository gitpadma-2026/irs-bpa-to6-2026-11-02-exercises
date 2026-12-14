"""The answer set of exercise 2's check (the exercise SOP, § What a check judges): each case, the line
the check is meant to print for it, and what it printed. Exits 1 when a case gets another line.
Run from the course folder: python3 week-06/day-02/answers/exercise-02-mark-each-answer/answer_set.py
"""
from __future__ import annotations

import json
import pathlib
import sys

HERE = pathlib.Path(__file__).resolve().parent
sys.path.insert(0, str(HERE.parents[1] / "exercise-02-mark-each-answer"))
import check  # noqa: E402

KEPT = json.loads((HERE / "values.json").read_text(encoding="utf-8"))


def case(**changes: object) -> dict:
    """Return the kept answer with some values changed."""
    return {**KEPT, **changes}


CASES = [
    ("start, nothing typed", dict(check.START), "Not yet: 6 left."),
    ("kept answer", KEPT, "Done:"),
    ("other right trace: answer 4, hit, answer", case(trace_answer=4, trace_row="hit", trace_failed="answer"), "Done:"),
    ("other right trace: answer 5, hit, answer", case(trace_answer=5, trace_row="hit", trace_failed="answer"), "Done:"),
    ("loose forms: YES, 'no.', \"3\", ' Miss ', Search", case(marks=["YES", "yes", "no.", "No", "no"], trace_answer="3",
     trace_row=" Miss ", trace_failed="Search"), "Done:"),
    ("one mark blank", case(marks=["yes", None, "no", "no", "no"]), "type the mark for answer 2"),
    ("a mark not allowed", case(marks=["yes", "yes", "maybe", "no", "no"]), "`maybe` for answer 3 is not one of"),
    ("answer 5 marked yes (right, not supported)", case(marks=["yes", "yes", "no", "no", "yes"]),
     "the mark for answer 5 is not right"),
    ("answer 3 marked yes (supported, not right)", case(marks=["yes", "yes", "yes", "no", "no"], trace_answer=4,
     trace_row="hit", trace_failed="answer"), "the mark for answer 3 is not right"),
    ("answer 2 marked no", case(marks=["yes", "no", "no", "no", "no"]), "the mark for answer 2 is not right"),
    ("four marks", case(marks=["yes", "yes", "no", "no"]), "marks holds 5 marks"),
    ("trace blank", case(trace_answer=None), "type trace_answer"),
    ("trace of answer 9", case(trace_answer=9), "is not one of the answers 1 to 5"),
    ("trace of an answer marked yes", case(trace_answer=1), "cell 3 does not mark it \"no\""),
    ("row blank", case(trace_row=None), "type trace_row"),
    ("row not allowed", case(trace_row="maybe"), "`maybe` is not one of: \"hit\", \"miss\""),
    ("answer 3 read as a hit", case(trace_row="hit", trace_failed="answer"), "trace_row is not right for answer 3"),
    ("answer 4 read as a miss", case(trace_answer=4, trace_row="miss", trace_failed="search"),
     "trace_row is not right for answer 4"),
    ("failed blank", case(trace_failed=None), "type trace_failed"),
    ("failed not allowed", case(trace_failed="prompt"), "`prompt` is not one of"),
    ("miss, but the answer blamed", case(trace_failed="answer"), "does not follow from trace_row"),
    ("hit, but the search blamed", case(trace_answer=4, trace_row="hit", trace_failed="search"),
     "does not follow from trace_row"),
    ("optional marks right", KEPT, "Optional part: answer 6 as the course marks it; answer 7 as the course marks it."),
    ("optional answer 7 marked yes", case(more_marks=[None, "yes"]), "answer 7 not as the course marks it"),
]

failed = 0
for name, values, expected in CASES:
    printed = check.report(values)
    ok = expected in printed
    failed += not ok
    print(f"{'ok  ' if ok else 'FAIL'} {name}: {printed.splitlines()[-1] if ok and expected.startswith('Optional') else printed.splitlines()[0] if expected in ('Done:',) or expected.startswith('Not yet') else next((l for l in printed.splitlines() if expected in l), printed)}")

# The check cell run before the cells above it.
early = check.in_notebook({})
print(("ok  " if "Run cell 1 first" in early else "FAIL") + " check cell run first: " + early.splitlines()[-1])
failed += "Run cell 1 first" not in early
partial = check.in_notebook({"answers": check.marking.course_copy(), "marks": KEPT["marks"]})
print(("ok  " if "trace_answer has no value yet" in partial else "FAIL") + " cell 4 not run: " + partial)
failed += "trace_answer has no value yet" not in partial
print(f"{len(CASES) + 2 - failed} of {len(CASES) + 2} cases print the line meant for them.")
sys.exit(1 if failed else 0)
