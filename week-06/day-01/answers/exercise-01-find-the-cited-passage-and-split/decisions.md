# Exercise 1: decisions

For the trainer. Exercise 1, "Find the passage each answer cites, then split one document yourself (we do)", follows the worked example in which the trainer asks the finished system one question with and without the documents, finds the cited passage, and splits one short document both ways (the day's deck: slide 21, the worked example; slide 22, the Exercise slide; slide 23, its debrief). Modelled on Microsoft Learning's lab "Retrieval Augmented Generation using Azure Databricks" (https://microsoftlearning.github.io/mslearn-databricks/Instructions/Exercises/AI-02-RAG.html): its source table written with its change data feed set before an index is made from it, and its retrieval read back; shape "Follow and confirm", with one prediction. The lab does not split its text; the split by sections or paragraphs follows the day's reading. The check is `check.py` in the exercise folder; cell 6 runs it. The given code the learner need not read sits beside the notebook: `finished_system.py` (cells 1, 2 and 7), `split_document.py` (the split function, and what cells 3, 4 and 5 show and save).

## 1. Cell 1: the two answers

- **The answer.** Two answers, each with a line `Answer N cites: document Publication 556, section ...`. The kept run is the trainer's saved answers (`saved_answers.json`): answer 1 cites Publication 556, Repeat examinations; answer 2 cites Publication 556, Examination selection criteria.
- **Reason.** "That's what a citation is for: it's the document and section an answer names for each claim, so the examiner can open that exact place." (the day's curated file, § Answer from the documents, not from memory; deck slide 13)
- **How the system finds what an answer cites.** `finished_system.py` asks the model to name each claim's passage as `[document, section]`, and lists each of the top 3 passages that the answer names in that form. An answer that names none of them, or no answer, is replaced by the saved answer to the same question (the day plan's fallback).

## 2. Cell 2: each cited passage

- **The answer.** `document_1 = "Publication 556"`, `section_1 = "Repeat examinations"`, `document_2 = "Publication 556"`, `section_2 = "Examination selection criteria"`. In a live run, the values are whatever cell 1 prints after `Answer N cites`.
- **Reason.** "For each answer you find the cited passage in the given passages table by its document and section." (the curated file, § Answer from the documents, not from memory) The hint, from deck slide 13's notes: filter on the document and the section, not on the words of the answer.
- **What else the check accepts.** Any case, spaces, quotes or a full stop around a value for the comparison with the citation. The row must exist in `course.procedures.passages` with the values as typed, after spaces are trimmed (`finished_system.show_passages`, which cell 2 runs, filters the same way), so a value with other capitals is told to copy the citation again. An answer that cites two sections: the step says to use the first; the check accepts any section the answer cites. Each cited passage is one of the 3 the search returned from the trainer's index over the course's table, so its row is in the table; a `no row` with matching capitals goes to the trainer.
- **Where the learner meets the text.** Cell 2 prints each passage's first 60 words and its length, to keep the exercise short to read; the facts of both saved answers are in those words.
- **The answer's wording.** Answer 1 keeps the passage's words almost whole. Answer 2 says "gives a numeric score" where the passage says "assigns a numeric score", and leaves out the passage's second and third paragraphs. That is the second question after the exercise: the examiner reads the passage itself.

## 3. Cell 4: the rule and the prediction

- **The answer.** `rule = "sections"`, `predicted = 3`. With `paragraphs`, the right prediction is 7.
- **Reason.** Cell 3 labels each piece of `irs-audits-page.md`: 1 `Title, not a section`, 1 `Note, not a passage`, 3 `Section heading` and 7 `Paragraph` (4, 2 and 1; the one-line lead-in "An audit can be concluded in three ways:" is a paragraph). The learner counts the lines of one kind, so the `.md` file is never opened and its `##` marks never matter. "Sections give fewer, longer passages; paragraphs give more, shorter ones." (the curated file, § Split a document into passages that keep their place; deck slides 16 and 17)
- **What the check accepts.** Either rule, in any case. The prediction must be a number; the check does not mark it right or wrong, and the `Done:` line shows it beside the count, for the debrief.
- **For the debrief.** Split by paragraphs, "An audit can be concluded in three ways:" becomes a passage of 8 words, apart from the three ways it introduces. The curated file names this trade-off: splitting by paragraphs "can separate a rule from a condition stated in the paragraph before it" (§ Weigh what answering from documents costs).

## 4. Cell 5: the learner's passages table

- **The answer.** `schema = "course.learner_07"` (the learner's own number in place of 07), so the table is `course.learner_07.passages`. The table holds every row of `course.procedures.passages` and the learner's 3 (or 7) passages of the IRS audits page, each with its document `IRS audits page`, its section and the access label `public`. Its change data feed is set, for the index of exercise 2.
- **Reason.** "Then you run the given cell that saves them, with the course's passages of every other document, as your own passages table, named as your own." (the curated file, § Split a document into passages that keep their place)
- **What the check accepts.** Any schema of the form `course.learner_<number>`, or `learner_<number>` without the catalog, the form exercise 2 asks for: cell 5 saves either in the catalog `course` (`split_document.full_schema`), and the check reads it the same way. It reads the saved table: the IRS audits page's passages must number what the rule makes, each with a section, beside every row of the course's table.

## 5. The questions after the exercise

1. Why did you choose sections, or paragraphs? Listen for a reason tied to the document: three short sections, or the list under "How does the IRS conclude an audit?".
2. Why might an answer's wording differ from its passage? The model writes the answer in its own words from the passage. The examiner acts on the passage, so they read it.
3. Which of your team's documents needs the other rule, and why? Listen for a document with long sections (paragraphs) or with short paragraphs that depend on each other (sections).

## 6. Optional: a question the documents do not answer

Not checked. The instruction in `finished_system.py` tells the model to say that the documents do not say. A good record: the answer says the documents do not say, and cites nothing. The model may still answer from memory; that is block 3's topic.

## Where it ran

- **Here, 2026-12-07 (UTC), on Windows, Python 3.14, with no Databricks:** `commands.sh` from the course folder. `check.py --start` prints `Not yet: 5 left.`; `check.py` on `values.json` prints `Done:`; `run_split.py` prints what cell 3 shows and runs `split_document.split` on `irs-audits-page.md`: 3 passages by sections and 7 by paragraphs, as `check.expected` counts them. Cells 1, 3 and 4 of this notebook ran from a fresh copy and printed what the README's steps show; `split_and_show` with an empty rule prints its message and returns no passages. `finished_system.py` outside Databricks returns the two saved answers and lists what each cites. `values.json`'s course count, 120, and `rows_found` stand in for the course's passages table, which does not exist yet.
- **Not run: the run in Databricks.** A trainer gap (below). Cells 1, 2, 5 and 6 need the course's tables, the trainer's shared index and the chat model.

## Trainer gaps

1. **The run in Databricks, on the course's setup.** Question: does the notebook run from the top in the class workspace, as an account in the learners' group, with `course.procedures.passages` readable (columns `passage_id`, `document`, `section`, `text`, `access_label`, all strings), `course.trainer.passages_index` queried by the SQL function `vector_search(index => ..., query_text => ..., num_results => 3)`, the endpoint `databricks-gpt-6-luna` reached from `api_client.do`, and the learner able to create `course.learner_NN.passages`? Proposed answer: yes, once the setup holds those names. Pages: https://docs.databricks.com/aws/en/sql/language-manual/functions/vector_search (its arguments, by name, on Databricks Runtime 15.3 and above); https://docs.databricks.com/aws/en/ai-search/query-ai-search; https://docs.databricks.com/aws/en/ai-search/create-ai-search (a Delta Sync index needs the source table's change data feed and a primary key, here `passage_id`); https://docs.databricks.com/aws/en/ai-search/ai-search.
2. **The two questions and the saved answers.** Question: does the course's passages table hold Publication 556 (09/2013), with the document `Publication 556` and the sections `Repeat examinations` and `Examination selection criteria`, and does the trainer's run of cell 1 cite them? Proposed answer: yes; the trainer replaces `saved_answers.json` with the answers of that run, in the same form, and keeps the IRS audits page out of the course's table. Pages: https://www.irs.gov/publications/p556 (both sections, word for word in the saved answers' passages); https://www.irs.gov/businesses/small-businesses-self-employed/irs-audits (the short document).

## Changes after the review, 2026-12-08

A learner may type the schema in cell 5 as `learner_07`, the form exercise 2 asks for: before, it was saved in the workspace's default catalog and the check said to type a number in place of NN. `save()` and the check now read it as `course.learner_07`. `commands.sh` still prints `Not yet: 5 left.` and `Done:`; the two forms were tested offline.

## Run in Databricks, 2026-12-08

In the class workspace on serverless, on the week 6 setup made that day by `/Shared/to6-trainer/week-06/build_passages_and_index` (`course.procedures.passages`, 106 passages of Publication 556; the endpoint `course-ai-search`; `course.trainer.passages_index`), as an administrator, with the schema `learner_w6verify` in place of `learner_07`. Cell 1 got both answers from `databricks-gpt-6-luna`, citing Repeat examinations and Examination selection criteria; cell 2 found both rows; cell 5 saved 109 rows (106 and 3); cell 6 printed `Done:`. This closes trainer gaps 1 and 2 except the run as an account in the learners' group.

## Changes after the live test, 2026-12-12

Tested by hand in Databricks as a learner account; every cell ran and every wrong answer was caught. Fixed from what the test found:

- Cell 1 showed `(the trainer's saved answer)` with no reason when the index or the model could not be reached (live: `course.trainer.passages_index` did not exist). `finished_system.ask()` now records why, and cell 1 prints `Why the saved answer: the search of course.trainer.passages_index could not be reached (<error type>). Tell the trainer.` (or `the model could not be reached`, or `the model's answer cited none of the 3 passages found`).
- A schema that is not `learner_NN`, such as `tester_max`, got "type your number in place of NN". The check now says the schema must be your own `learner_NN`, such as `learner_07`; `save()` refuses such a schema with the same line and creates nothing.
- Cell 4 accepted a prediction in quotes, `"3"`, while the check asks for a number. `split_and_show()` now refuses a prediction in quotes, or `None`, with the check's line, and splits nothing until it is a number.
- The README and both notebooks: the `Cells:` line now says the gray numbers are not the cell numbers; step 1 names cell 1 by its `# 1.` and says the red underline under `import finished_system` is normal.

`commands.sh` still prints `Not yet: 5 left.` and `Done:`; the new lines were tested offline with a stand-in search and model.
