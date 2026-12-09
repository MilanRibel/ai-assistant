---
name: ds-plannotator
description: "Let the user review and annotate a markdown file (plan, review, MR comments, deck outline) in Plannotator before the next step, with a plain-chat fallback. Use whenever an agent hands a plan, outline or comments file to the user for approval."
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

## Plannotator Inbox (questions and approvals)

The Inbox is one window where agents leave messages, questions the user answers with a click,
and files, without blocking. Use it for interview rounds, the understanding gate, and approvals
(plan, review comments), in one thread per ticket (**ds-interview**).

- Use the inbox tool if one is available; otherwise the Inbox's MCP server (`plannotator inbox mcp`).
- Don't start the Inbox just to send a message: sending starts it when needed. The user opens it
  with `plannotator inbox --open`.
- Approval in the Inbox counts the same as approval in the chat: only then set `status: approved`.
- If neither the tool nor the MCP server is available, use the chat.

## Fallback without Plannotator

Give the user the file path and ask them to comment in chat, or to edit the file directly
(for example by adding `> comment` lines under a section). Then apply the comments as above.

## Install (for the user, once per computer)

See the README. Plannotator must be on the PATH so `plannotator` works in a new terminal.
