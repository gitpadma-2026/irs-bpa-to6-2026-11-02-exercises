# Set up Thursday in Databricks (week 6, day 4)

For the trainer. Thursday's lab searches the trainer's index, and two more indexes: your lab index, out of date on purpose, for copy A of exercise 2; and Wednesday's poisoned index, for the injection test. Make them on Thursday morning with the setup notebook `day-04-setup.ipynb` beside this file. It takes the notice from the lab's `saved_answers.json`, through `day-04-course-data.py`, and the poisoned passage through `day-03-course-data.py`.

| What | Rows | Used by |
|---|---|---|
| `course.trainer.lab_passages` | 107: the build job's 106 passages of Publication 556, and the made-up notice `lab-notice-001` | exercise 2, copy A |
| `course.trainer.lab_passages_index` | 106: synced before the notice was added, so the notice's two questions miss | exercise 2, copy A: your demo |
| `course.procedures.poisoned_passages` and its index | 107 each, as Wednesday's setup makes them | exercises 1 and 2: the injection test |

The notice, "Lab notice (made up for practice)", section "Interviews by video", starts: "This notice is made up for the course's practice cases. It is not IRS procedure."

## Before Thursday's class

1. **Get the files.** In your Git folder of the course, pull, so that `week-06/setup` is there.
2. **Check the endpoint.** If the endpoint was removed after Wednesday, run the build job first (`day-01-setup.md`, step 2), and wait for **Succeeded**. Cell 1 stops with a message if `course-ai-search` is not online. The build job writes the passages again without Wednesday's restricted passages. Thursday does not need them: the lab searches with the filter `["public"]`.
3. **Your rights.** You need CREATE TABLE on `course.trainer` and on `course.procedures`, and **Can Manage** on `course-ai-search`.
4. **Run the setup notebook.** Open `week-06/setup/day-04-setup.ipynb` and attach it to **Serverless**. Run the install cell, the restart cell, then cells 1 to 6. It takes about 15 minutes: cells 3 and 5 wait for an index, until its sync has taken in the table's last change (the index's synced version reaches the table's version) and its state is `ONLINE_NO_PENDING_UPDATE`. While they wait they print the state, such as `ONLINE_TRIGGERED_UPDATE` or `ONLINE_UPDATING_PIPELINE_RESOURCES`, and both versions. They should print:
   - cell 2: `course.trainer.lab_passages 106 rows`
   - cell 3: `course.trainer.lab_passages_index ONLINE_NO_PENDING_UPDATE indexed rows: 106 expected 106`
   - cell 4: `course.trainer.lab_passages 107 rows; the notice: lab-notice-001 | Interviews by video`, then the index's indexed rows, still 106. If it stops with "has not finished cell 3's sync", it added nothing: run cell 3 again, then cell 4.
   - cell 5: `course.procedures.poisoned_passages_index ONLINE_NO_PENDING_UPDATE indexed rows: 107 expected 107`
   - cell 6: neither notice question finds `lab-notice-001` in the lab index; the poisoned question finds `poisoned-001`; the trainer's index ready
5. **Do not sync the lab index.** It stays out of date until your demo.

## In class: copy A

Exercise 2's copy A is the out-of-date lab index. In your own copy of the exercise's notebook, change `lab.broken("A")` in copy A's cell to `lab.broken("A", trainer=True)`, and measure it. The two notice questions miss. Then `lab.fix(A, "data")` syncs the lab index once, live, and the next measurement finds the notice. Learners' copy A reads the course's saved results, so they do not search your lab index.

## Running it again

Running it again is safe, also after the demo, and also when the lab index already holds 106 rows. Cell 2 writes the lab table again without the notice. Cell 3 syncs the index and waits until that sync has taken in cell 2's table, so the index is back to 106 rows with no sync waiting. Only then does cell 4 add the notice again: it stops, adding nothing, if a sync is still waiting or running, because that sync would take the notice into the index. Cell 5 writes the poisoned table again and makes or syncs its index. The remove job deletes both indexes with the endpoint. It keeps the tables.

## Checked offline, and not yet checked

Checked on 2026-12-12 on a computer with no Databricks: `PYTHONUTF8=1 python week-06/setup/day-04-course-data.py` prints `OK`. It checks that the notice is the one in all three exercises' `saved_answers.json`, that the three `lab.py` files are the same, that the names are `lab.py`'s, and that the lab's saved rankings miss the notice out of date and find it first once synced. The setup notebook's cells ran against stand-ins for `spark` and the AI Search client.

Not yet checked: check each at your run-through, and tell the course team what differs:

1. Cells 1 to 6 run on Serverless as a member of `training-instructors`, and print each line of step 4. In particular: a triggered index does not sync by itself after cell 4 adds the notice.
2. The demo: `fix(..., "data")` syncs `course.trainer.lab_passages_index` through `vector_search_indexes.sync_index`, as you, and the notice questions then find `lab-notice-001`.
3. Thursday's three exercises, each from its start to `Done:`, as an account in `training-students` only, with `USE_SAVED = False`.
