# ds-workflow

My Copilot agents for data science tickets at CM: interview → plan with a decision tree →
iterative notebook → review → MR → deck. Windows, PowerShell, VS Code with GitHub Copilot,
GitLab and Jira.

- **Raw data never goes to the LLM.** Agents read notebook code, never data or outputs. The only
  thing they read from a run is the printed output of *checkpoint* cells: aggregates and an outcome.
- **Per Jira ticket:** documents in `tickets/<KEY>/`, code in the worktree `wt/<KEY>-<slug>/` on
  branch `<KEY>-<slug>`. The project repos only get notebooks and figures.

![Workflow](docs/workflow.svg)

## Setup (once)

1. **Tools** (PowerShell, then open a new terminal and restart VS Code):
   ```powershell
   winget install --id=astral-sh.uv -e
   winget install --id=GLab.GLab -e
   irm https://plannotator.ai/install.ps1 | iex
   ```
2. **Plugins:** enable `chat.plugins.enabled` in Settings. Chat view → cog → **Agent
   Customizations** → **Plugins** → add marketplace `https://github.com/MilanRibel/ai-assistant.git`
   → install **ds-workflow** and **cm-huisstijl**.
3. **GitLab token:** GitLab → avatar → *Edit profile* → *Access tokens* → scopes `api` and
   `write_repository`, with an expiry date. In a terminal: `glab auth login --hostname <CM GitLab host>`,
   choose *Token* and paste it there (never in a chat or file). Check: `glab auth status`.
4. **Jira (read-only):** Extensions view → search `@mcp Atlassian` → install the Atlassian MCP
   server → start it and sign in with the browser.
5. **Plannotator Inbox:** run `plannotator inbox --open` once. That turns the Inbox on and opens it
   in your browser; keep that tab open while you work. The agents reach it through terminal
   commands, no MCP server needed (CM only allows approved MCP servers). Interview rounds and
   checkpoint reports arrive there in a thread per ticket. Answer there, then say **"continue"**
   in the chat: replies don't flow back into Copilot by themselves.
6. **Fewer approval prompts:** add to your *user* settings JSON (Ctrl+Shift+P → *Preferences: Open
   User Settings (JSON)*):
   ```json
   "chat.tools.terminal.autoApprove": {
     "/^uv run --with jupytext jupytext\\b/": true,
     "/^uv run --with nbconvert --with ipykernel jupyter nbconvert\\b/": true,
     "/^(rm|Remove-Item) \\.\\.[\\\\/]\\.\\.[\\\\/]tickets[\\\\/][\\w-]+[\\\\/]private[\\\\/]scratch[\\\\/][\\w.-]+\\.py$/": true,
     "/^git (-C \\S+ )?(status|diff|log|fetch|worktree list|branch --show-current)\\b/": true,
     "/^glab mr (view|diff|list)\\b/": true,
     "/^plannotator annotate\\b/": true,
     "/^cmd /c \"plannotator inbox call (send_message|read_thread) - < tickets[\\\\/][\\w-]+[\\\\/]private[\\\\/]inbox[\\\\/][\\w.-]+\\.json\"$/": true
   }
   ```
   Everything else still asks, on purpose: the checkpoint readout, worktrees, commits, pushes, MRs
   and posting comments. Click **Skip** if an agent wants to stop processes, inspect the system,
   install packages or rewrite notebooks.
7. **Workspace:** open an empty VS Code window and tell any ds-workflow agent *"set up my
   ds-workspace in C:\dev\ds-workspace"*. It creates the folders and `config.md`, clones the
   repos you name and offers output stripping for commits. From then on, always open that folder.

## Working on a ticket

| Step | Agent | What happens |
|---|---|---|
| Start | `ds-analysis-planner` / `ds-training-planner` | *"start DS-123"*: reads the title from Jira, creates `tickets/DS-123/` and the worktree |
| Interview | same | 6–10 rounds with options and a recommendation. Per business question you agree on the metric, outcomes A/B/inconclusive with thresholds, and what follows each outcome. It writes nothing before you confirm the summary |
| Plan | same | Step-by-step spec: decision tree, data, helpers, asserts, figures, checkpoints, every branch. Review and approve it |
| Build | `ds-notebook-implementer` | Builds up to a checkpoint, runs privately, reports e.g. *"D1: outcome B, next step 5b"*, waits for your OK, continues on that branch |
| Fill in | you | Run the notebook and fill in the `{{placeholders}}`: the agent never writes numbers into the text |
| Review | `ds-reviewer` (new chat) | Checks story, decision tree, figures, code and privacy; findings go back to the implementer |
| Share | `ds-mr-creator`, `ds-deck-builder` | Draft MR `DS-123: ...` from the ticket branch; deck from the CM template |
| Close | planner | *"close DS-123"* after the merge: removes the worktree, keeps the folder |

A colleague's MR: `ds-mr-checker` interviews you, drafts comments in `mr-reviews/`, and posts only
what you approve.

Plan status: `draft` → `approved` → `in-progress` → `implemented` → (`changes-requested` →
`implemented`) → `reviewed` → `mr-open` → `presented`.

## Workspace

```
C:\dev\ds-workspace\
  config.md                 language, house style, Jira key, data locations, identifiers, min group size, deck template
  tickets\DS-123\           ticket.md, brief.md, plan.md, review.md, mr.md, deck\, private\ (drafts and private runs)
  mr-reviews\<repo>-mr-<id>\
  repos\<repo>\             clones
  wt\DS-123-<slug>\         worktree on branch DS-123-<slug>
```

## Updating

Plugins page → refresh icon (or *Chat: Update Plugins*). When changing this repo, bump `version`
in `plugins/<plugin>/plugin.json` and `.github/plugin/marketplace.json`.
