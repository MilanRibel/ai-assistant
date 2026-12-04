---
name: ds-analysis-notebook
description: Structure, story and conventions for analysis notebooks - four fixed sections, one subsection per business question, asserts as sanity checks, results-only RESULTS dict. Use when creating, editing or reviewing an analysis notebook from an approved plan.
---

# Analysis notebook

Start from `assets/analysis_template.py` (jupytext percent format, next to this file).

## Non-negotiables

1. **Standalone.** One notebook, no project modules, no separate test files. Everything it
   needs is in sections 1–2. Third-party packages are fine (add them with `uv add`).
2. **Four sections, in this order, with these exact headings:**
   `## 1. Imports & Config` · `## 2. Helper functions` · `## 3. Data loading and Preprocessing` · `## 4. Analysis`
3. **The story is the plan's business questions.** Section 4 has one subsection per question,
   in plan order: `### 4.k Qk: <question text from the plan>`, then the code, then one line
   `**Answer Qk:** ...`. The last subsection is `### 4.n Answers to the business questions`
   with a two-column table. No analysis that doesn't serve a Q; no Q without an answer.
4. **Little markdown.** Title + business case + Q list at the top, section headings, question
   headings, answer lines. Add a note only where a choice isn't obvious from the code
   (e.g. why a population filter exists). No narrating code.
5. **Asserts are the tests.** Put them right after the step they protect, with a message:
   grain uniqueness, keys not null, value ranges/allowed codes, date window respected,
   row count unchanged after joins (or changed by the expected amount), no empty groups.
6. **RESULTS holds the answers.** Every Q writes its aggregated result to
   `RESULTS["qk_<name>"]`: DataFrames with a count column `n` (every group ≥ 10) or
   label + value tables (feature/bin/segment names), and scalars. Never rows or identifiers.

## Code style

- Config constants in UPPER_CASE in section 1 (paths, dates, thresholds, seed). No magic
  numbers further down.
- Helpers: small, pure, docstring of one line, defined only in section 2.
- Push heavy aggregation to SQL/DuckDB when data is large; don't pull 100M rows into pandas
  to compute a group mean.
- Display only aggregates in cells (the last expression of a cell = the Q's result table).
  No `df.head()` / `print(df)` in the committed notebook.
- Deterministic: set seeds; sort before `head`/`tail`.

## How to build it (implementer)

1. Copy the template to `notebooks/<slug>.py` (path from the plan's `notebook:` field).
2. Fill sections 1–3 from the plan's Data and Sanity checks; section 4 from the Q list.
3. Pair it: `jupytext --set-formats ipynb,py:percent notebooks/<slug>.py`. The user opens the
   `.ipynb`; you only ever edit the `.py`.
4. Run with **ds-safe-execution** until it passes; fix asserts that fail by fixing the logic or,
   if the assumption was wrong, by asking the user (never by deleting the assert).
5. Fill the `**Answer Qk:**` lines from the validated RESULTS, in plain language with the
   key number. Then set the plan's `status: implemented`.
