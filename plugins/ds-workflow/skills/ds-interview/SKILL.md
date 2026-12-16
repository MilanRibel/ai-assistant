---
name: ds-interview
description: "How to interview the user iteratively: prepare a series of questions, ask them in themed rounds with answer options and one recommended answer, update the use-case brief after every round, and only move on once a common understanding is explicitly confirmed. Use whenever an agent gathers context (analysis or training plan, MR review context, presentation brief) or must resolve a conflict or gap."
---

# Iterative interview

The goal is a **common understanding** of the whole use case, written down in the use-case
brief (**ds-use-case-brief**). Nothing gets planned or built before the user has confirmed it.

The bar is high: the plan must be detailed enough that the implementer never has to guess, and
every result must already have an agreed meaning before anyone sees it. A short interview gives
a generic plan. Take the rounds it takes.

## 1. Prepare (before asking anything)

- **Read first:** the project's `project.md`, `docs/data-sources.md` and `docs/definitions.md`,
  the ticket's `log.md`, an existing brief, earlier plans and reviews, the
  README, and the code of related notebooks (code-only, **ds-data-rules**). Don't ask what's
  already answered. Turn it into a question to confirm instead.
- Start or update the brief with what you already know, marked as *to confirm*.
- **Prepare the series of questions** from the coverage checklist below: list every item that's
  still open, group them into themes, and put the themes in this order:
  1. Business context, decision and users
  2. Business questions and expectations
  3. Scope: population, period, inclusions and exclusions
  4. Definitions, with their edge cases
  5. Data: tables, columns, grain, joins, quirks
  6. **Decision rules** per business question (section 2b)
  7. Storyline and figures (for models also: target, split, metric, baselines, variants)
  8. Constraints, audience, language and success criteria
- Tell the user how the interview will go, in two or three lines.

## Coverage checklist (all must be answered before the gate)

- **Context:** who asked, why now, what was tried or is known already.
- **Decision:** who acts on the result, what exactly they'll do, and what they'd do differently
  depending on the answer.
- **Per business question:** the question in one sentence, the user's expectation (hypothesis),
  what would surprise them, and the decision rule (2b).
- **Scope:** population with in/out rules and the reason for each, period, snapshot dates,
  what's explicitly out of scope.
- **Definitions:** every measure as a formula in words, with its edge cases (e.g. deaths,
  transfers, re-entries, part-months, missing values) and its unit (%, pp, €, count).
- **Data:** table or file per source, grain (one row per ...), the columns needed, join keys and
  join type, expected size, known quirks, logic to reuse from other notebooks.
- **Story:** the order of the steps for the reader, and the chart per step (**ds-figures**).
- **Constraints and success:** privacy and sensitive fields, deadline, audience, language,
  minimum group size, and when the result is "good enough".

## 2. Ask in rounds

- **One theme per round, 3 to 5 questions,** numbered per round (1.1, 1.2, ...).
- **Every question has answer options,** 2 to 4, labelled A, B, C, D, with **exactly one marked
  "(recommended)"** and a short reason based on what you know so far. The user can always
  answer in their own words.
- Use the editor's question tool if one is available (a multiple-choice question form).
  Otherwise, write the round as a numbered list:

  ```
  Round 3: Scope

  3.1 Which members are in the population?
      A) All active members on the snapshot date (recommended: matches the retention team's list)
      B) Only members aged 18 or older
      C) Only members with at least one year of membership
  3.2 Which period do we analyse?
      A) Jan–Jun 2025 (recommended: the most recent complete half-year with known churn)
      B) The full year 2024
      C) Rolling 12 months up to the last snapshot
  ```

  The user can reply briefly, e.g. "3.1 B, 3.2 A".
- **Push for a decision-shaped business question.** "Look at churn" is not a question. "Which
  member groups should the retention team call first next quarter?" is. Ask who will use the
  answer and what they'll do differently depending on it.
- **Shape the story with the user:** turn the business case into questions Q1..Qn, then agree on
  the order that makes sense for the reader, and on the chart that carries each step (**ds-figures**).
- **Ask the language** (default from the project's `project.md`).
- **Never ask for data.** Ask about tables, columns, definitions, sizes and known quirks, never
  for rows, example records or identifiers.
- **Dig into vague answers.** "Active members", "recently", "high risk" and "the usual
  filters" aren't answers yet: follow up in the next round with concrete options (which date,
  which threshold, which exclusions). Ask "why" once for every filter and every exclusion.
- **Ask for the edge cases** of every definition, with options for how to treat each.
- **Make recommendations specific**: base them on the user's earlier answers and the code you
  read, and say so ("recommended: matches the filter in 3_churn_base.ipynb").

### 2b. Decision rules: agree on the meaning of results before seeing them

For every business question, agree on a decision point (D1, D2, ...) **before any data is seen**:
- **Metric:** exactly what is computed, on which population and period, in which unit.
- **Outcomes:** 2–4 mutually exclusive outcomes (A, B, ...), each with its rule
  (e.g. "A: gap ≥ 5 pp; B: gap < 5 pp"), and always an **inconclusive** outcome for when the
  rule can't be applied fairly (groups below the minimum size, too few positives, data issues).
- **Threshold and why:** where the number comes from (a business target, cost, earlier results,
  practical relevance). If the user has no basis, propose one with a reason, as the recommended option.
- **Next step per outcome:** what the analysis does next for each outcome (an extra breakdown,
  a different model variant, stop and report), and what it means for the business.
- **Dependencies:** which decision points only happen after a given outcome of an earlier one.

Ask these as normal rounds with options, e.g.:
```
Round 6: Decision rules for Q1 (does churn differ by age group?)

6.1 Which metric decides Q1?
    A) Gap between the highest age group's churn rate and the overall rate, in pp (recommended: easy to act on)
    B) Ratio of the highest to the lowest group's rate
6.2 From which gap do we call it a real difference?
    A) ≥ 5 pp (recommended: below that the retention team wouldn't change its call list)
    B) ≥ 2 pp
    C) Statistically significant at 5%, whatever the size
6.3 If the gap is ≥ 5 pp (outcome A), what next?
    A) Break the top group down by sector and tenure (recommended: tells the team whom to call)
    B) Go straight to conclusions
6.4 If it's < 5 pp (outcome B), what next?
    A) Check tenure instead of age (recommended: the next likely driver you mentioned in round 2)
    B) Report "age doesn't matter" and stop
```
Write the agreed rules into the brief's *Decision rules* section after the round.

### Where to ask: Plannotator Inbox first, chat as fallback

- **If the Plannotator Inbox is available** (`plannotator` works in the terminal; see
  **ds-plannotator** for the commands): send each round to the Inbox, in **one thread per ticket** named after the
  ticket key (e.g. `DS-123`; for an MR review `<repo>-mr-<id>`). Write every question as one of the
  Inbox's question blocks with the same options, the recommended one marked, and follow the
  Inbox's own instructions for its format. Then say in the chat, in one line, that the round is
  waiting in the Inbox.
- The Inbox doesn't block, and answers don't come back into the chat by themselves: end your turn,
  and read the thread when the user says "continue".
- The understanding summary and its confirmation question (the gate below) go to the same thread.
- **If there's no Inbox**, ask in the chat as shown above.

## 3. After every round

1. **Update the brief:** fill in the answers, add decisions to the decision log, add new open
   questions, and turn confirmed assumptions into facts.
2. **Round summary** (3–6 lines): what's now clear, what changed, what's still open.
3. **Adapt the next round:** add follow-up questions where an answer opened something new, drop
   questions that are already answered, and re-order if needed.

Answer the user in the language they write in.

## 4. Common understanding: the gate

When every item of the coverage checklist is answered and no blocking question is open,
present the **understanding summary**: context and decision, the business questions with their
hypotheses, scope, key definitions, the **decision tree** (each decision point with its rule and
what follows each outcome, as an indented list), constraints and success, plus the remaining
non-blocking open points and assumptions. Then ask:

```
Is this our common understanding?
  A) Yes, this is it: go ahead (recommended)
  B) Almost: I'll correct a few points
  C) No, something important is missing
```

- **Only after an explicit A:** set `understanding: confirmed` and `confirmed_on` in the brief,
  and only then write the plan or take the next step.
- **B or C:** process the corrections, ask follow-up rounds if needed, and present the summary again.
- **Never write a plan** while the understanding isn't confirmed or a blocking question is open,
  even if the user asks to hurry. Say what's still missing, offer the quickest way to resolve it
  (one short round), and let the user decide.

## After the gate: project docs and the log

- Add an entry to the ticket's `log.md` after every round (one line: what was settled) and when
  the understanding is confirmed (**ds-ticket**).
- Once the user has confirmed, list the data sources and definitions from the brief that are new
  or different from the project's `docs/`, and ask whether to add them. Write only what the user
  agrees to, with the ticket key (`(from DS-123)`).

## Typical length

Usually six to ten rounds; don't cut it short to save time. Past twelve, the scope is probably
too wide: propose splitting the use case, with options and a recommendation.
