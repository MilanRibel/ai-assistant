# The workspace dashboard

Two files in the **workspace root** (the folder that holds the project folders, e.g.
`C:\dev\ds-workspace`):

- `dashboard.html`: the page. Fixed; copied from `dashboard.html` next to this file. Never edit it.
- `dashboard-data.js`: the data. You write this file, and only this file.

The user opens `dashboard.html` in a browser. Its buttons open the VS Code Agents window with a
prompt for this skill already typed in (the user presses send) in the right project folder.

## Install or update the page

If `dashboard.html` is missing in the workspace root, or its `<!-- ds-dashboard v<N> -->` comment
(second line) has a lower number than the copy next to this file, copy that file there with one
terminal command, never by reading and rewriting it (it must stay byte for byte the same):
```
Copy-Item -LiteralPath "<full path of the dashboard.html next to this file>" -Destination "<workspace root>\dashboard.html" -Force
```
Use the full path of this skill's folder as you have it (the installed plugin), not a guess. Read
only the first two lines of each file to compare the numbers. Do this before writing the data.

## The data file

Write it with the file tools, as one assignment of a JSON object. Overwrite the whole file each
time; it's small.

```js
window.DS_DASHBOARD = {
  "version": 1,
  "generated_at": "2026-12-21T17:40",
  "jira_refreshed_at": "2026-12-21T17:40",
  "workspace": "C:\\dev\\ds-workspace",
  "jira_error": null,
  "projects": [
    { "name": "b2b-analysis", "folder": "C:\\dev\\ds-workspace\\b2b-analysis" }
  ],
  "sprint": { "name": "Sprint 51", "goal": "Pick the delivery platform for the B2B pipeline.", "start": "2026-12-17", "end": "2026-12-31" },
  "standup": {
    "date": "2026-12-21", "since": "2026-12-18",
    "yesterday": ["NEW-1462: checkpoint D2 berekend; wacht op bevestiging."],
    "today": ["NEW-1462: D2 bevestigen en verder met stap 6–7 tot D3."],
    "blocked": []
  },
  "tickets": [
    {
      "key": "NEW-1462",
      "title": "Follow-up analysis CLV",
      "jira_status": "In Progress",
      "jira_category": "in_progress",
      "jira_url": "https://<site>.atlassian.net/browse/NEW-1462",
      "jira_updated": "2026-12-18",
      "project": "b2b-analysis",
      "in_sprint": true,
      "local": {
        "type": "analysis",
        "stage": "Building: checkpoint D2",
        "summary": "Which B2B organisations to prioritise, under 11 fee and payout scenarios.",
        "last_log": { "date": "2026-12-18", "text": "D2 confirmed; continuing with step 6 up to D3." },
        "next_step": "Steps 6–7 up to checkpoint D3",
        "waiting_on_you": null,
        "decisions": [ { "id": "D1", "outcome": "A" }, { "id": "D2", "outcome": "A" } ]
      }
    }
  ]
};
```

Field rules:
- Times as local `YYYY-MM-DDTHH:MM` (`Get-Date -Format "yyyy-MM-ddTHH:mm"` or `date +%FT%H:%M`); dates as `YYYY-MM-DD`.
- `jira_category`: `todo`, `in_progress` or `done`, from the Jira status category.
- `jira_error`: `null`, or a few words on why Jira couldn't be read at the last refresh.
- `sprint`: the active sprint that holds your tickets (name, goal, start and end dates), or `null`
  if Jira has none. Sprints last two weeks and start on Thursday afternoon; use Jira's own dates.
- `in_sprint`: whether the ticket is in that sprint.
- `standup`: written **in Dutch**, short lines, each starting with the ticket key (below).
- `project`: the project folder whose `tickets/` holds the ticket; `null` when it isn't picked up
  yet (the user picks the project when starting it).
- `local`: `null` when the ticket has no folder in any project (*not yet picked up*). Otherwise:
  - `type`: the plan's `type`, or `null` before there's a plan.
  - `stage`: one short phrase for where it stands: *Interview*, *Waiting for plan approval*,
    *Building: checkpoint D2*, *Review round 1*, *Ready for MR*, *MR open*, *Closed*.
  - `summary`: one or two sentences from the brief's context and decision, in the user's words.
  - `last_log`: the newest entry in `log.md` (its date heading and text).
  - `next_step`: what happens next, in a few words.
  - `waiting_on_you`: what the user must do or decide, in one sentence (a gate, placeholders to
    fill, a question from a subagent), or `null`.
  - `decisions`: the decision points recorded in the plan's *Progress* table.
- Text only from the ticket's files and Jira's title and status: no data values, identifiers or
  numbers from the data, nothing from `private/`.
- Keep tickets that are only local (no Jira match) with `jira_status: null`.

## Full refresh ("refresh the dashboard")

1. Install or update the page (above).
2. **Projects:** each folder in the workspace root with a `project.md` (name and folder).
3. **Jira (read-only):** with the Atlassian MCP server:
   - the user's tickets: `assignee = currentUser() AND (statusCategory != Done OR sprint in openSprints() OR updated >= -14d) ORDER BY updated DESC`;
     take key, title (summary), status, status category, updated date, link and the sprint field;
   - the active sprint: from the sprint field of those tickets (the one in state *active*): its name,
     goal, start and end date. `in_sprint` is true for tickets in that sprint.
   If the server isn't available, keep the Jira fields from the existing data file, leave
   `jira_refreshed_at` unchanged and set `jira_error`.
4. **Local:** for every ticket folder in every project's `tickets/`, fill `local` from `ticket.md`,
   `brief.md`, `plan.md` (status, type, *Progress* table) and the newest `log.md` entry.
5. **Stand-up (in Dutch):** `since` is the previous working day (on Monday: Friday).
   - `yesterday`: what happened per ticket from `since` until today, from the log entries (one line per
     ticket, the essence: a checkpoint result, a confirmed plan, an MR, a closed ticket).
   - `today`: the next step of each sprint ticket that's waiting on you or in progress, waiting first.
   - `blocked`: what's waiting on someone else, or a log entry that says the work is stuck; not the
     gates waiting on the user themselves.
   Keep each line short enough to read out loud. No data values or numbers from the data.
6. Write the data file and tell the user in one line what changed (e.g. "2 new Jira tickets, NEW-1462
   waiting on you").

## Sprint review ("write the sprint review for <sprint>")

Write `sprints/<sprint name>.md` in the workspace root, in Dutch: per ticket of the sprint its goal
(from the brief), what was done and decided (from the log and the plan's *Progress* table), the
outcome (MR, deck, findings) and what carries over to the next sprint. Then a short list of what
went well and what didn't, from the log (repeated review rounds, blocked days). Only what the files
say; no data values. Tell the user where the file is.

## Update after a gate

Read the existing data file, replace only this ticket's entry (local fields; keep the Jira fields),
set `generated_at`, and write it back. No Jira call. If the data file doesn't exist yet, do a full
refresh instead.
