# ds-training-plan: plan template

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
runs_on: local         # local | sagemaker (from the brief: where the data is reachable)
min_group_size: 10
---
# <Title>

## Business case
<1-2 sentences: who uses the predictions and how, pointing to the brief>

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

**Length:** the plan is read at every build step, so don't repeat the brief: refer to it
(`brief: Q1`, `brief: scope`) instead of restating context, definitions or reasons. Steps are
bullets, not prose. Leave out a line or section that has nothing to add; no "n/a".
