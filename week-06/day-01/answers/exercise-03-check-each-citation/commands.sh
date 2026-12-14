#!/bin/sh
# Exercise 3's answer, checked with no Databricks, no index search and no model call:
#   sh week-06/day-01/answers/exercise-03-check-each-citation/commands.sh
# Run it from the course folder. It runs the exercise's check on the notebook's starting values
# (nothing typed: it prints Not yet), then on the kept answer, values.json beside this file (it prints
# Done:). The kept answer's question, top 3 and answer are the course's saved record for the question
# that step 2 gives (saved_answers.json in the exercise's folder), which cells 2 and 3 read when the
# index or the model cannot be reached. In Databricks, cell 7 reads the notebook's own values.
set -e
python3 week-06/day-01/exercise-03-check-each-citation/check.py --start
python3 week-06/day-01/exercise-03-check-each-citation/check.py week-06/day-01/answers/exercise-03-check-each-citation/values.json
