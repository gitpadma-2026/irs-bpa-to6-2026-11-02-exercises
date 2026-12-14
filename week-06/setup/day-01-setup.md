# Set up week 6 in Databricks (week 6, day 1)

For the trainer. Every exercise of week 6 searches the class's one AI Search endpoint, `course-ai-search`, and reads the course's passages. One job makes them: **TO6 week 6: build the search setup**. Monday needs nothing else, so Monday has no setup notebook. Tuesday, Wednesday and Thursday each add their own tables with a notebook in this folder.

The job's files and README are in the workspace folder `/to6-trainer/week-06`, copied from the program repository's `delivery/databricks/week-06/`. The passages are public: IRS Publication 556, split by its headings.

## Before Monday

1. **Get the files.** In your Git folder of the course, pull, so that `week-06/setup` is there.
2. **Run the build job.** In the left sidebar, click **Jobs & Pipelines**. Type `TO6 week 6` in the search box, click **TO6 week 6: build the search setup**, then click **Run now** at the top right. It takes about 20 to 25 minutes, and ends with **Succeeded**. Members of `training-instructors` may run it. From a terminal with the Databricks CLI signed in to the class workspace, the same run is:

   ```sh
   databricks jobs list --name "TO6 week 6: build the search setup"
   databricks jobs run-now <job id>
   ```

3. **Check the index.** In **Catalog**, open `course`, then `trainer`, then `passages_index`. Its status should be online, with 106 rows. `course.procedures.passages` should hold 106 rows.
4. **Check the chat model.** On the **Serving** page, open `databricks-gpt-6-luna`. `training-students` need **Can Query** on it: exercises 1 and 3 ask it.
5. **Check each learner's schema.** Exercises 1 and 2 write `passages` and `passages_index` in the learner's own schema, `course.learner_NN`, which each learner made in week 3. Tell each learner their number again.

## What learners get

| Name | What it is | Learners may |
|---|---|---|
| `course.procedures.passages` | IRS Publication 556, one row per section: 106 rows. Columns `passage_id`, `document`, `section`, `text`, `access_label` (all `public`), all text. Change data feed on. | read it (USE SCHEMA and SELECT on `course.procedures`) |
| `course-ai-search` | The class's AI Search endpoint, standard | use it: search, and make their own index on it in exercise 2 (**Can Use**) |
| `course.trainer.passages_index` | The trainer's index of `course.procedures.passages`: Delta Sync, triggered, `text` embedded with `databricks-qwen3-embedding-0-6b`, every column in it | search it (SELECT on `course.trainer`, from week 5) |

## The rest of the week

The endpoint costs about $7 a day whether anyone searches or not. The job **TO6 week 6: remove the search setup** deletes every index on it, and then the endpoint. It keeps the tables.

- **If you remove the endpoint between class days,** run the build job again on the morning of each class day, before that day's setup.
- **If you keep it all week,** run the build job once, before Monday, and the remove job after Thursday's class.

Then each day:

| Day | Before class | Its page |
|---|---|---|
| Monday | the build job | this page |
| Tuesday | the setup notebook for Tuesday's two tables | [`day-02-setup.md`](day-02-setup.md) |
| Wednesday | the setup notebook for the restricted passages, the poisoned index and the guidance record. Run it after Tuesday's class, and after each run of the build job | [`day-03-setup.md`](day-03-setup.md) |
| Thursday | the setup notebook for the lab's table and index | [`day-04-setup.md`](day-04-setup.md) |

Learners' own indexes from exercise 2 are deleted with the endpoint. A learner makes theirs again with cell 2 of that exercise. Tuesday's exercises fall back to the trainer's index.

## Checked in Databricks, and not yet checked

Checked on 2026-12-08 in the class workspace, as an administrator: the build job's setup, then Monday's three exercises to `Done:` (each answer folder's `decisions.md`, § Run in Databricks).

Not yet checked: check at your run-through, and tell the course team what differs:

1. Monday's three exercises, each from its start to `Done:`, as an account in `training-students` only: reading `course.procedures.passages`, searching `course.trainer.passages_index`, asking `databricks-gpt-6-luna`, and making `course.learner_NN.passages` and its index on `course-ai-search`.
