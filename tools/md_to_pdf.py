"""Convert a Markdown document to PDF using Python-Markdown and headless Chrome/Edge.

Usage:
    python tools/md_to_pdf.py <input.md> <output.pdf> [--style default|strategy]

This is the pipeline's PDF delivery step: the .md is the source of truth and the
.pdf is a print-friendly rendering of that exact same file.
"""

import argparse
import html
import os
import re
import subprocess
import sys
import tempfile
from pathlib import Path

DEFAULT_CSS = """
@page { size: A4; margin: 16mm 14mm; }
body {
  font-family: "Segoe UI", "Nirmala UI", Arial, sans-serif;
  font-size: 10.5pt;
  line-height: 1.45;
  color: #1a1a1a;
}
h1 { font-size: 21pt; margin: 0 0 10pt; color: #111; }
h2 {
  font-size: 13pt;
  margin: 18pt 0 6pt;
  padding-bottom: 3pt;
  border-bottom: 1px solid #d0d0d0;
  color: #222;
  page-break-after: avoid;
}
h3 { font-size: 11pt; margin: 12pt 0 4pt; page-break-after: avoid; }
p, li { margin: 4pt 0; }
ul { margin: 4pt 0 8pt; padding-left: 18pt; }
blockquote {
  margin: 6pt 0;
  padding: 4pt 10pt;
  border-left: 3px solid #f5a623;
  background: #fff8ec;
}
table {
  border-collapse: collapse;
  width: 100%;
  margin: 8pt 0 12pt;
  font-size: 9.5pt;
  page-break-inside: auto;
}
thead { display: table-header-group; }
tr { page-break-inside: avoid; }
th, td {
  border: 1px solid #c8c8c8;
  padding: 5pt 6pt;
  text-align: left;
  vertical-align: top;
}
th { background: #f0f0f0; font-weight: 600; }
code {
  font-family: Consolas, "Courier New", monospace;
  background: #f4f4f4;
  padding: 0 2pt;
}
em { color: #555; }
hr { border: 0; border-top: 1px solid #ddd; margin: 14pt 0; }
"""

STRATEGY_CSS = """
@page {
  size: A4;
  margin: 14mm 14mm 16mm 14mm;
  @top-left {
    content: "__DOC_TITLE__";
    font-family: "Segoe UI", system-ui, sans-serif;
    font-size: 8pt;
    font-weight: 600;
    color: #64748b;
    letter-spacing: 0.02em;
  }
  @top-right {
    content: "STRATEGIC PLAN";
    font-family: "Segoe UI", system-ui, sans-serif;
    font-size: 7.5pt;
    font-weight: 600;
    color: #94a3b8;
    letter-spacing: 0.08em;
  }
  @bottom-left {
    content: "Confidential · Prepared for Leadership Review";
    font-family: "Segoe UI", system-ui, sans-serif;
    font-size: 8pt;
    color: #94a3b8;
  }
  @bottom-right {
    content: "Page " counter(page) " of " counter(pages);
    font-family: "Segoe UI", system-ui, sans-serif;
    font-size: 8pt;
    font-weight: 600;
    color: #64748b;
  }
}

@page :first {
  margin-top: 14mm;
  @top-left { content: none; }
  @top-right { content: none; }
}

* {
  box-sizing: border-box;
  -webkit-print-color-adjust: exact;
  print-color-adjust: exact;
}

body {
  font-family: "Segoe UI", "Inter", system-ui, -apple-system, Arial, sans-serif;
  font-size: 9.5pt;
  line-height: 1.44;
  color: #1e293b;
  margin: 0;
  padding: 0;
}

/* Executive Hero Banner */
.doc-hero {
  background: linear-gradient(135deg, #0f172a 0%, #1e293b 65%, #1e3a5f 100%);
  color: #f8fafc;
  padding: 20pt 22pt 18pt;
  border-radius: 8pt;
  margin-bottom: 16pt;
  border-bottom: 3.5pt solid #2563eb;
  break-inside: avoid;
}

.doc-eyebrow {
  font-size: 7.5pt;
  font-weight: 700;
  letter-spacing: 0.12em;
  text-transform: uppercase;
  color: #60a5fa;
  margin-bottom: 6pt;
}

.doc-hero h1 {
  font-size: 21pt;
  font-weight: 700;
  line-height: 1.2;
  margin: 0 0 6pt;
  color: #ffffff;
  string-set: doc-title content();
  letter-spacing: -0.01em;
}

.doc-hero h3 {
  font-size: 11pt;
  font-weight: 400;
  line-height: 1.4;
  margin: 0 0 12pt;
  color: #cbd5e1;
}

.doc-hero blockquote {
  margin: 10pt 0 0;
  padding: 8pt 12pt;
  background: rgba(37, 99, 235, 0.18);
  border-left: 3pt solid #60a5fa;
  border-radius: 0 5pt 5pt 0;
  color: #f1f5f9;
  font-size: 9.8pt;
}

.doc-hero blockquote p {
  margin: 0;
  color: #f1f5f9;
}

.doc-hero blockquote strong {
  color: #93c5fd;
}

.doc-meta {
  display: flex;
  gap: 16pt;
  margin-top: 12pt;
  padding-top: 9pt;
  border-top: 1px solid rgba(148, 163, 184, 0.25);
  font-size: 8.2pt;
  color: #94a3b8;
}

.doc-meta span strong {
  color: #e2e8f0;
  font-weight: 600;
}

/* Fallback h1 if no hero wrapper matched */
body > h1 {
  font-size: 21pt;
  font-weight: 700;
  color: #0f172a;
  margin: 0 0 8pt;
  string-set: doc-title content();
}

/* Section Headings */
h2 {
  font-size: 12.5pt;
  font-weight: 700;
  color: #0f172a;
  margin: 14pt 0 6pt;
  padding: 0 0 3.5pt 8pt;
  border-left: 3.5pt solid #2563eb;
  border-bottom: 1px solid #e2e8f0;
  break-after: avoid;
  page-break-after: avoid;
  letter-spacing: -0.005em;
}

h3 {
  font-size: 10.8pt;
  font-weight: 600;
  color: #1e293b;
  margin: 12pt 0 4pt;
  break-after: avoid;
  page-break-after: avoid;
}

p {
  margin: 5pt 0 7pt;
  color: #334155;
}

strong {
  color: #0f172a;
  font-weight: 600;
}

em {
  color: #475569;
}

a {
  color: #2563eb;
  text-decoration: none;
  font-weight: 500;
}

ul, ol {
  margin: 5pt 0 9pt;
  padding-left: 16pt;
  break-inside: avoid;
  page-break-inside: avoid;
}

p:has(+ table),
p:has(+ ul),
p:has(+ ol),
p:has(+ pre) {
  break-after: avoid;
  page-break-after: avoid;
}

li {
  margin: 3.5pt 0;
  color: #334155;
}

li::marker {
  color: #2563eb;
  font-weight: 700;
}

/* Executive Callout Boxes */
blockquote {
  margin: 10pt 0 12pt;
  padding: 9pt 13pt;
  border-left: 3.5pt solid #2563eb;
  background: #eff6ff;
  border-radius: 0 5pt 5pt 0;
  color: #1e293b;
  break-inside: avoid;
  page-break-inside: avoid;
}

blockquote p {
  margin: 0;
  color: #1e293b;
}

/* Tables */
table {
  border-collapse: separate;
  border-spacing: 0;
  width: 100%;
  margin: 9pt 0 13pt;
  font-size: 9.2pt;
  line-height: 1.42;
  border: 1px solid #cbd5e1;
  border-radius: 6pt;
  overflow: hidden;
  page-break-inside: auto;
}

thead {
  display: table-header-group;
}

tr {
  break-inside: avoid;
  page-break-inside: avoid;
}

th {
  background: #0f172a;
  color: #ffffff;
  font-weight: 600;
  font-size: 8.4pt;
  letter-spacing: 0.03em;
  text-transform: uppercase;
  padding: 6pt 8pt;
  text-align: left;
  border-bottom: 2px solid #2563eb;
}

td {
  padding: 4.5pt 7.5pt;
  text-align: left;
  vertical-align: top;
  border-bottom: 1px solid #e2e8f0;
  border-right: 1px solid #f1f5f9;
  color: #334155;
}

td:last-child {
  border-right: none;
}

tbody tr:last-child td {
  border-bottom: none;
}

tbody tr:nth-child(even) {
  background: #f8fafc;
}

tbody td:first-child {
  font-weight: 600;
  color: #0f172a;
}

code {
  font-family: Consolas, "Courier New", monospace;
  font-size: 8.8pt;
  background: #f1f5f9;
  color: #0f172a;
  padding: 1pt 3.5pt;
  border-radius: 3pt;
}

pre {
  background: #0f172a;
  color: #e2e8f0;
  padding: 8pt 11pt;
  border-radius: 6pt;
  border-left: 3pt solid #2563eb;
  margin: 6pt 0 10pt;
  font-size: 7.8pt;
  line-height: 1.35;
  white-space: pre-wrap;
  word-break: break-word;
  overflow-wrap: anywhere;
  page-break-inside: auto;
}

pre code {
  background: transparent;
  color: inherit;
  padding: 0;
  font-size: inherit;
  border-radius: 0;
}

hr {
  border: 0;
  height: 1px;
  background: #e2e8f0;
  margin: 14pt 0;
}

/* Hide redundant dividers right before section headers */
hr:has(+ h2) {
  display: none;
}

/* Subtle footer line at end of document */
hr + p:last-child {
  font-size: 8.8pt;
  color: #64748b;
  text-align: center;
  margin-top: 8pt;
}
"""

BROWSERS = [
    Path(os.environ.get("PROGRAMFILES", "")) / "Google/Chrome/Application/chrome.exe",
    Path(os.environ.get("PROGRAMFILES(X86)", "")) / "Google/Chrome/Application/chrome.exe",
    Path(os.environ.get("PROGRAMFILES(X86)", "")) / "Microsoft/Edge/Application/msedge.exe",
    Path(os.environ.get("PROGRAMFILES", "")) / "Microsoft/Edge/Application/msedge.exe",
]


def enhance_strategy_html(
    body: str,
    eyebrow: str = "Strategic Proposal & Execution Plan",
    meta_items: list[str] | None = None,
) -> str:
    """Wrap the opening title, subtitle, and executive ask into a hero banner."""
    hero_pattern = re.compile(
        r"^\s*(<h1>.*?</h1>\s*(?:<h3>.*?</h3>\s*)?(?:<blockquote>.*?</blockquote>\s*)?)(?:<hr\s*/?>\s*)?",
        re.DOTALL,
    )
    match = hero_pattern.match(body)
    if not match:
        return body

    hero_inner = match.group(1)
    rest = body[match.end():]
    meta_html = ""
    if meta_items:
        spans = []
        for item in meta_items:
            if ":" in item:
                k, v = item.split(":", 1)
                spans.append(f"<span><strong>{html.escape(k.strip())}:</strong> {html.escape(v.strip())}</span>")
            else:
                spans.append(f"<span>{html.escape(item.strip())}</span>")
        meta_html = f'<div class="doc-meta">{"".join(spans)}</div>'

    hero_block = (
        '<header class="doc-hero">'
        f'<div class="doc-eyebrow">{html.escape(eyebrow)}</div>'
        f"{hero_inner}"
        f"{meta_html}"
        "</header>"
    )
    return hero_block + rest


def main() -> int:
    parser = argparse.ArgumentParser(description="Convert Markdown to PDF.")
    parser.add_argument("input", help="Path to input .md file")
    parser.add_argument("output", help="Path to output .pdf file")
    parser.add_argument(
        "--style",
        choices=["default", "strategy"],
        default="default",
        help="Visual styling preset (default: default)",
    )
    parser.add_argument(
        "--eyebrow",
        default="Strategic Proposal & Execution Plan",
        help="Hero eyebrow label for strategy style",
    )
    parser.add_argument(
        "--meta",
        nargs="*",
        default=None,
        help="Optional metadata items for strategy hero, e.g. 'Scope: 6 Data Gaps'",
    )
    args = parser.parse_args()

    src = Path(args.input).resolve()
    dst = Path(args.output).resolve()
    if not src.is_file():
        print(f"Input not found: {src}")
        return 1
    dst.parent.mkdir(parents=True, exist_ok=True)

    try:
        import markdown
    except ModuleNotFoundError:
        print("Missing dependency: Python-Markdown. Install it with: pip install markdown")
        return 1

    body = markdown.markdown(
        src.read_text(encoding="utf-8"),
        extensions=["tables", "extra", "sane_lists", "fenced_code"],
    )

    if args.style == "strategy":
        h1_match = re.search(r"<h1>(.*?)</h1>", body, re.DOTALL)
        doc_title = re.sub(r"<[^>]+>", "", h1_match.group(1)).strip() if h1_match else src.stem
        doc_title_css = doc_title.replace("\\", "\\\\").replace('"', '\\"')
        css = STRATEGY_CSS.replace("__DOC_TITLE__", doc_title_css)
        body = enhance_strategy_html(body, eyebrow=args.eyebrow, meta_items=args.meta)
    else:
        css = DEFAULT_CSS

    document = (
        '<!doctype html><html lang="en"><head><meta charset="utf-8">'
        f"<title>{html.escape(src.stem)}</title><style>{css}</style></head>"
        f"<body>{body}</body></html>"
    )

    browser = next((p for p in BROWSERS if p.is_file()), None)
    if browser is None:
        print("No Chrome or Edge executable found.")
        return 1

    with tempfile.TemporaryDirectory(prefix="md2pdf-") as tmp:
        html_path = Path(tmp) / "document.html"
        html_path.write_text(document, encoding="utf-8")
        profile = Path(tmp) / "profile"
        cmd = [
            str(browser),
            "--headless=new",
            "--disable-gpu",
            "--no-sandbox",
            "--no-first-run",
            f"--user-data-dir={profile}",
            "--no-pdf-header-footer",
            f"--print-to-pdf={dst}",
            html_path.as_uri(),
        ]
        result = subprocess.run(cmd, capture_output=True, text=True, timeout=120)

    if not dst.is_file() or dst.stat().st_size == 0:
        print("PDF was not created.")
        print(result.stdout.strip())
        print(result.stderr.strip())
        return 1

    print(f"PDF created: {dst} ({dst.stat().st_size:,} bytes) using {browser.name}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
