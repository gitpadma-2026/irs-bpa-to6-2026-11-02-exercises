"""The done check for exercise 2. In Databricks, cell 8 of the notebook runs it: it reads your index
from the workspace (whether it is ready, and whether a search can return every column of your
passages table), then your three searches and the passage you named for each in cell 7. Without Databricks,
from the course folder:

    python3 week-06/day-01/exercise-02-create-and-search-your-index/check.py --start
    python3 week-06/day-01/exercise-02-create-and-search-your-index/check.py <facts.json>

reads the same facts from a JSON file (or the notebook's starting state). No index is called.
"""
import json
import logging
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import supply  # noqa: E402  (the words that count, and the columns; nothing here calls the workspace)

START = {"schema": "learner_NN", "passages_table": "", "index_name": "", "i_predict": "",
         "index": {"exists": False, "ready": False, "state": "not found", "columns": []},
         "split_documents": [], "searches": [{"question": "", "answered_by": "", "top": []} for _ in range(3)]}


def place(value: object) -> int | None:
    """Return 1, 2 or 3 for a typed place in the top 3, 0 for none, None for anything else."""
    v = str(value).strip().strip("'\"").strip().rstrip(".").lower()
    if v in ("none", "0", "no"):
        return 0
    return int(v) if v in ("1", "2", "3") else None


def left(f: dict) -> list[str]:
    """Return what is left: one line for each thing that is not yet right.

    Args:
        f: the facts: schema (cell 1), passages_table and index_name (cell 2), i_predict (cell 5), answered_by (cell 7),
            index (exists, ready, state, columns: from the workspace), split_documents (the documents
            of your table that the course's table does not hold), and searches: three dicts, one for
            each of cells 4 to 6, with question, answered_by and top (the 3 passages, nearest first).

    Returns:
        One line per problem; an empty list when the exercise is done.
    """
    out = []
    schema = supply.schema_name(f["schema"])  # course.learner_07, as exercise 1 asks for it, is read as learner_07
    if not schema or schema.lower() == "learner_nn":
        out.append("In cell 1, type your schema in place of learner_NN, then run cell 1 again. Step 1.")
        schema = "learner_NN"
    table_right = str(f["passages_table"]).strip().lower() == f"course.{schema}.passages".lower()
    if not table_right:  # then the documents of the table are unknown: no line about cell 7's passages
        out.append(f"In cell 2, type your passages table's name: course.{schema}.passages. Step 2.")
    if str(f["index_name"]).strip().lower() != f"course.{schema}.passages_index".lower():
        out.append(f"In cell 2, type your index's name: course.{schema}.passages_index. Step 2.")
    index = f["index"]
    if not index.get("exists"):
        out.append("Your index is not there yet. Run cell 2 with your two names. Step 2.")
    elif not index.get("ready"):
        out.append(f"Your index is not ready yet ({index.get('state') or 'syncing'}). Run cell 3 again until it prints Ready: yes. Step 3.")
    elif sorted(index.get("columns", [])) != sorted(supply.COLUMNS):
        out.append("Your index does not hold every column of your passages table. Tell the trainer. Step 2.")
    searches = f["searches"]
    asked = [str(s["question"]).strip().lower() for s in searches]
    for n, s in enumerate(searches, 1):
        cell = n + 3
        if not asked[n - 1]:
            out.append(f"In cell {cell}, type question {n}, then run the cell. Step {cell}.")
            continue
        if asked.index(asked[n - 1]) != n - 1:
            out.append(f"In cell {cell}, ask a question that is not the same as question {asked.index(asked[n - 1]) + 1}. "
                       f"Step {cell}.")
            continue
        if len(s.get("top", [])) != supply.TOP:
            out.append(f"Run cell {cell} again after your index is ready: it shows no 3 passages yet. Step {cell}.")
            continue
        at = place(s["answered_by"])
        if at is None:
            out.append(f"In cell 7, type 1, 2, 3 or none for question {n}. Step 7.")
            continue
        if n in (1, 2):
            split = set(f.get("split_documents", []))
            if at == 0:
                out.append(f"Question {n} needs a passage in its top 3 that answers it. "
                           f"Ask it in other words in cell {cell}, then type its place in cell 7. Step {cell}.")
            elif not table_right:  # the table's documents are unknown; the line about cell 2 is the one to fix
                continue
            elif s["top"][at - 1]["document"] not in split:
                out.append(f"In cell 7, name a passage of the IRS audits page that answers question {n}. Step 7.")
            elif n == 2 and supply.shared_words(s["question"], s["top"][at - 1]["text"]):
                shared = ", ".join(supply.shared_words(s["question"], s["top"][at - 1]["text"]))
                out.append(f"In cell 5, question 2 shares words with passage {at}: {shared}. "
                           "Use other words for them. Step 5.")
    if str(f.get("i_predict", "")).strip().strip("'\"").lower() not in ("yes", "no"):
        out.append("In cell 5, type yes or no for your prediction before you run it. Step 5.")
    return out


def report(f: dict) -> str:
    """Return what the check cell prints: Done, or Not yet with each thing left."""
    out = left(f)
    if not out:
        return (f"Done: {f['index_name'].strip()} is ready with every column of {f['passages_table'].strip()}, "
                "and your three searches each read their top 3, nearest first.")
    return "\n".join([f"Not yet: {len(out)} left."] + ["- " + item for item in out])


def in_notebook(g: dict, spark) -> str:
    """Return what cell 7 prints, from the notebook's values and the workspace."""
    if "schema" not in g:  # cell 1 not run since the last restart
        return "Not yet: 1 left.\n- Run cell 1 first: it gives what this check reads. Step 1."
    index_name = str(g.get("index_name", ""))
    table = str(g.get("passages_table", ""))
    split = []
    logging.disable(logging.CRITICAL)  # a failed read logs "GRPC Error received" in red; the name check says it once
    try:
        if table.strip() and spark.catalog.tableExists(table.strip()):
            split = sorted(supply.split_documents(spark, table.strip()))
    except Exception:  # no table of that name: the name check in cell 2 reports it
        split = []
    finally:
        logging.disable(logging.NOTSET)
    facts = {"schema": g["schema"], "passages_table": table, "index_name": index_name,
             "i_predict": str(g.get("i_predict", "")),
             "index": supply.index_facts(index_name.strip()) if index_name.strip() else START["index"],
             "split_documents": split,
             "searches": [{"question": str(g.get(f"question_{n}", "")), "answered_by": str(g.get(f"answered_by_{n}", "")),
                           "top": g.get(f"top_{n}") or []} for n in (1, 2, 3)]}
    return report(facts)


if __name__ == "__main__":
    given = START if sys.argv[1:] == ["--start"] else json.loads(Path(sys.argv[1]).read_text(encoding="utf-8"))
    print(report(given))
