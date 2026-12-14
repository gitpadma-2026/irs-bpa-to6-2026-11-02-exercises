# Exercise 2: decisions

For the trainer. Exercise 2, "Give five answers one mark each, and trace one wrong answer (we do)", follows the trainer's demo that marks two answers aloud (the day's deck: slide 35, the exercise's steps; slide 36, the worked example; slide 37, the Exercise slide; slide 38, its debrief). Modelled on the AI Evals course's Recipe Bot homework 3 (https://github.com/ai-evals-course/recipe-chatbot/tree/main/homeworks/hw3), whose first step has the learner label traces Pass or Fail by hand against one criterion, as ground truth for a judge; the outline's reference is the Databricks documentation, "Evaluate and monitor AI agents (MLflow 3)" (https://docs.databricks.com/aws/en/mlflow3/genai/eval-monitor/), whose judges ask whether a response is correct and grounded. Shape: complete the starter (a given table with a blank mark column and a blank trace), the check comparing each judgment with the kept answer. The check is `check.py` in the exercise folder; cell 5 runs it. The given code is `marking.py` beside it.

## Why the exercise starts from the saved answers alone

The day plan's What you have named the learner's marks from exercise 1, in `course.learner_NN.evaluation_marks`. An exercise never starts from the learner's own earlier work (the exercise SOP, § Self-contained exercises), and a learner who missed exercise 1 has no marks. So each saved answer carries the top 3 the search returned for its question, and the learner reads its hit or miss there: the expected passage among the top 3 is a hit. The slides that say "read its row's hit or miss from exercise 1" (deck slides 29, 35 and 36) should say "read its hit or miss from its top 3"; that is the deck owner's change.

## The demo

The trainer marks answers 1 and 4 aloud, from this notebook in the trainer's Git folder: answer 1 right and supported; answer 4 not, as its first claim says "all tax periods together" where its passage says "any tax period"; then answer 4's trace: its expected passage, Small case request, is first in its top 3, a hit, so the answer failed. That leaves the search miss, answer 3, and the right-but-unsupported answer, answer 5, for the learners.

## 1. Cell 3: the marks

Kept answer: `marks = ["yes", "yes", "no", "no", "no"]`. The rule: "An answer is *right and supported* when it matches the expected answer and every claim in it is in the passage it cites. Otherwise it isn't." (the day's curated file, § Give each answer one mark, right and supported; deck slide 24)

| Answer | Mark | Reason |
|---|---|---|
| 1. Taping the audit interview | yes | It matches the expected answer (in writing, 10 days in advance, own equipment), and Recordings says each claim: "Your request to record the interview should be made in writing. You must notify the examiner 10 days in advance and bring your own recording equipment." |
| 2. Copy of an earlier return | yes | Form 4506 and a fee paid when the form is sent: Requesting a copy of your tax return says "Use Form 4506 to make your request. You will be charged a fee, which you must pay when you submit Form 4506." The expected passage is 2nd in the top 3, which still counts. |
| 3. Where an examination takes place | no | Not right: the expected answer is by mail, or in the home, place of business, an IRS office or the representative's office; the answer says where the case is generally examined and that it can be transferred. Each claim is in Transfers to another area, so it is supported, and still wrong: "A supported answer isn't enough either: it can repeat the wrong passage faithfully and still not answer the question." (curated file, same section; deck slide 26) |
| 4. The small case request limit | no | Claim 1 says "all tax periods together"; the passage says "If the total amount for any tax period is not more than $25,000". The claim contradicts its passage, so it is neither right nor supported. |
| 5. Moving an audit to another city | no | It matches the expected answer, but it cites Examination of Returns, which says only that an examination "may take place in any one of several ways"; the transfer is in Transfers to another area. "A right answer isn't enough: if its cited passage doesn't hold it, it came from somewhere other than the documents, and the examiner can't check it." (curated file, same section; deck slide 26) |

What the check accepts: `yes` or `no` in any case, with or without quotes, spaces or a full stop. `None` gets "type the mark"; another word gets "is not one of"; a wrong mark gets "is not right" with the answer's number, never the right mark.

## 2. Cell 4: the trace

Kept answer: `trace_answer = 3`, `trace_row = "miss"`, `trace_failed = "search"`. Answer 3's expected passage, If Your Return Is Examined, is not among its top 3 (Transfers to another area, Examination of Returns, Introduction): a miss. "**A miss, and a wrong answer:** the search failed." (curated file, § Give each answer one mark, Trace a wrong answer to the search or to the answer; deck slide 29) Rewording the instruction cannot fix it, as the passage never reached the model (deck slide 30).

Other answers the check accepts: answer 4 or 5, each a hit (its expected passage is 1st in its top 3) and so `"answer"`: "**A hit, and a wrong answer:** the answer failed." (same section). Answer 5 is the model citing the wrong one of the passages it was given.

## What the step asks and the clause that checks it

| The step asks | The check's clause |
|---|---|
| five marks, one per answer, in the answer's place | `marks` has 5 entries; each `None`, outside yes/no, or not the kept mark gets its own line |
| trace an answer you marked "no" | `trace_answer` is 1 to 5 and the learner's own mark for it in cell 3 is `no` (reads the learner's value, not the kept one) |
| "hit" or "miss": is its expected passage among its top 3 | `trace_row` equals the row computed from that answer's expected passage and top 3 |
| "search" or "answer" | `trace_failed` follows from the learner's own `trace_row`: miss, search; hit, answer |

## The answer set

`answer_set.py` beside this file runs each case through the check; `commands.sh` runs it. On 2026-12-08 (UTC) all 26 printed the line meant for them: the start (`Not yet: 6 left.`); the kept answer and the two other right traces (`Done:`); loose forms (`YES`, `no.`, `"3"`, ` Miss `, `Search`: `Done:`); a blank mark; `maybe` for a mark; answer 5 marked yes (right, not supported); answer 3 marked yes (supported, not right); answer 2 marked no; four marks; a blank trace; trace of answer 9; trace of an answer marked yes; a blank row; `maybe` for a row; answer 3 read as a hit; answer 4 read as a miss; a blank part; `prompt` for the part; a miss blamed on the answer; a hit blamed on the search; the optional marks right; answer 7 marked yes; the check cell run before cell 1 ("Run cell 1 first"); cell 4 not run ("trace_answer has no value yet").

## Optional part: answers 6 and 7

Answer 6, the installment agreement fee: yes, each fee is in Installment Agreement Request. Answer 7, the time to pay after the bill: no, its claim 2 says "more than $100,000" where If You Agree says "less than $100,000"; a hit, so the answer failed. Cell 5 says whether the learner's marks agree; `Done:` does not need them.

## Debrief

1. Why would rewording Monday's instruction not fix the answer whose search missed? (Listen for: its expected passage was never in the top 3, so the model had nothing true to answer from.)
2. When the search found the passage and the answer was still wrong, what would you change first, and why? (Listen for: the prompt or the instruction, not the search, since the passage reached the model; then mark again.)

## The saved answers

`saved_answers.json` holds seven answers, each with its question, expected passage, expected answer, top 3 (document and section, nearest first), answer (one claim a line, each ending `[document, section]`, as Monday's grounded prompt asks) and the cited passage's text. The passages are the text of `course.procedures.passages`, from `delivery/databricks/week-06/publication-556-passages.json` in the program repository. Questions 1, 2, 4, 5, 6 and 7 are rows 1, 3, 5, 2, 8 and 4 of exercise 1's evaluation set (`evaluation_question_id`). Answer 3's question, "Where can an examination of a return take place?", is the one whose real top 3 on 2026-12-08 missed its expected passage (day 1 exercise 3's decisions, § Run in Databricks); it is not yet a row of the evaluation set. The course wrote the answers; the other top 3 are the course's.

`course.procedures.saved_answers`, as the trainer's setup should write it: one row per answer, the same fields as the JSON, `expected_passage` a struct and `top3` and `cited` arrays of structs (or JSON text; `marking.load` reads either). Cell 1 reads the table with `spark.table`, and uses it only when its answers match `saved_answers.json` by `answer_id` and answer text; otherwise it says so and uses the copy, so the marks always match `check.py`'s `KEPT`.

## Trainer gaps

1. **The saved answers.** Question: does the trainer's setup write `saved_answers.json`'s seven rows to `course.procedures.saved_answers`, and does the evaluation set hold answer 3's question? Proposed answer: yes; the setup loads the table from this file, as `build_passages_and_index` loads the passages from `publication-556-passages.json`, and exercise 1's set gains "Where can an examination of a return take place?" with expected passage If Your Return Is Examined. If the trainer saves a run of his own instead, he keeps one answer whose search missed, changes `saved_answers.json` to it and `KEPT` in `check.py` to its marks, and runs `commands.sh`. Page: Databricks, `spark.table` (https://docs.databricks.com/aws/en/pyspark/basics).
2. **The run in Databricks.** Question: in a learner's account, does cell 1 read the table (or say it uses the copy) and do cells 2 to 6 print as the README says? Proposed answer: yes; the cells are Python with no `%run`, `!` or terminal, and the learners have SELECT on `course.procedures` (`delivery/databricks/week-06/README.md`).

## Where it ran

- **Not in Databricks.** On 2026-12-08, `course.procedures.saved_answers` and `course.procedures.evaluation_questions` did not exist and `course.trainer.passages_index` was removed with its endpoint (read as the `student` profile; nothing was created). So the run where it is taught is trainer gap 2.
- **On the author's computer, 2026-12-08 (UTC), from a fresh copy of `week-06/`,** on Python 3.10.22 and 3.12.16: `check.py --start` printed `Not yet: 6 left.`; `values.json` printed `Done: 5 answers marked, 2 right and supported and 3 not. Answer 3 traced: a miss, so the search failed.`; `answer_set.py` printed 26 of 26. The learner notebook's cells, run in order with no `spark`, used the course's copy and cell 5 printed `Not yet: 6 left.`; the answer notebook's cell 5 printed the `Done:` line. `marking.load` was also given the seven rows as table rows (in another order, with JSON text columns): it read them from the table; with one answer changed, it used the copy.
- **Reading count (test 9).** Cells 1 and 2 print about 1,000 words for answers 1 to 5, the passages most of it; the README is about 1,300 words with its code. The path is over 1,500: the five passages are the exercise's material and are not cut.

## Changes after the cold read, 2026-12-08

The cold read found no stop, five guesses, one word used before it was explained, and three sentences that each gave two instructions. Each was fixed in the README and both notebooks:
- Step 3 says to read each claim word by word, as a changed word or condition is not in the passage (answer 4), and the check's line for a wrong mark says the same.
- Under step 4's table, a line says that on a hit, a claim whose cited passage does not hold it is a failure of the answer (answer 5).
- The table's first column is headed "Hit or miss", not "Its row".
- Cell 1 no longer counts seven answers when it reads the table. Step 1's You should see line names the five questions under the source line.
- Start from now says to copy cells 2, 3 and 4 from `README.md` beside this notebook.
- "Claim" is defined under What you need to know first, and cell 2 prints "The answer's claims, one on each line:".
- Step 2, step 5 and the optional part now give one instruction to a sentence.
- The pull step now sits in the notebook's opening text cell, after the lead-in, word for word as the README has it. That cell is about 470 words.

After these changes: `commands.sh` printed `Not yet: 6 left.` on the start and the `Done:` line on the kept answer, from a fresh copy on Python 3.10.22 and 3.12.16. The answer set printed 26 of 26.
