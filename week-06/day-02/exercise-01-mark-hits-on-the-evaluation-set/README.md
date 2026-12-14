# Exercise 1: Mark eight questions a hit or a miss, read the hit rate, and add two questions of your own (we do)

**Goal:** After this exercise, you can mark each question of the evaluation set a hit or a miss and read the hit rate of your search.

**Scenario:** Before anyone reads an answer, you check whether your search finds the passage that holds it. The course gives eight procedure questions, each with its expected passage. You add two of your own, as an examiner would ask them. The trainer marked three rows; you mark ten.

**AI tool:** none. The search calls the index only.

**Where you work:** this notebook, `week-06/day-02/exercise-01-mark-hits-on-the-evaluation-set/exercise.ipynb`, in your Git folder of the course in Databricks. You type in cells 1, 3, 6 and 7. If Databricks offers a **Quick Fix**, a change to a cell's code, click **Reject**.

**Done when:** cell 9 prints `Done:`: ten rows marked hit or miss, and the hit rate over ten.

**Optional part:** Finished early? In cell 10, ask one row's question again in other words, and see whether its expected passage stays in the top 3. Cell 9 does not check it.

**Cells:** Cell numbers here are the `# N.` at the top of each cell, not the gray numbers Databricks shows.

**What you need to know first:**

- A row of the evaluation set holds a question and its expected passage: the one passage that holds the answer, named by its document and section.
- "**A hit** is a question whose expected passage is among the top 3 passages the search returns." A miss is a question whose expected passage is not in the top 3.
- "**The hit rate** is the share of questions that are hits." 6 hits of 8 questions is 75%.
- Your schema is your own place for tables in the course catalog, `course.learner_NN`. NN is your learner number, which the trainer gives you.

**What you have:** `evaluation.py` and `check.py`, given code. The course's eight questions, and its passages table: IRS Publication 556, one passage for each section. Your own index, or the trainer's shared index if yours is not ready. The marking cell saves your marks in a table it makes in your schema, `course.learner_NN.evaluation_marks`.

**Start from:** `exercise.ipynb`, this notebook, pulled today, as the course gives it. To start a cell again, copy it from `README.md`, beside the notebook.

### Before step 1. Pull today's files

Why: the course changes exercises between days, and only a pull brings in the current version.

1. In your Git folder of the course, open the branch menu: click the branch name beside the folder's name.
2. Choose **Pull**.

You should see this exercise's folder, `exercise-01-mark-hits-on-the-evaluation-set`, under `week-06/day-02`, and its notebook in it. If the folder has another name, pull again. If the name is still different, ask the trainer.

### Step 1. Connect, install, and choose the index

Why: the cells need compute and the AI Search package. Cell 1 chooses the index that every search in this notebook uses.

1. In the **Connect** menu at the top right, choose the compute that the trainer names.
2. Run the install cell, the cell whose only line starts with `%pip`. Its red note about a restart is normal.
3. Run the restart cell. It restarts Python, the language of the cells, so they can use the new package.
4. In cell 1, type your schema in place of `learner_NN`, such as `learner_07`.
5. Run cell 1.

You should see `You search:` and the index's name, and `The evaluation set: 8 questions with an expected passage`. If your own index is not ready, a line says so first. Then you search the trainer's shared index. Tell the group in Afterwards, together. A `not found` can mean a wrong learner number.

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
sys.path.insert(0, os.getcwd())  # finds evaluation.py and check.py beside this notebook. You do not need to change it.
assert schema.strip() and schema.strip().lower() != "learner_nn", "Type your own schema, such as learner_07, in place of learner_NN."
import importlib, evaluation
importlib.reload(evaluation)  # after a Pull, use the new file, not the copy Python kept from before

index_name, questions = evaluation.start(spark, schema)
```

### Step 2. Search the eight questions

Why: you mark the search before you read any answer. If the expected passage is not in the top 3, the model never reads it.

1. Run cell 2.

You should see a table of eight rows. Each row shows its question, its expected passage, and the three passages the search returned, nearest first, in the columns `1st`, `2nd` and `3rd`. Each passage is named by its document and section, such as `Publication 556: Recordings`.

Notebook cell 2:

```python
# 2. Search the eight questions. You do not need to change this cell.
results = evaluation.search_rows(questions, index_name)
display(evaluation.search_table(questions, results))
```

### Step 3. Mark rows 1 to 8

Why: you decide each mark by reading the row.

1. In cell 2's table, compare each row's expected passage with its `1st`, `2nd` and `3rd` passages, by document and section. The table is wider than the screen: scroll it right to see the `2nd` and `3rd` columns.
2. In cell 3, type `"hit"` or `"miss"` for each row, in place of `None`.
3. Run cell 3.

| The row | Type | Why |
|---|---|---|
| The expected passage is `1st`, `2nd` or `3rd` | `"hit"` | The place does not matter: 1st and 3rd count the same. |
| The expected passage is in none of the three columns | `"miss"` | The grounded prompt carries the top 3 passages, so a passage in 4th place never reaches the model. |

On the course's index, all eight rows can be hits. That is a real result: mark what your table shows. The optional cell 10 shows how a question in other words can become a miss.

You should see nothing printed. Cell 3 only keeps your marks.

Notebook cell 3:

```python
# 3. The marking table, rows 1 to 8. Type "hit" or "miss" in place of each None.
marks = {
    1: None,
    2: None,
    3: None,
    4: None,
    5: None,
    6: None,
    7: None,
    8: None,
}
```

### Step 4. Read the hit rate over eight

Why: one number for the whole set.

1. Run cell 4, the marking cell.

You should see one line for each row with its mark, then a line such as `Hit rate: 8 of 8, which is 100%.`, then `Saved: 8 rows in course.learner_NN.evaluation_marks.` with your number. If a row has no mark, cell 4 names it and saves nothing.

Notebook cell 4:

```python
# 4. The marking cell. You do not need to change this cell.
marked_eight = evaluation.mark_eight(spark, globals())  # reads cells 1 to 3
```

### Step 5. Write your two questions, rows 9 and 10

Why: you find the passage first, then write the question it answers. A question in your own words tests the search more than one that copies the passage's words. You predict first, so that you can compare your guess with the result in Afterwards, together. Cell 9 checks only that you typed 0, 1 or 2.

1. Run cell 5. It shows each passage's document, section and text.
2. Choose two different passages of `Publication 556`. Neither may be the expected passage of a row of the eight. You may use the hint's section, but write your own question.
3. In cell 6, for `row_9` and `row_10`, type the section of each passage exactly as cell 5 shows it. Then type a question that the passage answers, in your own words.
4. Before you run cell 6, type `0`, `1` or `2` for `i_predict`: how many of your two questions will be hits?
5. Run cell 6.

You should see rows 9 and 10, each with your question, its expected passage and its top 3. If a row is missing, cell 6 prints why.

Notebook cell 5:

```python
# 5. The course's passages table. You do not need to change this cell.
display(evaluation.passages(spark))
```

Notebook cell 6:

```python
# 6. Rows 9 and 10 of the marking table: your two questions, each with its expected passage.
i_predict = None  # before you run this cell: how many of your two will be hits? 0, 1 or 2

row_9 = {"question": None, "document": "Publication 556", "section": None}
row_10 = {"question": None, "document": "Publication 556", "section": None}

own = evaluation.own_rows(spark, row_9, row_10)
own_results = evaluation.search_rows(own, index_name)
display(evaluation.search_table(own, own_results))
```

<details><summary>Stuck? One way to write one</summary>

For the section `Repeat examinations`: "The same deductions were checked last year with no change. Can the taxpayer ask to stop this new audit?"

</details>

### Step 6. Mark rows 9 and 10

Why: the same rule marks your two rows.

1. In cell 6's table, compare each row's expected passage with its three passages, by document and section. Scroll the table right to see the `2nd` and `3rd` columns.
2. In cell 7, type `"hit"` or `"miss"` for rows 9 and 10.
3. Run cell 7.

You should see nothing printed. Cell 7 only keeps your marks.

Notebook cell 7:

```python
# 7. The marking table, rows 9 and 10. Type "hit" or "miss" in place of each None.
marks_own = {
    9: None,
    10: None,
}
```

### Step 7. Read the hit rate over ten

Why: with your two rows, the hit rate counts ten questions.

1. Run cell 8, the marking cell for all ten rows.

You should see rows 1 to 10, each with its mark, then a line such as `Hit rate: 7 of 10, which is 70%.`, then `Saved: 10 rows in` and your table's name.

Notebook cell 8:

```python
# 8. The marking cell, over all ten rows. You do not need to change this cell.
marked_ten = evaluation.mark_ten(spark, globals())  # reads cells 1 to 3, 6 and 7
```

### Step 8. Check

Why: cell 9 compares each of your ten marks with the three passages that its search returned.

1. Run cell 9. Each line under `Not yet:` names one thing and the step that fixes it.
2. Do that step again.
3. Run each cell after it again, down to cell 9.

You should see a line that starts with `Done:` and names the index and your hit rate over ten.

Notebook cell 9:

```python
# 9. Check. You do not need to read this code. It runs check.py, beside this notebook.
import os, sys
sys.path.insert(0, os.getcwd())
import importlib, check
importlib.reload(check)  # after a Pull, use the new file, not the copy Python kept from before

print(check.in_notebook(globals(), spark))
```

### Finished early?

Optional: cell 9 does not check it.

1. In cell 10, type the number of a row you marked a miss. If no row was a miss, type `4`.
2. Type that row's question again in other words, as an examiner would say it. For a miss, try plainer words. For a hit, try words that share less with its passage, such as row 4 as "I said yes to the audit changes. How many days do I have to pay the bill?"
3. Run cell 10. Is the expected passage among the three now? A hit can become a miss.

Notebook cell 10:

```python
# 10. Optional: a row's question, asked again in other words.
missed_row = None
new_question = None

evaluation.rewrite(questions + own, missed_row, new_question, index_name)
```

### Afterwards, together

1. Why might your two questions be hits more often, or less often, than the course's eight?
2. Why would a hit rate of 8 of 8 on questions that copy their passage's words not convince an examiner?

The answer, after you try: [`answers/exercise-01-mark-hits-on-the-evaluation-set`](https://github.com/GitRollTraining/irs-bpa-to6-2026-11-02-exercises/tree/main/week-06/day-02/answers/exercise-01-mark-hits-on-the-evaluation-set).

The course made up the questions and expected answers of the evaluation set; the passages are from IRS Publication 556.
