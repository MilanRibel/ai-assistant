---
name: ds-analysis-plan
description: Question bank and plan template for an analysis notebook (exploration, descriptive or diagnostic analysis answering business questions). Use when planning an analysis, writing or updating a plans/*.plan.md with type analysis.
---

# Analysis plan

Interview with the **ds-interview** rules, then write `plans/<YYYY-MM-DD>-<slug>.plan.md`
using the template below. Then ask the user to review it (**ds-plannotator**).

## Question bank (ask only what the repo doesn't already answer)

Business case
- Who asked for this, and what decision or action will the answer feed?
- What would change if the answer is A vs. B? (If nothing changes, challenge the scope.)
- Deadline and audience of the result (team, management, a deck?).

Questions
- What exactly do they want to know? Rephrase into Q1..Qn, each with the expected form of the
  answer (a rate per group, a trend over time, a ranking, a yes/no with evidence).

Data
- Which tables / sources, at what grain (one row per …)? Time range?
- Population: who is in, who is out (age limits, active only, exclusions)?
- Definitions of key measures (what counts as churn / active / a claim …)?
- Known data issues (late data, changed definitions, duplicates)?
- Size order (thousands / millions / hundreds of millions of rows)?

Constraints
- Sensitive or consent-restricted fields that may not be used?
- Out of scope?

## Plan template

```markdown
---
type: analysis
status: draft          # draft -> approved -> implemented -> reviewed -> mr-open -> presented
title: <short title>
owner: <name>
created: <YYYY-MM-DD>
notebook: notebooks/<slug>.py
---
# <Title>

## Business case
<2-4 sentences: who needs what, and what they will do with the answer>

## Business questions
- Q1: <question>  → answer form: <e.g. churn rate per age band, with n>
- Q2: ...

## Data
- Sources: <table / path, grain, time range>
- Population: <inclusion / exclusion>
- Definitions: <measure: definition>
- Known issues: <...>

## Approach per question
- Q1: <steps, grouping, comparisons; what result goes in RESULTS["q1_..."]>
- Q2: ...

## Sanity checks (become asserts in section 3)
- <grain unique on (...)>, <no nulls in ...>, <row count after join unchanged>, ...

## Done when
- Every Q has an answer line in section 4 backed by a result in RESULTS
- <any extra acceptance criterion>

## Out of scope
- <...>
```

Keep it to one page. No code in the plan.
