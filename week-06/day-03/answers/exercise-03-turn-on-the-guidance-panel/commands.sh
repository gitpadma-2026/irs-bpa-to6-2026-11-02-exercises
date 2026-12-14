#!/bin/sh
# Exercise 3's answer, checked with no Databricks, no endpoint, no index search, no model call and no table:
#   sh week-06/day-03/answers/exercise-03-turn-on-the-guidance-panel/commands.sh
# Run it from the course folder. It runs the exercise's check on the notebook's starting values
# (nothing pasted or typed: it prints Not yet), then on the kept answer, values.json beside this file
# (it prints Done:). The kept answer's row for CS-2026-0002 is the saved page (saved_answers.json in the
# exercise's folder), which cell 1 shows when USE_SAVED is True or when the endpoint, the index or the model
# cannot be reached. It is a stand-in the course made up until the trainer's dry run replaces it: no row of
# course.procedures.guidance_record holds it. In Databricks, cell 7 reads the notebook's own values.
set -e
python3 week-06/day-03/exercise-03-turn-on-the-guidance-panel/check.py --start
python3 week-06/day-03/exercise-03-turn-on-the-guidance-panel/check.py week-06/day-03/answers/exercise-03-turn-on-the-guidance-panel/values.json
