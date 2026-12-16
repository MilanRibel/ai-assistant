---
name: ds-task-plan
description: "Question bank and plan template for a general task that isn't an analysis or training notebook, e.g. investigating which data sources exist on which platforms, checking documentation and repositories, or a small change: a step-by-step plan with sources, actions, expected results and pre-agreed decision points, delivered as a findings report. Use when planning such a task or writing tickets/<KEY>/plan.md with type task."
---

# Task plan: a step-by-step plan for any task

For work that isn't a notebook: an investigation (which data sources exist where, how a
pipeline works, what a repo does), an inventory, a check of documentation against reality, or a
small change to a repo. Build the use-case brief `tickets/<KEY>/brief.md` (**ds-use-case-brief**)
with the iterative interview (**ds-interview**), using the question bank below. Only when the
brief's understanding is **confirmed**, write `tickets/<KEY>/plan.md` with the template and let the
user review it (**ds-plannotator**).

**The test for a good plan** is the same as for notebooks: someone who wasn't in the interview
could carry it out without asking a question. Every step names the source, the exact thing to
look for, where the result goes, and what happens next for each outcome.

## Question bank

Goal and use
- What should exist at the end, and who uses it for what decision? (e.g. "a list of data
  sources per platform, so the team can choose where to build the new pipeline")
- What does "done" look like: which questions must the result answer?

Scope
- Which platforms, accounts, environments, spaces, groups or repositories are in, and which are
  explicitly out? Which period or version?
- How deep per item: just existence and location, or also schema, owner, refresh, quality?

Sources
- Where to look first: Confluence spaces or pages, GitLab groups or repos, platforms (AWS
  accounts, databases), people. What does the user already know, and what do they trust?
- For platforms without agent access: what can the user look up and provide (**ds-sources**)?

Expectations and decisions (**ds-interview** 2b, adapted)
- Per question: what do you expect to find? What would surprise you?
- Decision points: what to do when a source is missing, outdated or contradicts another
  (e.g. "Confluence lists a table the Glue catalog doesn't have → ask the data owner, mark *unclear*").
- When to stop: a time box, a number of sources, or "until every in-scope platform is covered".

Output
- The findings report's structure: per platform, per source, per question? A table, a list?
- Extra outputs: confirmed sources into the project's `docs/data-sources.md`, a deck, an MR?

## Template

```markdown
---
type: task
status: draft          # draft -> approved -> in-progress -> implemented -> (changes-requested -> implemented)* -> reviewed
title: <short title>
language: nl | en
context: tickets/<KEY>/brief.md
owner: <name>
created: <YYYY-MM-DD>
output: tickets/<KEY>/findings.md
---
# <Title>

## Goal
<2-4 sentences: what exists at the end, who uses it for what>

## Questions to answer
- Q1: <...> — expected: <...>
- Q2: ...

## Scope
- In: <platforms, accounts, spaces, repos, environments>
- Out: <...>
- Depth per item: <existence and location | + schema | + owner and refresh | ...>

## Sources (in order)
| # | Source | How (ds-sources) | For questions |
|---|---|---|---|
| S1 | Confluence space <X>, page "<title>" | Atlassian MCP: search + read | Q1, Q2 |
| S2 | GitLab group <path> | glab search, clone into repos/ | Q1 |
| S3 | AWS account <name>: Glue databases | user provides list in inputs/ | Q1 |

## Decision points
- **D1** (after step 2): <e.g. Confluence lists sources not found in the repos>
  - A: <rule> → steps 3a, 4a
  - B: <rule> → step 3b
- **Stop rule:** <time box or coverage>

## Steps
### Step 1: <what> (S1, answers Q1)
- Action: <exactly what to look for and where>
- Record: <which table or section of findings.md, which fields>
- Done when: <...>
- Checkpoint: <if a decision point follows: what to report>

### Step 2: ...

## Findings report (findings.md) structure
<sections and table columns, e.g. one table per platform: source | location | owner | refresh | confidence | where found>

## Done when
- Every question has an answer with sources, or an explicit "unknown, because ..."
- Every decision point has a recorded outcome, confirmed by the user
- Open points and conflicts are listed with who could settle them

## Out of scope
- <...>

## Progress (filled in by the implementer)
| Step / decision | Outcome | Summary | Confirmed by user on |
|---|---|---|---|
```

Requests for the user (e.g. an AWS list) are steps too: write exactly what to look up, where,
and in which form, so the implementer can pass them on unchanged.
