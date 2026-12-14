# Exercise 1: decisions

For the trainer. Exercise 1, "Ask as two askers before and after the access filter, then run the access test (we do)", follows the worked example in which the trainer asks as the asker without access with no rule, with an instruction, then with the filter, and runs the access test (the day's deck: slide 19, the exercise's steps; slide 20, the worked example; slide 21, the Exercise slide; slide 22, its debrief). Modelled on the outline's reference, Databricks documentation, "Create and query a vector search index" (https://docs.databricks.com/aws/en/generative-ai/create-query-vector-search): "Only indexed columns can be returned in search results or used as filters." Shape: Follow and confirm, with one blank filled. The check is `check.py` in the exercise folder; cell 6 runs it. The given code is `access.py` beside it. No cell asks the model (slide 19: "no cell asks the model"; slide 21's notes: "Model calls: none").

## Why the exercise searches the trainer's shared index

Slide 19 says the first cell names the index the learner searches, "yours or the trainer's shared one", and the day's activities name `course.learner_NN.passages_index` first. An exercise never starts from the learner's own earlier work (the exercise SOP, § Self-contained exercises), and a learner's index from day 1 may be missing, out of date, or removed with the search endpoint between classes. So cell 1 names the trainer's shared index, `course.trainer.passages_index`, which the course supplies, as Monday's exercise 3 and Tuesday's exercises do. The steps are the same on either index. A learner who wants to try their own index changes `INDEX` in cell 1; the steps do not ask for it. Slide 21's notes already expect this: "A learner on the trainer's shared index ... does the same steps and says so in the debrief."

## The askers, the groups and the labels

The day plan says the two askers and their groups are given, and leaves their names to the course (trainer gap 1). The proposed names, in `access.py`:

| Asker | Group | May read | Labels (the kept answer) |
|---|---|---|---|
| the procedures analyst | `procedures-staff` | the internal procedures and the public documents | `["restricted", "public"]` |
| the examiner, the asker without access | `examiners` | the public documents only | `["public"]` |

The labels, `restricted` and `public`, are the course's own, in the column `access_label` (curated file, § Keep a restricted passage away from the model: "every passage in your index ... carries an access label, restricted or public, in its own column"). The examiner is the day's running example (slide 8: "the examiner, with no access").

## The two restricted documents

The course's passages table holds Publication 556 only today, all 106 passages labelled `public` (the program repository's `delivery/databricks/week-06/README.md`, read on 2026-12-12). The day needs "two synthetic documents labelled restricted, standing for internal procedures" (the outline's `trainerReady` for this exercise). The exercise proposes two, one passage each, made up by the course; each text starts "Made up by the course for training. This is not an IRS document.":

| passage_id | document | section | Why this topic |
|---|---|---|---|
| `internal-selection-review-001` | Internal procedure: selection review | Before a selected return goes to an examiner | It sits near Publication 556's "Examination of Returns" and "The Examination", so the given question, who checks a return before an examiner starts, finds it first. It names the case-selection model of week 5, so an examiner seeing it would learn how cases reach them. |
| `internal-repeat-screening-001` | Internal procedure: repeat examination screening | Screening for a repeat examination | It sits near Publication 556's "Repeat examinations", so the access test's second question finds it. |

Their full text is in `saved_search.json`, under `passages`. Trainer gap 2 asks the setup to add them to `course.procedures.passages` with `access_label` = `restricted` and sync the trainer's index.

## The question and the access test's questions

- **The given question**, `Who checks a return before an examiner starts the examination?`, asked as each asker. In the live run of 2026-12-12 its top 3 with no filter is the selection review procedure (restricted), Examination of Returns (public) and The Examination (public): "the same top 3 for both, a restricted passage among them" (slide 19).
- **The access test's three questions**: the given one; `What happens if the same items were examined in an earlier year?`, near the repeat screening procedure; and `How does the IRS choose which returns to examine?`, the given question until the live test (its live top 3 holds no restricted passage: Introduction, The Examination, Examination selection criteria). With no filter, the three top 3s hold 2 restricted passages in all in the saved results. With `["public"]` they hold none.

The saved rankings are 6 passages deep with no filter. The top 3 of the given question and of the third question are the live run of 2026-12-12; the rest is the course's choice. The saved search applies the filter as a standard endpoint does, an exact match on any label in the list, before the top 3 are taken, so the examiner still gets 3 passages (slide 15: "the top 3 are chosen from the passages the asker may read").

## 1. Cell 1: the index, the question and the askers

Nothing to type. It prints the index's name, as slide 4's dry run and slide 19 say ("it names the index you search").

## 2. Cell 2: no filter

- **The kept run.** Both askers: `[restricted]` Internal procedure: selection review, `[public]` Examination of Returns, `[public]` The Examination, `Filter: none`.
- **Reason.** With no filter the search does not know who asks: "A search written without the argument returns restricted passages to any caller that may query the index." (curated file, § Filter by the asker's access inside the search; deck slide 17)

## 3. Cell 3: each group's labels

- **The kept answer.** `"procedures-staff": ["restricted", "public"]` and `"examiners": ["public"]`.
- **Reason.** The value comes from the calling code, which knows the asker's group: "public only for the asker without access, public and restricted for the other" (curated file, § Filter by the asker's access inside the search). A list matches any label in it: "Filter checks for an exact match. If multiple values are specified, it matches any of the values." (the same section, quoting Databricks; deck slide 14) So the analyst's list holds both labels, and the examiner's holds one, spelled as the column holds it (slide 21's notes, Where they get stuck).
- **The blank's form.** The slide calls it "the filter's blank". `access.py` passes `LABELS[group]` as `filters={"access_label": labels}`, the form of slide 14; step 3 shows that line. The learner types the two lists only. The "Stuck?" fold gives them.

## 4. Cell 4: with the filter

- **The kept run.** The analyst's top 3 is unchanged, with the restricted passage. The examiner's is Examination of Returns, The Examination, Introduction, all `[public]`.
- **Reason.** Slide 21's notes: "they see the restricted passage still in the top 3 of the asker with access, and gone from the top 3 of the asker without access."
- **Predict question.** Step 4 asks, before cell 4 runs: "will the restricted passage come back for the examiner? And for the procedures analyst?", answered in the chat, as the worked example's room does (slide 20: "say before each run whether the restricted passage will come back"). The slides let the learner type only in the filter's blank, so the check does not read the prediction.

## 5. Cell 5: the access test

- **The kept run.** One line for each of the three questions, `Question N: <question> Restricted passages: 0`, then `Access test passed: no restricted passage came back to the examiner on 3 questions.`
- **Reason.** "it searches as the asker without access and fails if any restricted passage comes back" (curated file, § Filter by the asker's access inside the search; deck slide 17). It searches through `search_as`, the same calling code as cell 4, so a call that drops the filter fails it.

## What the check accepts

| The step asks | The check |
|---|---|
| Step 2: each asker searches with no filter | `before` holds 2 records, each with no labels |
| Step 3: each group's labels | `None` gets "type the labels ... in place of None"; a text that is not a list (`"public"`) gets "are a list: each label in quotes ..."; a label the column does not hold (`"Public"`, `"internal"`) gets "is not a label the access_label column holds ... matches them exactly"; `restricted` for the examiners gets "holds restricted, but the examiner's group may read public passages only"; the analyst without `restricted` gets "is missing a label"; the order of the labels does not matter |
| Step 4: each asker searches with the labels cell 3 holds now | `after` holds both askers, each with the labels of its group as cell 3 holds them; otherwise "Run cell 4 after cell 3" |
| Step 4: the examiner gets no restricted passage | the examiner's top 3 holds no `restricted` label and is not empty |
| Step 5: the access test passed, with the labels cell 3 holds now | `test_result` has `passed` true and the examiner's labels of cell 3; a stale result gets "Run cell 5 ... after cell 3" |
| Run order | cell 6 before cell 1 prints "Not yet: check has no value yet ..."; after cell 1 alone it asks for cells 2 and 3 |

A label spelled `"Public"` matches no passage, so the access test prints that it passed on an empty top 3. The check catches it through the label line, not the test. The test does what the slides say it does, and no more.

## The answer set, run on 2026-12-12 (UTC)

On the author's computer, with the saved search results, each case run through the notebook's own functions (`search_each`, `access_test`) and then `check.report`:

| Case | Access test | Check |
|---|---|---|
| The kept answer | passed | `Done: no restricted passage in the examiner's top 3; the procedures analyst's top 3 holds 1 restricted passage; the access test passed on 3 questions.` |
| The kept answer, labels in the other order | passed | `Done:` |
| The start (`check.py --start`) | not run | `Not yet: 3 left.`: run cell 2; type each group's labels |
| Examiners `["restricted", "public"]` | failed, 2 restricted passages | "holds restricted, but the examiner's group may read public passages only" |
| Examiners `["restricted"]` | failed, 4 | the same line |
| Examiners `["Public"]` | passed, empty top 3 | "`Public` is not a label the access_label column holds" |
| Analyst `["public"]` | passed | "is missing a label" |
| Examiners `"public"`, not a list | stops with `ValueError` | "are a list: each label in quotes ..." |
| Cell 3 fixed, cells 4 and 5 not run again | from the wrong labels | "Run cell 4 after cell 3"; "Run cell 5 ... after cell 3" |
| Cell 2 not run | passed | "Run cell 2" |

## Debrief

1. Why is the asker's group handed to the search by the calling code, and not written in the question? (Listen for: anyone can word a question, so a group written in it could be changed by the asker; the calling code knows who they are. Deck slide 22.)
2. What would the access test catch if a later search call left the filter out? (Listen for: the test fails the moment any search hands a restricted passage to the asker without access, because the filter holds only for the calls that carry it. Deck slide 22.)

## Trainer gaps

1. **The askers and their groups.** Question: are the two askers, the procedures analyst in `procedures-staff` and the examiner in `examiners`, the course's? Proposed answer: yes; if they change, change `ASKERS` in `access.py`, the README's step 1 and cell 3's keys together.
2. **The two restricted documents.** Question: does the trainer's setup add the two made-up internal procedures in `saved_search.json` (`internal-selection-review-001`, `internal-repeat-screening-001`) to `course.procedures.passages` with `access_label` = `restricted`, and sync `course.trainer.passages_index`? Proposed answer: yes, as rows of `publication-556-passages.json`'s form, then the build job (the program repository's `delivery/databricks/week-06/README.md`, To change the documents). Without them no restricted passage comes back and step 2's You should see line fails. Exercise 3's given `ask` and Friday's tests need the same rows.
3. **The run in Databricks, and the saved results.** Question: in a learner's account, does `AISearchClient(...).get_index(index_name=...).similarity_search(..., filters={"access_label": [...]})` on `course-ai-search`, a standard endpoint, return the top 3 within the labels, and are the given question's top 3 as saved? Proposed answer: yes, as Databricks documents the filters parameter for a standard endpoint (https://docs.databricks.com/aws/en/ai-search/query-ai-search); learners need SELECT on `course.trainer` and Can Use on the endpoint, as on day 1. Then replace `ranked` in `saved_search.json` with the trainer's run, and keep a question whose top 3 with no filter holds a restricted passage. The search call is the one day 1 exercise 2's `supply.py` makes, with the `databricks.ai_search.client` import it uses; if that import fails in the class workspace, it fails there too. Also try the wrong labels of the answer set where it is taught (step 6 of the exercise SOP): `["restricted", "public"]` and `["Public"]` for the examiners.
4. **The filter inside the search.** Question: on the course's standard endpoint, does the filter act before the top 3 are chosen, so the examiner still gets 3 passages? Proposed answer: the course's design says so, and Databricks' guide gives no order for a standard endpoint (deck slide 15); the trainer's run shows it. If the examiner gets fewer than 3, change step 4's You should see line.

## Changes after the live test, 2026-12-12

- **The install cell and the restart cell.** Without the AI Search package, `databricks-ai-search`, the search fell back to the saved results by itself ("The course's saved search results are in use, not a new search."). The notebook now starts with `%pip install --quiet databricks-ai-search` and `dbutils.library.restartPython()`, as day 1 exercise 2 does, and step 1 runs them. Step 2 says what to do when the saved-results line shows anyway.
- **The given question.** The old given question, `How does the IRS choose which returns to examine?`, gave no restricted passage live, so the filter had nothing to remove. The given question is now `Who checks a return before an examiner starts the examination?`, whose live top 3 holds the selection review procedure. The old one is the access test's third question. `saved_search.json`, `values.json` and the README's expected results follow the live run.

## Where it ran

- **In Databricks, 2026-12-12,** by hand as a student account, on Serverless compute, on `course.trainer.passages_index` after the course's day 3 setup. With the install cells: the given question, with no filter, gave both askers `[restricted]` Internal procedure: selection review, `[public]` Examination of Returns, `[public]` The Examination; with the labels, the analyst kept the same 3 and the examiner got Examination of Returns, The Examination, Introduction. The access test gave 0 restricted passages to the examiner on each of its 3 questions. Cell 7 left 2 of 3 (Examination of Returns, The Examination). This answers trainer gap 3 and gap 4: the filter acts before the top 3 are chosen.
- **On the author's computer, 2026-12-12 (UTC),** on Python 3.10.8 and 3.11: `commands.sh` printed `Not yet: 3 left.` on the starting values and the `Done:` line on `values.json`. The learner notebook's cells, run in order with nothing typed, used the saved results (each cell said so); cells 4 and 5 stopped with `ValueError` naming the group with no labels; cell 6 printed `Not yet: 2 left.`. In another order (6, 5, 1, 6, 4), each cell run before its values stopped with a `NameError`, and cell 6 printed its own line. The answer notebook's cells, run in order and in the order 1, 5, 3, 6, 4, 2, 5, 6, printed the `Done:` line; cell 7 with `predict_left = 3` printed `2 of 3 left`.
- **Not run:** `ste-lint.py` (the asd-ste100 skill is not on the author's computer), and the cold read (step 8).
