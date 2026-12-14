#!/bin/sh
# Exercise 3's answer, checked with no Databricks, no index search and no model call:
#   sh week-06/day-02/answers/exercise-03-add-the-abstain-clause/commands.sh
# Run it from the course folder. It runs the exercise's check on the notebook's starting values
# (nothing typed: it prints Not yet), then on the kept answer, values.json beside this file (it prints
# Done:), then on the answer set, answer_set.py beside this file (each case and the line it printed).
# The kept answer's questions, top 3 and answers are the course's saved copy
# (saved_answers.json in the exercise's folder), which cells 1, 3 and 5 read when the table, the index
# or the model cannot be reached. In Databricks, cell 7 reads the notebook's own values.
set -e
python3 week-06/day-02/exercise-03-add-the-abstain-clause/check.py --start
python3 week-06/day-02/exercise-03-add-the-abstain-clause/check.py week-06/day-02/answers/exercise-03-add-the-abstain-clause/values.json
python3 week-06/day-02/answers/exercise-03-add-the-abstain-clause/answer_set.py
