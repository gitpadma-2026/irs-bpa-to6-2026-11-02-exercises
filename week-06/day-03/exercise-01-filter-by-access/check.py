"""The done check for exercise 1. In Databricks, cell 6 of the notebook runs it: it reads the question
(cell 1), the two askers' top 3 with no filter (cell 2), the labels you typed (cell 3), the two askers'
top 3 with the filter (cell 4) and the access test's result (cell 5). It never searches the index.
Without Databricks, from the course folder:

    python3 week-06/day-03/exercise-01-filter-by-access/check.py --start
    python3 week-06/day-03/exercise-01-filter-by-access/check.py <values.json>

reads the same values from a JSON file (or the notebook's starting state).
"""
from __future__ import annotations

import json
import pathlib
import sys

HERE = pathlib.Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))
import access  # noqa: E402

GROUP_WITH = access.ASKERS["analyst"]["group"]
GROUP_WITHOUT = access.ASKERS["examiner"]["group"]
START = {"question": access.QUESTION, "before": [], "labels": {GROUP_WITH: None, GROUP_WITHOUT: None},
         "after": [], "test_result": None}


def label_lines(group: str, typed: object, should: set[str], why: str) -> list[str]:
    """Return one line for each problem with one group's labels in cell 3.

    Args:
        group: the group's name.
        typed: what cell 3 holds for the group.
        should: the labels the group may read.
        why: who the group is, in words, for the message.

    Returns:
        One line per problem; an empty list when the labels are right.
    """
    if typed is None:
        return [f"In cell 3, type the labels of the group {group} in place of None. Step 3."]
    if not isinstance(typed, (list, tuple)) or not all(isinstance(x, str) for x in typed):
        return [f"In cell 3, the labels of the group {group} are a list: each label in quotes, commas "
                f"between, inside square brackets. Step 3."]
    out = []
    for label in typed:
        if label not in access.LABELS_IN_COLUMN:
            out.append(f"In cell 3, `{label}` is not a label the access_label column holds. The column holds "
                       f"restricted and public, in lower case, and the filter matches them exactly. Step 3.")
    typed_set = {x for x in typed if x in access.LABELS_IN_COLUMN}
    if not out and typed_set != should:
        if "restricted" in typed_set and "restricted" not in should:
            out.append(f"In cell 3, the group {group} holds restricted, but {why}. Read the table in step 3 "
                       f"again. Step 3.")
        else:
            out.append(f"In cell 3, the group {group} is missing a label: {why}. Read the table in step 3 "
                       f"again. Step 3.")
    return out


def left(f: dict) -> list[str]:
    """Return what is left: one line for each thing that is not yet right.

    Args:
        f: the values: question (cell 1), before (cell 2), labels (cell 3), after (cell 4) and
            test_result (cell 5).

    Returns:
        One line per problem; an empty list when the exercise is done.
    """
    out = []
    if not f.get("question"):
        return ["Run cell 1, so that it prints the index, the question and the two askers. Step 1."]
    before = f.get("before") or []
    if len(before) != 2 or any(r.get("labels") is not None for r in before):
        out.append("Run cell 2, so that each asker searches with no filter. Step 2.")
    labels = f.get("labels")
    if labels is None:  # cell 3 has not run since the notebook was opened
        return out + ["Run cell 3, then each cell after it in order. Step 3."]
    if not isinstance(labels, dict):
        return out + ["In cell 3, LABELS holds the two groups and their labels. To start again, copy cell 3 "
                      "from this exercise's README.md. Step 3."]
    label_problems = label_lines(GROUP_WITH, labels.get(GROUP_WITH), {"restricted", "public"},
                                 "the procedures analyst's group may read restricted and public passages")
    label_problems += label_lines(GROUP_WITHOUT, labels.get(GROUP_WITHOUT), {"public"},
                                  "the examiner's group may read public passages only")
    out += label_problems
    after = f.get("after") or []
    if label_problems:
        return out
    by_asker = {r.get("asker"): r for r in after}
    if len(after) != 2 or any(by_asker.get(a, {}).get("labels") is None
                              or set(by_asker[a]["labels"]) != set(labels[by_asker[a]["group"]])
                              for a in ("analyst", "examiner")):
        out.append("Run cell 4 after cell 3, so that each asker searches with the labels cell 3 holds now. Step 4.")
    else:
        examiner = by_asker["examiner"]["top3"]
        if not examiner:
            out.append("In cell 4, no passage came back to the examiner. Tell the trainer. Step 4.")
        elif any(p.get("access_label") == "restricted" for p in examiner):
            out.append("In cell 4, a restricted passage still came back to the examiner. Run cell 3, then "
                       "cell 4 again. Step 4.")
    test = f.get("test_result")
    if not isinstance(test, dict) or test.get("labels") is None \
            or set(test["labels"]) != set(labels[GROUP_WITHOUT]):
        out.append("Run cell 5, the access test, after cell 3, so that it searches with the labels cell 3 "
                   "holds now. Step 5.")
    elif not test.get("passed"):
        out.append("In cell 5, the access test failed: a restricted passage came back to the examiner. Read "
                   "the table in step 3, run cell 3, then cells 4 and 5 again. Step 5.")
    return out


def report(f: dict) -> str:
    """Return what the check cell prints: Done with what the filter changed, or Not yet with each thing left."""
    out = left(f)
    if not out:
        analyst = next(r for r in f["after"] if r["asker"] == "analyst")
        kept = sum(p.get("access_label") == "restricted" for p in analyst["top3"])
        held = f"{kept} restricted passage" + ("" if kept == 1 else "s")
        return (f"Done: no restricted passage in the examiner's top 3; the procedures analyst's top 3 holds "
                f"{held}; the access test passed on {f['test_result']['questions']} questions.")
    return "\n".join([f"Not yet: {len(out)} left."] + ["- " + item for item in out])


def in_notebook(g: dict) -> str:
    """Return what the check cell prints, from the notebook's values (cell 6 passes them)."""
    if "QUESTION" not in g:  # cell 1 not run since the last restart
        return "Not yet: 1 left.\n- Run cell 1 first, then each cell after it in order. Step 1."
    values = {"question": g.get("QUESTION"), "before": list(g.get("before") or []), "labels": g.get("LABELS"),
              "after": list(g.get("after") or []), "test_result": g.get("test_result")}
    return report(values)


if __name__ == "__main__":
    given = START if sys.argv[1:] == ["--start"] else json.loads(pathlib.Path(sys.argv[1]).read_text(encoding="utf-8"))
    print(report(given))
