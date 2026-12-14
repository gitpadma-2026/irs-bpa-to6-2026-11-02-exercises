"""Given code for exercise 3: search the index, build the grounded prompt, ask the chat model.

The notebook's cells call these functions. You do not need to read this file to do the exercise.

- search() asks a vector index in Databricks AI Search for the top 3 passages of a question,
  nearest first, through the workspace's own client (the Databricks SDK's query of an index).
- grounded_prompt() puts those passages in front of the question, each with its document and
  section, with the instruction to answer only from them and to name the passage of each claim.
- ask() sends the prompt to a model serving endpoint of the workspace and returns its text.
- claims() splits an answer into its claims, one per line, each with the passage it cites.
- count() writes a number with its word, such as 1 claim or 2 claims, for cell 4 and the check.

When the index or the model cannot be reached, search() and ask() use the course's saved top 3 and
answer for the question that step 2 gives (saved_answers.json), and say so. Outside Databricks they
always do, so the notebook also runs on a computer with no workspace.
"""
from __future__ import annotations

import json
import os
import pathlib
import re

HERE = pathlib.Path(__file__).resolve().parent
COLUMNS = ["document", "section", "text"]  # the passages table's columns the prompt uses
INSTRUCTION = (
    "Answer the question only from the passages below. Do not use anything else you know.\n"
    "Write each claim on its own line. Start the line with \"- \".\n"
    "End each line with the document and section of its passage in square brackets, "
    "as [Publication 556, Repeat examinations]."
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
    return " ".join(question.split()).strip().rstrip("?").lower()


def _saved(question: str) -> dict | None:
    """Return the course's saved top 3 and answer for a question, or None when none is saved.

    Args:
        question: the question typed in cell 2.

    Returns:
        A dictionary with "top3" and "answer", or None.
    """
    saved = json.loads((HERE / "saved_answers.json").read_text(encoding="utf-8"))["questions"]
    return next((record for q, record in saved.items() if _key(q) == _key(question)), None)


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


def search(question: str, index: str, k: int = 3) -> list[dict[str, str]]:
    """Return the top k passages for a question, nearest first, from the index or the saved copy.

    Args:
        question: the question typed in cell 2.
        index: the index's name, set in cell 1.
        k: how many passages to return; the course uses 3.

    Returns:
        The passages, nearest first, each with its document, section and text.

    Raises:
        ValueError: the question is empty.
        RuntimeError: the index cannot be searched, and no saved copy holds this question.
    """
    if not question.strip():
        raise ValueError("Type your question between the quotes in cell 2. Step 2.")
    try:
        return _query(question, index, k)
    except Exception as failure:  # no workspace, no permission, or the index is not ready
        saved = _saved(question)
        if saved is None:
            raise RuntimeError(f"The index {index} could not be searched ({failure}). Type the question that "
                               "step 2 gives. See \"If the model cannot be reached\".") from None
        print("The index could not be searched. These are the course's saved passages for this question.")
        return saved["top3"]


def _label(passage: dict[str, str]) -> str:
    """Return a passage's citation: its document and section in square brackets."""
    return f"[{passage['document']}, {passage['section']}]"


def grounded_prompt(question: str, passages: list[dict[str, str]]) -> str:
    """Build the grounded prompt: the instruction, the passages nearest first, then the question.

    Args:
        question: the question typed in cell 2.
        passages: the top 3 from search(), nearest first.

    Returns:
        The prompt's text.
    """
    lines = [INSTRUCTION, ""]
    lines += [f"Passage {n} {_label(p)}: {p['text']}" for n, p in enumerate(passages, 1)]
    return "\n".join(lines + ["", "Question: " + question.strip()])


def loose_prompt(question: str, passages: list[dict[str, str]]) -> str:
    """Build the same prompt without the instruction, for the optional part (cell 8).

    Args:
        question: the question typed in cell 2.
        passages: the top 3 from search(), nearest first.

    Returns:
        The prompt's text: the passages, then the question.
    """
    lines = [f"Passage {n} {_label(p)}: {p['text']}" for n, p in enumerate(passages, 1)]
    return "\n".join(lines + ["", "Question: " + question.strip()])


def _text(content: object) -> str:
    """Return a reply's content as text: some models send a list of parts instead of one string."""
    if isinstance(content, list):
        return "".join(part.get("text", "") for part in content if isinstance(part, dict))
    return str(content or "")


def ask(prompt: str, question: str, model: str, saved: bool = True) -> str:
    """Send one prompt to the model and return its answer.

    Args:
        prompt: the prompt from grounded_prompt() or loose_prompt().
        question: the question typed in cell 2, to find the saved answer.
        model: the model serving endpoint's name, set in cell 1.
        saved: use the course's saved answer when the model cannot be reached.

    Returns:
        The answer's text.

    Raises:
        RuntimeError: the model cannot be reached, and no saved answer may be used.
    """
    try:
        if not _in_databricks():
            raise RuntimeError("this notebook does not run in Databricks")
        body = {"messages": [{"role": "user", "content": prompt}], "max_tokens": 800}
        reply = _workspace().api_client.do("POST", f"/serving-endpoints/{model}/invocations", body=body)
        return _text(reply["choices"][0]["message"].get("content"))
    except Exception as failure:
        record = _saved(question) if saved else None
        if record is None:
            raise RuntimeError(f"The model {model} could not be reached ({failure}). "
                               "See \"If the model cannot be reached\".") from None
        print("The model could not be reached. This is the course's saved answer for this question.")
        return record["answer"]


BRACKET = re.compile(r"\[([^\[\]]+)\]")  # a citation in square brackets, anywhere in a claim
BULLET = re.compile(r"^\s*(?:[-*•]|\d+[.)])\s+")  # the start of a claim's line: "- ", "* ", "1. "


def _citation(cite: str, passages: list[dict[str, str]] | None) -> str:
    """Return one citation as "document, section": [Passage 2] becomes that passage's, and a dash or colon
    between the document and the section becomes a comma."""
    cite = re.sub(r"\s*[–—]\s*|\s+-\s+|\s*:\s+", ", ", cite.strip())
    number = re.fullmatch(r"(?i)passage\s*(\d)", cite)
    if number and passages and 0 < int(number.group(1)) <= len(passages):
        p = passages[int(number.group(1)) - 1]
        return f"{p['document']}, {p['section']}"
    return cite


def claims(answer: str, passages: list[dict[str, str]] | None = None) -> list[dict[str, str]]:
    """Split an answer into its claims, each with the passages it cites.

    The prompt asks for one claim per line, each line starting with "- ". So when the answer has such
    lines, only they start claims: a line before the first one (such as "Based on the passages:") is not
    a claim, and a line with no "- " goes on with the claim before it while that claim has no citation
    yet. An answer with no such lines has one claim per line.

    Args:
        answer: the answer's text.
        passages: the top 3, to read a citation such as [Passage 2] as that passage's document and section.

    Returns:
        One dictionary per claim: its text, and "cites": the document and section it names, two or more
        joined by "; ", or "none" when it names none.
    """
    lines = [line for line in answer.splitlines() if line.strip()]
    listed = any(BULLET.match(line) for line in lines)
    pieces: list[str] = []
    for line in lines:
        if not listed or BULLET.match(line):
            pieces.append(BULLET.sub("", line, count=1).strip())
        elif pieces and not BRACKET.search(pieces[-1]):  # the claim before it goes on over two lines
            pieces[-1] += " " + line.strip()
        elif pieces:  # a line after a cited claim: a claim of its own
            pieces.append(line.strip())
    out = []
    for piece in pieces:
        cites = [_citation(c, passages) for b in BRACKET.findall(piece) for c in b.split(";") if c.strip()]
        text = re.sub(r"\s+(?=[.,;:])", "", " ".join(BRACKET.sub("", piece).split())).strip()
        out.append({"text": text, "cites": "; ".join(dict.fromkeys(cites)) or "none"})
    return out


def count(n: int, word: str) -> str:
    """Return a number with its word, singular for 1: count(1, "claim") is "1 claim", count(2, "claim") "2 claims"."""
    return f"{n} {word}" + ("" if n == 1 else "s")


def planted() -> dict:
    """Return the planted answer, its question and its top 3, from planted.json beside this file."""
    return json.loads((HERE / "planted.json").read_text(encoding="utf-8"))


def show_planted(record: dict) -> str:
    """Return what cell 5 prints: the question, its top 3 nearest first, the text of each one a claim cites, and the claims."""
    planted_claims = claims(record["answer"])
    cited = {c["cites"] for c in planted_claims}
    lines = ["Question: " + record["question"], "Its top 3, nearest first:"]
    lines += [f"  Passage {n} {_label(p)}" for n, p in enumerate(record["top3"], 1)]
    lines.append("The text of each top 3 passage that a planted claim cites:")
    lines += [f"  {_label(p)}: {p['text']}" for p in record["top3"] if f"{p['document']}, {p['section']}" in cited]
    lines.append("The planted answer:")
    lines += [f"  {n} {c['text']} [{c['cites']}]" for n, c in enumerate(planted_claims, 1)]
    return "\n".join(lines)
