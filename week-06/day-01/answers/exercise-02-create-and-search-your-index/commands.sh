#!/bin/sh
# Exercise 2's answer, checked with no Databricks and no index call:
#   sh week-06/day-01/answers/exercise-02-create-and-search-your-index/commands.sh
# Run it from the course folder. It runs the exercise's check on the notebook's starting values
# (nothing typed: it prints Not yet), then on the kept answer, values.json beside this file (it prints
# Done:). In Databricks, the notebook's cell 7 reads the live index instead (decisions.md, Where it ran).
set -e
python3 week-06/day-01/exercise-02-create-and-search-your-index/check.py --start
python3 week-06/day-01/exercise-02-create-and-search-your-index/check.py week-06/day-01/answers/exercise-02-create-and-search-your-index/values.json
