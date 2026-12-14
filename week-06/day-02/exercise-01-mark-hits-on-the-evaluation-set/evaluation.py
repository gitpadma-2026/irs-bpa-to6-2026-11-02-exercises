"""Given code for exercise 1: the notebook's cells run it. You do not need to read it.

It holds the course's names (the search endpoint's index names, the evaluation set, the passages
table), the given search function, the tables the cells show, and the marking cell's work: it
counts the hit rate from your marks and saves your marks to your table, evaluation_marks. It
does not decide whether a row is a hit: you do, and check.py compares your marks with the search.
"""
import json
import re
from datetime import datetime, timezone
from pathlib import Path

COURSE_PASSAGES = "course.procedures.passages"  # the course's passages table
EVALUATION_SET = "course.procedures.evaluation_questions"  # the course's evaluation set of procedure questions
TRAINER_INDEX = "course.trainer.passages_index"  # the trainer's shared index, the fallback
SET_COPY = "evaluation_questions.json"  # a copy of the course's eight rows, beside this notebook
COLUMNS = ["passage_id", "document", "section", "text", "access_label"]  # the columns of every passages table
TOP = 3  # the search returns the 3 nearest passages, nearest first, as the grounded prompt carries them
EXERCISE = "exercise-01"  # the value of the column exercise in your marks table, for this exercise's rows


def schema_name(schema: str) -> str:
    """Return your schema without its catalog: course.learner_07 and learner_07 both give learner_07.

    Args:
        schema: the schema as typed in cell 1.

    Returns:
        The schema's name alone, without spaces or quotes.
    """
    name = str(schema).strip().strip("'\"`").strip()
    return name[len("course."):] if name.lower().startswith("course.") else name


def same(a: object, b: object) -> bool:
    """Return True when two names are the same, ignoring case and extra spaces.

    Args:
        a: a document or section name.
        b: another one.

    Returns:
        Whether they name the same thing.
    """
    return " ".join(str(a).split()).lower() == " ".join(str(b).split()).lower()


def is_hit(row: dict, top: list[dict]) -> bool:
    """Return True when the row's expected passage is among the top 3, by document and section.

    Args:
        row: a row with expected_document and expected_section.
        top: the passages the search returned, nearest first.

    Returns:
        Whether the expected passage is among them.
    """
    return any(same(p["document"], row["expected_document"]) and same(p["section"], row["expected_section"])
               for p in top[:TOP])


_CLIENT = None


def client():
    """Return the AI Search client of the workspace, made once, with its sign-in notice turned off."""
    global _CLIENT
    if _CLIENT is None:
        from databricks.ai_search.client import AISearchClient

        _CLIENT = AISearchClient(disable_notice=True)
    return _CLIENT


def index_ready(index_name: str) -> tuple[bool, str]:
    """Return whether an index is ready, and the state the workspace gives.

    Args:
        index_name: the index's three-part name.

    Returns:
        (ready, state); (False, "not found") when there is no such index or it cannot be read.
    """
    try:
        status = client().get_index(index_name=index_name).describe().get("status", {})
    except Exception:  # no index of that name, or no permission to read it
        return False, "not found"
    return bool(status.get("ready")), str(status.get("detailed_state", ""))


def load_questions(spark) -> tuple[list[dict], str]:
    """Return the course's first eight rows with an expected passage, by question_id, numbered 1 to 8, and where they came from.

    Args:
        spark: the notebook's Spark session.

    Returns:
        (rows, source): each row has row, question, expected_document, expected_section and expected_answer.
    """
    keys = ["question_id", "question", "expected_document", "expected_section", "expected_answer"]
    try:
        found = (spark.table(EVALUATION_SET).where("expected_section IS NOT NULL")
                 .orderBy("question_id").limit(8).collect())
        rows, source = [{k: r[k] for k in keys} for r in found], EVALUATION_SET
    except Exception:  # the table is not there yet: the copy beside the notebook holds the same rows
        copy = json.loads((Path(__file__).resolve().parent / SET_COPY).read_text(encoding="utf-8"))["questions"]
        rows = sorted((q for q in copy if q.get("expected_section")), key=lambda q: q["question_id"])[:8]
        source = SET_COPY
    return [dict(r, row=n) for n, r in enumerate(rows, 1)], source


def start(spark, schema: str) -> tuple[str, list[dict]]:
    """What cell 1 runs: make your schema if it is not there, choose the index, load the eight questions.

    Args:
        spark: the notebook's Spark session.
        schema: your schema, such as learner_07.

    Returns:
        (index_name, questions): the index the search cells use, and the eight rows of the evaluation set.
    """
    schema = schema_name(schema)
    spark.sql(f"CREATE SCHEMA IF NOT EXISTS course.{schema}")  # your marks table is saved there
    own = f"course.{schema}.passages_index"
    ready, state = index_ready(own)
    if ready:
        index_name = own
        print(f"You search: {own}, your own index. It is ready.")
    else:
        index_name = TRAINER_INDEX
        print(f"Your own index, {own}, is not ready ({state}).")
        print(f"You search: {TRAINER_INDEX}, the trainer's shared index. Mark it the same way.")
    questions, source = load_questions(spark)
    print(f"The evaluation set: {len(questions)} questions with an expected passage, from {source}.")
    return index_name, questions


def search(question: str, index_name: str) -> list[dict]:
    """The given search function: return the top 3 passages for a question, nearest first.

    Args:
        question: a question, in words.
        index_name: the index's three-part name.

    Returns:
        Three passages, nearest first, each a dict with passage_id, document, section, text and access_label.
    """
    found = client().get_index(index_name=index_name).similarity_search(
        query_text=question, columns=COLUMNS, num_results=TOP, disable_notice=True,
        filters={"access_label": ["public"]})  # only public passages: later in the week an index may also hold restricted ones
    names = [c["name"] for c in found["manifest"]["columns"]]
    return [{k: v for k, v in zip(names, row) if k in COLUMNS} for row in found["result"].get("data_array", [])]


def search_rows(rows: list[dict], index_name: str) -> dict[int, dict]:
    """Search each row's question once and keep what came back.

    Args:
        rows: rows with row and question.
        index_name: the index the cells search.

    Returns:
        {row number: {"question": the question searched, "top": the 3 passages, nearest first}}.
    """
    return {r["row"]: {"question": r["question"], "top": search(r["question"], index_name)} for r in rows}


def passage_name(p: dict) -> str:
    """Return a passage's name as the tables show it: its document, then its section."""
    return f"{p['document']}: {p['section']}"


def search_table(rows: list[dict], results: dict[int, dict]):
    """Return the table a search cell shows: each row's question, its expected passage and its top 3.

    Args:
        rows: the rows searched.
        results: what search_rows returned for them.

    Returns:
        A pandas table with the columns row, question, expected passage, 1st, 2nd and 3rd.
    """
    import pandas as pd

    lines = []
    for r in rows:
        top = results.get(r["row"], {}).get("top", [])
        names = [passage_name(p) for p in top] + [""] * (TOP - len(top))
        lines.append({"row": r["row"], "question": r["question"],
                      "expected passage": f"{r['expected_document']}: {r['expected_section']}",
                      "1st": names[0], "2nd": names[1], "3rd": names[2]})
    return pd.DataFrame(lines)


def passages(spark):
    """Return the course's passages table, document, section and text, for cell 5 to show."""
    # only public passages: later in the week the course table also holds restricted ones
    return (spark.table(COURSE_PASSAGES).where("access_label = 'public'")
            .orderBy("passage_id").select("document", "section", "text"))


def course_sections(spark) -> list[list[str]]:
    """Return each passage of the course's table as [document, section]."""
    # only public passages: later in the week the course table also holds restricted ones
    table = spark.table(COURSE_PASSAGES).where("access_label = 'public'")
    return [[r[0], r[1]] for r in table.select("document", "section").collect()]


def own_rows(spark, row_9: dict, row_10: dict) -> list[dict]:
    """What cell 6 runs first: turn your two blank rows into rows to search, and say what is missing.

    Args:
        spark: the notebook's Spark session.
        row_9: {"question", "document", "section"} as typed in cell 6.
        row_10: the same, for row 10.

    Returns:
        The rows that have a question and a section of the course's passages table, numbered 9 and 10.
    """
    known = course_sections(spark)
    out = []
    for n, typed in ((9, row_9), (10, row_10)):
        question, document, section = (str(typed.get(k) or "").strip() for k in ("question", "document", "section"))
        if not question or not section:
            print(f"Row {n}: type its question and its section between the quotes, then run cell 6 again.")
            continue
        if not any(same(d, document) and same(s, section) for d, s in known):
            print(f"Row {n}: '{document}: {section}' is not a passage of the course's passages table. "
                  "Copy the document and the section from cell 5's table.")
            continue
        out.append({"row": n, "question": question, "expected_document": document, "expected_section": section})
    return out


def mark_eight(spark, cells: dict) -> dict | None:
    """What cell 4 runs: mark rows 1 to 8 from the notebook's values.

    Args:
        spark: the notebook's Spark session.
        cells: the notebook's values, globals(): schema and questions (cell 1), results (cell 2), marks (cell 3).

    Returns:
        What mark returns.
    """
    return mark(spark, cells["schema"], cells["questions"], cells.get("results", {}), cells.get("marks", {}))


def mark_ten(spark, cells: dict) -> dict | None:
    """What cell 8 runs: mark all ten rows from the notebook's values.

    Args:
        spark: the notebook's Spark session.
        cells: the notebook's values, globals(): cells 1 to 3, then own and own_results (cell 6) and marks_own (cell 7).

    Returns:
        What mark returns; None, with what is missing, when rows 9 and 10 are not both ready in cell 6.
    """
    own = cells.get("own", [])
    if len(own) != 2:
        print("Rows 9 and 10 need a question and a section each in cell 6. Run cell 6, then this cell again.")
        print("Nothing is saved yet.")
        return None
    results = {**cells.get("results", {}), **cells.get("own_results", {})}
    marks = {**cells.get("marks", {}), **cells.get("marks_own", {})}
    return mark(spark, cells["schema"], cells["questions"] + own, results, marks)


def mark(spark, schema: str, rows: list[dict], results: dict[int, dict], marks: dict[int, object]) -> dict | None:
    """The marking cell: print each row's mark and the hit rate, and save the marks to your table.

    Args:
        spark: the notebook's Spark session.
        schema: your schema, such as learner_07.
        rows: the rows to mark.
        results: what the search cells returned for them.
        marks: {row number: "hit" or "miss"}, as you typed them.

    Returns:
        {"marks": {row: mark}, "hits": the number of hits, "rows": the number of rows}; None when a row has
        no mark, a mark that is not hit or miss, or no search yet. Nothing is saved then.
    """
    clean, problems = {}, []
    for r in rows:
        value = marks.get(r["row"])
        typed = str(value).strip().strip("'\"").lower() if value is not None else ""
        search_cell, mark_cell = (2, 3) if r["row"] <= 8 else (6, 7)
        if r["row"] not in results:
            problems.append(f"Row {r['row']} has not been searched yet: run cell {search_cell} first.")
        elif value is None:
            problems.append(f"Row {r['row']} has no mark yet: type hit or miss in cell {mark_cell}, and run it.")
        elif typed not in ("hit", "miss"):
            problems.append(f"Row {r['row']}: '{value}' is not hit or miss. Type one of them in cell {mark_cell}, and run it.")
        else:
            clean[r["row"]] = typed
    if problems:
        print("\n".join(problems + ["Nothing is saved yet."]))
        return None
    for r in rows:
        print(f"Row {r['row']}: {clean[r['row']]}")
    hits = sum(1 for m in clean.values() if m == "hit")
    print(f"Hit rate: {hits} of {len(rows)}, which is {round(100 * hits / len(rows))}%.")
    save(spark, schema, rows, results, clean)
    return {"marks": clean, "hits": hits, "rows": len(rows)}


def save(spark, schema: str, rows: list[dict], results: dict[int, dict], marks: dict[int, str]) -> None:
    """Save this exercise's rows to course.<schema>.evaluation_marks, in place of the ones saved before.

    Rows of the day's other exercises in the same table are kept.

    Args:
        spark: the notebook's Spark session.
        schema: your schema.
        rows: the rows marked.
        results: what the search cells returned for them.
        marks: {row number: "hit" or "miss"}.
    """
    from pyspark.sql import Row

    table = f"course.{schema_name(schema)}.evaluation_marks"
    now = datetime.now(timezone.utc)
    lines = []
    for r in rows:
        names = [passage_name(p) for p in results[r["row"]]["top"]] + [""] * TOP
        lines.append(Row(exercise=EXERCISE, row=int(r["row"]), question=r["question"],
                         expected_document=r["expected_document"], expected_section=r["expected_section"],
                         passage_1=names[0], passage_2=names[1], passage_3=names[2],
                         mark=marks[r["row"]], marked_at=now))
    frame = spark.createDataFrame(lines)
    exists = spark.sql(f"SHOW TABLES IN course.{schema_name(schema)} LIKE 'evaluation_marks'").count() > 0
    if exists and "exercise" in spark.table(table).columns:
        spark.sql(f"DELETE FROM {table} WHERE exercise = '{EXERCISE}'")
    frame.write.mode("append").option("mergeSchema", "true").saveAsTable(table)
    print(f"Saved: {len(lines)} rows in {table}.")


def rewrite(rows: list[dict], row: object, question: object, index_name: str) -> None:
    """The optional cell: search a missed row's question in new words, and show its top 3 beside its expected passage.

    Args:
        rows: the ten rows of the marking table.
        row: the row number to rewrite.
        question: the question in new words.
        index_name: the index the cells search.
    """
    found = [r for r in rows if str(r["row"]) == str(row).strip()]
    if not found or not str(question or "").strip():
        print("Type a row number and your new question, then run this cell again.")
        return
    r = found[0]
    print(f"Expected passage: {r['expected_document']}: {r['expected_section']}")
    for place, p in enumerate(search(str(question).strip(), index_name), 1):
        print(f"{place}. {passage_name(p)}")


def fingerprint(text: object) -> str:
    """Return a question as the check compares it: lower case, single spaces, no end mark."""
    return re.sub(r"[?.!\s]+$", "", " ".join(str(text or "").split()).lower())
