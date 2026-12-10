"""Render the PWMS go-live pack from Markdown to signed-ready PDFs.

Run from the repository root:

    .venv/bin/python src/pwms/docs/go-live/build_pdfs.py

The Markdown sources are authoritative. This script only formats them; it does
not change their content. It uses the project's own ``markdown`` and
``weasyprint`` dependencies, so no external toolchain is required.
"""

from __future__ import annotations

import html
import re
from pathlib import Path

import markdown
from weasyprint import HTML

DOCS = (
    "01 Executive Summary.md",
    "02 Go-Live Readiness Evidence Report.md",
    "03 Deployment Checklist.md",
    "04 Project Status Report.md",
    "05 Risk and Issue Register.md",
    "06 Governance and Sign-off Record.md",
    "07 Operational Support and Handover Plan.md",
    "08 Benefits Realisation and KPI Framework.md",
    "09 Communication and Training Plan.md",
    "10 Live Service Verification Record.md",
)

CSS = """
@page {
    size: A4 portrait;
    margin: 16mm 13mm 18mm 13mm;
    @top-left {
        content: "PWMS — Go-Live Evidence and Management Pack";
        font-family: "DejaVu Sans", sans-serif;
        font-size: 7pt;
        color: #6b7280;
    }
    @top-right {
        content: "Internal — Official";
        font-family: "DejaVu Sans", sans-serif;
        font-size: 7pt;
        color: #6b7280;
    }
    @bottom-left {
        content: string(doc-title);
        font-family: "DejaVu Sans", sans-serif;
        font-size: 6.8pt;
        color: #6b7280;
    }
    @bottom-right {
        content: "Page " counter(page) " of " counter(pages);
        font-family: "DejaVu Sans", sans-serif;
        font-size: 6.8pt;
        color: #6b7280;
    }
}

* { box-sizing: border-box; }

body {
    margin: 0;
    color: #111827;
    font-family: "DejaVu Sans", "Liberation Sans", "Helvetica Neue", Arial,
        sans-serif;
    font-size: 8.6pt;
    line-height: 1.38;
}

h1, h2, h3, h4 {
    color: #163a73;
    line-height: 1.2;
    break-after: avoid;
}

h1 {
    string-set: doc-title content();
    margin: 0 0 4mm;
    padding-bottom: 2mm;
    border-bottom: 2px solid #1f4e9c;
    font-size: 17pt;
}

h2 {
    margin: 6mm 0 2mm;
    padding: 1.2mm 2mm;
    color: #fff;
    background: #1f4e9c;
    border-radius: 1mm;
    font-size: 10.5pt;
}

h3 {
    margin: 4mm 0 1.5mm;
    font-size: 9.4pt;
}

h4 {
    margin: 3mm 0 1mm;
    font-size: 8.8pt;
}

p { margin: 0 0 2mm; }

ul, ol { margin: 0 0 2mm; padding-left: 5mm; }
li { margin-bottom: 0.8mm; }

a { color: #1f4e9c; text-decoration: none; }

strong { color: #0f172a; }

blockquote {
    margin: 2mm 0;
    padding: 2mm 3mm;
    background: #f2f6fc;
    border-left: 3px solid #1f4e9c;
    border-radius: 1mm;
}

table {
    width: 100%;
    margin: 2mm 0 3mm;
    border-collapse: collapse;
    font-size: 7.2pt;
    line-height: 1.28;
}

th {
    padding: 1.2mm 1.3mm;
    color: #163a73;
    background: #eef3fb;
    border: 1px solid #c8d3e4;
    text-align: left;
    vertical-align: top;
}

td {
    padding: 1.1mm 1.3mm;
    border: 1px solid #c8d3e4;
    vertical-align: top;
    word-wrap: break-word;
}

tr { break-inside: avoid; }

code {
    padding: 0.2mm 0.8mm;
    color: #7c2d12;
    background: #f5f5f4;
    border-radius: 0.6mm;
    font-family: "DejaVu Sans Mono", "Liberation Mono", monospace;
    font-size: 7.6pt;
}

pre {
    margin: 2mm 0 3mm;
    padding: 2mm 2.5mm;
    overflow-wrap: break-word;
    white-space: pre-wrap;
    background: #f8fafc;
    border: 1px solid #dbe3ef;
    border-radius: 1mm;
}

pre code {
    padding: 0;
    color: #111827;
    background: transparent;
    font-size: 7.2pt;
}

hr {
    margin: 4mm 0;
    border: 0;
    border-top: 1px solid #c8d3e4;
}

.check {
    color: #1f4e9c;
    font-weight: bold;
}

li.task {
    list-style: none;
    margin-left: -4mm;
}
"""


def _render(markdown_text: str, title: str) -> str:
    body = markdown.markdown(
        markdown_text,
        extensions=["tables", "fenced_code", "sane_lists", "toc"],
        output_format="html5",
    )
    # Make checklist boxes visually distinct without changing the text.
    body = re.sub(r"\[\s\]", '<span class="check">[ ]</span>', body)
    body = re.sub(r"\[[xX]\]", '<span class="check">[x]</span>', body)
    body = re.sub(
        r'<li>(\s*<span class="check">)',
        r'<li class="task">\1',
        body,
    )
    return f"""<!doctype html>
<html lang="en-za">
<head>
<meta charset="utf-8">
<title>{html.escape(title)}</title>
<style>{CSS}</style>
</head>
<body>
{body}
</body>
</html>"""


def main() -> None:
    base = Path(__file__).resolve().parent
    for name in DOCS:
        source = base / name
        if not source.exists():
            raise SystemExit(f"Missing source: {source}")

        text = source.read_text(encoding="utf-8")
        title = name.removesuffix(".md")
        document = _render(text, title)
        output = source.with_suffix(".pdf")

        rendered = HTML(string=document, base_url=str(base)).render()
        rendered.write_pdf(str(output))
        print(f"{output.name}: {len(rendered.pages)} page(s)")


if __name__ == "__main__":
    main()
