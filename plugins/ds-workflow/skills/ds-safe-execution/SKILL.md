---
name: ds-safe-execution
description: How to run notebooks on real data without the LLM ever seeing rows - execute with run_notebook.py, read only validated RESULTS, debug from redacted errors. Use whenever a notebook must be executed, a result inspected, or a data error debugged.
---

# Safe execution: results only, never data

Raw data never reaches the model. In repos with a `ds-workflow.toml` the plugin's data-guard
hook enforces this: reading data files, reading notebooks that contain outputs, running
notebook cells in the editor, and arbitrary terminal commands are denied. If the hook denies
something, don't look for a way around it — change the notebook instead.

## Run a notebook

```bash
uv run python <this skill's folder>/scripts/run_notebook.py notebooks/<slug>.py --tag <short-tag>
```

`<this skill's folder>` is the directory containing this SKILL.md; use its absolute path.
One-time setup in the project: `uv add --dev nbclient nbformat ipykernel jupytext`.

You get back:
- status and seconds per notebook section
- the validated `RESULTS` (as markdown tables) — also saved in `runs/<run>/results.json` and `results.md`
- on failure: the failing cell's **code**, the exception type and a **redacted** message
  (quoted values that are not in the notebook's source are replaced by `<redacted>`)

The executed notebook with all outputs is saved in `.private_logs/` for the user only.

## What RESULTS may contain

| Allowed | Blocked (and the fix) |
|---|---|
| table with count column `n`, every group ≥ 10 | groups with n < 10 → fold into "other" |
| label + numbers table (feature / bin / segment names) | numbers without label or n → add one |
| scalars, short dicts, numeric lists ≤ 24 | lists of strings/flags → aggregate |
| | identifier-like columns (`*_id`, name, address, iban, birth date …) → aggregate them away |
| | free text > 80 chars → a category or a count |

## Debugging without seeing data

Describe the problem in aggregates and put that in RESULTS temporarily:

```python
bad = df[~df["amount"].astype(str).str.fullmatch(r"-?\d+(\.\d+)?")]
RESULTS["debug_amount"] = {"n_bad": len(bad), "share_bad": len(bad) / len(df),
    "has_comma": int(bad["amount"].astype(str).str.contains(",").sum()),
    "len_min": int(bad["amount"].astype(str).str.len().min())}
```

Remove debug entries before the notebook is marked implemented.

## Never

- `print(df)`, `df.head()`, `display(df)` of rows — not even "just to check"
- write rows to `.txt`/`.md`/`.json` files to read them afterwards (that is still a leak)
- copy values from an error message into chat or code
