---
name: ds-plannotator
description: Let the user review and annotate a markdown file (plan, review, MR comments, deck outline) in Plannotator before the next step, with a plain-chat fallback. Use whenever an agent hands a plan, outline or comments file to the user for approval.
---

# User review with Plannotator

Plannotator is a local, browser-based annotation UI for agent plans, markdown and diffs.
Install once: `curl -fsSL https://plannotator.ai/install.sh | bash` (see plannotator.ai).
Everything stays local by default; don't use its share links for plans that mention
sensitive data definitions.

## Steps

1. Make sure the file is complete and saved (`status: draft` in its front matter).
2. Run in the terminal: `plannotator annotate <path/to/file.md>`
   - If it returns annotations / feedback: apply every comment to the file, summarize what you
     changed in 3–6 bullets, and ask whether to run another round.
   - If the command is not found, opens nothing, or returns no feedback in your session:
     fall back (below). Don't retry more than once.
3. When the user approves, set `status: approved` in the front matter (the user may also do it
   themselves). Only then offer the handoff to the next agent.

## Fallback without Plannotator

Tell the user the file path and ask them to comment in chat, or to edit the file directly
(e.g. add `> comment` lines under a section). Then apply the comments as above.

## In Copilot CLI

Plannotator hooks into Copilot CLI's plan mode automatically, and
`/plannotator-annotate <file>` / `/plannotator-review <gitlab-mr-url>` work there as slash
commands. The planners can also be used from Copilot CLI if that flow suits the user better.
