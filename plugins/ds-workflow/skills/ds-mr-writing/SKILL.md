---
name: ds-mr-writing
description: Create GitLab merge requests for data science work and fetch or comment on other people's MRs via glab, with notebook outputs stripped and comments posted only after approval. Use when opening an MR, writing an MR description, reading an MR to review it, or posting review comments.
---

# GitLab merge requests (glab)

All GitLab actions go through `scripts/glab_mr.py` next to this file (use its absolute path).
Raw `glab` is only allowed for `glab mr view|list` and `glab auth status`.
Prerequisite: `glab auth status` shows the user is logged in to the team's GitLab instance.

## Creating an MR

1. Check readiness: plan `status: reviewed`, no open blockers in the review file,
   `git status` clean apart from intended files, notebook `.ipynb` has no outputs
   (nbstripout) — only the `.py` and the plan/review files need to be in the MR.
2. Branch: `git switch -c <type>/<slug>` if still on the default branch
   (`analysis/…`, `model/…`, `fix/…`). Commit with a message that says what and why.
3. Write the description to `mr/<slug>.md` from the template below, using the plan, the review
   and `runs/<latest>/results.md` (aggregates only).
4. `python3 <skill>/scripts/glab_mr.py create --title "<title>" --description-file mr/<slug>.md --push`
   Opens as **draft** by default (`--ready` only when the user asks). Add `--target <branch>` if
   the default branch isn't the target.
5. Set the plan's `status: mr-open` and add the MR URL to the plan front matter (`mr:`).

### Description template

```markdown
## Why
<business case in 2 lines> — plan: `plans/<file>.plan.md`

## Business questions and answers
| Q | Answer |
|---|---|
| Q1 <question> | <answer with key number> |

## What's in this MR
- `notebooks/<slug>.py` (+ paired .ipynb without outputs)
- <other files>

## How it was checked
- Sanity asserts: <list the main ones>
- Review: `reviews/<file>.review.md` — verdict <…>, <n> findings fixed
- Last run: `runs/<run>/` (<date>, <duration>)

## Reviewer notes
<where to look first, known limitations, decisions you want challenged>
```

## Reviewing someone else's MR

1. `python3 <skill>/scripts/glab_mr.py fetch --mr <iid> --out reviews/mr-<iid>`
   → `mr.md` (title, author, branches, description) and `diff.md` (changes; notebooks shown as
   code with outputs stripped; data files skipped).
2. Review with **ds-review-checklist** and the context from `reviews/mr-<iid>/context.md`.
3. Write `reviews/mr-<iid>/comments.md` with front matter `status: draft`.
4. The user reviews it (**ds-plannotator**) and sets `status: approved`.
5. `python3 <skill>/scripts/glab_mr.py note --mr <iid> --file reviews/mr-<iid>/comments.md`
   — refuses unless `status: approved`. Posts one review comment on the MR.

Line-level comments are not posted automatically; reference `file:line` in the comment text.
