#!/usr/bin/env python3
"""Thin, safe wrapper around the GitLab CLI (glab) for the MR agents.

    python3 glab_mr.py create --title "Churn drivers analysis" --description-file mr/churn.md [--target main] [--draft]
    python3 glab_mr.py fetch  --mr 42 --out reviews/mr-42
    python3 glab_mr.py note   --mr 42 --file reviews/mr-42/comments.md

Why a wrapper instead of raw glab:
  * fetch strips notebook outputs from .ipynb changes (outputs can contain data) and
    never downloads data files; it writes plain markdown the agent can read.
  * note only posts a comments file whose front matter says `status: approved`,
    i.e. after the user reviewed it (e.g. in Plannotator).
  * text is passed as arguments, not through a shell, so quoting can't break.

Requires `glab` authenticated for the repo's GitLab instance (`glab auth status`).
Run from inside the repository.
"""

from __future__ import annotations

import argparse
import difflib
import json
import subprocess
import sys
import urllib.parse
from pathlib import Path

DATA_EXT = (".parquet", ".csv", ".tsv", ".duckdb", ".pkl", ".pickle", ".joblib", ".xlsx",
            ".xls", ".feather", ".arrow", ".npy", ".npz", ".h5", ".jsonl", ".db", ".sqlite")


def glab(*args: str, check: bool = True) -> str:
    r = subprocess.run(["glab", *args], capture_output=True, text=True)
    if check and r.returncode != 0:
        sys.exit(f"glab {' '.join(args[:3])} failed: {r.stderr.strip()[:500]}")
    return r.stdout


def current_branch() -> str:
    return subprocess.run(["git", "rev-parse", "--abbrev-ref", "HEAD"], capture_output=True, text=True).stdout.strip()


# --------------------------------------------------------------------------- create


def cmd_create(a) -> None:
    desc = Path(a.description_file).read_text()
    args = ["mr", "create", "--title", a.title, "--description", desc,
            "--source-branch", a.source or current_branch(), "--yes"]
    if a.target:
        args += ["--target-branch", a.target]
    if a.draft:
        args.append("--draft")
    for label in a.label or []:
        args += ["--label", label]
    if a.push:
        args.append("--push")
    print(glab(*args).strip())


# --------------------------------------------------------------------------- fetch


def notebook_as_text(raw: str) -> str:
    """Notebook JSON -> percent-format text with all outputs removed."""
    try:
        nb = json.loads(raw)
    except json.JSONDecodeError:
        return "(could not parse notebook)"
    parts = []
    for c in nb.get("cells", []):
        src = "".join(c.get("source", [])) if isinstance(c.get("source"), list) else c.get("source", "")
        if c.get("cell_type") == "markdown":
            parts.append("# %% [markdown]\n" + "\n".join("# " + ln for ln in src.splitlines()))
        else:
            parts.append("# %%\n" + src)
    n_out = sum(1 for c in nb.get("cells", []) if c.get("outputs"))
    head = f"# (outputs stripped; {n_out} cell(s) had outputs committed)\n" if n_out else ""
    return head + "\n\n".join(parts) + "\n"


def parse_json_stream(text: str) -> list:
    """`glab api --paginate` may print one JSON array per page back to back."""
    dec, i, items = json.JSONDecoder(), 0, []
    text = text.strip()
    while i < len(text):
        obj, j = dec.raw_decode(text, i)
        items.extend(obj if isinstance(obj, list) else [obj])
        i = j
        while i < len(text) and text[i].isspace():
            i += 1
    return items


def file_at(path: str, ref: str) -> str | None:
    enc = urllib.parse.quote(path, safe="")
    r = subprocess.run(["glab", "api", f"projects/:id/repository/files/{enc}/raw?ref={ref}"],
                       capture_output=True, text=True)
    return r.stdout if r.returncode == 0 else None


def cmd_fetch(a) -> None:
    out = Path(a.out)
    out.mkdir(parents=True, exist_ok=True)
    mr = json.loads(glab("api", f"projects/:id/merge_requests/{a.mr}"))
    refs = mr.get("diff_refs") or {}
    changes = parse_json_stream(glab("api", "--paginate", f"projects/:id/merge_requests/{a.mr}/diffs?per_page=100"))
    meta = [
        f"# MR !{a.mr}: {mr.get('title', '')}",
        f"- author: {mr.get('author', {}).get('username', '?')}",
        f"- branches: {mr.get('source_branch')} -> {mr.get('target_branch')}",
        f"- url: {mr.get('web_url')}",
        f"- draft: {mr.get('draft', mr.get('work_in_progress'))}",
        "", "## Description", mr.get("description") or "(empty)",
    ]
    (out / "mr.md").write_text("\n".join(meta) + "\n")

    sections, skipped = [], []
    for ch in changes:
        path = ch.get("new_path") or ch.get("old_path")
        if path.lower().endswith(DATA_EXT):
            skipped.append(f"- {path} (data file, content not fetched)")
            continue
        if path.endswith(".ipynb"):
            old = "" if ch.get("new_file") else (file_at(ch["old_path"], refs.get("base_sha", "")) or "")
            new = "" if ch.get("deleted_file") else (file_at(path, refs.get("head_sha", "")) or "")
            diff = "".join(difflib.unified_diff(
                notebook_as_text(old).splitlines(True) if old else [],
                notebook_as_text(new).splitlines(True) if new else [],
                fromfile=f"a/{path}", tofile=f"b/{path}"))
            sections.append(f"## {path} (notebook, outputs stripped)\n```diff\n{diff}```")
        else:
            sections.append(f"## {path}\n```diff\n{ch.get('diff', '')}```")
    body = "\n\n".join(sections)
    if skipped:
        body += "\n\n## Skipped\n" + "\n".join(skipped)
    (out / "diff.md").write_text(body + "\n")
    print(f"wrote {out/'mr.md'} and {out/'diff.md'} ({len(sections)} files, {len(skipped)} skipped)")


# --------------------------------------------------------------------------- note


def cmd_note(a) -> None:
    text = Path(a.file).read_text()
    if not text.startswith("---") or "status: approved" not in text.split("---", 2)[1]:
        sys.exit("refusing to post: the comments file needs front matter with 'status: approved' "
                 "(set by the user after reviewing it).")
    body = text.split("---", 2)[2].strip()
    print(glab("mr", "note", str(a.mr), "--message", body).strip() or "posted")


def main() -> None:
    ap = argparse.ArgumentParser(description="Safe glab wrapper for MR agents")
    sub = ap.add_subparsers(dest="cmd", required=True)
    c = sub.add_parser("create")
    c.add_argument("--title", required=True)
    c.add_argument("--description-file", required=True)
    c.add_argument("--target")
    c.add_argument("--source")
    c.add_argument("--label", action="append")
    c.add_argument("--draft", action="store_true", default=True)
    c.add_argument("--ready", dest="draft", action="store_false", help="open as ready instead of draft")
    c.add_argument("--push", action="store_true", help="push the branch before creating the MR")
    f = sub.add_parser("fetch")
    f.add_argument("--mr", required=True)
    f.add_argument("--out", required=True)
    n = sub.add_parser("note")
    n.add_argument("--mr", required=True)
    n.add_argument("--file", required=True)
    a = ap.parse_args()
    {"create": cmd_create, "fetch": cmd_fetch, "note": cmd_note}[a.cmd](a)


if __name__ == "__main__":
    main()
