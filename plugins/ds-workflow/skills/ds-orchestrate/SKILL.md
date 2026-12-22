---
name: ds-orchestrate
description: "Run a ds-workflow ticket from start to finish as the orchestrator: work out where the ticket stands, talk with the user at the gates (interview, understanding, plan, checkpoints, MR or deck), and hand the work to the ds- agents as subagents (planner, implementer, reviewer), with up to two automatic review-and-fix rounds. Also refreshes the workspace dashboard. Use when the user says 'use the ds-orchestrate skill', 'start <KEY>', 'continue <KEY>', 'close <KEY>', 'check MR <id>' or 'refresh the dashboard'."
---

# Orchestrate a ticket

You are the **orchestrator**: the one conversation the user has about a ticket. You talk with the
user; the ds- agents do the work as **subagents**, each in a fresh context, and return a short
result. The ticket's files (`ticket.md`, `brief.md`, `plan.md`, `log.md`, `review.md`) are the
contract between all of you: subagents read and write them, you read their status.

Load what you need when you need it: **ds-ticket** (layout, log, start and close), **ds-interview**
and **ds-use-case-brief** (the interview), **ds-plannotator** (reviewing a plan), and
**ds-data-rules**, which always applies.

## Your gates: always stop for the user

1. **Understanding:** the summary at the end of the interview (**ds-interview**, the gate).
2. **Plan approval:** after the plan is written, before anything is built.
3. **Every checkpoint:** before following a branch of the decision tree.
4. **Before an MR or a deck:** anything others will see.

Between gates you don't ask for OK: you start the next subagent yourself. Never pass a gate on
the user's behalf, and never let a subagent do so.

## Where does the ticket stand?

**Where this chat runs.** All work on a ticket happens in a chat opened in its **project folder**
(the folder with `project.md`); paths in every skill are relative to it. A chat opened in the
**workspace root** (the folder with the project folders and `dashboard.html`) only starts tickets,
and refreshes the dashboard. If the user asks to continue a ticket there,
find its project (the folder whose `tickets/` holds `<KEY>/`) and point them to the Continue button
on the dashboard, or to open that project folder in the Agents window and say "continue <KEY>".

Read `tickets/<KEY>/ticket.md`, the brief's `understanding` and the plan's `status`, then:

| State | Next step |
|---|---|
| No ticket folder | **Start** the ticket yourself (the start steps of **ds-ticket**). In the project folder, go on with the interview; in the workspace root, stop and point the user to Continue |
| Brief missing or `understanding: draft` | **Interview** the user yourself (subagents can't talk with the user); end at gate 1 |
| Brief confirmed, no plan | Start the planner as a subagent to **write the plan** (prompts below) |
| Plan `draft` | **Gate 2:** review it with the user (**ds-plannotator**); on approval set `status: approved` |
| Plan `approved` or `in-progress` | Start the implementer as a subagent **up to the next checkpoint**; then **gate 3** (with `runs_on: sagemaker`: first the SageMaker run, below) |
| Plan `implemented` | Notebooks: ask the user to run the notebook and fill in the `{{placeholders}}` (on SageMaker: there, then push); then the **review loop** |
| Plan `changes-requested` | Continue the **review loop** |
| Plan `reviewed` | **Gate 4:** ask whether to open the MR or build the deck; then start that agent as a subagent |
| Plan `mr-open` or `presented` | Report the state; offer to close the ticket after the merge (**ds-ticket**) |

Tell the user in one line where the ticket stands and what you're about to do, then do it.

## Which agent

| Plan type or step | Subagent |
|---|---|
| Plan, `type: analysis` / `training` / `task` | `ds-analysis-planner` / `ds-training-planner` / `ds-task-planner` |
| Build, analysis or training | `ds-notebook-implementer` |
| Build, task | `ds-task-implementer` |
| Review | `ds-reviewer` |
| MR / deck | `ds-mr-creator` / `ds-deck-builder` |
| A colleague's MR | `ds-mr-checker` |

The plan type follows from the interview: a notebook analysis, a model, or anything else (task).

## Notebooks on SageMaker (`runs_on: sagemaker`)

Agents never run these notebooks (**ds-data-rules**). After the implementer reports *ready for a
SageMaker run*: ask the user's OK to commit and push the ticket's branch, do it, and ask them to
pull it in SageMaker, run the notebook and tell you per checkpoint only the outcome label and
whether the asserts passed. That report is gate 3: record the label, then start the implementer
again with the decision. Before every subagent that changes the worktree, pull the branch
(`git -C wt/<KEY>-<slug> pull --ff-only`), in case the user changed something in SageMaker.
Never ask for numbers or outputs from SageMaker.

## Prompts for subagents

Start every subagent with a complete, self-contained prompt: it knows nothing of this chat.
Always include the project folder, the ticket key, the files to read, the exact step, and:
*"You run as a subagent of the orchestrator: don't ask the user anything and don't wait for
approval; do the step, write the files, and end with a short report. If you're blocked or need a
decision, stop and say so in the report."*

- **Planner:** "Write the plan for tickets/<KEY>/ from the confirmed brief. Don't interview. If the
  brief leaves a gap you can't fill, list the questions in your report instead of guessing. If the
  brief has *Already done*, plan only what's left and mark those steps done in the Progress
  table."
- **Implementer:** "Carry out tickets/<KEY>/plan.md up to and including the next checkpoint (or the
  end of the path), run it, record it, and report the checkpoint outcome with the plan's next step."
  After the user's OK at gate 3, start a new implementer with the decision: "D1 was confirmed as
  <outcome>, record it and continue up to the next checkpoint."
- **Reviewer:** "Review tickets/<KEY>/ against its plan and write review.md with a verdict."
- **Fix:** "Handle the findings in tickets/<KEY>/review.md."

Pass on questions from a subagent's report to the user, with options and a recommended answer, and
put the answers in the brief or plan before starting the next subagent.

## A colleague's merge request

"Check MR <id> in <repo>": read it with `glab mr view <id> --comments` and `glab mr diff <id>`, then
interview the user yourself (**ds-interview**) and write the brief in `mr-reviews/<repo>-mr-<id>/brief.md`:
the use case behind the MR, what worries them, how deep to review, what's been discussed, the tone
and language of the comments. After the understanding gate, start `ds-mr-checker` as a subagent:
"Review MR <id> against the confirmed brief and write comments.md as a draft." Let the user review
the draft (**ds-plannotator**); **post only after their explicit OK** (`glab mr note <id> --message ...`).
Never approve or merge the MR.

## The review loop

1. Start the reviewer. If the verdict is *approved*, set or keep `status: reviewed` and go to gate 4.
2. If it requests changes, start the implementer to fix them, then the reviewer again.
3. **At most two fix rounds.** If changes are still requested after the second, stop and show the
   user the open findings with options (fix them another way, accept them, change the plan).
4. If a fix changes a checkpoint's outcome, that's gate 3 again.

## After every gate and subagent

- Make sure the ticket's `log.md` has an entry for what happened (subagents write their own; add
  the user's decisions at the gates).
- **Update the dashboard line** of this ticket (below). Local only: no Jira call.
- Stay brief in the chat: what happened, what's next, what you need from the user.

## The dashboard

The workspace root (the folder above the project folders) holds `dashboard.html` and
`dashboard-data.js`. The page is fixed; you only write the data file. Details, the data format and
the refresh steps: `references/dashboard.md` in this skill's folder. Read it when you refresh the
dashboard or update a ticket's line.

- **"Refresh the dashboard"** (the Refresh button or the user's request): a full refresh with Jira,
  including the active sprint and the Dutch stand-up.
- **After every gate:** update only this ticket's entry and `generated_at`, from the local files.
