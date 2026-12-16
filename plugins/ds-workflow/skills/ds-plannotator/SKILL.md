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

## Plannotator Inbox (questions and checkpoint reports), through the terminal

The Inbox is one local window where agents leave messages and questions the user answers with
a click. Use it for interview rounds, the understanding gate and the implementer's checkpoint
reports, in **one thread per ticket**, named after the ticket key (`DS-123`; for an MR review
`<repo>-mr-<id>`). Sign-off on a plan, review or outline is not for the Inbox: that's the
`plannotator annotate` review above.

Reach it with **terminal commands** (`plannotator inbox call`), not an MCP server: MCP servers
may be blocked by the organization, terminal commands aren't. Replies never come back into the
chat by themselves: you read them when the user says they've answered.

**Send** a message:
1. Write the call as JSON to `tickets/<KEY>/private/inbox/<NN>-<what>.json` (numbered, e.g.
   `03-round-2.json`):
   ```json
   {
     "thread": "DS-123",
     "subject": "DS-123: interview round 2 (data and definitions)",
     "body": "Short context line.\n\n:::question\nWhich snapshot date defines the population?\n\nThe brief says 'active members'; this decides who's in.\n\n- [ ] First day of the month\n- [ ] Last day of the month\n\nRecommended: First day of the month\n:::",
     "project_path": "<absolute path of the workspace root>",
     "idempotency_key": "DS-123-03-round-2"
   }
   ```
   To write in the thread again later, add `"reply_to": "<the last message_id>"`.
2. Run it from the workspace root. Windows (in PowerShell too, `cmd /c` passes the file unchanged):
   ```
   cmd /c "plannotator inbox call send_message - < tickets\DS-123\private\inbox\03-round-2.json"
   ```
   macOS/Linux: `plannotator inbox call send_message - < tickets/DS-123/private/inbox/03-round-2.json`
3. The result is one JSON object. Save its `thread_id`, `message_id` and `cursor` in `ticket.md`
   (`inbox_thread`, `inbox_last_message`, `inbox_cursor`).
4. Say in the chat, in one or two lines, what's waiting in the Inbox, and end your turn:
   *"Round 2 is in the Inbox (thread DS-123). Answer there, then say continue."* Don't ask the same
   questions in the chat as well.

**Read** the answers when the user says "continue": write
`{"thread_id": "<inbox_thread>", "after": "<inbox_cursor>"}` to a new numbered file and run
`read_thread` the same way (`cmd /c "plannotator inbox call read_thread - < ..."`). The answers are
under "Answers to your questions", with the user's own words above them. Save the new `cursor`.
Questions they didn't answer stay open: don't ask them again unchanged.

**Question blocks** (the cards the user clicks):
- `:::question` for one choice, `:::question-multi` for several, `:::question-text` for free text.
- First line: the question. Then one to three short lines of context: what it decides, why you
  recommend what you recommend.
- Choices as `- [ ] label`, plain labels in their natural order; mark yours only with a
  `Recommended: <label>` line. About 8 questions per message at most.
- Add `Stopped: <why>` only when you truly can't continue without the answer.

**Rules:** the same data rules as everywhere (**ds-data-rules**): no row-level values, identifiers
or free text from the data; checkpoint reports contain only the checkpoint's aggregates.
If a call fails (exit code 1) or says the Inbox is off, ask the user once to run
`plannotator inbox --open`, and continue in the chat meanwhile. Never run `plannotator inbox stop`,
`restart` or `uninstall`.

## Fallback without Plannotator

Give the user the file path and ask them to comment in chat, or to edit the file directly
(for example by adding `> comment` lines under a section). Then apply the comments as above.

## Install (for the user, once per computer)

See the README. Plannotator must be on the PATH so `plannotator` works in a new terminal.
