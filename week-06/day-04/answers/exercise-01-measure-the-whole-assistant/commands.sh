#!/bin/sh
# Exercise 1's answer, checked with no Databricks, no index search and no model call:
#   sh week-06/day-04/answers/exercise-01-measure-the-whole-assistant/commands.sh
# Run it from the course folder. It runs the exercise's check on the notebook's starting values
# (nothing typed: it prints Not yet), then on the kept answer, values.json beside this file (it prints
# Done:). The kept answer measures from the course's saved copy (saved_answers.json in the exercise's
# folder), which the cells read when the index or the model cannot be reached. In Databricks, the
# check cell reads the notebook's own values.
set -e
python3 week-06/day-04/exercise-01-measure-the-whole-assistant/check.py --start
python3 week-06/day-04/exercise-01-measure-the-whole-assistant/check.py week-06/day-04/answers/exercise-01-measure-the-whole-assistant/values.json
