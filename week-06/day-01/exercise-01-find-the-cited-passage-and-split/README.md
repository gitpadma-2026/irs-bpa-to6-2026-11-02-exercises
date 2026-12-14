# Exercise 1: Find the passage each answer cites, then split one document yourself (we do)

**Goal:** After this exercise, you can find the passage a cited answer came from, and split a procedure document into passages that keep their document and section.

**Scenario:** An examiner working a case asks the trainer's finished system two questions about IRS procedure. Before trusting either answer, they want to read the passage it cites. Your capstone team will split its own documents, so you split one short one now.

**(we do):** you do alone what the trainer just showed. Ask in the chat when you are stuck.

**AI tool:** none that you direct. The finished system asks the course's chat model, `databricks-gpt-6-luna`.

**Where you work:** this notebook, `week-06/day-01/exercise-01-find-the-cited-passage-and-split/exercise.ipynb`, in your Git folder of the course in Databricks. You type in cells 2, 4 and 5, and write no code. If Genie Code, the workspace's assistant, shows **Accept & Run** in a cell, click **Reject**.

**Done when:** cell 6 prints `Done:` once cell 2 names each cited passage and your table is saved.

**Cells:** Cell numbers here are the `# N.` at the top of each cell, not the gray numbers Databricks shows.

**Optional part:** cell 7.

**What you need to know first:**

- A passage is a piece of a document that keeps its document and section.
- A citation is the document and section that an answer names for a claim.
- Splitting cuts a document into passages: one for each section, or one for each paragraph.

**What you have:**

- The course's passages table, `course.procedures.passages`: one row for each passage, with its `document`, `section`, `text` and `access_label`. The access label is for Wednesday.
- `irs-audits-page.md`: three sections of the IRS page "IRS audits", copied word for word. It is not in the course's table.
- Given code beside this notebook, which you need not read.

**Start from:** this notebook, pulled today, as the course gives it, connected to compute. No other exercise is needed. To start again, copy cells 2, 4 and 5 from the exercise's `README.md`, beside the notebook.

### Before step 1. Pull today's files

Why: the course changes exercises between days, and only a pull brings in the current version.

1. In your Git folder of the course, click the branch name beside the folder's name. This opens the branch menu.
2. Choose **Pull**.
3. Close the dialog.
4. If this notebook was open, close it and open it again from the folder.

You should see this exercise's folder, `exercise-01-find-the-cited-passage-and-split`, under `week-06/day-01`, with its notebook, `exercise.ipynb`. Another name means an old copy: ask the trainer.

### Step 1. Ask the trainer's finished system two questions

Why: each answer names a document and a section for each claim.

1. At the top right, open the **Connect** menu.
2. Select the compute that the trainer names. Compute is the computers that run your notebook.
3. Run cell 1, the cell that starts with `# 1.`. It can take a minute. Databricks may draw a red underline under `import finished_system`. That is normal: the cell runs.

You should see two answers in this form:

```text
Question 1: A taxpayer's return was examined for the same items two years ago, ...
Answer 1 (from databricks-gpt-6-luna): The IRS tries to avoid repeat examinations ... [Publication 556, Repeat examinations].
Answer 1 cites: document Publication 556, section Repeat examinations
```

A live answer's words can differ. An answer marked `(the trainer's saved answer)` replaces a model answer that was not usable. A line under it says why: tell the trainer.

Notebook cell 1:

```python
# 1. Ask the trainer's finished system two questions. You do not need to change or read this cell.
import os, sys
here = "check.py" if os.path.exists("check.py") else "../../exercise-01-find-the-cited-passage-and-split/check.py"
folder = os.path.dirname(os.path.abspath(here))  # the exercise's folder, with the given code
sys.path.insert(0, folder)
import importlib, finished_system
importlib.reload(finished_system)  # after a Pull, use the new file, not the copy Python kept from before

answers = finished_system.ask_both()  # the two questions are in saved_answers.json
```

### Step 2. Find each cited passage

Why: the examiner reads the passage before trusting the answer. You find it by its document and section, not by the answer's words.

1. In cell 2, between the quotes of `document_1`, type the words between `document` and the comma in the line `Answer 1 cites`.
2. Between the quotes of `section_1`, type the words after `section` in that line.
3. Do the same for answer 2.
4. Run cell 2.

For an answer that cites two sections, use the first.

You should see each passage's document, section and access label, then the start of its text. It holds the answer's facts, often in other words. If cell 2 prints `no row`, compare your capitals with cell 1. If they match, tell the trainer.

Notebook cell 2:

```python
# 2. Find each cited passage. Type each document and section between the quotes.
document_1 = ""  # step 2: the document that answer 1 cites
section_1 = ""   # step 2: the section that answer 1 cites
document_2 = ""  # step 2: the document that answer 2 cites
section_2 = ""   # step 2: the section that answer 2 cites

# You do not need to read the code below. It shows the rows with that document and that section.
print(finished_system.show_passages([(document_1, section_1), (document_2, section_2)]))
```

### Step 3. Choose your rule and split the document

Why: a citation can name a section only if the passage keeps its section.

1. Run cell 3. It shows each piece of `irs-audits-page.md` (text between blank lines) and its kind.
2. Choose your rule: `sections` or `paragraphs`.
3. In cell 4, type your rule between the quotes of `rule`.
4. Predict: how many passages will your rule make from this document? Count cell 3's lines that start with `Section heading`, or with `Paragraph`.
5. In cell 4, type your number in place of `None` (no value yet), with no quotes.
6. Run cell 4.

You should see the number of passages your rule made beside your prediction, then each passage's section and length. A wrong prediction does not stop `Done:`. A prediction in quotes, or still `None`, stops cell 4: it asks for a number.

Notebook cell 3:

```python
# 3. Show the first words of each piece of the IRS audits page, with its kind. You do not need to change this cell.
import importlib, split_document
importlib.reload(split_document)  # after a Pull, use the new file, not the copy Python kept from before

document = open(os.path.join(folder, "irs-audits-page.md"), encoding="utf-8").read()
split_document.show_blocks(document)  # you do not need to read it
```

Notebook cell 4:

```python
# 4. Split the page by your rule. Type your rule and your prediction.
rule = ""         # step 3: "sections" or "paragraphs"
predicted = None  # step 3: your number in place of None

my_passages = split_document.split_and_show(document, rule, predicted)  # you do not need to read it
```

### Step 4. Save your passages table

Why: your own index is built from this table. Cell 5 keeps the course's passages and adds yours.

1. Ask the trainer for your learner number.
2. In cell 5, type your number in place of `NN`, with two digits, such as `course.learner_07`. This is your schema, your own place for tables. It must be your own `learner_NN`.
3. Run cell 5.

You should see your table's name, such as `course.learner_07.passages`, its number of rows, and how many are yours.

Notebook cell 5:

```python
# 5. Save your passages and the course's passages as your own table. Type your number in place of NN.
schema = "course.learner_NN"  # step 4: your schema. Your passages table goes in it.

if schema.strip().endswith("_NN"):
    print("Type your number in place of NN, then run this cell again.")
else:
    print(split_document.save(schema.strip(), my_passages))  # you do not need to read save()
```

### Step 5. Check

Why: cell 6 reads what you typed and the table you saved.

1. Run cell 6. It prints `Done:`, or `Not yet:` with one line for each thing left.
2. Under `Not yet:`, do the step that each line names.
3. Run cell 6 again.

You should see a line that starts with `Done:`. It names the two cited passages, your table and your rule.

Notebook cell 6:

```python
# 6. Check. You do not need to read this cell. It runs check.py, beside this notebook.
import importlib, check
importlib.reload(check)  # after a Pull, use the new file, not the copy Python kept from before

print(check.in_notebook(globals()))
```

### If the model gives no answer

Cell 1 shows the trainer's saved answer in its place, with a line that says why. Use it in step 2, and tell the trainer. If cell 1 prints `(no answer)`, tell the trainer.

### Finished early?

Optional: cell 6 does not check it.

1. In cell 7, type a question that the documents do not answer, such as a question about a state tax.
2. Run cell 7.
3. Read what came back, and what it cites.

Notebook cell 7:

```python
# 7. Optional: ask a question that the documents do not answer.
my_question = ""

if my_question.strip():
    print(finished_system.show(3, finished_system.ask(my_question)))
```

### Afterwards, together

1. Why did you choose sections, or paragraphs?
2. Why might an answer's wording differ from its passage?
3. Which of your team's documents needs the other rule, and why?

The answer, after you try: [`answers/exercise-01-find-the-cited-passage-and-split`](https://github.com/GitRollTraining/irs-bpa-to6-2026-11-02-exercises/tree/main/week-06/day-01/answers/exercise-01-find-the-cited-passage-and-split).
