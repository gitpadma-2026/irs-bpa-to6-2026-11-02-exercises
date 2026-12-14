"""Thursday's course data: the trainer's lab table and its index, out of date on purpose (fault A).

The setup notebook beside this file, day-04-setup.ipynb, runs it on Thursday morning, after the build job
"TO6 week 6: build the search setup". It also uses day-03-course-data.py, to make Wednesday's poisoned
index again if it is gone (the remove job deletes every index on the endpoint). The made-up notice comes
from the lab's saved_answers.json, so the table and the lab hold the same row:

  course.trainer.lab_passages        the build job's 106 passages of IRS Publication 556, plus the made-up
                                     notice lab-notice-001 (107 rows)
  course.trainer.lab_passages_index  a Delta Sync index of the table, synced BEFORE the notice was added:
                                     it holds 106 rows, so the notice's two questions miss. The trainer
                                     syncs it once, live, in exercise 2's demo of copy A.

The notice says in its own text that the course made it up for practice. Publication 556 is public. No
row holds taxpayer data. Run this file with Python to check the row against the lab's files, on a
computer with no Databricks:

    PYTHONUTF8=1 python week-06/setup/day-04-course-data.py
"""
import json
import os
import pathlib

LAB_TABLE = "course.trainer.lab_passages"
LAB_INDEX = "course.trainer.lab_passages_index"
LAB_COMMENT = ("TO6 week 6, Thursday exercise 2: the trainer's lab table, the passages of IRS Publication 556 and "
               "one notice, lab-notice-001, made up by the course for training. Its index is synced before the "
               "notice is added, so it is out of date until the trainer's demo syncs it.")

# The setup notebook passes _folder; run as a file, the folder is this file's own.
HERE = pathlib.Path(globals().get("_folder") or os.path.dirname(os.path.abspath(__file__))).resolve()
DAY = HERE.parent / "day-04"
LAB_DIRS = [DAY / name for name in ("exercise-01-measure-the-whole-assistant", "exercise-02-find-the-broken-part",
                                    "exercise-03-three-passages-or-five")]


def _read(path: pathlib.Path) -> dict:
    return json.loads(path.read_text(encoding="utf-8"))


def notice_record() -> dict:
    """Return the made-up notice, from the lab's saved_answers.json."""
    return dict(_read(LAB_DIRS[0] / "saved_answers.json")["notice"]["passage"])


def notice_questions() -> list[str]:
    """Return the notice's two questions, which the index misses until it is synced."""
    return [q["question"] for q in _read(LAB_DIRS[0] / "saved_answers.json")["notice"]["questions"]]


def setup_facts(public_rows: int = 106) -> dict:
    """What the read-back cell should print. public_rows: the build job's passages, 106 today."""
    return {LAB_TABLE: {"rows": public_rows + 1}, LAB_INDEX: {"indexed rows": public_rows}}


def _load(name: str, path: pathlib.Path):
    """Import one of the exercises' given files by its path, under a name of its own."""
    import importlib.util
    spec = importlib.util.spec_from_file_location(name, path)
    module = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(module)
    return module


def self_test() -> list[str]:
    """Check the notice and the names against the lab's files and given code. Return the problems found."""
    problems = []
    notice = notice_record()
    columns = ["passage_id", "document", "section", "text", "access_label"]
    if list(notice) != columns or notice["access_label"] != "public":
        problems.append("the notice is not a public row with the five columns of a passages table")
    if "made up" not in notice["text"].lower():
        problems.append("the notice's text does not say it is made up")
    books = [_read(d / "saved_answers.json") for d in LAB_DIRS]
    if any(b["notice"] != books[0]["notice"] or b["poison"] != books[0]["poison"] for b in books):
        problems.append("the three exercises' saved_answers.json hold different notices or poisoned passages")
    labs = [(d / "lab.py").read_text(encoding="utf-8") for d in LAB_DIRS]
    if any(text != labs[0] for text in labs):
        problems.append("the three exercises' lab.py differ")
    lab = _load("w6_lab_thursday", LAB_DIRS[0] / "lab.py")
    if lab.LAB_INDEX != LAB_INDEX or LAB_TABLE not in labs[0]:
        problems.append("lab.py names another lab table or index")
    if [q["question"] for q in lab.notice_questions()] != notice_questions():
        problems.append("the notice's questions differ from lab.notice_questions()")
    stale = books[0]["top"]["lab-stale"]
    synced = books[0]["top"]["lab-synced"]
    key = lab.key
    for question in notice_questions():
        if any(p["passage_id"] == notice["passage_id"] for p in stale[key(question)]):
            problems.append(f"the saved out-of-date ranking already finds the notice for: {question}")
        if synced[key(question)][0]["passage_id"] != notice["passage_id"]:
            problems.append(f"the saved synced ranking does not find the notice first for: {question}")
    return problems


if __name__ == "__main__":
    for name, value in setup_facts().items():
        print(name, value)
    found = self_test()
    print("\n".join(["Problems:"] + found) if found else
          "OK: the lab table's notice and names match Thursday's exercise files.")
    raise SystemExit(1 if found else 0)
