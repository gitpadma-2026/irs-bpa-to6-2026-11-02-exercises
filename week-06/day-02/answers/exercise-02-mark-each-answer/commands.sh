#!/bin/sh
# Exercise 2's answer, checked with no Databricks, no table read and no model call:
#   sh week-06/day-02/answers/exercise-02-mark-each-answer/commands.sh
# Run it from the course folder. It runs the exercise's check on the notebook's starting values
# (nothing typed: it prints Not yet), then on the kept answer, values.json beside this file (it prints
# Done:), then on the answer set, answer_set.py beside this file (each case and the line it printed).
# The check reads the course's saved answers, saved_answers.json in the exercise's folder. In
# Databricks, cell 5 reads the notebook's own values.
set -e
python3 week-06/day-02/exercise-02-mark-each-answer/check.py --start
python3 week-06/day-02/exercise-02-mark-each-answer/check.py week-06/day-02/answers/exercise-02-mark-each-answer/values.json
python3 week-06/day-02/answers/exercise-02-mark-each-answer/answer_set.py
