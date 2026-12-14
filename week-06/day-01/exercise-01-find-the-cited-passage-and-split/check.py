"""The done check for exercise 1. In Databricks, cell 6 of the notebook runs it. It reads:

- the two answers cell 1 got, and the passages each one cites;
- the documents and sections you typed in cell 2, and whether a row of course.procedures.passages has each;
- your rule and your prediction in cell 4;
- the table you saved in cell 5, passages in your schema: how many passages of the IRS audits page it holds, against what your rule
  makes of irs-audits-page.md, and how many of the course's passages.

No model is called. Without Databricks, from the course folder:

    python3 week-06/day-01/exercise-01-find-the-cited-passage-and-split/check.py --start
    python3 week-06/day-01/exercise-01-find-the-cited-passage-and-split/check.py <facts.json>

reads the same facts from a JSON file (or the notebook's starting state).
"""
import json
import re
import sys
from pathlib import Path

HERE = Path(__file__).resolve().parent
DOCUMENT_FILE = HERE / "irs-audits-page.md"
DOCUMENT_NAME = "IRS audits page"  # the document column of its passages
COURSE_TABLE = "course.procedures.passages"
SAVED = json.loads((HERE / "saved_answers.json").read_text(encoding="utf-8"))["answers"]
START = {"answers": [{**a, "source": "saved"} for a in SAVED],
         "typed": {"document_1": "", "section_1": "", "document_2": "", "section_2": ""},
         "rows_found": [0, 0], "rule": "", "predicted": None, "table": "course.learner_NN.passages", "saved": None}


def plain(value: object) -> str:
    """Return a typed value as plain text: no quotes, spaces or full stop around it, one space inside, lower case."""
    return re.sub(r"\s+", " ", str(value).strip().strip("'\"`").strip().rstrip(".").strip()).lower()


def expected(rule: str, text: str | None = None) -> int:
    """Return how many passages a rule makes of the IRS audits page: one per section, or one per paragraph.

    Text before the first heading ("## ") is not a passage, as in the notebook's split function.

    Args:
        rule: "sections" or "paragraphs".
        text: the document's text. Defaults to irs-audits-page.md beside this file.

    Returns:
        The number of passages.
    """
    blocks = [b.strip() for b in (text or DOCUMENT_FILE.read_text(encoding="utf-8")).split("\n\n") if b.strip()]
    first = next(i for i, b in enumerate(blocks) if b.startswith("## "))
    headings = sum(b.startswith("## ") for b in blocks[first:])
    return headings if rule == "sections" else len(blocks[first:]) - headings


def left(f: dict) -> list[str]:
    """Return what is left: one line for each thing that is not yet right.

    Args:
        f: the facts: answers (what cell 1 got, each with its cited passages), typed (cell 2's four
            values), rows_found (for each typed pair, the rows of the course's passages table with that
            document and section), rule and predicted (cell 4), table (cell 5's name) and saved (the
            saved table's counts: mine, course, total, no_section; None when it cannot be read).

    Returns:
        One line per problem; an empty list when the exercise is done.
    """
    if not f.get("answers") or len(f["answers"]) < 2:
        return ["Run cell 1 first: it asks the two questions. Step 1."]
    out = []
    for n in (1, 2):
        document, section = f["typed"][f"document_{n}"], f["typed"][f"section_{n}"]
        cites = [(plain(c["document"]), plain(c["section"])) for c in f["answers"][n - 1]["cited"]]
        if not plain(document) or not plain(section):
            out.append(f"In cell 2, type the document and the section that answer {n} cites. Step 2.")
        elif (plain(document), plain(section)) not in cites:
            out.append(f"In cell 2, document_{n} and section_{n} are not what answer {n} cites. Copy both from "
                       f"the line \"Answer {n} cites\" in cell 1. Step 2.")
        elif not f["rows_found"][n - 1]:
            out.append(f"No row of {COURSE_TABLE} has document_{n} and section_{n} exactly as you typed them. "
                       f"Copy both from cell 1, with the same capitals. Step 2.")
    rule = plain(f["rule"])
    if rule not in ("sections", "paragraphs"):
        out.append('In cell 4, set rule to "sections" or "paragraphs". Step 3.')
    if not isinstance(f["predicted"], int) or isinstance(f["predicted"], bool):
        out.append("In cell 4, type your prediction as a number, with no quotes, such as 5. Step 3.")
    table = plain(f["table"])
    if table.endswith("_nn.passages"):
        out.append("In cell 5, type your number in place of NN in your schema's name. Step 4.")
    elif not re.fullmatch(r"course\.learner_\w+\.passages", table):
        out.append("In cell 5, your schema must be your own learner_NN, such as learner_07. Step 4.")
    elif f["saved"] is None:
        out.append(f"Cell 6 could not read {f['table']}. Run cell 5 to save it. Step 4.")
    elif rule in ("sections", "paragraphs"):
        s, want = f["saved"], expected(rule)
        if s["mine"] != want:
            out.append(f"Your table holds {s['mine']} passages of the IRS audits page, and your rule makes {want}. "
                       "Run cell 4, then cell 5 again. Step 4.")
        elif s["no_section"]:
            out.append(f"{s['no_section']} of your passages have no section. Run cell 4, then cell 5 again. Step 4.")
        elif s["course"] == 0 or s["total"] != s["course"] + s["mine"]:
            out.append("Your table does not hold the course's passages beside yours. Run cell 5 again. Step 4.")
    return out


def report(f: dict) -> str:
    """Return what the check cell prints: Done, or Not yet with each thing left."""
    out = left(f)
    if out:
        return "\n".join([f"Not yet: {len(out)} left."] + ["- " + item for item in out])
    t, s = f["typed"], f["saved"]
    return (f"Done: answer 1 cites {t['document_1'].strip()}, {t['section_1'].strip()}; answer 2 cites "
            f"{t['document_2'].strip()}, {t['section_2'].strip()}. {f['table'].strip()} holds {s['course']} passages "
            f"of the course and your {s['mine']}, split by {plain(f['rule'])}. You predicted {f['predicted']}.")


def in_notebook(g: dict) -> str:
    """Return what the check cell prints, from the notebook's values (cell 6 passes them)."""
    if "answers" not in g:  # cell 1 not run since the last restart
        return "Not yet: 1 left.\n- Run cell 1 first: it asks the two questions. Step 1."
    from pyspark.sql import SparkSession, functions as F

    spark = SparkSession.getActiveSession()
    typed = {k: str(g.get(k, "")) for k in ("document_1", "section_1", "document_2", "section_2")}
    # only public passages: later in the week the course table also holds restricted ones
    course = spark.table(COURSE_TABLE).where(F.col("access_label") == "public")
    rows_found = [course.where((F.col("document") == typed[f"document_{n}"].strip()) &
                               (F.col("section") == typed[f"section_{n}"].strip())).count() for n in (1, 2)]
    schema = str(g.get("schema", "")).strip().strip("'\"`").strip()
    if schema and not schema.lower().startswith("course."):  # learner_07 is read as course.learner_07, as cell 5 saves it
        schema = "course." + schema
    table = schema + ".passages"
    try:
        mine = spark.table(table.strip()).where(F.col("document") == DOCUMENT_NAME)
        saved = {"mine": mine.count(), "course": course.count(), "total": spark.table(table.strip()).count(),
                 "no_section": mine.where(F.col("section").isNull() | (F.trim(F.col("section")) == "")).count()}
    except Exception:  # no such table yet, or the name is not a table name
        saved = None
    predicted = g.get("predicted")
    return report({"answers": g["answers"], "typed": typed, "rows_found": rows_found, "rule": str(g.get("rule", "")),
                   "predicted": predicted, "table": table, "saved": saved})


if __name__ == "__main__":
    given = START if sys.argv[1:] == ["--start"] else json.loads(Path(sys.argv[1]).read_text(encoding="utf-8"))
    print(report(given))
