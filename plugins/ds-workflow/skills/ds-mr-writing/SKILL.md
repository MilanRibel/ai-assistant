---
name: ds-mr-writing
description: "Create GitLab merge requests for data science work and read or comment on other people's MRs with the glab CLI - readiness checks, description template, posting comments only after approval. Use when opening an MR, writing an MR description, reading an MR to review it, or posting review comments."
---

# GitLab merge requests (glab)

Prerequisite: `glab auth status` shows the user is logged in to the team's GitLab.
All working files go in `.ai/mr/`, which is gitignored.

## Creating an MR

1. **Ready?** The plan has `status: reviewed` and the review has no open blockers.
2. **What goes in:** only deliverables, meaning the notebook(s) and `figures/<nb>/`. Never
   anything from `.ai/`. Check with `git status` and show the user the file list.
3. **Branch and commit:** if on the default branch, `git switch -c analysis/<slug>` (or `model/...`).
   Commit with a message that says what and why. Wait for the user's OK before pushing.
4. **Description:** write `.ai/mr/<slug>.md` from the template below. The *Why* and the scope come
   from the use-case brief, written so a reviewer without AI understands them. Numbers only from
   `.ai/results/<nb>.json`. It must make sense to a reviewer who doesn't use AI: don't refer to
   plans or files in `.ai/`.
5. **Open as draft:** `glab mr create --draft --push --title "<title>" --description "<text>"`.
   Pass the description file's content as the `--description` text. In bash:
   `--description "$(cat .ai/mr/<slug>.md)"`; in PowerShell: `--description (Get-Content .ai/mr/<slug>.md -Raw)`.
   Only mark the MR ready when the user asks.
6. Set the plan's `status: mr-open` and add `mr: <url>`.

### Description template

```markdown
## Why
<business case in 2-3 sentences>

## What we found
<the storyline in 3-5 bullets with the key numbers>

## What's in this MR
- `notebooks/<nb>.ipynb`: <one line>
- `figures/<nb>/`: <n> figures used in the presentation

## How it was checked
- Sanity checks in the notebook: <main asserts in plain words>
- Reviewed for: story, readability, figures, leakage, privacy

## For the reviewer
<where to look first, known limitations, decisions you'd like challenged>
```

## Reviewing someone else's MR

1. Read the MR: `glab mr view <id> --comments` and `glab mr diff <id>`.
   - Notebooks in the diff: if the diff shows cell outputs, stop reading that file and read its
     code instead, from a temporary checkout of the MR branch inside `.ai/`:
     `git fetch origin <branch>` then `git worktree add .ai/scratch/mr-<id> origin/<branch>`,
     then the code-only command from **ds-data-rules** on `.ai/scratch/mr-<id>/notebooks/<nb>.ipynb`.
     Clean up afterwards with `git worktree remove .ai/scratch/mr-<id>`.
     Committed outputs are themselves a finding (privacy).
   - Never open data files that are part of an MR. Just list them as a finding.
2. Review with **ds-review-checklist**, using the context in `.ai/mr/mr-<id>/context.md`.
3. Write `.ai/mr/mr-<id>/comments.md` (front matter `status: draft`), addressed to the author:
   constructive, concrete, with section or cell references.
4. The user reviews it (**ds-plannotator**) and sets `status: approved`. Only then post:
   `glab mr note <id> --message "<text>"`, passing the comment text the same way as the
   description above.
