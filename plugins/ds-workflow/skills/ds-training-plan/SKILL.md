---
name: ds-training-plan
description: "Question bank and plan template for a model training notebook - use and decision, target, time-based split, metric at the list size, baselines, variants, storyline and figures. Use when planning a model, a retrain or a model comparison, writing an .ai/plans/*.plan.md with type training."
---

# Training plan

Build the use-case brief `.ai/context/<slug>.md` (**ds-use-case-brief**) with the iterative
interview (**ds-interview**), using the question bank below to prepare the rounds. Only when the
brief's understanding is **confirmed** by the user, write `.ai/plans/<YYYY-MM-DD>-<slug>.plan.md`
with the template below, and let the user review it (**ds-plannotator**). The plan turns the
brief into an approach; it never contradicts it.

## Question bank

Use and decision
- Who uses the predictions, how often, and what do they do with them (e.g. call the top 5%)?
  This decides the metric and the list size.
- How will the model run in production (monthly or quarterly batch, which population)?

Target
- Exact definition and horizon; how labels are built; which recent periods can't be labelled yet.
- Exclusions (e.g. involuntary exits); expected positive rate.

Data and split
- Grain and time window. Train / validation / holdout periods, with a gap of at least the horizon.
- Feature sets to compare (e.g. with and without consent-dependent features).

Evaluation and story
- Primary metric at the list size, per period; secondary metrics.
- Baselines: random, 1–2 simple rules the business already uses, the previous model if any.
- What result is "good enough to use"?
- Which explanations does the business need (drivers, profiles of flagged members)?
- Language of the notebook and figures.

## Template

```markdown
---
type: training
status: draft          # draft -> approved -> implemented -> (changes-requested -> implemented)* -> reviewed -> mr-open -> presented
title: <short title>
language: nl | en
context: .ai/context/<slug>.md       # the use-case brief this plan builds on
owner: <name>
created: <YYYY-MM-DD>
notebook: notebooks/<name>.ipynb
---
# <Title>

## Business case
<who uses the predictions, how, how often, and on how large a list>

## Business questions
- Q1: Does the model beat the baselines at <list size>, in every evaluation period?
- Q2: Which variant should be used?
- Q3: Who does the model flag, and why?

## Storyline
1. How the model will be used — figure: <chart type from the ds-figures chooser> — <message>
2. What we predict and how we test it — figure: <timeline of the split, optional>
3. The bar to beat — answers Q1 — figure: <...>
4. ...
n. Conclusions and next steps

## Target and population
- Target: <definition, horizon>; periods without a known label: <...>
- Population: <in / out>; expected positive rate: <~x%>

## Data and split
- Sources / grain / time window
- Train: <periods> | gap: <length> | Validation: <periods> | Holdout: <periods>

## Variants and baselines
- Variant A: <...>; Variant B: <...>
- Baselines: random, <rule>, <previous model>

## Evaluation
- Primary: <metric at list size, per period>; secondary: <...>
- Good enough when: <criterion>

## Sanity checks (become asserts in section 3)
- no overlap between training and evaluation periods, target is 0/1, no identifiers among features, ...

## Done when
- Every business question is answered in the storyline, with at least one figure

## Out of scope
- deployment and monitoring, unless stated
```
