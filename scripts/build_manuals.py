#!/usr/bin/env python3
"""Руководства в DOCX и PDF: pandoc (Markdown → DOCX и HTML) + Chromium (HTML → PDF).

python3 scripts/build_manuals.py                 # все руководства из docs/ в docs/manuals/
python3 scripts/build_manuals.py USER_GUIDE_RU   # одно
"""
import os
import subprocess
import sys
import tempfile
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
DOCS = ROOT / "docs"
OUT = DOCS / "manuals"
NAMES = ["USER_GUIDE_RU", "USER_GUIDE_EN", "ADMIN_GUIDE_RU", "ADMIN_GUIDE_EN", "QUICKSTART_RU", "QUICKSTART_EN",
         "INSTALL", "INSTALL_EN", "SUPPORT_RU", "SUPPORT_EN", "HELP", "HELP_EN"]
CHROME = os.environ.get("CHROME", "/opt/pw-browsers/chromium-1243/chrome-linux64/chrome")

CSS = """
@page { size: A4; margin: 18mm 16mm 18mm 16mm; }
body { font-family: Inter, "Segoe UI", Arial, sans-serif; font-size: 10.5pt; line-height: 1.5; color: #1d1b19; }
h1 { font-size: 22pt; letter-spacing: -.02em; margin: 0 0 10pt; color: #0b0a09; border-bottom: 3px solid #EE8A3C; padding-bottom: 6pt; }
h2 { font-size: 14pt; margin: 18pt 0 6pt; color: #0b0a09; break-after: avoid; }
h3 { font-size: 11.5pt; margin: 12pt 0 4pt; break-after: avoid; }
a { color: #b85f17; text-decoration: none; }
blockquote { margin: 8pt 0; padding: 6pt 12pt; border-left: 3px solid #EE8A3C; background: #faf6f1; color: #4a4540; }
code { font-family: "JetBrains Mono", monospace; font-size: 9pt; background: #f3efea; padding: 1px 4px; border-radius: 3px; }
pre { background: #151311; color: #efe9e1; padding: 9pt 12pt; border-radius: 6px; font-size: 8.8pt; line-height: 1.45; overflow: hidden; white-space: pre-wrap; break-inside: avoid; }
pre code { background: none; color: inherit; padding: 0; }
pre code span, pre code span a { color: #efe9e1 !important; font-weight: normal !important; }
pre code span.co { color: #b3a898 !important; }
pre code span.st { color: #f0b27a !important; }
table { border-collapse: collapse; width: 100%; margin: 8pt 0; font-size: 9.5pt; break-inside: auto; }
th { background: #f3efea; text-align: left; }
th, td { border: 1px solid #ddd6cd; padding: 4pt 6pt; vertical-align: top; }
tr { break-inside: avoid; }
img { max-width: 100%; border-radius: 8px; margin: 6pt 0; }
ul { padding-left: 16pt; }
"""


def build(name: str) -> None:
    md = DOCS / f"{name}.md"
    OUT.mkdir(exist_ok=True)
    common = ["--from", "gfm", f"--resource-path={DOCS}:{ROOT}"]
    subprocess.run(["pandoc", str(md), *common, "-o", str(OUT / f"{name}.docx")], check=True)
    with tempfile.TemporaryDirectory() as tmp:
        css = Path(tmp) / "m.css"
        css.write_text(CSS, encoding="utf-8")
        html = DOCS / f".{name}.html"  # рядом с md, чтобы относительные картинки нашлись
        subprocess.run(["pandoc", str(md), *common, "--standalone", "--embed-resources", f"--css={css}",
                        "--metadata", f"pagetitle={name}", "-o", str(html)], check=True)
        try:
            subprocess.run([CHROME, "--headless", "--no-sandbox", "--disable-gpu", "--no-pdf-header-footer",
                            f"--print-to-pdf={OUT / (name + '.pdf')}", html.as_uri()],
                           check=True, capture_output=True)
        finally:
            html.unlink(missing_ok=True)
    print("ok", name)


if __name__ == "__main__":
    for n in sys.argv[1:] or NAMES:
        build(n)
