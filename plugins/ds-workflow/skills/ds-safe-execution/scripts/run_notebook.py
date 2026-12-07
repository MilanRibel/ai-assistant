#!/usr/bin/env python3
"""Execute a notebook and return only validated results to the agent.

    uv run python <this file> notebooks/churn_drivers.py [--tag baseline]
    uv run python <this file> notebooks/churn_drivers.ipynb

* Accepts a jupytext percent .py file or an .ipynb (existing outputs are ignored).
* Runs it headless in the current Python environment (needs nbclient, nbformat,
  ipykernel, and jupytext for .py files: `uv add --dev nbclient nbformat ipykernel jupytext`).
* The notebook stays standalone: it only fills a plain dict `RESULTS = {}` with
  aggregates. Nothing is imported from this script.
* The executed notebook (with all outputs) is saved to .private_logs/ for the user.
* The agent gets: per-section status and timing, validated RESULTS, and on failure the
  failing cell's code plus a redacted error. Never raw cell output.

Validation of RESULTS (configure in ds-workflow.toml under [results]):
  * table with a count column (n/count/...)  -> every group >= min_group_size rows
  * table without a count column              -> exactly one text label column
    (feature names, bins, segments) and numeric values; <= max_rows rows
  * no identifier-like column names, no long free text, short lists only
"""

from __future__ import annotations

import argparse
import datetime as dt
import json
import math
import re
import subprocess
import sys
import time
from pathlib import Path
from typing import Any

DEFAULTS: dict[str, Any] = {
    "min_group_size": 10,
    "max_rows": 200,
    "max_cols": 60,
    "max_str_len": 80,
    "max_list_len": 24,
    "max_output_chars": 25_000,
    "cell_timeout_seconds": 6 * 3600,
    "working_dir": "notebook",      # "notebook" (Jupyter default) or "repo"
    "runs_dir": "runs",
    "private_logs_dir": ".private_logs",
    "count_col_names": ["n", "count", "n_rows", "n_members", "n_customers", "support"],
    "blocked_column_patterns": [
        r"(^|_)id$", r"^id_", r"_key$", r"uuid", r"guid", r"ssn",
        r"rijksregister", r"insz", r"\bnrn\b", r"national_?(number|id)",
        r"(^|_)(first|last|full|sur)?_?name$", r"naam",
        r"e?-?mail", r"phone", r"telefoon", r"gsm", r"mobile",
        r"address", r"adres", r"straat", r"street", r"huisnummer",
        r"iban", r"account_?number", r"rekening",
        r"birth_?date", r"date_?of_?birth", r"geboorte", r"\bdob\b",
    ],
}


class Violation(Exception):
    pass


# --------------------------------------------------------------------------- config


def repo_root(start: Path) -> Path:
    for d in [start, *start.parents]:
        if (d / "ds-workflow.toml").exists() or (d / ".git").exists():
            return d
    return start


def load_config(root: Path) -> dict:
    cfg = dict(DEFAULTS)
    f = root / "ds-workflow.toml"
    if f.exists():
        import tomllib

        cfg.update(tomllib.loads(f.read_text()).get("results", {}))
    return cfg


# --------------------------------------------------------------------------- validation


class Validator:
    LABEL_OK = re.compile(r"^[A-Za-z_\[\(<>=][\w\s\-\.:<>=()\[\],%/+&'?!]*$")

    def __init__(self, cfg: dict):
        self.cfg = cfg
        self.blocked = [re.compile(p, re.I) for p in cfg["blocked_column_patterns"]]

    def col_name(self, name: Any) -> None:
        for p in self.blocked:
            if p.search(str(name)):
                raise Violation(f"column/key '{name}' looks like an identifier or personal field ('{p.pattern}')")

    @staticmethod
    def id_like(s: str) -> bool:
        t = s.strip()
        if re.fullmatch(r"\d{4}-\d{2}(-\d{2})?([ T]\d{2}:\d{2}(:\d{2})?)?", t):
            return False  # dates and months are fine
        return bool(re.fullmatch(r"[\d\-\s\./]{6,}", t) or re.fullmatch(r"[A-Fa-f0-9\-]{16,}", t))

    def scalar(self, v: Any, where: str) -> Any:
        if v is None or isinstance(v, bool):
            return v
        if isinstance(v, (int, float)):
            return str(v) if isinstance(v, float) and (math.isnan(v) or math.isinf(v)) else v
        if isinstance(v, str):
            if len(v) > self.cfg["max_str_len"]:
                raise Violation(f"{where}: text longer than {self.cfg['max_str_len']} chars")
            return v
        raise Violation(f"{where}: unsupported type {type(v).__name__}")

    def table(self, cols: list, rows: list, where: str) -> dict:
        c = self.cfg
        if len(rows) > c["max_rows"]:
            raise Violation(f"{where}: {len(rows)} rows > {c['max_rows']}; aggregate further or keep top-k groups")
        if len(cols) > c["max_cols"]:
            raise Violation(f"{where}: {len(cols)} columns > {c['max_cols']}")
        for col in cols:
            self.col_name(col)
        rows = [[self.scalar(v, f"{where}.{col}") for col, v in zip(cols, r)] for r in rows]
        text_cols = [j for j in range(len(cols)) if any(isinstance(r[j], str) for r in rows)]
        count_col = next((x for x in c["count_col_names"] if x in cols), None)
        if count_col:
            i = cols.index(count_col)
            small = [r[i] for r in rows if not isinstance(r[i], (int, float)) or r[i] < c["min_group_size"]]
            if small:
                raise Violation(f"{where}: {len(small)} group(s) with {count_col} < {c['min_group_size']}; merge small groups into 'other' or drop them")
            for j in text_cols:
                if any(isinstance(r[j], str) and self.id_like(r[j]) for r in rows):
                    raise Violation(f"{where}: column '{cols[j]}' holds identifier-like values")
            kind = "grouped"
        else:
            if not text_cols:
                raise Violation(f"{where}: table has no count column and no label column; add n=... per group or a label column (feature/bin/segment)")
            for pos, j in enumerate(text_cols):
                vals = {r[j] for r in rows if r[j] is not None}
                if pos > 0 and len(vals) > 10:
                    raise Violation(f"{where}: only one label column allowed; '{cols[j]}' has {len(vals)} distinct values")
                for v in vals:
                    if not isinstance(v, str) or self.id_like(v) or not self.LABEL_OK.match(v):
                        raise Violation(f"{where}: column '{cols[j]}' has values that do not look like feature/bin/segment names")
            kind = "summary"
        return {"__table__": cols, "rows": rows, "kind": kind}

    def value(self, obj: Any, where: str, depth: int = 0) -> Any:
        if depth > 6:
            raise Violation(f"{where}: nested too deep")
        if isinstance(obj, dict) and "__table__" in obj:
            return self.table(obj["__table__"], obj.get("rows", []), where)
        if isinstance(obj, dict):
            if len(obj) > 200:
                raise Violation(f"{where}: dict with more than 200 keys")
            out = {}
            for k, v in obj.items():
                self.col_name(k)
                out[str(k)] = self.value(v, f"{where}.{k}", depth + 1)
            return out
        if isinstance(obj, list):
            if len(obj) > self.cfg["max_list_len"]:
                raise Violation(f"{where}: list longer than {self.cfg['max_list_len']}; use a table with a label or count column")
            vals = [self.value(v, f"{where}[{i}]", depth + 1) for i, v in enumerate(obj)]
            if len(vals) > 3 and all(isinstance(v, (bool, str)) for v in vals):
                raise Violation(f"{where}: list of flags/strings looks like row-level values; aggregate it")
            return vals
        return self.scalar(obj, where)


# --------------------------------------------------------------------------- notebook handling

COLLECT_CELL = r'''
import json as _ds_json
def _ds_conv(o, d=0):
    if d > 8:
        return str(type(o))
    m = type(o).__module__
    if m.startswith("pandas"):
        import pandas as _pd
        if isinstance(o, _pd.Series):
            o = o.to_frame()
        if isinstance(o, _pd.DataFrame):
            df = o.reset_index() if (o.index.name is not None or o.index.nlevels > 1) else o
            df = df.astype(object).where(df.notna(), None)
            return {"__table__": [str(c) for c in df.columns], "rows": [[_ds_conv(v, d + 1) for v in r] for r in df.values.tolist()]}
    if m.startswith("polars") and hasattr(o, "rows") and hasattr(o, "columns"):
        return {"__table__": list(o.columns), "rows": [[_ds_conv(v, d + 1) for v in r] for r in o.rows()]}
    if isinstance(o, dict):
        return {str(k): _ds_conv(v, d + 1) for k, v in o.items()}
    if isinstance(o, (list, tuple, set)):
        return [_ds_conv(v, d + 1) for v in o]
    if hasattr(o, "item") and not isinstance(o, (str, bytes)):
        try:
            return o.item()
        except Exception:
            pass
    if hasattr(o, "isoformat"):
        return o.isoformat()
    if o is None or isinstance(o, (bool, int, float, str)):
        return o
    if hasattr(o, "shape"):
        return {"__unsupported__": type(o).__name__}
    return str(o)
with open(__DS_RESULTS_PATH__, "w") as _f:
    _ds_json.dump(_ds_conv(globals().get("RESULTS", {})), _f, default=str)
'''


def read_notebook(path: Path):
    import nbformat

    if path.suffix == ".py":
        import jupytext

        nb = jupytext.read(path)
    else:
        nb = nbformat.read(path, as_version=4)
    for c in nb.cells:
        if c.cell_type == "code":
            c.outputs, c.execution_count = [], None
    return nb


def section_of(nb, idx: int) -> str:
    for c in reversed(nb.cells[: idx + 1]):
        if c.cell_type == "markdown":
            for line in reversed(c.source.splitlines()):
                if line.startswith("#"):
                    return line.lstrip("# ").strip()[:80]
    return "(top)"


def redact(text: str, source: str) -> str:
    allowed = set(re.findall(r"['\"]([^'\"\n]{1,80})['\"]", source)) | set(re.findall(r"\b[A-Za-z_]\w{0,63}\b", source))
    text = re.sub(r"\x1b\[[0-9;]*m", "", text)
    text = re.sub(r"(['\"])(.*?)\1", lambda m: m.group(0) if m.group(2) in allowed else f"{m.group(1)}<redacted>{m.group(1)}", text)
    return re.sub(r"(?<![\w.])\d{4,}(?![\w])", "<num>", text)[:400]


def fmt(v: Any) -> str:
    if isinstance(v, float):
        return f"{v:.4g}"
    return "" if v is None else str(v)


def render(name: str, v: Any, level: int = 2) -> str:
    if isinstance(v, dict) and "__table__" in v:
        cols = v["__table__"]
        head = "| " + " | ".join(cols) + " |\n|" + "---|" * len(cols)
        body = "\n".join("| " + " | ".join(fmt(x) for x in r) + " |" for r in v["rows"])
        return f"{'#' * level} {name} [{v['kind']}]\n{head}\n{body}"
    if isinstance(v, dict) and any(isinstance(x, dict) and "__table__" in x for x in v.values()):
        return "\n\n".join(render(f"{name}.{k}", x, level) for k, x in v.items())
    return f"{'#' * level} {name}\n{json.dumps(v, default=str)}"


def run(nb_path: Path, tag: str) -> int:
    from nbclient import NotebookClient
    from nbclient.exceptions import CellExecutionError
    import nbformat

    root = repo_root(nb_path.resolve().parent)
    cfg = load_config(root)
    stamp = dt.datetime.now().strftime("%Y%m%d-%H%M%S")
    slug = re.sub(r"[^A-Za-z0-9_\-]", "-", f"{nb_path.stem}{'_' + tag if tag else ''}")[:60]
    run_dir = root / cfg["runs_dir"] / f"{stamp}_{slug}"
    log_dir = root / cfg["private_logs_dir"] / run_dir.name
    run_dir.mkdir(parents=True, exist_ok=True)
    log_dir.mkdir(parents=True, exist_ok=True)

    nb = read_notebook(nb_path)
    source = "\n".join(c.source for c in nb.cells)
    results_path = log_dir / "results.raw.json"
    nb.cells.append(nbformat.v4.new_code_cell(COLLECT_CELL.replace("__DS_RESULTS_PATH__", repr(str(results_path)))))
    n_user_cells = len(nb.cells) - 1

    workdir = root if cfg["working_dir"] == "repo" else nb_path.resolve().parent
    client = NotebookClient(nb, timeout=cfg["cell_timeout_seconds"], kernel_name="python3",
                            resources={"metadata": {"path": str(workdir)}}, allow_errors=False)
    t0 = time.time()
    error = None
    try:
        client.execute()
    except CellExecutionError as e:
        error = e
    except Exception as e:  # kernel died, timeout, missing kernel ...
        error = e
    duration = time.time() - t0
    nbformat.write(nb, log_dir / "executed.ipynb")

    # ---- per-section timing and status (no outputs)
    sections: dict[str, dict] = {}
    failed_idx = None
    for i, c in enumerate(nb.cells[:n_user_cells]):
        if c.cell_type != "code":
            continue
        sec = section_of(nb, i)
        s = sections.setdefault(sec, {"cells": 0, "seconds": 0.0, "status": "not run"})
        ex = c.get("metadata", {}).get("execution", {})
        if ex.get("iopub.execute_input") and ex.get("shell.execute_reply"):
            a = dt.datetime.fromisoformat(ex["iopub.execute_input"].replace("Z", "+00:00"))
            b = dt.datetime.fromisoformat(ex["shell.execute_reply"].replace("Z", "+00:00"))
            s["seconds"] += (b - a).total_seconds()
            s["status"] = "ok" if s["status"] != "error" else "error"
        s["cells"] += 1
        if any(o.get("output_type") == "error" for o in c.get("outputs", [])):
            s["status"], failed_idx = "error", i

    lines = [f"# run_notebook {run_dir.name}",
             f"notebook={nb_path} status={'FAILED' if error else 'ok'} duration={duration:.1f}s",
             f"validated results: {run_dir.relative_to(root)}/results.json (executed notebook kept privately for the user)",
             "", "## sections", "| section | code cells | seconds | status |", "|---|---|---|---|"]
    lines += [f"| {k} | {v['cells']} | {v['seconds']:.1f} | {v['status']} |" for k, v in sections.items()]

    # ---- error report (code + redacted message, never outputs)
    if error is not None:
        lines += ["", "## error"]
        if failed_idx is not None:
            cell = nb.cells[failed_idx]
            err = next(o for o in cell.outputs if o.get("output_type") == "error")
            frames = [re.sub(r"\x1b\[[0-9;]*m", "", ln).strip() for tb in err.get("traceback", []) for ln in tb.splitlines()]
            frames = [f for f in frames if re.match(r"^(File |Cell In\[|.*\.py:\d+)", f)][:12]
            lines += [f"section: {section_of(nb, failed_idx)} (cell {failed_idx})",
                      "```python", cell.source[:3000], "```",
                      f"{err.get('ename')}: {redact(str(err.get('evalue', '')), source)}"]
            if frames:
                lines += ["frames:"] + [f"  {redact(f, source)}" for f in frames]
        else:
            lines.append(f"{type(error).__name__}: {redact(str(error).splitlines()[-1] if str(error) else '', source)}")

    # ---- validated RESULTS
    validated, blocked = {}, []
    if results_path.exists():
        raw = json.loads(results_path.read_text())
        v = Validator(cfg)
        if not isinstance(raw, dict):
            blocked.append(("RESULTS", "RESULTS must be a dict"))
        else:
            for k, val in raw.items():
                try:
                    v.col_name(k)
                    validated[k] = v.value(val, k)
                except Violation as e:
                    blocked.append((k, str(e)))
    elif error is None:
        lines += ["", "(no RESULTS dict found)"]
    if validated or blocked:
        lines += ["", "## RESULTS"]
        lines += [render(k, x, 3) for k, x in validated.items()]
        lines += [f"### {k} [BLOCKED]\n{why}" for k, why in blocked]

    (run_dir / "results.json").write_text(json.dumps(validated, indent=1, default=str))
    meta = {"notebook": str(nb_path), "tag": tag, "started": stamp, "duration_s": round(duration, 1),
            "status": "failed" if error else "ok", "blocked_results": [k for k, _ in blocked]}
    try:
        meta["git_commit"] = subprocess.run(["git", "rev-parse", "--short", "HEAD"], cwd=root,
                                            capture_output=True, text=True).stdout.strip()
    except OSError:
        pass
    (run_dir / "meta.json").write_text(json.dumps(meta, indent=2))
    text = "\n".join(lines)
    if len(text) > cfg["max_output_chars"]:
        text = text[: cfg["max_output_chars"]] + "\n... [truncated]"
    (run_dir / "results.md").write_text(text)
    print(text)
    return 1 if error else 0


def main() -> int:
    ap = argparse.ArgumentParser(description=__doc__.split("\n\n")[0])
    ap.add_argument("notebook", type=Path)
    ap.add_argument("--tag", default="")
    a = ap.parse_args()
    if not a.notebook.exists() or a.notebook.suffix not in (".py", ".ipynb"):
        print(f"not found or not a .py/.ipynb notebook: {a.notebook}")
        return 2
    return run(a.notebook, a.tag)


if __name__ == "__main__":
    sys.exit(main())
