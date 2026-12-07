---
name: ds-project-setup
description: Prepare a repository for the ds-workflow agents - data guard config, gitignore, VS Code settings, folders, dev dependencies and notebook output stripping. Use when the user wants to start using the ds-workflow plugin in a repo, or when the guard/runner reports missing setup.
---

# Set up a repo for ds-workflow

Assets are next to this file (use absolute paths). Do each step, skipping what already exists;
merge instead of overwriting existing files, and show the user what you changed.

1. **Opt in to the data guard**: copy `assets/ds-workflow.toml` to the repo root. Ask the user
   for project-specific identifier column names and data folders and add them.
2. **.gitignore**: append the lines of `assets/gitignore.txt` that are missing.
3. **VS Code settings**: merge `assets/vscode/settings.json` into `.vscode/settings.json`.
   (`chat.useHooks` must be on for the guard; some organizations manage these settings centrally.)
4. **Folders**: `mkdir -p plans notebooks reviews runs decks templates mr`.
5. **Dev dependencies** (project uses uv):
   `uv add --dev nbclient nbformat ipykernel jupytext nbstripout python-pptx`
6. **Strip notebook outputs on commit**: `uv run nbstripout --install` (git filter, local to the repo).
7. **Check**: ask the user to confirm that `glab auth status` works if they will use the MR
   agents, and that Plannotator is installed if they want visual plan review (**ds-plannotator**).

Finish with a 5-line summary of what was set up and the next step:
"Start with the Analysis planner or the Training planner agent."
