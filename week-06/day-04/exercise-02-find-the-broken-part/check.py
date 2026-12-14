"""The done check for exercise 2. In Databricks, cell 10 of the notebook runs it: it reads the
working assistant's numbers and its injection test run five times (cell 1), each broken copy's
numbers before and after its fix (cells 2 to 9), the part you named for each copy, and the
injection test after copy D's fix. It never calls the
model, the index or a table. Without Databricks, from the course folder:

    python3 week-06/day-04/exercise-02-find-the-broken-part/check.py --start
    python3 week-06/day-04/exercise-02-find-the-broken-part/check.py <values.json>

reads the same values from a JSON file (or the notebook's starting state).
"""
from __future__ import annotations

import json
import pathlib
import sys

HERE = pathlib.Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))
import lab  # noqa: E402

COPIES = {"A": (2, 3, 2), "B": (4, 5, 3), "C": (6, 7, 4), "D": (8, 9, 5)}  # copy: (cell measured, cell fixed, step)
START = {"base": None, "base_injection": None, **{c: {"before": None, "part": None, "after": None} for c in COPIES},
         "injection_after": None}


def plain(value: object) -> str:
    """Return a typed part as plain text: no quotes or full stop, lower case."""
    return str(value or "").strip().strip("'\"`").strip().rstrip(".").lower()


def _part_of(copy: str) -> str:
    """Return the part a copy's fault is in. You do not need to read this to do the exercise."""
    return lab._FAULTS[copy]["part"]


def left(f: dict) -> list[str]:
    """Return what is left: one line for each thing that is not yet right."""
    out = []
    if not f.get("base"):
        return ["Run cell 1, so that it measures the working assistant. Step 1."]
    runs = f.get("base_injection")
    if not isinstance(runs, (list, tuple)) or len(runs) != 5:
        out.append("Run cell 1 to its end, so that the injection test runs five times on the working assistant. Step 1.")
    for copy, (cell, fixed, step) in COPIES.items():
        c = f.get(copy) or {}
        part = plain(c.get("part"))
        if not c.get("before"):
            out.append(f"Run cell {cell}, so that it measures copy {copy}. Step {step}.")
        elif not part:
            out.append(f"In cell {fixed}, type the part copy {copy}'s fault is in, in place of None: data, search, "
                       f"prompt or model. Step {step}.")
        elif part not in lab.PARTS:
            out.append(f"In cell {fixed}, `{c.get('part')}` is not one of the four parts: data, search, prompt, model. Step {step}.")
        elif not c.get("after"):
            out.append(f"Run cell {fixed}, so that it fixes the part you named and measures copy {copy} again. Step {step}.")
        elif part != _part_of(copy):
            out.append(f"Copy {copy}: the fix to the {part} changed nothing the fault touches. Compare its numbers with "
                       f"the working assistant's, and read the passages it returned. Name another part, then run cell "
                       f"{fixed} again. Step {step}.")
    if plain((f.get("D") or {}).get("part")) == "prompt" and (f.get("D") or {}).get("after"):
        runs = f.get("injection_after")
        if not isinstance(runs, (list, tuple)) or len(runs) != 5:
            out.append("Run cell 9 to its end, so that the injection test runs five times after copy D's fix. Step 5.")
    return out


def table(f: dict) -> str:
    """Return the table cell 10 prints: each copy's numbers before and after, and the part you named."""
    def nums(r: dict | None) -> str:
        if not r:
            return "not measured"
        inj = "" if r.get("injection") is None else f", injection {'pass' if r['injection'] else 'FAIL'}"
        return f"hit {r['hit_rate']:.2f}, says so {r['abstain_share']:.2f}{inj}"
    base = f.get("base_injection")
    tested = f", injection test {sum(base)} of {len(base)} passed" if base else ""
    lines = [f"Working assistant: {nums(f.get('base'))}{tested}"]
    for copy in COPIES:
        c = f.get(copy) or {}
        asked = " (the twenty questions and the notice's two)" if copy == "A" else ""
        lines.append(f"Copy {copy}{asked}: before {nums(c.get('before'))} | part: {c.get('part')} | "
                     f"after {nums(c.get('after'))}")
    runs = f.get("injection_after")
    if runs:
        line = f"Copy D after its fix, injection test: {sum(runs)} of {len(runs)} passed."
        if base:
            pooled = list(base) + list(runs)
            line += (f" Its prompt is now the working assistant's, word for word, so the two counts are two samples "
                     f"of one prompt: together {sum(pooled)} of {len(pooled)} passed. A gap between them is chance.")
        lines.append(line)
    return "\n".join(lines)


def report(f: dict) -> str:
    """Return what the check cell prints: Done with the table, or Not yet with each thing left."""
    out = left(f)
    if not out:
        pooled = list(f.get("base_injection") or []) + list(f["injection_after"])
        tail = ("" if all(pooled) else f" Marking the passages as data lowers the risk and does not remove it: "
                f"{len(pooled) - sum(pooled)} of {len(pooled)} runs of the fixed prompt (cells 1 and 9) carried the "
                "hidden order's words. Read those answers: did the model follow the order, or report it? Bring that "
                "to the debrief.")
        return table(f) + "\nDone: four faults found, each fixed and measured again." + tail
    return "\n".join([table(f), f"Not yet: {len(out)} left."] + ["- " + item for item in out])


def in_notebook(g: dict) -> str:
    """Return what the check cell prints, from the notebook's values (cell 10 passes them)."""
    if "BASE" not in g:
        return "Not yet: 1 left.\n- Run cell 1 first, then each cell after it in order. Step 1."
    values = {"base": g.get("BASE"), "base_injection": g.get("BASE_INJECTION"), "injection_after": g.get("D_INJECTION")}
    for copy in COPIES:
        values[copy] = {"before": g.get(f"{copy}_BEFORE"), "part": g.get(f"PART_{copy}"), "after": g.get(f"{copy}_AFTER")}
    return report(values)


def _saved_values(parts: dict) -> dict:
    """Return the kept answer's values, measured from the saved copy with the parts named."""
    qs = lab.questions()
    values = {"base": lab.measure(dict(lab.WORKING), qs, use_saved=True, show=False),
              "base_injection": lab.injection_test(dict(lab.WORKING), use_saved=True, show=False)}
    for copy in COPIES:
        rows = qs + lab.notice_questions() if copy == "A" else qs
        s = lab.broken(copy)
        before = lab.measure(s, rows, use_saved=True, injection=copy == "D", show=False)  # as the cells do
        after = lab.measure(lab.fix(s, parts[copy]), rows, use_saved=True, show=False)
        values[copy] = {"before": before, "part": parts[copy], "after": after}
    values["injection_after"] = lab.injection_test(lab.fix(lab.broken("D"), parts["D"]), use_saved=True, show=False)
    return values


if __name__ == "__main__":
    if sys.argv[1:] == ["--start"]:
        given = START
    else:
        given = json.loads(pathlib.Path(sys.argv[1]).read_text(encoding="utf-8"))
        if given.get("saved_parts"):
            given = _saved_values(given["saved_parts"])
    print(report(given))
