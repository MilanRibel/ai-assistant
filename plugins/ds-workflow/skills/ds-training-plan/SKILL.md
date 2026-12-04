---
name: ds-training-plan
description: Question bank and plan template for a model training notebook (classification or regression, including imbalanced and time-based problems). Use when planning a model, retraining, or a model comparison, writing a plans/*.plan.md with type training.
---

# Training plan

Interview with the **ds-interview** rules, then write `plans/<YYYY-MM-DD>-<slug>.plan.md`
using the template below. Then ask the user to review it (**ds-plannotator**).

## Question bank

Use and decision
- Who uses the predictions, how often, and what do they do with them (e.g. call the top 5%)?
  This decides the metric.
- How will the model be run in production (batch per month/quarter, on which population)?

Target
- Exact target definition and horizon; how are the labels built?
- Censoring: for which recent periods is the label not yet known?
- Exclusions (e.g. involuntary exits, deceased, minors)?
- Expected positive rate (imbalance)?

Data and split
- Unit and grain (one row per entity per snapshot?), time range.
- Split: train / validation (model and threshold choices) / holdout periods, with a gap of at
  least the label horizon. Never a random split on time-ordered data.
- Feature sets to compare (e.g. all features vs. without consent-restricted ones)?

Evaluation
- Primary metric tied to the use (precision/recall/lift at the actionable list size, MAE, …),
  reported per period. Secondary metrics.
- Baselines: random, 1–2 simple rules the business already uses, previous model if any.
- What result would make this "good enough to use"?

Model
- Preferred algorithm(s) or constraints (explainability, runtime, library)?
- Explanations needed (global drivers, segments of flagged entities)?
- Retraining cadence and what must be recorded per run.

## Plan template

```markdown
---
type: training
status: draft          # draft -> approved -> implemented -> reviewed -> mr-open -> presented
title: <short title>
owner: <name>
created: <YYYY-MM-DD>
notebook: notebooks/<slug>.py
---
# <Title>

## Business case
<who uses the predictions, how, and how often>

## Business questions
- Q1: Does the model beat the baselines on <metric> at <list size>, in every evaluation period?
- Q2: Which variant (<feature set A> vs <B>) should be used?
- Q3: What drives the predictions, and who is flagged?
- ...

## Target and population
- Target: <definition, horizon>; censoring: <excluded periods>
- Population: <inclusion / exclusion>; expected positive rate: <~x%>

## Data and split
- Sources / grain / time range
- Train: <periods>  | gap: <length> | Validation: <periods> | Holdout: <periods>

## Features and variants
- Variant A: <...>; Variant B: <...>

## Evaluation
- Primary: <metric @ list size, per period>; secondary: <...>
- Baselines: random, <rule 1>, <rule 2>, <previous model>
- Good enough when: <criterion>

## Model
- Algorithm(s), key settings, class imbalance handling, seed
- Explanations: <global importance, segments>

## Sanity checks (become asserts in section 3)
- no entity/time leakage between splits, label only 0/1, censored periods removed, ...

## Done when
- Every Q answered in section 4 with results in RESULTS (metrics per period and variant)

## Out of scope
- deployment, monitoring, ... (unless stated)
```
