---
name: ds-analysis-notebook
description: "How to write an analysis notebook that tells a story - four fixed sections, context-rich markdown, commented human-readable code, presentation-ready figures, checkpoint cells at the plan's decision points, and placeholders for numbers in the text. Use when creating, editing or reviewing an analysis notebook from an approved plan."
---

# Analysis notebook: a story, not a list of answers

The reader is a colleague or a business stakeholder who didn't ask the questions and doesn't
use AI. Reading the notebook top to bottom, they should understand **why** we looked, **what**
we found, **what it means**, and **how sure** we are, without reading the code. The plan's
business questions decide *what* the story covers; they are not the story's headings.

## Fixed structure

0. **Title and introduction** (markdown, before section 1):
   - *Why this notebook*: the business situation and the decision it supports (3–6 sentences).
   - *What you'll find*: the storyline in 3–5 short bullets, written as a narrative.
   - *Key findings*: 3–5 bullets, numbers as placeholders (below). Written last, placed first.
1. `## 1. Imports & Config`: paths, constants with a comment on each, figure style (**ds-figures**).
2. `## 2. Helper functions`: small functions with a docstring and comments, `save_figure`.
3. `## 3. Data loading and Preprocessing`: markdown first explains sources, population and
   definitions and *why* each filter exists; code with sanity asserts after every load, filter
   and join; a short markdown recap of what we now have.
4. `## 4. Analysis`: the story. Subsections with **descriptive headings** that follow the
   storyline (e.g. `### 4.2 Young members leave most often`), not "Q1", "Q2".
   Each subsection follows the same rhythm:
   - **Intro** (markdown, 2–5 sentences): why this step, what we look at and how.
   - **Code**: commented, aggregates only.
   - **Figure**: at least one per business question. Choose the chart type with the chooser in
     **ds-figures** (the plan names it) and start from its example in `chart-guide.md`.
   - **Checkpoint** (only at a decision point in the plan): a cell tagged `checkpoint` that
     applies the plan's decision rule and prints the outcome (**ds-data-rules**).
   - **Interpretation** (markdown, 2–6 sentences): what we see (numbers as placeholders), what it
     means for the business, and how it leads to the next step. Write the version for the
     outcome that came out, as the plan describes it.
   - Add `<!-- plan: Q2 -->` at the top of the intro: invisible when rendered, but it lets the
     reviewer check that every plan question is covered.
   - The last subsection is **Conclusions and next steps**: the story in one paragraph,
     implications or recommendations, caveats and limitations, open questions.
   - Steps of branches that weren't taken are not built. One sentence where the story turns says
     why: "Because the gap between age groups stays below the agreed 5 pp, we look at tenure instead."

## Markdown rules

- Plain language for a business-literate reader. Explain terms the first time ("stint: one
  uninterrupted membership period").
- Short paragraphs: 2–6 sentences. No walls of text, and don't narrate what the code does.
- **Numbers in the text are placeholders** that the user fills in after running the notebook:
  `{{churn rate of the 18-25 group, %}}`. Say exactly which number and unit. Never write a
  number into the text yourself, not even one from a checkpoint, and never estimate one.
  Constants and thresholds from the plan (e.g. "5 pp") may be written out.
- Be honest about uncertainty: small groups, data issues, correlation vs. causation.

## Code rules: readable for a colleague, still efficient

- **A comment above every logical block** that explains *why* (the intent), not what the syntax does.
- **Names in full words**: `members_per_sector`, not `mps`; no single letters except `i` in loops.
- **Short pieces**: a cell does one thing (≤ ~30 lines); a function does one job (≤ ~25 lines,
  one-line docstring). Break long method chains into named intermediate steps (max ~4 chained calls).
- **No magic numbers**: every threshold, date and path is a constant in section 1 with a comment.
- **Efficient where it matters**: aggregate in DuckDB/SQL or vectorised pandas; load only the
  columns you need; no Python loops or `apply` over large tables; don't copy big DataFrames.
- **Asserts as sanity checks**, with a message that states the expectation in words and never
  shows data values: `assert not members.duplicated(["member_id", "snapshot_date"]).any(), "expected one row per member per month"`.
- **Display only aggregates**; never `df.head()` or `print(df)` of member rows.
- Standalone: no project modules or test files; third-party packages are fine.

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

## How to build it (implementer)

Build **iteratively, one decision point at a time**, following the plan's decision tree (the
loop is in the **ds-notebook-implementer** agent):
1. Draft `../../tickets/<KEY>/private/scratch/<nb>.py`: introduction, sections 1–3, and section 4
   up to and including the first checkpoint. Convert, run privately, fix errors until it runs
   with all asserts passing (**ds-data-rules**).
2. Read the checkpoint readout, report the outcome to the user and wait for their OK.
3. Add the steps of the confirmed branch, up to the next checkpoint (or the conclusions), with
   `--update`, and run again. Repeat.
4. At the end: write the conclusions and key findings for the path taken, with placeholders, check
   every figure against **ds-figures**, and delete the scratch file.
