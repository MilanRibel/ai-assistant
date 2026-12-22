---
name: ds-data-rules
description: "The rules and exact commands for working with notebooks on real data without the LLM seeing raw data - how to read a notebook's code, draft and update notebooks, run them privately and read only the aggregated output of checkpoint cells. Use whenever an agent reads, writes, runs or debugs a notebook."
---

# Data rules: the LLM never sees raw data

These rules are not enforced by any tool. They depend on you following them exactly.
If a task can't be done within them, stop and ask the user. Never work around them.

## Never

- Open data files (`.parquet`, `.csv`, `.xlsx`, `.duckdb`, `.pkl`, ...) or folders that hold data.
- Open a `.ipynb` file directly: it may contain outputs with data. Read notebooks only with the
  code-only command below.
- Open anything in `tickets/<KEY>/private/runs/`: those are executed copies with all outputs.
  The only way to learn something from a run is the **checkpoint readout** command below.
- Run notebook cells in the editor, or read cell outputs.
- Run ad-hoc code on data (`python -c`, `duckdb`, `head`, `cat`, `Get-Content` on data). The
  checkpoint readout below is the only `python -c` you run.
- Put row-level values, identifiers or free text in checkpoint output, in figures, in error
  messages or assert messages, in plans, reviews, MR texts or slides.
- Copy values that appear in an error message into chat, code or files.

## Stay within the commands

- **Only run the terminal commands listed in this skill** (plus the git and glab commands in
  **ds-mr-writing** and the deck build command in **ds-notebook-to-pptx**), **exactly in the form
  shown**: the user's approval rules allow those forms, so every variant means an extra prompt.
- **One command per terminal call.** Never chain commands with `;`, `&&`, `||` or `|`, and never
  prefix them with `cd` or `Set-Location`: a chained line needs approval as a whole.
- **Files are read and written with the editor's file tools, not the terminal.** That covers the
  log, brief, plan, review, findings, MR text and scratch drafts. Never use `Add-Content`,
  `Set-Content`, `Out-File`, `Get-Content`, `Get-Item`, `echo`, `cat` or redirection (`>`) for that.
  To check whether a file exists or changed, use the file tools too.
- **Don't set environment variables or the console encoding, and don't filter output** with
  `Select-String`, `Select-Object`, `grep`, `head` or `2>&1`. UTF-8 is set once on the user's
  computer (`PYTHONUTF8=1`); if output still looks garbled, say so instead of fixing it per command.
- **Known harmless output on Windows:** lines about *zmq*, *Proactor* (event loop), *Kernel is
  running over TCP*, *CurveZMQ* or *RemoteException* during a notebook run. Ignore them; only the
  final error, if any, matters.
- **If a listed command fails for a reason outside the code** (e.g. *Access is denied*, a locked
  file, a missing tool), stop and report the error with its message. Don't work around it with
  other paths, folders or options; the user decides how to fix it.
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

- Code, markdown, plans, reviews, the project's `project.md`, figure files.
- The output of **checkpoint cells**, read with the checkpoint readout command (below).
- Schema information the user gives you (table and column names, types, definitions, sizes).
- Aggregates: counts, rates, means, quantiles, model metrics, feature importance, where every
  group has at least the minimum group size from the project's `project.md` (default 10).

## Commands (work on Windows PowerShell, macOS and Linux)

All commands run from the **ticket's worktree root**, `wt/<KEY>-<slug>/` (**ds-ticket**). From there
the ticket folder is `../../tickets/<KEY>/`. `<nb>` is the notebook name without extension.
They assume the project uses uv. If it doesn't (conda, plain pip), ask the user which
environment to use, run the same tools as `python -m jupytext ...` and
`python -m nbconvert ...` from that environment, and ask before installing anything into it.

Every tool runs as `python -m <tool>`: on managed Windows laptops the tools' own `.exe` launchers
in a `.venv` can be blocked (*Access is denied*), while `python -m` works.

Read the code of a notebook, without outputs:
```
uv run --with jupytext python -m jupytext --to py:percent --output - notebooks/<nb>.ipynb
```

Draft a NEW notebook: write `../../tickets/<KEY>/private/scratch/<nb>.py` (jupytext percent format), then
```
uv run --with jupytext python -m jupytext --to ipynb --output notebooks/<nb>.ipynb ../../tickets/<KEY>/private/scratch/<nb>.py
```

Change an EXISTING notebook (keeps the user's outputs):
```
uv run --with jupytext python -m jupytext --to py:percent --output ../../tickets/<KEY>/private/scratch/<nb>.py notebooks/<nb>.ipynb
# edit ../../tickets/<KEY>/private/scratch/<nb>.py
uv run --with jupytext python -m jupytext --to ipynb --update --output notebooks/<nb>.ipynb ../../tickets/<KEY>/private/scratch/<nb>.py
```

Run a notebook privately (outputs go to the ticket's `private/runs/`, never into the deliverable):
```
uv run --with nbconvert --with ipykernel python -m nbconvert --log-level=ERROR --to notebook --execute --output-dir ../../tickets/<KEY>/private/runs notebooks/<nb>.ipynb
```
It runs in the project's own environment, with the notebook's folder as working directory.
On failure the terminal shows the failing code line and the error type and message: use those
to fix the code. If the message contains data values, don't repeat them anywhere.

Read the **checkpoint readout** after a successful run: it prints only the text printed by cells
tagged `checkpoint`, nothing else from the run:
```
uv run --no-project --with nbformat python -c "import nbformat,sys; nb=nbformat.read(sys.argv[1],4); [print(''.join(o.get('text',''))) for c in nb.cells if 'checkpoint' in c.metadata.get('tags',[]) for o in c.get('outputs',[]) if o.get('output_type')=='stream']" ../../tickets/<KEY>/private/runs/<nb>.ipynb
```

## Notebooks that run on SageMaker (`runs_on: sagemaker`)

Some data is only reachable on AWS. Then the plan says `runs_on: sagemaker`: the code is written
here, in the worktree, and the user runs it in SageMaker's Code Editor, in their own clone of the
same repository. The code travels through GitLab on the ticket's branch.
- **Never run the notebook** and never read a checkpoint readout here: there's no run to read.
  Check the code you can check without data (syntax, imports, the asserts and checkpoint cells
  are in place) and convert the draft as usual.
- **Hand over the run:** commit the notebook (and `figures/` changes if any) on the ticket's
  branch and push it, both only with the user's OK. Then ask the user to: `git pull` in their
  SageMaker clone (on the ticket's branch), run the whole notebook there, and report per
  checkpoint **only the outcome label** (`D1: A`, or *inconclusive*) and whether every assert
  passed. On an error: only the error type and the failing line of code, after checking it holds
  no data values. Never ask for numbers, tables, outputs or screenshots of results.
- **Record** the reported outcome in the plan's *Progress* table and the log as the label only.
- **Before you change anything** (every new chat, and after the user worked in SageMaker): run
  `git -C <worktree> pull --ff-only`. If it can't fast-forward, stop and ask the user to sort it
  out; never merge, rebase or force anything yourself. Edit in one place at a time: the user
  pushes from SageMaker before you continue, and you push before they run.
- In SageMaker, the user commits notebooks without outputs (nbstripout as a git filter in that
  clone). Their placeholders are filled in there, then committed and pushed, and pulled here.

## Checkpoint cells

A checkpoint cell is how the notebook tells the agent what the data says, at a decision point in
the plan. In jupytext percent format it starts with `# %% tags=["checkpoint"]`. It:
- computes the plan's decision metric and applies the plan's decision rule, both written as
  constants in section 1 (e.g. `D1_THRESHOLD_PP = 5.0`);
- prints at most ~10 short lines: `CHECKPOINT D<n> | outcome: <A/B/...>`, the rule, then the
  aggregated numbers behind the decision and the size of the smallest group;
- prints only aggregates over groups of at least the minimum group size; never rows, identifiers,
  free text, or minimum/maximum of raw values; rounded numbers only;
- uses `print`, never a displayed DataFrame (the readout only reads printed text).

Checkpoint cells stay in the delivered notebook: for a reader they're a short, honest summary of
each decision. Never read any other cell's output, even if it would be convenient.

Delete the scratch file when done: `rm ../../tickets/<KEY>/private/scratch/<nb>.py` (macOS/Linux) or
`Remove-Item ../../tickets/<KEY>/private/scratch/<nb>.py` (PowerShell). The project branch must end
with only `.ipynb` notebooks.

## Debugging without seeing data

When a run fails or results look wrong, read `references/debugging.md` in this skill's folder.
