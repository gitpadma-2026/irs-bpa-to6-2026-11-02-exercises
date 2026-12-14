# Exercise 3: decisions

For the trainer. Exercise 3, "Run the assistant with 3 passages and with 5, keep both runs, and choose one in a sentence (we do)", is block 3 of Thursday's lab (tier-1 decision 64; v3 § 3 Thursday, block 3: "Learners run the assistant with 3 passages and with 5, keep both runs, and pick one with a sentence of reasoning"). It rehearses Friday's decision defended with two kept runs (v3 F3). Modelled on MLflow documentation, "MLflow Tracking" (https://mlflow.org/docs/latest/ml/tracking/). The check is `check.py`; cell 6 runs it.

## The kept run

From the course's saved copy (see exercise 1's decisions for how it was made):

| Run | Hit rate | Says "the documents do not say" |
|---|---|---|
| 3 passages | 13 of 16 = 0.81 | 4 of 4 = 1.00 |
| 5 passages | 15 of 16 = 0.94 | 4 of 4 = 1.00 |

With 5, questions 11 and 12 find their expected passages (each ranked 4th); question 16 (ranked 6th) still misses. The kept choice is 5, its sentence naming 0.81, 0.94 and 1.00. Keeping 3 is as good an answer when its sentence names the numbers, for example that the answers grew longer for no gain on the four questions the documents cannot answer.

The kept run is one run, the saved copy's. The live run of 2026-12-12 gave 3 passages 0.88 and 1.00, 5 passages 0.94 and 0.75: the extra passages found more and made the model say "the documents do not say" less often. The README promises neither number to stay the same. The kept WHY names the saved copy's numbers, so it holds only with `USE_SAVED = True`, as the answer notebook sets it: with `USE_SAVED = False` the check refuses it, as it should (the review run of 2026-12-13). Rebuilding the saved rankings from the live index is exercise 2's trainer gap 4.

## What the check reads in the sentence

In that live run the check accepted the kept sentence, with 0.81 and 1.00, which were not that run's numbers. So now each number with two decimals in WHY must be one of the four cell 4 printed for this run (hit rate and share that says so, of each run), and WHY must name at least one number of each run. A count such as "14 of 16" or a percentage is allowed in the sentence but does not count as naming a run's number.

## What the check does not judge

Which choice is better: no check can, and v3 counts either as full credit when it rests on the two runs. The optional third run (cell 7) needs the model, since the saved copy holds no answers for the learner's own clause.

## Trainer gaps

1. The run in Databricks, `USE_SAVED = False`: eight model calls and two runs kept, then the experiment's **Compare** view checked as step 4 describes it.
2. If the live index ranks differently, the numbers in the step 5 hint are cell 4's, not these: the hint gives the sentence's form only.
