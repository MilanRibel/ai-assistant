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
    project.md               what the project is, language, house style, Jira key, identifiers,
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
        log.md               dated work log: what was done, decided, run and found
        brief.md             use-case brief, built in the interview (ds-use-case-brief)
        plan.md              the plan (ds-analysis-plan / ds-training-plan)
        review.md            review findings
        mr.md                merge request description
        deck/                outline, build file and the finished .pptx
        private/             private runs and drafts; agents only use scratch/, inbox/ and the checkpoint readout
          scratch/           temporary drafts, deleted after use
          inbox/             the JSON of Plannotator Inbox calls (ds-plannotator)
          runs/              executed notebook copies WITH outputs: agents never open these
    mr-reviews/
      <repo>-mr-<id>/        brief and comments for reviewing a colleague's MR
```

**Which project:** the one whose folder the user opened in VS Code, or the folder the ticket is
in. If that's unclear (the whole workspace is open), ask, with the project folders as options.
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

The log is the user's own record of the ticket: what was done, why, what ran and what came out,
day by day. Every agent adds an entry **after every step**; the user can add their own (any agent
adds one when the user says "log: ...").

```markdown
# DS-123: <title>

## 2026-12-16
- **Started** (planner): repo churn-models, branch DS-123-clv-scenarios.
- **Interview round 3** (planner): agreed D1: gap in churn rate ≥ 5 pp between age groups → A.
- **Plan approved** (planner): 9 steps, decision points D1 and D2.

## 2026-12-17
- **Checkpoint D1** (implementer): outcome B (gap 3.1 pp, smallest group 412). User chose step 5b.
- **Note** (Milan): retention team prefers tenure over age anyway.
```

- One heading per date (today's date, from the terminal if needed: `Get-Date -Format yyyy-MM-dd`
  or `date +%F`), newest at the bottom; one line per entry: **what** (who): the essence.
- Decisions with their reason, outcomes with their aggregates, links to the plan, MR or deck.
  No data values, identifiers or code; nothing from `private/runs/`.
- Never rewrite or delete earlier entries: add a correcting entry instead.

## Jira is read-only

Use the Atlassian MCP server only to **read** a ticket's key, title, status and link. Never
create, edit, comment on, assign or transition anything in Jira, even if asked: say that this
workspace is read-only towards Jira and that the user updates Jira themselves.

The ticket's description is **not** a source of context. At most it's a prompt for interview
questions ("The ticket mentions X, is that what you need?"). The brief only contains what the
user said or confirmed in the interview (**ds-interview**).

If the Atlassian MCP server isn't available, ask the user for the ticket's title instead.

## Start a ticket

1. **Key:** ask for the Jira key if it isn't given (e.g. `DS-123`). If `tickets/<KEY>/` already
   exists, continue that ticket instead (below).
2. **Read the ticket** (key, title, status, link) via the Atlassian MCP server.
3. **Project and repository:** settle the project folder (above). Ask whether the ticket changes a
   repository (notebooks, code, config). **If not** (an investigation, an inventory), skip steps 3–5:
   no branch or worktree; set `repo`, `branch` and `worktree` to `none` in `ticket.md`. If it does,
   ask which repository, with the repos in that project's `repos/` as options.
   If it isn't cloned yet, ask for its URL and clone it: `git clone <url> repos/<repo>`.
4. **Branch name:** propose `<KEY>-<slug>`, where the slug is 2–4 lowercase words from the title
   joined with hyphens (e.g. `DS-123-clv-scenarios`). Ask the user to confirm it, with your
   proposal as the recommended option.
5. **Worktree**, from the project root:
   ```
   git -C repos/<repo> fetch origin
   git -C repos/<repo> worktree add -b <KEY>-<slug> ../../wt/<KEY>-<slug> origin/<default branch>
   ```
   Find the default branch with `git -C repos/<repo> symbolic-ref --short refs/remotes/origin/HEAD`.
   If the project uses uv, run `uv sync` once in the worktree.
6. **Ticket folder:** create `tickets/<KEY>/` with `log.md` (its first entry: *Started*), `private/scratch/`, `private/inbox/`,
   `private/runs/`, and `ticket.md`:
   ```markdown
   ---
   key: DS-123
   title: <title from Jira>
   link: <Jira URL>
   repo: <repo>
   branch: DS-123-clv-scenarios
   worktree: wt/DS-123-clv-scenarios
   state: active            # active | done
   inbox_thread:            # filled in by the first Inbox message (ds-plannotator)
   started: <YYYY-MM-DD>
   ---
   ```
7. **Next step:** the context always comes from the user, so hand over to the analysis, task or
   training planner for the interview.

## Continue a ticket

Read `tickets/<KEY>/ticket.md` for the repo, branch and worktree, then the log, the brief and the plan.
Check that the worktree is on the ticket's branch (`git -C wt/<KEY>-<slug> branch --show-current`).
If it isn't, stop and tell the user.

## Close a ticket

Only when the user asks, and after checking that the MR is merged (`glab mr view <id>` from
the worktree):
1. Ask for confirmation, then remove the worktree: `git -C repos/<repo> worktree remove ../../wt/<KEY>-<slug>`.
   If git refuses because of uncommitted changes, stop and tell the user; never force it.
2. Ask whether to delete the local branch: `git -C repos/<repo> branch -d <KEY>-<slug>`.
3. Set `state: done` in `ticket.md` and add a *Closed* entry to the log, with the MR link. Keep the
   ticket folder: it's the history of the work.
