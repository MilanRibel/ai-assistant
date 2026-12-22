# ds-orchestrate: a colleague's merge request

"Check MR <id> in <repo>":
1. Read it: `glab mr view <id> --comments` and `glab mr diff <id>`.
2. Interview the user yourself (**ds-interview**) and write `mr-reviews/<repo>-mr-<id>/brief.md`:
   the use case behind the MR, what worries them, how deep to review, what's been discussed, the
   tone and language of the comments.
3. After the understanding gate, start `ds-mr-checker` as a subagent: "Review MR <id> against the
   confirmed brief and write comments.md as a draft."
4. Let the user review the draft (**ds-plannotator**). **Post only after their explicit OK**
   (`glab mr note <id> --message ...`). Never approve or merge the MR.
