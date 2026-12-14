# Exercise 3: Run the assistant with 3 passages and with 5, keep both runs, and choose one in a sentence (we do)

**Goal:** After this exercise, you can change one setting of the assistant, keep a run before and after the change, and choose between them in a sentence that names the numbers it rests on.

**Scenario:** A colleague says the assistant would do better if it read more passages. It might, or the extra passages might crowd the answer. On Friday you make one such decision for your own assistant and defend it with two kept runs. Today you rehearse it on the course's copy.

**(we do):** you do with 3 and 5 passages what the trainer just showed with the same two runs.

**AI tool:** the course's chat model, `databricks-gpt-6-luna`. Cells 2 and 3 ask it four times each, for the questions the documents cannot answer.

**Where you work:** this notebook, `week-06/day-04/exercise-03-three-passages-or-five/exercise.ipynb`, in your Git folder of the course in Databricks. You type in cell 5. Close each tip that Databricks shows. If Genie Code, the workspace's AI helper, offers a **Quick Fix** under a cell, click **Reject**: it can change what you typed.

**Done when:** cell 6 prints `Done:` with your choice and your sentence.

**Cells:** a cell's number is the `# N.` comment on its first line, not the gray number that Databricks shows.

**Optional part:** Finished early? Cell 7 keeps a third run with the clause in your own words.

**Workstation step:** after the optional part, on your Google Workstation, worth no points. The trainer does it with you in the tutorial after the day's close.

**What you need to know first:**

- The number of passages is how many of the nearest passages the search returns and the prompt carries. The week has used 3.
- With 5, the hit rate counts a hit when the expected passage is among the top 5. More passages can find what 3 missed, and they also put more text, some of it off the point, in front of the model. So the extra passages may find more, and may make the model say "the documents do not say" less often.
- Two runs compare fairly when one setting changed and everything else stayed the same: the questions, the index, the prompt and the model.
- A choice is defended by the numbers it rests on. "With 5 passages the share that says so fell, so I kept 3", with cell 4's numbers in it, is a full answer.

**What you have:**

- `lab.py` and `check.py`, given code beside this notebook. You do not need to read them.
- `lab_questions.json`: the lab's twenty questions, as in exercise 1.
- The trainer's shared index, `course.trainer.passages_index`. You do not need your own index.
- `saved_answers.json`: the course's saved passages and answers, used only when the index or the model cannot be reached.

**Start from:** this notebook, pulled today, as the course gives it. Step 1 attaches it to compute. No earlier exercise is needed. To start again, copy cell 5 from its code block in this exercise's `README.md`.

### Before step 1. Pull today's files

Why: the course changes exercises between days, and only a pull brings in the current version.

1. In your Git folder of the course, open the branch menu. To open it, click the branch name, such as `main`, beside the folder's name.
2. Choose **Pull**.
3. Close the Pull window.
4. If this notebook was open, open it again from the folder. Then you see the version you pulled.

You should see this exercise's folder, `exercise-03-three-passages-or-five`, under `week-06/day-04`, and its notebook, `exercise.ipynb`, in it. If the folder has another name, your copy is out of date. Pull again. If the name is still different, ask the trainer.

### Step 1. Load the lab

Why: the notebook runs only on compute, and cell 1 loads the course's copy of the assistant and its twenty questions.

1. Attach the notebook to compute. Open the **Connect** menu at the top right, and choose the compute that the trainer names.
2. Run cell 1.

You should see the compute's name in the **Connect** menu, and `Questions: 20` under cell 1.

Notebook cell 1:

```python
# 1. The lab: the course's copy of the assistant and its twenty questions. Change only USE_SAVED, and only as the trainer says.
USE_SAVED = False  # True: use the course's saved passages and answers. See "If the model cannot be reached".

import os, sys
folder = os.getcwd()  # this notebook's folder, where lab.py and check.py are
if not os.path.exists(os.path.join(folder, "lab.py")):
    folder = os.path.join(folder, "..", "..", "exercise-03-three-passages-or-five")
sys.path.insert(0, folder)  # for the cells below
import importlib, lab, check
for module in (lab, check):
    importlib.reload(module)  # after a Pull, use the new files, not the copies Python kept from before

QUESTIONS = lab.questions()
print("Questions:", len(QUESTIONS))
```

### Step 2. Measure with 3 passages, and keep the run

Why: this run is the one you compare against. It is the assistant as the week built it.

1. Run cell 2. It takes about a minute.

You should see the hit rate, the share that says "the documents do not say", the misses, and `Kept as the run '3 passages'`. Your numbers can differ from the course's run and from a classmate's: the search and the model's answers vary. If you run cell 2 again, its new run replaces the one it kept before.

Notebook cell 2:

```python
# 2. The working assistant with 3 passages, measured and kept as a run. You do not need to change this cell.
THREE = lab.measure(dict(lab.WORKING, k=3), QUESTIONS, use_saved=USE_SAVED)
RUN_THREE = lab.keep_run("3 passages", THREE)
```

### Step 3. Measure with 5 passages, and keep the run

Why: one setting changes, and nothing else, so any difference in the numbers is the setting's.

1. Run cell 3.

You should see the same lines as under cell 2, with `top 5` in the hit rate's line, and `Kept as the run '5 passages'`.

Notebook cell 3:

```python
# 3. The same assistant with 5 passages, measured and kept as a run. You do not need to change this cell.
FIVE = lab.measure(dict(lab.WORKING, k=5), QUESTIONS, use_saved=USE_SAVED)
RUN_FIVE = lab.keep_run("5 passages", FIVE)
```

### Step 4. Compare the two runs

Why: the choice rests on the numbers side by side, and on the answers behind them.

1. Run cell 4. It prints the two runs from your experiment.
2. Open the experiment: in the left sidebar, click **Experiments**, then `week-06-thursday-lab`. Tick the runs `3 passages` and `5 passages`, then click **Compare**.
3. Under cells 2 and 3, read one answer to a question the documents cannot answer in each run.

You should see the two runs with their hit rates and their shares that say "the documents do not say", in cell 4 and in the experiment's compare view.

Notebook cell 4:

```python
# 4. The two runs side by side. You do not need to change this cell.
print(lab.runs_side_by_side(["3 passages", "5 passages"]))
print()
print(f"3 passages: hit rate {THREE['hit_rate']:.2f}, says so {THREE['abstain_share']:.2f}")
print(f"5 passages: hit rate {FIVE['hit_rate']:.2f}, says so {FIVE['abstain_share']:.2f}")
```

### Step 5. Choose, in one sentence

Why: on Friday a reviewer reads your choice, not your notebook. A sentence that names the numbers lets them check it.

1. In cell 5, type `3` or `5` for `CHOICE`, in place of `None`, with no quotes.
2. Type `WHY`, one sentence in quotes, that names the numbers your choice rests on. Copy each number from cell 4, with its two decimals, and name at least one number of each run.
3. Run cell 5.

You should see your choice and your sentence.

<details><summary>Stuck? One way to write it</summary>

```python
WHY = "With 5 passages the hit rate went from <cell 4's number for 3> to <its number for 5>, and the share that says so went from <...> to <...>, so I keep <3 or 5>."
```

Put cell 4's numbers in place of each `<...>`.

</details>

Notebook cell 5:

```python
# 5. Your choice, 3 or 5, and one sentence that names the numbers it rests on.
CHOICE = None
WHY = None

print("I keep:", CHOICE, "passages")
print("Because:", WHY)
```

### Step 6. Check

Why: cell 6 tells you whether both runs are kept and whether your sentence names their numbers.

1. Run cell 6.
2. If it prints `Not yet:`, do the step that each line under it names. Then run cell 6 again.

You should see a line that starts with `Done:`, with your choice and your sentence. No choice is wrong: the check reads only that each number with two decimals in your sentence is one that cell 4 printed, and that the sentence names a number of each run.

Notebook cell 6:

```python
# 6. Check. You do not need to read this code. It runs check.py, beside this notebook.
try:
    print(check.in_notebook(globals()))
except NameError as missing:  # cell 1 has not run since the notebook was opened
    print(f"Not yet: {missing.name} has no value yet. Run each cell above this one, from cell 1 down, then this one.")
```

### If the model cannot be reached

Do this if cell 2 or cell 3 stops with a message about the index or the model, or if the trainer says so.

1. Tell the trainer.
2. In cell 1, change `USE_SAVED = False` to `USE_SAVED = True`.
3. Run cell 1, then cells 2 and 3 again.

You should see the lines `The course's saved passages are in use, not a new search.` and `The course's saved answers are in use, not a new model call.` above the numbers. Cells 2 and 3 cannot keep a run then: the trainer shows theirs, and the check accepts that.

### Finished early?

Optional: cell 6 does not check it. It needs the model: the saved copy has no answers for your words.

1. In cell 7, reword the clause in `MY_CLAUSE`, keeping the words `the documents do not say`.
2. Run cell 7. It keeps a third run, `3 passages, my clause`.
3. Say whether the share that says "the documents do not say" changed.

Notebook cell 7:

```python
# 7. Optional: the clause in your own words, measured and kept as a third run. Cell 6 does not check it.
MY_CLAUSE = "If the passages do not hold the answer, say 'the documents do not say'."

mine = dict(lab.WORKING, k=3)
mine["own_instruction"] = lab.INSTRUCTION + MY_CLAUSE + "\n" + lab.DATA_RULE
MINE = lab.measure(mine, QUESTIONS)
RUN_MINE = lab.keep_run("3 passages, my clause", MINE)
```

### Workstation step (worth no points)

**What you do:** Read the two runs that cells 2 and 3 kept, from your Workstation's terminal.

**What it shows:** Your runs are kept in Databricks, not in this notebook, so the terminal reads the same numbers that cell 4 showed.

This step is worth no points, and the check cell does not read it. The trainer does it with you in the Workstation tutorial, after the day's close. The tutorial first installs the Databricks CLI on your Google Workstation and saves your sign-in as the profile `course`.

**Words in this step:**

- **Run:** one record in an MLflow experiment: the settings and the numbers they gave. Cell 2 kept the run `3 passages`, and cell 3 the run `5 passages`.
- **Experiment:** the place in Databricks that holds your runs, `/Users/<you>/week-06-thursday-lab`. `<you>` is your sign-in name.
- **Experiment id:** the number Databricks gives your experiment. The second command needs it.
- **`hit_rate`:** the hit rate, the share of questions whose expected passage is among the top passages.
- **`abstain_share`:** the share of the questions the documents cannot answer that are answered "the documents do not say".
- **Terminal:** the window on your Workstation where you type commands.
- **Databricks CLI** (command-line interface): commands you type in the terminal that act on the Databricks workspace as you.
- **Profile `course`:** the CLI's saved sign-in to the course's workspace. Each command names it with `-p course`.

**Steps:**

1. On your Workstation, open a terminal. If the Workstation has stopped after a while unused, open the Cloud Workstations page, click **Start**, wait for **Running**, then click **Launch**.
2. Copy this command into the terminal. Replace `<you>` with your sign-in name, as Databricks shows it. Press Enter.

   Terminal:

   ```text
   databricks experiments get-by-name "/Users/<you>/week-06-thursday-lab" -p course -o json
   ```

3. In what it prints, copy the number after `experiment_id`.
4. Copy this command into the terminal. Replace `<experiment_id>` with that number. Press Enter. The part after `|` prints only each run's name and numbers, one line per run, instead of every detail Databricks keeps.

   Terminal:

   ```text
   databricks experiments search-runs -p course -o json --json '{"experiment_ids": ["<experiment_id>"]}' | python3 -c 'import json,sys; [print(r["info"]["run_name"], {m["key"]: m["value"] for m in r["data"]["metrics"]}) for r in json.load(sys.stdin)]'
   ```

5. Look for the lines that start `3 passages` and `5 passages`. Their `hit_rate` and `abstain_share` are the numbers that cell 4 showed. Other lines are runs from other cells, such as `working assistant, 3 passages` from exercise 1. If cell 1's `USE_SAVED` was `True`, the runs were still kept, and they carry the course's saved numbers.

### Afterwards, together

1. What did the extra passages find, and what did they cost the answers?
2. On Friday you choose one setting for your own assistant. Which setting would you change, and what two runs would you keep?

The answer, after you try: [`answers/exercise-03-three-passages-or-five`](https://github.com/GitRollTraining/irs-bpa-to6-2026-11-02-exercises/tree/main/week-06/day-04/answers/exercise-03-three-passages-or-five).
