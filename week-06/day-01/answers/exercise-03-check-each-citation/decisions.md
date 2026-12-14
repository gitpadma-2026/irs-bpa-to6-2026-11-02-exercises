# Exercise 3: decisions

For the trainer. Exercise 3, "Check each citation against its passage, and catch the planted one (we do)", follows the worked example in which the trainer builds one grounded prompt and checks one claim (the day's deck: slide 55, the exercise's steps; slide 56, the worked example; slide 57, the Exercise slide; slide 58, its debrief). Modelled on Anthropic's Prompt Engineering Interactive Tutorial, chapter 8, "Avoiding Hallucinations", its exercise on the Matterport prospectus (https://github.com/anthropics/prompt-eng-interactive-tutorial/blob/master/Anthropic%201P/08_Avoiding_Hallucinations.ipynb): a prompt that makes the model answer from a given document and cite it, with a graded cell. Shape: "Direct an AI tool, check what it made", with a planted case for the part a check can judge. The check is `check.py` in the exercise folder; cell 7 runs it. The given code is `grounded.py` beside it.

## Why the exercise searches the trainer's shared index

The day plan's Start from named the learner's own index from exercise 2. An exercise never starts from the learner's own earlier work (the exercise SOP, § Self-contained exercises), and an index can still be syncing when block 3 starts. So cell 1 names the trainer's shared index, `course.trainer.passages_index`, which the course supplies. The option to type one's own index's name was cut after the cold read of 2026-12-07: cell 1 says not to change it, and the exercise could not give the learner's index name.

## 1. Cell 2: the question and the grounded prompt

- **The kept answer.** `QUESTION = "What should a taxpayer do if the same items were examined in one of the two previous years?"`, the question step 2 gives. Any question about how an examination works does.
- **Reason.** "A grounded prompt holds the passages the search found, nearest first, with the instruction to answer only from them and to name the passage each claim comes from." (the day's curated file, § Answer only from the passages the search found; deck slide 45) The given prompt asks for one claim per line, each ending with `[document, section]`, so the claims and their citations can be read one by one.

## 2. Cell 3: the answer

- **The kept run.** The course's saved answer in `saved_answers.json`: two claims, both citing `[Publication 556, Repeat examinations]`. Its top 3 is what `course.trainer.passages_index` returned for the step 2 question on 2026-12-08: Repeat examinations, The Examination, Examination of Returns.
- **A live run.** On 2026-12-08, `databricks-gpt-6-luna` gave one claim for the step 2 question in each of five runs, every one citing Repeat examinations and said by it: one mark, `found`; the two live runs of 2026-12-13 gave one claim too. So the answer copy's cell 4 gives one mark, `found`, on a live answer, and the saved answer's two marks only when cell 3 used the saved answer (§ 3). A learner on the given question rarely has a `not found` claim of their own; the planted answer's claim 2 is the `not found` that debrief question 1 can turn to.

## 3. Cell 4: the marks for the learner's own answer

- **The kept answer.** The number of marks follows the claims that cell 3 printed, and the model can give a number other than the one kept here. On a live answer of one claim, as every live run so far gave: `my_marks = ["found"]`, the claim being the passage's own sentence. On the course's saved answer, which cell 3 uses when the model cannot be reached and which `values.json` keeps: `my_marks = ["found", "not found"]`, for the reasons below. The answer copy's cell 4 picks the second only when cell 3's answer is the saved one, so it prints `Done:` on either; a live answer of another number of claims is marked by the step 4 table, and cell 7 says when the count differs.
- **Reason, claim 1.** The passage says: "If your tax return was examined for the same items in either of the 2 previous years and no change was proposed to your tax liability, please contact the IRS as soon as possible". Found.
- **Reason, claim 2.** "The IRS will then stop the examination." The passage says only "to see if the examination should be discontinued". It does not say that the IRS stops it. Not found: "So you don't fill gaps with what you know about IRS procedure. If the passage doesn't say it, the claim is not found." (curated file, § Check each citation against its passage; deck slide 50)
- **What the check accepts.** One mark for each claim, each `found`, `not found` or `not returned` (any case, quotes, spaces, a full stop or `_` for the space). A claim whose cited document and section are not in cell 2's top 3 must be `not returned`; a claim that cites a top 3 passage must not be. A claim that cites nothing must not be `found`. The check cannot judge `found` against `not found` on the learner's own run, so debrief question 1 asks about it. A citation written `[Passage 2]` is read as passage 2's document and section. When the answer has lines that start with `- ` (or `* `, `1.`), as the prompt asks, only they start a claim: a line before the first one, such as "Based on the passages:", is not a claim, and a line without one goes on with the claim before it while that claim has no citation. A claim's citations may sit anywhere in it, in one bracket or several, separated by `;`, with a dash or colon for the comma. It is `not returned` when any of them is not in the top 3, as the step 4 table says.

## 4. Cell 6: the planted answer

The planted answer, in `planted.json`, was made up by the course. Its top 3 are real paragraphs of IRS Publication 556 (https://www.irs.gov/publications/p556), read on 2026-12-07, under the headings their sections name.

- **The kept answer.** `planted_marks = ["found", "not found", "not returned"]`, `failure_not_found = "4"`, `failure_not_returned = "5"`.
- **Claim 1, found.** "Some examinations are handled entirely by mail." is the first sentence of the passage it cites, If Your Return Is Examined.
- **Claim 2, not found.** "An examination at your place of business takes no more than one day." cites If Your Return Is Examined, which is in the top 3, but the passage says nothing about how long an examination takes. Its failure is 4, "The model answers beyond the passages." (curated file, § Catch the ways a cited answer goes wrong, item 4; deck slide 52)
- **Claim 3, not returned.** "You can make a sound recording of the examination interview." cites Publication 556, Recordings, a real section of the document that the search did not return for this question. "You catch it by looking for the cited document and section among the three passages the search returned." (curated file, § Check each citation against its passage; deck slide 51) The claim may well be true of Publication 556: the model was still never shown that passage, which is what debrief question 3 opens.
- **Claim 3's failure.** 5, "A citation names a passage the search never returned." (curated file, § Catch the ways a cited answer goes wrong, item 5)
- **Why two numbers.** The cold read of 2026-12-07 found that one number was ambiguous: the curated text's failure 5 says "as in the planted answer", and failure 4 names "the model" while the course wrote the planted answer. Asking for the failure of each wrong claim uses both, and step 6 says to read the planted answer as a model's answer.
- **What the check accepts.** The same loose forms as cell 4. For each failure, `4`, `4.`, `failure 4` or `number 4` (and the same for 5). It names the mark that is wrong, never the right mark.

## 5. Optional: cell 8

Not checked. A good comparison names a claim of the second answer that cites nothing, or that none of the passages says. The reading's line: "Because a model given passages can still answer from memory." (curated file, § Answer only from the passages the search found)

## Debrief

1. Why did a claim you marked not found still read as true? (Listen for: it is true of IRS procedure, or close to the passage's words, but the passage does not say it.)
2. Why must you check the planted citation against the top 3, not the answer's wording? (Listen for: the top 3 is the only record of what the model was shown; a fabricated citation reads like a real one.)
3. Why check a claim that cites a real passage? (Listen for: a real passage can still not say the claim, as planted claim 2 shows.)

## Trainer gaps

1. **The run in Databricks.** Question: in a learner's account, does cell 2 return the top 3 from `course.trainer.passages_index`, and does cell 3 return an answer from `databricks-gpt-6-luna` with one claim on each line, each ending `[document, section]`? Proposed answer: yes. Cell 2 calls the Databricks SDK's `vector_search_indexes.query_index` with the columns `document`, `section` and `text` (Databricks, Query an AI Search index: https://docs.databricks.com/aws/en/ai-search/query-ai-search; Databricks AI Search: https://docs.databricks.com/aws/en/ai-search/ai-search), and cell 3 posts to `/serving-endpoints/databricks-gpt-6-luna/invocations`, as week 1 day 3's `model_client.py` does. Learners need SELECT on the index and Can Query on the model's endpoint.
2. **The documents.** Question: does `course.procedures.passages` hold IRS Publication 556 with the columns `document`, `section` and `text` and the section names in `planted.json`, and does the trainer's index return these 3 passages for the step 2 question? Proposed answer: yes, once the trainer's setup loads Publication 556 split by its headings. If the setup names them otherwise, change `planted.json` and `saved_answers.json` to its names, and save the trainer's own run of the step 2 question in `saved_answers.json` in place of the course's answer. The short document of exercise 1 must not be Publication 556.

## Where it ran

- **Not yet in Databricks** (trainer gap 1). No index search and no model call was made.
- **On the author's computer, 2026-12-07 (UTC), from a fresh copy of `week-06/`,** on Python 3.10.22, 3.12.16 and 3.14.6: `commands.sh` printed `Not yet: 6 left.` on the starting values and the `Done:` line on `values.json`. The learner notebook's cells, run in order outside Databricks with nothing typed, stopped at cell 2 with "Type your question between the quotes in cell 2. Step 2.", and cell 7 printed `Not yet: 6 left.`. The answer notebook's cells used the saved record (each cell said so) and cell 7 printed `Done: 2 claims of your answer marked, and the planted claim 3 caught: it cites Publication 556, Recordings, which the search did not return.`
- **The check, offline, 2026-12-07 (rerun after the cold read):** loose forms pass; a not-returned claim marked `found`, a top 3 claim marked `not returned`, an uncited claim marked `found`, a wrong count of marks, swapped planted marks and a wrong failure number each fail with one line each.

## Changes after the cold read, 2026-12-07

Each "cannot tell" and guess of the cold read was fixed in the exercise's text: the own-index option cut; `[none]` named for a claim that cites nothing; reopen the notebook after the pull; the `not found` row's reason reworded; how to type marks (between quotes, commas, spelling) and numbers (between quotes); two failure numbers in place of one; compute, Genie Code, the branch menu, the answers-folder copy and the list of marks glossed, and "debrief" replaced by "Afterwards, together"; each sentence with two instructions split; cell 4 now says when it has too few or too many marks; cell 5 prints the planted top 3 by document and section, with the text of only the passage the planted claims cite, so the three passages are no longer printed in full twice.

## Changes after the review, 2026-12-08

`grounded.claims()` read every line as a claim and only a citation at a line's end, so a preamble line, a claim wrapped over two lines, a mid-line citation, two passages in one bracket or a dash in place of the comma each made the check ask for a mark against the step 4 table. It now follows the rules under cell 4 above; the check reads a claim with two citations as returned only when both are in the top 3, and the table's `not returned` row says so. Tested offline on 13 answer shapes, the saved answer and the planted answer; `commands.sh` still prints `Not yet: 6 left.` and `Done:`.

## Run in Databricks, 2026-12-08

In the class workspace on serverless, on the week 6 setup made that day by `/Shared/to6-trainer/week-06/build_passages_and_index` (`course.procedures.passages`, 106 passages of Publication 556; the endpoint `course-ai-search`; `course.trainer.passages_index`), as an administrator. Cells 1 to 8 ran: cell 2 searched `course.trainer.passages_index`, cell 3 got one claim from `databricks-gpt-6-luna` (see § 2), cell 5 printed the planted answer, and cell 7 printed `Not yet: 1 left.` only for the mark count (the kept two marks, one claim). Changed after that run: the planted question was "Where can an examination of a return take place?", whose real top 3 (Transfers to another area, Examination of Returns, Introduction) did not hold the passage its claims cite. It is now "Can an examination be handled by mail, or where else can it take place?", whose real top 3, kept in `planted.json` with each passage's full text, is If Your Return Is Examined, Transfers to another area, Examination of Returns: claim 1 found, claim 2 not found, claim 3 (Recordings) not returned, as before. `saved_answers.json` keeps the real top 3 of step 2's question. This closes trainer gaps 1 and 2 except the run as an account in the learners' group.

## Changes after the live test, 2026-12-12

Tested by hand in Databricks as a learner account; every cell ran and every wrong answer was caught. Fixed from what the test found:

- With one claim, cell 4 and the check said "1 claims" and "type 1 marks". `grounded.count()` writes the word singular for 1; cell 4 (README, both notebooks) and `check.py` use it.
- The check accepted `"Found"` (it compares in lower case), while step 4 said to type marks in lower case. Kept lenient: step 4 now says capitals do not matter.
- The `Cells:` line now says the gray numbers are not the cell numbers.

`commands.sh` still prints `Not yet: 6 left.` and `Done:`; one claim with one and two marks was tested offline.

## Changes after the review, 2026-12-13

The review's live runs found that the answer copy did not reach `Done:`: the model gave one claim for step 2's question in 2 runs, and cell 4 held the saved answer's two marks, so cell 7 printed `Not yet: 1 left.` for the mark count (`check.py` asks for exactly one mark per claim of cell 3). The answer copy's cell 4 now says that the number of marks follows cell 3's claims, gives one mark, `found`, for a live answer of one claim, and the two marks only when cell 3 used the course's saved answer. Tested offline: the answer copy's cells 1 to 7 print `Done:` on the saved answer (2 claims) and on a one-claim answer put in place of the model; the copy before this change printed `Not yet: 1 left.` on the one-claim answer. `commands.sh` still prints `Not yet: 6 left.` and `Done:`. The learner's notebook and `README.md` did not change: cell 4 starts empty there.
