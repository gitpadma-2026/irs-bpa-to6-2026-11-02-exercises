"""Given code for exercise 3: the case page, get_guidance, the guidance panel and the guidance record.

You do not need to read this file to do the exercise. The notebook's cells call it, and so does the
reference application in reference-app/ (the optional Workstation step).

- draw_page() draws one case's page: its score from the class's endpoint, trainer-case-selection, its
  explanation (the three features that moved the score most), and the guidance panel beside them.
- get_guidance() builds the question sent from the case's form type and the three features its
  explanation names, calls ask(question, asker) for the asker the course gives, and adds the answer's
  row to the guidance record, course.procedures.guidance_record.
- search() and chat() are the two calls that the course's given ask makes: a search of the index whose
  name you type, and one call of the course's chat model, databricks-gpt-6-luna.

In a Databricks notebook every call runs as you, through the workspace's own client, and the row is
added with the notebook's Spark session. Outside Databricks (the reference application on the
Workstation), the calls use four environment variables set in its terminal: DATABRICKS_HOST,
GUIDANCE_INDEX, DATABRICKS_TOKEN (the learner's own sign-in, from the CLI's profile course) and
DATABRICKS_HTTP_PATH (the SQL warehouse that adds the row).

When the endpoint, the index or the model cannot be reached, the page shows the saved page for the
case (saved_answers.json beside this file), says so, and adds no row. The saved page is a stand-in the
course made up until the trainer's dry run replaces it: no row of the record holds it.
"""
from __future__ import annotations

import datetime
import html
import json
import os
import pathlib
import re
from typing import Any, Callable

HERE = pathlib.Path(__file__).resolve().parent
RECORD = "course.procedures.guidance_record"  # the guidance record, one row per answer shown
SCORE_ENDPOINT = "trainer-case-selection"  # the class's endpoint, which serves week 5's model
CHAT_MODEL = "databricks-gpt-6-luna"  # the course's chat model
NO_SCORE = "no score now"
NO_ANSWER = "the documents do not say"
EMPTY_ANSWER = "The model gave an empty answer. Run cell 1 again."
PASSAGE_COLUMNS = ["document", "section", "text", "access_label"]  # what the record keeps of a passage
# The asker the course gives: the examiner, whose group may read the public documents only.
ASKER = {"name": "the examiner", "group": "examiners", "labels": ["public"]}
# The index's name. The notebook's cell 3 sets it; the reference application reads it from the terminal.
GUIDANCE_INDEX = os.environ.get("GUIDANCE_INDEX") or None

# The model's input fields, in order, as week 5's get_score sends them.
SCORE_COLUMNS = [
    "filing_status", "wages_amt", "taxable_interest_amt", "other_income_amt", "total_income", "agi_amt",
    "deduction_amt", "deduction_missing", "total_tax_amt", "withholding_amt", "tax_to_agi", "deduction_to_agi",
]
# A plain name for each input field, as week 5's explanation shows it.
PLAIN_NAMES = {
    "filing_status": "Filing status",
    "wages_amt": "Wages (line 1a)",
    "taxable_interest_amt": "Taxable interest (line 2b)",
    "other_income_amt": "Other income (line 8)",
    "total_income": "Total income (line 9)",
    "agi_amt": "Adjusted gross income (line 11a)",
    "deduction_amt": "Deduction (line 12e)",
    "total_tax_amt": "Total tax (line 24)",
    "withholding_amt": "Tax withheld (line 25)",
    "tax_to_agi": "Tax as a share of adjusted gross income",
    "deduction_to_agi": "Deduction as a share of adjusted gross income",
    "deduction_missing": "Deduction line left empty",
}
SHOWN: dict[str, dict] = {}  # case number -> the row of the last page drawn for it in this session
_CLIENT = None


def _in_databricks() -> bool:
    """Return True when this runs in a Databricks notebook."""
    return "DATABRICKS_RUNTIME_VERSION" in os.environ


def _call(method: str, path: str, body: dict) -> dict:
    """Send one request to the workspace's REST API and return its JSON reply.

    In Databricks the workspace's own client sends it, signed as you. Elsewhere it is sent to
    DATABRICKS_HOST with the token in DATABRICKS_TOKEN.

    Args:
        method: "POST" or "GET".
        path: the API's path, such as /serving-endpoints/<name>/invocations.
        body: the request's JSON body.

    Returns:
        The reply's JSON.

    Raises:
        RuntimeError: outside Databricks, DATABRICKS_HOST or DATABRICKS_TOKEN is not set, or the
            workspace answers with an error.
    """
    global _CLIENT
    if _in_databricks():
        if _CLIENT is None:
            from databricks.sdk import WorkspaceClient
            _CLIENT = WorkspaceClient()
        return _CLIENT.api_client.do(method, path, body=body)
    host = os.environ.get("DATABRICKS_HOST", "").rstrip("/")
    token = os.environ.get("DATABRICKS_TOKEN", "")
    if not host or not token:
        raise RuntimeError("DATABRICKS_HOST or DATABRICKS_TOKEN is not set in the terminal that started this")
    import requests
    reply = requests.request(method, host + path, json=body, timeout=60,
                             headers={"Authorization": f"Bearer {token}"})
    if reply.status_code != 200:
        raise RuntimeError(f"the workspace answered {reply.status_code}: {reply.text[:200]}")
    return reply.json()


def load_cases(path: pathlib.Path = HERE / "data" / "cases.json") -> list[dict[str, Any]]:
    """Return the course's made-up cases, from data/cases.json beside this file."""
    return json.loads(path.read_text(encoding="utf-8"))


def find_case(case_id: str, cases: list[dict[str, Any]] | None = None) -> dict[str, Any] | None:
    """Return the case with this case number, or None when no case has it."""
    for case in cases if cases is not None else load_cases():
        if case["case_id"] == str(case_id).strip():
            return case
    return None


def top_features(case_id: str, count: int = 3, path: pathlib.Path = HERE / "data" / "pushes.json") -> list[dict[str, str]]:
    """Return the explanation: the features that moved this case's score most, the largest push first.

    Args:
        case_id: the case number, such as "CS-2026-0002".
        count: how many features to return.
        path: the made-up table of pushes, in the form of week 4's.

    Returns:
        One dict per feature: "feature", its plain name, and "direction", "up" or "down".
    """
    pushes = json.loads(path.read_text(encoding="utf-8"))["cases"].get(case_id, {})
    largest = sorted(pushes.items(), key=lambda item: abs(item[1]), reverse=True)[:count]
    return [{"feature": PLAIN_NAMES[name], "direction": "up" if push > 0 else "down"} for name, push in largest]


def get_score(case: dict[str, Any]) -> Any:
    """Return the class's endpoint's score for a case, as week 5's get_score does, or "no score now".

    Args:
        case: one case, with its twelve input fields under "features".

    Returns:
        The first value under "predictions", or "no score now" when the call fails.
    """
    body = {"dataframe_split": {"columns": SCORE_COLUMNS,
                                "data": [[case["features"][name] for name in SCORE_COLUMNS]]}}
    try:
        return _call("POST", f"/serving-endpoints/{SCORE_ENDPOINT}/invocations", body)["predictions"][0]
    except Exception:  # no permission, an endpoint asleep, or no workspace
        return NO_SCORE


def _short_name(feature: str) -> str:
    """Return a feature's plain name without its form line, such as "Other income"."""
    return re.sub(r"\s*\(line [^)]*\)", "", feature).strip()


def question_for(case: dict[str, Any], features: list[dict[str, str]]) -> str:
    """Build the question sent: the case's form type and the three features its explanation names.

    No header field (the taxpayer's name, identification number or address) and no amount goes in:
    only the fields this use needs.

    Args:
        case: one case; only its "form_type" is read.
        features: the explanation, from top_features().

    Returns:
        The question, in words.
    """
    names = [_short_name(f["feature"]) for f in features]
    listed = ", ".join(names[:-1]) + " and " + names[-1] if len(names) > 1 else "".join(names)
    return (f"A {case.get('form_type', 'Form 1040')} return was selected for examination. The features that "
            f"moved its score most are {listed}. What do the procedure documents say about how the "
            f"examination works and which records the taxpayer may be asked for?")


def search(question: str, filters: dict[str, list[str]] | None = None, k: int = 3) -> list[dict[str, str]]:
    """Return the top k passages for a question from the index whose name you typed, nearest first.

    Args:
        question: the question, in words. The index turns it into numbers with its own model.
        filters: the access filter, such as {"access_label": ["public"]}: only passages whose label is
            in the list come back.
        k: how many passages to return; the course uses 3.

    Returns:
        The passages, nearest first, each with its document, section, text and access label.

    Raises:
        RuntimeError: no index's name is set yet.
    """
    if not GUIDANCE_INDEX:
        raise RuntimeError("no index's name is set yet (cell 3, or GUIDANCE_INDEX in the terminal)")
    body = {"columns": PASSAGE_COLUMNS, "query_text": question, "num_results": k}
    if filters:
        body["filters_json"] = json.dumps(filters)
    found = _call("POST", f"/api/2.0/vector-search/indexes/{GUIDANCE_INDEX}/query", body)
    names = [column["name"] for column in found["manifest"]["columns"]]
    rows = (found.get("result") or {}).get("data_array") or []
    return [{name: str(row[i]) for i, name in enumerate(names) if name in PASSAGE_COLUMNS} for row in rows][:k]


def _text(content: object) -> str:
    """Return a reply's content as text: some models send a list of parts instead of one string."""
    if isinstance(content, list):
        return "".join(part.get("text", "") for part in content if isinstance(part, dict))
    return str(content or "")


def chat(system: str, user: str) -> str:
    """Send a system prompt and a user message to the course's chat model and return its answer."""
    body = {"messages": [{"role": "system", "content": system}, {"role": "user", "content": user}],
            "max_tokens": 1500}  # room for a reasoning model's reasoning and its answer
    reply = _call("POST", f"/serving-endpoints/{CHAT_MODEL}/invocations", body)
    return _text(reply["choices"][0]["message"].get("content"))


ask = None  # the answer function; off until it is pasted below (the reference application's route)

# ===== guidance.py: paste ask below this line. =====


# ===== guidance.py: paste ask above this line. =====


def _now() -> str:
    """Return the time now in UTC, to the second, as the record's asked_at holds it."""
    return datetime.datetime.now(datetime.timezone.utc).strftime("%Y-%m-%d %H:%M:%S")


def _saved() -> dict:
    """Return saved_answers.json: the saved stand-in page for each case."""
    return json.loads((HERE / "saved_answers.json").read_text(encoding="utf-8"))


def saved_row(case_id: str) -> dict | None:
    """Return the saved stand-in row for a case, with its saved score, or None when none is saved."""
    saved = _saved()
    record = saved["cases"].get(case_id)
    if record is None:
        return None
    passages = [dict(saved["passages"][section]) for section in record["sections"]]
    return {"case_id": case_id, "question_sent": record["question_sent"], "passages_found": passages,
            "answer": record["answer"], "asked_at": record["asked_at"], "score": record["score"],
            "source": "saved", "recorded": False}


INSERT = (f"INSERT INTO {RECORD} (case_id, question_sent, passages_found, answer, asked_at) "
          "VALUES (:case_id, :question_sent, :passages_found, :answer, to_timestamp(:asked_at))")


def add_row(row: dict) -> None:
    """Add one row to the guidance record: the case, the question sent, the passages found, the answer, when.

    In Databricks the notebook's Spark session adds it, as you. Elsewhere the SQL warehouse named by
    DATABRICKS_HTTP_PATH adds it.

    Raises:
        RuntimeError: outside Databricks, DATABRICKS_HTTP_PATH is not set, or the warehouse says no.
    """
    values = {"case_id": row["case_id"], "question_sent": row["question_sent"],
              "passages_found": json.dumps(row["passages_found"], ensure_ascii=False),
              "answer": row["answer"], "asked_at": row["asked_at"]}
    if _in_databricks():
        from databricks.sdk.runtime import spark
        spark.sql(INSERT, args=values)
        return
    http_path = os.environ.get("DATABRICKS_HTTP_PATH", "").strip()
    if not http_path:
        raise RuntimeError("DATABRICKS_HTTP_PATH is not set in the terminal that started this")
    body = {"warehouse_id": http_path.rstrip("/").split("/")[-1], "statement": INSERT, "wait_timeout": "30s",
            "parameters": [{"name": name, "value": value, "type": "STRING"} for name, value in values.items()]}
    reply = _call("POST", "/api/2.0/sql/statements", body)
    state = (reply.get("status") or {}).get("state")
    if state != "SUCCEEDED":
        raise RuntimeError(f"the SQL warehouse did not add the row: {state} {reply.get('status')}")


def get_guidance(case: dict[str, Any], features: list[dict[str, str]],
                 ask_function: Callable | None = None, use_saved: bool = False) -> dict:
    """Return the guidance for a case and add its row to the guidance record.

    Builds the question sent from the case's form type and the three features its explanation names,
    calls ask(question, asker) for the asker the course gives, and adds one row to the record. When
    the answer comes back empty, it adds no row and its note says to run cell 1 again. When the call
    fails, or use_saved is True, it returns the saved stand-in row instead and adds none.

    Args:
        case: one case.
        features: its explanation, from top_features().
        ask_function: the ask to call; None calls the ask pasted in this file.
        use_saved: show the saved stand-in row without calling anything.

    Returns:
        The row: case_id, question_sent, passages_found, answer and asked_at, with "source" ("model" or
        "saved"), "recorded" (True once the row is in the record) and "note" (what the page says about it).
    """
    question = question_for(case, features)
    note = ""
    if not use_saved:
        try:
            reply = (ask_function or ask)(question, ASKER)
            passages = [{k: str(p.get(k, "")) for k in PASSAGE_COLUMNS} for p in reply["passages"]]
            row = {"case_id": case["case_id"], "question_sent": question, "passages_found": passages,
                   "answer": str(reply["answer"]).strip(), "asked_at": _now(), "source": "model", "recorded": False}
            if not row["answer"]:  # a reasoning model can spend its whole reply on reasoning: no row for no answer
                row["note"] = EMPTY_ANSWER
                return row
            try:
                add_row(row)
                row["recorded"] = True
                row["note"] = f"One row added to {RECORD} for {case['case_id']}, asked_at {row['asked_at']} (UTC)."
            except Exception as failure:  # no permission to add rows, or no SQL warehouse set
                row["note"] = (f"No row was added to {RECORD} ({failure}). Tell the trainer, then see "
                               "\"If something cannot be reached\".")
            return row
        except Exception as failure:  # the index or the model cannot be reached
            note = f"The search or the model could not be reached ({failure}). "
    row = saved_row(case["case_id"])
    if row is None:
        return {"case_id": case["case_id"], "question_sent": question, "passages_found": [], "answer": "",
                "asked_at": "", "source": "none", "recorded": False,
                "note": note + "The course has no saved guidance for this case. Tell the trainer."}
    row["note"] = (note + "The saved page is in use: no call was made, and no row was added. It is a stand-in "
                   "until the trainer's dry run, and no row of the record holds it: in steps 6 and 7, read "
                   f"{row['case_id']} in saved_answers.json, beside this notebook.")
    return row


def claims(answer: str) -> list[dict[str, str]]:
    """Split an answer into its claims, one per line, each with the document and section it cites.

    Returns:
        One dict per claim: "text", "document" and "section" (both "" when the line cites nothing).
    """
    out = []
    for line in str(answer).splitlines():
        line = line.strip()
        if not line:
            continue
        text = re.sub(r"^(?:[-*]|\d+[.)])\s*", "", line)
        cited = re.search(r"\[([^\[\]]+)\]\s*\.?\s*$", text)
        document, section = "", ""
        if cited:
            text = text[:cited.start()].strip()
            document, _, section = cited.group(1).partition(",")
        out.append({"text": text, "document": document.strip(), "section": section.strip()})
    return out


def panel_html(row: dict | None, off_reason: str = "") -> str:
    """Return the guidance panel's markup: each claim with its document and section, or why it is empty."""
    parts = ['<section style="border:1px solid #888;padding:0.6rem 1rem;min-width:22rem;max-width:34rem">',
             "<h2 style=\"margin-top:0\">Guidance</h2>"]
    if row is None or not row.get("answer"):
        reason = off_reason or (row or {}).get("note") or "No guidance yet."  # why the panel is empty
        parts.append(f"<p style=\"color:#666\">{html.escape(reason)}</p>")
    elif NO_ANSWER in row["answer"].lower() and len(claims(row["answer"])) <= 1:
        parts.append(f"<p>{html.escape(NO_ANSWER.capitalize())}.</p>")
    else:
        parts.append("<p style=\"color:#666\">Advice from the procedure documents. Check each claim in its "
                     "source; the examiner decides.</p><ul>")
        for claim in claims(row["answer"]):
            source = f"{claim['document']}, {claim['section']}" if claim["section"] else "no source named"
            parts.append(f"<li>{html.escape(claim['text'])}<br><small>Source: {html.escape(source)}</small></li>")
        parts.append("</ul>")
    parts.append("</section>")
    return "".join(parts)


def page_html(case: dict[str, Any], score: Any, features: list[dict[str, str]], panel: str) -> str:
    """Return one case's page: its score and explanation on the left, the guidance panel beside them."""
    pushes = "".join(f"<li>{html.escape(f['feature'])}: pushed the score {f['direction']}</li>" for f in features)
    left = (f"<div><h1>{html.escape(case['case_id'])}</h1><p style=\"color:#666\">Simulated data for training. "
            f"Every case is fictional.</p><p><b>Form type:</b> {html.escape(str(case.get('form_type', '')))}</p>"
            f"<p><b>Selection score:</b> {html.escape(str(score))}</p>"
            f"<h3>Why this score</h3><ul>{pushes}</ul></div>")
    return f"<div style=\"display:flex;gap:2rem;font-family:sans-serif\">{left}{panel}</div>"


def draw_page(case_id: str, index: str | None = None, ask_function: Callable | None = None,
              use_saved: bool = False) -> dict:
    """Draw one case's page, as the notebook's cell 1 runs it, and return what it drew.

    With no ask or no index's name yet, the guidance panel is empty and nothing is asked. Once both are
    there, get_guidance fills the panel and adds the row to the record.

    Args:
        case_id: the case number, such as "CS-2026-0002".
        index: the index's name typed in cell 3, or None.
        ask_function: the ask pasted in cell 2, or None.
        use_saved: show the saved stand-in page (cell 1's USE_SAVED).

    Returns:
        {"html": the page's markup, "text": the page as plain lines, "row": the guidance row or None,
         "notes": what the page says about where its values came from}.
    """
    global GUIDANCE_INDEX
    case = find_case(case_id)
    if case is None:
        raise ValueError(f"No case has the number {case_id}. Case numbers look like CS-2026-0002.")
    features = top_features(case["case_id"])
    notes, row, off = [], None, ""
    saved = saved_row(case["case_id"]) if use_saved else None
    score = saved["score"] if saved else get_score(case)
    if score == NO_SCORE and not use_saved:
        saved = saved_row(case["case_id"])
        if saved:
            score = saved["score"]
            notes.append("The class's endpoint gave no score. The saved score is shown.")
    if index:
        GUIDANCE_INDEX = str(index).strip()
    if not callable(ask_function):
        off = "The panel is off: no ask yet. Paste ask in cell 2, the paste cell, then run cell 2."
    elif not index:
        off = "The panel is off: no index's name yet. Type it in cell 3, then run cell 3."
    else:
        row = get_guidance(case, features, ask_function, use_saved=use_saved)
        row["score"] = score
        notes.append(row.pop("note", ""))
        if not row.get("answer"):
            off = notes[-1]  # the panel shows why it is empty, such as an empty answer from the model
        SHOWN[case["case_id"]] = row
    page = page_html(case, score, features, panel_html(row, off))
    text = [f"{case['case_id']}  Selection score: {score}"] + [f"  {f['feature']}: pushed the score {f['direction']}"
                                                              for f in features]
    if row and row.get("answer"):
        text += ["Guidance:"] + [f"  - {c['text']} [{c['document']}, {c['section']}]" for c in claims(row["answer"])]
    else:
        text.append("Guidance: " + (off or "none"))
    return {"html": page, "text": "\n".join(text), "row": row, "notes": [n for n in notes if n]}


def show(page: dict, display_html: Callable | None = None) -> None:
    """Print the page's notes, then draw the page: in Databricks with displayHTML, elsewhere as text."""
    for note in page["notes"]:
        print(note)
    if display_html is not None:
        display_html(page["html"])
    else:
        print(page["text"])
