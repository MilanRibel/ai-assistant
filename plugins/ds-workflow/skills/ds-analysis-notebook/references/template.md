# ds-analysis-notebook: notebook template

## Template

Write the draft as `tickets/<KEY>/private/scratch/<nb>.py` in jupytext percent format and follow the commands in
**ds-data-rules** to turn it into `notebooks/<nb>.ipynb`.

```python
# %% [markdown]
# # <Title that states the topic>
#
# **Why this notebook.** <Business situation, who needs what, and which decision this supports.>
#
# **What you'll find.**
# - <Storyline step 1, as a statement or a question in plain words>
# - <Storyline step 2>
# - <...>
#
# **Key findings.** *(written after the analysis)*
# - <Finding, with {{placeholders}} for its numbers>

# %% [markdown]
# ## 1. Imports & Config

# %%
from pathlib import Path

import matplotlib.pyplot as plt
import pandas as pd

# The repository root, found from wherever the notebook is run
PROJECT_ROOT = next(p for p in [Path.cwd(), *Path.cwd().parents] if (p / ".git").exists())

# Data and analysis window (from the plan)
DATA_PATH = PROJECT_ROOT / "<path to data>"
PERIOD_START, PERIOD_END = "<yyyy-mm-dd>", "<yyyy-mm-dd>"
MIN_GROUP_SIZE = 10   # smaller groups are merged into "Other" so no one can be singled out

# Decision rules agreed in the plan, before seeing the data
D1_THRESHOLD_PP = 5.0   # D1: a gap of at least 5 pp counts as a real difference (plan, decision tree)

# Figure style: see ds-figures (HIGHLIGHT, MUTED, rcParams, FIGURES_DIR)
...

# %% [markdown]
# ## 2. Helper functions

# %%
def rate_per_group(table, group_column, outcome_column):
    """Number of members and outcome rate per group; groups below MIN_GROUP_SIZE become 'Other'."""
    # Groups that are too small to show on their own are relabelled as 'Other'
    group_sizes = table[group_column].value_counts()
    small_groups = group_sizes[group_sizes < MIN_GROUP_SIZE].index
    labels = table[group_column].astype(str).where(~table[group_column].isin(small_groups), "Other")
    # Count members and the share with the outcome per (relabelled) group
    summary = table.groupby(labels)[outcome_column].agg(n="size", rate="mean").reset_index()
    # 'Other' itself can still be too small: then it is left out
    return summary[summary["n"] >= MIN_GROUP_SIZE]

# save_figure(...): see ds-figures

# %% [markdown]
# ## 3. Data loading and Preprocessing
#
# <Where the data comes from, which population we keep and why, key definitions.>

# %%
# Load only the columns the analysis needs
members = pd.read_parquet(DATA_PATH, columns=["<...>"])

# The data must have one row per member per month, otherwise counts are inflated
assert not members.duplicated(["<member key>", "<snapshot date>"]).any(), "expected one row per member per month"

# %%
# Keep the population defined in the plan: <reason>
members = members[members["<column>"] >= "<value>"]
assert len(members) > 0, "population filter removed every row: check the definition"

# %% [markdown]
# <Recap: what we work with from here on, in one or two sentences.>
#
# ## 4. Analysis
# ### 4.1 <Descriptive heading of the first story step>
#
# <!-- plan: Q1 -->
# <Why we look at this, what we compare and how.>

# %%
# <Intent of this block>
churn_by_age = rate_per_group(members, "age_band", "churned")

# %%
# Figure: see ds-figures (title = the message, labels, footnote with source and n)
...

# %% tags=["checkpoint"]
# Checkpoint D1: is churn in the highest age group at least D1_THRESHOLD_PP above the overall rate?
overall_rate = members["churned"].mean()
gap_pp = (churn_by_age["rate"].max() - overall_rate) * 100
outcome = "A" if gap_pp >= D1_THRESHOLD_PP else "B"
print(f"CHECKPOINT D1 | outcome: {outcome}")
print(f"rule: gap >= {D1_THRESHOLD_PP} pp -> A, else B")
print(f"gap: {gap_pp:.1f} pp | groups shown: {len(churn_by_age)} | smallest group: {churn_by_age['n'].min()}")

# %% [markdown]
# <What we see, with {{placeholders}} for the numbers. What it means. How it leads to the next step.>

# %% [markdown]
# ### 4.<n> Conclusions and next steps
#
# <The story in one paragraph.>
#
# **What this means.** <Implications or recommendations.>
#
# **Caveats.** <Data limits, small groups, correlation is not causation.>
```
