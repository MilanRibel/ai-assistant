---
name: ds-notebook-to-pptx
description: "Turn an analysis or training notebook into a PowerPoint deck on the team's .pptx template - asks for the template first, writes a story outline with message titles, and places the notebook's own figures on the slides. Use when the user wants slides or a presentation from a notebook."
---

# Notebook → PowerPoint

The deck tells the same story as the notebook, shorter. Its visuals are the notebook's own
figures from `figures/<nb>/` in the ticket's worktree (`wt/<KEY>-<slug>/figures/<nb>/`): they're already presentation-ready (**ds-figures**) and reviewed.
Don't redraw charts. If a slide needs a figure that doesn't exist, add it to the notebook
first, then run the notebook again (**ds-data-rules**; on SageMaker the user runs it and pushes the figures).

## House style

If the project's `project.md` names a house style (e.g. `cm-huisstijl`), load that skill and follow its
slide rules (logo, images, shapes, titles, number format) on top of the steps below.

## 0. Template first, always

Ask: *"Which PowerPoint template should I use? Give me the path to the .pptx."* (or take it from
the project's `project.md`). Don't continue without one and don't fall back to a blank deck.

## 1. Brief

Start from the use-case brief (**ds-use-case-brief**): business context, decision and questions
are already there. Ask only what it doesn't cover, in one or two rounds (**ds-interview**, options
with one recommended answer), and add the answers to the brief:

Audience · the one key message · length (slides or minutes) · language · level of technical
detail · what must or must not appear.

## 2. Outline: `tickets/<KEY>/deck/<slug>.outline.md`

1. Title slide.
2. The answer up front: the key message and 2–4 key findings with numbers.
3. One slide per story step: **the title is the message as a sentence**, one figure, at most
   3 short bullets, and speaker notes with the context from the notebook's markdown.
4. Caveats: what this does not show.
5. Recommendations or the decision asked.
6. Appendix if needed: method, definitions, data window.

For each slide: layout name, title, figure file, bullets, notes. Numbers only from the notebook's
text, after the user has filled in its placeholders. Let the user review the outline (**ds-plannotator**) before building.

## 3. Build with python-pptx

Write a short, commented build file `tickets/<KEY>/deck/build_deck.py` that:
- opens the template and lists its layouts the first time (print `layout.name` and placeholder names)
- removes the template's example slides
- adds each slide from the outline with the template's own layouts: title in the title
  placeholder, figure as a picture scaled to fit the content area keeping its aspect ratio,
  bullets in the body placeholder, speaker notes in the notes
- removes empty placeholders
- saves `tickets/<KEY>/deck/<slug>.pptx`

Run it from the project root with: `uv run --no-project --with python-pptx python tickets/<KEY>/deck/build_deck.py`

## 4. Check

- Every slide: message title (≤ ~10 words), one figure, numbers match the notebook's text.
- No overflowing text: shorten titles and bullets instead of shrinking fonts.
- Ask the user to open the .pptx and flip through it. Apply feedback and rebuild.

Set the plan's `status: presented` and tell the user where the deck is. The deck stays in
`tickets/<KEY>/deck/` in the workspace, not in the project repository. The user decides where to share it.
