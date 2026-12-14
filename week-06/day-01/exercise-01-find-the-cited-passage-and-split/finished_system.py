"""The trainer's finished system: it answers a question from the course's public IRS procedure documents
and names the passage each claim comes from. Cell 1 of the notebook asks it. You do not need to read this
file: today's exercises build each of its parts yourself.

What it does for one question:

1. It searches the trainer's shared index, course.trainer.passages_index, by meaning, and keeps the top 3
   passages, nearest first. It uses the SQL function vector_search().
2. It puts the 3 passages into the prompt, each with its document and section, with the instruction to
   answer only from them and to name the passage of each claim as [document, section].
3. It asks the course's chat model, databricks-gpt-6-luna, through the workspace's serving endpoint.
4. It lists the passages the answer cites: those of the 3 that the answer names as [document, section].

When the model gives no answer, or an answer that cites none of the 3 passages, it returns the trainer's
saved answer to the same question, from saved_answers.json beside this file, and cell 1 prints a line that
says why (the search or the model could not be reached, with the error's type). Outside Databricks it
always returns the saved answer, and calls no model.
"""
import json
import os
import re
from pathlib import Path

INDEX = "course.trainer.passages_index"  # the trainer's shared index over the course's passages
MODEL = "databricks-gpt-6-luna"           # the course's chat model, the one asked in week 1
SAVED = Path(__file__).resolve().parent / "saved_answers.json"
INSTRUCTION = ("Answer the question only from the passages below. Do not use what you know from anywhere else. "
               "After each claim, name the passage it comes from as [document, section], exactly as the passage "
               "names them. If the passages do not answer the question, say that the documents do not say.")


def in_databricks() -> bool:
    """Return True when this code runs in a Databricks notebook (or DATABRICKS_HOST is set)."""
    return "DATABRICKS_RUNTIME_VERSION" in os.environ or "DATABRICKS_HOST" in os.environ


def sql_text(value: str) -> str:
    """Return a value as a SQL string literal: in single quotes, with each quote and backslash doubled.

    Args:
        value: the text to quote.

    Returns:
        The quoted text.
    """
    return "'" + value.replace("\\", "\\\\").replace("'", "''") + "'"


def search(question: str, k: int = 3) -> list[dict[str, str]]:
    """Return the k passages of the trainer's shared index nearest to the question, nearest first.

    Args:
        question: the question, in the examiner's words.
        k: how many passages to return.

    Returns:
        One dictionary per passage: passage_id, document, section, text and access_label.
    """
    from pyspark.sql import SparkSession

    spark = SparkSession.getActiveSession()
    rows = [r.asDict() for r in spark.sql(
        f"SELECT * FROM vector_search(index => {sql_text(INDEX)}, query_text => {sql_text(question)}, "
        f"num_results => {int(k) + 5})").collect()]  # 5 more, for the filter below
    if rows and "search_score" in rows[0]:
        rows.sort(key=lambda r: r["search_score"], reverse=True)  # nearest first; the score is not shown
    # Only public passages: later in the week the index also holds restricted ones, which this system may not show.
    rows = [r for r in rows if str(r.get("access_label") or "public") == "public"][:int(k)]
    keep = ("passage_id", "document", "section", "text", "access_label")
    return [{c: str(r.get(c) or "") for c in keep} for r in rows]


def messages(question: str, passages: list[dict[str, str]]) -> list[dict[str, str]]:
    """Return the grounded prompt: the instruction, then the passages nearest first, then the question.

    Args:
        question: the question.
        passages: the passages the search returned, nearest first.

    Returns:
        The chat messages: one system message and one user message.
    """
    blocks = [f"<passage document=\"{p['document']}\" section=\"{p['section']}\">\n{p['text']}\n</passage>"
              for p in passages]
    return [{"role": "system", "content": INSTRUCTION},
            {"role": "user", "content": "\n\n".join(blocks) + f"\n\nQuestion: {question}"}]


def call_model(chat: list[dict[str, str]]) -> str:
    """Send the messages to the course's chat model and return the text of its reply.

    Args:
        chat: the chat messages.

    Returns:
        The reply's text.

    Raises:
        RuntimeError: the endpoint refused the request or gave no text.
    """
    from databricks.sdk import WorkspaceClient

    reply = WorkspaceClient().api_client.do("POST", f"/serving-endpoints/{MODEL}/invocations",
                                            body={"messages": chat, "max_tokens": 800})
    content = reply["choices"][0]["message"].get("content")
    if isinstance(content, list):  # some models send their reasoning and their text as separate parts
        content = "".join(part.get("text", "") for part in content if part.get("type") == "text")
    if not content or not str(content).strip():
        raise RuntimeError("the model gave no text")
    return str(content).strip()


def cited(answer: str, passages: list[dict[str, str]]) -> list[dict[str, str]]:
    """Return the passages the answer cites: those it names as [document, section], once each.

    Args:
        answer: the answer's text.
        passages: the passages the model was given.

    Returns:
        The document and section of each passage cited, in the order of the passages.
    """
    brackets = " ".join(re.sub(r"\s+", " ", b).lower() for b in re.findall(r"\[([^\[\]]+)\]", answer))
    found = []
    for p in passages:
        pair = {"document": p["document"], "section": p["section"]}
        if p["section"] and f"{p['document']}, {p['section']}".lower() in brackets and pair not in found:
            found.append(pair)
    return found


def saved(question: str) -> dict | None:
    """Return the trainer's saved answer to the question, or None when there is none.

    Args:
        question: the question.

    Returns:
        The saved answer, with its question, answer, passages and cited, and source "saved".
    """
    for item in json.loads(SAVED.read_text(encoding="utf-8"))["answers"]:
        if item["question"].strip() == question.strip():
            return {**item, "source": "saved"}
    return None


def ask(question: str, with_documents: bool = True) -> dict:
    """Ask the finished system one question.

    Args:
        question: the question.
        with_documents: True to search and give the model the passages (the system as built); False to
            ask the model the question alone, as the trainer shows once in the demonstration.

    Returns:
        question, answer, passages (the top 3 given to the model), cited (the passages the answer
        names) and source: "model", or "saved" for the trainer's saved answer.
    """
    why = ""  # in Databricks, why the saved answer replaces a live one: show() prints it
    if in_databricks():
        step = "the model" if not with_documents else f"the search of {INDEX}"
        try:
            if not with_documents:
                return {"question": question, "answer": call_model([{"role": "user", "content": question}]),
                        "passages": [], "cited": [], "source": "model"}
            top = search(question)
            step = "the model"
            answer = call_model(messages(question, top))
            result = {"question": question, "answer": answer,
                      "passages": [{"document": p["document"], "section": p["section"]} for p in top],
                      "cited": cited(answer, top), "source": "model"}
            if result["cited"]:
                return result
            why = "the model's answer cited none of the 3 passages found"
        except Exception as failure:  # no answer from the index or the model: the saved answer, if any
            why = f"{step} could not be reached ({type(failure).__name__})"
            result = {"question": question, "answer": f"No answer: {failure}", "passages": [], "cited": [],
                      "source": "none"}
    else:
        result = {"question": question, "answer": "No model outside Databricks.", "passages": [], "cited": [],
                  "source": "none"}
    kept = saved(question)
    if kept and why:
        kept["why"] = why
    return kept or result


def show(n: int, result: dict) -> str:
    """Return what cell 1 prints for one answer: the question, the answer and what it cites.

    Args:
        n: the answer's number, 1 or 2.
        result: what ask() returned.

    Returns:
        The lines to print.
    """
    source = {"model": f"from {MODEL}", "saved": "the trainer's saved answer"}.get(result["source"], "no answer")
    cites = "; ".join(f"document {c['document']}, section {c['section']}" for c in result["cited"]) or "nothing"
    why = f"Why the saved answer: {result['why']}. Tell the trainer.\n" if result.get("why") else ""
    return (f"Question {n}: {result['question']}\nAnswer {n} ({source}): {result['answer']}\n"
            f"Answer {n} cites: {cites}\n{why}")


def show_passages(pairs: list[tuple[str, str]], words: int = 60) -> str:
    """Return what cell 2 prints: each row of course.procedures.passages with that document and section.

    Args:
        pairs: one (document, section) pair for each answer, as the learner typed them.
        words: how many words of each passage's text to show.

    Returns:
        The lines to print: the row's document, section and access label, then the start of its text.
    """
    from pyspark.sql import SparkSession, functions as F

    # only public passages: later in the week the course table also holds restricted ones
    table = SparkSession.getActiveSession().table("course.procedures.passages").where(F.col("access_label") == "public")
    out = []
    for n, (document, section) in enumerate(pairs, 1):
        rows = table.where((F.col("document") == document.strip()) & (F.col("section") == section.strip())).collect()
        if not rows:
            out.append(f"Passage {n}: no row has this document and section. Copy both from cell 1.")
        for row in rows:
            text = row.text.split()
            out.append(f"Passage {n}: document {row.document}, section {row.section}, access label {row.access_label}")
            out.append(" ".join(text[:words]) + (f" ... ({len(text)} words in all)" if len(text) > words else ""))
    return "\n".join(out)


def ask_both() -> list[dict]:
    """Ask the two questions of saved_answers.json, print each answer as cell 1 shows it, and return them.

    Returns:
        What ask() returned for each question, in order.
    """
    results = [ask(item["question"]) for item in json.loads(SAVED.read_text(encoding="utf-8"))["answers"]]
    for n, result in enumerate(results, 1):
        print(show(n, result))
    return results

