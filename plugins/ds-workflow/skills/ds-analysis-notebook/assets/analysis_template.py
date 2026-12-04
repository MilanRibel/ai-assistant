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
# # <Title>
# **Business case:** <one or two sentences from the plan>
#
# - Q1: <question>
# - Q2: <question>
#
# Plan: `plans/<date>-<slug>.plan.md`

# %% [markdown]
# ## 1. Imports & Config

# %%
from pathlib import Path

import numpy as np
import pandas as pd

DATA_PATH = Path("<path or s3 uri>")   # never commit data; point at the source
SNAPSHOT_FROM, SNAPSHOT_TO = "<yyyy-mm-dd>", "<yyyy-mm-dd>"
MIN_GROUP = 10                         # smallest group shown in any result
SEED = 42

RESULTS = {}                           # aggregates only; read by run_notebook.py

# %% [markdown]
# ## 2. Helper functions

# %%
def rate_by(df: pd.DataFrame, by: str | list[str], target: str) -> pd.DataFrame:
    """Size and mean of `target` per group, small groups folded into 'other'."""
    out = df.groupby(by, observed=True).agg(n=(target, "size"), rate=(target, "mean")).reset_index()
    small = out["n"] < MIN_GROUP
    if small.any() and isinstance(by, str):
        other = df[df[by].isin(out.loc[small, by])]
        out = pd.concat([out[~small], pd.DataFrame({by: ["other"], "n": [len(other)], "rate": [other[target].mean()]})])
    return out.reset_index(drop=True)

# %% [markdown]
# ## 3. Data loading and Preprocessing

# %%
df = pd.read_parquet(DATA_PATH)
n_raw = len(df)

assert n_raw > 0, "no rows loaded"
assert not df.duplicated(["<entity>", "<snapshot>"]).any(), "grain must be one row per <entity> per <snapshot>"

# %%
df = df[df["<column>"] >= "<filter>"]          # population filters from the plan
assert len(df) > 0.5 * n_raw, "filter removed more than half the rows - check the definition"

# %% [markdown]
# ## 4. Analysis
# ### 4.1 Q1: <question>

# %%
q1 = rate_by(df, "<group column>", "<target>")
RESULTS["q1_<short_name>"] = q1
q1

# %% [markdown]
# **Answer Q1:** <one line, filled in after running>

# %% [markdown]
# ### 4.2 Q2: <question>

# %%
q2 = ...
RESULTS["q2_<short_name>"] = q2
q2

# %% [markdown]
# **Answer Q2:** <one line>

# %% [markdown]
# ### 4.3 Answers to the business questions
# | Question | Answer |
# |---|---|
# | Q1 | ... |
# | Q2 | ... |
