# ds-workflow: AI agents for data science notebooks (GitHub Copilot in VS Code)

Agents and skills that help you plan, build, review and present analysis and model notebooks.
Notebooks tell a **story**: context, findings and what they mean, with commented, readable
code and presentation-ready figures.

- **Your colleagues don't need AI.** Everything the assistant creates lives in your own local
  **ds-workspace**, with a folder per Jira ticket. The project repositories don't change: a push
  only contains normal notebooks (`.ipynb`) and figures.
- **One ticket, one folder, one worktree.** Each ticket gets `tickets/<KEY>/` for its brief, plan,
  review, MR text and deck, and a git worktree `wt/<KEY>-<slug>/` on a branch named after the ticket.
- **You give the context.** Jira tickets are only read (key, title, link). What the work is about
  always comes from you, in an interview.
- **Raw data stays out of the AI.** Agents read notebook code, never data or cell outputs, and
  only learn aggregated key numbers. This is a working rule the agents follow (see
  [Data rules](#data-rules)), not a technical block.

![How the ds-workflow agents work together](docs/workflow.svg)

## 1. Install (once per computer)

You need **VS Code with GitHub Copilot**, **git** and **uv**. The rest is optional.

| Tool | Windows (PowerShell) | macOS |
|---|---|---|
| uv (required) | `winget install --id=astral-sh.uv -e` | `brew install uv` |
| glab (only for the MR agents) | `winget install --id=GLab.GLab -e` | `brew install glab` |
| Plannotator (optional: plan review and the Inbox) | `irm https://plannotator.ai/install.ps1 \| iex` | `curl -fsSL https://plannotator.ai/install.sh \| bash` |

On a managed laptop, installs may need IT. After installing, open a **new** terminal and check
`uv --version` (and `glab --version`, `plannotator --help`). If a command isn't found, its folder
isn't on your PATH yet. Restart VS Code completely afterwards.

**GitLab token for glab.** In GitLab: avatar → *Edit profile* → *Access tokens* → add a
personal access token with the scopes `api` and `write_repository` and an expiry date. Then, in a
terminal (not in the chat), run `glab auth login --hostname <your GitLab host>`, choose *Token*,
and paste it when asked. Never paste the token into a chat or a file. Check with `glab auth status`.

**Jira (read-only) via the Atlassian MCP server.** In VS Code: Extensions view → search
`@mcp Atlassian` → install the Atlassian (Rovo) MCP server → start it and sign in with your
Atlassian account in the browser (OAuth). The agents only use it to read a ticket's key, title,
status and link; they never write to Jira. Your organization's Atlassian admin may have to allow it.
Without it, the agents simply ask you for the ticket's title.

Then in VS Code:
1. Enable `chat.plugins.enabled` in Settings (your organization may manage this).
2. Chat view → cog → **Agent Customizations** → **Plugins** → add marketplace →
   `https://github.com/MilanRibel/ai-assistant.git`, and install **ds-workflow**.
3. To update later: the refresh icon on the Plugins page, or **Chat: Update Plugins**.

## 2. Set up your workspace (once)

Open an empty VS Code window and ask any ds-workflow agent: **"set up my ds-workspace"**. It:
- asks where to put it (not in OneDrive or another synced folder) and creates the layout below
- runs `git init` for a **local** history of your briefs, plans and reviews (no remote, never pushed)
- asks a few questions for `config.md`: language, house style, Jira project key, where the data
  lives, identifier columns that must never be shown, an optional deck template
- clones the project repositories you name into `repos/`, and offers to strip notebook outputs
  from commits in them (recommended: outputs can contain member data)

```
ds-workspace/
  config.md                  your defaults for the agents
  tickets/
    DS-123/                  one folder per Jira ticket
      ticket.md              key, title, link, repo, branch, worktree
      brief.md               use-case brief from the interview: context, scope, decisions
      plan.md  review.md  mr.md
      deck/                  outline, build file and the finished .pptx
      results/               key numbers (aggregates) written by notebooks
      private/               not in git: scratch drafts, private runs WITH outputs (never read by agents)
  mr-reviews/
    <repo>-mr-<id>/          brief and comments when you review a colleague's MR
  repos/<repo>/              normal clones of the project repositories
  wt/DS-123-clv-scenarios/   the ticket's git worktree, on branch DS-123-clv-scenarios
```

Always open the **workspace folder** in VS Code, so the agents see tickets and worktrees together.
The project's own `pyproject.toml` is not touched. Agents load their tools (jupytext,
nbconvert, python-pptx) on the fly with `uv run --with ...`; `uv` makes a `.venv` per worktree.
The project should use uv; for conda or pip projects the agents ask which environment to use.

## 3. Use it

Pick an agent in the Copilot chat's agent picker.

0. **Start a ticket:** tell `ds-analysis-planner` or `ds-training-planner` e.g. *"start DS-123"*.
   It reads the ticket's title from Jira, asks which repository and confirms the branch name
   (`DS-123-<short-slug>`), then creates `tickets/DS-123/` and the worktree `wt/DS-123-<slug>/`.
   Closing a ticket after the merge (*"close DS-123"*) removes the worktree and keeps the folder.
1. **Plan:** `ds-analysis-planner` or `ds-training-planner` interviews you **in rounds**:
   - It first reads what's already there and tells you which themes it will cover (context and
     decision, business questions, scope, definitions and data, storyline, constraints).
   - Each round has 3–5 questions. Every question has answer options with **one recommended
     answer** and the reason; reply briefly, e.g. "2.1 B, 2.2 A", or in your own words.
   - After each round it updates the **use-case brief** (`tickets/<KEY>/brief.md`) and adapts the
     next round to your answers.
   - When nothing blocking is open, it summarises the use case and asks whether this is your
     **common understanding**. It only writes the plan after you confirm.

   With the Plannotator Inbox running, the rounds arrive there as clickable question cards, in a
   thread per ticket; answer there and say "continue" in the chat if the agent doesn't pick it
   up by itself. Without it, everything happens in the chat.

   You then review the plan (in Plannotator or in chat) and approve it.

   **Every later agent reads the brief first** and reasons from it. If something doesn't match
   the brief or isn't covered by it, the agent stops and asks you, again with options and a
   recommendation, and records your decision in the brief.
2. **Build:** `ds-notebook-implementer` writes `notebooks/<name>.ipynb` and `figures/<name>/`,
   runs the notebook privately and writes the story text from the key numbers.
   **Check the result yourself**: open the notebook and run it. You're the only one who sees the real outputs.
3. **Review:** `ds-reviewer` (best in a **new chat**) writes `tickets/<KEY>/review.md`.
   With findings, the plan goes to `changes-requested`: the implementer fixes them ("Fix the
   findings") and sets it back to `implemented`, then the reviewer re-checks ("Re-check the review"). Mark findings you disagree with as `→ won't fix: <reason>`.
4. **Share:** `ds-mr-creator` commits on the ticket branch and opens a draft MR titled
   `DS-123: ...` with only the notebook and figures (the key lets GitLab link it to Jira);
   `ds-deck-builder` asks for your `.pptx` template and builds a deck with the notebook's figures.
5. **Review a colleague's MR:** `ds-mr-checker` asks you for context first (in
   `mr-reviews/<repo>-mr-<id>/`), reads notebook code from a temporary worktree, and only posts
   comments you've approved.

Handoff buttons at the end of a reply are shortcuts. You can always pick the next agent yourself
and say, for example, "continue with tickets/DS-123/plan.md". The plan's `status`
shows where things stand and whose turn it is:

| Status | Next step |
|---|---|
| `draft` | You review and approve the plan |
| `approved` | Implementer builds the notebook |
| `implemented` | Reviewer reviews (or re-checks after fixes) |
| `changes-requested` | Implementer fixes the review findings |
| `reviewed` | MR creator and/or deck builder |
| `mr-open` | Colleagues review the MR |
| `presented` | Done |

## What the notebooks look like

- An **introduction**: why the notebook exists, the storyline, and the key findings with numbers.
- Four sections: **1. Imports & Config · 2. Helper functions · 3. Data loading and Preprocessing · 4. Analysis**.
- Section 4 tells the story in steps with descriptive headings. Each step has an intro, the code,
  a figure and an interpretation, and it ends with conclusions, caveats and next steps.
- Code with a comment above every block, clear names, short functions, constants in section 1,
  and sanity asserts after every load, filter and join.
- Figures that work standalone on a slide, with the chart type chosen for the message (line, slope,
  ranking, diverging, waterfall, histogram, box plot, heatmap, gains curve, ...; 16 tested examples
  in `ds-figures/chart-guide.md`): the title states the message, labelled axes, one highlight
  colour, and a footnote with source and n.
- The last cell saves the headline numbers only when the environment variable `KEY_NUMBERS_PATH`
  is set (the agents set it for their private runs). For anyone else it does nothing.

## House style (optional): cm-huisstijl

The marketplace also contains **cm-huisstijl**, the CM house style (based on CM's *Grafische
richtlijnen 2026*) for figures and decks. Install it next to ds-workflow for CM projects and add
`House style: cm-huisstijl` to the workspace's `config.md` (the setup asks for it). It sets:
- **Colours:** CM green for the message, warm greys for context, the accent orange sparingly, and
  never green vs. orange as the only difference between series (colour blindness).
- **Fonts and text:** CM Sans when it's installed (fallback Arial), titles without a full stop and never in capitals.
- **Numbers:** Dutch format (`7,8%`, `30.000`).
- **Slides:** always the CM template; no changes to the logo; no AI-generated or stock images.

Without a house style, the agents use a neutral style. Other organisations can add their own
house-style plugin the same way.

## Data rules

The agents are instructed to:
- never open data files, `.ipynb` files directly, or `tickets/<KEY>/private/runs/`
- read notebooks only as code, without outputs (via jupytext)
- run notebooks only into `tickets/<KEY>/private/runs/`, and learn results only from the aggregated key
  numbers (every group at least the minimum size)
- never put row-level values or identifiers in text, figures, key numbers, MRs or slides

These are instructions, not technical blocks. What you can do yourself:
- keep raw data outside the repositories and the workspace
- strip notebook outputs from commits (offered during setup)
- don't attach data files, screenshots of data, or notebooks that contain outputs to a chat (an attached notebook is sent with its outputs)
- if an agent asks to see data or outputs, say no: it should work around it with aggregates

## Fewer approval prompts (optional)

VS Code asks for approval before most terminal commands an agent runs. To let the plugin's
routine commands run without asking, add this to your **user** settings (Ctrl+Shift+P →
*Preferences: Open User Settings (JSON)*), not to the project's `.vscode/settings.json`, so no
repository gets AI files:

```json
"chat.tools.terminal.autoApprove": {
  "/^uv run --with jupytext jupytext\\b/": true,
  "/^uv run (--env-file \\S+ )?--with nbconvert --with ipykernel jupyter nbconvert\\b/": true,
  "/^(rm|Remove-Item) \\.\\.[\\\\/]\\.\\.[\\\\/]tickets[\\\\/][\\w-]+[\\\\/]private[\\\\/]scratch[\\\\/][\\w.-]+\\.py$/": true,
  "/^git (-C \\S+ )?(status|diff|log|fetch|worktree list|branch --show-current)\\b/": true,
  "/^glab mr (view|diff|list)\\b/": true,
  "/^plannotator annotate\\b/": true
}
```

What those rules let through without asking:
- converting and reading notebooks (jupytext), and private runs (nbconvert)
- deleting `.py` drafts, but only inside a ticket's `private/scratch`
- read-only git and glab commands (and `git fetch`), and opening a plan in Plannotator

Still asks, on purpose: `git worktree add/remove`, `git commit`, `git push`, `glab mr create`, `glab mr note`, the deck
build script, and **anything else**. If an agent asks to stop processes, inspect your system,
install packages or rewrite notebooks, click **Skip**: the agents aren't supposed to do that
(see `ds-data-rules`). Don't use a catch-all rule like `"/.*/": true`.

On a managed laptop your organization may lock these settings. If allowed commands still ask,
update VS Code: some versions ignore these rules in "Default Approvals" mode.

## Managing tickets and agents: Plannotator Inbox or something else?

**Recommended: the Plannotator Inbox**, which you already have with Plannotator. It's one window
where agents leave messages and questions you answer with a click, without blocking the chat.
The agents use it for interview rounds and approvals when it's available, one thread per ticket.
Open it with `plannotator inbox --open`. To let Copilot agents post to it, add its MCP server in
VS Code (*MCP: Add Server* → command → `plannotator inbox mcp`). Whether replies flow back into a
running Copilot chat by themselves depends on the versions; if not, say "continue" after answering.

Alternatives, if you want a board with all tickets and agents side by side:
- **GitHub Copilot app / Agent Sessions view in VS Code**: built in, shows your running agent
  chats; nothing extra to install. Doesn't know about Jira or GitLab.
- **Vibe Kanban**: open-source kanban board that runs coding agents (Copilot CLI among them) per
  task in its own worktree. Closest to "a board per ticket", but community-maintained and it
  manages its own worktrees, so it overlaps with the workspace layout here.
- **GitKraken (Kepler)**: commercial; agent sessions per worktree with GitLab and Jira
  integrations. Check licence and client policy first.

The workspace itself (a folder per ticket with `ticket.md` and the plan's `status`) is already the
overview: `tickets/*/ticket.md` lists everything you have open.

## Troubleshooting

| Problem | Fix |
|---|---|
| `uv` not found by the agent | Install uv, open a new terminal, restart VS Code completely |
| The notebook fails on an import when run privately | The project's environment lacks that package: `uv add <package>` |
| `plannotator` not found | Not on your PATH: see the installer's message, then restart VS Code. The agents fall back to chat review. |
| No handoff buttons | Pick the next agent manually and point it at the plan file |
| `git worktree add` fails: branch already exists | The ticket was started before: continue it, or pick another branch name |
| Agents can't read Jira | Start the Atlassian MCP server (Extensions → MCP servers) and sign in; or just give the title |
| `glab` asks for a host or says 401 | `glab auth status`; log in again with a fresh token (`glab auth login --hostname ...`) |
| The plugin doesn't update | Plugins page → refresh icon, or Configure Marketplaces → Refresh Marketplace |

## Maintaining this repo

- The plugin lives in `plugins/ds-workflow/` (agents in `agents/`, skills in `skills/`); the
  catalog is `.github/plugin/marketplace.json`.
- There are no scripts: everything is markdown instructions. Bump `version` in `plugin.json`
  and `marketplace.json` on every change, so VS Code offers the update.
