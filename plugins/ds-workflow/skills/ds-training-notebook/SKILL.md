---
name: ds-training-notebook
description: "How to write a model training notebook that tells a story - same structure and writing rules as analysis notebooks, plus time-based splits, baselines, per-period metrics at the actionable list size, variant comparison and explanations. Use when creating, editing or reviewing a training notebook from an approved plan."
---

# Training notebook: the story of a model

Everything in **ds-analysis-notebook** applies: the introduction with key findings, the four
sections, descriptive story headings in section 4, intro → code → figure → interpretation per
step, the markdown and code rules, placeholders for numbers in the text, checkpoint cells at the
plan's decision points, the iterative build, and the commands from **ds-data-rules**. This skill adds what is specific to models.

## The storyline in section 4

A typical arc (adapt the headings to the case):

1. **How the model will be used**: who acts on the predictions, how often, on how large a list.
   This explains the metric.
2. **What we predict and how we test it**: target, population, the time-based split, and why.
3. **The bar to beat**: random and simple rules the business already uses (baselines).
4. **Does the model beat it, every month?** Metrics per period at the actionable list size.
5. **Which variant to use**: e.g. all features vs. without consent-dependent ones.
6. **Who the model flags, and why**: drivers and profiles of the top of the list, as aggregates.
7. **Conclusions and next steps**: is it good enough to use, the risks, what to do next.

Each step gets at least one figure per **ds-figures**. The chart guide has the model charts: lift
per period vs. baselines, cumulative gains, calibration, and sorted bars of mean |SHAP|.

## Evaluation rules

- **Split by time** with a gap of at least the label horizon. Never a random split on
  time-ordered data. Drop periods where the label can't be known yet (censoring).
- **Score like production**: one row per entity per evaluation period.
- **The metric matches the decision**: precision, recall and lift at the plan's list size, **per
  period**, plus PR-AUC. Show the worst period next to the average.
- **Always compare** with random, the plan's simple baselines and the previous model. If the model
  doesn't clearly beat the best simple baseline in most periods, say so plainly.
- **Variants change one thing**, on the same split, periods and list size. Differences smaller
  than the month-to-month variation are not differences.
- **Imbalance**: class weights or ranking metrics; evaluate on the real distribution.
- **Tuning only on validation periods**, never on the holdout.
- **Explanations as aggregates**: mean |SHAP| per feature; profiles of the top list vs. everyone
  else with n per group. Describe associations, not causes.

## Sanity asserts specific to training

```python
# Training data must end before the evaluation period starts, or results are too optimistic
assert train["snapshot_date"].max() < valid["snapshot_date"].min(), "training and evaluation periods overlap"

# The target and identifiers must never be used as features
assert set(FEATURES).isdisjoint({TARGET, MEMBER_KEY, SNAPSHOT_DATE}), "target or identifier among the features"

# Too few positives make the metrics unstable
assert valid[TARGET].sum() >= 50, "fewer than 50 positives in the evaluation period"
```

## Readable model code

```python
# Precision, recall and lift when the team contacts the top LIST_SIZE_PCT % of members
def metrics_at_list_size(actual, score, list_size_pct):
    """Share of real churners in the top of the list, share of all churners caught, and lift."""
    list_length = max(1, round(len(actual) * list_size_pct / 100))
    top_of_list = score.sort_values(ascending=False).index[:list_length]
    churners_on_list = actual.loc[top_of_list].sum()
    precision = churners_on_list / list_length
    recall = churners_on_list / max(1, actual.sum())
    lift = precision / actual.mean() if actual.mean() > 0 else float("nan")
    return {"precision": precision, "recall": recall, "lift": lift}
```

Model settings (algorithm, key parameters, seed, feature count per variant, train and
validation periods) are constants in section 1, and a short markdown table in section 4 states
them for the reader.

## Checkpoints for model decisions

Typical checkpoint cells print, per evaluation period, the primary metric for each variant and
the best baseline, the rule, and the outcome:
```python
# %% tags=["checkpoint"]
# Checkpoint D1: does the best variant beat the best baseline by D1_MIN_LIFT in enough periods?
periods_won = (lift_per_period["best_variant"] - lift_per_period["best_baseline"] >= D1_MIN_LIFT).sum()
outcome = "A" if periods_won >= D1_MIN_PERIODS else "B"
print(f"CHECKPOINT D1 | outcome: {outcome}")
print(f"rule: beats best baseline by >= {D1_MIN_LIFT} lift in >= {D1_MIN_PERIODS} periods -> A, else B")
print(lift_per_period.round(2).to_string())   # one row per period: metrics only, no members
print(f"positives in the smallest period: {positives_per_period.min()}")
```
A table of metrics per period is an aggregate; printing it is fine. Never print scores or rows
per member.
