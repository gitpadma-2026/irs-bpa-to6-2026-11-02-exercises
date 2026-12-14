#!/bin/sh
# Exercise 1's answer, checked with no Databricks and no index call:
#   sh week-06/day-02/answers/exercise-01-mark-hits-on-the-evaluation-set/commands.sh
# Run it from the course folder. It runs the exercise's check on the notebook's starting values
# (nothing typed: it prints Not yet), then on the kept answer, values.json beside this file (it prints
# Done:, with 10 of 10 hits, as in the live run of 2026-12-12), then the answer set (each case gets
# the line meant for it). In Databricks, cell 9 reads the notebook's own searches instead
# (decisions.md, Where it ran).
set -e
python3 week-06/day-02/exercise-01-mark-hits-on-the-evaluation-set/check.py --start
python3 week-06/day-02/exercise-01-mark-hits-on-the-evaluation-set/check.py week-06/day-02/answers/exercise-01-mark-hits-on-the-evaluation-set/values.json
python3 week-06/day-02/answers/exercise-01-mark-hits-on-the-evaluation-set/answer_set.py
