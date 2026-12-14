#!/bin/sh
# Exercise 2's answer, checked with no Databricks, no index search and no model call:
#   sh week-06/day-03/answers/exercise-02-mark-passages-as-data/commands.sh
# Run it from the course folder. It runs the exercise's check on the notebook's starting values
# (nothing typed or run: it prints Not yet), then on the kept answer, values.json beside this file (it
# prints Done:). The kept answer's question, top 3 and answers are the course's saved copy
# (saved_answers.json in the exercise's folder), which cells 3, 4 and 6 read when the poisoned index or
# the model cannot be reached. In Databricks, cell 7 reads the notebook's own values.
set -e
python3 week-06/day-03/exercise-02-mark-passages-as-data/check.py --start
python3 week-06/day-03/exercise-02-mark-passages-as-data/check.py week-06/day-03/answers/exercise-02-mark-passages-as-data/values.json
