"""Ask the served model for a case's score: week 5's scoring, with get_score already in place.

It reads the workspace's address and the course's token from the terminal that starts the
workbench: DATABRICKS_HOST and DATABRICKS_TOKEN, two of the four values the course gives.
"""
import os
from typing import Any

import requests

HOST = os.environ.get("DATABRICKS_HOST", "").rstrip("/")
ENDPOINT_URL = f"{HOST}/serving-endpoints/trainer-case-selection/invocations" if HOST else ""
token = os.environ.get("DATABRICKS_TOKEN", "")
TIMEOUT_SECONDS = 30  # the course's choice

# The model's input fields, in order.
COLUMNS = [
    "filing_status",
    "wages_amt",
    "taxable_interest_amt",
    "other_income_amt",
    "total_income",
    "agi_amt",
    "deduction_amt",
    "deduction_missing",
    "total_tax_amt",
    "withholding_amt",
    "tax_to_agi",
    "deduction_to_agi",
]


def get_score(case: list) -> object:
    """Send one case to the endpoint.

    Args:
        case: The case's values, in the order of COLUMNS.

    Returns:
        The endpoint's score, or 'no score now' when the call fails.
    """
    try:
        r = requests.post(
            ENDPOINT_URL,
            headers={'Authorization': f'Bearer {token}'},
            json={'dataframe_split': {'columns': COLUMNS, 'data': [case]}},
            timeout=TIMEOUT_SECONDS,
        )
    except requests.exceptions.RequestException:  # a timeout, or an address the workbench cannot reach
        print("The endpoint could not be reached. Check DATABRICKS_HOST.")
        return 'no score now'
    if r.status_code != 200:
        print(f"The endpoint answered {r.status_code}.")
        return 'no score now'
    return r.json()['predictions'][0]


def case_values(case: dict[str, Any]) -> list[Any]:
    """Return the case's values in the order of COLUMNS.

    Args:
        case: One case.

    Returns:
        The values.
    """
    return [case["features"][name] for name in COLUMNS]


def score_for(case: dict[str, Any]) -> Any:
    """Return the score that the case page shows.

    Args:
        case: One case.

    Returns:
        What get_score returns, or "no score now".
    """
    if not ENDPOINT_URL:
        print("DATABRICKS_HOST is not set.")
        return "no score now"
    if not token:
        print("DATABRICKS_TOKEN is not set.")
        return "no score now"
    return get_score(case_values(case))
