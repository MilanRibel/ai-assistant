---
name: ds-ticket
description: "The ds-workspace and the life of a Jira ticket in it: folder layout, starting a ticket (Jira read-only, ticket folder, branch and git worktree named after the ticket), finding an existing ticket's paths, and closing it after the merge. Use at the start of any work on a ticket, or whenever you need a ticket's folder, worktree or branch."
---

# Tickets in the ds-workspace

All work happens in one personal, local workspace (created by **ds-project-setup**). The
project repositories themselves stay untouched: no AI files, no `.gitignore` changes.

```
ds-workspace/
  config.md                  defaults: language, house style, Jira project key(s), data locations
  .gitignore                 tickets/*/private/, repos/, wt/
  tickets/
    <KEY>/                   one folder per Jira ticket, e.g. DS-123
      ticket.md              key, title, link, repo, branch, worktree, state
      brief.md               use-case brief, built in the interview (ds-use-case-brief)
      plan.md                the plan (ds-analysis-plan / ds-training-plan)
      review.md              review findings
      mr.md                  merge request description
      deck/                  outline, build file and the finished .pptx
      results/               key numbers written by notebooks (aggregates only)
      private/               never in git, never read by agents except scratch/ and run.env
        scratch/             temporary drafts, deleted after use
        runs/                executed notebook copies WITH outputs: agents never open these
        run.env              KEY_NUMBERS_PATH for private runs
  mr-reviews/
    <repo>-mr-<id>/          brief and comments for reviewing a colleague's MR
  repos/
    <repo>/                  a normal clone per project repository; don't work in it directly
  wt/
    <KEY>-<slug>/            the ticket's git worktree, on branch <KEY>-<slug>
```

Paths in the other skills: `tickets/<KEY>/...` is relative to the workspace root; notebook
commands run from the worktree root `wt/<KEY>-<slug>/`, so from there the ticket folder is
`../../tickets/<KEY>/`.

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
3. **Repository:** ask which repository the work is in, with the repos in `repos/` as options.
   If it isn't cloned yet, ask for its URL and clone it: `git clone <url> repos/<repo>`.
4. **Branch name:** propose `<KEY>-<slug>`, where the slug is 2–4 lowercase words from the title
   joined with hyphens (e.g. `DS-123-clv-scenarios`). Ask the user to confirm it, with your
   proposal as the recommended option.
5. **Worktree**, from the workspace root:
   ```
   git -C repos/<repo> fetch origin
   git -C repos/<repo> worktree add -b <KEY>-<slug> ../../wt/<KEY>-<slug> origin/<default branch>
   ```
   Find the default branch with `git -C repos/<repo> symbolic-ref --short refs/remotes/origin/HEAD`.
   If the project uses uv, run `uv sync` once in the worktree.
6. **Ticket folder:** create `tickets/<KEY>/` with `results/`, `private/scratch/`,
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
   started: <YYYY-MM-DD>
   ---
   ```
   And `private/run.env` with one line, using the **absolute** path of the results folder:
   `KEY_NUMBERS_PATH=<absolute path to tickets/<KEY>/results>/<nb>.json` (one line per notebook
   run; the implementer sets the notebook name).
7. **Next step:** the context always comes from the user, so hand over to the analysis or
   training planner for the interview.

## Continue a ticket

Read `tickets/<KEY>/ticket.md` for the repo, branch and worktree, then the brief and plan.
Check that the worktree is on the ticket's branch (`git -C wt/<KEY>-<slug> branch --show-current`).
If it isn't, stop and tell the user.

## Close a ticket

Only when the user asks, and after checking that the MR is merged (`glab mr view <id>` from
the worktree):
1. Ask for confirmation, then remove the worktree: `git -C repos/<repo> worktree remove ../../wt/<KEY>-<slug>`.
   If git refuses because of uncommitted changes, stop and tell the user; never force it.
2. Ask whether to delete the local branch: `git -C repos/<repo> branch -d <KEY>-<slug>`.
3. Set `state: done` in `ticket.md`. Keep the ticket folder: it's the history of the work.
