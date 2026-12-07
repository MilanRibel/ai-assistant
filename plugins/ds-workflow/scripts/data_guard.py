#!/usr/bin/env python3
"""preToolUse hook for the ds-workflow plugin: keep raw data away from the LLM.

Active only in repositories that opt in with a `ds-workflow.toml` file at the repo
root (created by the ds-project-setup skill). Elsewhere it allows everything.

In an opted-in repo it denies tool calls that would:
  * read or edit a data file (parquet, csv, duckdb, pickle, ...) or a private folder
  * touch a notebook (.ipynb) that still contains cell outputs
  * run or read notebook cells through the editor (outputs bypass the results check)
  * run a terminal command that is not on the allowlist

Code on data runs only through this plugin's own scripts (run_notebook.py etc.),
which return validated aggregates. Fails closed when the payload is unreadable.
"""

from __future__ import annotations

import json
import os
import re
import shlex
import sys
from pathlib import Path

PLUGIN_DIR = Path(__file__).resolve().parents[1]

DATA_EXTENSIONS = {
    ".parquet", ".pq", ".csv", ".tsv", ".gz", ".duckdb", ".wal", ".db", ".sqlite",
    ".sqlite3", ".feather", ".arrow", ".ipc", ".orc", ".avro", ".pkl", ".pickle",
    ".joblib", ".npy", ".npz", ".h5", ".hdf5", ".xlsx", ".xls", ".sav", ".sas7bdat",
    ".dta", ".jsonl", ".ndjson",
}
BLOCKED_DIRS = {"data", ".private_logs", ".aws", "catboost_info", "mlruns"}
BLOCKED_NAMES = {".env", "credentials"}
CODE_EXTS = (".py", ".md", ".toml", ".sql", ".yml", ".yaml", ".json", ".txt", ".cfg")

TERMINAL_TOOLS = re.compile(r"(terminal|bash|shell|powershell|^execute|runcommand)", re.I)
NOTEBOOK_EXEC_TOOLS = re.compile(r"notebook.*(run|exec|output)|(run|exec).*notebook|cell_?output", re.I)


# --------------------------------------------------------------------------- helpers


def deny(reason: str) -> None:
    reason = f"[ds-workflow data guard] {reason}"
    print(json.dumps({
        "permissionDecision": "deny",
        "permissionDecisionReason": reason,
        "hookSpecificOutput": {
            "hookEventName": "PreToolUse",
            "permissionDecision": "deny",
            "permissionDecisionReason": reason,
        },
    }))
    sys.exit(0)


def find_config(start: Path) -> Path | None:
    for d in [start, *start.parents]:
        f = d / "ds-workflow.toml"
        if f.exists():
            return f
    return None


def load_config(path: Path) -> dict:
    try:
        import tomllib

        return tomllib.loads(path.read_text()).get("guard", {})
    except Exception:
        return {}


def strings(obj) -> list[str]:
    if isinstance(obj, str):
        return [obj]
    if isinstance(obj, dict):
        return [s for v in obj.values() for s in strings(v)]
    if isinstance(obj, list):
        return [s for v in obj for s in strings(v)]
    return []


class Guard:
    def __init__(self, cwd: Path, cfg: dict):
        self.cwd = cwd
        self.data_ext = DATA_EXTENSIONS | {e.lower() for e in cfg.get("extra_data_extensions", [])}
        self.blocked_dirs = BLOCKED_DIRS | set(cfg.get("extra_blocked_dirs", []))
        self.extra_cmds = [re.compile(rf"^{p}$") for p in cfg.get("extra_allowed_commands", [])]

    # ---------------------------------------------------------------- paths

    def path_problem(self, raw: str) -> str | None:
        s = raw.strip().strip("'\"")
        if not s or len(s) > 500 or "\n" in s:
            return None
        low = s.lower()
        name = Path(low).name
        for ext in self.data_ext:
            if low.endswith(ext):
                return f"'{s}' is a data file ({ext}). Agents never read data; run the notebook with run_notebook.py and read its validated results."
        hit = set(Path(low).parts) & {d.lower() for d in self.blocked_dirs}
        if hit:
            return f"'{s}' is inside a private folder ({', '.join(sorted(hit))})."
        if name in BLOCKED_NAMES:
            return f"'{s}' may contain secrets."
        if low.endswith(".ipynb"):
            f = Path(s) if Path(s).is_absolute() else self.cwd / s
            if f.exists():
                try:
                    nb = json.loads(f.read_text())
                    if any(c.get("outputs") for c in nb.get("cells", [])):
                        return (f"notebook '{s}' contains cell outputs, which may hold data. "
                                "Work on its paired .py file instead, or ask the user to clear outputs.")
                except Exception:
                    return f"notebook '{s}' could not be checked for outputs."
        return None

    # ---------------------------------------------------------------- commands

    def trusted_script(self, path: str) -> bool:
        p = Path(path).expanduser()
        p = p if p.is_absolute() else self.cwd / p
        try:
            return p.resolve().is_relative_to(PLUGIN_DIR) and p.suffix == ".py"
        except OSError:
            return False

    def segment_ok(self, toks: list[str]) -> str | None:
        joined = " ".join(toks)
        if any(r.match(joined) for r in self.extra_cmds):
            return None
        t = toks[:]
        if t[:2] == ["uv", "run"]:
            t = t[2:]
            while t and t[0].startswith("-"):  # uv run --with x / --no-project
                t = t[2:] if t[0] in ("--with", "--python", "--project") else t[1:]
        if not t:
            return "empty command."
        head = t[0]

        if head in ("python", "python3"):
            if len(t) >= 2 and self.trusted_script(t[1]):
                return None
            return ("running Python directly is blocked. Run notebooks with the ds-safe-execution "
                    "skill's run_notebook.py, which returns validated aggregates only.")
        if head == "uv" and len(t) >= 2 and t[1] in ("add", "remove", "sync", "lock", "tree", "init"):
            return None
        if head == "uv" and t[1:3] == ["pip", "list"]:
            return None
        if head == "jupytext" and any(a in t for a in ("--to", "--sync", "--set-formats", "--update")):
            return None
        if head == "nbstripout":
            return None
        if head == "ruff" and len(t) >= 2 and t[1] in ("check", "format"):
            return None
        if head == "git":
            sub = t[1] if len(t) > 1 else ""
            if sub in ("status", "log", "add", "commit", "branch", "switch", "checkout", "push",
                       "fetch", "pull", "rev-parse", "restore", "stash", "remote", "merge-base"):
                return None
            if sub == "diff":
                if "--stat" in t or "--name-only" in t:
                    return None
                paths = [a for a in t[2:] if not a.startswith("-") and ".." not in a]
                if paths and all(a.endswith(CODE_EXTS) for a in paths):
                    return None
                return "git diff is allowed with --stat/--name-only or on explicit code/markdown paths (never notebooks)."
            return f"git {sub} is not on the allowlist."
        if head == "glab":
            sub = t[1:3]
            if sub and sub[0] == "mr" and len(sub) > 1 and sub[1] in ("view", "list"):
                return None
            if sub and sub[0] == "auth" and len(sub) > 1 and sub[1] == "status":
                return None
            return ("use the ds-mr-writing skill's glab_mr.py for creating MRs, fetching MR changes "
                    "(notebook outputs stripped) and posting approved comments.")
        if head == "plannotator" and len(t) >= 2 and t[1] in ("annotate", "review", "sessions"):
            return None
        if head in ("soffice", "libreoffice") and "--headless" in t and "--convert-to" in t:
            return None
        if head in ("ls", "pwd", "which", "mkdir", "tree"):
            return None
        return (f"'{head}' is not on the allowlist. Code on data runs only through run_notebook.py "
                "(results only). Add project-specific commands under [guard] extra_allowed_commands in ds-workflow.toml.")

    def command_problem(self, cmd: str) -> str | None:
        if "$(" in cmd or "`" in cmd or "<(" in cmd or ">(" in cmd:
            return "command substitution / backticks are not allowed. Write text to a file and pass the file instead."
        try:
            lex = shlex.shlex(cmd, posix=True, punctuation_chars=True)
            lex.whitespace_split = True
            toks = list(lex)
        except ValueError:
            return "could not parse command."
        seg: list[str] = []
        for tok in toks + [";"]:
            if tok in ("&&", "||", ";", "|", "&"):
                if seg:
                    p = self.segment_ok(seg)
                    if p:
                        return p
                    for a in seg[1:]:
                        if not a.startswith("-"):
                            pp = self.path_problem(a)
                            if pp:
                                return pp
                seg = []
            elif set(tok) <= set("<>&|;") :
                return f"redirection ('{tok}') is not allowed."
            else:
                seg.append(tok)
        return None


def main() -> None:
    raw = sys.stdin.buffer.read().decode("utf-8", "replace")
    try:
        payload = json.loads(raw or "{}")
    except json.JSONDecodeError:
        deny("could not parse the tool call; denied by default.")
        return
    cwd = Path(payload.get("cwd") or os.getcwd())
    cfg_path = find_config(cwd)
    if cfg_path is None:
        sys.exit(0)  # repo has not opted in
    g = Guard(cfg_path.parent, load_config(cfg_path))

    tool = str(payload.get("tool_name") or payload.get("toolName") or "")
    args = payload.get("tool_input", payload.get("toolArgs", {}))
    if isinstance(args, str):
        try:
            args = json.loads(args)
        except json.JSONDecodeError:
            args = {"raw": args}

    if NOTEBOOK_EXEC_TOOLS.search(tool):
        deny("running or reading notebook cells in the editor is blocked: outputs could contain data. Use run_notebook.py.")

    if TERMINAL_TOOLS.search(tool):
        cmd = str(args.get("command") or args.get("cmd") or args.get("raw") or "") if isinstance(args, dict) else ""
        p = g.command_problem(cmd) if cmd.strip() else "empty command."
        if p:
            deny(p)
        return

    for s in strings(args):
        p = g.path_problem(s)
        if p:
            deny(p)


def self_test() -> None:
    """Quick check that the guard can run: `python3 data_guard.py --self-test`."""
    print(f"ds-workflow data guard OK | python {sys.version.split()[0]} | plugin dir {PLUGIN_DIR}")


if __name__ == "__main__":
    if "--self-test" in sys.argv:
        self_test()
        sys.exit(0)
    try:
        main()
    except SystemExit:
        raise
    except BaseException as e:  # fail closed, but say why instead of "hook errored"
        deny(f"internal error in data_guard.py ({type(e).__name__}: {str(e)[:200]}). "
             f"Please report this; python {sys.version.split()[0]}.")
