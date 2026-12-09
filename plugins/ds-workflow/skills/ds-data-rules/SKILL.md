---
name: ds-data-rules
description: "The rules and exact commands for working with notebooks on real data without the LLM seeing raw data - how to read a notebook's code, draft and update notebooks, run them privately and learn only aggregated results. Use whenever an agent reads, writes, runs or debugs a notebook."
---

# Data rules: the LLM never sees raw data

These rules are not enforced by any tool. They depend on you following them exactly.
If a task can't be done within them, stop and ask the user. Never work around them.

## Never

- Open data files (`.parquet`, `.csv`, `.xlsx`, `.duckdb`, `.pkl`, ...) or folders that hold data.
- Open a `.ipynb` file directly: it may contain outputs with data. Read notebooks only with the
  code-only command below.
- Open anything in `tickets/<KEY>/private/runs/`: those are executed copies with all outputs.
- Run notebook cells in the editor, or read cell outputs.
- Run ad-hoc code on data (`python -c`, `duckdb`, `head`, `cat`, `Get-Content` on data).
- Put row-level values, identifiers or free text in `tickets/<KEY>/results/`, in figures, in error
  messages or assert messages, in plans, reviews, MR texts or slides.
- Copy values that appear in an error message into chat, code or files.

## Stay within the commands

- **Only run the terminal commands listed in this skill** (plus the git and glab commands in
  **ds-mr-writing** and the deck build command in **ds-notebook-to-pptx**). Don't improvise
  other commands, and don't chain extra steps onto them.
- **Never stop, kill or restart processes**, and never inspect processes, their command lines,
  environment variables or system settings. Command lines and environment variables can contain
  passwords, tokens and keys.
- **Never run nbstripout** (or any other tool that rewrites notebooks) on the notebooks.
  Outputs are stripped at commit time by the git filter from the setup, not in the user's working copy.
- **Never install or add packages** to the project (`uv add`, `pip install`). Tools the agent needs
  are loaded with `uv run --with ...`. If the notebook itself needs a missing package, ask the user.
- **If a run hangs, fails more than twice in the same way, or leaves files behind** (e.g. a
  notebook copy next to the original): stop, tell the user what you see, and let them decide.
  Don't clean up on your own, and don't open those files.

## Allowed

- Code, markdown, plans, reviews, the workspace's `config.md`, `tickets/<KEY>/results/*.json`, figure files.
- Schema information the user gives you (table and column names, types, definitions, sizes).
- Aggregates: counts, rates, means, quantiles, model metrics, feature importance, where every
  group has at least the minimum group size from the workspace's `config.md` (default 10).

## Commands (work on Windows PowerShell, macOS and Linux)

All commands run from the **ticket's worktree root**, `wt/<KEY>-<slug>/` (**ds-ticket**). From there
the ticket folder is `../../tickets/<KEY>/`. `<nb>` is the notebook name without extension.
They assume the project uses uv. If it doesn't (conda, plain pip), ask the user which
environment to use, run the same tools as `python -m jupytext ...` and
`python -m jupyter nbconvert ...` from that environment, and ask before installing anything into it.

Read the code of a notebook, without outputs:
```
uv run --with jupytext jupytext --to py:percent --output - notebooks/<nb>.ipynb
```

Draft a NEW notebook: write `../../tickets/<KEY>/private/scratch/<nb>.py` (jupytext percent format), then
```
uv run --with jupytext jupytext --to ipynb --output notebooks/<nb>.ipynb ../../tickets/<KEY>/private/scratch/<nb>.py
```

Change an EXISTING notebook (keeps the user's outputs):
```
uv run --with jupytext jupytext --to py:percent --output ../../tickets/<KEY>/private/scratch/<nb>.py notebooks/<nb>.ipynb
# edit ../../tickets/<KEY>/private/scratch/<nb>.py
uv run --with jupytext jupytext --to ipynb --update --output notebooks/<nb>.ipynb ../../tickets/<KEY>/private/scratch/<nb>.py
```

Run a notebook privately (outputs go to the ticket's `private/runs/`, never into the deliverable).
First make sure `../../tickets/<KEY>/private/run.env` contains one line with the **absolute** path
for this notebook's key numbers: `KEY_NUMBERS_PATH=<absolute path>/tickets/<KEY>/results/<nb>.json`.
Then:
```
uv run --env-file ../../tickets/<KEY>/private/run.env --with nbconvert --with ipykernel jupyter nbconvert --to notebook --execute --output-dir ../../tickets/<KEY>/private/runs notebooks/<nb>.ipynb
```
It runs in the project's own environment, with the notebook's folder as working directory. The
notebook only saves its key numbers when `KEY_NUMBERS_PATH` is set, so for anyone else it does nothing.
Afterwards read only `tickets/<KEY>/results/<nb>.json` (the notebook's key numbers) and the terminal
message. On failure the terminal shows the failing code line and the error type and message:
use those to fix the code. If the message contains data values, don't repeat them anywhere.

Delete the scratch file when done: `rm ../../tickets/<KEY>/private/scratch/<nb>.py` (macOS/Linux) or
`Remove-Item ../../tickets/<KEY>/private/scratch/<nb>.py` (PowerShell). The project branch must end
with only `.ipynb` notebooks.

## Debugging without seeing data

Make the notebook describe the problem in aggregates and save that to the key numbers, then
remove it once fixed. Example: the number and share of values that fail to parse, their
minimum and maximum length, how many contain a comma. Never print the failing values.
