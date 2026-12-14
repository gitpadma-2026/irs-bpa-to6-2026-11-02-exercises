"""Given code for exercise 2: cells 1 to 9 run it. You do not need to read it.

It holds the course's settings for your index (the search endpoint and the embedding model), the
given search function, and what the cells print. It finds your passages table, or makes one for you
when you have none: the course's passages, with the IRS audits page (irs-audits-page.md, beside this
notebook, the same copy as exercise 1's) split by its sections. It enables
the table's change data feed, which an index needs. It never changes a row of your table.
"""
import re

SEARCH_ENDPOINT = "course-ai-search"  # the class's search endpoint (/to6-trainer/week-06/README.md in the workspace)
EMBEDDING_MODEL = "databricks-qwen3-embedding-0-6b"  # the workspace's embedding model, as the trainer's index uses
COURSE_PASSAGES = "course.procedures.passages"  # the course's passages table
SHORT_DOCUMENT = "irs-audits-page.md"  # the short document, beside this notebook
SHORT_NAME, SHORT_LABEL = "IRS audits page", "public"  # its name and access label, as exercise 1 gives them
COLUMNS = ["passage_id", "document", "section", "text", "access_label"]  # the columns of every passages table
TOP = 3  # the search returns the 3 nearest passages, nearest first

# Small words that do not count when you compare a question's words with a passage's words.
SMALL_WORDS = set("""a an and are as at be by can do does for from has have how i if in into is it its
may me must my no not of on or should so than that the their them then there these they this to was
we what when where which who why will with would you your""".split())


def words(text: str) -> set[str]:
    """Return the words of a text that count: in lower case, without the small words.

    Args:
        text: a question or a passage's text.

    Returns:
        The set of its words, each without a final s, so that "return" and "returns" match.
    """
    found = set()
    for w in re.findall(r"[a-z0-9]+", str(text).lower()):
        if w in SMALL_WORDS or len(w) < 2:
            continue
        found.add(w[:-1] if len(w) > 3 and w.endswith("s") else w)
    return found


def shared_words(question: str, passage_text: str) -> list[str]:
    """Return the words that a question and a passage share, in alphabetical order.

    Args:
        question: your question.
        passage_text: the text of one passage.

    Returns:
        The shared words; an empty list when they share none.
    """
    return sorted(words(question) & words(passage_text))


def schema_name(schema: str) -> str:
    """Return your schema without its catalog: course.learner_07 and learner_07 both give learner_07.

    Exercise 1 asks for the schema with its catalog, so a learner may type it either way here.
    """
    name = str(schema).strip().strip("'\"`").strip()
    return name[len("course."):] if name.lower().startswith("course.") else name


def table_exists(spark, name: str) -> bool:
    """Return True when the table exists and you can read it."""
    catalog, schema, table = name.split(".")
    return spark.sql(f"SHOW TABLES IN {catalog}.{schema} LIKE '{table}'").count() > 0


def course_documents(spark) -> set[str]:
    """Return the names of the documents in the course's passages table."""
    # only public passages: later in the week the course table also holds restricted ones
    return {r[0] for r in spark.sql(
        f"SELECT DISTINCT document FROM {COURSE_PASSAGES} WHERE access_label = 'public'").collect()}


def by_sections() -> list[dict[str, str]]:
    """Return the short document split by its sections, as exercise 1's split function does with "sections".

    Returns:
        One passage for each section: passage_id, document, section, text, access_label.
    """
    from pathlib import Path

    text = (Path(__file__).resolve().parent / SHORT_DOCUMENT).read_text(encoding="utf-8")
    pieces, section = [], ""
    for block in text.split("\n\n"):
        block = block.strip()
        if block.startswith("## "):
            section = block[3:].strip()
            pieces.append((section, ""))
        elif block and section:
            pieces[-1] = (section, (pieces[-1][1] + "\n\n" + block).strip())
    slug = SHORT_NAME.lower().replace(" ", "-")
    return [{"passage_id": f"{slug}-{n:02d}", "document": SHORT_NAME, "section": s, "text": t,
             "access_label": SHORT_LABEL} for n, (s, t) in enumerate(pieces, 1)]


def passages_table(spark, schema: str) -> str:
    """Find your passages table, or make it, and return what cell 1 prints.

    Args:
        spark: the notebook's Spark session.
        schema: your schema in the course catalog, such as learner_07 (course.learner_07 is read the same way).

    Returns:
        Lines that name your table, its number of rows and the document you split.
    """
    schema = schema_name(schema)
    if not re.fullmatch(r"learner_\w+", schema, re.I) or schema.lower() == "learner_nn":
        return "Type your own schema, such as learner_07, in place of learner_NN. Then run cell 1 again."
    name = f"course.{schema}.passages"
    made = False
    if not table_exists(spark, name):
        spark.sql(f"CREATE SCHEMA IF NOT EXISTS course.{schema}")
        mine = spark.createDataFrame(by_sections(), ", ".join(f"{c} string" for c in COLUMNS))
        # only public passages: later in the week the course table also holds restricted ones
        (spark.table(COURSE_PASSAGES).where("access_label = 'public'").select(*COLUMNS).unionByName(mine)
         .write.mode("overwrite").option("overwriteSchema", "true").saveAsTable(name))
        made = True
    missing = [c for c in COLUMNS if c not in spark.table(name).columns]
    if missing:
        return (f"Your table {name} has no column {', '.join(missing)}. An index needs these columns: "
                f"{', '.join(COLUMNS)}. Tell the trainer.")
    spark.sql(f"ALTER TABLE {name} SET TBLPROPERTIES (delta.enableChangeDataFeed = true)")  # an index needs it
    rows = spark.table(name).count()
    split = split_documents(spark, name)
    lines = []
    if made:
        lines.append("You had no passages table. The course made one for you: the course's passages, "
                     "with the IRS audits page split by its sections.")
    lines.append(f"Your passages table: {name}, {rows} rows.")
    lines.append(f"The document you split: {', '.join(sorted(split)) or '(none found)'}.")
    lines.append(f"The course's documents: {', '.join(sorted(course_documents(spark)))}.")
    return "\n".join(lines)


def split_documents(spark, table: str) -> set[str]:
    """Return the documents of your table that are not in the course's table: the one you split."""
    mine = {r[0] for r in spark.sql(f"SELECT DISTINCT document FROM {table}").collect()}
    return mine - course_documents(spark)


_CLIENT = None


def client():
    """Return the AI Search client of the workspace, made once.

    disable_notice=True keeps the client from printing its note about the notebook's sign-in on every call.
    """
    global _CLIENT
    if _CLIENT is None:
        from databricks.ai_search.client import AISearchClient

        _CLIENT = AISearchClient(disable_notice=True)
    return _CLIENT


def index_facts(index_name: str) -> dict:
    """Return your index as the workspace holds it: whether it exists, whether it is ready, its state.

    Args:
        index_name: your index's three-part name.

    Returns:
        {"exists": bool, "ready": bool, "state": the state the workspace gives, "columns": the
        columns a search can return, or [] when it cannot be read}.
    """
    try:
        info = client().get_index(index_name=index_name).describe()
    except Exception:  # no index of that name yet, or no permission to read it
        return {"exists": False, "ready": False, "state": "not found", "columns": []}
    status = info.get("status", {})
    ready = bool(status.get("ready"))
    columns = []
    if ready:
        try:  # a search that asks for every column works only when the index holds every column
            client().get_index(index_name=index_name).similarity_search(
                query_text="test", columns=COLUMNS, num_results=1, disable_notice=True)
            columns = list(COLUMNS)
        except Exception:
            columns = []
    return {"exists": True, "ready": ready, "state": str(status.get("detailed_state", "")), "columns": columns}


def search(question: str, index_name: str) -> list[dict]:
    """The given search function: return the top 3 passages for a question, nearest first.

    Args:
        question: your question, in your own words.
        index_name: your index's three-part name.

    Returns:
        Three passages, nearest first, each a dict with passage_id, document, section, text and
        access_label. No score is returned: the order is what you read.
    """
    found = client().get_index(index_name=index_name).similarity_search(
        query_text=question, columns=COLUMNS, num_results=TOP, disable_notice=True)
    names = [c["name"] for c in found["manifest"]["columns"]]
    return [{k: v for k, v in zip(names, row) if k in COLUMNS} for row in found["result"].get("data_array", [])]


def show(question: str, top: list[dict]) -> str:
    """Return what a search cell prints: each passage, nearest first, with the words it shares with the question."""
    if not question.strip():
        return "Type your question between the quotes, then run this cell again."
    lines = []
    for place, p in enumerate(top, 1):
        shared = shared_words(question, p["text"])
        text = " ".join(str(p["text"]).split())
        lines.append(f"{place}. {p['document']}, {p['section']}: {text[:120]}{' ...' if len(text) > 120 else ''}")
        lines.append(f"   Shared words: {', '.join(shared) if shared else 'none'}")
    return "\n".join(lines)


def search_and_show(question: str, index_name: str) -> list[dict]:
    """What a search cell runs: search when the index is ready, print the top 3, and return them.

    Args:
        question: your question, in your own words.
        index_name: your index's three-part name.

    Returns:
        The top 3 passages, nearest first; an empty list when there is no question or the index is not ready.
    """
    if not question.strip():
        print("Type your question between the quotes, then run this cell again.")
        return []
    if not index_facts(index_name)["ready"]:
        print("Your index is not ready yet. Run cell 3 again until it prints Ready: yes, then run this cell again.")
        return []
    top = search(question, index_name)
    print(show(question, top))
    return top
