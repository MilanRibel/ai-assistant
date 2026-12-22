---
name: ds-ticket
description: "The ds-workspace (one folder per business project) and the life of a Jira ticket in it: folder layout, project.md and docs/, starting a ticket (Jira read-only, ticket folder, branch and git worktree named after the ticket), the ticket's dated work log, and closing it after the merge. Use at the start of any work on a ticket, or whenever you need a ticket's folder, worktree, branch or log."
---

# Projects and tickets in the ds-workspace

All work happens in one personal, local workspace (created by **ds-project-setup**), with **one
folder per business project** (e.g. `churn`, `kwetsbaarheidsindex`). The repositories themselves
stay untouched: no AI files, no `.gitignore` changes.

```
ds-workspace/
  <project>/                 one folder per business project, e.g. churn
    project.md               what the project is, language, house style, identifiers,
                             minimum group size, deck template
    docs/                    knowledge that outlives tickets
      data-sources.md        tables and files: grain, columns, join keys, quirks, owner
      definitions.md         measures and populations: formula in words, edge cases, unit
    repos/
      <repo>/                a normal clone per repository of the project; don't work in it directly
    wt/
      <KEY>-<slug>/          a ticket's git worktree, on branch <KEY>-<slug>
    tickets/
      <KEY>/                 one folder per Jira ticket, e.g. DS-123
        ticket.md            key, title, link, repo, branch, worktree, state
        log.md               current state on top, then the dated work log, newest first
        brief.md             use-case brief, built in the interview (ds-use-case-brief)
        plan.md              the plan (ds-analysis-plan / ds-training-plan)
        review.md            review findings
        mr.md                merge request description
        deck/                outline, build file and the finished .pptx
        private/             private runs and drafts; agents only use scratch/ and the checkpoint readout
          scratch/           temporary drafts, deleted after use
          runs/              executed notebook copies WITH outputs: agents never open these
    mr-reviews/
      <repo>-mr-<id>/        brief and comments for reviewing a colleague's MR
```

**Which project:** Jira keys don't tell which project a ticket belongs to; only the user knows.
- **An existing ticket** belongs to the project whose `tickets/` holds `<KEY>/`; look in every
  project folder of the workspace.
- **A new ticket:** always ask which project folder it goes in. Options: every project folder in
  the workspace (the folder open in VS Code, if it's a project, as the recommended one) and
  **A new project**. For a new project, ask its folder name and do the *add a project* steps of
  **ds-project-setup** first, then continue the start here.
A ticket always lives in `<workspace>/<project>/tickets/<KEY>/`; only the project is asked.
`<KEY>-<slug>` in every skill stands for the ticket's branch and worktree folder as `ticket.md`
records them; a ticket started on an existing branch keeps that branch's name.
All paths in the other skills are relative to the **project folder** (`tickets/<KEY>/...`,
`repos/`, `wt/`). Notebook commands run from the worktree root `wt/<KEY>-<slug>/`, so from there
the ticket folder is `../../tickets/<KEY>/`.

## Project knowledge: project.md and docs/

- **Read** `project.md`, `docs/data-sources.md` and `docs/definitions.md` before any interview or
  plan. Don't ask what's already there: confirm it instead ("docs/definitions.md defines churn as
  ...; still right for this ticket?").
- **Update** them only with what the user said or confirmed, never with data values. After the
  understanding gate (**ds-interview**), propose the new or changed sources and definitions from
  the brief as a short list, and write them into `docs/` once the user agrees. Note the ticket key
  at each entry (`(from DS-123)`).

## The work log (log.md)

The user's own record of the ticket, and the first thing every agent and the dashboard read. A
**Current state** block on top, then dated entries, **newest first**, so the top of the file is
all anyone needs to read.

```markdown
# DS-123: <title>

## Current state
- Stage: Building, checkpoint D2
- Next: steps 6–7 up to checkpoint D3
- Waiting on you: confirm the outcome of D2
- Decisions: D1 B, D2 A?

## 2026-12-17
- **Checkpoint D1** (implementer): outcome B (gap 3.1 pp, smallest group 412). User chose step 5b.
- **Note** (Milan): retention team prefers tenure over age anyway.

## 2026-12-16
- **Plan approved** (orchestrator): 9 steps, decision points D1 and D2.
- **Started** (orchestrator): repo churn-models, branch DS-123-clv-scenarios.
```

- **After every step**, every agent adds an entry and rewrites the *Current state* block (stage,
  next step, what waits on the user or `none`, decisions so far). The user can add their own: any
  agent adds one when they say "log: ...".
- Entries go **directly under *Current state***: today's date heading on top (create it if it
  isn't there; the date from the terminal if needed: `Get-Date -Format yyyy-MM-dd` or `date +%F`),
  newest entry first. One line each: **what** (who): the essence.
- Read only *Current state* and the newest entries; older ones only when you need the history.
- An older log without a *Current state* block (oldest entries first): add the block on top and
  new entries under it; leave the old entries as they are.
- Decisions with their reason, outcomes with their aggregates, links to the plan, MR or deck. No
  data values, identifiers or code; nothing from `private/runs/`. Never rewrite or delete
  entries: add a correcting one. Only the *Current state* block is rewritten.

## Jira is read-only

Use the Atlassian MCP server only to **read** a ticket's key, title, status and link. Never
create, edit, comment on, assign or transition anything in Jira, even if asked: say that this
workspace is read-only towards Jira and that the user updates Jira themselves.

The ticket's description is **not** a source of context. At most it's a prompt for interview
questions ("The ticket mentions X, is that what you need?"). The brief only contains what the
user said or confirmed in the interview (**ds-interview**).

If the Atlassian MCP server isn't available, ask the user for the ticket's title instead.

## Start or close a ticket

To start a new ticket or close one after the merge, read `references/lifecycle.md` in this
skill's folder and follow it step by step.

## Continue a ticket

Read `tickets/<KEY>/ticket.md` for the repo, branch and worktree, the top of the log, the brief and the plan.
Check that the worktree is on the ticket's branch (`git -C wt/<KEY>-<slug> branch --show-current`).
If it isn't, stop and tell the user.
