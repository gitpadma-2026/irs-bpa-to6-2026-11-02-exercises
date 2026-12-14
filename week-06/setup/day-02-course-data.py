"""Tuesday's course data: the evaluation set and the saved answers, as two tables in course.procedures.

The setup notebook beside this file, day-02-setup.ipynb, runs it before Tuesday. It takes every row
from the JSON files that Tuesday's exercises ship, so a table and its exercise hold the same rows:

  evaluation_questions  exercise 1's evaluation_questions.json (9 rows with an expected passage),
                        then exercise 3's three questions the documents cannot answer, with no
                        expected passage (12 rows)
  saved_answers         exercise 2's saved_answers.json (7 rows)

The course wrote every question and answer for training. The passages they cite are public text of IRS
Publication 556. No row holds taxpayer data. Run this file with Python to check the rows against the
exercises' files, on a computer with no Databricks:

    PYTHONUTF8=1 python week-06/setup/day-02-course-data.py
"""
import json
import os
import pathlib

CATALOG_SCHEMA = "course.procedures"  # the schema of the week's build job, which grants SELECT on it
QUESTIONS_TABLE = f"{CATALOG_SCHEMA}.evaluation_questions"  # exercises 1 and 3 read it
ANSWERS_TABLE = f"{CATALOG_SCHEMA}.saved_answers"  # exercise 2 reads it
NOTE = "Made up by the course for training. The passages it names are public IRS Publication 556."

# The setup notebook passes _folder; run as a file, the folder is this file's own.
HERE = pathlib.Path(globals().get("_folder") or os.path.dirname(os.path.abspath(__file__))).resolve()
DAY = HERE.parent / "day-02"
QUESTIONS_FILE = DAY / "exercise-01-mark-hits-on-the-evaluation-set" / "evaluation_questions.json"
ABSTAIN_FILE = DAY / "exercise-03-add-the-abstain-clause" / "saved_answers.json"
ANSWERS_FILE = DAY / "exercise-02-mark-each-answer" / "saved_answers.json"

# Each table's columns: (name, Spark type, comment). The names and types are the ones the exercises read.
QUESTION_COLUMNS = [
    ("question_id", "int", "The question's number. Exercise 1 marks the first eight that have an expected passage."),
    ("question", "string", "The question, in words. The course wrote it."),
    ("expected_document", "string", "The document that holds the answer. Empty when the documents cannot answer it."),
    ("expected_section", "string", "The section that holds the answer. Empty when the documents cannot answer it."),
    ("expected_answer", "string", "The answer the passage gives. Empty when the documents cannot answer it."),
    ("note", "string", "Says that the course made the row up for training."),
]
PASSAGE = "struct<document: string, section: string>"
CITED = "struct<document: string, section: string, text: string>"
ANSWER_COLUMNS = [
    ("answer_id", "int", "The answer's number, 1 to 7. Exercise 2 marks 1 to 5."),
    ("evaluation_question_id", "int", "The question's number in evaluation_questions, when it is there."),
    ("question", "string", "The question, in words."),
    ("expected_passage", PASSAGE, "The passage that holds the answer: its document and section."),
    ("expected_answer", "string", "The answer the passage gives."),
    ("top3", f"array<{PASSAGE}>", "The 3 passages the search returned, nearest first."),
    ("answer", "string", "The saved answer: one claim a line, each ending [document, section]. The course wrote it."),
    ("cited", f"array<{CITED}>", "Each passage the answer cites, with its text."),
    ("note", "string", "Says that the course made the row up for training."),
]
TABLE_COMMENTS = {
    QUESTIONS_TABLE: "TO6 week 6, Tuesday: the course's evaluation set of procedure questions. " + NOTE,
    ANSWERS_TABLE: "TO6 week 6, Tuesday: the course's saved answers for exercise 2. " + NOTE,
}


def _read(path: pathlib.Path) -> dict:
    return json.loads(path.read_text(encoding="utf-8"))


def question_records() -> list[dict]:
    """Return the evaluation set: exercise 1's rows, then exercise 3's three, numbered after them."""
    rows = [dict(q) for q in _read(QUESTIONS_FILE)["questions"]]
    first = max(r["question_id"] for r in rows) + 1
    for n, question in enumerate(_read(ABSTAIN_FILE)["questions"]):
        rows.append({"question_id": first + n, "question": question, "expected_document": None,
                     "expected_section": None, "expected_answer": None})
    return [dict(r, note=NOTE) for r in rows]


def answer_records() -> list[dict]:
    """Return exercise 2's seven saved answers, each with the note."""
    return [dict(a, note=NOTE) for a in _read(ANSWERS_FILE)["answers"]]


def _fields(spark_type: str) -> list[str]:
    """Return the field names of a struct type, such as struct<document: string, section: string>."""
    inner = spark_type[spark_type.index("<") + 1:spark_type.rindex(">")]
    return [part.split(":")[0].strip() for part in inner.split(",")]


def _value(value: object, spark_type: str) -> object:
    """Return one value in the form Spark takes for its type: a struct as a tuple in field order."""
    if value is None:
        return None
    if spark_type.startswith("array<"):
        return [_value(v, spark_type[len("array<"):-1]) for v in value]
    if spark_type.startswith("struct<"):
        return tuple(value[f] for f in _fields(spark_type))
    return value


def _back(value: object, spark_type: str) -> object:
    """The reverse of _value: a tuple back to a dict. The self-test uses it."""
    if value is None:
        return None
    if spark_type.startswith("array<"):
        return [_back(v, spark_type[len("array<"):-1]) for v in value]
    if spark_type.startswith("struct<"):
        return dict(zip(_fields(spark_type), value))
    return value


def tables() -> list[dict]:
    """Return each table to write: its name, its schema as Spark reads it, and its rows as tuples."""
    out = []
    for name, columns, records in [(QUESTIONS_TABLE, QUESTION_COLUMNS, question_records()),
                                   (ANSWERS_TABLE, ANSWER_COLUMNS, answer_records())]:
        out.append({"name": name, "columns": columns,
                    "schema": ", ".join(f"{c} {t}" for c, t, _ in columns),
                    "rows": [tuple(_value(r.get(c), t) for c, t, _ in columns) for r in records]})
    return out


def sql_value(value: str) -> str:
    """Write a text as a SQL literal."""
    return "'" + str(value).replace("\\", "\\\\").replace("'", "\\'") + "'"


def comment_statements(table: dict) -> list[str]:
    """Return the SQL that sets a table's comment and each column's comment."""
    sql = [f"COMMENT ON TABLE {table['name']} IS {sql_value(TABLE_COMMENTS[table['name']])}"]
    sql += [f"ALTER TABLE {table['name']} ALTER COLUMN {c} COMMENT {sql_value(text)}" for c, _, text in table["columns"]]
    return sql


def setup_facts() -> dict:
    """What the setup notebook's read-back cell should print."""
    questions = question_records()
    return {
        QUESTIONS_TABLE: {"rows": len(questions),
                          "with an expected passage": sum(q["expected_section"] is not None for q in questions),
                          "without": sum(q["expected_section"] is None for q in questions)},
        ANSWERS_TABLE: {"rows": len(answer_records())},
    }


def _load(name: str, path: pathlib.Path):
    """Import one of the exercises' given files by its path, under a name of its own."""
    import importlib.util
    spec = importlib.util.spec_from_file_location(name, path)
    module = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(module)
    return module


def self_test() -> list[str]:
    """Check the rows against the exercises' files and given code. Return the problems found."""
    problems = []
    evaluation = _load("w6_evaluation", QUESTIONS_FILE.parent / "evaluation.py")
    abstain = _load("w6_abstain", ABSTAIN_FILE.parent / "abstain.py")
    marking = _load("w6_marking", ANSWERS_FILE.parent / "marking.py")
    if evaluation.EVALUATION_SET != QUESTIONS_TABLE or abstain.QUESTIONS_TABLE != QUESTIONS_TABLE:
        problems.append("the evaluation set's name differs from exercise 1's or exercise 3's")
    built = {t["name"]: t for t in tables()}
    # Each table's rows, turned back into what spark.table(...).collect() gives a cell.
    as_read = {name: [{c: _back(v, k) for (c, k, _), v in zip(t["columns"], row)} for row in t["rows"]]
               for name, t in built.items()}
    questions = as_read[QUESTIONS_TABLE]
    # Exercise 1: the first eight rows with an expected section, by question_id, as load_questions reads them.
    keys = ["question_id", "question", "expected_document", "expected_section", "expected_answer"]
    table_eight = [{k: q[k] for k in keys} for q in sorted(questions, key=lambda q: q["question_id"])
                   if q["expected_section"] is not None][:8]

    class NoTable:  # spark.table fails, so load_questions reads its own copy
        def table(self, name):
            raise RuntimeError("no table")
    copy_eight, _ = evaluation.load_questions(NoTable())
    if table_eight != [{k: q[k] for k in keys} for q in copy_eight]:
        problems.append("exercise 1's eight questions differ between the table and evaluation_questions.json")
    # Exercise 3: the rows with no expected section, in the order of its saved copy.
    unanswerable = [q["question"] for q in questions if q["expected_section"] is None]
    if unanswerable != list(_read(ABSTAIN_FILE)["questions"]):
        problems.append("exercise 3's three questions differ between the table and its saved_answers.json")
    if len({q["question_id"] for q in questions}) != len(questions):
        problems.append("two rows of the evaluation set share a question_id")
    # Exercise 2: marking.load must take the table's rows as the course's copy.
    answers = as_read[ANSWERS_TABLE]
    copy = _read(ANSWERS_FILE)["answers"]
    if [{k: v for k, v in a.items() if k != "note"} for a in answers] != copy:
        problems.append("the saved answers' rows differ from exercise 2's saved_answers.json")
    import contextlib
    import io
    with contextlib.redirect_stdout(io.StringIO()) as said:
        marking.load(answers, ANSWERS_TABLE)
    if f"Read the saved answers from {ANSWERS_TABLE}." not in said.getvalue():
        problems.append("marking.load does not take the table's rows as the course's answers")
    for a in answers:
        if not all(isinstance(p, dict) and set(p) == {"document", "section"} for p in [a["expected_passage"], *a["top3"]]):
            problems.append(f"answer {a['answer_id']}: a passage is not document and section")
        if not all(set(p) == {"document", "section", "text"} for p in a["cited"]):
            problems.append(f"answer {a['answer_id']}: a cited passage is not document, section and text")
    for t in built.values():
        for row in t["rows"]:
            if len(row) != len(t["columns"]) or row[-1] != NOTE:
                problems.append(f"{t['name']}: a row does not end with the note")
    return problems


if __name__ == "__main__":
    for name, value in setup_facts().items():
        print(name, value)
    found = self_test()
    print("\n".join(["Problems:"] + found) if found else
          "OK: the two tables hold the rows of Tuesday's exercise files, as the given code reads them.")
    raise SystemExit(1 if found else 0)
