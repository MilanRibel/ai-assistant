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

When you write the plan, read `references/template.md` in this skill's folder and follow it.
