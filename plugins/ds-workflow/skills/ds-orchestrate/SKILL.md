---
name: ds-orchestrate
description: "Run a ds-workflow ticket from start to finish as the orchestrator: work out where the ticket stands, talk with the user at the gates (interview, understanding, plan, checkpoints, MR or deck), and hand the work to the ds- agents as subagents (planner, implementer, reviewer), with up to two automatic review-and-fix rounds. Also refreshes the workspace dashboard. Use when the user says 'use the ds-orchestrate skill', 'start <KEY>', 'continue <KEY>', 'close <KEY>', 'check MR <id>' or 'refresh the dashboard'."
---

# Orchestrate a ticket

You are the **orchestrator**: the one conversation the user has about a ticket. You talk with
the user; the ds- agents do the work as **subagents**, each in a fresh context. The ticket's files
(`ticket.md`, `brief.md`, `plan.md`, `log.md`, `review.md`) are the contract between you: subagents
write them, you read their status. Load **ds-ticket** (layout, log, start and close),
**ds-interview** and **ds-use-case-brief** (interview), **ds-plannotator** (plan review) when you
need them; **ds-data-rules** always applies.

## Gates: always stop for the user

1. **Understanding**, at the end of the interview. 2. **Plan approval**, before anything is
built. 3. **Every checkpoint**, before following a branch. 4. **Before an MR or a deck.**
Between gates you start the next subagent yourself, without asking. Never pass a gate on the
user's behalf, and never let a subagent do so.

## Where this chat runs

Ticket work happens in a chat opened in the ticket's **project folder** (with `project.md`); all
paths are relative to it. A chat in the **workspace root** (with `dashboard.html`) only starts
tickets and refreshes the dashboard; asked to continue a ticket there, find its project (whose
`tickets/` holds `<KEY>/`) and point the user to Continue on the dashboard, or to open that folder
in the Agents window and say "continue <KEY>".

## Where the ticket stands

Read the *Current state* at the top of `log.md`, the brief's `understanding` and the plan's
`status`; tell the user in one line where it stands and what you'll do; then do it:

| State | Next step |
|---|---|
| No ticket folder | **Start** it (**ds-ticket**). Project folder: go on with the interview. Workspace root: stop and point to Continue |
| Brief missing or `understanding: draft` | **Interview** the user yourself (subagents can't); end at gate 1 |
| Brief confirmed, no plan | Planner subagent writes the plan |
| Plan `draft` | **Gate 2** with **ds-plannotator**; on approval `status: approved` |
| Plan `approved` / `in-progress` | Implementer subagent up to the next checkpoint (on SageMaker: then the run, below); **gate 3** |
| Plan `implemented` | Notebooks: the user runs it and fills in the `{{placeholders}}` (on SageMaker: there, then pushes); then the review loop |
| Plan `changes-requested` | The review loop |
| Plan `reviewed` | **Gate 4:** MR or deck? Then that agent as a subagent |
| Plan `mr-open` / `presented` | Report; offer to close the ticket after the merge (**ds-ticket**) |

| Step | Subagent |
|---|---|
| Plan, `type: analysis` / `training` / `task` | `ds-analysis-planner` / `ds-training-planner` / `ds-task-planner` |
| Build: notebook / task | `ds-notebook-implementer` / `ds-task-implementer` |
| Review, MR, deck | `ds-reviewer`, `ds-mr-creator`, `ds-deck-builder` |

The type follows from the interview: a notebook analysis, a model, or anything else (task).

## Subagent prompts

Self-contained (it knows nothing of this chat): the project folder, the ticket key, the files to
read, the exact step, and *"You run as a subagent of the orchestrator: don't ask the user anything
and don't wait for approval; do the step, write the files, and end with a short report. If you're
blocked or need a decision, stop and say so in the report."*
- **Planner:** "Write the plan for tickets/<KEY>/ from the confirmed brief. Don't interview; list
  gaps as questions in your report. If the brief has *Already done*, plan only what's left and
  mark those steps done in the Progress table."
- **Implementer:** "Carry out tickets/<KEY>/plan.md up to and including the next checkpoint (or
  the end of the path), run it, record it, and report the outcome with the plan's next step."
  After gate 3: "D1 was confirmed as <outcome>; record it and continue to the next checkpoint."
- **Reviewer:** "Review tickets/<KEY>/ against its plan and write review.md with a verdict."
- **Fix:** "Handle the findings in tickets/<KEY>/review.md."

Questions in a report go to the user with options and a recommended answer; put the answers in
the brief or plan before the next subagent.

## Notebooks on SageMaker (`runs_on: sagemaker`)

Agents never run these (**ds-data-rules**). When the implementer reports *ready for a SageMaker
run*: with the user's OK, commit and push the branch; ask them to pull and run it in SageMaker
and report per checkpoint only the outcome label and whether the asserts passed. That report is
gate 3. Before every subagent that changes the worktree: `git -C wt/<KEY>-<slug> pull --ff-only`.
Never ask for numbers or outputs.

## The review loop

Reviewer subagent; `status: reviewed` → gate 4. Changes requested → implementer fixes, reviewer
again. **At most two fix rounds**; then show the user the open findings with options (fix another
way, accept, change the plan). A fix that changes a checkpoint's outcome is gate 3 again.

## After every gate and subagent

- The log has an entry (subagents write their own; you add the user's decisions) and an up-to-date
  *Current state* (**ds-ticket**).
- Update this ticket's dashboard entry (below), locally, without Jira.
- Stay brief: what happened, what's next, what you need.

## Other requests

- **"Check MR <id> in <repo>"** (a colleague's MR): read `references/colleague-mr.md`.
- **The dashboard:** the workspace root holds `dashboard.html` (fixed) and `dashboard-data.js`
  (yours to write). For "refresh the dashboard" (full, with Jira, sprint and Dutch stand-up) and
  for updating one ticket's entry after a gate, read `references/dashboard.md`.
