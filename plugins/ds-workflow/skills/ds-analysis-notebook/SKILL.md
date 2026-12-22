---
name: ds-analysis-notebook
description: "How to write an analysis notebook that tells a story - four fixed sections, context-rich markdown, commented human-readable code, presentation-ready figures, checkpoint cells at the plan's decision points, and placeholders for numbers in the text. Use when creating, editing or reviewing an analysis notebook from an approved plan."
---

# Analysis notebook: a story, not a list of answers

The reader is a colleague or a business stakeholder who didn't ask the questions and doesn't
use AI. Reading the notebook top to bottom, they should understand **why** we looked, **what**
we found, **what it means**, and **how sure** we are, without reading the code. The plan's
business questions decide *what* the story covers; they are not the story's headings.

## Fixed structure

0. **Title and introduction** (markdown, before section 1):
   - *Why this notebook*: the business situation and the decision it supports (3–6 sentences).
   - *What you'll find*: the storyline in 3–5 short bullets, written as a narrative.
   - *Key findings*: 3–5 bullets, numbers as placeholders (below). Written last, placed first.
1. `## 1. Imports & Config`: paths, constants with a comment on each, figure style (**ds-figures**).
2. `## 2. Helper functions`: small functions with a docstring and comments, `save_figure`.
3. `## 3. Data loading and Preprocessing`: markdown first explains sources, population and
   definitions and *why* each filter exists; code with sanity asserts after every load, filter
   and join; a short markdown recap of what we now have.
4. `## 4. Analysis`: the story. Subsections with **descriptive headings** that follow the
   storyline (e.g. `### 4.2 Young members leave most often`), not "Q1", "Q2".
   Each subsection follows the same rhythm:
   - **Intro** (markdown, 2–5 sentences): why this step, what we look at and how.
   - **Code**: commented, aggregates only.
   - **Figure**: at least one per business question. Choose the chart type with the chooser in
     **ds-figures** (the plan names it) and start from its example in `chart-guide.md`.
   - **Checkpoint** (only at a decision point in the plan): a cell tagged `checkpoint` that
     applies the plan's decision rule and prints the outcome (**ds-data-rules**).
   - **Interpretation** (markdown, 2–6 sentences): what we see (numbers as placeholders), what it
     means for the business, and how it leads to the next step. Write the version for the
     outcome that came out, as the plan describes it.
   - Add `<!-- plan: Q2 -->` at the top of the intro: invisible when rendered, but it lets the
     reviewer check that every plan question is covered.
   - The last subsection is **Conclusions and next steps**: the story in one paragraph,
     implications or recommendations, caveats and limitations, open questions.
   - Steps of branches that weren't taken are not built. One sentence where the story turns says
     why: "Because the gap between age groups stays below the agreed 5 pp, we look at tenure instead."

## Markdown rules

- Plain language for a business-literate reader. Explain terms the first time ("stint: one
  uninterrupted membership period").
- Short paragraphs: 2–6 sentences. No walls of text, and don't narrate what the code does.
- **Numbers in the text are placeholders** that the user fills in after running the notebook:
  `{{churn rate of the 18-25 group, %}}`. Say exactly which number and unit. Never write a
  number into the text yourself, not even one from a checkpoint, and never estimate one.
  Constants and thresholds from the plan (e.g. "5 pp") may be written out.
- Be honest about uncertainty: small groups, data issues, correlation vs. causation.

## Code rules: readable for a colleague, still efficient

- **A comment above every logical block** that explains *why* (the intent), not what the syntax does.
- **Names in full words**: `members_per_sector`, not `mps`; no single letters except `i` in loops.
- **Short pieces**: a cell does one thing (≤ ~30 lines); a function does one job (≤ ~25 lines,
  one-line docstring). Break long method chains into named intermediate steps (max ~4 chained calls).
- **No magic numbers**: every threshold, date and path is a constant in section 1 with a comment.
- **Efficient where it matters**: aggregate in DuckDB/SQL or vectorised pandas; load only the
  columns you need; no Python loops or `apply` over large tables; don't copy big DataFrames.
- **Asserts as sanity checks**, with a message that states the expectation in words and never
  shows data values: `assert not members.duplicated(["member_id", "snapshot_date"]).any(), "expected one row per member per month"`.
- **Display only aggregates**; never `df.head()` or `print(df)` of member rows.
- Standalone: no project modules or test files; third-party packages are fine.

## Template

When you draft a new notebook, read `references/template.md` in this skill's folder and follow it.

## How to build it (implementer)

Build **iteratively, one decision point at a time**, following the plan's decision tree (the
loop is in the **ds-notebook-implementer** agent):
1. Draft `../../tickets/<KEY>/private/scratch/<nb>.py`: introduction, sections 1–3, and section 4
   up to and including the first checkpoint. Convert, run privately, fix errors until it runs
   with all asserts passing (**ds-data-rules**).
2. Read the checkpoint readout, report the outcome to the user and wait for their OK.
3. Add the steps of the confirmed branch, up to the next checkpoint (or the conclusions), with
   `--update`, and run again. Repeat.
With `runs_on: sagemaker` the user runs it in SageMaker and reports the outcomes (**ds-data-rules**).
4. At the end: write the conclusions and key findings for the path taken, with placeholders, check
   every figure against **ds-figures**, and delete the scratch file.
