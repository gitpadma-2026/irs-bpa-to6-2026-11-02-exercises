"""Given code for exercise 1: the two askers, the search call with its access filter, and the access test.

The notebook's cells call these functions. You do not need to read this file to do the exercise.

- search() is the given search function from the course's day 1 exercise 2, copied here, with one
  argument added: filters={"access_label": labels}, the access filter. Without labels it searches
  with no filter, as before.
- search_as() is the calling code: it knows the asker, looks up the asker's group, and passes the
  labels that group may read (cell 3) to search().
- access_test() searches as the examiner, the asker without access, on three questions, and fails if
  any restricted passage comes back.

When the index cannot be searched, these functions use the course's saved search results
(saved_search.json beside this file), and say so. Outside Databricks they always do, so the notebook
also runs on a computer with no workspace.
"""
from __future__ import annotations

import json
import os
import pathlib

HERE = pathlib.Path(__file__).resolve().parent
COLUMNS = ["passage_id", "document", "section", "text", "access_label"]  # the columns of every passages table
TOP = 3  # the search returns the 3 nearest passages, nearest first
LABELS_IN_COLUMN = ("restricted", "public")  # the values the access_label column holds

# The two askers the course gives, each with a group. A real system would look up the group from a
# record of permissions on every question; today the course gives it.
ASKERS = {
    "analyst": {"name": "the procedures analyst", "group": "procedures-staff",
                "may_read": "the internal procedures and the public documents"},
    "examiner": {"name": "the examiner", "group": "examiners",
                 "may_read": "the public documents only, not the internal procedures"},
}
WITHOUT_ACCESS = "examiner"  # the asker the access test searches as

QUESTION = "Who checks a return before an examiner starts the examination?"  # the given question, asked as each asker
TEST_QUESTIONS = [  # the access test's three questions: the given one, one near the repeat screening, one more
    QUESTION,
    "What happens if the same items were examined in an earlier year?",
    "How does the IRS choose which returns to examine?",
]
_CLIENT = None


def _in_databricks() -> bool:
    """Return True when this runs in a Databricks notebook, or with a workspace address set."""
    return "DATABRICKS_RUNTIME_VERSION" in os.environ or "DATABRICKS_HOST" in os.environ


def client():
    """Return the AI Search client of the workspace, made once.

    disable_notice=True keeps the client from printing its note about the notebook's sign-in on every call.
    """
    global _CLIENT
    if _CLIENT is None:
        from databricks.ai_search.client import AISearchClient

        _CLIENT = AISearchClient(disable_notice=True)
    return _CLIENT


def _key(question: str) -> str:
    """Return a question in the form saved_search.json keys it: spaces and case evened out."""
    return " ".join(str(question).split()).strip().rstrip("?").lower()


def _saved_file() -> dict:
    """Return saved_search.json: for each question, its 6 nearest passages with no filter."""
    return json.loads((HERE / "saved_search.json").read_text(encoding="utf-8"))


def check_labels(labels: object, group: str) -> list[str]:
    """Return a group's labels as a list of text, or raise an error that says what to type.

    Args:
        labels: what cell 3 holds for the group.
        group: the group's name, for the message.

    Returns:
        The labels, as typed.

    Raises:
        ValueError: the labels are not typed yet, or are not a list of labels in quotes.
    """
    if labels is None:
        raise ValueError(f"In cell 3, the labels of the group {group} are still None. Type them, then run "
                         "cell 3 and this cell again. Step 3.")
    if not isinstance(labels, (list, tuple)) or not labels or not all(isinstance(x, str) for x in labels):
        raise ValueError(f"In cell 3, the labels of the group {group} must be a list: each label in quotes, "
                         "commas between, inside square brackets, as [\"a_label\"]. Step 3.")
    return list(labels)


def _query(question: str, index: str, labels: list[str] | None) -> list[dict]:
    """Ask the index for the top 3 passages of a question, nearest first, within the labels.

    Args:
        question: the question, in words.
        index: the index's three-part name.
        labels: the labels the asker's group may read; None searches with no filter.

    Returns:
        Three passages, nearest first, each a dict with passage_id, document, section, text and access_label.

    Raises:
        RuntimeError: this does not run in Databricks.
    """
    if not _in_databricks():
        raise RuntimeError("this notebook does not run in Databricks")
    arguments = {"query_text": question, "columns": COLUMNS, "num_results": TOP, "disable_notice": True}
    if labels is not None:
        arguments["filters"] = {"access_label": labels}  # the access filter: the labels of the asker's group
    found = client().get_index(index_name=index).similarity_search(**arguments)
    names = [c["name"] for c in found["manifest"]["columns"]]
    return [{k: v for k, v in zip(names, row) if k in COLUMNS} for row in found["result"].get("data_array", [])]


def _saved_search(question: str, labels: list[str] | None) -> list[dict] | None:
    """Return the course's saved top 3 for a question, the access filter applied, or None if none is saved.

    The filter keeps a passage only when its label is exactly one of the labels, as a standard endpoint
    does, then the first 3 are taken.
    """
    book = _saved_file()
    ranked = next((ids for q, ids in book["ranked"].items() if _key(q) == _key(question)), None)
    if ranked is None:
        return None
    passages = [book["passages"][i] for i in ranked]
    if labels is not None:
        passages = [p for p in passages if p["access_label"] in labels]
    return [dict(p) for p in passages[:TOP]]


def search(question: str, index: str, labels: list[str] | None = None,
           use_saved: bool = False) -> tuple[list[dict], str]:
    """The given search function: return the top 3 passages for a question, nearest first.

    Args:
        question: the question, in words.
        index: the index's three-part name, set in cell 1.
        labels: the labels the asker may read, passed to the search as the access filter,
            filters={"access_label": labels}; None searches with no filter.
        use_saved: read the course's saved search results without trying the index.

    Returns:
        The passages, nearest first, each with passage_id, document, section, text and access_label;
        and where they came from: "index" or "saved".

    Raises:
        RuntimeError: the index cannot be searched, and no saved result holds this question.
    """
    if not use_saved:
        try:
            return _query(question, index, labels), "index"
        except Exception as failure:  # no workspace, no permission, or the index is not ready
            if _saved_search(question, labels) is None:
                raise RuntimeError(f"The index {index} could not be searched ({failure}). "
                                   "See \"If the index cannot be reached\".") from None
    top = _saved_search(question, labels)
    if top is None:
        raise RuntimeError("The course has no saved search results for this question. Tell the trainer.")
    return top, "saved"


def search_as(asker: str, question: str, index: str, labels_by_group: dict | None,
              use_saved: bool = False) -> dict:
    """The calling code: search for one asker, with the labels of the asker's group as the filter.

    Args:
        asker: "analyst" or "examiner".
        question: the question, in words.
        index: the index's three-part name, set in cell 1.
        labels_by_group: cell 3's LABELS, the labels each group may read; None searches with no filter.
        use_saved: read the course's saved search results without trying the index.

    Returns:
        One record: the asker, the group, the labels used (None for no filter), the question, the top 3
        and where they came from ("index" or "saved").

    Raises:
        ValueError: the labels of the asker's group are not typed yet, or not as a list.
    """
    group = ASKERS[asker]["group"]
    labels = None
    if labels_by_group is not None:
        labels = check_labels(labels_by_group.get(group), group)
    top, source = search(question, index, labels, use_saved)
    return {"asker": asker, "group": group, "labels": labels, "question": question,
            "top3": top, "source": source}


def _one_line(text: str, width: int = 90) -> str:
    """Return a passage's text on one line, cut to a width."""
    text = " ".join(str(text).split())
    return text[:width] + (" ..." if len(text) > width else "")


def show(record: dict) -> str:
    """Return what a search cell prints for one asker: the filter, then each passage with its label."""
    asker = ASKERS[record["asker"]]
    used = "none" if record["labels"] is None else json.dumps({"access_label": record["labels"]})
    lines = [f"{asker['name'].capitalize()} (group {record['group']}). Filter: {used}"]
    if not record["top3"]:
        lines.append("   No passage came back.")
    for n, p in enumerate(record["top3"], 1):
        lines.append(f"   {n}. [{p['access_label']}] {p['document']}, {p['section']}: {_one_line(p['text'])}")
    return "\n".join(lines)


def search_each(question: str, index: str, labels_by_group: dict | None, use_saved: bool = False) -> list[dict]:
    """Search as each of the two askers, print each top 3, and return the two records.

    Args:
        question: the given question, from cell 1.
        index: the index's three-part name, set in cell 1.
        labels_by_group: cell 3's LABELS; None searches with no filter (cell 2).
        use_saved: read the course's saved search results without trying the index.

    Returns:
        Two records, as search_as() returns them: the analyst's, then the examiner's.
    """
    records = [search_as(asker, question, index, labels_by_group, use_saved) for asker in ASKERS]
    if any(r["source"] == "saved" for r in records):
        print("The course's saved search results are in use, not a new search.")
    print("Question:", question)
    for record in records:
        print(show(record))
    return records


def access_test(index: str, labels_by_group: dict, use_saved: bool = False) -> dict:
    """The access test: search as the examiner, through the calling code, and fail on any restricted passage.

    Args:
        index: the index's three-part name, set in cell 1.
        labels_by_group: cell 3's LABELS.
        use_saved: read the course's saved search results without trying the index.

    Returns:
        The result: whether it passed, the examiner's labels, the questions, and each restricted passage
        that came back, with its question.

    Raises:
        ValueError: the labels of the examiner's group are not typed yet, or not as a list.
    """
    found, sources, lines = [], set(), []
    labels = None
    for n, question in enumerate(TEST_QUESTIONS, 1):
        record = search_as(WITHOUT_ACCESS, question, index, labels_by_group, use_saved)
        labels, sources = record["labels"], sources | {record["source"]}
        here = [{"question": question, "document": p["document"], "section": p["section"]}
                for p in record["top3"] if p.get("access_label") == "restricted"]
        found += here
        lines.append(f"Question {n}: {question} Restricted passages: {len(here)}")
    if "saved" in sources:
        print("The course's saved search results are in use, not a new search.")
    print("\n".join(lines))
    result = {"passed": not found, "labels": labels, "questions": len(TEST_QUESTIONS), "found": found,
              "source": "saved" if "saved" in sources else "index"}
    if result["passed"]:
        print(f"Access test passed: no restricted passage came back to the examiner on "
              f"{len(TEST_QUESTIONS)} questions.")
    else:
        count = f"{len(found)} restricted passage" + (" came" if len(found) == 1 else "s came")
        print(f"Access test failed: {count} back to the examiner.")
        for f in found:
            print(f"   {f['document']}, {f['section']}, for the question: {f['question']}")
    return result


def filter_after(question: str, index: str, labels_by_group: dict, use_saved: bool = False) -> int:
    """Optional part: search with no filter, then drop the passages the examiner may not read.

    Args:
        question: the given question, from cell 1.
        index: the index's three-part name, set in cell 1.
        labels_by_group: cell 3's LABELS.
        use_saved: read the course's saved search results without trying the index.

    Returns:
        How many of the top 3 are left after the filter.
    """
    labels = check_labels(labels_by_group.get(ASKERS[WITHOUT_ACCESS]["group"]), ASKERS[WITHOUT_ACCESS]["group"])
    top, source = search(question, index, None, use_saved)
    if source == "saved":
        print("The course's saved search results are in use, not a new search.")
    kept = [p for p in top if p["access_label"] in labels]
    print(f"Top 3 with no filter, then the examiner's labels applied after the search: {len(kept)} of 3 left.")
    for n, p in enumerate(kept, 1):
        print(f"   {n}. [{p['access_label']}] {p['document']}, {p['section']}")
    return len(kept)
