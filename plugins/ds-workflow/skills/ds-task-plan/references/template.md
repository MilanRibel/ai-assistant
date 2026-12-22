# ds-task-plan: plan template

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

**Length:** the plan is read at every build step, so don't repeat the brief: refer to it
(`brief: Q1`, `brief: scope`) instead of restating context, definitions or reasons. Steps are
bullets, not prose. Leave out a line or section that has nothing to add; no "n/a".
