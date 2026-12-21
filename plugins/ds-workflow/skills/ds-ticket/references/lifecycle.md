# ds-ticket: starting and closing a ticket

## Start a ticket

1. **Key:** ask for the Jira key if it isn't given (e.g. `DS-123`). If `<KEY>/` already exists in
   the `tickets/` of any project, continue that ticket instead.
2. **Read the ticket** (key, title, status, link) via the Atlassian MCP server.
3. **Project and repository:** ask which project folder the ticket goes in, or a new project
   (*Which project* in the skill). Ask whether the ticket changes a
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
6. **Ticket folder:** create `tickets/<KEY>/` with `log.md` (its first entry: *Started*), `private/scratch/`,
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
7. **Next step:** the context always comes from the user, so hand over to the analysis, task or
   training planner for the interview.

## Close a ticket

Only when the user asks, and after checking that the MR is merged (`glab mr view <id>` from
the worktree):
1. Ask for confirmation, then remove the worktree: `git -C repos/<repo> worktree remove ../../wt/<KEY>-<slug>`.
   If git refuses because of uncommitted changes, stop and tell the user; never force it.
2. Ask whether to delete the local branch: `git -C repos/<repo> branch -d <KEY>-<slug>`.
3. Set `state: done` in `ticket.md` and add a *Closed* entry to the log, with the MR link. Keep the
   ticket folder: it's the history of the work.
