# Exercise 3: Check each citation against its passage, and catch the planted one (we do)

**Goal:** After this exercise, you can ask for an answer from the passages found and check each claim against the passage it cites.

**Scenario:** An examiner asks a question about IRS procedure. You give the course's chat model the top 3 passages with the instruction to answer only from them. Then you check each claim before the examiner reads it. The course also planted one answer with a citation to check.

**(we do):** you do on your own question what the trainer just showed on one claim.

**AI tool:** the course's chat model, `databricks-gpt-6-luna`, the one you asked in week 1. Cell 3 asks it once.

**Where you work:** this notebook, `week-06/day-01/exercise-03-check-each-citation/exercise.ipynb`, in your Git folder of the course in Databricks. You type in cells 2, 4 and 6. Close each tip that Databricks shows. Databricks has its own AI helper, Genie Code. If it offers a **Quick Fix** under a cell, click **Reject**. Its fix can change what you typed.

**Done when:** cell 7 prints `Done:` once every claim is marked and the planted marks and numbers are right.

**Cells:** Cell numbers here are the `# N.` at the top of each cell, not the gray numbers Databricks shows.

**Optional part:** Finished early? Cell 8 asks the model without the instruction.

**Workstation step:** after the optional part, on your Google Workstation, worth no points. The trainer does it with you in the tutorial after the day's close.

**What you need to know first:**

- A claim is one piece of information that an answer states.
- A citation is the document and section that an answer names for a claim.
- The top 3 are the three passages the search returns for a question, nearest first. The model sees only these.

**What you have:**

- `grounded.py` and `check.py`, given code beside this notebook. You do not need to read them.
- `planted.json`, the planted answer, with its question and its top 3. The course made up the planted answer. The passages are from IRS Publication 556.
- `saved_answers.json`, the course's saved top 3 and answer for the question in step 2.
- The trainer's shared index, `course.trainer.passages_index`, over the course's passages table, `course.procedures.passages`. This exercise does not need your own index from exercise 2.

**Start from:** this notebook, pulled today, as the course gives it, attached to the compute the trainer names. Compute is the computers that Databricks runs a notebook on. Choose it in the **Connect** menu at the top right. No earlier exercise is needed. To start again, copy cells 2, 4 and 6 from their code blocks in this exercise's `README.md`.

### Before step 1. Pull today's files

Why: the course changes exercises between days, and only a pull brings in the current version.

1. In your Git folder of the course, open the branch menu. To open it, click the branch name, such as `main`, beside the folder's name.
2. Choose **Pull**.
3. Close the Pull window.
4. If this notebook was open, open it again from the folder. Then you see the version you pulled.

You should see this exercise's folder, `exercise-03-check-each-citation`, under `week-06/day-01`, and its notebook, `exercise.ipynb`, in it. If the folder has another name, your copy is out of date. Pull again. If the name is still different, ask the trainer.

### Step 1. Load the given code

Why: cell 1 names the index you search and the model you ask.

1. Run cell 1.

You should see two lines: `Index: course.trainer.passages_index` and `Model: databricks-gpt-6-luna`.

Notebook cell 1:

```python
# 1. The index you search and the model you ask. You do not need to change this cell.
INDEX = "course.trainer.passages_index"  # the trainer's shared index over the course's passages
MODEL = "databricks-gpt-6-luna"          # the course's chat model, the one you asked in week 1

import os, sys
folder = os.getcwd()  # this notebook's folder; the copy in the answers folder finds the exercise's folder
if not os.path.exists(os.path.join(folder, "grounded.py")):
    folder = os.path.join(folder, "..", "..", "exercise-03-check-each-citation")
sys.path.insert(0, folder)  # for the cells below
import importlib, grounded, check
for module in (grounded, check):
    importlib.reload(module)  # after a Pull, use the new files, not the copies Python kept from before

print("Index:", INDEX)
print("Model:", MODEL)
```

### Step 2. Build the grounded prompt

Why: the model reads only what the prompt gives it. The day's reading defines the prompt that cell 2 builds:

> A grounded prompt holds the passages the search found, nearest first, with the instruction to answer only from them and to name the passage each claim comes from.

1. In cell 2, type your question between the quotes. Use this question, or one of your own about how an examination works:

```text
What should a taxpayer do if the same items were examined in one of the two previous years?
```

2. Run cell 2. With no question, it stops and asks you for one.

You should see the line `Searched course.trainer.passages_index: 3 passages, nearest first.` Then you see the prompt: the instruction, passages 1 to 3 with the document and section of each, then your question.

Notebook cell 2:

```python
# 2. Your question, and the grounded prompt that the given code builds from the top 3.
QUESTION = ""  # type your question between the quotes

top3 = grounded.search(QUESTION, INDEX)  # the top 3 passages, nearest first
prompt = grounded.grounded_prompt(QUESTION, top3)
print(f"Searched {INDEX}: {len(top3)} passages, nearest first.")
print(prompt)
```

### Step 3. Ask the model

Why: the answer can differ from run to run, so you check this run's answer.

1. Run cell 3. It sends the prompt to `databricks-gpt-6-luna` once.

You should see the answer's claims, numbered, one on each line. Each claim ends with the document and section it cites, in square brackets. A claim that cites nothing ends with `[none]`. If cell 3 stops with a message, see "If the model cannot be reached".

Notebook cell 3:

```python
# 3. Ask the model. You do not need to change this cell.
answer = grounded.ask(prompt, QUESTION, MODEL)
claims = grounded.claims(answer, top3)  # one claim per line of the answer, with the passage it cites
for number, claim in enumerate(claims, 1):
    print(number, claim["text"], "[" + claim["cites"] + "]")
```

### Step 4. Mark each claim of your answer

Why: a cited answer is not always a supported one. You check each claim in the passage it cites.

1. For each claim that cell 3 printed, find the passage it cites in the prompt under cell 2.
2. In cell 4, type one mark for each claim, in the order that cell 3 printed them. Use this table:

| Mark | When | Why |
|---|---|---|
| `found` | The cited passage says the claim. | You read the claim in the passage itself. |
| `not found` | The cited passage is in the top 3, but it does not say the claim. Or the claim ends with `[none]`. | You check what the passage says, not whether the claim is true. "So you don't fill gaps with what you know about IRS procedure. If the passage doesn't say it, the claim is not found." |
| `not returned` | The cited document and section are not in the top 3. For a claim that cites two passages, one of them is not. | The model was not shown that passage. "You catch it by looking for the cited document and section among the three passages the search returned." |

3. Type each mark between a pair of quotes, spelled as the table spells it. Capitals do not matter.
4. Put a comma between two pairs of quotes. For three claims, cell 4 holds three pairs: `["found", "found", "not found"]`.
5. Run cell 4.

You should see each claim's number, your mark and the start of the claim. If you typed too few or too many marks, cell 4 says so.

Notebook cell 4:

```python
# 4. Your marks: one for each claim that cell 3 printed, in its order: found, not found or not returned.
my_marks = ["", ""]  # one pair of quotes for each claim, with a comma between two pairs

for number, (claim, mark) in enumerate(zip(claims, my_marks), 1):
    print(number, mark or "(empty)", "|", claim["text"][:70])
if len(my_marks) != len(claims):
    print(f"Cell 3 printed {grounded.count(len(claims), 'claim')}, and cell 4 has {grounded.count(len(my_marks), 'mark')}. Add or remove a pair of quotes.")
```

### Step 5. Read the planted answer

Why: the course planted one answer with a citation to check. It is the same for every learner.

1. Run cell 5.

You should see the planted question and its top 3, nearest first, by document and section. Under them is the text of the one top 3 passage that the planted claims cite. Last come the planted answer's 3 claims, numbered.

Notebook cell 5:

```python
# 5. The planted answer, given beside its question's top 3. You do not need to change this cell.
planted = grounded.planted()
print(grounded.show_planted(planted))
```

### Step 6. Mark the planted answer

Why: a planted citation looks like a real one. Only the top 3 show which passages the model was shown. The course wrote the planted answer the way a model writes one, so read it as a model's answer.

The day's reading names five failures:

1. "The search misses the right passage."
2. "A passage lost its place in the split."
3. "An exact term is missed."
4. "The model answers beyond the passages."
5. "A citation names a passage the search never returned."

Do these steps:

1. In cell 6, type one mark for each planted claim. Type the marks as in step 4.
2. Find the planted claim that you marked `not found`. In `failure_not_found`, type the number of its failure, from the list above.
3. Find the planted claim that you marked `not returned`. In `failure_not_returned`, type the number of its failure.
4. Type each number between its quotes, as `"1"`.
5. Run cell 6.

You should see your three marks and your two numbers.

Notebook cell 6:

```python
# 6. Your marks for the planted answer's 3 claims, and the failure each wrong claim shows.
planted_marks = ["", "", ""]  # found, not found or not returned, in the order that cell 5 printed them
failure_not_found = ""     # the number, 1 to 5, of the failure of the claim you marked not found
failure_not_returned = ""  # the number, 1 to 5, of the failure of the claim you marked not returned

print(planted_marks, "| not found:", failure_not_found or "(empty)", "| not returned:", failure_not_returned or "(empty)")
```

### Step 7. Check

Why: cell 7 tells you whether each mark follows the table in step 4.

1. Run cell 7. It prints `Done:`, or `Not yet:` with the number of things left. Under `Not yet:`, each line names one thing and the step that fixes it.
2. Do that step again.
3. Run cell 7 again.

You should see a line that starts with `Done:`. Cell 7 cannot judge `found` against `not found` for your own answer. "Afterwards, together" asks about them.

Notebook cell 7:

```python
# 7. Check. You do not need to read this code. It runs check.py, beside this notebook.
print(check.in_notebook(globals()))
```

### If the model cannot be reached

Do this if cell 2 or cell 3 stops with a message about the index or the model.

1. Tell the trainer.
2. In cell 2, type the question that step 2 gives, word for word.
3. Run cell 2.
4. Run cell 3.

You should see a line that says the course's saved passages, or the course's saved answer, are in use. Then do step 4 on that answer.

### Finished early?

Optional: cell 7 does not check it.

The day's reading gives the reason for the instruction:

> Because a model given passages can still answer from memory.

1. Run cell 8. It asks the model again, with the same passages and question, and with no instruction.
2. Compare the two answers claim by claim. Find the claims that are new, and the claims that cite nothing.

You should see the second answer. If the model cannot be reached, cell 8 says so. Skip this part then.

Notebook cell 8:

```python
# 8. Optional: the same passages and question, with no instruction. You do not need to change this cell.
print(grounded.ask(grounded.loose_prompt(QUESTION, top3), QUESTION, MODEL, saved=False))
```

### Workstation step (worth no points)

**What you do:** Run this notebook's search again, from your Workstation's terminal, and compare its passages with cell 2's.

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
2. Copy this command into the terminal. Replace `<your question from cell 2>` with the question you typed in cell 2, between the same quotes. Press Enter.

   Terminal:

   ```text
   databricks api post /api/2.0/vector-search/indexes/course.trainer.passages_index/query -p course --json '{"columns": ["document", "section", "text"], "query_text": "<your question from cell 2>", "num_results": 3}'
   ```

3. The terminal prints the 3 passages the search picked for your question, under `"data_array"`: each with its document, its section, its text and its score, nearest first.
4. Compare them with the 3 passages that cell 2 printed. They are the same documents and sections, in the same order.

### Afterwards, together

1. Why did a claim you marked not found still read as true?
2. Why must you check the planted citation against the top 3, not the answer's wording?
3. Why check a claim that cites a real passage?

The answer, after you try: [`answers/exercise-03-check-each-citation`](https://github.com/GitRollTraining/irs-bpa-to6-2026-11-02-exercises/tree/main/week-06/day-01/answers/exercise-03-check-each-citation).
