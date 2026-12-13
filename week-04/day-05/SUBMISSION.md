# Report to the Harbor examination group

For the group's manager. Each number names the notebook section or export that holds it.

## The group's result

The label `exam_result` records how a closed examination ended: `change` (the examination changed
the tax) or `no change` (it closed with the tax as filed). An empty value means the examination had
not closed when the extract was made: those returns are counted but never used as labels (notebook
section 1).

Counts before training (notebook section 1):

| tax year | change | no change | not closed |
| --- | --- | --- | --- |
| 2020 | 62 | 588 | 50 |
| 2021 | 77 | 573 | 50 |
| 2022 | 53 | 647 | 50 |
| 2023 | 95 | 905 | 60 |

The accuracy every candidate must beat is 0.905, on the 2023 returns that have a closed result
(1000 returns, of which 905 closed as no change): a candidate that predicts "no change" for every
return scores 0.905 (notebook section 1 and `outputs/runs.csv`, `baseline_accuracy`).

## What the model learns from

Each feature kept, with its source field, reason and timing (notebook section 2, the
`feature_defense` table):

* `wages_amt` - Form 1040 body, when filed: size of reported wage income.
* `wages_prior_year_amt` - the previous year's Form 1040 body, before this return is filed: a
  baseline to compare this year's wages against.
* `wages_change_amt` - derived, wages_amt minus wages_prior_year_amt, when filed: a large swing in
  wages can signal a misreport.
* `agi_amt` - Form 1040 body, when filed: total income after adjustments.
* `deduction_amt` - Form 1040 body, when filed: large deductions relative to income are a common
  change reason.
* `total_tax_amt` - Form 1040 body, when filed: the tax actually reported.
* `withholding_amt` - Form 1040 body (0 where the extract held no amount), when filed: tax withheld
  against tax owed.
* `withholding_missing` - derived, when filed: 1 where the extract held no withholding amount, so
  a missing amount stays apart from a true zero.
* `prior_year_amended` - the group's filing records, before this return is filed: an amended prior
  year can signal errors.

Left out: `return_id` (an identifier), `filer_zip` (where the filer lives, the need-to-know rule),
`synthetic_group` (the groups question only), `posted_adjustment_amt` (written the day a case
closes: it leaks the result, and it is 0 on every new return), `tax_year` (used only for the split),
and `exam_result` (the label).

Empty amounts: an empty `withholding_amt` becomes 0 together with a `withholding_missing` flag
of 1, so a missing amount and a true zero stay different (notebook section 2).

## Two candidates, from the record

Two MLflow runs, each its own run in the challenge experiment; both are read back in
`outputs/runs.csv` (notebook section 3).

| run name | run ID | settings | accuracy at 0.5 | ROC AUC | average precision |
| --- | --- | --- | --- | --- | --- |
| logistic_regression | 45499f67947e40f2a7ba6fd2d915735a | standard scaler, max_iter 1000 | 0.911 | 0.815 | 0.413 |
| decision_tree | a81ee082376e4cf4965853dae03ddf43 | max_depth 4, min_samples_leaf 20, random_state 42 | 0.909 | 0.782 | 0.349 |

Each run recorded its settings, its split (train: tax years 2020-2022 closed results, 2000
returns; judge: 2023 closed results, 1000 returns) and its measures on 2023. Both beat the 0.905
they must beat; logistic regression also ranks the whole year better (ROC AUC, average
precision).

## Which error costs more for this group, and the list

Our sentence: a change that nobody opens costs this group more. The tax then stays as filed, the
yearly report counts the return as missed, and nothing recovers it; a no-change examination costs
a bounded six examiner hours and asks the taxpayer to answer letters for nothing. With the
capacity fixed, the list must catch changes first: choose the candidate that finds more changes
in the openings the group has.

On the 2023 closed returns (1000 scored, so the capacity is 40 openings), both candidates give the
same four counts, each right on 913 of the 1000 returns and wrong on 87 (notebook section 4):

| candidate | change opened | no change opened | change missed | no change passed | precision | recall |
| --- | --- | --- | --- | --- | --- | --- |
| logistic_regression | 24 | 16 | 71 | 889 | 0.600 | 0.253 |
| decision_tree | 24 | 16 | 71 | 889 | 0.600 | 0.253 |

The candidates tie at 24 changes caught, so the tie was broken from what the runs recorded:
logistic regression ranks the whole year better (ROC AUC 0.815 against 0.782, average precision
0.413 against 0.349), and its cut score is shared by only 1 return against 22 for the tree, so
fewer of the group's openings ride on the tie rule. Chosen: logistic_regression.

The threshold follows from the capacity, not from 0.5: on 2023 it is the score of the 40th return,
0.3747. Ties at the cut are broken by return_id ascending, a rule written down so the group can
apply it again and the list never holds more than the capacity.

The 2024 list: 500 scored returns, so 20 openings; the cut score is 0.3984 and 1 return shares
it. The list - all 500 new returns with `return_id`, the chosen candidate's score and whether
the return is on the list - is in `outputs/new_returns_list.csv` (notebook section 4).

## Why a return is on the list

The top 2024 return is HN-2024-0429, score 0.8312 (notebook section 5; the pushes are in
log-odds). This return reports wages $47,580 below last year's while its deduction reached
$48,530 and its adjusted gross income stayed $19,230: the wage swing (push +1.30) and the
deduction (+1.16) moved the score most. The filer also amended last year's return (+0.40), and
these pushes are the group's own past results speaking - evidence of what moved the score, never
a finding about the taxpayer.

## Groups A and B

`synthetic_group` was never a feature, so the shares below come from the return amounts alone
(notebook section 5). On the 2023 judged list: group A has 28 of its 663 returns on the list
(4.2%), group B 12 of its 337 (3.6%). On the 2024 list: group A 12 of its 324 (3.7%), group B
8 of its 176 (4.5%). The difference is small and points in different directions in the two years,
so we state it as a result that needs a reason the group supplies, not as a finding: nothing in
the model knows a return's group.

## Two tasks: trained model or prompting

For each task, the choice, the reasons by the labelled data the group has, the cost and the harm
of a wrong answer, and who checks the output (notebook section 6).

### The cover-sheet summary

Prompting. The group keeps no past summaries marked good or bad, so there are no labels to train
on; a language model can write the summary from the case's own fields, and it is cheap to run.
The harm of a wrong summary is bounded: an examiner reads the summary against the case before
using it. Who checks the output: the examiner who opens the case, and the group's manager
spot-checks.

### Letters about paying over time, sent to one of three teams

A trained model. The mail room keeps 6,000 past letters, each marked with the team that answered
it: labelled data exists, and sending a letter to one of three teams is a fixed choice a model
can learn from the group's own routing history. The cost is one modest training job, and scoring
a letter is cheap. The harm of a wrong team is a taxpayer's letter waiting until that team sends
it on. Who checks the output: the mail room sends what the model routes, and each team's lead
reviews misrouted letters weekly.

## Files and limits

Files under `week-04/day-05/outputs/` that belong to this report:

* `runs.csv` - the two candidate runs as read back from MLflow (run ID, run name, settings,
  measures).
* `new_returns_list.csv` - the 500 new 2024 returns with `return_id`, the chosen candidate's
  score and whether the return is on the list.

What we could not check: the 2024 returns have no results yet, so the list cannot be judged until
those examinations close; the six-hour cost of a no-change examination is the manager's estimate;
and the SHAP pushes explain the model's scoring, not the taxpayer.
