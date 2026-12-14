# Exercise 2: Give five answers one mark each, and trace one wrong answer (we do)

**Goal:** After this exercise, you can mark an answer right and supported or not, and say whether a wrong one came from the search or the answer.

**Scenario:** The course saved seven answers to questions of the evaluation set. Each answer cites a passage. You mark the first five as an examiner needs them marked, then find why one wrong answer is wrong. Answers 6 and 7 are for the optional part.

**(we do):** you do on five answers what the trainer just showed on two.

**AI tool:** none. No cell asks the model.

**Where you work:** this notebook, `week-06/day-02/exercise-02-mark-each-answer/exercise.ipynb`, in your Git folder of the course in Databricks. You type in cells 2, 3 and 4. If Genie Code, the Databricks AI helper, offers a **Quick Fix** under a cell, click **Reject**.

**Done when:** cell 5 prints `Done:` once the five marks and the trace are right.

**Cells:** Cell numbers here are the `# N.` at the top of each cell, not the gray numbers Databricks shows.

**Optional part:** Finished early? Mark answers 6 and 7 in cell 6.

**What you need to know first:**

- An answer is right and supported when it matches the expected answer and every claim in it is in the passage it cites. Otherwise it is not.
- A claim is one piece of information that an answer states. Cell 2 prints each claim of an answer on its own line.
- The expected passage is the one passage that holds a question's answer.
- A hit is a question whose expected passage is among the top 3 passages the search returns. A miss is one whose expected passage is not.

**What you have:**

- The seven saved answers, in the table `course.procedures.saved_answers`, and the course's copy, `saved_answers.json`, beside this notebook. You mark answers 1 to 5. Answers 6 and 7 are for the optional part. The course wrote the answers. The passages are the text of IRS Publication 556.
- `marking.py` and `check.py`, given code that you do not need to read.

**Start from:** this notebook, pulled today, as the course gives it, attached to the compute the trainer names in the **Connect** menu at the top right. No earlier exercise is needed. To start again, copy cells 2, 3 and 4 from `README.md` beside this notebook.

### Before step 1. Pull today's files

Why: the course changes exercises between days, and only a pull brings in the current version.

1. In your Git folder of the course, open the branch menu. To open it, click the branch name, such as `main`, beside the folder's name.
2. Choose **Pull**.
3. If this notebook was open, open it again from the folder.

You should see this exercise's folder, `exercise-02-mark-each-answer`, under `week-06/day-02`, and its notebook, `exercise.ipynb`, in it. If the folder has another name, pull again. If the name is still different, ask the trainer.

### Step 1. Read the saved answers

Why: every learner marks the same five answers, so the room can compare marks.

1. Run cell 1.

You should see a line that names `course.procedures.saved_answers` or `saved_answers.json`. Under it are the questions of the five answers you mark, numbered 1 to 5.

Notebook cell 1:

```python
# 1. Read the saved answers. You do not need to change this cell.
TABLE = "course.procedures.saved_answers"  # the trainer's saved answers

import os, sys
folder = os.getcwd()  # this notebook's folder; the copy in the answers folder finds the exercise's folder
if not os.path.exists(os.path.join(folder, "marking.py")):
    folder = os.path.join(folder, "..", "..", "exercise-02-mark-each-answer")
sys.path.insert(0, folder)
import importlib, marking, check
for module in (marking, check):
    importlib.reload(module)  # after a Pull, use the new files, not the copies Python kept from before

try:
    rows = [row.asDict(recursive=True) for row in spark.table(TABLE).collect()]
except Exception:  # the table is not there yet, or this is not Databricks
    rows = None
answers = marking.load(rows, TABLE)
```

### Step 2. Show one answer

Why: you mark an answer only after you read its expected answer and open its cited passage.

1. In cell 2, set `SHOW` to an answer's number, 1 to 5.
2. Run cell 2.
3. Show each answer in turn while you do step 3.

You should see the question, the expected passage and answer, the top 3 the search returned, the answer's claims, and the text of the cited passage.

Notebook cell 2:

```python
# 2. Show one answer. Change the number to see another one, 1 to 5.
SHOW = 1
print(marking.show(answers, SHOW))
```

### Step 3. Mark each answer

Why: an examiner needs an answer that is right and that they can check in its passage. One mark holds both tests.

1. Compare the answer that cell 2 shows with its expected answer.
2. Look for each claim in its cited passage.
3. Read each claim word by word. A claim that changes one word or one condition of the passage is not in the passage.
4. In cell 3, type the mark in the answer's place. Use this table:

| Mark | When | Why |
|---|---|---|
| `"yes"` | The answer matches the expected answer, and you find each claim in its cited passage. | Right and supported needs both tests. |
| `"no"` | The answer does not match the expected answer. | "A supported answer isn't enough either: it can repeat the wrong passage faithfully and still not answer the question." |
| `"no"` | The answer matches, but its cited passage does not say a claim. | "A right answer isn't enough: if its cited passage doesn't hold it, it came from somewhere other than the documents, and the examiner can't check it." |

5. Run cell 3.

You should see each answer's number and your mark.

Notebook cell 3:

```python
# 3. Your marks, in the order of the answers: "yes" for right and supported, "no" for not.
marks = [None, None, None, None, None]  # answers 1, 2, 3, 4 and 5
for n, mark in enumerate(marks, 1):
    print(f"Answer {n}: {mark}")
```

### Step 4. Trace one wrong answer

Why: you find which part failed before you change anything. A new instruction cannot fix a passage that never reached the model.

1. Pick one answer you marked `"no"`. Type its number in `trace_answer`.
2. Show it in cell 2. Is its expected passage among its top 3? Type `"hit"` or `"miss"` in `trace_row`.
3. Type the part that failed in `trace_failed`. Use this table:

| Hit or miss | What failed | Why |
|---|---|---|
| `"miss"` | `"search"` | "The answer to the question is in the document but did not rank highly enough to be returned to the user." |
| `"hit"` | `"answer"` | "Here the answer is present in the context, but the large language model failed to extract out the correct answer." |

On a hit, an answer that cites a passage that does not hold its claim also failed in the answer. The model had the right passage and did not use it.

4. Run cell 4.

You should see your three values on one line.

Notebook cell 4:

```python
# 4. Your trace of one answer you marked "no".
trace_answer = None  # its number, 1 to 5
trace_row = None     # "hit" or "miss": is its expected passage among its top 3?
trace_failed = None  # "search" or "answer": which part failed
print(trace_answer, trace_row, trace_failed)
```

### Step 5. Check

Why: cell 5 compares your marks and your trace with the course's.

1. Run cell 5. It prints `Done:`, or `Not yet:` with one line for each thing left.
2. Each line names a cell and a step. Do that step again.
3. Run cell 5 again.

You should see a line that starts with `Done:`.

Notebook cell 5:

```python
# 5. Check. You do not need to read this code. It runs check.py, beside this notebook.
print(check.in_notebook(globals()))
```

### Finished early?

Optional: `Done:` does not need it.

1. Show answers 6 and 7 in cell 2.
2. Mark each one as in step 3.
3. Type the two marks in cell 6.
4. Run cell 6.
5. Run cell 5.

You should see a line that starts with `Optional part:` under cell 5's result.

Notebook cell 6:

```python
# 6. Optional: your marks for answers 6 and 7, "yes" or "no".
more_marks = [None, None]  # answers 6 and 7
print(more_marks)
```

### Afterwards, together

1. Why would rewording Monday's instruction not fix the answer whose search missed?
2. When the search found the passage and the answer was still wrong, what would you change first, and why?

The answer, after you try: [`answers/exercise-02-mark-each-answer`](https://github.com/GitRollTraining/irs-bpa-to6-2026-11-02-exercises/tree/main/week-06/day-02/answers/exercise-02-mark-each-answer).
