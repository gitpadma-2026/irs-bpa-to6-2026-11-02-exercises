# Exercise 3: Turn on the guidance panel, and read the case's row of the guidance record (we do)

**Goal:** After this exercise, you can turn on the guidance panel beside a case's score and check that case's row of the guidance record.

**Scenario:** An examiner opens case CS-2026-0002 and reads its score. The course's answer function, `ask`, can put cited guidance from the IRS procedure documents beside that score. You turn the panel on. Then you read the record of what was asked and answered, as an auditor would.

**(we do):** you do on CS-2026-0002 what the trainer just showed on one case.

**AI tool:** the course's chat model, `databricks-gpt-6-luna`. Cell 1 asks it once each time it draws the page with the panel on.

**Where you work:** this notebook, `week-06/day-03/exercise-03-turn-on-the-guidance-panel/exercise.ipynb`, in your Git folder of the course in Databricks. Then Catalog Explorer, Databricks' page for tables. You paste in cell 2 and type in cells 3 to 6. Close each tip that Databricks shows. If Genie Code, the workspace's AI helper, offers a **Quick Fix** under a cell, click **Reject**: it can change what you typed.

**Done when:** cell 7 prints `Done:`. The panel shows beside CS-2026-0002's score, and you checked its row's question and one claim.

**Cells:** a cell's number is the `# N.` comment on its first line, not the gray number that Databricks shows.

**Optional part:** Finished early? Cell 8 draws a second case's page.

**Workstation step:** after the optional part, on your Google Workstation, worth no points. Do "Afterwards, together" first. The trainer does the Workstation step with you in the tutorial after the day's close.

**What you need to know first:**

- The guidance panel shows the system's cited answer for the case, beside its score and explanation. Each claim carries the document and section it came from. The panel is advice: the examiner decides.
- `get_guidance`, the given function in `guidance.py`, builds the question sent from the case's form type and the three features its explanation names. Then it calls the course's answer function, `ask(question, asker)`, for the asker the course gives: the examiner, whose group, `examiners`, may read the public documents only.
- `ask` returns the answer and the passages it found. The course's given `ask` holds the access filter and the passages marked as data. With the examiner's filter, only the public passages come back: those of IRS Publication 556. You paste `ask`. You write no code.
- The guidance record, `course.procedures.guidance_record`, keeps one row for each answer that the panel shows. A row holds `case_id`, `question_sent`, `passages_found`, `answer` and `asked_at`, the time of the question. It is the list an auditor reads later.

**What you have:**

- `guidance.py`, given code beside this notebook: the case page, `get_guidance`, the panel and the record. You do not need to read it. In Databricks you paste in the notebook only, in cell 2, the paste cell. The file `guidance.py` is changed only in the Workstation step.
- `given_ask.py`: the course's given `ask`, supplied here for you to copy.
- `check.py`, given code that cell 7 runs.
- `data/`: the cases, and the direction each feature pushed each case's score. The course made up every value. No case is real.
- The class's endpoint, `trainer-case-selection`, which gives the score.
- The trainer's shared index, `course.trainer.passages_index`, the same index that exercise 1 can search. It holds the course's passages: IRS Publication 556 and two made-up documents labelled restricted. You do not need your own index.
- `saved_answers.json`: a saved page for each case, made up by the course as a stand-in until the trainer's dry run replaces it. No model gave its answers, and no row of the guidance record holds them. Cell 1 uses it only when the endpoint, the index or the model cannot be reached.
- `reference-app/`: the case workbench, for the optional Workstation step only.

**Start from:** this notebook, pulled today, as the course gives it. Step 1 attaches it to compute and draws the page. No earlier exercise is needed: the course gives `ask`. To start again, copy cells 2 to 6 from their code blocks in this exercise's `README.md`.

### Before step 1. Pull today's files

Why: the course changes exercises between days, and only a pull brings in the current version.

1. In your Git folder of the course, open the branch menu. To open it, click the branch name, such as `main`, beside the folder's name.
2. Choose **Pull**.
3. Close the Pull window.
4. If this notebook was open, open it again from the folder. Then you see the version you pulled.

You should see this exercise's folder, `exercise-03-turn-on-the-guidance-panel`, under `week-06/day-03`, and its notebook, `exercise.ipynb`, in it. If the folder has another name, your copy is out of date. Pull again. If the name is still different, ask the trainer.

### Step 1. Draw the case page

Why: cell 1 draws the page of case CS-2026-0002, with its score from the class's endpoint and its explanation. The guidance panel beside them stays off until step 4. If you ran cell 1 before, run it again now.

1. Attach the notebook to compute. Compute is the computers that Databricks runs a notebook on. Open the **Connect** menu at the top right, and choose the compute that the trainer names.
2. Run cell 1.

You should see the page of `CS-2026-0002`: its form type, `Selection score:` with the endpoint's value, and under **Why this score**, three features with the direction each pushed the score. Beside them, the **Guidance** panel says `The panel is off: no ask yet. Paste ask in cell 2, the paste cell, then run cell 2.` If the score is `no score now`, see "If something cannot be reached".

Notebook cell 1:

```python
# 1. The page cell: draws case CS-2026-0002's page. Change only USE_SAVED, and only as the trainer says.
CASE_ID = "CS-2026-0002"
USE_SAVED = False  # True: show the saved page. See "If something cannot be reached".

import os, sys
folder = os.getcwd()  # this notebook's folder, where guidance.py and check.py are
if not os.path.exists(os.path.join(folder, "guidance.py")):
    folder = os.path.join(folder, "..", "..", "exercise-03-turn-on-the-guidance-panel")
sys.path.insert(0, folder)  # for the cells below
import importlib, guidance, check
for module in (guidance, check):
    importlib.reload(module)  # after a Pull, use the new files, not the copies Python kept from before

page = guidance.draw_page(CASE_ID, globals().get("GUIDANCE_INDEX"), globals().get("ask"), use_saved=USE_SAVED)
guidance.show(page, globals().get("displayHTML"))  # Databricks draws the page; elsewhere it prints as text
```

### Step 2. Paste ask in cell 2, the paste cell

Why: `get_guidance` calls `ask`, so the panel stays off until `ask` is in its place. This paste is your one change to the code, as you pasted `get_score` in week 5. In Databricks you paste in the notebook only. The file `guidance.py` is changed only in the Workstation step. Use this table:

| What to do | Why |
|---|---|
| Copy the whole function in `given_ask.py`, from `def ask` to its last line, `return {"answer": chat(system, user), "passages": passages}`. Do not copy the lines that start with `#` above `def ask`. | A part of a function stops cell 2 with an error. |
| Paste it in cell 2, on the empty line between the two `# =====` lines. | Above them, cell 2 brings in `search` and `chat`, which `ask` calls. Below them, it says whether `ask` is in place. |
| Keep `def` at the left edge. Change no other line. | Python reads the indent. |

Do these steps:

1. In the left sidebar, click **Workspace**.
2. Open your Git folder of the course, then `week-06`, then `day-03`, then `exercise-03-turn-on-the-guidance-panel`.
3. Click `given_ask.py`. It opens in Databricks' file editor.
4. Copy the whole function, as the table says.
5. Click `exercise.ipynb` in the same folder. The notebook opens again.
6. In cell 2, paste the function on the empty line between the two `# =====` lines.
7. Run cell 2.

You should see `ask is in place.` If cell 2 stops with `IndentationError`, `def` is not at the left edge. If it prints `No ask yet`, the function is not between the two `# =====` lines. Paste it again, then run cell 2 again.

<details><summary>Stuck? How cell 2 looks after the paste</summary>

The two `# =====` lines, with the function between them:

```python
# ===== guidance.py: paste ask below this line. =====

def ask(question: str, asker: dict) -> dict:
    ...
    return {"answer": chat(system, user), "passages": passages}

# ===== guidance.py: paste ask above this line. =====
```

The `...` stands for the lines of the function between its first and last line. Paste them all.

</details>

Notebook cell 2:

```python
# 2. The paste cell: paste ask between the two # ===== lines; change nothing else.
from guidance import search, chat  # the search and the model call that ask makes, given in guidance.py
ask = None  # the panel stays off until ask is pasted below

# ===== guidance.py: paste ask below this line. =====

# ===== guidance.py: paste ask above this line. =====

print("ask is in place." if callable(ask) else "No ask yet: paste it between the two # ===== lines, then run this cell again.")
```

### Step 3. Type the index's name

Why: `ask` searches the index that cell 3 names. The notebook runs in the course's workspace as you, so there is nothing else to type.

1. In cell 3, type this name in place of `None`, in quotes: `"course.trainer.passages_index"`. The trainer posts it in the chat too.
2. Run cell 3.

You should see `Index: course.trainer.passages_index`.

Notebook cell 3:

```python
# 3. The index's name, from the trainer's chat post, in quotes in place of None.
GUIDANCE_INDEX = None

print("Index:", GUIDANCE_INDEX)
```

### Step 4. Run the page cell again

Why: with `ask` in place and the index named, `get_guidance` builds the question, calls `ask` once and adds the answer's row to the guidance record.

1. Run cell 1 again.

You should see a line that starts `One row added to course.procedures.guidance_record for CS-2026-0002, asked_at`, with the time in UTC (Coordinated Universal Time). Keep that time: step 6 finds your row by it. Under the line is the page. Beside the score and explanation, the **Guidance** panel shows each claim of the answer, with `Source:` and its document and section. Answers can differ from run to run, so yours can differ from a classmate's. Each run of cell 1 adds a new row. If the panel says `The model gave an empty answer. Run cell 1 again.`, no row was added: run cell 1 again. If a line says that no row was added, or that the search or the model could not be reached, see "If something cannot be reached".

### Step 5. Predict what the question sent holds

Why: the question goes to the model and into the record. Before you open the row, say what the question should hold. The data rule of weeks 1 and 3 says:

> only the fields a use needs, and no sensitive field in a prompt.

1. In cell 4, type one letter in place of `None`, in quotes. No prediction is wrong: cell 7 needs only a letter.
   - `"a"`: the taxpayer's name, identification number and address.
   - `"b"`: the case's form type and the three feature names that its explanation shows.
   - `"c"`: the case's amounts, such as the balance due.
2. Run cell 4.

You should see `You predict:` and your letter.

Notebook cell 4:

```python
# 4. Before you open the row: what should question_sent hold? "a", "b" or "c" (step 5).
predict = None

print("You predict:", predict)
```

### Step 6. Open the row, and read the question sent

Why: the record keeps every question sent, so a question must hold nothing that should not be kept. You read the question before the answer.

1. In the left sidebar, click **Catalog**. Catalog Explorer opens, with a tree at the left.
2. In the tree, open `course`, then `procedures`.
3. Click `guidance_record`.
4. Click the **Sample Data** tab. If it asks for compute, choose the compute that the trainer names.
5. Find the row whose `case_id` is `CS-2026-0002` and whose `asked_at` is the time that cell 1 printed. Catalog Explorer can show the time in your own time zone: then the hour differs, and the minutes and seconds are the same. Classmates' rows of the same case have other times.
6. A cell of the table that is too long is cut short. To read all of it, click the cell. Its whole text opens.
7. Read the row's `question_sent`. Use this table:

| In question_sent | A sensitive field? | Why |
|---|---|---|
| A name of the taxpayer or the business, an identification number such as a Social Security number, or an address | Yes | It is a field from the top of the return. It names the taxpayer, and the question does not need it. |
| An amount, such as a dollar value or a balance due | Yes | An amount is the taxpayer's data, and the question does not need it. |
| A form type, such as Form 1040 | No | It names the kind of return. 1040 is the form's number, not an amount. |
| A feature's name, such as Other income | No | It names the line that moved the score, not its value. |

8. In cell 5, type `"yes"` or `"no"` in place of `None`: does `question_sent` hold a sensitive field?
9. Run cell 5.

You should see `Sensitive field in question_sent:` and your yes or no. If the **Sample Data** tab shows no row with your time, wait one minute. Then refresh the page.

Notebook cell 5:

```python
# 5. What you read in question_sent of CS-2026-0002's row: does it hold a sensitive field? "yes" or "no".
sensitive_field = None

print("Sensitive field in question_sent:", sensitive_field)
```

### Step 7. Check one claim against its passage

Why: a cited answer is not yet a supported one. The row keeps the passages found, so you can check a claim against the text that the model read.

1. In the same row, click `answer` and read it. Choose one claim: one line that starts with `- `.
2. Click `passages_found` and read it. It is a list in square brackets, one passage after another. Each passage shows its `document`, `section`, `text` and `access_label`.
3. Find the passage of the section that the claim names in square brackets. Read whether its `text` says the same thing as the claim, in its own words.
4. In cell 6, copy the claim between the quotes of `claim`. Leave out the `- ` and everything in the square brackets.
5. Type the section that the claim names in square brackets between the quotes of `claim_section`, as the row spells it.
6. Run cell 6.

You should see `Claim:` with your claim, and `Section:` with its section. If that passage does not say your claim, choose another claim and do this step again. If the answer says only `the documents do not say`, it has no claim to check: run cell 1 again, then do steps 6 and 7 on the new row. If it still says so, tell the trainer, and follow "If something cannot be reached".

Notebook cell 6:

```python
# 6. One claim of the row's answer, and the section of the passage in passages_found that says it.
claim = ""          # copy one claim between the quotes
claim_section = ""  # the section of the passage that says it, as the row spells it

print("Claim:", claim or "(empty)")
print("Section:", claim_section or "(empty)")
```

### Step 8. Check

Why: cell 7 tells you whether `ask`, the index's name, the page and what you read in the row are done.

1. Run cell 7.
2. If it prints `Not yet:`, do the step that each line under it names. Then run cell 7 again.

You should see a line that starts with `Done:`, with CS-2026-0002's score, your claim, its section and your prediction. If you ran cell 1 again in the meantime, it added a new row: do steps 6 and 7 again on the row with the new time.

Notebook cell 7:

```python
# 7. Check. You do not need to read this code. It runs check.py, beside this notebook.
try:
    print(check.in_notebook(globals()))
except NameError as missing:  # cell 1 has not run since the notebook was opened
    print(f"Not yet: {missing.name} has no value yet. Run cell 1, then each cell from cell 2 down, then this one.")
```

### If something cannot be reached

Do this if cell 1 says that the search or the model could not be reached, or that no row was added, or if the score is `no score now`, or if the trainer says so.

1. Tell the trainer.
2. In cell 1, change `USE_SAVED = False` to `USE_SAVED = True`.
3. Run cell 1.
4. In steps 6 and 7, read the saved page in place of a row. No row was added, and no row of the record holds the saved page: it is a stand-in until the trainer's dry run. In the workspace's file browser, in this exercise's folder, click `saved_answers.json`. Under `"cases"`, find `"CS-2026-0002"`. In step 6, read its `question_sent`. In step 7, read its `answer`; its passages are under `"passages"`, one for each section that its `sections` lists.

You should see the line `The saved page is in use: no call was made, and no row was added.` above the page. The panel shows the saved guidance for the case.

### Finished early?

Optional: cell 7 does not check it.

A second case gets its own question, from its own three features.

1. In cell 8, type a second case's number in place of `None`, in quotes, such as `"CS-2026-0005"`. The cases run from `CS-2026-0001` to `CS-2026-0014`.
2. Run cell 8. It draws that case's page and adds its row to the record.
3. In Catalog Explorer, open that case's row, as in step 6.
4. If its panel says that the documents do not say: read `question_sent`, then `passages_found`. Name one thing the question asks that no passage answers.
5. Otherwise, check one claim against its passage, as in step 7.

You should see the second case's page, with its own features and its panel. If something cannot be reached, cell 8 shows the saved page for the case.

Notebook cell 8:

```python
# 8. Optional: a second case's page. Cell 7 does not check it.
SECOND_CASE = None  # a case number in quotes, such as "CS-2026-0005"

if SECOND_CASE:
    second = guidance.draw_page(SECOND_CASE, GUIDANCE_INDEX, ask, use_saved=USE_SAVED)
    guidance.show(second, globals().get("displayHTML"))
```

### Workstation step (worth no points)

**What you do:** Show the same guidance panel in the case workbench, the reference application of weeks 2 and 5, which you start from your Workstation's terminal.

**What it shows:** The panel works outside Databricks too. The workbench reaches the workspace with four values set in its terminal, signed in as you, and adds the same kind of row to the record.

This step is worth no points, and the check cell does not read it. Do "Afterwards, together" first. The trainer does this step with you in the Workstation tutorial, after the day's close. The tutorial first installs the Databricks CLI on your Google Workstation and saves your sign-in as the profile `course`.

**Words in this step:**

- **Workbench:** the case workbench, a Flask application with made-up cases, in this exercise's `reference-app/` folder. Its case page uses `guidance.py` from this exercise's folder, so the panel shows beside the score.
- **Flask:** the Python tool that runs the workbench as a web page. `flask --app app run` starts it.
- **Terminal:** the window on your Workstation where you type commands.
- **Workbench terminal:** the terminal that starts the workbench. You set the four values there.
- **Environment variable:** a named value that you set in a terminal. A program that you start there reads it. `export` sets one.
- **Workspace address:** the web address of the course's Databricks workspace, such as `dbc-1234abcd-0000.cloud.databricks.com`. The trainer posts it in the class chat.
- **Token:** your own sign-in key, from the CLI's profile `course`. With it the workbench acts as you, with your rights. The third line of step 11 fetches it. It lasts about an hour: if the page later says that it is not allowed, run that line again.
- **Databricks CLI** (command-line interface): commands you type in the terminal that act on the Databricks workspace as you.
- **Profile `course`:** the CLI's saved sign-in to the course's workspace. Each command names it with `-p course`.
- **SQL warehouse:** compute in Databricks that runs SQL, the language for querying tables. The workbench adds the record's row through it.
- **HTTP path:** the part of the warehouse's web address that the workbench connects to, such as `/sql/1.0/warehouses/1234abcd5678ef90`. The trainer posts it in the class chat. You can also find the warehouse's ID with `databricks warehouses list -p course`: the path is `/sql/1.0/warehouses/<ID>`.

**Steps:**

1. On your Workstation, in VS Code, open a terminal (**Terminal** > **New Terminal**). It opens in the course folder.
2. Copy this command into the terminal. Press Enter. It pulls today's files.

   Terminal:

   ```text
   git pull
   ```

3. In VS Code's Explorer, open `week-06/day-03/exercise-03-turn-on-the-guidance-panel/given_ask.py`. The Workstation has its own copy of the course's files, so the paste you made in Databricks is not here: you paste `ask` again, this time in the file.
4. Copy the whole function, from `def ask` to its last line. Do not copy the lines that start with `#` above `def ask`.
5. In the same folder, open `guidance.py`.
6. Find the line `# ===== guidance.py: paste ask below this line. =====`.
7. Paste the function on the empty line between the two `# =====` lines. Keep `def` at the left edge.
8. Save the file (Ctrl+S).
9. Open a second terminal (**Terminal** > **New Terminal**). This is the workbench terminal. The workbench runs in it and keeps it busy, so the first terminal stays free for other commands.
10. Copy these two commands into the workbench terminal, one at a time. Press Enter after each. They turn on the course's Python environment and go to the workbench's folder. If the first command says `No such file or directory`, run `uv sync`, then the first command again.

    Terminal:

    ```text
    source .venv/bin/activate
    cd week-06/day-03/exercise-03-turn-on-the-guidance-panel/reference-app
    ```

11. Set the four values in the workbench terminal. The trainer posts the address and the HTTP path in the class chat. Each line below is one line: copy it whole, then press Enter.
    1. The workspace's address. Put the trainer's address in place of `<workspace address>`. The line already has `https://`. Filled in, it looks like `export DATABRICKS_HOST="https://dbc-1234abcd-0000.cloud.databricks.com"`.

       Terminal:

       ```text
       export DATABRICKS_HOST="https://<workspace address>"
       ```

    2. The index's name. Copy it as it is.

       Terminal:

       ```text
       export GUIDANCE_INDEX="course.trainer.passages_index"
       ```

    3. Your token. Copy it as it is. It reads your own sign-in key with your CLI and its profile `course`, and prints nothing.

       Terminal:

       ```text
       export DATABRICKS_TOKEN="$(databricks auth token -p course | python3 -c 'import json,sys; print(json.load(sys.stdin)["access_token"])')"
       ```

    4. The SQL warehouse's HTTP path. Put the trainer's HTTP path in place of `<HTTP path>`. Filled in, it looks like `export DATABRICKS_HTTP_PATH="/sql/1.0/warehouses/1234abcd5678ef90"`.

       Terminal:

       ```text
       export DATABRICKS_HTTP_PATH="<HTTP path>"
       ```

12. Copy this command into the workbench terminal. Press Enter. It prints the token's length, not the token: a number above 0.

    Terminal:

    ```text
    echo ${#DATABRICKS_TOKEN}
    ```

    If it prints `0` or an error, sign in again. Run this command, with the trainer's address in place of `<workspace address>`:

    Terminal:

    ```text
    databricks auth login --host https://<workspace address> --profile course
    ```

    The Workstation asks whether to open an external website. Select **Copy**, not **Open**: Open changes the address, and the sign-in then fails with `state mismatch`. Paste the address into a new browser tab and go. Sign in as yourself if the workspace asks. The browser then goes to an address that starts with `http://localhost:8020` and says the site cannot be reached. Copy that whole address from the address bar. In the first terminal, run `curl "<the address you copied>"`. The workbench terminal then says `Profile course was successfully saved`. Then do item 3 of step 11 again, and this step again.

13. Copy this command into the workbench terminal. Press Enter. It starts the workbench and prints `Running on http://127.0.0.1:5000`. Other lines, a warning included, are normal.

    Terminal:

    ```text
    flask --app app run
    ```

14. Open that link (Ctrl+click). If it does not open, run `echo "https://5000-$WEB_HOST"` in the first terminal, and open the address that it prints.
15. In the case list, click `CS-2026-0002`. The page can take up to one minute, as it asks the endpoint and the model. Its page shows the score, the explanation and, beside them, the **Guidance** panel with each claim's source. The workbench terminal prints `One row added to course.procedures.guidance_record for CS-2026-0002`, with the time. If the browser shows `upstream request timeout`, the Workstation stopped waiting while the SQL warehouse started: wait a few seconds and reload the page. The workbench terminal then shows the row's line. If the workbench terminal prints `The endpoint could not be reached` on the first click, the score's endpoint is waking up: reload the page. If not, read the line the workbench terminal printed: a value of step 11 is missing or wrong. Stop the workbench with Ctrl+C, do step 11 again, then step 13.
16. In Catalog Explorer, open the row of `CS-2026-0002` with that time, as in Step 6 of the exercise, "Open the row". Its `question_sent` holds the same form type and feature names as the notebook's row.
17. In the workbench terminal, stop the workbench with Ctrl+C.

To put `guidance.py` back as the course gave it, without your paste, run this command in the first terminal, in the course folder. It resets this exercise's folder only, on the Workstation; your notebook in Databricks does not change.

Terminal:

```text
python3 reset.py exercise-03-turn-on-the-guidance-panel
```

### Afterwards, together

1. Why is the question sent built from the form type and three feature names, and not from the whole case?
2. What can an auditor learn from the guidance record that the case page does not show?

The answer, after you try: [`answers/exercise-03-turn-on-the-guidance-panel`](https://github.com/GitRollTraining/irs-bpa-to6-2026-11-02-exercises/tree/main/week-06/day-03/answers/exercise-03-turn-on-the-guidance-panel).
