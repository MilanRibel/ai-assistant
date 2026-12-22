# ds-figures: neutral style, save function and an example

For notebooks without a house style. With a house style, its skill replaces the colours, fonts
and number format; the save function and the example still apply.

## Style block (paste in section 1. Imports & Config)

```python
import matplotlib.pyplot as plt

# One consistent, presentation-ready look for every figure in this notebook
HIGHLIGHT = "#1F5AA6"   # the colour that carries the message
MUTED = "#B8B8B8"       # everything that is context
SERIES_COLOURS = ["#1F5AA6", "#E07B39", "#4D9A6A", "#8E6BB0", "#7A7A7A"]   # when series need own colours; max 5
SEQUENTIAL_CMAP = "Blues"               # heatmaps: light = low, dark = high
POSITIVE, NEGATIVE = "#1F5AA6", "#C8553D"   # above / below a reference
FOOTNOTE_COLOUR = "#666666"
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
    fig.text(0.01, -0.03, footnote, ha="left", va="top", fontsize=10, color=FOOTNOTE_COLOUR)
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
