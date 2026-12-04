---
name: ds-review-checklist
description: Checklist and report format for reviewing data science notebooks and merge requests - story vs. business questions, notebook structure, sanity asserts, leakage, splits, metrics, privacy and code quality. Use when reviewing your own notebook before an MR or someone else's MR.
---

# Data science review

Review **code, plan and recorded results** (`runs/*/results.md`). Never ask for or look at data.
Every finding: severity, location (`file:line` or section), what is wrong, a concrete failure
scenario, and the fix.

Severity: **blocker** (wrong answer, leakage, privacy) · **should-fix** (fragile, misleading,
missing check) · **nit** (style).

## 1. Story (blocker if broken)
- Every business question in the plan has a `### 4.k Qk:` subsection, in order, and a
  `**Answer Qk:**` line that is backed by an entry in RESULTS.
- The answer actually answers the question asked (not a neighbouring one), with the key number.
- No analysis that serves no question. The answers table at the end matches the answer lines.
- Numbers in answer lines match `runs/<latest>/results.json`.

## 2. Structure
- Exactly the four sections, in order: Imports & Config · Helper functions · Data loading and
  Preprocessing · Analysis.
- Standalone: no imports of project modules, no separate test files; config constants in
  section 1, helpers only in section 2.
- Markdown only where needed; no narrated code.

## 3. Sanity checks
- Asserts after loading and after every filter/join: grain, keys, ranges, date window, row counts.
- Asserts have messages. No assert removed or weakened to make the notebook pass.

## 4. Correctness and leakage
- Population filters match the plan; definitions match the plan.
- Joins can't duplicate rows silently; time filters use `<= snapshot` (no future data).
- Features that are consequences of the target (end dates, closing reasons, final events).
- Training: time-based split with gap ≥ horizon, censored periods removed, tuning only on
  validation, baselines present, metrics per period at the actionable list size, variant
  differences larger than period-to-period noise.
- Statistics: rates with their `n`; small groups not over-interpreted; correlation not
  presented as causation.

## 5. Privacy (blocker)
- No row-level output in cells (`head()`, `print(df)`, `display`), no identifiers or
  personal fields in RESULTS, no data written into the repo, notebook committed without
  outputs, no credentials or personal data in code.

## 6. Code quality
- Seeds, deterministic ordering; no hidden state from cell execution order (runs top to bottom).
- Heavy aggregation in SQL/DuckDB where data is large; readable names; no dead code.

## Report format

Write `reviews/<plan-slug>.review.md` (own work) or the comments file (MR review):

```markdown
---
target: <plan path or MR !id>
status: draft            # the user sets approved
verdict: ready | ready-with-fixes | not-ready
---
## Summary
<2-3 lines: does the notebook answer the business questions? main risks>

## Findings
- [ ] **blocker** notebooks/x.py §4.2 — <what> — <failure scenario> — <fix>
- [ ] **should-fix** ...
- [ ] **nit** ...
```

The implementer ticks findings off (`[x]`) as it fixes them.
