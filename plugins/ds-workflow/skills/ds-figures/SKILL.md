---
name: ds-figures
description: "Rules and a ready-to-paste style for presentation-ready figures in notebooks - message titles, clear labels, one highlight colour, source and n footnotes, saved as PNG for slides. Use whenever a notebook makes a chart, or when reviewing or presenting figures."
---

# Presentation-ready figures

Every figure must work **on its own**: someone who only sees the slide understands what it
shows and what the point is, without the notebook. Figures are built **from aggregates**
(group first, then plot). Never plot individual members or records (no scatter of people).

## House style

If `.ai/config.md` names a house style (e.g. `House style: cm-huisstijl`), load that skill. It
replaces the colours, fonts and number format below with the organisation's own; the 10 rules
still apply. Without a house style, use the neutral style block below.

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

## Style block (paste in section 1. Imports & Config)

```python
import matplotlib.pyplot as plt

# One consistent, presentation-ready look for every figure in this notebook
HIGHLIGHT = "#1F5AA6"   # the colour that carries the message
MUTED = "#B8B8B8"       # everything that is context
plt.rcParams.update({
    "figure.figsize": (10, 5.6),        # 16:9, fits a slide
    "savefig.dpi": 200, "savefig.bbox": "tight",
    "font.size": 13, "axes.titlesize": 16, "axes.titleweight": "bold", "axes.titlelocation": "left",
    "axes.spines.top": False, "axes.spines.right": False,
    "axes.grid": True, "axes.grid.axis": "y", "grid.color": "#E6E6E6", "axes.axisbelow": True,
    "legend.frameon": False,
})
FIGURES_DIR = PROJECT_ROOT / "figures" / "<notebook name>"
```

## Save function (paste in section 2. Helper functions)

```python
def save_figure(fig, file_name, footnote):
    """Add the source/n footnote and save the figure as a PNG for slides."""
    fig.text(0.01, -0.03, footnote, ha="left", va="top", fontsize=10, color="#666666")
    FIGURES_DIR.mkdir(parents=True, exist_ok=True)
    fig.savefig(FIGURES_DIR / f"{file_name}.png")
```

## Example

```python
# Churn rate per age band (aggregated first; every band has well over 10 members)
fig, ax = plt.subplots()
colours = [HIGHLIGHT if band == "18-29" else MUTED for band in churn_by_age["age_band"]]
bars = ax.bar(churn_by_age["age_band"], churn_by_age["churn_rate"] * 100, color=colours)
ax.bar_label(bars, fmt="%.1f%%", padding=3)            # values on the bars, no legend needed
ax.set_title("Members under 30 leave three times as often")
ax.set_ylabel("Churn rate within 3 months (%)")
ax.set_xlabel("Age band")
save_figure(fig, "01_churn_by_age",
            f"Source: member snapshots, Jan–Jun 2025. n = {churn_by_age['n'].sum():,} members.")
plt.show()
```

## Checking a figure

Before calling a figure done, walk through the 10 rules. If you can view images, open the PNG
and check it at slide size. If you can't, check the code line by line against the rules.
The reviewer and the deck builder use the same list.
