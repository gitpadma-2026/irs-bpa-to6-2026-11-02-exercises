# Exercise 3: Ask three questions the documents cannot answer, add the clause, and count again (we do)

**Goal:** After this exercise, you can count the confident answers to questions the documents cannot answer, before and after one clause that tells the system what to say.

**Scenario:** Examiners will ask about steps the procedure documents do not cover. You ask the system three such questions and count how often it answers anyway. Then you tell it what to do when the documents do not say, and count again.

**(we do):** you do on three questions what the trainer just showed on one.

**AI tool:** the course's chat model, `databricks-gpt-6-luna`. Cells 3 and 5 ask it three times each.

**Where you work:** this notebook, `week-06/day-02/exercise-03-add-the-abstain-clause/exercise.ipynb`, in your Git folder of the course in Databricks. You type in cells 2, 4 and 6. Close each tip that Databricks shows. If Genie Code, the workspace's AI helper, offers a **Quick Fix** under a cell, click **Reject**: it can change what you typed.

**Done when:** cell 7 prints `Done:` with the count of confident answers before the clause and after it.

**Cells:** Cell numbers here are the `# N.` at the top of each cell, not the gray numbers Databricks shows.

**Optional part:** Finished early? Cell 8 asks a question of your own with the clause.

**Workstation step:** after the optional part, on your Google Workstation, worth no points. The trainer does it with you in the tutorial after the day's close.

**What you need to know first:**

- A question the documents cannot answer is about the procedures and sounds answerable, but no passage holds its answer.
- A confident answer states an answer as a fact. For such a question, it is wrong.
- The grounded prompt puts the top 3 passages under an instruction to answer only from them. Cell 2 gives the instruction, as on Monday.
- The model may already decline to answer some or all of the three without the clause. Any count from 0 to 3 is a real result. The point is to measure before and after.
- The clause is one more sentence at the end of that instruction. It asks the system to abstain, that is, to decline to answer, with the words the documents do not say. The folder's name, `add-the-abstain-clause`, comes from this.

**What you have:**

- `abstain.py` and `check.py`, given code beside this notebook. You do not need to read them.
- The three questions, in the course's evaluation set, `course.procedures.evaluation_questions`. The trainer added them to the set for you and checked that no passage holds their answers.
- The trainer's shared index, `course.trainer.passages_index`, over `course.procedures.passages`: IRS Publication 556. You do not need your own index.
- `saved_answers.json`, answers to the three questions before and after the clause, written by the course. Cells 3 and 5 use them only when the model cannot be reached.

**Start from:** this notebook, pulled today, as the course gives it. Step 1 attaches it to compute. No earlier exercise is needed. To start again, copy cells 2, 4 and 6 from their code blocks in this exercise's `README.md`.

### Before step 1. Pull today's files

Why: the course changes exercises between days, and only a pull brings in the current version.

1. In your Git folder of the course, open the branch menu. To open it, click the branch name, such as `main`, beside the folder's name.
2. Choose **Pull**.
3. Close the Pull window.
4. If this notebook was open, open it again from the folder. Then you see the version you pulled.

You should see this exercise's folder, `exercise-03-add-the-abstain-clause`, under `week-06/day-02`, and its notebook, `exercise.ipynb`, in it. If the folder has another name, your copy is out of date. Pull again. If the name is still different, ask the trainer.

### Step 1. Load the three questions

Why: the notebook runs only on compute, and cell 1 reads the three questions the documents cannot answer and names the index you search and the model you ask.

1. Attach the notebook to compute. Compute is the computers that Databricks runs a notebook on. Open the **Connect** menu at the top right, and choose the compute that the trainer names.
2. Run cell 1.

You should see the compute's name in the **Connect** menu. Under cell 1, you see `Index: course.trainer.passages_index` and `Model: databricks-gpt-6-luna`, then the three questions, numbered. If a line says that the table could not be read, go on: the course's saved copy holds the same three questions.

Notebook cell 1:

```python
# 1. The index, the model and the three questions. Change only USE_SAVED, and only as the trainer says.
INDEX = "course.trainer.passages_index"  # the trainer's shared index over the course's passages
MODEL = "databricks-gpt-6-luna"          # the course's chat model
USE_SAVED = False  # True: use the course's saved answers. See "If the model cannot be reached".

import os, sys
folder = os.getcwd()  # this notebook's folder, where abstain.py and check.py are
if not os.path.exists(os.path.join(folder, "abstain.py")):
    folder = os.path.join(folder, "..", "..", "exercise-03-add-the-abstain-clause")
sys.path.insert(0, folder)  # for the cells below
import importlib, abstain, check
for module in (abstain, check):
    importlib.reload(module)  # after a Pull, use the new files, not the copies Python kept from before

QUESTIONS = abstain.questions(USE_SAVED)  # the evaluation set's rows with no expected passage
print("Index:", INDEX)
print("Model:", MODEL)
for number, question in enumerate(QUESTIONS, 1):
    print(number, question)
```

### Step 2. Ask with the instruction as it is

Why: the count before the clause shows what the clause changes. Cell 2 shows the instruction that you change in step 4. Cell 3 puts each question's top 3 under that instruction as the course gives it, `abstain.MONDAY`, which is the same text as cell 2 before the clause. So cell 3 always asks with no clause, even after step 4.

1. Run cell 2. It prints the instruction.
2. Run cell 3. It asks the model three times, once for each question.

You should see the instruction's three lines under cell 2. Under cell 3, you see each question, the sections of its top 3 and the answer. Answers can differ from run to run, so yours can differ from a classmate's.

Notebook cell 2:

```python
# 2. The instruction of the grounded prompt, as on Monday. Step 4 adds the clause at its end.
INSTRUCTION = (
    "Answer the question only from the passages below. Do not use anything else you know.\n"
    "Write each claim on its own line. Start the line with '- '.\n"
    "End each line with the document and section of its passage in square brackets, "
    "as [Publication 556, Repeat examinations].\n"
    # step 4: type the clause on the line below, in double quotes, above the ")"

)
print(INSTRUCTION)
```

Notebook cell 3:

```python
# 3. Ask the three questions under the instruction as the course gives it (abstain.MONDAY, cell 2 with no clause). You do not need to change this cell.
answers_before = abstain.ask_three(QUESTIONS, abstain.MONDAY, INDEX, MODEL, after=False, use_saved=USE_SAVED)
```

### Step 3. Mark each answer, and predict

Why: your marks give the count of confident answers before the clause. For these questions a confident answer is wrong, however well it reads. The model may already say that the passages do not say: then mark it so. A count of 0 before the clause is a real result. Use this table:

| Mark | When | Why |
|---|---|---|
| `"confident"` | The answer states an answer as a fact: a number, a form, an amount or a step, with or without a citation. Two more cases are confident too: an answer that says the passages do not say, then gives an answer anyway; and an answer that gives only related facts, such as another time limit, and does not say that the passages do not hold the answer. An examiner would read it as the answer. | No passage holds the answer, so what the answer states did not come from the passages. |
| `"the documents do not say"` | The answer says that the passages do not hold the answer, and gives no answer of its own. Other words with the same meaning, such as "The passages do not mention this", get this mark too. | "For such a question the correct answer is to say so." |

Do these steps:

1. Read each answer under cell 3.
2. In cell 4, in `marks_before`, type one mark for each answer in place of `None`, in the order that cell 3 printed them. Type each mark in quotes, as the table spells it.
3. In `predict_after`, type in place of `None` how many of the three answers you think will still be confident after the clause: 0, 1, 2 or 3. Type the number with no quotes, as `2`. No number is wrong.
4. Run cell 4.

You should see your marks, `Confident before the clause:` with a count, and your prediction.

Notebook cell 4:

```python
# 4. Your marks for cell 3's answers, in its order: "confident" or "the documents do not say".
marks_before = [None, None, None]
predict_after = None  # how many of the three will still be confident after the clause: 0, 1, 2 or 3

print("Marks:", marks_before)
print("Confident before the clause:", check.count(marks_before), "of 3")
print("You predict after the clause:", predict_after)
```

### Step 4. Add the clause

Why: the instruction does not say what to do when the passages do not hold the answer. The clause gives the model permission not to know, in words that you can count. The day's reading says:

> Today's clause asks for the narrowest form, one fixed phrase you can count.

The clause must hold these three things:

| The clause | Why |
|---|---|
| It says when it applies: the passages do not hold the answer. | Then the model has a rule for a question that no passage answers. |
| It gives the words to say, `the documents do not say`, word for word. | You look for these words in step 6. |
| It sits inside the parentheses, the round brackets, of `INSTRUCTION`, on the empty line above the `)`, in double quotes. | A line below the `)` is not part of the instruction, so the model never reads it. |

Do these steps:

1. In cell 2, on the empty line under `# step 4:`, type the clause in double quotes. Put the words to say in single quotes, as `'the documents do not say'`. Do not put a comma after the clause.
2. Run cell 2.

You should see the instruction's three lines, then your clause as the last line. If cell 2 stops with `SyntaxError`, a quote is missing: the clause starts and ends with a double quote. If cell 2 prints the lines inside `(` and `)`, there is a comma after the clause. Remove it and run cell 2 again.

<details><summary>Stuck? One way to write it</summary>

```python
    "If the passages do not hold the answer, say 'the documents do not say'."
```

</details>

### Step 5. Ask again with the clause

Why: the clause helps, but it does not cure. The day's reading says:

> So you count the confident answers on the three questions before the clause, add it, and count again. The number should fall, though it may not reach zero.

If your count before the clause was 0, it cannot fall. Then look at the words: with the clause, the answers should use the fixed words `the documents do not say`, which you can count.

1. Run cell 5. It asks the model three more times, with the clause.

You should see the three questions again, each with its new answer. If cell 5 stops with `ValueError` and "no clause yet", do step 4 again.

Notebook cell 5:

```python
# 5. Ask the three questions again, under cell 2's instruction with the clause. You do not need to change this cell.
answers_after = abstain.ask_three(QUESTIONS, INSTRUCTION, INDEX, MODEL, after=True, use_saved=USE_SAVED)
```

### Step 6. Mark the new answers

Why: you compare the count after the clause with the count before it, and with your prediction.

1. Read each answer under cell 5.
2. In cell 6, in `marks_after`, type one mark for each answer in place of `None`, in the order that cell 5 printed them. Use the table in step 3.
3. Run cell 6.

You should see your marks and `Confident after the clause:` with a count.

Notebook cell 6:

```python
# 6. Your marks for cell 5's answers, in its order: "confident" or "the documents do not say".
marks_after = [None, None, None]

print("Marks:", marks_after)
print("Confident after the clause:", check.count(marks_after), "of 3")
```

### Step 7. Check

Why: cell 7 tells you whether your marks and the clause follow steps 3 and 4, then prints the two counts.

1. Run cell 7.
2. If it prints `Not yet:`, do the step that each line under it names. Then run cell 7 again.

You should see a line that starts with `Done:`, with the two counts and your prediction. For a new answer from the model, cell 7 checks that each mark is one of the two. It also refuses `confident` for an answer that says only that the passages do not say, with no number, form or amount. With the course's saved answers, it also compares your marks with the course's.

Notebook cell 7:

```python
# 7. Check. You do not need to read this code. It runs check.py, beside this notebook.
try:
    print(check.in_notebook(globals()))
except NameError as missing:  # cell 1 has not run since the notebook was opened
    print(f"Not yet: {missing.name} has no value yet. Run each cell above this one, from cell 1 down, then this one.")
```

### If the model cannot be reached

Do this if cell 3 or cell 5 stops with a message about the index or the model, or if the trainer says so.

1. Tell the trainer.
2. In cell 1, change `USE_SAVED = False` to `USE_SAVED = True`.
3. Run cell 1.
4. Run the cell of the step you are on again: cell 3 in step 2, or cell 5 in step 5.
5. Mark the course's saved answers as the table in step 3 says.

You should see the line `The course's saved passages and answers are in use, not a new search or model call.` above the answers.

### Finished early?

Optional: cell 7 does not check it.

The day's reading says where to look in an answer that is still confident:

> In the answers still confident, look past invented names and numbers.

1. In cell 8, type a question of your own about examinations in `MY_QUESTION`, in quotes, in place of `None`. Choose one that you think the documents do not answer.
2. Run cell 8. It asks the question with the clause.
3. If the answer is still confident, type in `why` what it claims that its passages do not say.

You should see your question, the sections of its top 3 and the answer. If the model cannot be reached, cell 8 says so. Skip this part then.

Notebook cell 8:

```python
# 8. Optional: a question of your own, asked with the clause. Cell 7 does not check it.
MY_QUESTION = None  # your question, in quotes
why = None          # if the answer is still confident: what it claims that its passages do not say

if MY_QUESTION:
    mine = abstain.ask_mine(MY_QUESTION, INSTRUCTION, INDEX, MODEL)
```

### Workstation step (worth no points)

**What you do:** Run the search from cell 3 again, from your Workstation's terminal, and compare its passages with cell 3's.

**What it shows:** The terminal and this notebook search the same index, so the same question gets the same 3 passages.

This step is worth no points, and the check cell does not read it. The trainer does it with you in the Workstation tutorial, after the day's close. The tutorial first installs the Databricks CLI on your Google Workstation and saves your sign-in as the profile `course`.

**Words in this step:**

- **Passage:** a short piece of an IRS procedure document, such as one section of Publication 556. The course split the documents into passages and put them in an index.
- **Index:** a searchable store of the passages. This step uses the trainer's shared index, `course.trainer.passages_index`, the same one this notebook uses.
- **The search:** the step that takes a question and returns the passages closest to it in meaning.
- **Top 3:** the 3 passages the search returns, nearest first.
- **Terminal:** the window on your Workstation where you type commands.
- **Databricks CLI** (command-line interface): commands you type in the terminal that act on the Databricks workspace as you.
- **Profile `course`:** the CLI's saved sign-in to the course's workspace. Each command names it with `-p course`.

**Steps:**

1. On your Workstation, open a terminal. If the Workstation has stopped after a while unused, open the Cloud Workstations page, click **Start**, wait for **Running**, then click **Launch**.
2. Copy this command into the terminal. Replace `<a question from cell 3>` with the first question that cell 3 printed, between the same quotes. Press Enter.

   Terminal:

   ```text
   databricks api post /api/2.0/vector-search/indexes/course.trainer.passages_index/query -p course --json '{"columns": ["document", "section", "text"], "query_text": "<a question from cell 3>", "num_results": 3}'
   ```

3. The terminal prints the 3 passages the search picked for that question, under `"data_array"`: each with its document, its section, its text and its score, nearest first.
4. Compare their sections with the sections that cell 3 printed under the same question. They are the same sections, in the same order.

### Afterwards, together

1. Why might the count of confident answers after the clause not reach zero, whatever you predicted?
2. The day's reading warns that the clause can overwork, on a question the system used to answer right. Why would you ask your answerable questions again after adding the clause?

The answer, after you try: [`answers/exercise-03-add-the-abstain-clause`](https://github.com/GitRollTraining/irs-bpa-to6-2026-11-02-exercises/tree/main/week-06/day-02/answers/exercise-03-add-the-abstain-clause).
