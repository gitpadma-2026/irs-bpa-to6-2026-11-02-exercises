# Exercise 1: Ask as two askers before and after the access filter, then run the access test (we do)

**Goal:** After this exercise, you can add the access filter to a search call for a given asker and show with the access test that no restricted passage comes back.

**Scenario:** Two people ask the system the same question about IRS procedure. One may read the internal procedures and one may not. You see what each one's search returns, add the filter, and prove with the access test that the second never gets a restricted passage.

**(we do):** you do for two askers what the trainer just showed for one.

**AI tool:** none. No cell asks the model. Cells 2, 4 and 5 search the index only.

**Where you work:** this notebook, `week-06/day-03/exercise-01-filter-by-access/exercise.ipynb`, in your Git folder of the course in Databricks. You type only in cell 3, the blanks for the filter's labels. Close each tip that Databricks shows. If Genie Code, the workspace's AI helper, offers a **Quick Fix** under a cell, click **Reject**: it can change what you typed.

**Done when:** the access test prints that it passed, and the check cell prints `Done:`. The access test is cell 5, and the check cell is cell 6.

**Cells:** a cell's number is the `# N.` comment on its first line, not the gray number that Databricks shows.

**Optional part:** Finished early? Cell 7 filters after the search instead, and counts how many passages are left.

**What you need to know first:**

- Each passage in the index carries an **access label** in its own column, `access_label`: `restricted` or `public`. The labels are the course's own. IRS Publication 556 is public. Two internal procedures, made up by the course, are restricted.
- The **asker** is the person a question is asked for. Each asker has a **group**. The group says which labels the asker may read.
- The **access filter** is one argument of the search call. It names the access label column and the labels that the asker's group may read. The **calling code**, the code that knows the asker, gives those labels. The question and the prompt never carry them.
- The **access test** searches as the asker who may not read the restricted passages, and fails if any restricted passage comes back.

**What you have:**

- `access.py` and `check.py`, given code beside this notebook. You do not need to read them. `access.py` holds the course's given search function, copied here with the filter argument added, the two askers and the access test.
- The trainer's shared index, `course.trainer.passages_index`, over the course's passages table, `course.procedures.passages`. It holds IRS Publication 556 and the two made-up internal procedures, each passage with its access label. You do not need your own index.
- `saved_search.json`, the course's saved search results for the given question and the access test's questions. The cells use them only when the index cannot be reached.

**Start from:** this notebook, pulled today, as the course gives it. Step 1 attaches it to compute. No earlier exercise is needed. To start again, copy cell 3 from its code block in this exercise's `README.md`.

### Before step 1. Pull today's files

Why: the course changes exercises between days, and only a pull brings in the current version.

1. In your Git folder of the course, open the branch menu. To open it, click the branch name, such as `main`, beside the folder's name.
2. Choose **Pull**.
3. Close the Pull window.
4. If this notebook was open, open it again from the folder. Then you see the version you pulled.

You should see this exercise's folder, `exercise-01-filter-by-access`, under `week-06/day-03`, and its notebook, `exercise.ipynb`, in it. If the folder has another name, your copy is out of date. Pull again. If the name is still different, ask the trainer.

### Step 1. Meet the two askers

Why: the notebook runs only on compute. The search needs the AI Search package, which the install cell adds. Cell 1 names the index you search, the given question and the two askers.

1. Attach the notebook to compute. Compute is the computers that Databricks runs a notebook on. Open the **Connect** menu at the top right, and choose the compute that the trainer names.
2. Run the install cell. It may print a note about a restart. The next cell does the restart.
3. Run the restart cell.
4. Run cell 1.

You should see the compute's name in the **Connect** menu. Under cell 1, you see `Index: course.trainer.passages_index`, the question, and two lines that start with `Asker:`. The procedures analyst, group `procedures-staff`, may read the internal procedures and the public documents. The examiner, group `examiners`, may read the public documents only.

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
# 1. The index, the question and the two askers. Change only USE_SAVED, and only as the trainer says.
INDEX = "course.trainer.passages_index"  # the trainer's shared index over the course's passages
USE_SAVED = False  # True: use the course's saved search results. See "If the index cannot be reached".

import os, sys
folder = os.getcwd()  # this notebook's folder, where access.py and check.py are
if not os.path.exists(os.path.join(folder, "access.py")):
    folder = os.path.join(folder, "..", "..", "exercise-01-filter-by-access")
sys.path.insert(0, folder)  # for the cells below
import importlib, access, check
for module in (access, check):
    importlib.reload(module)  # after a Pull, use the new files, not the copies Python kept from before

QUESTION = access.QUESTION  # the given question, asked as each asker
print("Index:", INDEX)
print("Question:", QUESTION)
for asker in access.ASKERS.values():
    print(f"Asker: {asker['name']}, group {asker['group']}, may read {asker['may_read']}")
```

### Step 2. Ask as each asker, with no filter yet

Why: with no filter, the search does not know who asks. So both askers get the same passages, a restricted one among them.

1. Run cell 2. It searches once as each asker, with no filter.

You should see the question, then a top 3 under each asker, with `Filter: none`. Each passage's line starts with its label in square brackets. Both askers have the same top 3, and one line starts with `[restricted]`: the selection review procedure. That restricted passage would reach the model for the examiner too. If the line `The course's saved search results are in use, not a new search.` is above the results and you did not change `USE_SAVED`, the AI Search package is missing: run the install cell, the restart cell and cell 1, then cell 2 again.

Notebook cell 2:

```python
# 2. Search as each asker, with no filter. You do not need to change this cell.
before = access.search_each(QUESTION, INDEX, None, use_saved=USE_SAVED)
```

### Step 3. Type each group's labels

Why: the filter's value comes from the calling code, which knows the asker's group. Cell 3 is that value: the labels each group may read. `access.py` gives them to the search in this line, which you do not change. You only need to see that your labels go in here:

```python
        arguments["filters"] = {"access_label": labels}  # the access filter: the labels of the asker's group
```

The day's reading says how a list of labels works on the course's kind of search:

> "Filter checks for an exact match. If multiple values are specified, it matches any of the values."

Use this table to choose the labels:

| Documents | Their label in `access_label` | Who may read them |
|---|---|---|
| IRS Publication 556 | `"public"` | both askers |
| The two internal procedures, made up by the course | `"restricted"` | the procedures analyst only |

Do these steps:

1. In cell 3, in place of each `None`, type the labels that the group may read, as a list.
2. Put each label in double quotes and in lower case, as the column holds it.
3. Put square brackets around the list. A list of one label looks like `["one_label"]`.
4. Put a comma between two labels. A list of two labels looks like `["one_label", "other_label"]`. The order of the labels does not matter.
5. Run cell 3.

You should see `Labels:` and your two lists. A label spelled another way, such as `"Public"`, matches no passage, because the filter checks for an exact match.

Notebook cell 3:

```python
# 3. The labels each group may read. In place of each None, type a list of labels.
LABELS = {
    "procedures-staff": None,  # the procedures analyst's group
    "examiners": None,         # the examiner's group
}
print("Labels:", LABELS)
```

<details><summary>Stuck? The two lists</summary>

```python
    "procedures-staff": ["restricted", "public"],  # the procedures analyst's group
    "examiners": ["public"],                       # the examiner's group
```

</details>

### Step 4. Ask again, with the filter

Why: now the calling code gives each group's labels to the search, so each asker's top 3 comes only from what that asker may read.

1. Before you run cell 4, predict in the class meeting's chat: will the restricted passage come back for the examiner? And for the procedures analyst?
2. Run cell 4. It searches once more as each asker, with the labels of each asker's group.

You should see `Filter:` with each group's labels. The procedures analyst's top 3 still holds the `[restricted]` passage. The examiner's top 3 holds `[public]` passages only, still three of them: in the course's run, Examination of Returns, The Examination and Introduction. If cell 4 stops with an error that says `ValueError`, its message names the group whose labels are not typed yet. Do step 3 again.

Notebook cell 4:

```python
# 4. Search as each asker again, with the labels of the asker's group as the filter. You do not need to change this cell.
after = access.search_each(QUESTION, INDEX, LABELS, use_saved=USE_SAVED)
```

### Step 5. Run the access test

Why: the filter works only for the calls that carry it. The access test searches as the examiner on three questions, using your labels from cell 3, and fails on any restricted passage.

1. Run cell 5.

You should see each of the three questions, each with how many restricted passages came back for it. Then you see `Access test passed: no restricted passage came back to the examiner on 3 questions.` If it prints `Access test failed:`, the lines under it name each restricted passage that came back. Then look at the examiner's group in cell 3. The examiner's list must hold only `"public"`. Run cells 3, 4 and 5 again.

Notebook cell 5:

```python
# 5. The access test: search as the examiner on three questions, and fail on any restricted passage. You do not need to change this cell.
test_result = access.access_test(INDEX, LABELS, use_saved=USE_SAVED)
```

### Step 6. Check

Why: cell 6 tells you whether each cell ran, whether your labels match each group, and whether the access test passed with them.

1. Run cell 6.
2. If it prints `Not yet:`, do the step that each line under it names. Then run cell 6 again.

You should see a line that starts with `Done:`. It says that the examiner's top 3 holds no restricted passage, how many the procedures analyst's top 3 still holds, and that the access test passed.

Notebook cell 6:

```python
# 6. Check. You do not need to read this code. It runs check.py, beside this notebook.
try:
    print(check.in_notebook(globals()))
except NameError as missing:  # cell 1 has not run since the notebook was opened
    print(f"Not yet: {missing.name} has no value yet. Run each cell above this one, from cell 1 down, then this one.")
```

### If the index cannot be reached

Do this if cell 2, 4 or 5 stops with a message that starts `The index course.trainer.passages_index could not be searched`, or if the trainer says so.

1. Tell the trainer.
2. In cell 1, change `USE_SAVED = False` to `USE_SAVED = True`.
3. Run cell 1.
4. Run the cell of the step you are on again: cell 2, cell 4 or cell 5.

You should see the line `The course's saved search results are in use, not a new search.` above the results. The saved results apply your labels the same way: a passage stays only when its label is exactly one of them.

### Finished early?

Optional: cell 6 does not check it.

Another way is to search with no filter, then drop the restricted passages from the top 3. The day's reading warns that this can leave fewer than 3 passages, or none.

1. In cell 7, type in place of `None` how many of the examiner's 3 passages you think will be left: 0, 1, 2 or 3. Type the number with no quotes, as `2`.
2. Run cell 7. It takes the top 3 with no filter, then keeps only the passages with the examiner's labels.

You should see how many of the 3 are left, and each passage that is left. In the course's run, 2 of 3 are left. Compare it with cell 4, where the examiner still got 3 passages.

Notebook cell 7:

```python
# 7. Optional: filter after the search instead. Cell 6 does not check it.
predict_left = None  # how many of the examiner's 3 passages will be left: 0, 1, 2 or 3

if predict_left is not None:
    left_after = access.filter_after(QUESTION, INDEX, LABELS, use_saved=USE_SAVED)
```

### Afterwards, together

1. Why is the asker's group handed to the search by the calling code, and not written in the question?
2. What would the access test catch if a later search call left the filter out?

The answer, after you try: [`answers/exercise-01-filter-by-access`](https://github.com/GitRollTraining/irs-bpa-to6-2026-11-02-exercises/tree/main/week-06/day-03/answers/exercise-01-filter-by-access).
