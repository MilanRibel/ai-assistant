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

When you write the plan, read `references/template.md` in this skill's folder and follow it.
