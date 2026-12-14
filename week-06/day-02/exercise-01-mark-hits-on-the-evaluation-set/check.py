"""The done check for exercise 1. In Databricks, cell 9 of the notebook runs it: it reads the rows each
search cell returned, your ten marks, your two questions and the marking cell's last run, and the
course's passages table for the sections you named. It compares each mark with the search's own
top 3: a hit when the expected passage is among them by document and section. Without Databricks,
from the course folder:

    python3 week-06/day-02/exercise-01-mark-hits-on-the-evaluation-set/check.py --start
    python3 week-06/day-02/exercise-01-mark-hits-on-the-evaluation-set/check.py <facts.json>

reads the same facts from a JSON file (or the notebook's starting state). No index is called.
"""
import json
import sys
from pathlib import Path

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))
import evaluation  # noqa: E402  (the names and the hit rule; nothing here calls the workspace)

COURSE_DOCUMENT = "Publication 556"  # the course's document, which every index holds


def start_facts() -> dict:
    """Return the notebook's starting state: nothing run, nothing typed."""
    questions = json.loads((HERE / evaluation.SET_COPY).read_text(encoding="utf-8"))["questions"]
    questions = sorted((q for q in questions if q.get("expected_section")), key=lambda q: q["question_id"])[:8]
    return {"schema": "learner_NN", "index_name": "", "questions": [dict(q, row=n) for n, q in enumerate(questions, 1)],
            "results": {}, "marks": {str(n): None for n in range(1, 9)}, "i_predict": None,
            "row_9": {"question": None, "document": COURSE_DOCUMENT, "section": None},
            "row_10": {"question": None, "document": COURSE_DOCUMENT, "section": None},
            "own_results": {}, "marks_own": {"9": None, "10": None}, "marked_ten": None, "sections": []}


def mark_line(row: int, value: object, top: list[dict], expected: dict, cell: int, step: int) -> str | None:
    """Return the line for one mark, or None when the mark is right.

    Args:
        row: the row number.
        value: the mark as typed.
        top: the row's top 3, as its search cell returned them.
        expected: the row, with expected_document and expected_section.
        cell: the cell the mark is typed in.
        step: the step that marks it.

    Returns:
        A line that says what to do, or None.
    """
    if value is None or not str(value).strip():
        return f"In cell {cell}, type hit or miss for row {row}. Step {step}."
    typed = str(value).strip().strip("'\"").lower()
    if typed not in ("hit", "miss"):
        return f"In cell {cell}, '{value}' is not hit or miss: type one of them for row {row}. Step {step}."
    if (typed == "hit") != evaluation.is_hit(expected, top):
        return (f"Row {row}: look again. Compare its expected passage with each of its three passages, "
                f"by document and section, then change its mark in cell {cell}. Step {step}.")
    return None


def left(f: dict) -> list[str]:
    """Return what is left: one line for each thing that is not yet right.

    Args:
        f: the facts: schema and index_name (cell 1), questions (the eight rows, cell 1), results
            ({row: {"question", "top"}} from cell 2), marks (cell 3, rows 1 to 8), i_predict, row_9 and
            row_10 (cell 6), own_results (cell 6's search), marks_own (cell 7, rows 9 and 10),
            marked_ten (what cell 8 returned, or None), sections ([document, section] of each passage
            of the course's passages table).

    Returns:
        One line per problem; an empty list when the exercise is done.
    """
    out = []
    schema = evaluation.schema_name(f["schema"])
    if not schema or schema.lower() == "learner_nn":
        return ["In cell 1, type your schema in place of learner_NN, then run cell 1. Step 1."]
    if not str(f.get("index_name") or "").strip() or len(f.get("questions") or []) != 8:
        return ["Run cell 1: it chooses your index and gives the eight questions. Step 1."]
    questions = {int(q["row"]): q for q in f["questions"]}
    results = {int(k): v for k, v in (f.get("results") or {}).items()}

    # Rows 1 to 8: cell 2's search, cell 3's marks.
    marks = {int(k): v for k, v in (f.get("marks") or {}).items()}
    if any(len(results.get(n, {}).get("top", [])) != evaluation.TOP for n in questions):
        out.append("Run cell 2: it searches the eight questions. Step 2.")
    elif all(marks.get(n) is None for n in questions):
        out.append("In cell 3, type hit or miss for each of rows 1 to 8. Step 3.")
    else:
        for n in sorted(questions):
            line = mark_line(n, marks.get(n), results[n]["top"], questions[n], 3, 3)
            if line:
                out.append(line)

    # Rows 9 and 10: cell 6's questions and their search, cell 7's marks.
    predict = str(f.get("i_predict") if f.get("i_predict") is not None else "").strip().strip("'\"")
    if not predict:
        out.append("In cell 6, type 0, 1 or 2 for i_predict before you run it: how many of your two will be hits? Step 5.")
    elif predict not in ("0", "1", "2"):
        out.append(f"In cell 6, '{f.get('i_predict')}' is not 0, 1 or 2: type how many of your two will be hits. Step 5.")
    course_questions = {evaluation.fingerprint(q["question"]) for q in questions.values()}
    sections = f.get("sections") or []
    own_results = {int(k): v for k, v in (f.get("own_results") or {}).items()}
    marks_own = {int(k): v for k, v in (f.get("marks_own") or {}).items()}
    own = {}
    for n in (9, 10):
        typed = f.get(f"row_{n}") or {}
        question = str(typed.get("question") or "").strip()
        document = str(typed.get("document") or "").strip()
        section = str(typed.get("section") or "").strip()
        if not question:
            out.append(f"In cell 6, type the question of row {n}. Step 5.")
            continue
        if evaluation.fingerprint(question) in course_questions or (
                n == 10 and evaluation.fingerprint(question) == evaluation.fingerprint((f.get("row_9") or {}).get("question"))):
            out.append(f"In cell 6, row {n}'s question is already in the table: write a question of your own. Step 5.")
            continue
        if not section:
            out.append(f"In cell 6, type the section of row {n}'s expected passage. Step 5.")
            continue
        if not evaluation.same(document, COURSE_DOCUMENT):
            out.append(f"In cell 6, '{document}' for row {n}: choose a passage of {COURSE_DOCUMENT}, the course's document. Step 5.")
            continue
        if not any(evaluation.same(d, document) and evaluation.same(s, section) for d, s in sections):
            out.append(f"In cell 6, '{section}' is not a section of {COURSE_DOCUMENT}: copy it from cell 5's table. Step 5.")
            continue
        if any(evaluation.same(q["expected_section"], section) for q in questions.values()) or (
                n == 10 and evaluation.same(section, (f.get("row_9") or {}).get("section"))):
            out.append(f"In cell 6, row {n}'s section is already an expected passage in the table: choose another passage. Step 5.")
            continue
        searched = own_results.get(n, {})
        if evaluation.fingerprint(searched.get("question")) != evaluation.fingerprint(question) \
                or len(searched.get("top", [])) != evaluation.TOP:
            out.append(f"Run cell 6 again: it has not searched row {n}'s question as it is now. Step 5.")
            continue
        own[n] = {"expected_document": document, "expected_section": section}
        line = mark_line(n, marks_own.get(n), searched["top"], own[n], 7, 6)
        if line:
            out.append(line)

    # Cell 8: the marking cell over all ten, run with the marks as they are now.
    ten = f.get("marked_ten")
    now = {n: str(v).strip().strip("'\"").lower() for n, v in {**marks, **marks_own}.items() if v is not None}
    if out:  # cell 8 saves nothing while a row is blank, so its line waits for the rows above
        return out
    if not ten:
        out.append("Run cell 8: it prints the ten rows and the hit rate over ten. Step 7.")
    elif int(ten.get("rows", 0)) != 10 or {int(k): v for k, v in ten.get("marks", {}).items()} != now:
        out.append("Run cell 8 again: it has not marked all ten rows as they are now. Step 7.")
    return out


def report(f: dict) -> str:
    """Return what the check cell prints: Done, or Not yet with each thing left."""
    out = left(f)
    if not out:
        ten = f["marked_ten"]
        return (f"Done: ten rows marked hit or miss on {f['index_name'].strip()}, "
                f"and the hit rate over ten is {ten['hits']} of 10.")
    return "\n".join([f"Not yet: {len(out)} left."] + ["- " + item for item in out])


def in_notebook(g: dict, spark) -> str:
    """Return what cell 9 prints, from the notebook's values and the workspace."""
    if "schema" not in g or "index_name" not in g:  # cell 1 not run since the last restart
        return "Not yet: 1 left.\n- Run cell 1 first: it gives what this check reads. Step 1."
    try:
        sections = evaluation.course_sections(spark)
    except Exception:  # the course's passages table cannot be read: the section check then names it
        sections = []
    facts = {"schema": g["schema"], "index_name": str(g.get("index_name", "")), "questions": g.get("questions") or [],
             "results": g.get("results") or {}, "marks": g.get("marks") or {}, "i_predict": g.get("i_predict"),
             "row_9": g.get("row_9") or {}, "row_10": g.get("row_10") or {},
             "own_results": g.get("own_results") or {}, "marks_own": g.get("marks_own") or {},
             "marked_ten": g.get("marked_ten"), "sections": sections}
    return report(facts)


if __name__ == "__main__":
    given = start_facts() if sys.argv[1:] == ["--start"] else json.loads(Path(sys.argv[1]).read_text(encoding="utf-8"))
    print(report(given))
