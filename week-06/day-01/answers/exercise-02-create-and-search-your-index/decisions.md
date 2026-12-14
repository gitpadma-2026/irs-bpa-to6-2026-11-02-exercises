# Exercise 2: decisions

For the trainer. Exercise 2, "Create your own index and search it by meaning (we do)", follows the worked example in which the trainer runs the index cell, opens the index in Catalog Explorer and reads one search's top 3 (the day's deck: slide 40, the steps; slide 41, the worked example; slide 42, the exercise slide; slide 43, its debrief). Modelled on Microsoft Learning's exercise AI-02, "Retrieval Augmented Generation using Azure Databricks" (https://microsoftlearning.github.io/mslearn-databricks/Instructions/Exercises/AI-02-RAG.html): its index and query steps, shape "Follow and confirm", with the read of each top 3 added. The check is `check.py` in the exercise folder; cell 8 runs it. `supply.py` holds the course's settings, the given search function and what the cells print.

## Self-contained start

The exercise does not need exercise 1. Cell 1 (`supply.passages_table`) uses the learner's `course.learner_NN.passages` when it is there, unchanged. When it is not, it makes one: `course.procedures.passages` with the IRS audits page split by its sections. The page is `irs-audits-page.md` in this exercise's folder, a copy of exercise 1's file, split by the same rule as exercise 1's split function with `"sections"`, under the same name (`IRS audits page`) and access label (`public`). Either way cell 1 turns the table's change data feed on, which a Delta Sync index needs ("For standard endpoints, the source table must use a change data feed", Databricks, Create AI Search endpoints and indexes, https://docs.databricks.com/aws/en/ai-search/create-ai-search). It changes no row of a table the learner saved. If exercise 1's file changes, this copy changes in the same commit.

## 1. Cell 1: the learner's schema

- **The answer.** `schema = "learner_07"`, with the learner's own number. Cell 1 prints the table's name and row count, `The document you split: IRS audits page.`, and the course's documents.
- **Reason.** Every name of the exercise is in the learner's schema (the week plan's `names`: `course.learner_NN.passages`, `course.learner_NN.passages_index`).
- **What else the check accepts.** `course.learner_07`, the form exercise 1 asks for: `supply.schema_name` drops the catalog, in cell 1 and in the check. `learner_NN` or `course.learner_NN` gets the line to type one's own number, not an error.

## 2. Cell 2: the index cell

- **The answer.** `passages_table = "course.learner_07.passages"`, `index_name = "course.learner_07.passages_index"`.
- **Reason.** "By default, all columns from the source table are synced with the index." (the day's curated file, line 234, § Keep every passage in your own vector index; deck slide 38) The cell passes no `columns_to_sync`, so `access_label` is in the index for Wednesday's filter: "Your query can define filters based on any column in the source table." (same section, line 236)
- **The settings the course set.** `pipeline_type="TRIGGERED"`, `primary_key="passage_id"` (exercise 1's split function names each passage so), `embedding_source_column="text"`, the endpoint `supply.SEARCH_ENDPOINT` and the embedding model `supply.EMBEDDING_MODEL`, from the create example on the Databricks page above. The learner text does not name the endpoint or the model.
- **What else the check accepts.** Any case and spaces around a name. A second run of cell 2 prints that the index is already there.

## 3. Cell 3 and Catalog Explorer: the index ready

- **The answer.** `Ready: yes` (cell 3 is run again until it says so; step 3 also names the trainer's shared index, `course.trainer.passages_index`, for the next exercise if the learner's index stays not ready), and on the index's **Overview** tab the columns `passage_id`, `document`, `section`, `text` and `access_label`.
- **Reason.** "As the source is updated, the index stays synced with it." (the day's curated file, § Keep every passage in your own vector index; deck slide 35) The check reads readiness from the index's `describe()` status, and "every column" by a search that asks for all five columns: it works only when the index holds them.

## 4. Cells 4 to 6: three searches, and cell 7: the passage that answers each

- **The answer (the kept run below).** Question 1, "Do I have to sign anything if I accept the audit results?", is answered by passage 1, the IRS audits page's section "What happens when I agree with the audit findings?". Question 2, "What paperwork do I put my name on once I accept what the examiner found?" (step 5's hint), shares no word with that passage and finds it at place 1. The live index returned both on 2026-12-08 (`values.json` keeps its top 3s).
- **Why not the first kept questions.** On the live index on 2026-12-08, "Can I talk to the examiner's boss if I think the audit result is wrong?" returned three Publication 556 passages (If You Do Not Agree, Recordings, Representation) and no passage of the IRS audits page, and "Who else may I speak with when an auditor's conclusions seem wrong?" found the page's passage only at place 3. Publication 556 covers disagreeing and appeals at length, so a question about disagreeing finds it first. Of ten likely learner questions tried that day, seven found an IRS audits page passage at place 1, two at place 3 and one not at all: a learner who asks about disagreeing may need step 7's "ask in other words". Question 3, "When is the deadline to file my tax return?", is one the page does not answer: `none`. `i_predict = "yes"`. Cell 7: `answered_by_1 = "1"`, `answered_by_2 = "1"`, `answered_by_3 = "none"`.
- **Why questions 1 and 2 are about the IRS audits page.** It is the one document whose whole text the learner has (`irs-audits-page.md`), so the learner can write a question it answers and read all of a passage's words for question 2. The search cells print only the first 120 characters of a passage.
- **Reason, question 2.** "synonyms or paraphrases that consist of completely different tokens may still be mapped to vectors close to each other" (the day's curated file, line 200, § Search by meaning for the nearest passages; deck slides 27 and 33).
- **Reason, question 3 and cell 7.** "The nearest passage isn't always the right one, and reading it against the question is the habit the day builds." (same section, line 210; deck slide 34) The search returns 3 passages even when none answers, so question 3 may be `none`.
- **What the check accepts.** Questions 1 and 2: a place 1 to 3 whose passage is from a document the course's table does not hold (the document the learner split); `none` gives a line asking for the question in other words. Question 2's passage must also share no word with it, as `supply.shared_words` counts words, the rule step 5 states: whole words in lower case, the small words in `supply.SMALL_WORDS` and one-letter words left out, a final s dropped (`returns` matches `return`). Question 3: any place, or `none`. The three questions must differ. `i_predict` must be `yes` or `no`, not judged; it is kept when question 2 is reworded, and the debrief's first question asks why.
- **Step 7 names the document.** The course's table holds Publication 556, whose passages on agreeing, disagreeing and appeals may answer questions 1 and 2 as well and may rank above the IRS audits page. Step 7 says to name the IRS audits page's passage, which the check requires.
- **No score.** The search function returns no score. The order is what the learner reads.
- **A search before the index is ready.** The cell prints that the index is not ready and to run cell 3 again, and searches nothing.

## 5. Optional, cell 9: a question whose nearest passage is wrong

- **A good answer.** "Can the IRS charge me a fee to appeal?": the nearest passage is the one on disagreeing, which names an appeal but says nothing about a fee. Not checked.

## Afterwards, together

1. Why did a question find a passage that shares none of its words? Listen for near meaning, near numbers (curated line 158).
2. Why is the nearest passage not always the answer? Listen for nearest, not correct (line 210).
3. Why keep every column in your team's index? Listen for citations (document, section) and Wednesday's filter on the access label (line 236).

## Trainer gaps

1. **The course's two settings in `supply.py`.** Question: what are the class's AI Search endpoint and the workspace's embedding model? Proposed: `course-ai-search` and `databricks-qwen3-embedding-0-6b`, the model the Databricks page recommends for standard endpoints. Page: https://docs.databricks.com/aws/en/ai-search/create-ai-search.
2. **The run in Databricks, as a learner.** Question: does the notebook run from the top for an account in the learners' group, and does the index page show **Overview** with the five columns? Things to confirm in that run: the package name `databricks-ai-search` and `AISearchClient` (the install section of the page above); the words `already exists` in the error of a second `create_delta_sync_index`; `describe()`'s `status.ready` and `detailed_state` (step 3 names `ONLINE_NO_PENDING_UPDATE` as an example); the `manifest` and `result.data_array` shape of `similarity_search` (https://docs.databricks.com/aws/en/ai-search/query-ai-search); CREATE TABLE on the learner's schema, and USE CATALOG, USE SCHEMA and SELECT on `course.procedures.passages`. Proposed: as written.

## Where it ran

- **Not in Databricks.** This run made no index, table or call to the workspace (trainer gap 2).
- **On the author's computer, 2026-12-07 (UTC):** `commands.sh` printed `Not yet: 8 left.` on the starting values and the `Done:` line on `values.json`, from a fresh copy too. After the cold read's fixes: `none` for question 1 or 2 gives `Not yet: 1 left.` with a line to ask again in other words; `none` and `2` for question 3 both pass. The three top-3 lists in `values.json` (cells 4 to 6) are written by hand from the IRS audits page as `supply.by_sections()` splits it. They stand for a run, they are not one. Offline variants each gave `Not yet: 1 left.`: question 2 sharing `irs, manager` with its passage; questions 1 and 2 naming a passage of a course document; question 3 the same as question 1 in capitals; the index not ready; `i_predict` empty; the index without every column; an empty place for question 3. Loose forms (`'none'`, a name in capitals with spaces) passed.
- **Also on the author's computer:** every code cell of both notebooks parsed as Python (the `%pip` cell aside); `supply.by_sections()` gave the page's three sections, and `supply.show()` printed each top 3 as the step describes.

## Changes after the review, 2026-12-08

- Cell 1 and the check accept `course.learner_07`, the form exercise 1 asks for. Before, cell 1 stopped with `ValueError: too many values to unpack` and the check asked for `course.course.learner_07.passages`.
- Step 7 says that questions 1 and 2 need the IRS audits page's passage, as the check already required.
- `commands.sh` still prints `Not yet: 8 left.` and `Done:`; both schema forms, and `course.learner_NN`, were tested offline.

## Run in Databricks, 2026-12-08

In the class workspace on serverless, on the week 6 setup made that day by `/Shared/to6-trainer/week-06/build_passages_and_index` (`course.procedures.passages`, 106 passages of Publication 556; the endpoint `course-ai-search`; `course.trainer.passages_index`), as an administrator, with the schema `learner_w6verify`. The install, `AISearchClient`, `create_delta_sync_index` (a second run printed `already there`), `describe()`'s `ready` and `ONLINE_NO_PENDING_UPDATE`, and `similarity_search`'s `manifest` and `data_array` all worked as written; the index was ready a few minutes after cell 2. With the kept questions above, cell 8 printed `Done:`. Fixed after that run: the client printed "[NOTICE] Using a notebook authentication token..." up to five times in each search cell; `supply.client()` and each `similarity_search` now pass `disable_notice=True`, and a rerun printed none. This closes trainer gap 1 (the two settings are as proposed) and gap 2 except the run as an account in the learners' group, who have Can Use on `course-ai-search`.

## Changes after the live test, 2026-12-12

Tested by hand in Databricks as a learner account; every cell ran and every wrong answer was caught. Fixed from what the test found:

- Step 3 said `Ready: no` for a few minutes; live, cell 3 printed `Ready: yes | State: ONLINE_TRIGGERED_UPDATE` on its first run. It now says either is fine, and names both states.
- A question 1 on another topic of the page may find only Publication 556's passages (106 of them, against the page's 3). Step 4 now asks about agreeing with the audit findings, and step 5 says to use the **Stuck?** wording after 2 tries; that wording found the page's passage live.
- The check with a wrong passages table name printed 3 red `GRPC Error received` log lines and 2 lines about cell 7. It now asks whether the table exists first, with logging off while it reads, and leaves out the cell 7 lines about the IRS audits page while the table name is wrong: one line names the table.
- The `Cells:` line now says the gray numbers are not the cell numbers.

`commands.sh` still prints `Not yet: 8 left.` and `Done:`; the wrong table name was tested offline with a stand-in Spark session.
