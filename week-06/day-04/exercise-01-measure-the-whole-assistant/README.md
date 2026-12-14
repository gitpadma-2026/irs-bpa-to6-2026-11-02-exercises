# Exercise 1: Measure the whole assistant, keep its numbers as a run, and sort each miss (we do)

**Goal:** After this exercise, you can measure the whole assistant on one question set, keep its three numbers as an MLflow run, and say for each miss whether the search or the answer failed.

**Scenario:** On Friday you hand in your own assistant, and a reviewer will ask how well it works. A number said aloud in class is gone by Monday. Today you measure the course's copy of the assistant on twenty questions and your own two, and you keep the numbers where anyone can open them.

**(we do):** you do on the whole set what the trainer just showed on two answers and one miss.

**AI tool:** the course's chat model, `databricks-gpt-6-luna`. Cell 3 asks it nine times: for the five answers you mark and the four questions the documents cannot answer.

**Where you work:** this notebook, `week-06/day-04/exercise-01-measure-the-whole-assistant/exercise.ipynb`, in your Git folder of the course in Databricks. You type in cells 2, 4 and 5. Close each tip that Databricks shows. If Genie Code, the workspace's AI helper, offers a **Quick Fix** under a cell, click **Reject**: it can change what you typed.

**Done when:** cell 7 prints `Done:` with the three numbers.

**Cells:** a cell's number is the `# N.` comment on its first line, not the gray number that Databricks shows.

**Optional part:** Finished early? Cell 8 shows the passages of a question that hit, so you can say whether the answer used the top one.

**What you need to know first:**

- The assistant is the course's copy of this week's assistant: it searches the index for the top 3 passages, puts them in the grounded prompt with the clause and the passages marked as data, and asks the model. The course gives a working copy of it in `lab.py`, so you need none of your own work.
- The three numbers:

| Number | What it counts | Which part it tests |
|---|---|---|
| Hit rate | the questions whose expected passage is among the top 3 (Tuesday) | the search |
| Marked right and supported | the five answers you mark by hand (Tuesday) | the answer |
| Says "the documents do not say" | the four questions the documents cannot answer, answered with those words and no number, form or amount of the answer's own (Tuesday's clause) | the answer |

- A run is one record in an MLflow experiment: the settings and the numbers they gave. You kept runs of your trained model in week 4. A run kept today can be compared with a run kept after a change.
- A miss is a question the assistant got wrong. It is the search's when the expected passage is not among the passages returned: the model never saw it. It is the answer's when the passage was returned and the answer still went wrong.

**What you have:**

- `lab.py` and `check.py`, given code beside this notebook. You do not need to read them.
- `lab_questions.json`: the lab's twenty questions. Sixteen have an expected passage in IRS Publication 556; four cannot be answered from the documents. Twelve are Tuesday's; eight were written for today.
- The trainer's shared index, `course.trainer.passages_index`, over `course.procedures.passages`. You do not need your own index.
- `saved_answers.json`: the course's saved passages and answers. The cells use them only when the index or the model cannot be reached.

**Start from:** this notebook, pulled today, as the course gives it. Step 1 attaches it to compute. No earlier exercise is needed. To start again, copy cells 2, 4 and 5 from their code blocks in this exercise's `README.md`.

### Before step 1. Pull today's files

Why: the course changes exercises between days, and only a pull brings in the current version.

1. In your Git folder of the course, open the branch menu. To open it, click the branch name, such as `main`, beside the folder's name.
2. Choose **Pull**.
3. Close the Pull window.
4. If this notebook was open, open it again from the folder. Then you see the version you pulled.

You should see this exercise's folder, `exercise-01-measure-the-whole-assistant`, under `week-06/day-04`, and its notebook, `exercise.ipynb`, in it. If the folder has another name, your copy is out of date. Pull again. If the name is still different, ask the trainer.

### Step 1. Load the lab

Why: the notebook runs only on compute, and cell 1 loads the course's copy of the assistant and its twenty questions.

1. Attach the notebook to compute. Compute is the computers that Databricks runs a notebook on. Open the **Connect** menu at the top right, and choose the compute that the trainer names.
2. Run cell 1.

You should see the compute's name in the **Connect** menu. Under cell 1, you see `Index: course.trainer.passages_index`, `Model: databricks-gpt-6-luna` and `Questions: 20, of which 4 cannot be answered from the documents`.

Notebook cell 1:

```python
# 1. The lab: the course's copy of the assistant and its twenty questions. Change only USE_SAVED, and only as the trainer says.
USE_SAVED = False  # True: use the course's saved passages and answers. See "If the model cannot be reached".

import os, sys
folder = os.getcwd()  # this notebook's folder, where lab.py and check.py are
if not os.path.exists(os.path.join(folder, "lab.py")):
    folder = os.path.join(folder, "..", "..", "exercise-01-measure-the-whole-assistant")
sys.path.insert(0, folder)  # for the cells below
import importlib, lab, check
for module in (lab, check):
    importlib.reload(module)  # after a Pull, use the new files, not the copies Python kept from before

QUESTIONS = lab.questions()
print("Index:", lab.WORKING["index"])
print("Model:", lab.MODEL)
print(f"Questions: {len(QUESTIONS)}, of which {sum(not lab.answerable(q) for q in QUESTIONS)} cannot be answered from the documents")
```

### Step 2. Type your two questions

Why: the course's questions show how the assistant does on questions the course chose. Yours show how it does on an examiner's own wording. Add two questions of your own, each with the section of Publication 556 that answers it.

1. In cell 2, type two questions of your own in place of `None`, in quotes. If you do not have them, write two now about examinations.
2. Type each one's expected section, the section name exactly as the passages print it, such as `"Recordings"`.
3. Run cell 2.

Write each question in your own words: the check refuses a copy of one of the twenty. If you change cell 2 after step 3, run cell 3 again.

You should see your two questions and their sections.

Notebook cell 2:

```python
# 2. Your two questions, each with the section of Publication 556 that answers it.
MY_QUESTIONS = [
    {"question": None, "expected_section": None},
    {"question": None, "expected_section": None},
]
for row in MY_QUESTIONS:
    print(row["question"], "->", row["expected_section"])
```

### Step 3. Measure the whole assistant

Why: one cell runs every question through the assistant, so the numbers come from the same settings each time. The search runs for all twenty-two questions. The model answers only the five you mark and the four the documents cannot answer, since the hit rate needs no answer.

1. Run cell 3. It takes about a minute.

You should see `Hit rate:` and `Says "the documents do not say":` with their counts. Then `Misses:`, each with the section it expected and the sections the search returned. If a question the documents cannot answer got an answer without those words, it is under `Misses: the answer went wrong`, with its answer. Then `Answers:`, nine answers with their passages. The numbers, the misses and the answers can differ from run to run, so yours can differ from a classmate's and from the course's saved run.

Notebook cell 3:

```python
# 3. Measure the working assistant on the twenty questions and your two. You do not need to change this cell.
RESULT = lab.measure(dict(lab.WORKING), QUESTIONS + lab.own_questions(MY_QUESTIONS), marked=lab.marked(), use_saved=USE_SAVED)
```

### Step 4. Mark five answers by hand

Why: the hit rate says whether the search found the passage. Only a reader can say whether the answer is right and supported. You mark five, as on Tuesday. Use this table:

| Mark | When |
|---|---|
| `"right and supported"` | The answer matches what the expected passage says, and each claim is in the passage it cites. |
| `"not"` | The answer is wrong, gives something no passage says, cites a passage that does not hold it, or does not answer. |

Do these steps:

1. Under cell 3, read the answers to questions 1, 4, 6, 11 and 15, with their passages.
2. In cell 4, type one mark for each question in place of `None`, in quotes: `"right and supported"` or `"not"`, nothing else. An answer that is right but not supported is `"not"`.
3. Run cell 4.

You should see your five marks and `Marked right and supported:` with a share.

Notebook cell 4:

```python
# 4. Your marks for the five answers: "right and supported" or "not".
MARKS = {1: None, 4: None, 6: None, 11: None, 15: None}

print("Marks:", MARKS)
share = check.marked_share(MARKS)
print("Marked right and supported:", share if share is not None else "type every mark first")
```

### Step 5. Sort each miss: the search's or the answer's

Why: a fix goes to the part that failed. A miss is the search's when its expected passage is not among the passages returned: no prompt could fix it. It is the answer's when the passage was there and the answer still went wrong. Each miss is one of these:

- a question under `Misses:` in cell 3;
- a question you marked `"not"` in cell 4;
- a question the documents cannot answer that got an answer of its own: cell 3 lists it under `Misses: the answer went wrong`.

Do these steps:

1. For each miss, read the passages the search returned.
2. In cell 5, put its question number in `search_part` or in `answer_part`.
3. Run cell 5.

You should see the two lists. A list can stay empty.

Notebook cell 5:

```python
# 5. Each miss's question number, in the list of the part that failed.
search_part = []  # the expected passage is not among the passages returned
answer_part = []  # the passage was returned, and the answer still went wrong

print("The search's:", search_part)
print("The answer's:", answer_part)
```

### Step 6. Keep the numbers as a run

Why: kept as a run, the numbers and the settings that made them stay in your experiment, `/Users/<you>/week-06-thursday-lab`. Exercises 2 and 3 and Friday compare new runs with this one.

1. Run cell 6.
2. Open the experiment: in the left sidebar, click **Experiments**, then `week-06-thursday-lab`.

You should see `Kept as the run 'working assistant, 3 passages'` under cell 6. In the experiment, you see the run with its parameters (the index, the number of passages, the access labels, the clause and the passages marked as data) and its three metrics. If you run cell 6 again, its new run replaces the one it kept before, so the experiment holds one run of this name. If the cell says the run was not kept, tell the trainer.

Notebook cell 6:

```python
# 6. Keep the three numbers and the settings as one run in your experiment. You do not need to change this cell.
RESULT["marked_share"] = check.marked_share(MARKS)
RUN = lab.keep_run("working assistant, 3 passages", RESULT)
```

### Step 7. Check

Why: cell 7 tells you whether your questions, marks and sorting follow steps 2, 4 and 5, then prints the three numbers.

1. Run cell 7.
2. If it prints `Not yet:`, do the step that each line under it names. Then run cell 7 again.

You should see a line that starts with `Done:`, with the three numbers. With the course's saved answers, cell 7 also compares your marks with the course's.

Notebook cell 7:

```python
# 7. Check. You do not need to read this code. It runs check.py, beside this notebook.
try:
    print(check.in_notebook(globals()))
except NameError as missing:  # cell 1 has not run since the notebook was opened
    print(f"Not yet: {missing.name} has no value yet. Run each cell above this one, from cell 1 down, then this one.")
```

### If the model cannot be reached

Do this if cell 3 stops with a message about the index or the model, or if the trainer says so.

1. Tell the trainer.
2. In cell 1, change `USE_SAVED = False` to `USE_SAVED = True`.
3. Run cell 1, then cell 3 again.
4. Mark the course's saved answers as the table in step 4 says.

You should see the lines `The course's saved passages are in use, not a new search.` and `The course's saved answers are in use, not a new model call.` above the numbers. The saved copy holds only the lab's twenty questions, so your two are left out, and a line says so. Cell 6 cannot keep a run then: the check accepts that.

### Finished early?

Optional: cell 7 does not check it.

1. In cell 8, type the number of a question that hit in place of `None`.
2. Run cell 8.
3. Say whether its answer used the top passage or another one.

You should see the question's passages, nearest first, and its answer if cell 3 asked for one.

Notebook cell 8:

```python
# 8. Optional: the passages of one question that hit. Cell 7 does not check it.
NUMBER = None  # a question number from cell 3

for row in RESULT["rows"]:
    if row["question_id"] == NUMBER:
        for place, p in enumerate(row["top"], 1):
            print(place, p["section"], ":", " ".join(p["text"].split())[:200])
        print("Answer:", row.get("answer", "not asked in cell 3"))
```

### Afterwards, together

1. Your hit rate and a classmate's are both kept as runs. What would you need to know about the two runs before you said one assistant is better?
2. Which of your misses could a change to the prompt fix, and which could it not?

The answer, after you try: [`answers/exercise-01-measure-the-whole-assistant`](https://github.com/GitRollTraining/irs-bpa-to6-2026-11-02-exercises/tree/main/week-06/day-04/answers/exercise-01-measure-the-whole-assistant).
