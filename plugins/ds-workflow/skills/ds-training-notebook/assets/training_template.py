# ---
# jupyter:
#   jupytext:
#     formats: ipynb,py:percent
#   kernelspec:
#     display_name: Python 3
#     language: python
#     name: python3
# ---

# %% [markdown]
# # <Model title>
# **Business case:** <who uses the predictions, how, how often>
#
# - Q1: Does the model beat the baselines on <metric @ list size> in every evaluation period?
# - Q2: Which variant should be used: <A> or <B>?
# - Q3: What drives the predictions, and who is flagged?
#
# Plan: `plans/<date>-<slug>.plan.md`

# %% [markdown]
# ## 1. Imports & Config

# %%
import numpy as np
import pandas as pd
from sklearn.metrics import average_precision_score, roc_auc_score

DATA_PATH = "<path or s3 uri>"
ENTITY, PERIOD, TARGET = "<entity col>", "<snapshot col>", "<target col>"
TRAIN_END, GAP_END, VALID_END = "<yyyy-mm-dd>", "<yyyy-mm-dd>", "<yyyy-mm-dd>"   # gap >= label horizon
TOP_PCT = 5                  # actionable list size in %
MIN_GROUP = 10
SEED = 42
VARIANTS = {
    "all_features": None,                      # None = all feature columns
    "<variant_b>": ["<feature>", "<feature>"],
}
BASELINES = {"baseline_<rule>": "<column>"}    # higher value = higher risk (negate if needed)

RESULTS = {}

# %% [markdown]
# ## 2. Helper functions

# %%
def at_k(y: np.ndarray, score: np.ndarray, pct: float) -> dict:
    k = max(1, int(round(len(y) * pct / 100)))
    top = np.argsort(-score, kind="stable")[:k]
    prec, base = y[top].mean(), y.mean()
    return {"precision": prec, "recall": y[top].sum() / max(1, y.sum()), "lift": prec / base if base else np.nan}


def metrics_per_period(df: pd.DataFrame, score_col: str, name: str) -> pd.DataFrame:
    rows = []
    for p, g in df.groupby(PERIOD):
        y, s = g[TARGET].to_numpy(), g[score_col].to_numpy()
        r = {"variant": name, "period": str(p)[:10], "n": len(g), "base_rate": y.mean(), **at_k(y, s, TOP_PCT)}
        if 0 < y.sum() < len(y):
            r |= {"roc_auc": roc_auc_score(y, s), "pr_auc": average_precision_score(y, s)}
        rows.append(r)
    return pd.DataFrame(rows)

# %% [markdown]
# ## 3. Data loading and Preprocessing

# %%
df = pd.read_parquet(DATA_PATH)
assert not df.duplicated([ENTITY, PERIOD]).any(), "one row per entity per period expected"
assert df[TARGET].isin([0, 1]).all(), "binary target expected"

# %%
train = df[df[PERIOD] <= TRAIN_END].copy()
valid = df[(df[PERIOD] > GAP_END) & (df[PERIOD] <= VALID_END)].copy()
assert train[PERIOD].max() < valid[PERIOD].min(), "train must end before validation starts"
assert len(train) and len(valid), "empty split"
FEATURES = [c for c in df.columns if c not in (ENTITY, PERIOD, TARGET)]
RESULTS["split"] = {"train_rows": len(train), "valid_rows": len(valid),
                    "train_pos_rate": train[TARGET].mean(), "valid_pos_rate": valid[TARGET].mean()}

# %% [markdown]
# ## 4. Analysis
# ### 4.1 Model training

# %%
models = {}
for name, cols in VARIANTS.items():
    cols = cols or FEATURES
    model = ...  # e.g. CatBoostClassifier(random_seed=SEED, auto_class_weights="Balanced", ...)
    model.fit(train[cols], train[TARGET])
    valid[f"score_{name}"] = model.predict_proba(valid[cols])[:, 1]
    models[name] = (model, cols)

# %% [markdown]
# ### 4.2 Q1: Does the model beat the baselines in every period?

# %%
scores = {f"score_{n}": n for n in VARIANTS} | {c: n for n, c in BASELINES.items()}
valid["score_random"] = np.random.default_rng(SEED).random(len(valid))
scores["score_random"] = "random"
per_period = pd.concat([metrics_per_period(valid, c, n) for c, n in scores.items()], ignore_index=True)
RESULTS["q1_metrics_per_period"] = per_period
summary = per_period.groupby("variant").agg(n=("n", "sum"), mean_lift=("lift", "mean"), min_lift=("lift", "min"),
                                            mean_recall=("recall", "mean")).reset_index()
RESULTS["q1_summary"] = summary
summary

# %% [markdown]
# **Answer Q1:** <one line>

# %% [markdown]
# ### 4.3 Q2: Which variant should be used?

# %%
# compare variants on the same periods; differences smaller than period-to-period variation are not differences

# %% [markdown]
# **Answer Q2:** <one line>

# %% [markdown]
# ### 4.4 Q3: What drives the predictions, and who is flagged?

# %%
# global importance (mean |SHAP| per feature) on a sample, and driver profile of the top TOP_PCT %
# compared with everyone else, as aggregates with n per group

# %% [markdown]
# **Answer Q3:** <one line>

# %% [markdown]
# ### 4.5 Answers to the business questions
# | Question | Answer |
# |---|---|
# | Q1 | ... |
# | Q2 | ... |
# | Q3 | ... |
