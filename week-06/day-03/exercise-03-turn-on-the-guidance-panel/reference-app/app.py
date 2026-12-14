"""The case workbench, with the guidance panel beside the score.

The case page shows the served score, its explanation and the guidance panel. The panel's answer comes
from get_guidance in guidance.py, in this exercise's folder (the folder above this one), which calls
the ask pasted between guidance.py's two "# =====" lines.
"""
import sys
from datetime import date
from pathlib import Path

from flask import Flask, abort, render_template
from markupsafe import Markup

import cases
import explain
import scoring

sys.path.insert(0, str(Path(__file__).resolve().parent.parent))  # the exercise's folder, where guidance.py is
import guidance  # noqa: E402

app = Flask(__name__)

SHOW_EXPLANATION = True  # the explanation beside the score, as in week 5


@app.template_filter("money")
def money(amount: int) -> str:
    """Format whole dollars for a page.

    Args:
        amount: Whole US dollars.

    Returns:
        The amount, such as "$12,250".
    """
    return f"${amount:,.0f}"


@app.route("/")
def case_list() -> str:
    """Show every case.

    Returns:
        The case list page.
    """
    all_cases = cases.case_list(cases.load_cases(), date.today())
    return render_template("list.html", cases=all_cases)


def guidance_panel(case: dict, explanation: list[dict[str, str]]) -> Markup:
    """Return the guidance panel for a case: the answer of the pasted ask, or why the panel is off.

    Args:
        case: One case.
        explanation: The three features that moved its score most, from explain.top_pushes.

    Returns:
        The panel's markup, from guidance.py.
    """
    if not callable(guidance.ask):
        return Markup(guidance.panel_html(None, "The panel is off: no ask yet. Paste ask between "
                                                "the two \"# =====\" lines of guidance.py, save it, and start the workbench again."))
    if not guidance.GUIDANCE_INDEX:
        return Markup(guidance.panel_html(None, "The panel is off: GUIDANCE_INDEX is not set."))
    row = guidance.get_guidance(case, explanation)
    print(row.get("note", ""))  # to the workbench terminal: the row added, or why none was
    return Markup(guidance.panel_html(row))


@app.route("/cases/<case_id>")
def case_page(case_id: str) -> str:
    """Show one case, with the served score, its explanation and the guidance panel.

    Args:
        case_id: The case number, such as "CS-2026-0002".

    Returns:
        The case page.

    Raises:
        NotFound: No case has this number.
    """
    case = cases.find_case(cases.load_cases(), case_id)
    if case is None:
        abort(404)
    view = cases.case_view(case, date.today())
    view["score"] = scoring.score_for(case)  # the served score
    view["explanation"] = explain.top_pushes(case_id) if SHOW_EXPLANATION else []
    view["guidance"] = guidance_panel(case, view["explanation"])
    return render_template("case.html", case=view)
