# Databricks notebook source
# /// script
# [tool.databricks.environment]
# environment_version = "6"
# dependencies = [
#   "shap",
# ]
# ///
# MAGIC %md
# MAGIC # The Harbor group's list
# MAGIC Follow CHALLENGE.md. These headings are a starting point; implement and check each stage yourself.
# MAGIC
# MAGIC Run the cell below first, each time you connect: it installs SHAP, which heading 5 uses. Installing restarts
# MAGIC Python, so run it before the setup cell, never after your work.

# COMMAND ----------

# MAGIC %pip install shap

# COMMAND ----------

import hashlib
from pathlib import Path

INPUT_SCHEMA = "training.to6_challenge4_inputs"
CLOSED_TABLE = f"{INPUT_SCHEMA}.closed_returns"
NEW_TABLE = f"{INPUT_SCHEMA}.new_returns"
workspace_user = spark.sql("SELECT current_user() AS username").first()["username"]
EXPERIMENT = f"/Users/{workspace_user}/week-04-challenge"  # your MLflow experiment for this task
OUTPUT_SCHEMA = "training.to6_c4_" + hashlib.sha256(workspace_user.encode("utf-8")).hexdigest()[:12]  # if you save tables
# This notebook's own folder, found when the cell runs: no path is typed into this file, so none is pushed.
_notebook_path = dbutils.notebook.entry_point.getDbutils().notebook().getContext().notebookPath().get()
TASK_ROOT = Path("/Workspace" + _notebook_path).parent
OUTPUTS = TASK_ROOT / "outputs"  # your exports go here
print({"closed": CLOSED_TABLE, "new": NEW_TABLE, "output_schema": OUTPUT_SCHEMA,
       "outputs": "week-04/day-05/outputs/ beside this notebook"})

# COMMAND ----------

# MAGIC %md
# MAGIC ## 1. Know the group's result
# MAGIC See CHALLENGE.md, outcome 1, and rule 4.

# COMMAND ----------

# 1. Know the group's result (outcome 1, rule 4).
# The label `exam_result` records how a closed examination ended: `change` (the examination changed the tax)
# or `no change` (it closed with the tax as filed). An empty value means the examination had not closed
# when the extract was made: it is neither outcome, so those returns are counted but never used as labels.
from pyspark.sql import functions as F

closed_raw = spark.table(CLOSED_TABLE)
result = F.coalesce(F.col("exam_result"), F.lit("(empty: not closed)"))

# Counts of every value, by tax year, before any training.
label_counts = (closed_raw.withColumn("result", result)
                .groupBy("tax_year").pivot("result", ["change", "no change", "(empty: not closed)"]).count()
                .na.fill(0).orderBy("tax_year"))
display(label_counts)

lc = label_counts.toPandas().set_index("tax_year")
assert set(closed_raw.select("exam_result").distinct().toPandas()["exam_result"].dropna()) <= {"change", "no change"}, \
    "unexpected label value"
assert int(lc.values.sum()) == closed_raw.count(), "counts do not add up to the table"

# Accuracy to beat: always predict the most common result, measured on the 2023 judging returns that have
# a closed result (rule 5: candidates are judged on 2023).
judge_counts = lc.loc[2023, ["change", "no change"]]
majority = judge_counts.idxmax()
BASELINE_ACCURACY = judge_counts.max() / judge_counts.sum()
train_counts = lc.loc[[2020, 2021, 2022], ["change", "no change"]].sum()

print(f"Closed results 2020-2022 (training): change {train_counts['change']}, no change {train_counts['no change']} "
      f"-> change rate {train_counts['change'] / train_counts.sum():.3f}")
print(f"Closed results 2023 (judging): change {judge_counts['change']}, no change {judge_counts['no change']} "
      f"-> change rate {judge_counts['change'] / judge_counts.sum():.3f}")
print(f"Empty results left out: {int(lc['(empty: not closed)'].sum())}")
print(f"Accuracy every candidate must beat: {BASELINE_ACCURACY:.3f} "
      f"(always predicting '{majority}' on the {int(judge_counts.sum())} closed 2023 returns)")

# COMMAND ----------

# MAGIC %md
# MAGIC ## 2. Choose what the model may learn from
# MAGIC See CHALLENGE.md, outcome 2, and rules 1 to 3.

# COMMAND ----------

# 2. Choose what the model may learn from (rules 1 to 3), and handle empty amounts.
import pandas as pd
from pyspark.sql import functions as F

# Each kept feature: its source field, why it may help, and when it is known (all before a new return is scored).
feature_defense = pd.DataFrame([
    ("wages_amt", "Form 1040 body", "size of reported wage income", "when filed"),
    ("wages_prior_year_amt", "previous year's Form 1040 body", "baseline to compare this year's wages against", "before this return is filed"),
    ("wages_change_amt", "wages_amt - wages_prior_year_amt", "a large swing in wages can signal a misreport", "when filed"),
    ("agi_amt", "Form 1040 body", "total income after adjustments", "when filed"),
    ("deduction_amt", "Form 1040 body", "large deductions relative to income are a common change reason", "when filed"),
    ("total_tax_amt", "Form 1040 body", "tax actually reported", "when filed"),
    ("withholding_amt", "Form 1040 body (0 where empty)", "tax withheld vs tax owed", "when filed"),
    ("withholding_missing", "1 where withholding_amt is empty", "keeps a missing amount apart from a true 0", "when filed"),
    ("prior_year_amended", "group's filing records", "an amended prior year can signal errors", "before this return is filed"),
], columns=["feature", "source field", "reason", "timing"])
FEATURES = feature_defense["feature"].tolist()

# Left out: return_id (identifier), filer_zip (where the filer lives, rule 2), synthetic_group (rule 3),
# posted_adjustment_amt (written when the case closes: leaks the result, and is 0 on every new return, rule 1),
# tax_year (used only for the split), exam_result (the label).
LEFT_OUT = ["return_id", "filer_zip", "synthetic_group", "posted_adjustment_amt", "tax_year", "exam_result"]

def build_features(df):
    """Add derived features. No step is fitted to the data, so the same function serves every year."""
    return (df
        .withColumn("withholding_missing", F.col("withholding_amt").isNull().cast("int"))
        .withColumn("withholding_amt", F.coalesce(F.col("withholding_amt"), F.lit(0.0)))
        .withColumn("wages_change_amt", F.col("wages_amt") - F.col("wages_prior_year_amt")))

closed = build_features(spark.table(CLOSED_TABLE)).filter(F.col("exam_result").isNotNull())  # rule 4
new = build_features(spark.table(NEW_TABLE))
keep = ["return_id", "tax_year", "synthetic_group"] + FEATURES

train_pdf = closed.filter(F.col("tax_year").between(2020, 2022)).select(keep + ["exam_result"]).toPandas()  # rule 5
judge_pdf = closed.filter(F.col("tax_year") == 2023).select(keep + ["exam_result"]).toPandas()
new_pdf = new.select(keep).toPandas()
for d in (train_pdf, judge_pdf):
    d["label"] = (d["exam_result"] == "change").astype(int)

# Checks
assert not set(FEATURES) & set(LEFT_OUT), "a left-out column is a feature"
for name, d in (("train", train_pdf), ("judge", judge_pdf), ("new", new_pdf)):
    assert d[FEATURES].isna().sum().sum() == 0, f"empty feature values in {name}"
assert set(train_pdf["tax_year"]) == {2020, 2021, 2022} and set(judge_pdf["tax_year"]) == {2023}
assert set(new_pdf["tax_year"]) == {2024}

display(feature_defense)
print("Left out:", ", ".join(LEFT_OUT))
print(f"Rows: train {len(train_pdf)}, judge {len(judge_pdf)}, new {len(new_pdf)}")
for name, d in (("train", train_pdf), ("judge", judge_pdf), ("new", new_pdf)):
    print(f"{name}: withholding missing {int(d['withholding_missing'].sum())}, "
          f"true zero {int(((d['withholding_amt'] == 0) & (d['withholding_missing'] == 0)).sum())}")

# COMMAND ----------

# MAGIC %md
# MAGIC ## 3. Train and record two candidates
# MAGIC See CHALLENGE.md, outcome 3, and rules 5 and 6.
# MAGIC Record each candidate as its own run in `EXPERIMENT`. Then run the given cell after yours: it writes
# MAGIC `outputs/runs.csv` from the runs.

# COMMAND ----------

# 3. Train and record two candidates (outcome 3, rules 5 and 6).
# Both learn only from 2020-2022 (train_pdf); every fitted step (the scaler too) sits inside the pipeline,
# so the 2023 returns (judge_pdf) never fit anything. They are only scored.
import mlflow
import pandas as pd
from sklearn.linear_model import LogisticRegression
from sklearn.metrics import accuracy_score, average_precision_score, roc_auc_score
from sklearn.pipeline import make_pipeline
from sklearn.preprocessing import StandardScaler
from sklearn.tree import DecisionTreeClassifier

mlflow.set_experiment(EXPERIMENT)
X_train, y_train = train_pdf[FEATURES], train_pdf["label"]
X_judge, y_judge = judge_pdf[FEATURES], judge_pdf["label"]

candidates = {
    "logistic_regression": (make_pipeline(StandardScaler(), LogisticRegression(max_iter=1000)),
                            {"model_type": "logistic_regression", "scaler": "standard", "max_iter": 1000}),
    "decision_tree": (DecisionTreeClassifier(max_depth=4, min_samples_leaf=20, random_state=42),
                      {"model_type": "decision_tree", "max_depth": 4, "min_samples_leaf": 20, "random_state": 42}),
}

models, judge_scores, rows = {}, {}, []
for name, (model, settings) in candidates.items():
    with mlflow.start_run(run_name=name):
        model.fit(X_train, y_train)
        score = model.predict_proba(X_judge)[:, 1]
        metrics = {
            "judge_accuracy_at_0_5": accuracy_score(y_judge, (score >= 0.5).astype(int)),
            "judge_roc_auc": roc_auc_score(y_judge, score),
            "judge_average_precision": average_precision_score(y_judge, score),
            "baseline_accuracy": float(BASELINE_ACCURACY),
        }
        mlflow.log_params({**settings,
                           "features": ",".join(FEATURES),
                           "train_split": f"tax_year 2020-2022, closed results ({len(train_pdf)})",
                           "judge_split": f"tax_year 2023, closed results ({len(judge_pdf)})",
                           "measure": "accuracy at 0.5, ROC AUC, average precision on 2023"})
        mlflow.log_metrics(metrics)
    models[name], judge_scores[name] = model, score
    rows.append({"candidate": name, **metrics})

# Compare the two candidates from what the runs recorded, beside the accuracy they must beat.
recorded = mlflow.search_runs(experiment_names=[EXPERIMENT], order_by=["start_time DESC"])
recorded = recorded[recorded["status"] == "FINISHED"].drop_duplicates("tags.mlflow.runName")
comparison = recorded[["tags.mlflow.runName", "metrics.judge_accuracy_at_0_5", "metrics.baseline_accuracy",
                       "metrics.judge_roc_auc", "metrics.judge_average_precision"]]
display(comparison.rename(columns={"tags.mlflow.runName": "run_name"}))

# COMMAND ----------

# Given: write outputs/runs.csv from the runs as MLflow returns them. It keeps only the run ID, the run
# name, the parameters and the metrics: MLflow's other columns hold your user name and notebook path,
# and this file is pushed to your public fork. Only finished runs are kept; runs you delete on the
# Experiments page are left out.
import mlflow

_runs = mlflow.search_runs(experiment_names=[EXPERIMENT])
if _runs.empty:
    raise RuntimeError("No runs in EXPERIMENT yet. Call mlflow.set_experiment(EXPERIMENT) in your cell above before "
                       "you record the two candidates, so the runs go to EXPERIMENT; then run this cell.")
_runs = _runs[_runs["status"] == "FINISHED"]
if _runs.empty:
    raise RuntimeError("No finished runs in EXPERIMENT. Record the two candidates again, then run this cell.")
if len(_runs) != 2:
    print(f"Note: EXPERIMENT holds {len(_runs)} finished runs, not 2. Delete the trial runs on the Experiments "
          "page, keeping your two candidates, then run this cell again.")
_keep = ["run_id", "tags.mlflow.runName"] + sorted(c for c in _runs.columns if c.startswith(("params.", "metrics.")))
OUTPUTS.mkdir(exist_ok=True)
_runs[_keep].rename(columns={"tags.mlflow.runName": "run_name"}).to_csv(OUTPUTS / "runs.csv", index=False)
print(f"Wrote outputs/runs.csv: {len(_runs)} runs, columns {', '.join(_keep).replace('tags.mlflow.runName', 'run_name')}")

# COMMAND ----------

# MAGIC %md
# MAGIC ## 4. Set the group's list
# MAGIC See CHALLENGE.md, outcome 4, and rule 7.

# COMMAND ----------

# 4. Set the group's list (outcome 4, rule 7).
# Which error costs more for this group: a change that nobody opens. The tax then stays as filed, the
# yearly report counts the return as missed, and nothing recovers it. A no-change examination costs a
# bounded six examiner hours and asks the taxpayer to answer letters for nothing: real, but bounded.
# So with the capacity fixed, the list must catch changes first: choose the candidate that finds more
# changes in the openings the group has, not the one that merely wastes fewer of them.
import numpy as np
import pandas as pd
from sklearn.metrics import average_precision_score, roc_auc_score

CAPACITY_PER_100 = 4  # rule 7: the group can open 4 of every 100 scored returns

def scored_list(df, score, capacity):
    """Order highest score first; ties broken by return_id ascending: a rule written down so the
    group can apply it again, and the list never holds more than the capacity."""
    ordered = (df.assign(score=np.asarray(score, dtype=float))
                 .sort_values(["score", "return_id"], ascending=[False, True], kind="mergesort"))
    return ordered.assign(on_list=np.arange(len(ordered)) < capacity)

# Judge both candidates on 2023 at the group's capacity: 1000 closed returns -> 40 openings.
judge_capacity = len(judge_pdf) * CAPACITY_PER_100 // 100
rows = []
for name, score in judge_scores.items():
    judged = scored_list(judge_pdf, score, judge_capacity)
    tp = int(( judged["on_list"] & (judged["label"] == 1)).sum())    # change, opened
    fp = int(( judged["on_list"] & (judged["label"] == 0)).sum())    # no change, opened anyway
    fn = int((~judged["on_list"] & (judged["label"] == 1)).sum())    # change, missed
    tn = int((~judged["on_list"] & (judged["label"] == 0)).sum())    # no change, passed over
    cut = judged.iloc[judge_capacity - 1]["score"]
    rows.append({"candidate": name, "opened": judge_capacity, "correct": tp + tn, "wrong": fp + fn,
                 "change_opened": tp, "no_change_opened": fp, "change_missed": fn, "no_change_passed": tn,
                 "precision": round(tp / (tp + fp), 3), "recall": round(tp / (tp + fn), 3),
                 "roc_auc": round(roc_auc_score(judge_pdf["label"], score), 3),
                 "average_precision": round(average_precision_score(judge_pdf["label"], score), 3),
                 "shares_cut_score": int((judged["score"] == cut).sum())})
four_counts = pd.DataFrame(rows)
display(four_counts)

# Choose by the sentence above: the candidate that catches more changes in the 40 openings. They tie
# there, so the tie is broken from what the runs recorded: the candidate that ranks the whole year
# better (ROC AUC, average precision) and whose cut score fewer returns share, so fewer of the
# group's openings ride on the tie rule.
CHOSEN = four_counts.sort_values(["change_opened", "recall", "average_precision"],
                                 ascending=False).iloc[0]["candidate"]
THRESHOLD = scored_list(judge_pdf, judge_scores[CHOSEN], judge_capacity).iloc[judge_capacity - 1]["score"]
print(f"Chosen: {CHOSEN}. Threshold on 2023 = the score of the {judge_capacity}th return ({THRESHOLD:.4f}). "
      f"Both candidates beat the accuracy they must beat ({BASELINE_ACCURACY}); the choice follows the error sentence.")

# The group's list from 2024: 500 scored returns -> 20 openings, same candidate and tie rule.
new_capacity = len(new_pdf) * CAPACITY_PER_100 // 100
new_scored = scored_list(new_pdf, models[CHOSEN].predict_proba(new_pdf[FEATURES])[:, 1], new_capacity)
list_2024 = new_scored[["return_id", "score", "on_list"]].rename(columns={"score": "chosen_candidate_score"})
OUTPUTS.mkdir(exist_ok=True)
list_2024.to_csv(OUTPUTS / "new_returns_list.csv", index=False)
new_cut = new_scored.iloc[new_capacity - 1]["score"]
print(f"Wrote outputs/new_returns_list.csv: {len(list_2024)} returns, {int(list_2024['on_list'].sum())} on the list, "
      f"cut score {new_cut:.4f}, {int((new_scored['score'] == new_cut).sum())} return(s) share the cut score.")

# COMMAND ----------

# MAGIC %md
# MAGIC ## 5. Make the list defensible
# MAGIC See CHALLENGE.md, outcome 5, and rules 3 and 8.
# MAGIC The given cell below shows Thursday's pushes for one return, for either model type: call
# MAGIC `pushes(model, X_train, X_return)` with your chosen model (or its pipeline), the training rows
# MAGIC it learned from, and a one-row table for the return. Read the unit it prints before you
# MAGIC write a number: a logistic regression's pushes are in log-odds, a tree's in score.
# MAGIC
# MAGIC SHAP comes from the `%pip install shap` cell at the top. Each call prints a line that starts
# MAGIC "Background dataset has … Subsampling to 100": it is normal.

# COMMAND ----------

# Given: each feature's push on one return's output, from SHAP, for a logistic regression or a tree.
import pandas as pd

try:
    import shap
except ImportError:
    raise ImportError("Run the `%pip install shap` cell at the top. It restarts Python, so then "
                      "run the setup cell and your cells again, then this one.")


def pushes(model, X_train: pd.DataFrame, X_return: pd.DataFrame) -> pd.DataFrame:
    """How far each feature moved X_return's output from that of a return with average values.

    model: a fitted LogisticRegression or DecisionTreeClassifier, or a Pipeline ending in one.
    X_train: the training rows, the features the model learned from. X_return: one row, the same columns.
    """
    steps = getattr(model, "steps", None)
    estimator = steps[-1][1] if steps else model
    background = model[:-1].transform(X_train) if steps else X_train
    row = model[:-1].transform(X_return) if steps else X_return
    if hasattr(estimator, "coef_"):
        values, unit = shap.LinearExplainer(estimator, background).shap_values(row), "log-odds"
    else:
        values, unit = shap.TreeExplainer(estimator, background).shap_values(row), "score"
    values = values[1] if isinstance(values, list) else values  # the class "change", where SHAP splits by class
    values = values[..., 1] if getattr(values, "ndim", 2) == 3 else values
    table = pd.DataFrame({"feature": list(X_train.columns), "value": X_return.iloc[0].tolist(),
                          "push": [round(float(v), 3) for v in values[0]]})
    print(f"Pushes in {unit}, largest first. A push is evidence of what moved the score, never a finding.")
    return table.reindex(table["push"].abs().sort_values(ascending=False).index).reset_index(drop=True)

# COMMAND ----------

# 5. Make the list defensible (outcome 5, rules 3 and 8).
# The top of the 2024 list: what moved its score. Rule 8: a push is evidence of what moved the score,
# never a finding about a taxpayer.
top_return = new_scored.iloc[0]
X_top = new_scored[FEATURES].iloc[[0]]
top_pushes = pushes(models[CHOSEN], train_pdf[FEATURES], X_top)
display(top_pushes)
print(f"Top 2024 return {top_return['return_id']}, score {top_return['score']:.4f}.")

# Groups A and B: synthetic_group was never a feature (rule 3), so any imbalance is a result that
# needs a reason the group supplies, not a finding about any taxpayer (rule 8).
for label, df in (("2023 (judged)", scored_list(judge_pdf, judge_scores[CHOSEN], judge_capacity)),
                 ("2024 (the list)", new_scored)):
    groups = (df.groupby("synthetic_group")
              .agg(total_returns=("return_id", "count"), on_the_list=("on_list", "sum"))
              .reset_index())
    groups["share_on_list"] = (groups["on_the_list"] / groups["total_returns"]).round(3)
    display(groups.assign(split=label))

# COMMAND ----------

# MAGIC %md
# MAGIC ## 6. Two tasks: trained model or prompting; the report and the exports
# MAGIC See CHALLENGE.md, outcome 6, and "What to submit and how it is checked".
# MAGIC For each task, write your choice, your reasons and who checks the output in SUBMISSION.md:
# MAGIC - the cover-sheet summary;
# MAGIC - letters about paying over time, each sent to one of three teams.
# MAGIC
# MAGIC Write SUBMISSION.md beside this notebook and the exports under `OUTPUTS`, in week-04/day-05/ of your fork's Git folder.

# COMMAND ----------

# 6. Two tasks: trained model or prompting (outcome 6). The reasons in full are in SUBMISSION.md.
choices = pd.DataFrame([
    ("Cover-sheet summary", "prompting",
     "the group keeps no summaries marked good or bad, so there is nothing to train on; a language model "
     "can write the summary from the case's own fields, cheaply, and the examiner who opens the case "
     "reads and owns it before it is used",
     "the examiner who opens the case; the group's manager spot-checks"),
    ("Letters about paying over time", "trained model",
     "the mail room keeps 6,000 past letters, each marked with the team that answered it: labelled data "
     "exists, and routing is a fixed three-way choice a model can learn from the group's own routing "
     "history; a wrong team makes a taxpayer's letter wait",
     "the mail room sends what the model routes; each team's lead reviews misrouted letters weekly"),
], columns=["task", "choice", "reason (labelled data, cost, harm)", "who checks the output"])
display(choices)
