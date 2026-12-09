---
name: ds-project-setup
description: "Create the personal ds-workspace: one local folder with a tickets/ folder per Jira ticket, repos/ for project clones and wt/ for git worktrees, plus config.md. Project repositories stay untouched. Use when the user starts with ds-workflow, or when an agent finds no workspace."
---

# Set up the ds-workspace

The workspace is **personal and local**: one folder on the user's computer for all their
tickets and repositories. Nothing in it is pushed anywhere, and the project repositories don't
change at all (no AI files, no `.gitignore` edits). See **ds-ticket** for the full layout.

## Steps

1. **Where:** ask where to create it, with a recommended option: a folder outside cloud-synced
   locations (OneDrive, iCloud), e.g. `C:\dev\ds-workspace` on Windows or `~/dev/ds-workspace`
   on macOS. Synced folders lock files during sync and would copy private runs to the cloud.
2. **Folders:** create `tickets/`, `mr-reviews/`, `repos/` and `wt/`.
3. **`.gitignore`** in the workspace root:
   ```
   tickets/*/private/
   mr-reviews/*/private/
   repos/
   wt/
   ```
4. **Local history:** `git init` in the workspace, and commit the empty structure. This gives the
   user a history of briefs, plans and reviews. Never add a remote: the workspace stays local.
5. **`config.md`**: ask in one round (**ds-interview**, options with one recommended answer):

   ```markdown
   # ds-workspace config

   - Language for notebooks, figures and decks (default): nl | en
   - House style (optional, e.g. cm-huisstijl; the plugin must be installed): ...
   - Jira project key(s): ...
   - Where the data lives (folders, buckets, tables): ...
   - Identifier and personal columns that must never be shown: ...
   - Minimum group size for anything shown or printed (default 10): ...
   - Deck template (.pptx path, optional): ...
   ```

6. **Repositories:** ask which project repositories to clone (URLs), and clone each into
   `repos/<name>`. More can be added later, when a ticket needs one (**ds-ticket**).
7. **Notebook outputs in git (per repository, optional):** outputs can contain member-level data.
   Recommend stripping them from commits: in each `repos/<name>`, run
   `uv run --with nbstripout nbstripout --install`. This only changes that clone's local git
   settings (shared by its worktrees), not files in the repository.
8. **VS Code:** tell the user to open the workspace folder itself in VS Code, so agents see both
   the ticket folders and the worktrees.
9. **Check prerequisites** and report what's missing (don't install anything without asking):
   `uv --version`, `git --version`, `glab auth status` (MR agents), the Atlassian MCP server
   (to read Jira tickets), and optionally `plannotator --help`.

Finish with a short summary and the next step: "Start a ticket, e.g. *start DS-123*."
