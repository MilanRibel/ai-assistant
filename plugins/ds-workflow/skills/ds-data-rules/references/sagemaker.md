# ds-data-rules: notebooks that run on SageMaker (`runs_on: sagemaker`)

The data is only reachable on AWS. The code is written here, in the worktree; the user runs it in
SageMaker's Code Editor, in their own clone of the same repository. The code travels through
GitLab on the ticket's branch. Use the draft and update commands in `notebooks.md`, not the run
or readout commands.

- **Never run the notebook** or read a checkpoint readout here. Check what you can without data
  (syntax, imports, asserts and checkpoint cells in place) and convert the draft as usual.
- **Hand over the run:** commit the notebook (and `figures/` changes) on the ticket's branch,
  never the default branch, and push, both only with the user's OK. From the project folder:
  ```
  git -C wt/<KEY>-<slug> add notebooks/<nb>.ipynb figures/<nb>
  git -C wt/<KEY>-<slug> commit -m "<KEY>: <what changed>"
  git -C wt/<KEY>-<slug> push -u origin <branch>
  ``` Ask the user to `git pull` in their SageMaker clone, run the
  whole notebook there, and report per checkpoint **only the outcome label** (`D1: A`, or
  *inconclusive*) and whether every assert passed. On an error: only the error type and the
  failing line of code, after they've checked it holds no data values. Never ask for numbers,
  tables, outputs or screenshots of results.
- **Record** the outcome in the plan's *Progress* table and the log as the label only.
- **Before you change anything** (every new chat, after the user worked in SageMaker):
  `git -C wt/<KEY>-<slug> pull --ff-only`. If it can't fast-forward, stop and ask the user to
  sort it out; never merge, rebase or force. One place at a time: the user pushes before you
  continue, you push before they run.
- In SageMaker the user commits without outputs (nbstripout as a git filter in that clone), fills
  in the placeholders there, and pushes.
