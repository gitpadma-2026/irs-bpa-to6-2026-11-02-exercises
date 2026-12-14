"""Run the given split function, split_document.py, on irs-audits-page.md with each rule, as cells 3 and 4
of the answer notebook call it, and compare its counts with the check's. No Databricks is needed. From
the course folder:

    python3 week-06/day-01/answers/exercise-01-find-the-cited-passage-and-split/run_split.py
"""
import sys
from pathlib import Path

EXERCISE = Path(__file__).resolve().parents[2] / "exercise-01-find-the-cited-passage-and-split"
sys.path.insert(0, str(EXERCISE))
import check  # noqa: E402
import split_document  # noqa: E402

document = (EXERCISE / "irs-audits-page.md").read_text(encoding="utf-8")
print("Cell 3 prints:")
for kind, text in split_document.blocks(document):
    print(f"  {kind}: {' '.join(text.split()[:8])} ...")
for rule in ("sections", "paragraphs"):
    passages = split_document.split(document, rule, "IRS audits page", "public")
    assert len(passages) == check.expected(rule), (rule, len(passages), check.expected(rule))
    assert all(p["document"] and p["section"] and p["text"] and p["access_label"] for p in passages)
    print(f"{rule}: {len(passages)} passages, each with its document, section, text and access label")
