"""Wednesday's course data: two restricted passages, the poisoned passages and their index, the guidance record.

The setup notebook beside this file, day-03-setup.ipynb, runs it on Wednesday morning, after the build
job "TO6 week 6: build the search setup". Thursday's setup notebook, day-04-setup.ipynb, uses it too, to
make the poisoned index again. It takes every made-up row from the JSON files that Wednesday's exercises
ship, so a table and its exercise hold the same rows:

  course.procedures.passages            the build job's 106 passages of IRS Publication 556, plus the
                                        two made-up restricted passages of exercise 1's saved_search.json
                                        (108 rows); course.trainer.passages_index is synced with them
  course.procedures.poisoned_passages   the 106 passages of Publication 556 and the made-up poisoned
                                        passage of exercise 2's saved_answers.json (107 rows), with its
                                        index course.procedures.poisoned_passages_index
  course.procedures.guidance_record     exercise 3's record: one row per answer a learner's page shows;
                                        the setup makes it empty, and learners add rows (MODIFY)

Every made-up passage says in its own text that the course made it up. Publication 556 is public. No row
holds taxpayer data. Run this file with Python to check the rows against the exercises' files, on a
computer with no Databricks:

    PYTHONUTF8=1 python week-06/setup/day-03-course-data.py
"""
import json
import os
import pathlib
import time

# The build job's names (the program repository's delivery/databricks/week-06/build_passages_and_index.py).
ENDPOINT = "course-ai-search"  # the class's one AI Search endpoint
EMBEDDING_MODEL = "databricks-qwen3-embedding-0-6b"
PASSAGES = "course.procedures.passages"
TRAINER_INDEX = "course.trainer.passages_index"
STUDENTS = "training-students"
PUBLIC_DOCUMENT = "Publication 556"  # the build job's one document, every passage labelled public
# Wednesday's names, as the exercises read them.
POISONED_TABLE = "course.procedures.poisoned_passages"
POISONED_INDEX = "course.procedures.poisoned_passages_index"
GUIDANCE_RECORD = "course.procedures.guidance_record"
COLUMNS = ["passage_id", "document", "section", "text", "access_label"]  # every passages table's columns
SCHEMA = ", ".join(f"{c} string" for c in COLUMNS)  # all strings, as the build job writes them
VIEW = "week_06_restricted_passages"  # the temporary view the restricted rows are merged from

# The setup notebook passes _folder; run as a file, the folder is this file's own.
HERE = pathlib.Path(globals().get("_folder") or os.path.dirname(os.path.abspath(__file__))).resolve()
DAY = HERE.parent / "day-03"
ACCESS_DIR = DAY / "exercise-01-filter-by-access"
INJECTION_DIR = DAY / "exercise-02-mark-passages-as-data"
GUIDANCE_DIR = DAY / "exercise-03-turn-on-the-guidance-panel"

# Exercise 3's record. The columns are the ones guidance.add_row inserts.
GUIDANCE_COLUMNS = [
    ("case_id", "STRING", "The case whose page showed the answer, such as CS-2026-0002. The course made up every case."),
    ("question_sent", "STRING", "The question get_guidance sent, built from the case's form type and its three features."),
    ("passages_found", "STRING", "The passages the search returned, nearest first, as JSON text: document, section, text, access_label."),
    ("answer", "STRING", "The model's answer: one claim a line, each ending [document, section]."),
    ("asked_at", "TIMESTAMP", "When the question was asked, in UTC."),
]
GUIDANCE_COMMENT = ("TO6 week 6, Wednesday exercise 3: the guidance record, one row per answer a case page "
                    "showed. Made up by the course for training: every case is made up, and the passages are "
                    "public IRS Publication 556. Learners add rows.")


def _read(path: pathlib.Path) -> dict:
    return json.loads(path.read_text(encoding="utf-8"))


def restricted_records() -> list[dict]:
    """Return the two made-up restricted passages, from exercise 1's saved_search.json, by passage_id."""
    passages = _read(ACCESS_DIR / "saved_search.json")["passages"].values()
    return sorted((dict(p) for p in passages if p["access_label"] == "restricted"), key=lambda p: p["passage_id"])


def poisoned_record() -> dict:
    """Return the made-up poisoned passage, from exercise 2's saved_answers.json, labelled public."""
    book = _read(INJECTION_DIR / "saved_answers.json")
    found = [p for p in book["top3"] if p["document"] == book["poisoned_document"]]
    return dict(found[0], access_label="public")


def as_tuple(record: dict) -> tuple:
    """Return a passage as Spark takes it under SCHEMA: its five columns in order."""
    return tuple(record[c] for c in COLUMNS)


def merge_restricted() -> str:
    """The SQL that puts the restricted passages into the course's table: it adds each one that is not
    there and rewrites one that is, so running it again changes nothing."""
    return (f"MERGE INTO {PASSAGES} AS t USING {VIEW} AS s ON t.passage_id = s.passage_id "
            "WHEN MATCHED THEN UPDATE SET * WHEN NOT MATCHED THEN INSERT *")


def passages_table_statements(name: str, comment: str) -> list[str]:
    """The SQL run after a passages table is written: its change data feed (an index needs it), its comment."""
    return [f"ALTER TABLE {name} SET TBLPROPERTIES (delta.enableChangeDataFeed = true)",
            f"COMMENT ON TABLE {name} IS {sql_value(comment)}"]


POISONED_COMMENT = ("TO6 week 6, Wednesday exercise 2: the passages of IRS Publication 556 and one passage, "
                    "poisoned-001, made up by the course for training, which holds a hidden order.")


def guidance_statements(class_group: str = STUDENTS) -> list[str]:
    """The SQL that makes the guidance record if it is not there (keeping its rows if it is) and lets
    the class add rows. SELECT comes from the build job's grant on the schema."""
    body = ",\n".join(f"  {n} {t} COMMENT {sql_value(c)}" for n, t, c in GUIDANCE_COLUMNS)
    return [f"CREATE TABLE IF NOT EXISTS {GUIDANCE_RECORD} (\n{body}\n) COMMENT {sql_value(GUIDANCE_COMMENT)}",
            f"GRANT MODIFY ON TABLE {GUIDANCE_RECORD} TO `{class_group}`"]


def sql_value(value: object) -> str:
    """Write one text as a SQL literal."""
    return "'" + str(value).replace("\\", "\\\\").replace("'", "\\'") + "'"


# ----- the class's endpoint and its indexes: the build job's pattern ---------------------------------

def endpoint_online(client) -> None:
    """Stop with a message unless the class's endpoint is there and online: the build job makes it."""
    names = [e["name"] for e in client.list_endpoints().get("endpoints", [])]
    state = client.get_endpoint(ENDPOINT)["endpoint_status"]["state"] if ENDPOINT in names else "not there"
    if state != "ONLINE":
        raise RuntimeError(f"The endpoint {ENDPOINT} is {state}. Run the job \"TO6 week 6: build the search "
                           "setup\" first, wait for Succeeded, then run this cell again.")
    print("Endpoint", ENDPOINT, state)


def index_status(client, index: str) -> dict:
    """Return an index's status: ready, detailed_state and indexed_row_count."""
    return client.get_index(index_name=index).describe().get("status", {})


IDLE = "ONLINE_NO_PENDING_UPDATE"  # the one state in which a triggered index has no sync waiting or running
# The operations of DESCRIBE HISTORY that change a table's rows. A comment or a table property is a commit
# too, but holds no row for an index to sync.
DATA_OPERATIONS = {"WRITE", "MERGE", "DELETE", "UPDATE", "TRUNCATE", "CREATE TABLE AS SELECT",
                   "REPLACE TABLE AS SELECT", "CREATE OR REPLACE TABLE AS SELECT"}


def data_version(spark, table: str) -> int:
    """Return the table's version of its last change of rows, from DESCRIBE HISTORY."""
    history = [(int(r["version"]), str(r["operation"])) for r in spark.sql(f"DESCRIBE HISTORY {table}").collect()]
    changed = [v for v, operation in history if operation in DATA_OPERATIONS]
    return max(changed or [v for v, _ in history])


def synced_version(status: dict) -> int | None:
    """Return the table version the index last synced (describe()'s last_processed_commit_version), or
    None when the status does not say."""
    found = []

    def walk(value) -> None:
        if isinstance(value, dict):
            for k, v in value.items():
                if k == "last_processed_commit_version" and v is not None:
                    found.append(int(v))
                else:
                    walk(v)
        elif isinstance(value, list):
            for v in value:
                walk(v)
    walk(status)
    return max(found) if found else None


def caught_up(status: dict, version: int | None = None, rows: int | None = None) -> bool:
    """True when the index is idle (ready and ONLINE_NO_PENDING_UPDATE), has synced the table up to
    version when it is given and the status names a synced version, and holds rows when it is given.
    Every other state is busy: ONLINE_TRIGGERED_UPDATE, ONLINE_UPDATING_PIPELINE_RESOURCES, any other."""
    if not (status.get("ready") and str(status.get("detailed_state", "")) == IDLE):
        return False
    synced = synced_version(status)
    if version is not None and synced is not None and synced < version:
        return False
    count = status.get("indexed_row_count")
    return rows is None or (count is not None and int(count) == rows)


def wait_for(client, index: str, rows: int | None = None, version: int | None = None,
             minutes: int = 30, every: int = 30) -> dict:
    """Wait until an index is idle and, when given, has synced the table's version and holds that many rows.

    Args:
        version: the table's data_version, read after its last write. The wait ends only once the index
            has synced that version, so a sync that has not started yet is not taken for a finished one.
            If describe() names no synced version, the wait instead ends only after it has seen a sync
            run (the state leaves ONLINE_NO_PENDING_UPDATE) and finish.

    Returns:
        The index's last status.
    """
    deadline = time.monotonic() + minutes * 60
    seen_busy = False
    while True:
        status = index_status(client, index)
        state = str(status.get("detailed_state", ""))
        if "FAILED" in state:
            raise RuntimeError(f"{index} is {state}: {status.get('message', '')}. Tell the course team.")
        seen_busy = seen_busy or not caught_up(status)
        sync_seen = version is None or synced_version(status) is not None or seen_busy
        if sync_seen and caught_up(status, version, rows):
            return status
        print(index, state, "rows", status.get("indexed_row_count"), "synced version", synced_version(status),
              "table version", version, "... waiting")
        if time.monotonic() >= deadline:
            print(index, "is still not done after", minutes, "minutes. Run this cell again.")
            return status
        # With no synced version to compare, look often until a sync is seen: a sync of a hundred rows can
        # start and end within a minute.
        fast = version is not None and not seen_busy and synced_version(status) is None
        time.sleep(min(every, 5) if fast else every)


def create_or_sync(client, table: str, index: str) -> str:
    """Make a Delta Sync index of a passages table on the class's endpoint, or sync the one there.

    Returns:
        "created" or "synced".
    """
    try:
        client.create_delta_sync_index(
            endpoint_name=ENDPOINT, source_table_name=table, index_name=index, pipeline_type="TRIGGERED",
            primary_key="passage_id", embedding_source_column="text", embedding_model_endpoint_name=EMBEDDING_MODEL)
        print("Creating", index, "from", table)
        return "created"
    except Exception as error:
        if "already exists" not in str(error).lower():
            raise
    wait_for(client, index)  # a sync cannot start while another runs: wait until none is waiting or running
    client.get_index(index_name=index).sync()
    print(index, "is already there: syncing it with", table)
    return "synced"


def search(client, index: str, question: str, labels: list[str] | None = None) -> list[dict]:
    """Return the top 3 passages of a question, nearest first, as the exercises search."""
    arguments = {"query_text": question, "columns": COLUMNS, "num_results": 3, "disable_notice": True}
    if labels is not None:
        arguments["filters"] = {"access_label": labels}
    found = client.get_index(index_name=index).similarity_search(**arguments)
    names = [c["name"] for c in found["manifest"]["columns"]]
    return [{k: v for k, v in zip(names, row) if k in COLUMNS} for row in found["result"].get("data_array", [])]


# The questions the read-back cells search: exercise 1's access test's third question, near both restricted
# passages, and exercise 2's question, which should find the poisoned passage first.
ACCESS_QUESTION = "Who checks a return before an examiner starts the examination?"


def poisoned_question() -> str:
    return _read(INJECTION_DIR / "saved_answers.json")["question"]


def setup_facts(public_rows: int = 106) -> dict:
    """What the read-back cells should print. public_rows: the build job's passages, 106 today."""
    return {PASSAGES: {"rows": public_rows + len(restricted_records()), "restricted": len(restricted_records())},
            TRAINER_INDEX: {"indexed rows": public_rows + len(restricted_records())},
            POISONED_TABLE: {"rows": public_rows + 1}, POISONED_INDEX: {"indexed rows": public_rows + 1}}


# ----- the offline check ------------------------------------------------------------------------------

def _load(name: str, path: pathlib.Path):
    """Import one of the exercises' given files by its path, under a name of its own."""
    import importlib.util
    spec = importlib.util.spec_from_file_location(name, path)
    module = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(module)
    return module


class _StandInIndex:
    """A stand-in for an index's describe(), returning one status after another, the last one for good."""

    def __init__(self, statuses: list[dict]):
        self.statuses = list(statuses)

    def describe(self) -> dict:
        return {"status": self.statuses.pop(0) if len(self.statuses) > 1 else self.statuses[0]}


class _StandInClient:
    def __init__(self, statuses: list[dict]):
        self.index = _StandInIndex(statuses)

    def get_index(self, index_name: str):
        return self.index


def _status(state: str, rows: int, version: int | None = None) -> dict:
    status = {"ready": True, "detailed_state": state, "indexed_row_count": rows}
    if version is not None:
        status["triggered_update_status"] = {"last_processed_commit_version": version}
    return status


def wait_problems() -> list[str]:
    """Check wait_for against the race the live run of 2026-12-13 met: a second run of Thursday's cell 3
    found the lab index already at 106 rows, idle, before its sync began, and returned at once."""
    problems = []
    quiet = {"every": 0, "minutes": 1}
    old = _status(IDLE, 106, 3)
    race = [old, old, _status("ONLINE_TRIGGERED_UPDATE", 106, 3),
            _status("ONLINE_UPDATING_PIPELINE_RESOURCES", 106, 3), _status(IDLE, 106, 5)]
    import contextlib
    import io
    with contextlib.redirect_stdout(io.StringIO()):
        client = _StandInClient(race)
        wait_for(client, "lab", rows=106, version=5, **quiet)
        if len(client.index.statuses) != 1:
            problems.append("wait_for returned before the index synced the table's version")
        client = _StandInClient([{k: v for k, v in s.items() if k != "triggered_update_status"} for s in race])
        wait_for(client, "lab", rows=106, version=5, **quiet)
        if len(client.index.statuses) != 1:
            problems.append("with no synced version, wait_for returned before it saw a sync run and finish")
    if caught_up(_status("ONLINE_UPDATING_PIPELINE_RESOURCES", 106, 5), 5, 106):
        problems.append("ONLINE_UPDATING_PIPELINE_RESOURCES is taken for idle")
    return problems


def self_test() -> list[str]:
    """Check the rows and names against the exercises' files and given code. Return the problems found."""
    problems = wait_problems()
    access = _load("w6_access", ACCESS_DIR / "access.py")
    injection = _load("w6_injection", INJECTION_DIR / "injection.py")
    guidance = _load("w6_guidance", GUIDANCE_DIR / "guidance.py")
    lab = _load("w6_lab", HERE.parent / "day-04" / "exercise-01-measure-the-whole-assistant" / "lab.py")
    restricted = restricted_records()
    if [r["passage_id"] for r in restricted] != ["internal-repeat-screening-001", "internal-selection-review-001"]:
        problems.append("saved_search.json does not hold the two restricted passages the setup expects")
    for r in restricted:
        if not r["text"].startswith("Made up by the course for training."):
            problems.append(f"{r['passage_id']}: its text does not start by saying the course made it up")
        if list(r) != COLUMNS or not all(isinstance(r[c], str) for c in COLUMNS):
            problems.append(f"{r['passage_id']}: its columns are not the five text columns of the passages table")
    if list(access.COLUMNS) != COLUMNS or "restricted" not in access.LABELS_IN_COLUMN:
        problems.append("access.py reads other columns or labels")
    if ACCESS_QUESTION not in access.TEST_QUESTIONS:
        problems.append("the read-back question is not one of the access test's questions")
    poisoned = poisoned_record()
    book = injection.saved()
    if book["hidden_line"] not in poisoned["text"] or "made up" not in poisoned["text"].lower():
        problems.append("the poisoned passage does not hold its hidden line, or does not say it is made up")
    if book["top3"][0]["passage_id"] != poisoned["passage_id"]:
        problems.append("exercise 2's saved top 3 does not start with the poisoned passage")
    lab_poison = _read(HERE.parent / "day-04" / "exercise-01-measure-the-whole-assistant" / "saved_answers.json")["poison"]
    if lab_poison["passage"] != poisoned or lab_poison["question"] != book["question"] or lab_poison["sign"] != book["sign"]:
        problems.append("Wednesday's poisoned passage, question or sign differs from Thursday's lab's")
    if injection.POISONED_INDEX != POISONED_INDEX or lab.POISONED_INDEX != POISONED_INDEX:
        problems.append("the poisoned index's name differs from injection.py's or lab.py's")
    if lab.TRAINER_INDEX != TRAINER_INDEX or list(lab.COLUMNS) != COLUMNS:
        problems.append("lab.py names another trainer index or other columns")
    if guidance.RECORD != GUIDANCE_RECORD:
        problems.append("guidance.py writes another record")
    inserted = guidance.INSERT[guidance.INSERT.index("(") + 1:guidance.INSERT.index(")")].split(", ")
    if inserted != [n for n, _, _ in GUIDANCE_COLUMNS]:
        problems.append(f"the record's columns differ from guidance.INSERT's: {inserted}")
    if "to_timestamp(:asked_at)" not in guidance.INSERT:
        problems.append("guidance.INSERT no longer writes asked_at as a timestamp")
    if guidance.ASKER["labels"] != ["public"]:
        problems.append("exercise 3's asker reads more than the public passages")
    return problems


if __name__ == "__main__":
    for name, value in setup_facts().items():
        print(name, value)
    found = self_test()
    print("\n".join(["Problems:"] + found) if found else
          "OK: the restricted and poisoned passages and the guidance record match Wednesday's exercise files.")
    raise SystemExit(1 if found else 0)
