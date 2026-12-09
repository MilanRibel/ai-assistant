---
name: cm-huisstijl
description: "CM house style (Grafische richtlijnen 2026) for charts and PowerPoint decks: CM colours, accessible colour pairs, CM Sans with fallback, Dutch number format, title rules and slide rules. Use when .ai/config.md names cm-huisstijl as house style, or when making figures or slides for CM."
---

# CM house style for figures and slides

Based on CM's *Grafische richtlijnen 2026*. This skill sits on top of **ds-figures** and
**ds-notebook-to-pptx**: their rules still apply, and this skill decides colours, fonts,
number format and slide details.

## Colours

| Role | Name | Hex |
|---|---|---|
| Highlight (the message) | CM-logo groen | `#4EA553` |
| Highlight with white text on it, titles | Donkergroen | `#006633` |
| Darkest step of a scale | Extra donkergroen | `#1D4A2C` |
| Lightest step of a scale, background fills | Lichtgroen | `#CFE8CC` |
| Accent: one key number, sparingly | Lichtoranje | `#F89E7A` |
| Context bars and lines | Donker warmgrijs | `#A3A49B` |
| Secondary context | Midden warmgrijs | `#D7D6D0` |
| Gridlines, light fills | Licht warmgrijs | `#F0EFED` |
| Footnotes | Extra donker warmgrijs | `#69695E` |
| Text | Zwart (online) | `#191414` |

How to use them:
- **Greens dominate.** The message is in CM green; everything else is warm grey. Use several green
  shades for order or hierarchy (dark = more, light = less).
- **The accent orange is rare:** at most one element per figure (e.g. one key number), never a
  large area, never a whole series.
- **Green and orange never carry the only difference** between two series: people with colour
  blindness can't tell them apart. Use green vs. grey, or a darker vs. lighter green.
- **Separate categories that need their own colour** (rare; prefer highlight + grey): donkergroen
  `#006633`, blauw `#01828A`, paars `#835893`, donkergeel `#C88F2C`, then grey. Use them sparingly.
- **White background.**

Readable text-on-colour pairs (from the accessibility page):
- **OK:** white on extra donkergroen, donkergroen or CM green; black on CM green; donkergroen on
  lichtgroen or white; black on lichtoranje.
- **Not OK:** orange text on any green, green text on orange, light green or grey text on a light
  background, any two colours of similar brightness.

## Typography

- **CM Sans** if installed: *Display* for big titles, *Headline* for subtitles, *Text* for labels
  and body. Fallback when it isn't installed: Arial, then the default sans font.
- **Titles:** sentence case, never in capitals, no full stop at the end (a question mark or
  exclamation mark is fine), always left-aligned, never right-aligned.
- Titles may be donkergroen; body text and labels are black `#191414`.

## Number format (Dutch)

Decimal comma and thousands dot: `7,8%`, `30.000 leden`, `€ 1.250`. Apply this to bar labels,
axis ticks, footnotes and slide text.

## Style block for notebooks (replaces the generic one in ds-figures)

```python
import matplotlib.pyplot as plt
from matplotlib import font_manager
from matplotlib.colors import LinearSegmentedColormap
from matplotlib.ticker import FuncFormatter

# CM house style (Grafische richtlijnen 2026)
CM_GREEN, DARK_GREEN, EXTRA_DARK_GREEN, LIGHT_GREEN = "#4EA553", "#006633", "#1D4A2C", "#CFE8CC"
ACCENT_ORANGE = "#F89E7A"                     # only for one key number, never a whole series
WARM_GREY_DARK, WARM_GREY_MID, WARM_GREY_LIGHT = "#A3A49B", "#D7D6D0", "#F0EFED"
FOOTNOTE_GREY, TEXT_BLACK = "#69695E", "#191414"
HIGHLIGHT, MUTED = CM_GREEN, WARM_GREY_DARK   # the message vs. context
GREEN_SCALE = [EXTRA_DARK_GREEN, DARK_GREEN, CM_GREEN, LIGHT_GREEN]   # ordered: most → least

# Names used by the chart guide in ds-figures, in CM colours
SERIES_COLOURS = [DARK_GREEN, "#01828A", "#835893", "#C88F2C", WARM_GREY_DARK]   # blauw, paars, donkergeel
SEQUENTIAL_CMAP = LinearSegmentedColormap.from_list("cm_greens", ["#FFFFFF", LIGHT_GREEN, CM_GREEN, EXTRA_DARK_GREEN])
POSITIVE, NEGATIVE = DARK_GREEN, WARM_GREY_DARK   # above / below a reference: green vs grey, not green vs orange
FOOTNOTE_COLOUR = FOOTNOTE_GREY

# CM Sans when installed on this computer, otherwise a plain fallback
installed_fonts = {font.name for font in font_manager.fontManager.ttflist}
FONT = next((name for name in ["CM Sans Text", "CM Sans", "Arial"] if name in installed_fonts), "DejaVu Sans")

plt.rcParams.update({
    "figure.figsize": (10, 5.6), "savefig.dpi": 200, "savefig.bbox": "tight",
    "font.family": FONT, "font.size": 13, "text.color": TEXT_BLACK,
    "axes.titlesize": 17, "axes.titleweight": "bold", "axes.titlelocation": "left", "axes.titlecolor": DARK_GREEN,
    "axes.labelcolor": TEXT_BLACK, "xtick.color": TEXT_BLACK, "ytick.color": TEXT_BLACK, "axes.edgecolor": WARM_GREY_DARK,
    "axes.spines.top": False, "axes.spines.right": False,
    "axes.grid": True, "axes.grid.axis": "y", "grid.color": WARM_GREY_LIGHT, "axes.axisbelow": True,
    "legend.frameon": False,
})
FIGURES_DIR = PROJECT_ROOT / "figures" / "<notebook name>"
```

Number-format helpers (put them in section 2. Helper functions):

```python
def format_nl(value, decimals=1, suffix=""):
    """Format a number the Dutch way: 30.000 and 7,8 (decimal comma, thousands dot)."""
    text = f"{value:,.{decimals}f}"
    return text.replace(",", "_").replace(".", ",").replace("_", ".") + suffix


# Axis ticks in Dutch format, e.g. ax.yaxis.set_major_formatter(PERCENT_NL)
PERCENT_NL = FuncFormatter(lambda value, _: format_nl(value, 0, "%"))
THOUSANDS_NL = FuncFormatter(lambda value, _: format_nl(value, 0))
```

Bar labels in Dutch format: `ax.bar_label(bars, labels=[format_nl(v, 1, "%") for v in values], padding=3)`.
The names `SERIES_COLOURS`, `SEQUENTIAL_CMAP`, `POSITIVE`, `NEGATIVE` and `FOOTNOTE_COLOUR` make
every example in the ds-figures chart guide work in CM colours. For parts with a natural order
(e.g. 100% stacked bars of low / medium / high), use `GREEN_SCALE` instead of `SERIES_COLOURS`.

## Slides

- **Always the CM PowerPoint template.** Its layouts, logo, colours and fonts are the house style.
- **Never move, resize, recolour, redraw or remove the logo.** The template places it (bottom right
  for presentations).
- **No AI-generated images and no stock photos.** CM doesn't use fully AI-generated images. Images
  on slides are the notebook's figures, plus photos only if the user supplies them.
- Slide titles follow the title rules above. Text in Dutch number format.
- Web addresses always with `www.` (e.g. `www.cm.be`).

## Own shapes: KPI cards, text boxes, callouts

Drawing your own elements is fine, e.g. KPI cards for the key numbers, a highlighted text box,
or a callout next to a figure. Keep them in CM style:

- **Shape:** rounded rectangles, a nod to CM's rounded containers. Subtle rounding, no outline,
  no shadow, no gradient, no 3D.
- **Colours:** fill and text from the readable pairs above, e.g. lichtgroen card with donkergroen
  text, or donkergroen card with white text. Lichtoranje with black text at most once per slide,
  for the one number that matters most.
- **Text:** a big number (bold) plus a short label of a few words, in CM Sans with Dutch number
  format. Numbers come from the notebook's key numbers.
- **Layout:** align cards to the template's margins and grid, same size and spacing, at most
  about four per slide. Leave room around them.
- The official CM container shape (with its rounded ink traps) is a design asset: use it only if
  the template or a brand library provides it; don't try to redraw it.

Example with python-pptx (in the deck build file):

```python
from pptx.dml.color import RGBColor
from pptx.enum.shapes import MSO_SHAPE
from pptx.enum.text import PP_ALIGN, MSO_ANCHOR
from pptx.util import Cm, Pt

DARK_GREEN, LIGHT_GREEN, WHITE = RGBColor(0x00, 0x66, 0x33), RGBColor(0xCF, 0xE8, 0xCC), RGBColor(0xFF, 0xFF, 0xFF)


def add_kpi_card(slide, left, top, number, label, fill=LIGHT_GREEN, text_colour=DARK_GREEN, font="CM Sans"):
    """A KPI card in CM style: rounded rectangle, big number, short label, no outline or shadow."""
    card = slide.shapes.add_shape(MSO_SHAPE.ROUNDED_RECTANGLE, left, top, Cm(7), Cm(4))
    card.adjustments[0] = 0.12                 # subtle rounding, in the spirit of CM's containers
    card.fill.solid(); card.fill.fore_color.rgb = fill
    card.line.fill.background()                # no outline
    card.shadow.inherit = False                # no shadow
    text = card.text_frame
    text.clear(); text.word_wrap = True
    text.vertical_anchor = MSO_ANCHOR.MIDDLE
    for content, size, bold in [(number, 40, True), (label, 14, False)]:
        paragraph = text.paragraphs[0] if content == number else text.add_paragraph()
        paragraph.alignment = PP_ALIGN.LEFT
        run = paragraph.add_run(); run.text = content
        run.font.size, run.font.bold, run.font.name = Pt(size), bold, font
        run.font.color.rgb = text_colour
    return card


# Three cards in a row, e.g. on the "answer up front" slide
add_kpi_card(slide, Cm(1.5), Cm(5), "7,8%", "uitstroom bij leden onder 30")
add_kpi_card(slide, Cm(9.2), Cm(5), "3×", "hoger dan bij andere leeftijden")
add_kpi_card(slide, Cm(16.9), Cm(5), "30.000", "leden in de analyse", fill=DARK_GREEN, text_colour=WHITE)
```
