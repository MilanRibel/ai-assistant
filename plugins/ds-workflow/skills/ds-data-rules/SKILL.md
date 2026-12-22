---
name: ds-data-rules
description: "The rules for working with notebooks on real data without the LLM seeing raw data, and the exact commands to read, draft, run and debug notebooks and read only the aggregated checkpoint output. Use whenever an agent reads, writes, runs or debugs a notebook."
---

# Data rules: the LLM never sees raw data

No tool enforces these rules; they depend on you following them exactly. If a task can't be done
within them, stop and ask the user. Never work around them.

## Never

- Open data files (`.parquet`, `.csv`, `.xlsx`, `.duckdb`, `.pkl`, ...) or folders that hold data.
- Open a `.ipynb` file directly (outputs may hold data), anything in `tickets/<KEY>/private/runs/`
  (executed copies), or any cell's output. Read notebooks only with the code-only command below;
  learn from a run only through the **checkpoint readout**.
- Run notebook cells in the editor, or ad-hoc code on data (`python -c`, `duckdb`, `head`, `cat`,
  `Get-Content`). The checkpoint readout is the only `python -c` you run.
- Put row-level values, identifiers or free text anywhere: checkpoint output, figures, error or
  assert messages, plans, reviews, logs, MR texts, slides. Never copy values from an error message.

## Allowed

Code, markdown, plans, reviews, `project.md`, figure files; schema information the user gives
(tables, columns, types, sizes); the checkpoint readout; aggregates (counts, rates, means,
quantiles, model metrics, feature importance) over groups of at least the minimum group size in
`project.md` (default 10).

## The terminal

- **Only the commands in this skill and its references** (plus the git and glab commands in
  **ds-mr-writing**, the deck build in **ds-notebook-to-pptx** and the ticket commands in
  **ds-ticket**), **exactly in the form shown**: the user's approval rules allow those forms.
- **One command per call:** no `;`, `&&`, `||` or `|`, no `cd` or `Set-Location` in front.
- **Read and write files with the editor's file tools**, never with `Get-Content`, `Set-Content`,
  `Add-Content`, `Out-File`, `echo`, `cat` or `>`. That includes checking whether a file exists.
- **No environment variables, console encoding or output filters** (`Select-String`, `grep`,
  `head`, `2>&1`). If output looks garbled, say so.
- **Harmless on Windows:** lines about *zmq*, *Proactor*, *Kernel is running over TCP*,
  *CurveZMQ* or *RemoteException* during a run. Only the final error matters.
- **A command fails for a reason outside the code** (*Access is denied*, a locked file, a missing
  tool), **a run hangs, fails twice the same way or leaves files behind:** stop and report it. No
  workarounds, no clean-up of your own, don't open those files.
- **Never** stop, kill, restart or inspect processes, environment variables or system settings
  (they can hold passwords and tokens); never run nbstripout or another tool that rewrites
  notebooks; never install packages (`uv add`, `pip install`): tools come with `uv run --with`,
  and a package the notebook needs is the user's call.

## Read a notebook's code

From the ticket's worktree root `wt/<KEY>-<slug>/` (`<nb>` is the name without extension):
```
uv run --with jupytext python -m jupytext --to py:percent --output - notebooks/<nb>.ipynb
```

## When you write, run or debug a notebook

Read `references/notebooks.md` in this skill's folder: the draft, update, run and readout
commands, checkpoint cells and debugging. If the plan says `runs_on: sagemaker`, read
`references/sagemaker.md` instead of running anything.
