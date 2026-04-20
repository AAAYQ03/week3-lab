"""Assemble docs/*.md + images into a single PDF report.pdf via Chrome headless.

Run:
    python build_report.py
"""

from __future__ import annotations

import re
import shutil
import subprocess
import sys
from pathlib import Path

import markdown

REPO = Path(__file__).parent.resolve()
OUT_HTML = REPO / "report.html"
OUT_PDF = REPO / "report.pdf"
CHROME = "/Applications/Google Chrome.app/Contents/MacOS/Google Chrome"

TITLE = "Week 3 Lab — GIX Study Space Monitor"
AUTHOR = "Youqian Cui"

# (Section title, source path or inline string starting with @inline:, image after?)
SECTIONS: list[tuple[str, str]] = [
    ("Component A.1 — Sensor choice summary",      "docs/sensor_choice.md"),
    ("Component A.2 — Wiring sketch + circuit photo", "@image:docs/wiring_sketch.png|Wiring sketch\n\n@image:docs/circuit_photo.jpg|Completed breadboard|small"),
    ("Component A.3 — Data sketch",                 "docs/data_sketch.md"),
    ("Component B.1 — Dashboard screenshot",        "@image:docs/dashboard_screenshot.png|"),
    ("Component B.2 — PRIMM analysis",              "docs/primm_analysis.md"),
    ("Component B.3 — Verification checklist",      "docs/verification_checklist.md"),
    ("Component B.4 — Chart readability checklist", "docs/chart_readability_checklist.md"),
    ("Component B.5 — AI usage log",                "docs/ai_usage_log.md"),
    ("Reflection",                                  "docs/reflection.md"),
    ("Component C.2 — Sensor-to-dashboard pipeline diagram", "@image:docs/pipeline_diagram.png|Pipeline diagram (rendered from docs/pipeline_diagram.md)"),
    ("Component C.3 — Design decision log",         "docs/design_decision_log.md"),
    ("Component D — Validation table + Quality Gate", "docs/validation_table.md"),
    ("Component E — Sensor sanity check (Study Room B)", "docs/cleaning_rationale.md"),
]

CSS = """
@page { size: Letter; margin: 0.7in 0.7in 0.7in 0.7in; }
body { font-family: -apple-system, BlinkMacSystemFont, 'Helvetica Neue', sans-serif;
       font-size: 11pt; line-height: 1.5; color: #222; }
h1 { font-size: 22pt; border-bottom: 2px solid #333; padding-bottom: 4px; margin-top: 36px; page-break-before: always; }
h1.cover { border: none; page-break-before: avoid; font-size: 30pt; margin-top: 1in; }
h1.cover + p { font-size: 13pt; color: #555; }
h1:first-of-type { page-break-before: avoid; }
h2 { font-size: 15pt; margin-top: 22px; }
h3 { font-size: 13pt; margin-top: 18px; }
p, li { font-size: 11pt; }
code { background: #f3f3f3; padding: 1px 4px; border-radius: 3px; font-size: 10pt; }
pre { background: #f6f6f6; padding: 10px 12px; border-radius: 4px; overflow-x: auto;
      font-size: 9.5pt; line-height: 1.35; }
pre code { background: none; padding: 0; }
table { border-collapse: collapse; margin: 10px 0; width: 100%; font-size: 10pt; }
th, td { border: 1px solid #bbb; padding: 5px 8px; vertical-align: top; text-align: left; }
th { background: #f3f3f3; }
img { max-width: 100%; height: auto; margin: 8px 0; border: 1px solid #ddd; padding: 4px;
      page-break-inside: avoid; }
img.small { max-height: 3.2in; max-width: 60%; display: block; }
.figure { page-break-inside: avoid; }
blockquote { border-left: 3px solid #999; margin: 10px 0; padding: 4px 12px; color: #555; background: #fafafa; }
.figure-caption { font-size: 9.5pt; color: #666; margin-top: 4px; text-align: center; }
.toc { font-size: 11pt; }
.toc li { margin: 3px 0; }
"""


def render_image(spec: str) -> str:
    """spec format: 'docs/foo.png|Caption text|optional-css-class'"""
    pieces = spec.split("|")
    path = pieces[0]
    caption = pieces[1] if len(pieces) > 1 else ""
    css_class = pieces[2] if len(pieces) > 2 else ""
    cls_attr = f' class="{css_class}"' if css_class else ""
    block = f'<div class="figure"><img src="{path}" alt="{caption}"{cls_attr}/>'
    if caption:
        block += f'<div class="figure-caption">{caption}</div>'
    block += "</div>"
    return block


def render_section(title: str, source: str) -> str:
    parts = [f"<h1>{title}</h1>"]
    for chunk in source.split("\n\n"):
        chunk = chunk.strip()
        if not chunk:
            continue
        if chunk.startswith("@image:"):
            parts.append(render_image(chunk[len("@image:"):]))
        else:
            md_path = REPO / chunk
            if md_path.exists():
                text = md_path.read_text(encoding="utf-8")
                # Strip the file's own H1 — section h1 already added above
                text = re.sub(r"^# .+?\n", "", text, count=1)
                html = markdown.markdown(
                    text,
                    extensions=["tables", "fenced_code", "sane_lists", "pymdownx.tilde"],
                )
                parts.append(html)
            else:
                # treat as raw markdown text
                parts.append(markdown.markdown(chunk, extensions=["tables", "fenced_code"]))
    return "\n".join(parts)


def build_html() -> str:
    body_parts: list[str] = []

    # Cover
    cover = f"""
    <h1 class="cover">{TITLE}</h1>
    <p>Author: {AUTHOR}</p>
    """
    body_parts.append(cover)

    # TOC
    toc_items = "".join(f"<li>{title}</li>" for title, _ in SECTIONS)
    body_parts.append(f'<h1>Contents</h1><ol class="toc">{toc_items}</ol>')

    # Sections
    for title, source in SECTIONS:
        body_parts.append(render_section(title, source))

    return f"""<!doctype html>
<html><head><meta charset="utf-8"><title>{TITLE}</title>
<style>{CSS}</style></head>
<body>{''.join(body_parts)}</body></html>"""


def main() -> None:
    if not Path(CHROME).exists():
        print(f"Chrome not found at {CHROME}", file=sys.stderr)
        sys.exit(1)

    OUT_HTML.write_text(build_html(), encoding="utf-8")
    print(f"wrote intermediate HTML -> {OUT_HTML}")

    cmd = [
        CHROME, "--headless=new", "--disable-gpu", "--no-pdf-header-footer",
        f"--print-to-pdf={OUT_PDF}", f"file://{OUT_HTML}",
    ]
    print("running Chrome headless …")
    result = subprocess.run(cmd, capture_output=True, text=True)
    if result.returncode != 0:
        print("Chrome failed:", result.stderr, file=sys.stderr)
        sys.exit(result.returncode)

    print(f"PDF written -> {OUT_PDF} ({OUT_PDF.stat().st_size // 1024} KB)")


if __name__ == "__main__":
    main()
