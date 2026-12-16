---
name: ds-analysis-plan
description: "Question bank and plan template for an analysis notebook - a detailed, step-by-step build spec with pre-agreed decision points (outcome A → these steps, outcome B → those steps), data specs, helpers, asserts, figures and checkpoints. Use when planning an analysis or writing tickets/<KEY>/plan.md with type analysis."
---

# Analysis plan: a build spec with a decision tree

Build the use-case brief `tickets/<KEY>/brief.md` (**ds-use-case-brief**) with the iterative
interview (**ds-interview**), using the question bank below to prepare the rounds. Only when the
brief's understanding is **confirmed** by the user, write `tickets/<KEY>/plan.md` with the
template below, and let the user review it (**ds-plannotator**). The plan turns the brief into an
approach; it never contradicts it.

**The test for a good plan:** someone who wasn't in the interview could build the notebook from
it without asking a single question. Every dataframe, column, filter, join, threshold, chart and
assert is named. Every decision point says what to build next for each outcome. It's as long as
it needs to be; no code, but precise enough that the code is obvious.

## Question bank (ask only what the repo, project.md and docs/ don't already answer)

Business case
- Who asked for this, and what decision or action will the answer feed?
- What would change if the answer is A vs. B? (If nothing changes, challenge the scope.)
- Who reads the result: the team, management, a presentation?

Questions, expectations and decisions
- Rephrase the request into business questions Q1..Qn, each answerable with a number, a
  comparison or a trend.
- Per question: what do you expect? What would surprise you?
- Per question: the decision rule (metric, outcomes with thresholds, inconclusive case, next
  step per outcome), see **ds-interview** 2b.

Story
- In what order does the story make sense for the reader? Usually: the situation → where it
  differs → why → what it means. How does the order change per outcome?
- Which figure carries each step? Pick the chart type with the chooser in **ds-figures**.

Data
- Sources (table or path), grain, time window, population (who's in and out, and why).
- Columns needed per source, join keys and join type, expected row counts.
- Definitions of key measures with edge cases; known data issues.
- Existing notebooks whose logic must be reused or matched (read their code with **ds-data-rules**).

Practical
- Language of the notebook and figures; minimum group size (default from `project.md`).
- Sensitive or consent-dependent fields that may not be used; what's out of scope.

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
min_group_size: 10
---
# <Title>

## Business case
<3-5 sentences: who needs what, what they will do with the answer, and what changes per outcome>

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
