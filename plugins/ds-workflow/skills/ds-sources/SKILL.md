---
name: ds-sources
description: "How to read the sources of an investigation safely and read-only: Confluence and Jira through the Atlassian MCP server, GitLab repositories through clones and glab, and AWS or other platforms through what the user provides. Use when a plan step checks documentation, repositories or platforms, e.g. which data sources exist where."
---

# Reading sources for an investigation

Everything is **read-only**: never create, edit, comment on or move anything in Confluence,
Jira, GitLab or any platform, even if asked; say that this setup only reads and the user makes
changes themselves. The data rules still hold (**ds-data-rules**): metadata (names, locations,
schemas, owners, descriptions, row counts) is fine, data values never are.

## Confluence (Atlassian MCP server)

- Search with the server's Confluence search tool (by space, title or text), then read the pages
  you need. Start narrow: the space or page the user named.
- Note for every finding the page title, its link and its last-updated date: Confluence is often
  out of date, so a finding from a page is a **claim**, not a fact, until another source
  (a repo, the platform, the user) confirms it.
- Don't copy long passages into the findings: summarise in your own words and link the page.

## Jira (Atlassian MCP server)

Read tickets only (key, title, status, link, and the description as a prompt for questions;
**ds-ticket**). Never write.

## GitLab repositories

- Clone repositories you need to read into the project's `repos/` (`git clone <url> repos/<name>`),
  or update an existing clone (`git -C repos/<name> pull`). Read code, configs, READMEs, SQL and
  pipeline definitions there; for notebooks use the code-only command (**ds-data-rules**).
- To find repositories or files without cloning: `glab api "projects?search=<word>"` and
  `glab api "projects/<url-encoded path>/repository/tree?recursive=true"` (read-only GET calls).
- Note for every finding the repo, the file path and the branch or commit.
- Never commit, push or change files in `repos/`; investigation tickets don't need a worktree.

## AWS and other platforms

There's no AWS access from the agent's side. When a step needs information from a platform
(Glue or Athena databases and tables, S3 prefixes, SageMaker resources), ask the user for it,
precisely: what to look up, where, and in which form, e.g.

> In the AWS console → Glue → Databases, export or paste the list of databases in account
> <name>, and for database `<x>` the table names with their location and last-updated date.
> Names and metadata only, no data previews. Save it as `tickets/<KEY>/inputs/<name>.txt`.

- Read only files the user put in `tickets/<KEY>/inputs/` for this purpose. If a file looks like it
  contains data rows instead of metadata, stop reading it, tell the user, and ask them to remove it.
- Note for every finding which input file it came from and when the user captured it.

## Recording findings

Every finding gets a **source** (page link, repo path, input file) and a **confidence**:
*confirmed* (seen in the system itself or confirmed by the user), *documented* (only on a
Confluence page or in a README), or *unclear* (conflicting or incomplete). Conflicts between
sources are findings too: list both and what would settle it.
