"""End-to-end smoke test on synthetic data: notebook runner + deck builder.

    uv run --with nbclient --with nbformat --with ipykernel --with jupytext --with pandas \
        --with pyarrow --with python-pptx python dev/tests/smoke_test.py
"""
import json, subprocess, sys, tempfile
from pathlib import Path

import numpy as np
import pandas as pd

SKILLS = Path(__file__).resolve().parents[2] / "plugins" / "ds-workflow" / "skills"
RUNNER = SKILLS / "ds-safe-execution" / "scripts" / "run_notebook.py"
BUILD = SKILLS / "ds-notebook-to-pptx" / "scripts" / "build_deck.py"

repo = Path(tempfile.mkdtemp())
(repo / "ds-workflow.toml").write_text("[results]\nmin_group_size = 10\n")
for d in ("data", "notebooks", "templates", "decks"):
    (repo / d).mkdir()
rng = np.random.default_rng(0)
n = 5000
df = pd.DataFrame({"entity_id": np.arange(n), "age": rng.integers(18, 90, n), "segment": rng.choice(list("ABC"), n)})
df["label"] = (rng.random(n) < 0.03 + 0.05 * (df.age < 30)).astype(int)
df.to_parquet(repo / "data" / "sample.parquet")

(repo / "notebooks" / "demo.py").write_text('''# %% [markdown]
# # Demo
# - Q1: Does the label rate differ by segment?

# %% [markdown]
# ## 1. Imports & Config

# %%
import pandas as pd
RESULTS = {}

# %% [markdown]
# ## 2. Helper functions

# %%
def rate_by(df, col):
    return df.groupby(col).agg(n=("label", "size"), rate=("label", "mean")).reset_index()

# %% [markdown]
# ## 3. Data loading and Preprocessing

# %%
df = pd.read_parquet("../data/sample.parquet")
assert not df["entity_id"].duplicated().any(), "grain"

# %% [markdown]
# ## 4. Analysis
# ### 4.1 Q1: Does the label rate differ by segment?

# %%
RESULTS["q1_rate_by_segment"] = rate_by(df, "segment")
RESULTS["leak"] = df[["entity_id", "age"]].head(3)
''')
r = subprocess.run([sys.executable, str(RUNNER), "notebooks/demo.py", "--tag", "smoke"], cwd=repo, capture_output=True, text=True)
print(r.stdout)
assert r.returncode == 0, r.stdout + r.stderr
assert "q1_rate_by_segment [grouped]" in r.stdout and "leak [BLOCKED]" in r.stdout
run = next((repo / "runs").iterdir())

from pptx import Presentation
Presentation().save(repo / "templates" / "t.pptx")
(repo / "decks" / "demo.deck.json").write_text(json.dumps({
    "template": "templates/t.pptx", "results": str(run.relative_to(repo) / "results.json"), "output": "decks/demo.pptx",
    "slides": [{"layout": "Title Slide", "title": "Demo"},
               {"layout": "Title Only", "title": "Segment rates", "chart": {"type": "column", "data": "q1_rate_by_segment", "x": "segment", "y": ["rate"], "number_format": "0.0%"}},
               {"layout": "Title Only", "title": "Table", "table": {"data": "q1_rate_by_segment", "formats": {"rate": "{:.1%}"}}}]}))
r = subprocess.run([sys.executable, str(BUILD), "decks/demo.deck.json"], cwd=repo, capture_output=True, text=True)
print(r.stdout, r.stderr)
assert r.returncode == 0 and (repo / "decks" / "demo.pptx").exists()
print("smoke test passed")
