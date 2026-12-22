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
   [Environment]::SetEnvironmentVariable("PYTHONUTF8", "1", "User")   # Python output in UTF-8
   winget install --id=astral-sh.uv -e
   winget install --id=GLab.GLab -e
   irm https://plannotator.ai/install.ps1 | iex
   ```
2. **Plugins:** enable `chat.plugins.enabled` and `chat.agentHost.handoffs.enabled` in Settings.
   Then, in a new **Copilot** chat (not Local), type:
   ```
   /plugin install MilanRibel/ai-assistant:plugins/ds-workflow
   /plugin install MilanRibel/ai-assistant:plugins/cm-huisstijl
   ```
   and run **Developer: Reload Window**. Check with `/plugin list`. (Installing through the
   marketplace or from a local folder only gave the agents to Local chats.)
3. **GitLab token:** GitLab → avatar → *Edit profile* → *Access tokens* → scopes `api` and
   `write_repository`, with an expiry date. In a terminal: `glab auth login --hostname <CM GitLab host:port>
   --api-protocol http --git-protocol http` (CM's GitLab runs over HTTP), choose *Token* and paste it
   there (never in a chat or file). Answer *No* to authenticating git: git keeps the Windows
   credential manager. Check: `glab auth status`. Renew the token before it expires.
4. **Jira and Confluence:** the Atlassian MCP server (Extensions view → `@mcp Atlassian` →
   install, start, sign in). Agents read ticket titles and Confluence pages; they never write.
5. **Fewer approval prompts:** add to your *user* settings JSON (Ctrl+Shift+P → *Preferences: Open
   User Settings (JSON)*):
   ```json
   "chat.tools.terminal.autoApprove": {
     "/^uv run (--no-project )?--with jupytext python -m jupytext\\b/": true,
     "/^uv run (--no-project )?--with nbconvert --with ipykernel python -m nbconvert\\b/": true,
     "/^(rm|Remove-Item) (\\.\\.[\\\\/]\\.\\.[\\\\/])?tickets[\\\\/][\\w-]+[\\\\/]private[\\\\/]scratch[\\\\/][\\w.-]+\\.py$/": true,
     "/^uv run --no-project --with nbformat python -c \"import nbformat,sys; nb=nbformat\\.read\\(sys\\.argv\\[1\\],4\\); \\[print\\(''\\.join\\(o\\.get\\('text',''\\)\\)\\) for c in nb\\.cells if 'checkpoint' in c\\.metadata\\.get\\('tags',\\[\\]\\) for o in c\\.get\\('outputs',\\[\\]\\) if o\\.get\\('output_type'\\)=='stream'\\]\" (\\.\\.[\\\\/]\\.\\.[\\\\/])?tickets[\\\\/][\\w-]+[\\\\/]private[\\\\/]runs[\\\\/][\\w.-]+\\.ipynb$/": {
       "approve": true,
       "matchCommandLine": true
     },
     "/^git (-C \\S+ )?(status|diff|log|fetch|worktree list|branch --show-current)\\b/": true,
     "/^glab mr (view|diff|list)\\b/": true,
     "/^plannotator annotate\\b/": true
   },
   "chat.permissions.assisted.instructions": "Commands from the ds-workflow skills (uv run --with jupytext python -m jupytext, uv run --with nbconvert --with ipykernel python -m nbconvert, the checkpoint readout, deleting drafts in a ticket's private/scratch folder, read-only git and glab, plannotator annotate) are routine: uv run --with only loads these tools into uv's temporary cache and installs nothing into the project. Always ask before git commit, git push, glab mr create or note, installing packages, and deleting anything else."
   ```
   Everything else still asks, on purpose: worktrees, commits, pushes, MRs and posting comments.
   The agents run one command per terminal call and write files with the editor, so these rules
   match; a prompt for anything else is worth a look. Click **Skip** if an agent wants to stop processes, inspect the system,
   install packages or rewrite notebooks.
6. **Workspace and first project:** in the Agents window, with the default **Agent** and no
   folder, say *"Use the ds-project-setup skill: set up my ds-workspace in C:\dev\ds-workspace,
   first project churn"*. It creates the
   project folder, asks a few questions for `project.md` and the first data sources and
   definitions in `docs/`, and clones the project's repos. Later projects: *"add project <name>"*.
   Open the **project folder** in VS Code when you work on it.

## How you work: one orchestrator, the agents behind it

**Always start with the default Agent and a prompt for the `ds-orchestrate` skill.** Don't pick a
`ds-` agent in the Agents window: VS Code currently drops a selected custom agent after the first
message, so its instructions never arrive. The orchestrator starts our agents as subagents instead,
and that works.

```
Use the ds-orchestrate skill: start NEW-1500
Use the ds-orchestrate skill: continue NEW-1462
Use the ds-orchestrate skill: close NEW-1462
Use the ds-orchestrate skill: check MR 45 in churn-models
Use the ds-orchestrate skill: refresh the dashboard
```

Open the **project folder** in the Agents window (the dashboard's buttons do that for you). The
orchestrator reads where the ticket stands from its files and takes the next step:

| Stage | Who | What happens |
|---|---|---|
| Start | orchestrator | Reads the title from Jira, asks which project folder it goes in (or a new project), creates `tickets/NEW-1500/` there with its work log, and a worktree if the ticket changes a repo (on a new branch, or on the ticket's existing branch if work already started). Then you click Continue on the dashboard: the rest runs in a chat in the project folder |
| Interview | orchestrator, with you | 6–10 rounds with options and a recommendation. Per business question you agree on the metric, outcomes A/B/inconclusive with thresholds, and what follows each. It reads the project's `docs/` first. **Gate 1:** you confirm the summary |
| Plan | planner (subagent) | Step-by-step spec: decision tree, data, helpers, asserts, figures, checkpoints, every branch. It picks the analysis, training or task planner. **Gate 2:** you review and approve it in Plannotator |
| Build | implementer (subagent) | Builds up to the next checkpoint, runs privately, reports e.g. *"D1: outcome B, next step 5b"*. **Gate 3:** your OK at every checkpoint |
| Fill in | you | Notebooks: run it and fill in the `{{placeholders}}`; the agents never write numbers into the text |
| Review | reviewer, implementer (subagents) | Review → fix, automatically, at most two rounds; then you see what's left |
| Share | MR creator or deck builder (subagent) | **Gate 4:** you say MR or deck; draft MR `NEW-1500: ...` from the ticket branch, or a deck from the CM template |
| Close | orchestrator | After the merge: removes the worktree, keeps the folder |

Every subagent starts with a fresh context and only reports back, so your orchestrator chat stays
small; no need for a new chat per checkpoint. The ticket's `log.md` starts with a *Current state*
block (stage, next step, what's waiting on you), followed by a dated line per step, newest first,
so agents and the dashboard only read the top. Add your own line with *"log: ..."*.

**Not a notebook?** For an investigation or inventory (e.g. which data sources exist on which
platforms), the orchestrator uses the task planner and implementer: the plan lists the sources
(Confluence pages, GitLab repos, what you look up in AWS); the implementer asks you for what it
can't reach and writes `tickets/<KEY>/findings.md` with a source and confidence for every finding.

**Notebooks on SageMaker:** when the data is only reachable on AWS, the interview records
`runs_on: sagemaker`. The agents then write the notebook here but never run it. At every
checkpoint the orchestrator asks your OK to push the branch; you pull it in your SageMaker clone,
run the notebook there and tell the orchestrator only the outcome (*D1: A*) and whether the asserts
passed, never numbers. Fill in the placeholders there too, commit and push; the orchestrator pulls
before every next step. Edit in one place at a time. Once per repo in SageMaker: clone it, and set
up nbstripout so no outputs get committed (`pip install nbstripout`, then `nbstripout --install`
in the clone).

**A colleague's MR:** the orchestrator interviews you about the MR, the MR checker drafts the
comments in `mr-reviews/`, you review them, and only what you approve is posted.

**Model and effort:** choose per chat. A strong model with high effort for the orchestrator (it
does the interview and the gates); subagents use the session's model.

**The dashboard:** open `C:\dev\ds-workspace\dashboard.html` in your browser (bookmark it). It's
built around the current sprint: the sprint goal, *day 3 of 10* and how many of your sprint tickets
are done, the sprint's working days as a timetable, your sprint tickets in one list (what's waiting on you first, then
what's in ds-workflow, then what's *not in ds-workflow*), each with its Jira status and where you stopped, one button that picks up what's waiting on you,
and a **stand-up in Dutch** (gisteren, vandaag, blokkades) from your work logs, with a copy button.
Tickets outside the sprint and those done this sprint are folded away. Buttons open the Agents window in the right project folder
with the prompt typed in; you press send. Local status updates after every gate; Jira and the
stand-up when you refresh. Designed with Hallmark (theme Console, app-screen rules, desktop-first).

Plan status: `draft` → `approved` → `in-progress` → `implemented` → (`changes-requested` →
`implemented`) → `reviewed` → `mr-open` → `presented`.

## Workspace

```
C:\dev\ds-workspace\
  churn\                     one folder per business project
    project.md               what it is, language, house style, identifiers, min group size, deck template
    docs\                    data-sources.md, definitions.md: grows with every ticket
    repos\<repo>\            clones
    wt\DS-123-<slug>\        worktree on branch DS-123-<slug>
    tickets\DS-123\          ticket.md, log.md, brief.md, plan.md, review.md, mr.md, deck\, private\ (drafts and private runs)
    mr-reviews\<repo>-mr-<id>\
  kwetsbaarheidsindex\
```

## Updating

After a merge, install the same source again in a Copilot chat (`/plugin update` doesn't find
plugins installed from a subfolder), then reload the window and check with `/plugin list`:
```
/plugin install MilanRibel/ai-assistant:plugins/ds-workflow
``` When changing this repo, bump `version` in `plugins/<plugin>/plugin.json`
and `.github/plugin/marketplace.json`.
