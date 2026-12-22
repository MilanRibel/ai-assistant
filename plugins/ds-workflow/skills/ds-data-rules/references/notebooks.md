# ds-data-rules: writing, running and debugging notebooks

## Commands

All run from the ticket's worktree root `wt/<KEY>-<slug>/`; the ticket folder is then
`../../tickets/<KEY>/`. Every tool runs as `python -m <tool>` (on managed Windows laptops the
`.exe` launchers in a `.venv` can be blocked). They assume the project uses uv; if it doesn't, ask
the user which environment to use, run the same `python -m` tools from it, and ask before
installing anything into it.

Draft a NEW notebook: write `../../tickets/<KEY>/private/scratch/<nb>.py` (jupytext percent format), then
```
uv run --with jupytext python -m jupytext --to ipynb --output notebooks/<nb>.ipynb ../../tickets/<KEY>/private/scratch/<nb>.py
```

Change an EXISTING notebook (keeps the user's outputs): export, edit the scratch file, update:
```
uv run --with jupytext python -m jupytext --to py:percent --output ../../tickets/<KEY>/private/scratch/<nb>.py notebooks/<nb>.ipynb
uv run --with jupytext python -m jupytext --to ipynb --update --output notebooks/<nb>.ipynb ../../tickets/<KEY>/private/scratch/<nb>.py
```

Run privately (outputs go to `private/runs/`, never into the deliverable; the project's own
environment, the notebook's folder as working directory):
```
uv run --with nbconvert --with ipykernel python -m nbconvert --log-level=ERROR --to notebook --execute --output-dir ../../tickets/<KEY>/private/runs notebooks/<nb>.ipynb
```
On failure, fix the code from the failing line and the error type and message; never repeat data
values that appear in it.

The **checkpoint readout**, after a successful run (prints only what `checkpoint` cells printed):
```
uv run --no-project --with nbformat python -c "import nbformat,sys; nb=nbformat.read(sys.argv[1],4); [print(''.join(o.get('text',''))) for c in nb.cells if 'checkpoint' in c.metadata.get('tags',[]) for o in c.get('outputs',[]) if o.get('output_type')=='stream']" ../../tickets/<KEY>/private/runs/<nb>.ipynb
```

When done, delete the scratch file with the file tools, or `Remove-Item ../../tickets/<KEY>/private/scratch/<nb>.py`
(PowerShell) / `rm` (macOS, Linux). The branch ends with only `.ipynb` notebooks.

## Checkpoint cells

How the notebook tells the agent what the data says at a decision point. In percent format it
starts with `# %% tags=["checkpoint"]`. It:
- computes the plan's decision metric and applies its rule, both as constants in section 1
  (e.g. `D1_THRESHOLD_PP = 5.0`);
- prints at most ~10 short lines with `print` (never a displayed DataFrame):
  `CHECKPOINT D<n> | outcome: <A/B/...>`, the rule, the aggregates behind it, the smallest group;
- prints only rounded aggregates over groups of at least the minimum group size; never rows,
  identifiers, free text, or the minimum or maximum of raw values.

Checkpoint cells stay in the delivered notebook as an honest summary of each decision. Never read
any other cell's output, even when it would be convenient.

## Debugging without seeing data

Add a temporary checkpoint cell that describes the problem in aggregates (e.g. the number and
share of values that fail to parse, their minimum and maximum length, how many contain a comma),
run, read the readout, and remove the cell once fixed. Never print the failing values.
