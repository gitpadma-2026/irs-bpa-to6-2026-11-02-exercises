# Exercise 1: decisions

For the trainer. Exercise 1, "Mark eight questions a hit or a miss, read the hit rate, and add two questions of your own (we do)", follows the worked example in which the trainer marks rows 1 to 3 by hand, the third a miss (the day's deck: slide 19, the steps; slide 20, the worked example; slide 21, the exercise slide; slide 22, its debrief). Modelled on the AI Evals course's Recipe Bot homework 4 (https://github.com/ai-evals-course/recipe-chatbot, `homeworks/hw4/`): each query has its one source recipe, and the learner reports whether it is in the top 1, 3 or 5 (Recall@k) and the MRR; 338 stars, 308 forks; GPL-3.0 (cite only). Shape: Follow and confirm, with each mark the learner's own and one prediction. The page behind the measure is Pinecone, "Evaluation measures in information retrieval" (https://www.pinecone.io/learn/offline-evaluation/), Recall@K: a lesson with no task, so not a proven exercise. The check is `check.py` in the exercise folder; cell 9 runs it. `evaluation.py` holds the course's names, the given search function, the tables the cells show and the marking cell's work.

## Self-contained start

The exercise needs nothing from an earlier exercise or day. Cell 1 makes the learner's schema (`CREATE SCHEMA IF NOT EXISTS`), then searches the learner's own index, `course.learner_NN.passages_index`, only when it is ready; otherwise the trainer's shared index, `course.trainer.passages_index`, and it says so. The eight questions come from `course.procedures.evaluation_questions` (its rows with an expected passage, first eight by `question_id`), or, when that table is not there yet, from `evaluation_questions.json` beside the notebook, the same rows. Every expected passage is a Publication 556 section, which both indexes hold, never the IRS audits page a learner split. The marking cells write only `course.learner_NN.evaluation_marks`, rows whose `exercise` is `exercise-01`, replacing this exercise's earlier rows and keeping the other exercises' (columns: `exercise`, `row`, `question`, `expected_document`, `expected_section`, `passage_1` to `passage_3`, `mark`, `marked_at`).

## The evaluation set

Nine rows with an expected passage, made up by the course, each expected passage a section of Publication 556 in `course.procedures.passages`; exercise 1 marks `question_id` 1 to 8. Row 9, "Where can an examination of a return take place?" (`If Your Return Is Examined`, `publication-556-013`), was added for exercise 2's saved answers; exercise 1 does not show or mark it. Exercise 2's questions 1, 2, 4 to 7 are rows 1, 3, 5, 2, 8 and 4. The questions are in an examiner's words, not the passage's ("tape the audit interview" for "audio recording"; "formally says more tax is owed" for "notice of deficiency").

| question_id | Expected passage (Publication 556) | passage_id |
|---|---|---|
| 1 | Recordings | publication-556-016 |
| 2 | Transfers to another area | publication-556-017 |
| 3 | Requesting a copy of your tax return | publication-556-074 |
| 4 | If You Agree | publication-556-020 |
| 5 | Small case request | publication-556-046 |
| 6 | 90-day letter | publication-556-024 |
| 7 | Notice of IRS contact of third parties | publication-556-010 |
| 8 | Installment Agreement Request | publication-556-033 |
| 9 (not marked here) | If Your Return Is Examined | publication-556-013 |

## 1. Cell 1: the schema, and the index

- **The answer.** `schema = "learner_07"`, with the learner's number. Cell 1 prints `You search:` and the index, and `The evaluation set: 8 questions with an expected passage`.
- **What else the check accepts.** `course.learner_07` (`evaluation.schema_name` drops the catalog). `learner_NN` gets the line to type one's own.

## 2. Cell 2 and cell 3: rows 1 to 8, each a hit or a miss

- **The answer.** Each mark follows the row's own top 3 in cell 2's table: `"hit"` when the expected passage is `1st`, `2nd` or `3rd` by document and section, `"miss"` otherwise. The kept marks in `values.json` are all hits, 8 of 8, 100%: in the live run of 2026-12-12 each expected passage came 1st, except rows 4 (If You Agree) and 6 (90-day letter), which came 2nd (Where it ran). In class each learner's marks follow their own search.
- **All eight can be hits.** On the course's index all eight may be hits, and that is a right result; the README says so in step 3 and asks no learner for a miss. The miss is met in the optional cell 10 (6 below). The check accepts 8 of 8.
- **Reason.** "**A hit** is a question whose expected passage is among the top 3 passages the search returns." and "the hit is counted at the depth the prompt uses" (the day's curated file, line 49, § Count a hit when the expected passage is in the top 3; deck slide 11). 1st and 3rd count the same: "It doesn't care whether the expected passage came 1st or 3rd." (same section; deck slide 15)
- **What the check accepts.** `hit` or `miss` in any case, with quotes or spaces. A blank gets "type hit or miss"; another word gets "'x' is not hit or miss"; a wrong mark gets "Row N: look again", without the answer.

## 3. Cell 4: the hit rate over eight

- **The answer.** The rows and `Hit rate: 8 of 8, which is 100%.` for the kept marks. The marking cell counts the learner's own marks; it does not judge them (cell 9 does).
- **Reason.** "**The hit rate** is the share of questions that are hits. Say 6 of the course's 8 questions are hits: the hit rate is 6 out of 8, which is 75%." (curated line 51; deck slide 12)

## 4. Cells 5 and 6: two questions of the learner's own, rows 9 and 10

- **The answer (kept).** Row 9: "The same deductions were checked last year with no change. Can the taxpayer ask to stop this new audit?", `Repeat examinations` (step 5's hint). Row 10: "How much can be in dispute for the Tax Court's simpler route, where the decision is final?", `Small tax case procedure`. `i_predict = 2`.
- **Reason.** "Find the passage first, in the passages table, by its document and section, then write a question that passage answers." and "a question that copies the passage's words tests the search less, because matching copied words is easy." (curated line 39, § Pair each question with the passage that holds its answer; deck slides 10 and 16)
- **What the check accepts.** Any question not already in the table (compared in lower case, without its end mark), with a section of Publication 556 that is in `course.procedures.passages` and not an expected passage of rows 1 to 8 or of the other row; the section in any case and spacing. The search must be of the question as it is now: a question changed after cell 6 ran gets "Run cell 6 again". `i_predict` must be 0, 1 or 2 (a number or in quotes), not judged: the debrief's first question asks about it. A section of the IRS audits page is refused: it is in no learner's index when they search the trainer's, and the set must work on any index and on Friday.

## 5. Cell 7 and cell 8: rows 9 and 10, then the hit rate over ten

- **The answer.** Row 9 `"hit"` (Repeat examinations 1st), row 10 `"hit"` (Small tax case procedure 1st), in the live run of 2026-12-12; cell 8 prints ten rows and `Hit rate: 10 of 10, which is 100%.`
- **What the check accepts.** As for rows 1 to 8. Cell 8 must have run with the marks as they are now: a mark changed after it gets "Run cell 8 again".

## 6. Optional, cell 10

A row's question asked again in other words, searched again, its top 3 shown beside the expected passage. Not checked. With no miss in cells 3 and 7, the README names row 4. The kept answer, live on 2026-12-12: row 4 as "I said yes to the audit changes. How many days do I have to pay the bill?" returned 30-day letter and 90-day letter, If you later agree, and the IRS audits page's "What happens when I agree with the audit findings?": If You Agree dropped out of the top 3, a miss. This is where a learner meets a miss on the course's index.

## Each requirement and the clause that tests it

| The step asks | The check |
|---|---|
| cell 1 run with your schema (step 1) | schema not `learner_NN`; `index_name` set and eight questions loaded |
| the eight searched (step 2) | each of rows 1 to 8 has 3 passages |
| hit or miss for each of rows 1 to 8 (step 3) | blank, not hit/miss, and a mark that disagrees with the row's top 3 each get their own line |
| i_predict, 0, 1 or 2, before cell 6 (step 5) | blank, or a value other than 0, 1 or 2 |
| two questions, each with a Publication 556 section from cell 5, not one of the eight's (step 5) | question typed and new; section typed, of Publication 556, in the passages table, not an expected passage already |
| cell 6 run on the questions as written (step 5) | the searched question equals the typed one |
| hit or miss for rows 9 and 10 (step 6) | as step 3 |
| cell 8 run over ten (step 7) | `marked_ten` has 10 rows and the current marks |

## The answer set

`answer_set.py` beside this file runs 34 cases on `values.json`, each changed one way, and prints the line each gets; on 2026-12-12 all 34 got the line meant for them. The cases: the kept answer (`Done:`); schema `learner_NN`; schema `course.learner_07` (`Done:`); cell 1 or cell 2 not run; all eight marks `None`; one mark `None`; `"yes"`; `"Hit"` in capitals (`Done:`); row 4 with cell 10's top 3 (its expected passage out) marked hit; a hit at 1st and two at 2nd marked miss; all eight marked miss; `i_predict` `None`, `3`, `"0"` and `0` (the last two `Done:`); row 9's question blank, one of the course's eight in capitals, row 10 the same as row 9; a blank section, a section not in the table, the right section in other case and spacing (`Done:`), another document, a section of the eight's, row 10 the same section as row 9; a question changed after cell 6 ran, and one changed only in case and end mark (`Done:`); row 9 unmarked; row 10's hit marked miss; cell 8 not run, run before a fix, run over eight rows. The check cell run before cell 1 prints `Run cell 1 first`.

## Afterwards, together

1. Why might your two questions be hits more often, or less often, than the course's eight? Listen for: a question written from its passage shares its words, which the search matches easily (curated line 39); a learner on the trainer's index says so.
2. Why would a hit rate of 8 of 8 on questions that copy their passage's words not convince an examiner? Listen for: an examiner asks in their own words; easy questions make a high hit rate (curated § Where this goes wrong, first item; deck slide 16).

## Trainer gaps

1. **The evaluation set in its table.** Question: does the trainer's setup write `course.procedures.evaluation_questions` with these rows and columns (`question_id`, `question`, `expected_document`, `expected_section`, `expected_answer`; the three questions the documents cannot answer with no expected section), readable by `training-students`? Proposed: the nine rows of `evaluation_questions.json`, added to `build_passages_and_index`; until then cell 1 reads the copy. Page: https://docs.databricks.com/aws/en/tables/ (a Delta table, SELECT granted as on `course.procedures.passages`).
2. **The run in Databricks, as a learner.** Question: does the notebook run from the top for an account in the learners' group, on the learner's own index and on the trainer's, and which rows are misses? Things to confirm: `display()` of the pandas tables in cells 2, 5 and 6; `DELETE FROM ... WHERE exercise = 'exercise-01'` and an append with `mergeSchema` on `course.learner_NN.evaluation_marks`, including when exercise 2 or 3 made the table first; `similarity_search`'s `manifest` and `data_array` (https://docs.databricks.com/aws/en/ai-search/query-ai-search). For the worked example, the trainer orders the demonstration so its third row is a miss on the trainer's index (slide 20). Proposed: as written. Partly answered on 2026-12-12: the notebook ran by hand as a learner, and no row of the eight was a miss (Where it ran).

## Where it ran

- **In Databricks, 2026-12-12, by hand as a learner,** on the live AI Search index. Top 3 of rows 1 to 8: 1 Recordings, The Examination, If Your Return Is Examined; 2 Transfers to another area, Ministerial act, If Your Return Is Examined; 3 Requesting a copy of your tax return, Requesting a copy of your tax account information, Repeat examinations; 4 If you later agree, If You Agree, Example 1; 5 Small case request, Protests and Small Case Requests, Written protest; 6 Tax Court, 90-day letter, Refund or Credit of Overpayments Before Final Determination; 7 Notice of IRS contact of third parties, Notice not mailed, The Examination; 8 Installment Agreement Request, How To Stop Interest From Accruing, If you later agree. Rows 9 and 10, the kept questions: Repeat examinations, The Examination, IRS audits page: How does the IRS conclude an audit?; Small tax case procedure, Appeals to the Courts, Tax Court. 8 of 8 and 10 of 10 hits. `values.json` keeps these top 3 lists; its schema and index name are the example's.
- **Earlier, 2026-12-08 (UTC), not in Databricks.** The workspace's sign-in on this computer had expired, and that run made no index, table or call to it.
- **On the author's computer, 2026-12-08 (UTC), Python 3.14:** `commands.sh` printed `Not yet: 1 left.` on the start, the `Done:` line on `values.json`, and 34 of 34 answer-set cases. The top 3 lists in `values.json` were then written by hand, with misses on rows 4 and 6; the live run of 2026-12-12 replaced them.
- **The answer notebook's cells, run with stand-ins** for Spark, the AI Search client (a word-overlap ranking over `publication-556-passages.json`), `display` and pandas: cells 1 to 10 in order, on the table and on the JSON copy, with the learner's own index ready and not ready, and out of order (cell 9 first: `Run cell 1 first`; cell 4 before cell 2: each row "has not been searched yet: run cell 2 first"; cell 8 before cell 6: rows 9 and 10 need cell 6). With the kept marks the check printed four "look again" lines, as the stand-in's top 3 differ from `values.json`'s; with marks that follow the stand-in's top 3 it printed `Done:`. So the check reads each learner's own search, not the kept one.

## Changes after the cold read, 2026-12-08 (UTC)

- Step 5's Why says why the learner predicts (to compare the guess with the result in Afterwards, together) and that cell 9 checks only that 0, 1 or 2 was typed.
- Step 5 says the two rows use two different passages, neither an expected passage of rows 1 to 8, and that the hint's section may be used with the learner's own question (the check already required this).
- Cell 10 says what to type when no row was a miss: the row whose expected passage came 3rd.
- Start from no longer says a pull starts again (a pull keeps the learner's edits in a Databricks Git folder): a cell is started again by copying it from `README.md`.
- Explained before use: Quick Fix, the restart cell (restarts Python so the cells can use the new package), `course.learner_NN.evaluation_marks` (in What you have), Publication 556 (in What you have). "Debrief" became "Afterwards, together", the README's own name. The "(we do)" field became one sentence of the Scenario.
- Two-instruction sentences split (Start from, step 1's You should see, step 8, the Optional part). The reader's three cuts made; the prose is 1,496 words.
- Re-run from a fresh copy: `Not yet: 1 left.` on the start, `Done:` on `values.json`, 34 of 34 answer-set cases.

## Changes after the live test, 2026-12-12

- Each README line on cell numbers says they are the `# N.` at the top of each cell, not the gray numbers Databricks shows.
- Step 3 says cell 2's table is wider than the screen and to scroll it right for the `2nd` and `3rd` columns; step 6 says the same for cell 6's.
- Step 3 says all eight rows can be hits on the course's index; step 4's example line is 8 of 8. The optional cell 10 names row 4 when no row was a miss, with the rewording that made it a miss live.
- The kept answer follows the live run: all ten hits. `answer_set.py`'s cases that needed a miss in the kept answer now use row 4 with cell 10's top 3, or mark a hit a miss. Run again: `commands.sh` printed `Not yet: 1 left.`, the `Done:` line (10 of 10) and 34 of 34 cases.
