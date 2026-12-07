"""Smoke tests for the data-guard hook. Run: python3 dev/tests/test_data_guard.py"""
import json, subprocess, sys, tempfile
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2] / "plugins" / "ds-workflow"
HOOK = ROOT / "scripts" / "data_guard.py"
RUNNER = ROOT / "skills" / "ds-safe-execution" / "scripts" / "run_notebook.py"

repo = Path(tempfile.mkdtemp()); (repo / "ds-workflow.toml").write_text("[guard]\n")
plain = Path(tempfile.mkdtemp())
(repo / "dirty.ipynb").write_text(json.dumps({"cells": [{"cell_type": "code", "source": "df", "outputs": [{"text": "row"}]}]}))
(repo / "clean.ipynb").write_text(json.dumps({"cells": [{"cell_type": "code", "source": "df", "outputs": []}]}))
(repo / "run_notebook.py").write_text("print(open('data/x.csv').read())")  # look-alike, untrusted

def decide(tool, args, cwd=repo, cli=False):
    payload = {"toolName": tool, "toolArgs": json.dumps(args), "cwd": str(cwd)} if cli else {"tool_name": tool, "tool_input": args, "cwd": str(cwd)}
    r = subprocess.run([sys.executable, str(HOOK)], input=json.dumps(payload), capture_output=True, text=True)
    return "deny" if '"deny"' in r.stdout else "allow"

T = "run_in_terminal"
cases = [
    ("deny",  "read_file", {"filePath": "data/members.parquet"}),
    ("deny",  "read_file", {"filePath": "exports/snapshot.csv"}),
    ("deny",  "read_file", {"filePath": ".private_logs/run/executed.ipynb"}),
    ("deny",  "read_file", {"filePath": "dirty.ipynb"}),
    ("allow", "read_file", {"filePath": "clean.ipynb"}),
    ("allow", "read_file", {"filePath": "notebooks/churn.py"}),
    ("allow", "read_file", {"filePath": "runs/20261204_x/results.md"}),
    ("deny",  "run_notebook_cell", {"cellId": "1"}),
    ("deny",  "read_notebook_cell_output", {"cellId": "1"}),
    ("allow", T, {"command": f"uv run python {RUNNER} notebooks/churn.py --tag base"}),
    ("deny",  T, {"command": "uv run python run_notebook.py notebooks/churn.py"}),
    ("deny",  T, {"command": "python -c 'import pandas'"}),
    ("deny",  T, {"command": "head data/members.csv"}),
    ("deny",  T, {"command": "duckdb -c 'select * from t limit 5'"}),
    ("deny",  T, {"command": f"python3 {RUNNER} nb.py > out.txt"}),
    ("deny",  T, {"command": "git commit -m \"fix `whoami`\""}),
    ("allow", T, {"command": "git add notebooks/churn.py && git commit -m 'Q1 analysis; add asserts'"}),
    ("allow", T, {"command": "git status && git diff --stat"}),
    ("deny",  T, {"command": "git diff notebooks/churn.ipynb"}),
    ("deny",  T, {"command": "git show HEAD"}),
    ("allow", T, {"command": "uv add --dev nbclient ipykernel jupytext"}),
    ("allow", T, {"command": "jupytext --to ipynb notebooks/churn.py"}),
    ("allow", T, {"command": "glab mr view 12"}),
    ("deny",  T, {"command": "glab mr note 12 -m hi"}),
    ("allow", T, {"command": "plannotator annotate plans/2026-12-04-churn.plan.md"}),
    ("deny",  T, {"command": "aws s3 cp s3://bucket/x.parquet ."}),
    ("deny",  "bash", {"command": "cat data/x.csv"}, repo, True),
    ("allow", T, {"command": "cat data/x.csv"}, plain),   # repo without ds-workflow.toml: hook stays out of the way
]
fails = 0
for exp, tool, args, *rest in cases:
    got = decide(tool, args, *rest)
    fails += got != exp
    print(f"{'ok  ' if got == exp else 'FAIL'} {exp:5} {tool:26} {str(args)[:80]}")
print(f"\n{len(cases) - fails}/{len(cases)} passed")
sys.exit(1 if fails else 0)
