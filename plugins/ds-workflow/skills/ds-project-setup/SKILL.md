---
name: ds-project-setup
description: "Prepare a project repository for the ds-workflow agents - one gitignored .ai/ folder for everything the assistant creates, plus a short project config. Use when the user starts using ds-workflow in a repo, or when an agent finds no .ai/ folder."
---

# Set up a repo for ds-workflow

Everything the assistant creates lives in **one folder, `.ai/`**, which is gitignored. Colleagues
who don't use AI only see the real deliverables in git: notebooks and figures. Nothing else in
the repo changes: no `pyproject.toml` edits, no VS Code settings, no hooks. Tools the agents
need (jupytext, nbconvert, python-pptx) are loaded on the fly with `uv run --with ...`.

## Steps

1. Create the folder layout (skip what exists):

```
.ai/
  config.md          project defaults (below)
  context/           one use-case brief per use case: full context, scope, decisions
  plans/             plans from the planners
  reviews/           review files
  mr/                merge request descriptions and review comments
  decks/             deck outlines, build files and the finished .pptx
  results/           key numbers (aggregates only) written by notebooks
  scratch/           temporary working files, deleted after use
  private-runs/      executed notebook copies WITH outputs: agents never open these
```

2. Add one line to `.gitignore` (create the file if needed): `.ai/`
   Do not commit that `.gitignore` change. Tell the user it's the only AI-related change in git.

3. Write `.ai/config.md` by asking the user (ds-interview rules, keep it short):

```markdown
# Project config for the AI assistant

- Language for notebooks, figures and decks (default): nl | en
- Where the data lives (folders, buckets, tables): ...
- Identifier and personal columns that must never be shown: ...  (e.g. member_id, insz, name, address)
- Notebooks folder: notebooks/
- Figures folder: figures/<notebook name>/
- Deck template (.pptx path, optional): ...
- House style (optional, e.g. cm-huisstijl; the plugin must be installed): ...
- Notebook outputs in git: stripped | kept   (see below)
```

4. Ask about notebook outputs in git. Outputs can contain member-level data, so the safe
   default is **stripped**: `uv run --with nbstripout nbstripout --install`. That only changes
   the local `.git/config` and `.git/info/attributes`, not files in the repo. Your working copy
   keeps its outputs; only commits are stripped. If the team wants outputs in git so that
   reviewers see results, choose **kept** and make sure notebooks only display aggregates.

5. Check prerequisites and report what's missing (don't install anything without asking):
   `uv --version`, `git --version`; for the MR agents `glab auth status`; optional `plannotator --help`.

Finish with a 4-line summary and the next step: "Start with the analysis planner or the training planner."
