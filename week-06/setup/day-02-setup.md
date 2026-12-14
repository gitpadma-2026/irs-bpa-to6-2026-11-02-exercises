# Set up Tuesday in Databricks (week 6, day 2)

For the trainer. Tuesday's three exercises read two tables in `course.procedures` and search the trainer's index. Make the tables before Tuesday's class with the setup notebook `day-02-setup.ipynb` beside this file. The course wrote every question and answer for training. The passages they cite are public IRS Publication 556. No row holds taxpayer data.

| Table | Rows | Read by |
|---|---|---|
| `course.procedures.evaluation_questions` | 12: the nine of exercise 1's `evaluation_questions.json` (`question_id` 1 to 9, each with an expected passage), then the three questions of exercise 3's `saved_answers.json` (`question_id` 10 to 12, with no expected passage) | exercise 1 (the first eight with an expected passage), exercise 3 (the three without) |
| `course.procedures.saved_answers` | 7: exercise 2's `saved_answers.json` | exercise 2 |

The rows come from those JSON files at run time, through `day-02-course-data.py`. So if an exercise's file changes, run the notebook again.

## Before Tuesday

1. **Get the files.** In your Git folder of the course, pull, so that `week-06/setup` is there.
2. **Check Monday's setup.** The build job must have run once: it made the schema `course.procedures`, with USE SCHEMA and SELECT on it for `training-students` (`day-01-setup.md`). You need CREATE TABLE on `course.procedures`. The build job gives `training-instructors` and `training-admins` all privileges on it.
3. **Check the trainer's index.** If the endpoint was removed after Monday, run the build job again first (`day-01-setup.md`, step 2). In **Catalog**, `course.trainer.passages_index` should be online. Exercises 1 and 3 search it, and exercise 1 falls back to it when a learner's own index is not ready.
4. **Run the setup notebook.** Open `week-06/setup/day-02-setup.ipynb`, attach it to **Serverless**, and run cells 1 to 4. Cell 3 should print:
   - `course.procedures.evaluation_questions 12 rows, 9 with an expected passage, 3 without`
   - `Exercise 1 marks question_id [1, 2, 3, 4, 5, 6, 7, 8]`
   - `course.procedures.saved_answers 7 rows, answer_id [1, 2, 3, 4, 5, 6, 7]`
   - the schema of `saved_answers`: `expected_passage` a struct of `document` and `section`, `top3` an array of them, `cited` an array of structs of `document`, `section` and `text`
5. Wednesday's setup can run any time after this one. It adds two restricted passages to the course's table and the trainer's index, but Monday's and Tuesday's given code reads and searches only public passages, so they never reach those days.

## The columns

`evaluation_questions`: `question_id` (int), `question`, `expected_document`, `expected_section`, `expected_answer` (text; the last three empty for the three questions the documents cannot answer), and `note`.

`saved_answers`: `answer_id` and `evaluation_question_id` (int; empty for answer 3, as its JSON file holds it), `question`, `expected_passage` (struct), `expected_answer`, `top3` (array of structs), `answer`, `cited` (array of structs), and `note`.

`note` is in every row: "Made up by the course for training. The passages it names are public IRS Publication 556." The given code reads the other columns by name, so it does not see `note`.

## After class

Nothing in the exercises writes to these two tables. Each learner's marks go to their own `course.learner_NN.evaluation_marks`.

## Checked offline, and not yet checked

Checked on 2026-12-12 on a computer with no Databricks: `PYTHONUTF8=1 python week-06/setup/day-02-course-data.py` prints `OK`. It checks that exercise 1's eight questions, exercise 3's three, and exercise 2's seven answers read from the tables match each exercise's own copy, and that `marking.load` takes the table's rows as the course's answers. The setup notebook's cells ran against a stand-in for `spark`.

Not yet checked: check each at your run-through, and tell the course team what differs:

1. Cells 1 to 4 run on Serverless, and cell 3 prints each line of step 4. `spark.createDataFrame` takes the structs as the notebook gives them, as tuples in field order.
2. Exercise 1's cell 1 says it read `course.procedures.evaluation_questions`, exercise 2's cell 1 says `Read the saved answers from course.procedures.saved_answers.`, and exercise 3's cell 1 reads its three questions from the table, each as an account in `training-students` only.
