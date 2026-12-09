# ds-workflow: AI agents for data science notebooks (GitHub Copilot in VS Code)

Agents and skills that help you plan, build, review and present analysis and model notebooks.
Notebooks tell a **story**: context, findings and what they mean, with commented, readable
code and presentation-ready figures.

- **Your colleagues don't need AI.** Everything the assistant creates lives in one gitignored
  folder, `.ai/`. A push only contains normal notebooks (`.ipynb`) and figures.
- **Raw data stays out of the AI.** Agents read notebook code, never data or cell outputs, and
  only learn aggregated key numbers. This is a working rule the agents follow (see
  [Data rules](#data-rules)), not a technical block.

```mermaid
flowchart TD
    AP[Analysis planner<br/>interviews you in rounds] --> BRIEF[.ai/context/…md<br/>use-case brief, you confirm]
    TP[Training planner<br/>interviews you in rounds] --> BRIEF
    BRIEF --> PLAN[.ai/plans/…plan.md<br/>you approve]
    PLAN --> IMP[Notebook implementer<br/>writes + runs the notebook]
    IMP --> REV[Reviewer<br/>.ai/reviews/…review.md]
    REV -- findings --> IMP
    REV --> MR[MR creator<br/>draft MR via glab]
    REV --> DECK[Deck builder<br/>slides with the notebook's figures]
    CHK[MR checker<br/>interviews you] --> CMT[comments, you approve] --> POST[posted on the MR]
```

## 1. Install (once per computer)

You need **VS Code with GitHub Copilot**, **git** and **uv**. The rest is optional.

| Tool | Windows (PowerShell) | macOS |
|---|---|---|
| uv (required) | `winget install --id=astral-sh.uv -e` | `brew install uv` |
| glab (only for the MR agents) | `winget install --id=GLab.GLab -e`, then `glab auth login` | `brew install glab`, then `glab auth login` |
| Plannotator (optional, nicer plan review) | `irm https://plannotator.ai/install.ps1 \| iex` | `curl -fsSL https://plannotator.ai/install.sh \| bash` |

On a managed laptop, installs may need IT. After installing, open a **new** terminal and check
`uv --version` (and `glab --version`, `plannotator --help`). If a command isn't found, its folder
isn't on your PATH yet. Restart VS Code completely afterwards.

Then in VS Code:
1. Enable `chat.plugins.enabled` in Settings (your organization may manage this).
2. Chat view → cog → **Agent Customizations** → **Plugins** → add marketplace →
   `https://github.com/MilanRibel/ai-assistant.git`, and install **ds-workflow**.
3. To update later: the refresh icon on the Plugins page, or **Chat: Update Plugins**.

## 2. Set up a project (once per repository)

Open the project in VS Code and ask any ds-workflow agent: **"set up this repo for ds-workflow"**.
It:
- creates the `.ai/` folder (below) and adds `.ai/` to `.gitignore`, the only change in git
- asks a few questions for `.ai/config.md`: language, where the data lives, identifier
  columns that must never be shown, the smallest group size, an optional deck template
- asks whether notebook outputs should be stripped from commits (recommended, since outputs can contain member data)

```
.ai/
  config.md        project defaults for the agents
  context/         one use-case brief per use case: full context, scope, decisions
  plans/           plans from the planners
  reviews/         review files
  mr/              MR descriptions and review comments
  decks/           outlines, build files and finished .pptx
  results/         key numbers (aggregates) written by notebooks
  scratch/         temporary drafts, deleted after use
  private-runs/    executed notebook copies WITH outputs, never read by agents
```

The project's own `pyproject.toml` is not touched. Agents load their tools (jupytext,
nbconvert, python-pptx) on the fly with `uv run --with ...`. The project should use uv; for
conda or pip projects the agents ask which environment to use.

## 3. Use it

Pick an agent in the Copilot chat's agent picker.

1. **Plan:** `ds-analysis-planner` or `ds-training-planner` interviews you **in rounds**:
   - It first reads what's already there and tells you which themes it will cover (context and
     decision, business questions, scope, definitions and data, storyline, constraints).
   - Each round has 3–5 questions. Every question has answer options with **one recommended
     answer** and the reason; reply briefly, e.g. "2.1 B, 2.2 A", or in your own words.
   - After each round it updates the **use-case brief** (`.ai/context/<name>.md`) and adapts the
     next round to your answers.
   - When nothing blocking is open, it summarises the use case and asks whether this is your
     **common understanding**. It only writes the plan after you confirm.

   You then review the plan (in Plannotator or in chat) and approve it.

   **Every later agent reads the brief first** and reasons from it. If something doesn't match
   the brief or isn't covered by it, the agent stops and asks you, again with options and a
   recommendation, and records your decision in the brief.
2. **Build:** `ds-notebook-implementer` writes `notebooks/<name>.ipynb` and `figures/<name>/`,
   runs the notebook privately and writes the story text from the key numbers.
   **Check the result yourself**: open the notebook and run it. You're the only one who sees the real outputs.
3. **Review:** `ds-reviewer` (best in a **new chat**) writes `.ai/reviews/<name>.review.md`.
   With findings, the plan goes to `changes-requested`: the implementer fixes them ("Fix the
   findings") and sets it back to `implemented`, then the reviewer re-checks ("Re-check the review"). Mark findings you disagree with as `→ won't fix: <reason>`.
4. **Share:** `ds-mr-creator` opens a draft MR with only the notebook and figures;
   `ds-deck-builder` asks for your `.pptx` template and builds a deck with the notebook's figures.
5. **Review a colleague's MR:** `ds-mr-checker` asks you for context first and only posts
   comments you've approved.

Handoff buttons at the end of a reply are shortcuts. You can always pick the next agent yourself
and say, for example, "continue with .ai/plans/2026-12-08-churn.plan.md". The plan's `status`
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
- The last cell saves the headline numbers to `.ai/results/` (only when `.ai/` exists). That's
  the only AI-related line in a notebook.

## House style (optional): cm-huisstijl

The marketplace also contains **cm-huisstijl**, the CM house style (based on CM's *Grafische
richtlijnen 2026*) for figures and decks. Install it next to ds-workflow for CM projects and add
`House style: cm-huisstijl` to `.ai/config.md` (the setup asks for it). It sets:
- **Colours:** CM green for the message, warm greys for context, the accent orange sparingly, and
  never green vs. orange as the only difference between series (colour blindness).
- **Fonts and text:** CM Sans when it's installed (fallback Arial), titles without a full stop and never in capitals.
- **Numbers:** Dutch format (`7,8%`, `30.000`).
- **Slides:** always the CM template; no changes to the logo; no AI-generated or stock images.

Without a house style, the agents use a neutral style. Other organisations can add their own
house-style plugin the same way.

## Data rules

The agents are instructed to:
- never open data files, `.ipynb` files directly, or `.ai/private-runs/`
- read notebooks only as code, without outputs (via jupytext)
- run notebooks only into `.ai/private-runs/`, and learn results only from the aggregated key
  numbers (every group at least the minimum size)
- never put row-level values or identifiers in text, figures, key numbers, MRs or slides

These are instructions, not technical blocks. What you can do yourself:
- keep raw data outside the repo, or in a gitignored folder
- strip notebook outputs from commits (offered during setup)
- don't attach data files, screenshots of data, or notebooks that contain outputs to a chat (an attached notebook is sent with its outputs)
- if an agent asks to see data or outputs, say no: it should work around it with aggregates

## Fewer approval prompts (optional)

VS Code asks for approval before most terminal commands an agent runs. To let the plugin's
routine commands run without asking, add this to your **user** settings (Ctrl+Shift+P →
*Preferences: Open User Settings (JSON)*), not to the project's `.vscode/settings.json`, so the
project repo stays free of AI files:

```json
"chat.tools.terminal.autoApprove": {
  "/^uv run --with jupytext jupytext\\b/": true,
  "/^uv run --with nbconvert --with ipykernel jupyter nbconvert\\b/": true,
  "/^(rm|Remove-Item) \\.ai[\\\\/]scratch[\\\\/]/": true,
  "/^git (status|diff|log)\\b/": true,
  "/^glab mr (view|diff|list)\\b/": true,
  "/^plannotator annotate\\b/": true
}
```

What those rules let through without asking:
- converting and reading notebooks (jupytext), and private runs (nbconvert)
- deleting files, but only inside `.ai/scratch`
- read-only git and glab commands, and opening a plan in Plannotator

Still asks, on purpose: `git commit`, `git push`, `glab mr create`, `glab mr note`, the deck
build script, and **anything else**. If an agent asks to stop processes, inspect your system,
install packages or rewrite notebooks, click **Skip**: the agents aren't supposed to do that
(see `ds-data-rules`). Don't use a catch-all rule like `"/.*/": true`.

On a managed laptop your organization may lock these settings. If allowed commands still ask,
update VS Code: some versions ignore these rules in "Default Approvals" mode.

## Troubleshooting

| Problem | Fix |
|---|---|
| `uv` not found by the agent | Install uv, open a new terminal, restart VS Code completely |
| The notebook fails on an import when run privately | The project's environment lacks that package: `uv add <package>` |
| `plannotator` not found | Not on your PATH: see the installer's message, then restart VS Code. The agents fall back to chat review. |
| No handoff buttons | Pick the next agent manually and point it at the plan file |
| The plugin doesn't update | Plugins page → refresh icon, or Configure Marketplaces → Refresh Marketplace |

## Maintaining this repo

- The plugin lives in `plugins/ds-workflow/` (agents in `agents/`, skills in `skills/`); the
  catalog is `.github/plugin/marketplace.json`.
- There are no scripts: everything is markdown instructions. Bump `version` in `plugin.json`
  and `marketplace.json` on every change, so VS Code offers the update.
