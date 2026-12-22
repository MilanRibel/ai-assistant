---
name: ds-use-case-brief
description: "The use-case brief: one file per use case with its full context and scope, the decisions made and the open questions. The interviewer builds it; every other agent reads it first and reasons from it. Use at the start of any step on a use case, and whenever a decision or new fact comes up."
---

# The use-case brief

Every ticket has one brief: `tickets/<KEY>/brief.md` (**ds-ticket**). Its content comes only from
the user, through the interview (**ds-interview**); the Jira ticket's description is never a source. It's the single source of truth for
*what we're trying to achieve and why*. Plans, notebooks, reviews, MRs and decks all build on it.

## Every agent, at every step

1. **Read the brief first**, before the plan, the code or anything else. If there's no brief for
   the use case, stop and ask the user to run a planner (or, for an MR review, build one with
   the MR checker's interview).
2. **Reason from it.** Every choice (a filter, a metric, a chart, a review finding, a slide)
   should trace back to the business question, the scope and the definitions in the brief.
   Say so when it matters: "Because the brief limits the population to active members, ...".
3. **Stop on conflicts.** If the plan, the code or the user's request contradicts the brief, or
   the brief doesn't cover something you need to decide, don't guess: name the conflict or gap
   and ask the user, with options and a recommendation (**ds-interview**).
4. **Keep it current.** When the user decides something new, add it to the decision log with
   the date and who decided. Never silently change earlier entries. Mark them as replaced instead.

## Template

```markdown
---
ticket: <KEY>                         # Jira key, e.g. DS-123
title: <short title>
language: nl | en
understanding: draft | confirmed      # confirmed only after the user's explicit OK (ds-interview)
confirmed_on: <YYYY-MM-DD>
plan: tickets/<KEY>/plan.md
runs_on: local | sagemaker            # where the notebook runs: where the data is reachable
---
# <Title>

## Business context
<The situation, why this matters now, what has been tried or known before.>

## Decision and users
- Who asked: <...>
- Who uses the result, and how: <...>
- Decision or action it supports: <...>
- What would change depending on the answer: <...>

## Business questions
- Q1: <...> — expected: <the user's hypothesis> — would surprise: <...>
- Q2: <...>

## Decision rules (agreed before seeing data)
- **D1 (Q1)** metric: <exactly what is computed, population, period, unit>
  - A: <rule, e.g. gap ≥ 5 pp> → <next step in the analysis> — means: <for the business>
  - B: <rule> → <next step> — means: <...>
  - Inconclusive: <when, e.g. a group below the minimum size> → <next step>
  - Threshold because: <reason>
- **D2 (Q2, only after D1 = A)** ...

## Already done (only for a ticket started on an existing branch)
- <step>: <what's done, and whether it still holds>

## Scope
- In scope: <population, period, products, channels, ...>
- Out of scope: <... and why>

## Definitions
- <term>: <precise definition, e.g. "churn: membership ended within 3 months after the snapshot, excluding deaths and transfers">

## Data
- Sources and grain: <...>
- Known issues: <...>
- Logic to reuse or match: <notebook and what exactly>

## Constraints
- Privacy, consent, sensitive fields: <...>
- Deadline, audience, format: <...>

## Success
- The result is useful when: <...>
- Good enough when: <...>

## Assumptions
- <assumption> (to verify: yes/no)

## Decision log
| Date | Decision | Decided by | Replaces |
|---|---|---|---|

## Open questions
- [ ] <question> (blocking: yes/no)
```

**Length:** the brief is read at the start of every step, so keep it tight: one to two pages,
one line per item, the user's words and decisions, no code and no repetition between sections.
Leave out a section that has nothing to say (except business questions, decision rules, scope
and definitions); don't fill it with "n/a". Closed open questions move into the decision log.
