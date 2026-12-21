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
   and run **Developer: Reload Window**. The `ds-` agents then appear in the agent picker of
   Copilot chats. (Installing through the marketplace or from a local folder only gave the
   agents to Local chats.)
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
6. **Workspace and first project:** open an empty VS Code window, pick `ds-analysis-planner`
   and say *"set up my ds-workspace in C:\dev\ds-workspace, first project churn"*. It creates the
   project folder, asks a few questions for `project.md` and the first data sources and
   definitions in `docs/`, and clones the project's repos. Later projects: *"add project <name>"*.
   Open the **project folder** in VS Code when you work on it.

## The orchestrator and the dashboard (recommended way to work)

You talk to one conversation per ticket; the ds- agents do the work as subagents, each in a fresh
context. In the Agents window or the Chat view, with the default agent, type:

```
Use the ds-orchestrate skill: start NEW-1500
Use the ds-orchestrate skill: continue NEW-1462
Use the ds-orchestrate skill: refresh the dashboard
```

It works out where the ticket stands and takes the next step. It always stops for you at four
gates: the understanding summary, plan approval, every checkpoint, and before an MR or deck. Review
and fixes run automatically for up to two rounds; after that it shows you what's left.
(A skill instead of a custom agent, because the Agents window currently drops a selected custom
agent after the first message.)

**Dashboard:** open `C:\dev\ds-workspace\dashboard.html` in your browser (bookmark it). It's built
around the current sprint: the sprint goal, *day 3 of 10* and how many of your sprint tickets are
done; your sprint tickets grouped as *waiting on you*, *in progress* and *to do*, each with where you
stopped; one button that picks up what's waiting on you; and a **stand-up in Dutch** (gisteren,
vandaag, blokkades) from your work logs, with a copy button. Tickets outside the sprint and those
done this sprint are folded away; **Write the sprint review** puts a summary per ticket in
`sprints/`. Buttons open the Agents window in the right project folder with the prompt typed in;
you press send. Local status updates after every gate; Jira and the stand-up when you refresh.
Designed with Hallmark (theme Werkstatt, app-screen rules, desktop-first; linted clean)


| Step | Agent | What happens |
|---|---|---|
| Start | `ds-analysis-planner` / `ds-training-planner` / `ds-task-planner` | *"start DS-123"*: reads the title from Jira, creates `tickets/DS-123/` with its work log, and a worktree if the ticket changes a repo |
| Interview | same | 6–10 rounds with options and a recommendation. Per business question you agree on the metric, outcomes A/B/inconclusive with thresholds, and what follows each outcome. It reads the project's `docs/` first, writes nothing before you confirm the summary, then offers to add new sources and definitions to `docs/` |
| Plan | same | Step-by-step spec: decision tree, data, helpers, asserts, figures, checkpoints, every branch. Review and approve it |
| Build | `ds-notebook-implementer` | Builds up to a checkpoint, runs privately, reports e.g. *"D1: outcome B, next step 5b"* and waits for your OK. Then it asks you to continue in a **new chat** (*"continue tickets/DS-123/plan.md"*): the state is in the files, so the next part starts with a small context |
| Fill in | you | Run the notebook and fill in the `{{placeholders}}`: the agent never writes numbers into the text |
| Review | `ds-reviewer` (new chat) | Checks story, decision tree, figures, code and privacy; findings go back to the implementer |
| Share | `ds-mr-creator`, `ds-deck-builder` | Draft MR `DS-123: ...` from the ticket branch; deck from the CM template |
| Close | planner | *"close DS-123"* after the merge: removes the worktree, keeps the folder |

**Not a notebook?** For an investigation or inventory (e.g. which data sources exist on which
platforms), use `ds-task-planner`: same interview and decision points, but the plan lists the
sources (Confluence pages, GitLab repos, what you look up in AWS) and the steps. `ds-task-implementer`
carries it out step by step, asks you for what it can't reach (AWS), stops at each decision point,
and writes `tickets/DS-123/findings.md` with a source and confidence for every finding.
`ds-reviewer` checks the findings.

**Keeping it fast and cheap:** Copilot bills by tokens, and every step of an agent resends the whole
chat. So start a **new chat per stage, and per checkpoint** when building; the ticket's files carry
everything over. Choose the model and reasoning effort per chat: a strong model with high effort
for the interview, the plan and the review (where the thinking pays off), a mid-range model with
medium effort for the implementers, which carry out a detailed plan. Agents load only the skills
they always need, and the rest when a step needs it.

A colleague's MR: `ds-mr-checker` interviews you, drafts comments in `mr-reviews/`, and posts only
what you approve.

Plan status: `draft` → `approved` → `in-progress` → `implemented` → (`changes-requested` →
`implemented`) → `reviewed` → `mr-open` → `presented`.

Every agent adds a dated entry to the ticket's `log.md` after each step: interview rounds, plan,
checkpoints, review, MR. Add your own notes by telling any agent *"log: ..."*. That log is your
record of what you did on the ticket and why.

## Workspace

```
C:\dev\ds-workspace\
  churn\                     one folder per business project
    project.md               what it is, language, house style, Jira key, identifiers, min group size, deck template
    docs\                    data-sources.md, definitions.md: grows with every ticket
    repos\<repo>\            clones
    wt\DS-123-<slug>\        worktree on branch DS-123-<slug>
    tickets\DS-123\          ticket.md, log.md, brief.md, plan.md, review.md, mr.md, deck\, private\ (drafts and private runs)
    mr-reviews\<repo>-mr-<id>\
  kwetsbaarheidsindex\
```

## Updating

After a merge, in a Copilot chat: `/plugin update ds-workflow` and `/plugin update cm-huisstijl`,
then reload the window. When changing this repo, bump `version` in `plugins/<plugin>/plugin.json`
and `.github/plugin/marketplace.json`.
