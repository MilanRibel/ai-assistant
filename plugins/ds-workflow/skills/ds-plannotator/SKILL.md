---
name: ds-plannotator
description: "Let the user review and annotate a markdown file (plan, review, MR comments, deck outline) in Plannotator before the next step, with a plain-chat fallback. Questions, interview rounds and checkpoint reports go in the chat, not here. Use whenever an agent hands a plan, outline or comments file to the user for approval."
---

# User review with Plannotator (optional tool)

Plannotator is a local, browser-based tool for annotating plans and markdown. It's optional:
without it, the user reviews in chat.

## Steps

1. Make sure the file is complete and saved, with `status: draft` in its front matter.
2. Run `plannotator annotate <path/to/file.md>` in the terminal.
   - If it returns feedback: apply every comment, summarize the changes in 3–6 bullets, and ask
     whether to do another round.
   - If the command isn't found or returns nothing: use the fallback. Try at most once.
3. When the user approves, set `status: approved` (or let the user do it). Only then offer the
   next step.

## Fallback without Plannotator

Give the user the file path and ask them to comment in chat, or to edit the file directly
(for example by adding `> comment` lines under a section). Then apply the comments as above.

## Install (for the user, once per computer)

See the README. Plannotator must be on the PATH so `plannotator` works in a new terminal.
