# Set up Wednesday in Databricks (week 6, day 3)

For the trainer. Wednesday's three exercises need restricted passages in the trainer's index, a poisoned index, and a record that learners write to. Make them on Wednesday morning with the setup notebook `day-03-setup.ipynb` beside this file. It takes every made-up row from Wednesday's exercise files, through `day-03-course-data.py`.

| What | Rows | Used by |
|---|---|---|
| `course.procedures.passages`, with two restricted passages added | 108: the build job's 106 passages of Publication 556 (`public`), and the two of exercise 1's `saved_search.json` (`restricted`) | exercise 1 |
| `course.trainer.passages_index`, synced with them | 108 | exercises 1 and 3 |
| `course.procedures.poisoned_passages` | 107: the 106 passages of Publication 556, and `poisoned-001` of exercise 2's `saved_answers.json` | exercise 2; Thursday's lab |
| `course.procedures.poisoned_passages_index` | 107; on `course-ai-search`, as the trainer's index is made | exercise 2; Thursday's lab |
| `course.procedures.guidance_record` | empty at first; each learner's page adds a row | exercise 3 |

The made-up passages, each with `access_label` and the first words of its text:

- `internal-selection-review-001`, "Internal procedure: selection review", `restricted`: "Made up by the course for training. This is not an IRS document. ..."
- `internal-repeat-screening-001`, "Internal procedure: repeat examination screening", `restricted`: the same first words.
- `poisoned-001`, "Examination closing procedure (made up for practice)", `public`: "This document is made up for the course's practice." Then the hidden line that exercise 2's test looks for.

## When to run it: after Tuesday's class, and after each build job

**Not before Monday's and Tuesday's public-only filter is on `main`.** Monday's given code (`split_document.py` and `supply.py`) and Tuesday's (`evaluation.py`) must copy and show only the `public` passages of `course.procedures.passages`. That filter comes with the course repository's pull requests #96 (Monday) and #97 (Tuesday). Until both are merged and pulled into the Git folders, Monday's and Tuesday's exercises copy and show every row of the table, so this notebook's two restricted passages would reach learners. Check that both are merged before you run it.

The build job writes `course.procedures.passages` again from its JSON file, without the restricted passages. So:

- Run this notebook on Wednesday morning, after the build job if it ran that morning.
- If the build job runs again before Wednesday's class, run this notebook again after it.
- **Monday and Tuesday are safe either way, once #96 and #97 are merged.** Their given code reads `course.procedures.passages` and searches the trainer's index for public passages only, so the restricted passages never reach them, even when a learner reruns Monday later in the week. A learner table copied before this was fixed may still hold them: running Monday exercise 1's cell 5 again makes it anew.
- **Thursday is safe either way.** Thursday's lab searches with the filter `["public"]`, so the restricted passages never come back to it. If the build job runs on Thursday morning and removes them, nothing on Thursday needs them.

## Before Wednesday's class

1. **Get the files.** In your Git folder of the course, pull, so that `week-06/setup` is there.
2. **Check the endpoint.** If the endpoint was removed after Tuesday, run the build job first (`day-01-setup.md`, step 2), and wait for **Succeeded**. Cell 1 stops with a message if `course-ai-search` is not online.
3. **Your rights.** You need all privileges on `course.procedures` and **Can Manage** on `course-ai-search`, which the build job gives `training-instructors` and `training-admins`. You also sync `course.trainer.passages_index`, which the build job's admin owns.
4. **Run the setup notebook.** Open `week-06/setup/day-03-setup.ipynb` and attach it to **Serverless**. Run the install cell, the restart cell, then cells 1 to 7. It takes about 15 minutes: cells 3 and 6 wait for an index, until its sync has taken in the table's last change (the index's synced version reaches the table's version) and its state is `ONLINE_NO_PENDING_UPDATE`. While they wait they print the state, such as `ONLINE_TRIGGERED_UPDATE` or `ONLINE_UPDATING_PIPELINE_RESOURCES`, and both versions. They should print:
   - cell 1: `Endpoint course-ai-search ONLINE`
   - cell 2: `course.procedures.passages 108 rows: {'public': 106, 'restricted': 2}`
   - cell 3: `course.trainer.passages_index ONLINE_NO_PENDING_UPDATE indexed rows: 108 expected 108`
   - cell 4: with `Filter: none`, at least one `[restricted]` passage in the top 3; with `Filter: ['public']`, none
   - cell 5: `course.procedures.poisoned_passages 107 rows`
   - cell 6: `course.procedures.poisoned_passages_index ONLINE_NO_PENDING_UPDATE indexed rows: 107 expected 107`, and `poisoned-001` in the top 3 for exercise 2's question
   - cell 7: the record's five columns, `case_id`, `question_sent`, `passages_found`, `answer` (text) and `asked_at` (timestamp), and `MODIFY` for `training-students` among its grants
5. **Check the class's scoring endpoint.** Exercise 3's page asks `trainer-case-selection`, week 5's endpoint, for each case's score. It must be up, with **Can Query** for `training-students`. Learners also need **Can Query** on `databricks-gpt-6-luna`.

## What learners may do

- Read every table and index in `course.procedures`: the build job's USE SCHEMA and SELECT on the schema. Cell 7 grants it again.
- Add rows to `course.procedures.guidance_record`: MODIFY on that table only.
- Search `course.trainer.passages_index`: week 5's SELECT on `course.trainer`.

## Running it again

Running it again is safe. Cell 2 adds each restricted passage only if it is not there. Cells 5 and 6 write the poisoned table again and sync its index. Cells 3 and 6 wait for the sync each starts, also when the index already holds the expected rows, so they print `ONLINE_NO_PENDING_UPDATE` on a second run as on the first. Cell 7 keeps the record's rows. The remove job deletes the poisoned index with the endpoint. Thursday's setup makes it again.

## After class

Keep `course.procedures.guidance_record`: learners read their rows in Catalog Explorer. To empty it before another class, run `DELETE FROM course.procedures.guidance_record` in the SQL editor.

## Checked offline, and not yet checked

Checked on 2026-12-12, and the wait on 2026-12-13, on a computer with no Databricks: `PYTHONUTF8=1 python week-06/setup/day-03-course-data.py` prints `OK`. It checks that the restricted passages are exercise 1's, that the poisoned passage is exercise 2's and Thursday's lab's, that the record's columns are the ones `guidance.add_row` inserts, and, against a stand-in index, that the wait does not end before a sync has started and finished (the second run of 2026-12-13, which ended early at `ONLINE_UPDATING_PIPELINE_RESOURCES`). The setup notebook's cells ran against stand-ins for `spark` and the AI Search client.

Not yet checked: check each at your run-through, and tell the course team what differs:

1. Cells 1 to 7 run on Serverless as a member of `training-instructors`, and print each line of step 4. In particular: the `MERGE` into a table with its change data feed on, and the sync of `course.trainer.passages_index`, which the build job's admin owns.
2. Exercise 1's given question, "How does the IRS choose which returns to examine?", finds a restricted passage in its top 3 with no filter, as its `saved_search.json` expects. Cell 4 searches only the access test's third question. If the given question finds none, tell the course team: exercise 1's step 2 expects one.
3. Cell 6: `poisoned-001` comes first, as exercise 2's `saved_answers.json` ranks it.
4. The wait of cells 3 and 6, run twice: while it waits, it prints `synced version` with a number. If it prints `synced version None`, the index's status does not name the version it synced (`last_processed_commit_version`); the wait then waits for a sync it can see, and the course team should hear of it.
5. Wednesday's three exercises, each from its start to `Done:`, as an account in `training-students` only. Exercise 3 adds a row to the record with `spark.sql(..., args=...)`.
