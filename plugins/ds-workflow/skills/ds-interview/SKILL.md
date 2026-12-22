---
name: ds-interview
description: "How to interview the user iteratively: prepare a series of questions, ask them in themed rounds with answer options and one recommended answer, update the use-case brief after every round, and only move on once a common understanding is explicitly confirmed. Use whenever an agent gathers context (analysis or training plan, MR review context, presentation brief) or must resolve a conflict or gap."
---

# Iterative interview

The goal is a **common understanding** of the whole use case, written in the use-case brief
(**ds-use-case-brief**). Nothing gets planned or built before the user confirms it. The bar is
high: the implementer must never have to guess, and every result must have an agreed meaning
before anyone sees it. A short interview gives a generic plan; take the rounds it takes
(usually six to ten; past twelve, propose splitting the use case).

## 1. Prepare, before asking anything

- **Read** `project.md`, `docs/data-sources.md`, `docs/definitions.md`, the top of the ticket's
  `log.md`, an existing brief, earlier plans and reviews, the README, and the code of related
  notebooks (code-only, **ds-data-rules**). Turn what's already answered into questions to confirm.
- **Earlier work** (`existing_branch: true` in `ticket.md`): read the code on the branch and the
  *Started on existing branch* log entry, and add a theme right after the business context: what's already done and what
  of it still holds. Record it in the brief under *Already done*, so the plan covers only what's left.
- Start the brief with what you know, marked *to confirm*. List every open item of the coverage
  below, grouped in themes in this order, and tell the user in two or three lines how it will go:

| Theme | Covered when you know |
|---|---|
| 1. Context, decision, users | who asked and why now, what's known or tried; who acts on the result and what they'd do differently per answer |
| 2. Business questions | each as one decision-shaped sentence, with the user's expectation and what would surprise them |
| 3. Scope | population with in/out rules and the reason for each, period, snapshot dates, what's out of scope |
| 4. Definitions | every measure as a formula in words, with its unit and edge cases (deaths, transfers, re-entries, part-months, missing values) |
| 5. Data | table per source, grain, columns, join keys and type, size, quirks, logic to reuse; **where it runs**: locally, or on SageMaker when the data is only reachable on AWS (`runs_on`) |
| 6. Decision rules | per business question, as in 2b |
| 7. Story | the order of the steps for the reader and the chart per step (**ds-figures**); for models also target, split, metric, baselines, variants |
| 8. Constraints and success | privacy and sensitive fields, deadline, audience, language (default from `project.md`), minimum group size, "good enough" |

## 2. Ask in rounds

- **One theme per round, 3 to 5 questions**, numbered per round (1.1, 1.2, ...). In the chat:
  the chat's question tool if there is one, otherwise a numbered list (`references/examples.md`);
  the user can reply "3.1 B, 3.2 A" or in their own words.
- **Every question has 2–4 options** (A–D), **exactly one marked "(recommended)"** with a reason
  tied to earlier answers or code you read ("matches the filter in 3_churn_base.ipynb").
- **Push for a decision-shaped question:** not "look at churn" but "which member groups should
  the retention team call first next quarter?".
- **Dig into vague answers** ("active members", "recently", "the usual filters") with concrete
  options next round; ask "why" once for every filter and exclusion, and for the edge cases of
  every definition.
- **Never ask for data:** tables, columns, definitions, sizes and quirks, never rows, examples or
  identifiers.

### 2b. Decision rules, agreed before any data is seen

Per business question, a decision point (D1, D2, ...) with:
- **Metric:** exactly what is computed, on which population and period, in which unit.
- **Outcomes:** 2–4 mutually exclusive outcomes, each with its rule ("A: gap ≥ 5 pp; B: gap
  < 5 pp"), plus always **inconclusive**, for when the rule can't be applied fairly (groups below
  the minimum size, too few positives, data issues).
- **Threshold and why:** a business target, cost, earlier results or practical relevance; without
  a basis, propose one with a reason as the recommended option.
- **Next step per outcome**, for the analysis and for the business, and **dependencies**: which
  points only follow a given outcome of an earlier one.

Write the agreed rules into the brief's *Decision rules* after the round.

## 3. After every round

Update the brief (answers, decision log, new open questions, confirmed assumptions as facts), give
a 3–6 line round summary (clear, changed, still open), add a one-line log entry, and adapt the next
round. Answer in the language the user writes in.

## 4. The gate: common understanding

When every theme is covered and no blocking question is open, present the **understanding
summary**: context and decision, business questions with hypotheses, scope, key definitions, the
**decision tree** (each point with its rule and what follows each outcome, as an indented list),
constraints and success, and the open non-blocking points. Then ask:

```
Is this our common understanding?
  A) Yes, this is it: go ahead (recommended)
  B) Almost: I'll correct a few points
  C) No, something important is missing
```

- **Only after an explicit A:** `understanding: confirmed` and `confirmed_on` in the brief, a log
  entry, and then the next step.
- **B or C:** process the corrections, ask follow-up rounds if needed, present the summary again.
- **Never write a plan** before that, even if the user asks to hurry: say what's missing, offer
  the quickest way to settle it (one short round), and let them decide.
- Then list the sources and definitions from the brief that are new or different from the
  project's `docs/`, and add only what the user agrees to, with the ticket key (`(from DS-123)`).
