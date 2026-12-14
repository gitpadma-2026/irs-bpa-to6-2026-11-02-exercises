# Exercise 1: decisions

For the trainer. Exercise 1, "Measure the whole assistant, keep its numbers as a run, and sort each miss (we do)", is block 1 of Thursday's lab "Measure and fix" (tier-1 decision 64: "Week 6 outline: evaluation and recommendations (v3)", § 3 Thursday, block 1). The trainer's demo runs the measuring cell, marks two answers aloud, opens the run in the experiment and sorts one miss. Modelled on MLflow documentation, "MLflow Tracking" (https://mlflow.org/docs/latest/ml/tracking/): "logging parameters, code versions, metrics, and output files", here the assistant's settings and three numbers. The check is `check.py` beside the exercise; cell 7 runs it. The given code is `lab.py`.

## Why the exercise runs on the course's copy of the assistant

v3: "Everything runs in ready-made cells on a ready-made copy of the assistant, so a learner who is behind on their own work can still take part." The exercise SOP says the same (§ Self-contained exercises). So `lab.py` holds the week's assistant as the course built it: the search on `course.trainer.passages_index`, the access filter on `access_label` (`["public"]`), Monday's instruction with Tuesday's clause and Wednesday's passages marked as data, and `databricks-gpt-6-luna`. The learner's own index is not used. The learner's two questions are typed again in cell 2: they come from Tuesday's notebook or are written on the spot, so nothing is read from the learner's schema.

## The question set

`lab_questions.json`: twenty questions, four the documents cannot answer, as v3 asks ("About 20 questions, at least 4 of them unanswerable"). Questions 1 to 9 and 17 to 19 are Tuesday's (`week-06/day-02`). Questions 10 to 16 and 20 were written for the lab on 2026-12-09, each read against the text of its section in `course.procedures.passages`. Three of them (11, 12 and 16) are worded in an examiner's words with few of the passage's own, so their expected passage ranks 4th, 4th and 6th: the lab's misses, and the difference exercise 3 measures. Question 20 ("How long does a fast track mediation session usually last?") was checked against every passage: none gives a length.

## The kept run

- **Passages.** The class's search endpoint is removed between classes (`delivery/databricks/week-06/README.md` in the program repository), so no index could be searched on 2026-12-09. The saved top 5 of each question is the 106 passages ranked by the indexes' own embedding model, `databricks-qwen3-embedding-0-6b`, called directly. The trainer's run on `course.trainer.passages_index` replaces them (trainer gap 1).
- **Answers.** Real answers of `databricks-gpt-6-luna`, asked on 2026-12-09 with `lab.py`'s grounded prompt on those passages.
- **Numbers.** Hit rate 13 of 16 (0.81); marked right and supported 4 of 5 (0.80); says "the documents do not say" 4 of 4 (1.00).
- **Marks.** 1, 4, 6 and 15 right and supported, each claim in its cited passage and matching the expected answer. 11 not: the search returned Installment Agreement Request, Notice not mailed and Small case request, and the answer offers a payment plan and says the documents do not say whether a smaller amount is accepted; Offer in Compromise, which says it is, was never returned.
- **Misses.** 11, 12 and 16, all the search's: none of the three returned its expected passage. No miss is the answer's in the kept run; a live run can make one. The answer notebook's `search_part = [11, 12, 16]` is the saved copy's, so it holds only with `USE_SAVED = True`, as the answer notebook sets it: with `USE_SAVED = False`, the review run of 2026-12-13 missed 9 and 16, and the kept list got `Not yet`. A learner types their own run's misses. The saved rankings wait for trainer gap 1.

## The live run of 2026-12-12

A learner's account, `USE_SAVED = False`, on the class's workspace: hit rate 16 of 18 = 0.89 (the twenty's sixteen and the learner's two), misses 9 and 16 the search's, all five marked answers right and supported. So the kept run above is one run, the saved copy's; a learner's numbers and misses can differ, and the README says so at step 3.

Question 18 answered "- the documents do not say which form to file; they say you can ask to have the case transferred. [Publication 556, Transfers to another area]". The first measure counted only a short answer with the words, so it counted this one as not saying so, and the check named 18 as a miss that cell 3 never listed. Since then:

- An answer says "the documents do not say" when it holds those words (or "the document does not say") and no digit outside its citation brackets: a related fact may be added, but no number, form number or amount, which is what the four questions ask for. Other words that decline, such as "the passages do not specify", do not count: the number counts the clause's own words, which a reviewer can look for, and exercise 2's copy C, with no clause, shows its fault by them (its exercise's decisions).
- Cell 3 lists such a question under `Misses: the answer went wrong`, with its answer, so every miss the check names is printed.

The check also takes only the two marks, `right and supported` and `not` (one alone, `right`, is not a mark the week teaches); refuses an own question that is one of the twenty word for word; and says to run cell 3 again when cell 2's questions are not the ones cell 3 measured. Running cell 6 again replaces its run in the experiment, so each name is kept once.

## Trainer gaps

1. The run in Databricks on the course's setup: the build job run (the endpoint and `course.trainer.passages_index`), then this notebook as a learner, `USE_SAVED = False`, its nine model calls and its run kept in `/Users/<learner>/week-06-thursday-lab`. Then replace `saved_answers.json` with that run's passages and answers.
2. Approval of `databricks-gpt-6-luna` and `databricks-qwen3-embedding-0-6b` for this workspace under the IRS data rules (v3 § 8, Approved tools).
3. Learners need the right to create an MLflow experiment under their own user folder. Week 4's runs suggest they have it; the trainer's run confirms it.
