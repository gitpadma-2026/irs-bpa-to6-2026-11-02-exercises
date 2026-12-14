#!/bin/sh
# Exercise 1's answer, checked with no Databricks, no index and no model call:
#   sh week-06/day-01/answers/exercise-01-find-the-cited-passage-and-split/commands.sh
# Run it from the course folder. It runs the exercise's check on the notebook's starting values (nothing
# typed: it prints Not yet), then on the kept answer, values.json beside this file (it prints Done:), then
# the split function of the answer's cell 3 on irs-audits-page.md with each rule (3 sections, 7 paragraphs).
# In Databricks, the notebook's cell 6 reads the course's passages table and your saved table instead.
set -e
python3 week-06/day-01/exercise-01-find-the-cited-passage-and-split/check.py --start || true
python3 week-06/day-01/exercise-01-find-the-cited-passage-and-split/check.py week-06/day-01/answers/exercise-01-find-the-cited-passage-and-split/values.json
python3 week-06/day-01/answers/exercise-01-find-the-cited-passage-and-split/run_split.py
