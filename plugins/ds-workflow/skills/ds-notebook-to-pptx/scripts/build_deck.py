#!/usr/bin/env python3
"""Build a PowerPoint deck from a JSON deck spec, using the team's template.

    uv run python build_deck.py decks/churn-drivers.deck.json

Spec (see the skill's SKILL.md for the full description):
{
  "template": "templates/corporate.pptx",
  "results": "runs/20261204-101500_churn_drivers/results.json",   # validated notebook results
  "output": "decks/churn-drivers.pptx",
  "keep_template_slides": false,
  "slides": [
    {"layout": "Title Slide", "title": "...", "subtitle": "...", "notes": "..."},
    {"layout": "Title and Content", "title": "...", "bullets": ["point", ["sub-point"], "point"]},
    {"layout": "Title Only", "title": "...", "chart": {"type": "column", "data": "q1_churn_by_age_band",
        "x": "age_band", "y": ["churn_rate"], "number_format": "0.0%"}},
    {"layout": "Title Only", "title": "...", "table": {"data": "q2_churn_by_region",
        "columns": ["region", "churn_rate"], "formats": {"churn_rate": "{:.1%}"}}}
  ]
}
Chart/table "data" is a key in results.json (dots for nested keys), or inline:
{"categories": [...], "series": {"name": [values]}} for charts, {"columns": [...], "rows": [[...]]} for tables.

Charts are native PowerPoint charts, so they pick up the template's theme colors and stay editable.
Prints warnings for empty placeholders and text that probably overflows.
"""

from __future__ import annotations

import json
import sys
from pathlib import Path

from pptx import Presentation
from pptx.chart.data import CategoryChartData
from pptx.enum.chart import XL_CHART_TYPE, XL_LEGEND_POSITION
from pptx.enum.shapes import PP_PLACEHOLDER
from pptx.util import Emu, Pt

CHART_TYPES = {
    "column": XL_CHART_TYPE.COLUMN_CLUSTERED,
    "bar": XL_CHART_TYPE.BAR_CLUSTERED,
    "line": XL_CHART_TYPE.LINE_MARKERS,
    "pie": XL_CHART_TYPE.PIE,
    "stacked_column": XL_CHART_TYPE.COLUMN_STACKED,
}
TITLE_TYPES = {PP_PLACEHOLDER.TITLE, PP_PLACEHOLDER.CENTER_TITLE}
warnings: list[str] = []


# --------------------------------------------------------------------------- data


def resolve(ref, results: dict):
    if isinstance(ref, dict):
        return ref
    node = results
    for part in str(ref).split("."):
        if not isinstance(node, dict) or part not in node:
            sys.exit(f"data reference '{ref}' not found in results.json")
        node = node[part]
    return node


def as_table(obj) -> tuple[list[str], list[list]]:
    if isinstance(obj, dict) and "__table__" in obj:
        return obj["__table__"], obj["rows"]
    if isinstance(obj, dict) and "columns" in obj:
        return obj["columns"], obj["rows"]
    sys.exit("table data must be a results table or {'columns': [...], 'rows': [...]}")


# --------------------------------------------------------------------------- slide helpers


def find_layout(prs, name):
    layouts = [l for m in prs.slide_masters for l in m.slide_layouts]
    if isinstance(name, int):
        return layouts[name]
    for l in layouts:
        if l.name.lower() == str(name).lower():
            return l
    sys.exit(f"layout '{name}' not in template; run inspect_template.py. Available: {[l.name for l in layouts]}")


def remove_all_slides(prs) -> None:
    ids = prs.slides._sldIdLst
    for sld in list(ids):
        prs.part.drop_rel(sld.rId)
        ids.remove(sld)


def content_placeholders(slide):
    return [ph for ph in slide.placeholders if ph.placeholder_format.type not in TITLE_TYPES
            and ph.placeholder_format.type not in (PP_PLACEHOLDER.DATE, PP_PLACEHOLDER.FOOTER, PP_PLACEHOLDER.SLIDE_NUMBER)]


def free_area(prs, slide):
    """Area for a chart/table: the first content placeholder, else below the title."""
    phs = [ph for ph in content_placeholders(slide) if ph.placeholder_format.type != PP_PLACEHOLDER.SUBTITLE]
    if phs:
        ph = phs[0]
        box = (ph.left, ph.top, ph.width, ph.height)
        ph._element.getparent().remove(ph._element)
        return box
    top = (slide.shapes.title.top + slide.shapes.title.height + Emu(200000)) if slide.shapes.title is not None else Emu(1200000)
    margin = Emu(int(prs.slide_width * 0.06))
    return (margin, top, prs.slide_width - 2 * margin, prs.slide_height - top - Emu(500000))


def fill_bullets(ph, bullets) -> None:
    tf = ph.text_frame
    tf.clear()
    first = True

    def add(items, level):
        nonlocal first
        for it in items:
            if isinstance(it, list):
                add(it, level + 1)
                continue
            p = tf.paragraphs[0] if first else tf.add_paragraph()
            first = False
            p.text, p.level = str(it), level

    add(bullets, 0)


def check_overflow(shape, where: str) -> None:
    if not shape.has_text_frame or not shape.width or not shape.height:
        return
    text = shape.text_frame.text
    size = None
    for p in shape.text_frame.paragraphs:
        for r in p.runs:
            size = size or (r.font.size.pt if r.font.size else None)
    is_title = shape.is_placeholder and shape.placeholder_format.type in TITLE_TYPES
    size = size or (28 if is_title else 18)  # template sizes are inherited; assume typical defaults
    chars_per_line = max(1, Emu(shape.width).pt / (size * 0.5))
    lines = sum(max(1, -(-len(p.text) // int(chars_per_line))) for p in shape.text_frame.paragraphs)
    if lines * size * 1.25 > Emu(shape.height).pt * 1.05:
        warnings.append(f"{where}: text in '{shape.name}' probably overflows (~{lines} lines at {size:.0f}pt); shorten it")


# --------------------------------------------------------------------------- builders


def add_chart(prs, slide, spec, results) -> None:
    data = resolve(spec["data"], results)
    cd = CategoryChartData()
    if isinstance(data, dict) and "categories" in data:
        cd.categories = data["categories"]
        for name, vals in data["series"].items():
            cd.add_series(name, vals)
    else:
        cols, rows = as_table(data)
        xi = cols.index(spec["x"])
        cd.categories = [str(r[xi]) for r in rows]
        for y in spec.get("y", [c for c in cols if c != spec["x"]][:1]):
            yi = cols.index(y)
            cd.add_series(spec.get("series_names", {}).get(y, y), [r[yi] for r in rows])
    x, y, w, h = free_area(prs, slide)
    gf = slide.shapes.add_chart(CHART_TYPES[spec.get("type", "column")], x, y, w, h, cd)
    ch = gf.chart
    n_series = len(cd._series)
    ch.has_title = bool(spec.get("chart_title"))  # the slide title carries the message
    if ch.has_title:
        ch.chart_title.text_frame.text = spec["chart_title"]
    ch.has_legend = n_series > 1 or spec.get("type") == "pie"
    if ch.has_legend:
        ch.legend.position, ch.legend.include_in_layout = XL_LEGEND_POSITION.BOTTOM, False
    if spec.get("type") != "pie":
        plot = ch.plots[0]
        plot.has_data_labels = spec.get("data_labels", True)
        if plot.has_data_labels:
            plot.data_labels.number_format = spec.get("number_format", "General")
            plot.data_labels.number_format_is_linked = False
            plot.data_labels.font.size = Pt(spec.get("label_font_pt", 12))
        if spec.get("number_format"):
            ch.value_axis.tick_labels.number_format = spec["number_format"]
            ch.value_axis.tick_labels.number_format_is_linked = False
        ch.value_axis.has_major_gridlines = False


def add_table(prs, slide, spec, results) -> None:
    cols, rows = as_table(resolve(spec["data"], results))
    use = spec.get("columns", cols)
    idx = [cols.index(c) for c in use]
    rows = rows[: spec.get("max_rows", 12)]
    headers = spec.get("headers", {})
    fmts = spec.get("formats", {})
    x, y, w, h = free_area(prs, slide)
    row_h = Emu(int(Pt(28)))
    tbl = slide.shapes.add_table(len(rows) + 1, len(use), x, y, w, min(h, row_h * (len(rows) + 1))).table
    for j, c in enumerate(use):
        tbl.cell(0, j).text = headers.get(c, c)
    for i, r in enumerate(rows, start=1):
        for j, k in enumerate(idx):
            v, c = r[k], use[j]
            tbl.cell(i, j).text = fmts[c].format(v) if c in fmts and v is not None else ("" if v is None else str(v))
    size = Pt(spec.get("font_pt", 14))
    for row in tbl.rows:
        for cell in row.cells:
            for p in cell.text_frame.paragraphs:
                for run in p.runs:
                    run.font.size = size


def build(spec_path: Path) -> None:
    spec = json.loads(spec_path.read_text())
    rel = Path  # all paths in the spec are relative to the repo root (where you run this)
    template = rel(spec["template"])
    if not template.exists():
        sys.exit(f"template not found: {template}")
    results = json.loads(rel(spec["results"]).read_text()) if spec.get("results") else {}
    prs = Presentation(str(template))
    if not spec.get("keep_template_slides", False):
        remove_all_slides(prs)

    for n, s in enumerate(spec["slides"], start=1):
        slide = prs.slides.add_slide(find_layout(prs, s.get("layout", 1)))
        where = f"slide {n}"
        if s.get("title"):
            if slide.shapes.title is None:
                warnings.append(f"{where}: layout has no title placeholder; title dropped")
            else:
                slide.shapes.title.text = s["title"]
                check_overflow(slide.shapes.title, where)
        if s.get("subtitle"):
            sub = [ph for ph in slide.placeholders if ph.placeholder_format.type == PP_PLACEHOLDER.SUBTITLE] or content_placeholders(slide)
            if sub:
                sub[0].text = s["subtitle"]
        if s.get("bullets"):
            phs = [ph for ph in content_placeholders(slide) if ph.placeholder_format.type in (PP_PLACEHOLDER.BODY, PP_PLACEHOLDER.OBJECT)]
            if phs:
                fill_bullets(phs[0], s["bullets"])
                check_overflow(phs[0], where)
            else:
                warnings.append(f"{where}: layout has no body placeholder for bullets")
        if s.get("chart"):
            add_chart(prs, slide, s["chart"], results)
        if s.get("table"):
            add_table(prs, slide, s["table"], results)
        if s.get("notes"):
            slide.notes_slide.notes_text_frame.text = s["notes"]
        for ph in list(content_placeholders(slide)):  # drop unused placeholders
            if ph.has_text_frame and not ph.text_frame.text.strip():
                ph._element.getparent().remove(ph._element)

    out = rel(spec.get("output", spec_path.with_suffix(".pptx").name))
    out.parent.mkdir(parents=True, exist_ok=True)
    prs.save(str(out))
    print(f"wrote {out} ({len(prs.slides)} slides)")
    for w in warnings:
        print(f"WARNING {w}")


if __name__ == "__main__":
    if len(sys.argv) != 2:
        sys.exit("usage: build_deck.py DECK_SPEC.json")
    build(Path(sys.argv[1]))
