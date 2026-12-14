#!/bin/sh
# Exercise 1's answer, checked with no Databricks and no index search:
#   sh week-06/day-03/answers/exercise-01-filter-by-access/commands.sh
# Run it from the course folder. It runs the exercise's check on the notebook's starting values
# (nothing typed: it prints Not yet), then on the kept answer, values.json beside this file (it prints
# Done:). The kept answer's top 3 and the access test's result come from the course's saved search
# results (saved_search.json in the exercise's folder), which cells 2, 4 and 5 read when the index
# cannot be reached. In Databricks, cell 6 reads the notebook's own values.
set -e
python3 week-06/day-03/exercise-01-filter-by-access/check.py --start
python3 week-06/day-03/exercise-01-filter-by-access/check.py week-06/day-03/answers/exercise-01-filter-by-access/values.json
