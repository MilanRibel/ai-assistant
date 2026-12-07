#!/usr/bin/env python3
"""List the layouts and placeholders of a PowerPoint template.

    uv run python inspect_template.py path/to/template.pptx

Use the layout names in the deck spec. Needs python-pptx (`uv add --dev python-pptx`).
"""
import sys
from pathlib import Path

from pptx import Presentation
from pptx.util import Emu


def cm(v) -> str:
    return f"{Emu(v).cm:.1f}" if v is not None else "?"


def main() -> None:
    if len(sys.argv) != 2 or not Path(sys.argv[1]).exists():
        sys.exit("usage: inspect_template.py TEMPLATE.pptx")
    prs = Presentation(sys.argv[1])
    print(f"# Template {sys.argv[1]}")
    print(f"slide size: {cm(prs.slide_width)} x {cm(prs.slide_height)} cm; existing slides: {len(prs.slides)}\n")
    for m_i, master in enumerate(prs.slide_masters):
        print(f"## Master {m_i}")
        for l_i, layout in enumerate(master.slide_layouts):
            print(f"### layout {l_i}: \"{layout.name}\"")
            for ph in layout.placeholders:
                f = ph.placeholder_format
                print(f"- idx {f.idx}: {f.type} \"{ph.name}\" at ({cm(ph.left)}, {cm(ph.top)}) size {cm(ph.width)} x {cm(ph.height)} cm")
            print()
    if len(prs.slides):
        print("## Existing slides (usually examples to remove)")
        for i, s in enumerate(prs.slides):
            title = s.shapes.title.text if s.shapes.title is not None and s.shapes.title.has_text_frame else ""
            print(f"- slide {i + 1}: layout \"{s.slide_layout.name}\" {('- ' + title[:60]) if title else ''}")


if __name__ == "__main__":
    main()
