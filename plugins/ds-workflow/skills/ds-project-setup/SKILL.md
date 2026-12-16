---
name: ds-project-setup
description: "Create the personal ds-workspace and add a business project to it: a project folder with project.md, docs/ (data sources and definitions), repos/ with the project's clones, wt/ and tickets/. Repositories stay untouched. Use when the user starts with ds-workflow, adds a project, or when an agent finds no workspace or project folder."
---

# Set up the ds-workspace and its projects

The workspace is **personal and local**: one plain folder on the user's computer (not a git
repository: never run `git init` in it), with **one folder per business project**. Nothing in it
is pushed anywhere, and the repositories don't change (no AI files, no `.gitignore` edits). See
**ds-ticket** for the full layout.

## Create the workspace (once)

1. **Where:** ask where to create it, with a recommended option: a folder outside cloud-synced
   locations (OneDrive, iCloud), e.g. `C:\dev\ds-workspace` on Windows or `~/dev/ds-workspace`
   on macOS. Synced folders lock files during sync and would copy private runs to the cloud.
2. Create the folder, then **add the first project** (below).
3. **Check prerequisites** and report what's missing (don't install anything without asking):
   `uv --version`, `git --version`, `glab auth status` (MR agents), `plannotator --help`
   (plan review and the Inbox), and whether the Atlassian MCP server is available (Jira titles;
   without it, agents ask for the title).

## Add a project

1. **Name:** ask for the project's short name (lowercase, hyphens: `churn`,
   `kwetsbaarheidsindex`) and create `<project>/` with `docs/`, `repos/`, `wt/`, `tickets/` and
   `mr-reviews/`.
2. **project.md:** ask in one or two rounds (**ds-interview**, options with one recommended
   answer), then write:

   ```markdown
   # <Project name>

   - What it is (2–3 sentences): ...
   - Language for notebooks, figures and decks: nl | en
   - House style: cm-huisstijl | none
   - Jira project key(s): ...
   - Identifier and personal columns that must never be shown: ...
   - Minimum group size for anything shown or printed: 10
   - Deck template (.pptx path, optional): ...
   ```

3. **docs/:** start `docs/data-sources.md` and `docs/definitions.md`. Ask the user for the main
   sources and definitions they already know (no data values: names, grain, columns, join keys,
   quirks; formulas in words with edge cases and units). Short is fine: they grow with every
   ticket (**ds-ticket**). Templates:

   ```markdown
   # Data sources

   ## <table or file name>
   - Location: <schema.table, S3 path, folder>
   - Grain: one row per <...>
   - Key columns: <...>; joins to <...> on <...>
   - Quirks: <...>
   ```

   ```markdown
   # Definitions

   ## <measure or population>
   - Formula in words: <...>
   - Edge cases: <...>
   - Unit: <%, pp, €, count>
   ```

4. **Repositories:** ask which repositories belong to the project (URLs), and clone each into
   `<project>/repos/<name>`. More can be added later, when a ticket needs one.
5. **Notebook outputs in git (per repository, optional):** outputs can contain member-level data.
   Recommend stripping them from commits: in each clone, run
   `uv run --with nbstripout nbstripout --install`. This only changes that clone's local git
   settings (shared by its worktrees), not files in the repository.
6. **VS Code:** tell the user to open the **project folder** in VS Code when working on it, so the
   agents know which project they're in and see its tickets, docs and worktrees together.

Finish with a short summary and the next step: "Open `<project>` in VS Code and start a ticket,
e.g. *start DS-123*."
