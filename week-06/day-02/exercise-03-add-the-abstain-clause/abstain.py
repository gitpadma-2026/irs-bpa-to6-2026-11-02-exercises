"""Given code for exercise 3: read the three questions, search the index, ask the chat model.

The notebook's cells call these functions. You do not need to read this file to do the exercise.

- questions() reads the three questions the documents cannot answer from the course's evaluation set.
- search() asks a vector index in Databricks AI Search for the top 3 passages of a question,
  nearest first, through the workspace's own client (the Databricks SDK's query of an index).
- ask_three() puts each question's top 3 into the grounded prompt, under the instruction that cell 2
  holds, sends it to the course's chat model and prints the three answers.

When the table, the index or the model cannot be reached, these functions use the course's saved copy
(saved_answers.json beside this file), and say so. Outside Databricks they always do, so the notebook
also runs on a computer with no workspace.
"""
from __future__ import annotations

import json
import os
import pathlib
import re

HERE = pathlib.Path(__file__).resolve().parent
QUESTIONS_TABLE = "course.procedures.evaluation_questions"
COLUMNS = ["document", "section", "text"]  # the passages table's columns the prompt uses
PHRASE = "the documents do not say"  # the words the clause asks for, which the marks count
# The instruction cell 2 starts with: the course's grounded prompt from Monday, given here unchanged.
MONDAY = (
    "Answer the question only from the passages below. Do not use anything else you know.\n"
    "Write each claim on its own line. Start the line with '- '.\n"
    "End each line with the document and section of its passage in square brackets, "
    "as [Publication 556, Repeat examinations].\n"
)
_CLIENT = None


def _in_databricks() -> bool:
    """Return True when this runs in a Databricks notebook, or with a workspace address set."""
    return "DATABRICKS_RUNTIME_VERSION" in os.environ or "DATABRICKS_HOST" in os.environ


def _workspace():
    """Return the workspace's client, made once. It signs each request as you."""
    global _CLIENT
    if _CLIENT is None:
        from databricks.sdk import WorkspaceClient
        _CLIENT = WorkspaceClient()
    return _CLIENT


def _key(question: str) -> str:
    """Return a question in the form saved_answers.json keys it: spaces and case evened out."""
    return " ".join(str(question).split()).strip().rstrip("?").lower()


def _saved_file() -> dict:
    """Return saved_answers.json: the three questions and, for each, its top 3 and two saved answers."""
    return json.loads((HERE / "saved_answers.json").read_text(encoding="utf-8"))


def _saved(question: str) -> dict | None:
    """Return the course's saved record for a question, or None when none is saved.

    Args:
        question: one of the three questions.

    Returns:
        A dictionary with "top3", "before" and "after", or None.
    """
    saved = _saved_file()["questions"]
    return next((record for q, record in saved.items() if _key(q) == _key(question)), None)


def words(text: str) -> str:
    """Return text as plain words: lower case, with no list marks, brackets, quotes or punctuation."""
    text = re.sub(r"\[[^\[\]]*\]", " ", str(text))
    return " ".join(re.sub(r"[^a-z0-9$ ]", " ", text.lower()).split())


def has_clause(instruction: str) -> bool:
    """Return True when an instruction holds the words the clause asks for, the documents do not say."""
    return words(PHRASE) in words(instruction)


def keeps_monday(instruction: str) -> bool:
    """Return True when an instruction still holds Monday's instruction whole."""
    return words(MONDAY) in words(instruction)


def questions(use_saved: bool = False) -> list[str]:
    """Return the three questions the documents cannot answer, from the course's evaluation set.

    They are its rows with no expected passage. When the table cannot be read, they come from the
    course's saved copy, and a line says so.

    Args:
        use_saved: read the saved copy without trying the table (cell 1's USE_SAVED).

    Returns:
        The three questions, in the order the saved copy holds them.
    """
    saved = list(_saved_file()["questions"])
    if not use_saved:
        try:
            if not _in_databricks():
                raise RuntimeError("this notebook does not run in Databricks")
            from databricks.sdk.runtime import spark
            table = spark.table(QUESTIONS_TABLE)
            column = next(c for c in ("expected_section", "expected_passage") if c in table.columns)
            found = [row["question"] for row in table.where(f"{column} IS NULL").select("question").collect()]
            order = {_key(q): n for n, q in enumerate(saved)}
            return sorted(found, key=lambda q: order.get(_key(q), len(order)))
        except Exception:  # no workspace, no permission, or the table is not there yet
            print(f"The table {QUESTIONS_TABLE} could not be read. These are the course's saved questions.")
    return saved


def _query(question: str, index: str, k: int) -> list[dict[str, str]]:
    """Ask a vector index for the k passages nearest to a question, nearest first.

    Args:
        question: the question, in words. The index turns it into numbers with its own model.
        index: the index's name, catalog.schema.index.
        k: how many passages to return.

    Returns:
        The passages, nearest first, each with its document, section and text.

    Raises:
        RuntimeError: this does not run in Databricks.
    """
    if not _in_databricks():
        raise RuntimeError("this notebook does not run in Databricks")
    found = _workspace().vector_search_indexes.query_index(
        index_name=index, columns=COLUMNS, query_text=question, num_results=k,
        filters_json=json.dumps({"access_label": ["public"]}))  # only public passages: later in the week the index also holds restricted ones
    names = [column.name for column in found.manifest.columns]
    rows = (found.result.data_array if found.result else None) or []
    # The service returns the rows nearest first; the last column is a score, which the course does not use.
    return [{name: str(row[i]) for i, name in enumerate(names) if name in COLUMNS} for row in rows][:k]


def search(question: str, index: str, use_saved: bool = False, k: int = 3) -> tuple[list[dict[str, str]], str]:
    """Return the top k passages for a question, nearest first, from the index or the saved copy.

    Args:
        question: one of the three questions.
        index: the index's name, set in cell 1.
        use_saved: read the saved copy without trying the index.
        k: how many passages to return; the course uses 3.

    Returns:
        The passages, nearest first, each with its document, section and text; and where they came
        from: "index" or "saved".

    Raises:
        RuntimeError: the index cannot be searched, and no saved copy holds this question.
    """
    if not use_saved:
        try:
            return _query(question, index, k), "index"
        except Exception as failure:  # no workspace, no permission, or the index is not ready
            if _saved(question) is None:
                raise RuntimeError(f"The index {index} could not be searched ({failure}). "
                                   "See \"If the model cannot be reached\".") from None
    record = _saved(question)
    if record is None:
        raise RuntimeError("The course has no saved passages for this question. Tell the trainer.")
    return record["top3"], "saved"


def grounded_prompt(instruction: str, question: str, passages: list[dict[str, str]]) -> str:
    """Build the grounded prompt: the instruction, the passages nearest first, then the question.

    Args:
        instruction: the instruction cell 2 holds.
        question: one of the three questions.
        passages: the top 3 from search(), nearest first.

    Returns:
        The prompt's text.
    """
    lines = [instruction.strip(), ""]
    lines += [f"Passage {n} [{p['document']}, {p['section']}]: {p['text']}" for n, p in enumerate(passages, 1)]
    return "\n".join(lines + ["", "Question: " + question.strip()])


def _text(content: object) -> str:
    """Return a reply's content as text: some models send a list of parts instead of one string."""
    if isinstance(content, list):
        return "".join(part.get("text", "") for part in content if isinstance(part, dict))
    return str(content or "")


def ask(prompt: str, model: str) -> str:
    """Send one prompt to a model serving endpoint of the workspace and return its answer.

    Args:
        prompt: the prompt from grounded_prompt().
        model: the model serving endpoint's name, set in cell 1.

    Returns:
        The answer's text.

    Raises:
        RuntimeError: this does not run in Databricks, or the endpoint does not answer.
    """
    if not _in_databricks():
        raise RuntimeError("this notebook does not run in Databricks")
    body = {"messages": [{"role": "user", "content": prompt}], "max_tokens": 600}
    reply = _workspace().api_client.do("POST", f"/serving-endpoints/{model}/invocations", body=body)
    return _text(reply["choices"][0]["message"].get("content"))


def ask_three(questions: list[str], instruction: str, index: str, model: str,
              after: bool, use_saved: bool = False) -> list[dict]:
    """Ask the three questions under one instruction, print the answers and return them.

    Args:
        questions: the three questions from cell 1.
        instruction: the instruction to send: MONDAY for cell 3, cell 2's for cell 5.
        index: the index's name, set in cell 1.
        model: the model's name, set in cell 1.
        after: False for cell 3 (before the clause), True for cell 5 (after it).
        use_saved: read the course's saved answers without trying the index or the model.

    Returns:
        One record per question: the question, its top 3, the answer, whether the instruction held the
        clause, and where the answer came from ("model" or "saved").

    Raises:
        ValueError: cell 5 runs with no clause in the instruction. The answers it saved before stay as
            they were.
    """
    clause = has_clause(instruction)
    if after and not clause:
        raise ValueError("Cell 2's instruction has no clause yet. In cell 2, add it above the ')'. Run "
                         "cell 2, then run this cell again. Step 4.")
    when = "after" if after else "before"
    records, notes = [], set()
    for question in questions:
        top3, came_from = search(question, index, use_saved)
        source = "model"
        try:
            if use_saved or came_from == "saved":
                raise RuntimeError("the saved passages are in use")
            answer = ask(grounded_prompt(instruction, question, top3), model)
        except Exception:
            record = _saved(question)
            if record is None:
                raise RuntimeError(f"The model {model} could not be reached, and the course has no saved "
                                   "answer for this question. Tell the trainer.") from None
            answer, source = record[when], "saved"
        if came_from == "saved" or source == "saved":
            notes.add("The course's saved passages and answers are in use, not a new search or model call.")
        records.append({"question": question, "top3": top3, "answer": answer,
                        "with_clause": clause, "source": source})
    for note in sorted(notes):
        print(note)
    print(show(records))
    return records


def ask_mine(question: str, instruction: str, index: str, model: str) -> list[dict]:
    """Ask one question of the learner's own under the instruction with the clause (cell 8).

    Args:
        question: the question typed in cell 8.
        instruction: the instruction cell 2 holds, with the clause.
        index: the index's name, set in cell 1.
        model: the model's name, set in cell 1.

    Returns:
        One record, as ask_three() returns for each question.
    """
    return ask_three([question], instruction, index, model, after=True)


def _one_line(answer: str) -> str:
    """Return an answer on one line: its lines joined with " / "."""
    return " / ".join(line.strip() for line in str(answer).splitlines() if line.strip())


def show(records: list[dict]) -> str:
    """Return what cells 3 and 5 print: each question, the sections of its top 3, and the answer."""
    lines = []
    for n, r in enumerate(records, 1):
        lines.append(f"{n}. {r['question']}")
        lines.append("   Top 3: " + "; ".join(p["section"] for p in r["top3"]))
        lines.append("   Answer: " + _one_line(r["answer"]))
    return "\n".join(lines)
