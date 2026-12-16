---
name: ds-review-checklist
description: "Checklist and report format for reviewing data science notebooks and merge requests - story, readability, figures, sanity checks, correctness and leakage, and data privacy. Use when reviewing your own notebook before an MR or someone else's MR."
---

# Data science review

For a plan with `type: task`, use only section 0 and the **task** section at the end; the other
sections are for notebooks.

Review the plan, the notebook's code and markdown (read with **ds-data-rules**), the checkpoint
readout and the figure files. Never look at data or at other output in `tickets/<KEY>/private/runs/`.
Every finding has a severity, a location (section or cell), what's wrong, why it matters, and the fix.

Severity: **blocker** (wrong conclusion, leakage, privacy) · **should-fix** (unclear, fragile,
misleading, missing check) · **nit** (style).

## 0. Fits the use-case brief
- The notebook answers the business questions in the brief (`tickets/<KEY>/brief.md`), for the
  population and period in scope, with the definitions written there.
- Nothing out of scope is presented as a finding; deviations from the brief are in its decision
  log, decided by the user.
- The conclusions speak to the decision and the users named in the brief.

## 1. Story
- The introduction explains why the notebook exists and states the key findings with numbers.
- **No `{{placeholder}}` is left** (blocker): the user fills them in before the review. Numbers in
  the text are consistent with each other and with the checkpoint readout.
- Section 4 reads as one storyline with descriptive headings, not "Q1 → answer" blocks.
- Every plan question is covered: find its `<!-- plan: Qk -->` marker and check the answer is there.
- Each step has an intro (why and how), a figure and an interpretation (what we see, what it means).
- **The decision tree was followed:** every checkpoint applies the plan's rule with the plan's
  constants, its outcome matches the plan's *Progress* table, the steps built are the ones of that
  branch, and the interpretation fits the outcome. A deviation is only fine if the brief's
  decision log records the user's choice.
- The conclusions follow from the results, and the caveats are honest.

## 2. Readability (could a colleague without AI maintain this?)
- A comment above every logical block, explaining the intent.
- Clear names in full words; short cells and functions with docstrings; no long method chains.
- Constants in section 1 with comments; no magic numbers further down.
- Markdown in plain language, short paragraphs, terms explained the first time.
- Not overly long: nothing that doesn't serve the story.

## 3. Figures (check against ds-figures)
- Title states the message; labels and units; footnote with source, period and n.
- One message, one highlight colour, values labelled, sorted, honest axes.
- The chart type fits the message per the ds-figures chooser (trends as lines, changes as slope
  charts, distributions as histograms or box plots, ...), not bar charts by default.
- At least one figure per business question, saved to `figures/<nb>/` in story order.
- If a house style is set in the project's `project.md`: colours, fonts, title rules and number format follow it.

## 4. Sanity checks
- Asserts after every load, filter and join: grain, keys, ranges, date window, row counts.
- Assert messages state the expectation in words and show no data values.
- No assert removed or weakened to make the notebook pass.

## 5. Correctness and leakage
- Population, definitions and reused logic match the plan.
- Joins can't duplicate rows silently; time filters never use future data.
- No features that are consequences of the target.
- Training: time-based split with a gap, censored periods removed, tuning only on validation,
  baselines present, metrics per period at the list size, differences bigger than the noise.
- Rates shown with their n; small groups not over-interpreted; no causal claims from correlations.

## 6. Efficiency
- Heavy aggregation in DuckDB/SQL or vectorised pandas; only needed columns loaded; no loops over rows.

## 7. Privacy (blocker)
- Only aggregates displayed, saved or plotted; every group at least the minimum group size.
- No identifiers or personal fields in checkpoint output, figures or text; checkpoints print only
  aggregates over groups of at least the minimum size.
- No data written into the project repository; nothing AI-related in the project repository (only
  the notebooks and figures change there).

## Report

Write `tickets/<KEY>/review.md` (own work) or `mr-reviews/<repo>-mr-<id>/comments.md` (MR review):

```markdown
---
target: <plan path or MR !id>
status: draft            # the user sets approved
verdict: ready | ready-with-fixes | not-ready
---
## Summary
<2-3 lines: does the notebook tell the story and answer the questions? main risks>

## Findings
- [ ] **blocker** §4.2 — <what> — <why it matters> — <fix>
- [ ] **should-fix** ...
- [ ] **nit** ...
```

The reviewer sets the plan to `status: changes-requested` when there are findings, and to
`status: reviewed` when the verdict is `ready`. The implementer ticks findings off (`[x]`) with
a short note and sets the plan back to `implemented` for a re-check. The user may mark a finding
`→ won't fix: <reason>`; respect that.

## Task plans (type: task): the findings report
- Every question from the plan has an answer, or an explicit "unknown, because ...".
- Every finding has a source (page link, repo path and commit, input file) and a confidence
  (*confirmed*, *documented*, *unclear*); nothing rests on an unnamed source (**ds-sources**).
- Every plan step is done or its skip is explained; every decision point is in the plan's
  *Progress* table with the user's OK; the stop rule was respected.
- Conflicts between sources are listed, with what would settle them; open points name who can
  settle them.
- No data values, identifiers or long copied passages; nothing was written to Confluence, Jira,
  GitLab or a platform.
- The summary at the top answers the goal in a few lines for a reader who reads nothing else.
