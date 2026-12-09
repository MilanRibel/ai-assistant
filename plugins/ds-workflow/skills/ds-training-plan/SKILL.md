---
name: ds-training-plan
description: "Question bank and plan template for a model training notebook - a detailed build spec with use and decision, target, time-based split, metric at the list size, baselines, variants, and pre-agreed decision points (outcome A → these steps, outcome B → those). Use when planning a model, a retrain or a model comparison, writing tickets/<KEY>/plan.md with type training."
---

# Training plan: a build spec with a decision tree

Build the use-case brief `tickets/<KEY>/brief.md` (**ds-use-case-brief**) with the iterative
interview (**ds-interview**), using the question bank below to prepare the rounds. Only when the
brief's understanding is **confirmed** by the user, write `tickets/<KEY>/plan.md` with the
template below, and let the user review it (**ds-plannotator**). The plan never contradicts the brief.

The same bar as **ds-analysis-plan**: an implementer who wasn't in the interview can build the
notebook without asking anything. Every dataframe, feature set, split, parameter, metric,
chart, assert and decision point is spelled out. No code.

## Question bank

Use and decision
- Who uses the predictions, how often, and what do they do with them (e.g. call the top 5%)?
  This decides the metric and the list size.
- How will the model run in production (monthly or quarterly batch, which population)?
- What result makes it worth using, and what would make you stop?

Target
- Exact definition and horizon, with edge cases; how labels are built; which recent periods can't
  be labelled yet. Exclusions (e.g. involuntary exits); expected positive rate.

Data and split
- Sources, grain, time window, columns per feature group, join keys.
- Train / validation / holdout periods, with a gap of at least the horizon.
- Feature sets to compare (e.g. with and without consent-dependent features).

Model
- Algorithm(s) and why; starting parameters; what may be tuned and on which periods; seed.
- How class imbalance is handled.

Evaluation and decisions
- Primary metric at the list size, per period; secondary metrics.
- Baselines: random, 1–2 simple rules the business already uses, the previous model if any.
- Decision rules (**ds-interview** 2b), typically:
  - Does the model beat the best baseline by enough, in enough periods? A → continue with the
    variants; B → <try another feature set / stop and report>.
  - Which variant wins? A difference smaller than the month-to-month variation is no difference:
    what then (prefer the simpler or the consent-free one)?
  - Is the worst period acceptable?
- Which explanations does the business need (drivers, profiles of flagged members)?
- Language of the notebook and figures.

## Template

```markdown
---
type: training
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
<who uses the predictions, how, how often, on how large a list, and what changes per outcome>

## Business questions
- Q1: Does the model beat the baselines at <list size>, in every evaluation period? — decided by D1
- Q2: Which variant should be used? — decided by D2
- Q3: Who does the model flag, and why?

## Decision tree
Agreed with the user before training. The implementer builds up to each decision point, reads
its checkpoint, reports the outcome and waits for the user's OK before following a branch.

- **D1** (after step 6, Q1): lift at <list size> of the best variant vs. the best baseline, per period
  - A: ≥ <x> in at least <n> of <m> periods → steps 7a, 8a, then D2
  - B: otherwise → step 7b (<e.g. add feature group X, once>), then D1 again; if still B → conclusions "not good enough yet"
  - Inconclusive: fewer than <k> positives in a period → stop and ask the user
- **D2** (after step 8a, Q2): ...

## Config (constants in section 1)
| Constant | Value | Why |
|---|---|---|
| TARGET, HORIZON_MONTHS | <...> | <...> |
| LIST_SIZE_PCT | 5 | the team calls the top 5% |
| SEED | 42 | reproducible |
| D1_MIN_LIFT, D1_MIN_PERIODS | <...> | <reason from the brief> |

## Target and population
- Target: <definition, horizon, edge cases>; periods without a known label: <...>
- Population: <in / out and why>; expected positive rate: <~x%>

## Data and split
| Dataframe | Source | Grain | Columns / feature groups | Filters (and why) |
|---|---|---|---|---|

- Train: <periods> | gap: <length> | Validation: <periods> | Holdout: <periods>

## Model, variants and baselines
- Algorithm and starting parameters: <...>; tuning: <what, on validation periods only>
- Variant A: <feature set>; Variant B: <feature set> (one difference only)
- Baselines: random, <rule, exactly>, <previous model>

## Helper functions (section 2)
- `metrics_at_list_size(actual, score, list_size_pct)`: precision, recall, lift.
- <...>

## Steps
Same format as in **ds-analysis-plan**: per step the purpose, input → output, operations,
asserts, figure, checkpoint and markdown (with an interpretation per outcome). Branch steps
carry the outcome letter (7a, 7b) and "only if D1 = A".

## Done when
- Every business question is answered on the path taken, with at least one figure
- Every decision point has a recorded outcome, confirmed by the user

## Out of scope
- deployment and monitoring, unless stated

## Progress (filled in by the implementer)
| Decision | Outcome | Checkpoint summary | Confirmed by user on |
|---|---|---|---|
```
