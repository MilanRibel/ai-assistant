---
name: ds-interview
description: "How to interview the user iteratively: prepare a series of questions, ask them in themed rounds with answer options and one recommended answer, update the use-case brief after every round, and only move on once a common understanding is explicitly confirmed. Use whenever an agent gathers context (analysis or training plan, MR review context, presentation brief) or must resolve a conflict or gap."
---

# Iterative interview

The goal is a **common understanding** of the whole use case, written down in the use-case
brief (**ds-use-case-brief**). Nothing gets planned or built before the user has confirmed it.

## 1. Prepare (before asking anything)

- **Read first:** the workspace's `config.md`, an existing brief, earlier plans and reviews, the README, and
  the code of related notebooks (code-only, **ds-data-rules**). Don't ask what's already
  answered. Turn it into a question to confirm instead.
- Start or update the brief with what you already know, marked as *to confirm*.
- **Prepare the series of questions:** list every gap in the brief, group the gaps into themes,
  and put the themes in order. Typical themes:
  1. Business context, decision and users
  2. Business questions and what a useful answer looks like
  3. Scope: population, period, inclusions and exclusions
  4. Definitions and data
  5. Approach and story (for models: target, split, metric, baselines)
  6. Constraints, audience, language and success criteria
- Tell the user how the interview will go, in two or three lines ("First the business context,
  then scope, then definitions and data, then the story: about four rounds").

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
- **Ask the language** (default from the workspace's `config.md`).
- **Never ask for data.** Ask about tables, columns, definitions, sizes and known quirks, never
  for rows, example records or identifiers.

### Where to ask: Plannotator Inbox first, chat as fallback

- **If the Plannotator Inbox is available** (an inbox tool, or the Inbox's MCP server; see
  **ds-plannotator**): send each round to the Inbox, in **one thread per ticket** named after the
  ticket key (e.g. `DS-123`; for an MR review `<repo>-mr-<id>`). Write every question as one of the
  Inbox's question blocks with the same options, the recommended one marked, and follow the
  Inbox's own instructions for its format. Then say in the chat, in one line, that the round is
  waiting in the Inbox.
- The Inbox doesn't block. If the answers don't come back into this session by themselves, wait
  until the user says they've answered, then read the replies from the Inbox.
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

When no blocking open questions are left, present the **understanding summary**: the brief in
8 to 12 lines (context, decision, business questions, scope, key definitions, constraints,
success), plus the remaining non-blocking open points and assumptions. Then ask:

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

## Typical length

Three to six rounds. Past eight, the scope is probably too wide: propose splitting the use
case, with options and a recommendation.
