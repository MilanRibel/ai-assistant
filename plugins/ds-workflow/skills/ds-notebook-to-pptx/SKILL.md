---
name: ds-notebook-to-pptx
description: Turn an analysis or training notebook into a PowerPoint deck on the team's .pptx template - asks for the template first, writes an answer-first outline per business question, builds native editable charts and tables from validated results. Use when the user wants slides or a presentation from a notebook.
---

# Notebook → PowerPoint

Scripts next to this file (use absolute paths): `scripts/inspect_template.py`,
`scripts/build_deck.py`. Needs `uv add --dev python-pptx`.

## 0. Ask for the template — always first

Ask: *"Which PowerPoint template should I use? Give me the path to the .pptx (or .potx saved as
.pptx) in this repo."* Do not continue without one, and do not fall back to a blank deck.
If it's outside the repo, ask the user to copy it to `templates/`.

Then run `inspect_template.py <template>` and note the layout names (title slide, title +
content, title only, section header, two content …) and any example slides.

## 1. Brief (short interview, ds-interview rules)

Audience · the one key message · length (number of slides or minutes) · language ·
level of technical detail · anything that must or must not appear (e.g. no model internals,
no feature names that reveal sensitive data).

## 2. Source material — results only

- The plan (business case, Q list), the notebook's `**Answer Qk:**` lines and section 4 headings.
- The latest validated results: `runs/<latest run of this notebook>/results.json`.
- Never cell outputs or the private executed notebook. If a number you need isn't in RESULTS,
  add it to the notebook and re-run it via **ds-safe-execution**.

## 3. Outline (`decks/<slug>.outline.md`), then user review

Story = the business questions:
1. Title slide
2. The answer up front: one slide with the key message and the 2–4 answers
3. One slide per Q (two if really needed): **title = the answer as a sentence**
   ("Members under 30 churn three times more often"), one chart or table, ≤ 3 short bullets
4. Caveats / what this does not show
5. Recommended next steps / decision asked
6. Appendix (method, definitions, data window) if the audience needs it

For each slide: layout, title, visual (chart type + RESULTS key + columns), bullets, speaker
notes. Get it approved with **ds-plannotator** before building.

## 4. Deck spec and build

Write `decks/<slug>.deck.json` and run `build_deck.py decks/<slug>.deck.json`.

```json
{
  "template": "templates/<team>.pptx",
  "results": "runs/<run>/results.json",
  "output": "decks/<slug>.pptx",
  "slides": [
    {"layout": "Title Slide", "title": "...", "subtitle": "...", "notes": "..."},
    {"layout": "Title and Content", "title": "...", "bullets": ["...", ["sub-point"]]},
    {"layout": "Title Only", "title": "<answer as sentence>",
     "chart": {"type": "column|bar|line|pie|stacked_column", "data": "<RESULTS key>",
               "x": "<category column>", "y": ["<value column>"], "number_format": "0.0%"},
     "notes": "..."},
    {"layout": "Title Only", "title": "...",
     "table": {"data": "<RESULTS key>", "columns": ["..."], "headers": {"col": "Label"},
               "formats": {"col": "{:.1%}"}, "max_rows": 12}}
  ]
}
```

- `data` is a RESULTS key (dots for nested keys) or inline `{"categories": [...], "series": {"name": [...]}}`.
- Charts are native PowerPoint charts: they take the template's theme colors and stay editable.
- Template example slides are removed unless `"keep_template_slides": true`.

## 5. Check

- Fix every `WARNING` the build prints (overflowing titles, missing placeholders).
- If LibreOffice is available: `soffice --headless --convert-to pdf decks/<slug>.pptx --outdir decks`
  and ask the user to flip through the PDF; otherwise ask them to open the .pptx.
- Titles ≤ ~10 words, one message per slide, every number matches results.json, no identifiers,
  no row-level data, sensitive features only if the brief allows them.

Finally set the plan's `status: presented` and tell the user where the deck is.
