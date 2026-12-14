# Exercise 2: Create your own index and search it by meaning (we do)

**Goal:** After this exercise, you can build a vector index over your own passages and search it by meaning, reading the top 3 nearest first.

**Scenario:** An examiner asks in their own words, not the document's. You index your passages, so a search can find a passage by what it means.

**(we do):** you do what the trainer just showed, on your own copy.

**Where you work:** this notebook, `week-06/day-01/exercise-02-create-and-search-your-index/exercise.ipynb`, in your Git folder of the course in Databricks, and Catalog Explorer. You type in cells 1, 2, 4, 5, 6 and 7. If Databricks offers a **Quick Fix** for a cell, click **Reject**.

**Done when:** cell 8 prints `Done:` once your index is ready and questions 1 and 2 name their passages.

**Cells:** Cell numbers here are the `# N.` at the top of each cell, not the gray numbers Databricks shows.

**What you need to know first:** your schema is your own place for tables in the course catalog, `course.learner_NN`. NN is your learner number, which the trainer gives you.

**What you have:** `supply.py` and `check.py`, given code. `irs-audits-page.md`, the short document that you split. A passages table, `course.learner_NN.passages`. If you saved one in exercise 1, cell 1 uses it, and the course supplies one if you did not.

**Start from:** this notebook, pulled today, as the course gives it. To start again, copy a cell from `README.md`.

### Before step 1. Pull today's files

Why: the course changes exercises between days, and only a pull brings in the current version.

1. In your Git folder of the course, open the branch menu: click the branch name beside the folder's name.
2. Choose **Pull**.

You should see this exercise's folder, `exercise-02-create-and-search-your-index`, under `week-06/day-01`, and its notebook in it. If the folder has another name, pull again. If the name is still different, ask the trainer.

### Step 1. Connect, install, and find your passages table

Why: compute, the computers that run the cells, must be connected. Cell 2 needs the AI Search package and a passages table.

1. In the **Connect** menu at the top right, choose the compute that the trainer names.
2. Run the install cell. It may print a note about a restart. The next cell does the restart.
3. Run the restart cell.
4. In cell 1, type your schema in place of `learner_NN`, such as `learner_07`.
5. Run cell 1.

You should see your table's name and its number of rows. Then you see `The document you split: IRS audits page.` If you had no table, a first line says that the course made one.

Notebook install cell:

```python
%pip install --quiet databricks-ai-search
```

Notebook cell after it:

```python
# Restart Python after the install. You do not need to change this cell.
dbutils.library.restartPython()
```

Notebook cell 1:

```python
# 1. Your schema in the course catalog. Type yours in place of learner_NN.
schema = "learner_NN"

import os, sys
sys.path.insert(0, os.getcwd())  # finds supply.py and check.py. You do not need to change it.
assert schema.strip() and schema.strip().lower() != "learner_nn", "Type your own schema, such as learner_07, in place of learner_NN."
import importlib, supply
importlib.reload(supply)  # after a Pull, use the new file, not the copy Python kept from before

print(supply.passages_table(spark, schema.strip()))
```

### Step 2. Create your index

Why: the index keeps each passage's embedding with its other columns. The cell names no columns, so every column goes in:

> By default, all columns from the source table are synced with the index.

1. In cell 2, type your table's name, `course.learner_NN.passages`, with your number.
2. Type your index's name, `course.learner_NN.passages_index`, with your number.
3. Run cell 2.

The course chose every other setting. Each one has a comment.

You should see `Your index ... is being created`. A second run says that it is already there. That is not an error.

Notebook cell 2:

```python
# 2. The index cell. Type your two names. The course chose every other setting.
passages_table = ""  # your passages table, as cell 1 printed its name
index_name = ""      # your index: the same name, with _index at the end
assert passages_table.strip() and index_name.strip(), "Type both names between the quotes."

try:
    supply.client().create_delta_sync_index(  # make an index that follows a table
        endpoint_name=supply.SEARCH_ENDPOINT,       # the class's search service
        source_table_name=passages_table.strip(),   # your passages table
        index_name=index_name.strip(),              # your index
        pipeline_type="TRIGGERED",                  # it reads the table now, and again only when asked
        primary_key="passage_id",                   # the column that names each passage
        embedding_source_column="text",             # the column that becomes numbers
        embedding_model_endpoint_name=supply.EMBEDDING_MODEL,  # the model that makes the numbers
    )  # no list of columns: every column of the table goes into the index
    print(f"Your index {index_name.strip()} is being created from {passages_table.strip()}.")
except Exception as error:
    if "already exists" not in str(error).lower():
        raise
    print(f"Your index {index_name.strip()} is already there.")
```

### Step 3. See your index, and wait until it is ready

Why: Catalog Explorer shows your index beside your tables, with its columns.

1. Run cell 3.
2. In the left sidebar, click **Catalog**.
3. Open **course**.
4. Open your schema.
5. Open `passages_index`. On its **Overview** tab, read its columns.
6. Run cell 3 again every minute or two, until it prints `Ready: yes`.

You should see the columns `passage_id`, `document`, `section`, `text` and `access_label`. Cell 3 may print `Ready: no` for a few minutes, or `Ready: yes` at once. The word after `State:` is the workspace's own, such as `ONLINE_TRIGGERED_UPDATE` or `ONLINE_NO_PENDING_UPDATE`. Both are fine. While you wait, read steps 4 and 5.

After 10 minutes of `Ready: no`, tell the trainer. Cell 8 needs your own index. The next exercise can use the trainer's shared index, `course.trainer.passages_index`.

Notebook cell 3:

```python
# 3. Is your index ready? You do not need to change this cell.
facts = supply.index_facts(index_name.strip())
print("Ready:", "yes" if facts["ready"] else "no", "| State:", facts["state"])
```

### Step 4. Search with a question about the IRS audits page

Why: the given search function turns your question into numbers with the same model as the passages. It returns the 3 nearest passages, nearest first.

1. Read `irs-audits-page.md`.
2. In cell 4, type a question that the page answers, in your own words. Ask what happens when you agree with the audit findings. The course's table holds 106 passages of Publication 556 and only 3 of the page, so a question on another topic may find none of the page's.
3. Run cell 4.

You should see three passages, nearest first. Each shows its document, its section, the start of its text, and `Shared words:` with your question.

Notebook cell 4:

```python
# 4. Question 1: a question that the IRS audits page answers, in your own words.
question_1 = ""

top_1 = supply.search_and_show(question_1, index_name.strip())
```

### Step 5. Ask question 1 again with none of its passage's words

Why: a search by meaning can find a passage that uses other words:

> synonyms or paraphrases that consist of completely different tokens may still be mapped to vectors close to each other

1. Find the passage that answers question 1 in `irs-audits-page.md`. Read all of it.
2. In cell 5, ask question 1 again with no word of that passage.
3. Before you run the cell, type `yes` or `no` for `i_predict`. Will that passage come back in the top 3?
4. Run cell 5.

The cell compares whole words. It skips small words such as the, a, of, to, what, how, do, I and my. It counts return and returns as one word.

You should see `Shared words: none` under that passage. If it shows words, change them and run cell 5 again. Keep your first `i_predict`. After 2 tries, use the wording under **Stuck?** below.

<details><summary>Stuck? One way to say it</summary>

For "If you agree with the audit findings, you will be asked to sign the examination report": "What paperwork do I put my name on once I accept what the examiner found?"

</details>

Notebook cell 5:

```python
# 5. Question 2: question 1 again, with no word of its passage.
i_predict = ""       # before you run: yes or no. Will that passage come back in the top 3?
question_2 = ""

top_2 = supply.search_and_show(question_2, index_name.strip())
```

### Step 6. Search with a question that the page does not answer

Why: the search always returns 3 passages, even when none of them answers the question.

1. In cell 6, type a question that the IRS audits page does not answer, such as one about the deadline to file a return.
2. Run cell 6.

You should see three passages. Some may come from the course's other documents.

Notebook cell 6:

```python
# 6. Question 3: a question that the IRS audits page does not answer.
question_3 = ""

top_3 = supply.search_and_show(question_3, index_name.strip())
```

### Step 7. Name the passage that answers each question

Why: nearest is not always right. You read each passage against its question.

1. In cell 7, type the place, 1, 2 or 3, of the passage that answers each question. If none of the three answers it, type `none`.
2. Run cell 7.

Questions 1 and 2 need the place of a passage of the IRS audits page, the document you split: its line names `IRS audits page` after its place. A passage of another document may answer them too, but name the IRS audits page's. If none of its passages is in the top 3, ask in other words in cell 4 or 5. Question 3 may be `none`.

Notebook cell 7:

```python
# 7. The place of the passage that answers each question: 1, 2, 3 or none.
answered_by_1 = ""
answered_by_2 = ""
answered_by_3 = ""

print("Your places:", answered_by_1, answered_by_2, answered_by_3)
```

### Step 8. Check

Why: cell 8 reads your index and your answers.

1. Run cell 8. Each line under `Not yet:` names one thing and the step that fixes it.
2. Do that step again.
3. Run cell 8 again.

You should see a line that starts with `Done:` and names your index.

Notebook cell 8:

```python
# 8. Check. You do not need to read this code. It runs check.py, beside this notebook.
import importlib, check
importlib.reload(check)  # after a Pull, use the new file, not the copy Python kept from before

print(check.in_notebook(globals(), spark))
```

### Finished early?

Optional: cell 8 does not check it.

1. In cell 9, type a question whose nearest passage does not answer it.
2. For `why_wrong`, write why that passage is wrong.
3. Run cell 9.

Notebook cell 9:

```python
# 9. Optional: a question whose nearest passage is wrong, and why.
question_wrong = ""
why_wrong = ""

top_wrong = supply.search_and_show(question_wrong, index_name.strip())
print("Why:", why_wrong.strip() or "Write why between the quotes.")
```

### Afterwards, together

1. Why did a question find a passage that shares none of its words?
2. Why is the nearest passage not always the answer?
3. Why keep every column in your team's index?

The answer, after you try: [`answers/exercise-02-create-and-search-your-index`](https://github.com/GitRollTraining/irs-bpa-to6-2026-11-02-exercises/tree/main/week-06/day-01/answers/exercise-02-create-and-search-your-index).
