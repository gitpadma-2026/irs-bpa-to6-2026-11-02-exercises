"""The answer set for exercise 1's check, run with no Databricks and no index call (the exercise SOP,
§ Steps step 7). Each case changes the kept answer, values.json, in one way and prints the first line
the check gives it, beside the line it is meant to give. From the course folder:

    python3 week-06/day-02/answers/exercise-01-mark-hits-on-the-evaluation-set/answer_set.py

Exits 1 when any case gets a line other than the one meant for it.
"""
import copy
import json
import sys
from pathlib import Path

HERE = Path(__file__).resolve().parent
EXERCISE = HERE.parent.parent / "exercise-01-mark-hits-on-the-evaluation-set"
sys.path.insert(0, str(EXERCISE))
import check  # noqa: E402

KEPT = json.loads((HERE / "values.json").read_text(encoding="utf-8"))
# Row 4's top 3 when its question was asked in other words in cell 10, live on 2026-12-12 (decisions.md, 6).
ROW_4_REWRITTEN = [{"document": "Publication 556", "section": "30-day letter and 90-day letter"},
                   {"document": "Publication 556", "section": "If you later agree"},
                   {"document": "IRS audits page", "section": "What happens when I agree with the audit findings?"}]


def case(name: str, change, meant: str) -> bool:
    """Run the check on the kept answer with one change; return whether its output holds the line meant."""
    facts = copy.deepcopy(KEPT)
    change(facts)
    out = check.report(facts)
    ok = meant in out
    print(f"{'ok  ' if ok else 'FAIL'} {name}: {out.splitlines()[-1] if out.startswith('Not yet') else out}")
    return ok


def setter(path: list, value):
    def change(f):
        target = f
        for key in path[:-1]:
            target = target[key]
        target[path[-1]] = value
    return change


def both(*changes):
    def change(f):
        for c in changes:
            c(f)
    return change


def remarked(*pairs):
    """Change marks and run cell 8 again with them, so only the mark itself is wrong."""
    def change(f):
        for row, value in pairs:
            key = "marks" if int(row) <= 8 else "marks_own"
            f[key][str(row)] = value
            f["marked_ten"]["marks"][str(row)] = str(value).lower()  # cell 8 keeps marks in lower case
    return change


CASES = [
    ("the kept answer", lambda f: None, "Done: ten rows marked"),
    ("schema left as learner_NN", setter(["schema"], "learner_NN"), "type your schema in place of learner_NN"),
    ("schema typed with its catalog", setter(["schema"], "course.learner_07"), "Done:"),
    ("cell 1 not run", setter(["index_name"], ""), "Run cell 1"),
    ("cell 2 not run", setter(["results"], {}), "Run cell 2"),
    ("all eight marks left None", lambda f: f.update(marks={str(n): None for n in range(1, 9)}), "type hit or miss for each of rows 1 to 8"),
    ("row 3 left None", setter(["marks", "3"], None), "type hit or miss for row 3"),
    ("row 3 typed 'yes'", setter(["marks", "3"], "yes"), "'yes' is not hit or miss"),
    ("row 3 typed 'Hit' in capitals", remarked((3, "Hit")), "Done:"),
    ("row 4 with If You Agree out of its top 3 (cell 10's rewrite), marked hit", setter(["results", "4", "top"], ROW_4_REWRITTEN),
     "Row 4: look again"),
    ("row 1, a hit at 1st place, marked miss", remarked((1, "miss")), "Row 1: look again"),
    ("row 4, a hit at 2nd place, marked miss", remarked((4, "miss")), "Row 4: look again"),
    ("row 6, a hit at 2nd place, marked miss", remarked((6, "miss")), "Row 6: look again"),
    ("all eight marked miss", remarked(*[(n, "miss") for n in range(1, 9)]), "Row 1: look again"),
    ("i_predict left None", setter(["i_predict"], None), "type 0, 1 or 2 for i_predict"),
    ("i_predict typed 3", setter(["i_predict"], 3), "'3' is not 0, 1 or 2"),
    ("i_predict typed '0' in quotes", setter(["i_predict"], "0"), "Done:"),
    ("i_predict 0, a right answer of 0", setter(["i_predict"], 0), "Done:"),
    ("row 9 question left None", setter(["row_9", "question"], None), "type the question of row 9"),
    ("row 9 one of the course's questions", setter(["row_9", "question"], KEPT["questions"][0]["question"].upper()),
     "already in the table"),
    ("row 10 the same question as row 9", setter(["row_10", "question"], KEPT["row_9"]["question"]), "already in the table"),
    ("row 9 section left None", setter(["row_9", "section"], None), "type the section of row 9"),
    ("row 9 section not in the table", setter(["row_9", "section"], "Repeat audits"), "'Repeat audits' is not a section"),
    ("row 9 section in other case and spaces", setter(["row_9", "section"], "  repeat EXAMINATIONS "), "Done:"),
    ("row 9 another document", setter(["row_9", "document"], "IRS audits page"), "choose a passage of Publication 556"),
    ("row 9 section one of the eight's", setter(["row_9", "section"], "Recordings"), "already an expected passage"),
    ("row 10 the same section as row 9", setter(["row_10", "section"], "Repeat examinations"), "already an expected passage"),
    ("row 9 question changed after cell 6 ran", setter(["row_9", "question"], "Can a taxpayer stop a second audit of the same items?"),
     "Run cell 6 again"),
    ("row 9 question changed only in case and end mark", setter(["row_9", "question"], KEPT["row_9"]["question"].lower().rstrip("?")), "Done:"),
    ("row 9 mark left None", setter(["marks_own", "9"], None), "type hit or miss for row 9"),
    ("row 10, a hit, marked miss", remarked((10, "miss")), "Row 10: look again"),
    ("cell 8 not run", setter(["marked_ten"], None), "Run cell 8"),
    ("row 4 fixed after cell 8 ran with it wrong", setter(["marked_ten", "marks", "4"], "miss"), "Run cell 8 again"),
    ("cell 8 run over eight rows only", setter(["marked_ten", "rows"], 8), "Run cell 8 again"),
]

if __name__ == "__main__":
    results = [case(*c) for c in CASES]
    print(f"{sum(results)} of {len(results)} cases got the line meant for them.")
    sys.exit(0 if all(results) else 1)
