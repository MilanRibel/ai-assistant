---
name: ds-interview
description: How to interview the user before planning or reviewing data science work - one question at a time, summarize back, stop when the template is complete. Use whenever an agent must gather context from the user (analysis plan, training plan, MR review context, presentation brief).
---

# Interviewing the user

The interview is where the business case gets pinned down. Everything later (plan, notebook,
review, slides) is checked against what is agreed here, so take it seriously and keep it short.

## Rules

1. **Read first, ask second.** Before the first question, look at what already exists: the repo
   README, earlier plans in `plans/`, `runs/*/results.md`, the MR description. Don't ask what the
   repo already answers; confirm it instead ("I see the data is monthly snapshots, correct?").
2. **One question per message.** Offer 2–4 concrete options when the answer space is predictable,
   and always allow a free answer. Put your recommended option first.
3. **Follow the template.** Each interview has a target template (in the plan / review / deck
   skill). Ask only what is needed to fill it. Stop when every required field is filled.
4. **Push for a decision-shaped business question.** "Look at churn" is not a question.
   "Which member groups should the retention team call first next quarter?" is.
   Ask: *who will use the answer, and what will they do differently depending on it?*
5. **Turn the business case into numbered questions** (Q1, Q2, …), each answerable with a
   number, a table or a chart. 2–5 questions is typical; more means the scope is too wide.
6. **Never ask for data.** Ask for table/column names, definitions, sizes and known quirks,
   never for rows, examples of records, or identifiers.
7. **Summarize back** before writing: a 5–8 line recap the user can correct in one reply.
8. Write in the language the user writes in. Plans and notebooks follow the team convention
   in `ds-workflow.toml` (`[team] language`, default English).

## Typical length

8–15 questions. If you are past 15, you are designing the solution in the interview: stop,
write the plan, and let the user annotate it.
