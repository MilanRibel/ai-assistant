---
name: ds-figures
description: "Choosing the right chart for each message, and making it presentation-ready - chart chooser, tested examples for 16 chart types, message titles, labels, one highlight colour, source and n footnotes, saved as PNG for slides. Use whenever a notebook makes a chart, or when planning, reviewing or presenting figures."
---

# Presentation-ready figures

Every figure must work **on its own**: someone who only sees the slide understands what it
shows and what the point is, without the notebook. Figures are built **from aggregates**
(group first, then plot). Never plot individual members or records (no scatter of people).

## Choose the chart from the message

Write the figure's message first (it becomes the title). Then find what kind of message it is
and use that chart. **A bar chart is only right for comparing a few categories.** If a notebook ends up with mostly
bar charts, go through this table again.

| The message is about... | Use | Guide | Avoid |
|---|---|---|---|
| a trend over time (≥ 6 periods) | line chart, highlighted series, labels at line ends | 1 | bars per month |
| a change between two moments | slope chart | 2 | grouped bars |
| a ranking, or many categories | sorted horizontal bars, top N + "Other" | 3 | unsorted vertical bars |
| a few categories compared | bar chart (vertical if short labels or a natural order) | rules below | pie charts |
| above or below an average, target or last year | diverging bars around the reference | 4 | plain bars without the reference |
| how a whole is split, compared across groups | 100% stacked bars (2–5 parts) | 5 | several pie charts |
| how a total builds up, or what explains a change | waterfall | 6 | stacked bars |
| the distribution of one measure | histogram from binned counts | 7 | raw values |
| distributions compared across groups | box plots from quantiles | 8 | violin plots, raw points |
| a typical value and its spread over time | median line with interquartile band | 9 | only the mean |
| a rate across two categorical dimensions | heatmap, small cells left empty | 10 | grouped bars with many groups |
| the relationship between two numeric measures | binned scatter (mean y per decile of x) | 11 | scatter of individual members |
| how long members stay / time until an event | retention or survival curves | 15 | bars per year |
| many series over time (> 5) | small multiples | 16 | one chart with many lines |
| a model: list size vs positives caught | cumulative gains curve | 12 | ROC curve for a business audience |
| a model: performance per period vs baselines | lift per period with baseline lines | 13 | one pooled number |
| a model: are the probabilities right? | calibration plot | 14 | — |
| a model: what drives predictions | sorted horizontal bars of mean \|SHAP\| (top 10–15) | 3 | SHAP beeswarm (shows individuals) |
| one or two key numbers | no chart: say it in the text or as a big number on a slide | — | a chart with one bar |

## House style

If the project's `project.md` names a house style (e.g. `House style: cm-huisstijl`), load that skill. It
replaces the colours, fonts and number format below with the organisation's own; the 10 rules
still apply. Without a house style, use the neutral style (`references/style-code.md`).

Numbers follow the notebook's language: in Dutch a decimal comma and thousands dot (`7,8%`, `30.000`).

## The rules

1. **Title = the message**, as a short sentence: "Members under 30 leave three times as often",
   not "Churn by age". Max ~10 words. Written in the notebook's language.
2. **Subtitle or axis labels say what is measured**, with units: "Churn rate (%) per age band,
   Jan–Jun 2025".
3. **One message per figure.** Two messages, two figures.
4. **One highlight colour** for what the message is about; everything else muted grey.
   The same entity keeps the same colour in every figure of the notebook.
5. **Label values directly** on bars or line ends; avoid legends where possible.
6. **Sort** categories by value unless they have a natural order (age bands, months).
   Long category names → horizontal bars. More than ~7 categories → show the top ones plus "Other".
7. **Honest axes**: bars start at zero; no dual y-axes; no 3D; pie charts only for 2–3 parts.
8. **Footnote with source, period and n**: "Source: member snapshots, Jan–Jun 2025. n = 48,210 members."
9. **Readable at slide size**: 16:9 shape, large fonts (the style below does this).
10. **File name in story order**: `figures/<notebook>/01_<short-name>.png`, `02_...`.

## Writing the figure code

When you write a notebook's figures, read `references/style-code.md` in this skill's folder: the
neutral style block (section 1), the `save_figure` helper (section 2) and a worked example. Tested
code per chart type: `chart-guide.md` next to this file. Read only the section of the chart you're
making (its numbered heading, e.g. `## 3.`), never the whole guide.

## Checking a figure

Before calling a figure done, walk through the 10 rules. If you can view images, open the PNG
and check it at slide size. If you can't, check the code line by line against the rules.
The reviewer and the deck builder use the same list.
