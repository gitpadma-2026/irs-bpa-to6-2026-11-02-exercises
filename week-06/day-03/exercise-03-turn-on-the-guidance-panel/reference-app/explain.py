"""The explanation beside a case's score: the three features that moved it most.

It reads data/pushes.json, a table that the course made up in the form of week 4's pushes. The
page shows each feature's plain name and the direction of its push, and no number.
"""
import json
from pathlib import Path

PUSHES_FILE = Path(__file__).parent / "data" / "pushes.json"

# A plain name for each input field of the model's signature.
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


def top_pushes(case_id: str, count: int = 3) -> list[dict[str, str]]:
    """Return the features that moved this case's score most, the largest push first.

    Args:
        case_id: The case number, such as "CS-2026-0002".
        count: How many features to return.

    Returns:
        One dict per feature: "feature", its plain name, and "direction", "up" or "down".
        An empty list when the table has no pushes for the case.
    """
    table = json.loads(PUSHES_FILE.read_text(encoding="utf-8"))
    pushes = table["cases"].get(case_id, {})
    largest = sorted(pushes.items(), key=lambda item: abs(item[1]), reverse=True)[:count]
    return [{"feature": PLAIN_NAMES[name], "direction": "up" if push > 0 else "down"}
            for name, push in largest]
