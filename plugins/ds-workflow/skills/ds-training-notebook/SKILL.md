---
name: ds-training-notebook
description: Structure, story and evaluation conventions for model training notebooks - same four sections as analysis notebooks, with time-based splits, baselines, per-period metrics at the actionable list size, variant comparison and model explanations. Use when creating, editing or reviewing a training notebook from an approved plan.
---

# Training notebook

Start from `assets/training_template.py` (jupytext percent format, next to this file).
All rules of **ds-analysis-notebook** apply (standalone, four sections, Q-driven section 4,
minimal markdown, asserts, RESULTS). Below is what is specific to training.

## Section 4 layout

- `### 4.1 Model training` — the only subsection that is not a business question: fit each
  variant from the plan. Record settings in `RESULTS["model_config"]` (algorithm, key params,
  feature count per variant, seed, train/valid periods, best iteration).
- `### 4.k Qk: ...` — one per plan question, typically:
  performance vs. baselines → variant choice → drivers / who is flagged.
- `### 4.n Answers to the business questions`.

## Evaluation rules

- **Split by time** with a gap ≥ label horizon; assert that train ends before validation starts
  and that no entity-period appears in both. Drop censored periods (label not yet observable).
- **Score like production**: one row per entity per evaluation period.
- **Metric = the decision**: precision / recall / lift at the plan's list size, **per period**,
  plus PR-AUC; report the minimum over periods next to the mean.
- **Always compare** against random, the plan's simple baselines, and the previous model.
  A model that doesn't beat the best simple baseline in most periods is "not ready" — say so.
- **Variants change one thing.** Same split, periods and list size for all variants.
  Differences smaller than period-to-period variation are not differences.
- **Imbalance**: class weights or ranking metrics; if negatives are downsampled for speed,
  evaluate on the original distribution. Reweighted probabilities aren't calibrated.
- **Early stopping / tuning** only on the validation periods, never on the holdout.
- **Explanations** as aggregates: mean |SHAP| per feature (global), and for the top list a
  per-segment profile (n, mean of key features vs. overall). Describe associations, not causes.

## Asserts specific to training

```python
assert train[PERIOD].max() < valid[PERIOD].min(), "time leakage between splits"
assert not set(map(tuple, train[[ENTITY, PERIOD]].values)) & set(map(tuple, valid[[ENTITY, PERIOD]].values))
assert valid[TARGET].sum() >= 50, "too few positives in validation for stable metrics"
assert set(FEATURES).isdisjoint({TARGET, ENTITY, PERIOD}), "id/target leaked into features"
```

## RESULTS to produce

`split`, `model_config`, `q*_metrics_per_period` (variant × period with `n`), `q*_summary`
(per variant: mean/min lift, recall, periods won), `q*_importance` (feature + mean_abs_shap),
`q*_segments` (segment, n, drivers). These feed the review and the deck builder.
