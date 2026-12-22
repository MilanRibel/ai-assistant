# ds-analysis-plan: plan template

## Template

```markdown
---
type: analysis
status: draft          # draft -> approved -> in-progress -> implemented -> (changes-requested -> implemented)* -> reviewed -> mr-open -> presented
title: <short title>
language: nl | en
context: tickets/<KEY>/brief.md
owner: <name>
created: <YYYY-MM-DD>
notebook: notebooks/<name>.ipynb
runs_on: local         # local | sagemaker (from the brief: where the data is reachable)
min_group_size: 10
---
# <Title>

## Business case
<1-2 sentences, pointing to the brief; the full context stays there>

## Business questions
- Q1: <question> — hypothesis: <...> — decided by D1
- Q2: ...

## Decision tree
Agreed with the user before seeing data. The implementer builds up to each decision point,
reads its checkpoint, reports the outcome and waits for the user's OK before following a branch.

- **D1** (after step 4, answers Q1): <metric, exactly>
  - A: <rule> → steps 5a, 6a, then D2
  - B: <rule> → step 5b, then conclusions
  - Inconclusive: <when> → stop and ask the user
- **D2** (after step 6a, only if D1 = A): ...

## Config (constants in section 1)
| Constant | Value | Why |
|---|---|---|
| DATA_PATH | <path> | <...> |
| PERIOD_START / PERIOD_END | <dates> | <...> |
| MIN_GROUP_SIZE | 10 | privacy and stable rates |
| D1_THRESHOLD_PP | 5.0 | <reason from the brief> |

## Data
| Dataframe | Source | Grain (one row per) | Columns | Filters (and why) | Expected size |
|---|---|---|---|---|---|
| members | <table/path> | member × month | member_key, snapshot_date, age_band, churned | active on snapshot (brief: scope) | ~<n> rows |

Joins: <left> ⟕ <right> on <keys>; rows must stay the same (assert).
Definitions: <measure: formula in words, edge cases and how they're treated>.

## Helper functions (section 2)
- `rate_per_group(table, group_column, outcome_column)`: n and rate per group, small groups → "Other".
- `save_figure(fig, name)`: see ds-figures.
- <...>

## Steps
Section 3 (loading and preprocessing) and section 4 (the story), in build order. Each step:

### Step 1: Load members (section 3)
- Purpose: <...>
- Input → output: <source> → `members` (grain, columns)
- Operations: 1. <...> 2. <...>
- Asserts: <expectation in words, e.g. "one row per member per month">
- Markdown: <what the intro or recap explains>

### Step 4: Churn by age group (section 4.1, answers Q1)
- Purpose: <...>
- Input → output: `members` → `churn_by_age` (age_band, n, churn_rate)
- Operations: 1. <...> 2. <...>
- Asserts: <...>
- Figure: <chart type> — x: <...>, y: <...>, highlight: <...>, title: message per outcome
  (A: "<...>", B: "<...>"), footnote: source, period, n
- Checkpoint D1: prints the outcome, the rule, <which aggregates> and the smallest group size
- Markdown: intro <...>; interpretation per outcome (A: <...>, B: <...>) with placeholders for numbers

### Step 5a: <...> (only if D1 = A)
...

### Step 5b: <...> (only if D1 = B)
...

### Conclusions and next steps
- Per path through the tree: the message, the recommendation, caveats.

## Done when
- Every business question is answered on the path taken, with at least one figure
- Every decision point has a recorded outcome, confirmed by the user
- <extra acceptance criteria>

## Out of scope
- <...>

## Progress (filled in by the implementer)
| Decision | Outcome | Checkpoint summary | Confirmed by user on |
|---|---|---|---|
```

Number the branch steps with a letter per outcome (5a, 5b) so the path is easy to follow.
Put the steps of all branches in the plan, even though only one path gets built.

**Length:** the plan is read at every build step, so don't repeat the brief: refer to it
(`brief: Q1`, `brief: scope`) instead of restating context, definitions or reasons. Steps are
bullets, not prose. Leave out a line or section that has nothing to add; no "n/a".
