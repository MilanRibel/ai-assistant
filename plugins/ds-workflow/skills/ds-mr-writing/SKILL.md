---
name: ds-mr-writing
description: "Create GitLab merge requests for data science work and read or comment on other people's MRs with the glab CLI - readiness checks, description template, posting comments only after approval. Use when opening an MR, writing an MR description, reading an MR to review it, or posting review comments."
---

# GitLab merge requests (glab)

Prerequisite: `glab auth status` shows the user is logged in to the team's GitLab.
Working files go in the project folder of the workspace (`tickets/<KEY>/` or `mr-reviews/`), never in the repository.
Run git and glab commands from the ticket's worktree `wt/<KEY>-<slug>/` (**ds-ticket**).

## Creating an MR

1. **Ready?** The plan has `status: reviewed` and the review has no open blockers.
2. **What goes in:** only deliverables, meaning the notebook(s) and `figures/<nb>/`. Never
   anything from the workspace. Check with `git status` in the worktree and show the user the file list.
3. **Branch and commit:** the ticket's branch `<KEY>-<slug>` already exists in its worktree
   (**ds-ticket**); never commit to the default branch. Commit with a message that starts with
   the ticket key and says what and why (`DS-123: add CLV scenario analysis`). Wait for the
   user's OK before pushing.
4. **Description:** write `tickets/<KEY>/mr.md` from the template below. The *Why* and the scope come
   from the use-case brief, written so a reviewer without AI understands them. Numbers only from the
   notebook's text, after the user has filled in its placeholders. It must make sense to a reviewer who doesn't use AI: don't refer to
   plans or files in the workspace.
5. **Open as draft:** `glab mr create --draft --push --title "<KEY>: <title>" --description "<text>"`.
   The ticket key in the title and branch lets GitLab and Jira link them; don't update Jira yourself.
   Pass the description file's content as the `--description` text. In bash:
   `--description "$(cat tickets/<KEY>/mr.md)"`; in PowerShell: `--description (Get-Content tickets/<KEY>/mr.md -Raw)`.
   Only mark the MR ready when the user asks.
6. Set the plan's `status: mr-open` and add `mr: <url>`.

### Description template

```markdown
## Why
<business case in 2-3 sentences>

## What we found
<the storyline in 3-5 bullets, with the numbers from the notebook's text>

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
     code instead, from a temporary worktree of the MR branch (from the project root):
     `git -C repos/<repo> fetch origin <branch>` then
     `git -C repos/<repo> worktree add --detach ../../wt/review-mr-<id> origin/<branch>`,
     then the code-only command from **ds-data-rules** on `wt/review-mr-<id>/notebooks/<nb>.ipynb`.
     Clean up afterwards with `git -C repos/<repo> worktree remove ../../wt/review-mr-<id>`.
     Committed outputs are themselves a finding (privacy).
   - Never open data files that are part of an MR. Just list them as a finding.
2. Review with **ds-review-checklist**, using the brief in `mr-reviews/<repo>-mr-<id>/brief.md`.
3. Write `mr-reviews/<repo>-mr-<id>/comments.md` (front matter `status: draft`), addressed to the author:
   constructive, concrete, with section or cell references.
4. The user reviews it (**ds-plannotator**) and sets `status: approved`. Only then post:
   `glab mr note <id> --message "<text>"`, passing the comment text the same way as the
   description above.
