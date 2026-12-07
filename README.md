# DS team marketplace — `ds-workflow` plugin for GitHub Copilot in VS Code

Agents and skills for our data science workflow: interview-driven planning, standalone
notebooks that tell the story of the business questions, review, GitLab merge requests and
PowerPoint decks. **Raw data never reaches the LLM**: agents only see validated aggregates.

```mermaid
flowchart TD
    AP[ds-analysis-planner<br/>interviews you] --> PLAN[plans/*.plan.md<br/>you annotate + approve]
    TP[ds-training-planner<br/>interviews you] --> PLAN
    PLAN --> IMP[ds-notebook-implementer<br/>builds + runs notebook]
    IMP --> REV[ds-reviewer<br/>reviews/*.review.md]
    REV -- findings --> IMP
    REV --> MR[ds-mr-creator<br/>draft MR via glab]
    REV --> DECK[ds-deck-builder<br/>asks for template .pptx]
    CHK[ds-mr-checker<br/>interviews you] --> FETCH[fetch MR, outputs stripped] --> CMT[comments.md<br/>you approve] --> POST[posted on MR]
```

## What's inside

| Agent | Does |
|---|---|
| `ds-analysis-planner` | Interviews you, writes an analysis plan with business questions Q1..Qn |
| `ds-training-planner` | Same for models: target, time split, metric tied to the decision, baselines, variants |
| `ds-notebook-implementer` | One implementer for both plan types: builds the notebook, runs it results-only, fixes findings |
| `ds-reviewer` | Reviews your notebook against the plan and the team checklist |
| `ds-mr-creator` | Branch, commit, MR description from plan + review + results, opens a **draft** MR with glab |
| `ds-mr-checker` | Reviews a colleague's MR: interviews you first, posts comments only after your approval |
| `ds-deck-builder` | Notebook → PowerPoint on the team template (asks for the template first) |

| Skill | Holds |
|---|---|
| `ds-interview` | How to interview: one question at a time, summarize back, stop when the template is full |
| `ds-analysis-plan`, `ds-training-plan` | Question banks and plan templates |
| `ds-analysis-notebook`, `ds-training-notebook` | Notebook story and structure, templates in `assets/` |
| `ds-safe-execution` | `run_notebook.py`: executes a notebook, returns only validated `RESULTS` |
| `ds-review-checklist` | Shared by reviewer and MR checker |
| `ds-mr-writing` | `glab_mr.py`: create MR, fetch MR (notebook outputs stripped), post approved comments |
| `ds-notebook-to-pptx` | `inspect_template.py`, `build_deck.py` (native, editable charts in the template's theme) |
| `ds-plannotator` | Plan/comment review in Plannotator, with a chat fallback |
| `ds-project-setup` | Prepares a repo: guard config, .gitignore, VS Code settings, dev deps, nbstripout |

Agents are thin (role, tools, handoffs); the know-how lives in skills so the reviewer and MR
checker share one checklist, and skills also work in Copilot CLI.

## The notebook contract

Every notebook is a standalone jupytext `.py` (paired with `.ipynb`) with exactly:

1. Imports & Config 2. Helper functions 3. Data loading and Preprocessing 4. Analysis

Section 4 has one `### 4.k Qk: <question>` per business question from the plan, each ending in
`**Answer Qk:** …`, plus a final answers table. Minimal markdown, asserts as sanity checks, no
modules or test files outside the notebook. Each answer's numbers go into a plain `RESULTS = {}`
dict, the only thing agents can see.

The plan file is the hand-off contract between agents (`status: draft → approved → implemented →
reviewed → mr-open → presented`). Handoff buttons are a shortcut; if they're missing, pick the
next agent and point it at the plan file.

## How "results only" is enforced

- `run_notebook.py` runs the notebook headless, keeps the executed notebook in `.private_logs/`
  (yours only), and returns section timings, validated `RESULTS` and redacted errors.
  Tables need a count column `n` with every group ≥ 10, or a single label column (feature/bin
  names). Identifier-like columns, free text and row dumps are blocked.
- A `preToolUse` hook (`scripts/data_guard.py`), active only in repos with a `ds-workflow.toml`,
  denies reading data files, notebooks with outputs and `.private_logs/`, running notebook cells
  in the editor, and terminal commands outside an allowlist (git basics, uv, jupytext, ruff,
  plannotator, this plugin's own scripts).
- It's a strong guardrail, not a proof: keep data outside the repo where possible and keep the
  rule "no rows in RESULTS, no row dumps to files" in the team's review culture.

## Install

1. Put this folder in a Git repository on our GitLab (as-is, `.github/plugin/marketplace.json` is
   the catalog).
2. VS Code: enable `chat.plugins.enabled` (may be managed by your organization) and
   `chat.useHooks`.
3. Add the marketplace: Chat view → cog → **Agent Customizations** → **Plugins** → add
   marketplace → paste the Git repository URL. Or in `settings.json`:
   `"chat.plugins.marketplaces": ["https://<gitlab-host>/<group>/ds-agent-marketplace.git"]`.
   To try it before pushing: Command Palette → **Chat: Install Plugin from Source** → this folder's
   `plugins/ds-workflow`.
4. Install `ds-workflow`. In a project repo, ask any agent to "set up this repo for ds-workflow"
   (skill `ds-project-setup`).
5. For MRs: install and log in to `glab` (`glab auth login --hostname <gitlab-host>`).
   For visual plan review: install Plannotator (`ds-plannotator` skill).

Copilot CLI: `copilot plugin marketplace add <git-url-or-local-path>` then
`copilot plugin install ds-workflow@ds-team-marketplace`.

## Things to verify on first use (formats are still moving)

- **Handoff buttons** work in VS Code's Local agent harness only, which VS Code plans to remove
  in February 2027. The plan files keep the flow working without them.
- **Agent names in handoffs**: if VS Code prefixes plugin agents (e.g. `ds-workflow:...`) and a
  handoff button doesn't appear, adjust the `agent:` values in `agents/*.agent.md`.
- **Hook payloads**: run `python3 dev/tests/test_data_guard.py`, then try a denied action in
  VS Code (e.g. ask an agent to open a `.csv`) to confirm the hook fires in your setup.
- **Plannotator from VS Code**: `plannotator annotate <file>` from the agent's terminal. If it
  doesn't hand feedback back in your setup, the skill falls back to chat comments.
- **glab flags** used by `glab_mr.py` (`mr create --draft --push --yes`, `mr note --message`,
  `api projects/:id/...`): check against your glab version with `glab mr create --help`.

## Troubleshooting the data guard

Since 0.1.1 the guard always explains itself. If agents report a refusal starting with
`[ds-workflow data guard]`, the text says why:

| Message | Cause | Fix |
|---|---|---|
| `cannot find the plugin folder` | VS Code passed no plugin path and the plugin wasn't found in VS Code's plugin folders either | Reinstall the plugin; send the maintainer the output of the `find` command below |
| `no working Python 3.9+ found` | No usable Python in the environment VS Code runs hooks in | macOS: `brew install python` (or the Xcode Command Line Tools); Windows: install Python 3 so `py -3` works |
| `internal error in data_guard.py` | A bug in the guard | Send the full message to the plugin maintainer |
| anything else | The guard did its job | Read the reason; allow extra commands under `[guard]` in `ds-workflow.toml` if needed |

How the hook finds itself: it uses `${PLUGIN_ROOT}` (or `COPILOT_PLUGIN_ROOT` / `CLAUDE_PLUGIN_ROOT`)
when VS Code provides it, and otherwise searches VS Code's plugin install folders (there is an open
VS Code issue where Copilot-format plugins don't get `${PLUGIN_ROOT}` in `hooks.json`).
It then uses Homebrew `python3`, `python3` or `python` on macOS/Linux, and `py -3` / `python` on Windows.
The Windows (PowerShell) variant hasn't been run yet; test it before rolling out to Windows users.

**Check the guard by hand:** `python3 "<plugin folder>/scripts/data_guard.py" --self-test`

**Find the installed plugin folder (macOS):**
`find ~/Library/Application\ Support/Code* -path "*ds-workflow/scripts/data_guard.py" 2>/dev/null`

**Unblock temporarily:** turning off `chat.useHooks` stops all hooks, including the data guard.
Only do this in a repo without real data.

## Maintaining

- Bump `version` in `plugins/ds-workflow/plugin.json` and `.github/plugin/marketplace.json` on change.
- Tests: `python3 dev/tests/test_data_guard.py`, `bash dev/tests/test_hook_launcher.sh`, and the smoke test in `dev/tests/smoke_test.py`
  (synthetic data only).
- Add a new plugin under `plugins/` and list it in `marketplace.json`.
