---
name: ds-analysis-plan
description: "Question bank and plan template for an analysis notebook - business case, business questions, storyline, planned figures, data and sanity checks. Use when planning an analysis or writing an .ai/plans/*.plan.md with type analysis."
---

# Analysis plan

Build the use-case brief `.ai/context/<slug>.md` (**ds-use-case-brief**) with the iterative
interview (**ds-interview**), using the question bank below to prepare the rounds. Only when the
brief's understanding is **confirmed** by the user, write `.ai/plans/<YYYY-MM-DD>-<slug>.plan.md`
with the template below, and let the user review it (**ds-plannotator**). The plan turns the
brief into an approach; it never contradicts it.

## Question bank (ask only what the repo and .ai/config.md don't already answer)

Business case
- Who asked for this, and what decision or action will the answer feed?
- What would change if the answer is A vs. B? (If nothing changes, challenge the scope.)
- Who reads the result: the team, management, a presentation?

Questions and story
- What do they want to know? Rephrase into business questions Q1..Qn, each answerable with a
  number, a comparison or a trend.
- In what order does the story make sense for the reader? Usually: the situation → where it
  differs → why → what it means.
- Which figure would convince the reader at each step? Pick the chart type with the chooser in
  **ds-figures** (trend → line, change between two moments → slope chart, ranking → sorted bars, ...).

Data
- Sources, grain (one row per ...), time window, population (who's in and out, and why).
- Definitions of key measures; known data issues; rough size.
- Existing notebooks whose logic must be reused or matched (read their code with **ds-data-rules**).

Practical
- Language of the notebook and figures (default from `.ai/config.md`).
- Sensitive or consent-dependent fields that may not be used; what's out of scope.

## Template

```markdown
---
type: analysis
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
<2-4 sentences: who needs what, and what they will do with the answer>

## Business questions
- Q1: <question>
- Q2: ...

## Storyline
The order in which the notebook tells the story. Each step names the questions it answers and
the figure that carries its message.
1. <Step heading in plain words> — answers Q1 — figure: <chart type from the ds-figures chooser> showing <what>, expected message: <...>
2. ...
n. Conclusions and next steps

## Data
- Sources: <table / path, grain, time window>
- Population: <who's in, who's out, and why>
- Definitions: <measure: definition>
- Logic to reuse or match: <notebook and what exactly>
- Known issues: <...>

## Sanity checks (become asserts in section 3)
- <one row per member per month>, <no missing keys>, <row count unchanged after join>, ...

## Done when
- Every business question is answered in the storyline, with at least one figure
- <extra acceptance criteria>

## Out of scope
- <...>
```

One page. No code in the plan.
