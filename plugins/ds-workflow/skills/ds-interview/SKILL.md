---
name: ds-interview
description: "How to interview the user before planning or reviewing data science work - one question at a time, summarize back, stop when the template is complete. Use whenever an agent must gather context from the user (analysis plan, training plan, MR review context, presentation brief)."
---

# Interviewing the user

The interview is where the business case gets pinned down. Everything later (plan, notebook,
review, slides) is checked against what is agreed here, so take it seriously and keep it short.

## Rules

1. **Read first, ask second.** Before the first question, read `.ai/config.md`, earlier plans in
   `.ai/plans/`, the repo README and the code of related notebooks (**ds-data-rules**). Don't ask
   what's already answered; confirm it instead ("I see the data is monthly snapshots, correct?").
2. **One question per message.** Offer 2–4 concrete options when the answers are predictable,
   always allow a free answer, and put your recommended option first.
3. **Follow the template.** Each interview fills a template (in the plan, review or deck skill).
   Ask only what's needed to fill it, and stop when it's complete.
4. **Push for a decision-shaped business question.** "Look at churn" is not a question.
   "Which member groups should the retention team call first next quarter?" is.
   Ask: *who will use the answer, and what will they do differently depending on it?*
5. **Shape the story with the user.** Turn the business case into questions Q1..Qn, then agree
   on the order in which the story makes sense for the reader.
6. **Ask the language** (default from `.ai/config.md`) and write the plan, notebook and figures in it.
7. **Never ask for data.** Ask for table and column names, definitions, sizes and known quirks,
   never for rows, example records or identifiers.
8. **Summarize back** before writing: a 5–8 line recap the user can correct in one reply.

Answer the user in the language they write in.

## Typical length

8–15 questions. If you are past 15, you are designing the solution in the interview: stop,
write the plan, and let the user annotate it.
