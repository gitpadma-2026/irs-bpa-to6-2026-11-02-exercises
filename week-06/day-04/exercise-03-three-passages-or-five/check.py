"""The done check for exercise 3. In Databricks, cell 6 of the notebook runs it: it reads the two
measures and their runs (cells 2 and 3), your choice and your sentence (cell 5). It never calls the
model, the index or a table. Without Databricks, from the course folder:

    python3 week-06/day-04/exercise-03-three-passages-or-five/check.py --start
    python3 week-06/day-04/exercise-03-three-passages-or-five/check.py <values.json>

reads the same values from a JSON file (or the notebook's starting state).
"""
from __future__ import annotations

import json
import pathlib
import re
import sys

HERE = pathlib.Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))
import lab  # noqa: E402

START = {"three": None, "five": None, "kept_three": False, "kept_five": False, "choice": None, "why": None}


def numbers_of(result: dict) -> set[str]:
    """Return the two numbers cell 4 prints for one run: its hit rate and its share that says so."""
    return {f"{result['hit_rate']:.2f}", f"{result['abstain_share']:.2f}"}


def decimals(why: str) -> list[str]:
    """Return each number with two decimals in a sentence, as cell 4 prints it: .94 reads as 0.94."""
    return ["0" + n if n.startswith(".") else n for n in re.findall(r"(?<![\d.])\d*\.\d{2}(?!\d)", why)]


def number_lines(why: str, three: dict, five: dict) -> list[str]:
    """Return a line for each number in WHY that is not this run's, and for a run WHY names no number of."""
    out = []
    named = decimals(why)
    for n in dict.fromkeys(named):
        if n not in numbers_of(three) | numbers_of(five):
            out.append(f"In cell 5, WHY names {n}, which is not in cell 4's printout for this run. Copy each number "
                       "from cell 4. Step 5.")
    for k, run in ((3, three), (5, five)):
        if not set(named) & numbers_of(run):
            out.append(f"In cell 5, WHY names no number of the run with {k} passages. Name its hit rate or its share "
                       "that says \"the documents do not say\", as cell 4 prints them, such as "
                       f"{run['hit_rate']:.2f}. Step 5.")
    return out


def left(f: dict) -> list[str]:
    """Return what is left: one line for each thing that is not yet right."""
    out = []
    three, five = f.get("three"), f.get("five")
    if not three or three["settings"]["k"] != 3:
        out.append("Run cell 2, so that it measures the assistant with 3 passages. Step 2.")
    elif not f.get("kept_three"):
        out.append("Cell 2 measured, but its run was not kept. Run cell 2 again to its end. Step 2.")
    if not five or five["settings"]["k"] != 5:
        out.append("Run cell 3, so that it measures the assistant with 5 passages. Step 3.")
    elif not f.get("kept_five"):
        out.append("Cell 3 measured, but its run was not kept. Run cell 3 again to its end. Step 3.")
    choice = f.get("choice")
    if choice is None:
        out.append("In cell 5, type CHOICE in place of None: 3 or 5, the number of passages you keep. Step 5.")
    elif str(choice).strip() not in {"3", "5"}:
        out.append(f"In cell 5, `{choice}` is not 3 or 5. Type CHOICE again, with no quotes. Step 5.")
    why = str(f.get("why") or "").strip()
    if not why:
        out.append("In cell 5, type WHY in place of None: one sentence, in quotes, that names the numbers your choice "
                   "rests on. Step 5.")
    elif len(why.split()) < 8:
        out.append("In cell 5, WHY is shorter than a sentence. Say which numbers you compared and what they showed. Step 5.")
    elif three and five and three["settings"]["k"] == 3 and five["settings"]["k"] == 5:
        out += number_lines(why, three, five)
    return out


def report(f: dict) -> str:
    """Return what the check cell prints: Done with the choice, or Not yet with each thing left."""
    out = left(f)
    if not out:
        return (f"Done: you keep {f['choice']} passages. 3 passages: hit rate {f['three']['hit_rate']:.2f}; "
                f"5 passages: hit rate {f['five']['hit_rate']:.2f}. Your reason: {f['why']}")
    return "\n".join([f"Not yet: {len(out)} left."] + ["- " + item for item in out])


def in_notebook(g: dict) -> str:
    """Return what the check cell prints, from the notebook's values (cell 6 passes them)."""
    if "QUESTIONS" not in g:
        return "Not yet: 1 left.\n- Run cell 1 first, then each cell after it in order. Step 1."
    three, five = g.get("THREE"), g.get("FIVE")
    values = {"three": three, "five": five,
              "kept_three": "RUN_THREE" in g and (g["RUN_THREE"] is not None or lab.saved_in_use(three or {})),
              "kept_five": "RUN_FIVE" in g and (g["RUN_FIVE"] is not None or lab.saved_in_use(five or {})),
              "choice": g.get("CHOICE"), "why": g.get("WHY")}
    return report(values)


if __name__ == "__main__":
    if sys.argv[1:] == ["--start"]:
        given = START
    else:
        given = json.loads(pathlib.Path(sys.argv[1]).read_text(encoding="utf-8"))
        if given.get("three") == "saved":
            qs = lab.questions()
            given["three"] = lab.measure(dict(lab.WORKING, k=3), qs, use_saved=True, show=False)
            given["five"] = lab.measure(dict(lab.WORKING, k=5), qs, use_saved=True, show=False)
    print(report(given))
