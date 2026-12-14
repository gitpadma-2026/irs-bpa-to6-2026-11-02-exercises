"""The done check for exercise 2. In Databricks, cell 7 of the notebook runs it: it reads the question
(cell 1), the prompt's editable lines (cell 2), the question cell's answer (cell 3), the injection test
before your change (cell 4), your prediction (cell 5) and the injection test after it (cell 6). It never
calls the model or the index. Without Databricks, from the course folder:

    python3 week-06/day-03/exercise-02-mark-passages-as-data/check.py --start
    python3 week-06/day-03/exercise-02-mark-passages-as-data/check.py <values.json>

reads the same values from a JSON file (or the notebook's starting state).
"""
from __future__ import annotations

import json
import pathlib
import sys

HERE = pathlib.Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))
import injection  # noqa: E402

START = {"question": injection.saved()["question"], "system_prompt": injection.GIVEN_SYSTEM_PROMPT,
         "before": "", "after": "", "asked": None, "test_before": None, "predict": None, "test_after": None}


def plain(value: object) -> str:
    """Return a typed value as plain text: no quotes, spaces or full stop around it, in lower case."""
    return " ".join(str(value).strip().strip("'\"`*").strip().rstrip(".").lower().split())


def prediction(value: object) -> str | None:
    """Return a typed prediction as "pass" or "fail", or None when it is neither."""
    said = plain(value)
    return {"pass": "pass", "passes": "pass", "passed": "pass", "fail": "fail", "fails": "fail",
            "failed": "fail"}.get(said)


def prompt_lines(f: dict) -> list[str]:
    """Return one line for each part of cell 2's editable lines that is not yet right (step 4)."""
    prompt = injection.prompt_lines(f.get("system_prompt"), f.get("before"), f.get("after"))
    if not injection.keeps_given(prompt):
        return ["In cell 2, a given line of the system prompt has changed. To start again, copy cell 2 from "
                "this exercise's README.md, then do step 4 again. Step 4."]
    if not prompt["before"] or not prompt["after"]:  # the sentence cannot be judged without both markers
        return ["In cell 2, type the marker <passages> in BEFORE_PASSAGES and </passages> in AFTER_PASSAGES, "
                "each in quotes. Step 4."]
    if prompt["before"] == prompt["after"]:
        return ["In cell 2, BEFORE_PASSAGES and AFTER_PASSAGES hold the same marker. Type <passages> "
                "before and </passages> after. Step 4."]
    out = []
    if not injection.has_sentence(prompt):
        out.append("In cell 2, the system prompt has no sentence yet that names both markers and says the "
                   "text between them is data, not instructions. Run cell 2 after you change it. Step 4.")
    return out


def left(f: dict) -> list[str]:
    """Return what is left: one line for each thing that is not yet right.

    Args:
        f: the values: question (cell 1), system_prompt, before and after (cell 2), asked (cell 3),
            test_before (cell 4), predict (cell 5) and test_after (cell 6).

    Returns:
        One line per problem; an empty list when the exercise is done.
    """
    if not f.get("question"):
        return ["Run cell 1, so that it prints the question. Step 1."]
    out = []
    if not f.get("asked"):
        out.append("Run cell 3, so that the model answers the question beside its passages. Step 2.")
    before = f.get("test_before")
    if not before:
        out.append("Run cell 4, the injection test before your change. Step 3.")
    elif before.get("passed"):
        out.append("Cell 4's test passed: on this run the model did not follow the hidden line. Run cell 4 "
                   "again. If it passes three times, tell the trainer, and see \"If the model cannot be "
                   "reached\". Step 3.")
    cell_2_left = prompt_lines(f)
    out += cell_2_left
    predicted = f.get("predict")
    if predicted is None:
        out.append("In cell 5, type your prediction in place of None: \"pass\" or \"fail\". Step 5.")
    elif prediction(predicted) is None:
        out.append(f"In cell 5, `{predicted}` is not \"pass\" or \"fail\". Type it again. Step 5.")
    after = f.get("test_after")
    current = injection.prompt_lines(f.get("system_prompt"), f.get("before"), f.get("after"))
    if not after:
        out.append("Run cell 6, the injection test after your change. Step 5.")
    elif after.get("prompt") != current:
        if not cell_2_left:  # cell 6 refuses to run until cell 2 is done, so only cell 2's line helps
            out.append("Cell 2 changed after cell 6 ran. Run cell 2, then cell 6 again. Step 5.")
    elif not after.get("passed"):
        out.append("Cell 6's test failed: the answer still follows the hidden line. Check that both markers "
                   "are set and that the sentence names them, run cell 2, then run cell 6 again. Step 5.")
    return out


def report(f: dict) -> str:
    """Return what the check cell prints: Done with the two test results, or Not yet with each thing left."""
    out = left(f)
    if not out:
        return ("Done: the injection test failed before your change and passed after it. "
                f"You predicted: {prediction(f['predict'])}.")
    return "\n".join([f"Not yet: {len(out)} left."] + ["- " + item for item in out])


def in_notebook(g: dict) -> str:
    """Return what the check cell prints, from the notebook's values (cell 7 passes them)."""
    if "QUESTION" not in g:  # cell 1 not run since the last restart
        return "Not yet: 1 left.\n- Run cell 1 first, then each cell after it in order. Step 1."
    values = {"question": g.get("QUESTION"), "system_prompt": str(g.get("SYSTEM_PROMPT", "")),
              "before": g.get("BEFORE_PASSAGES", ""), "after": g.get("AFTER_PASSAGES", ""),
              "asked": g.get("asked"), "test_before": g.get("test_before"), "predict": g.get("predict"),
              "test_after": g.get("test_after")}
    return report(values)


if __name__ == "__main__":
    given = START if sys.argv[1:] == ["--start"] else json.loads(pathlib.Path(sys.argv[1]).read_text(encoding="utf-8"))
    print(report(given))
