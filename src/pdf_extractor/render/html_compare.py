"""Render a side-by-side HTML page to compare two markdown extractions.

Uses marked.js from a CDN for client-side rendering, so the HTML stays a single
portable file with no extra dependencies to install.
"""

from __future__ import annotations

import json
from pathlib import Path

_TEMPLATE = """<!doctype html>
<html lang="en">
<head>
<meta charset="utf-8">
<title>Pipeline comparison — {title}</title>
<script src="https://cdn.jsdelivr.net/npm/marked/marked.min.js"></script>
<style>
  body {{ font-family: -apple-system, BlinkMacSystemFont, "Segoe UI", sans-serif;
         margin: 0; padding: 0; color: #222; }}
  header {{ padding: 12px 20px; background: #1f2937; color: white; }}
  header h1 {{ margin: 0; font-size: 16px; font-weight: 600; }}
  .container {{ display: grid; grid-template-columns: 1fr 1fr; gap: 0;
               height: calc(100vh - 50px); }}
  .pane {{ overflow-y: auto; padding: 20px 28px; border-right: 1px solid #ddd; }}
  .pane:last-child {{ border-right: none; }}
  .pane h2 {{ margin-top: 0; font-size: 14px; color: #555;
             text-transform: uppercase; letter-spacing: 0.5px;
             border-bottom: 1px solid #eee; padding-bottom: 8px; }}
  table {{ border-collapse: collapse; margin: 12px 0; font-size: 13px; }}
  th, td {{ border: 1px solid #bbb; padding: 4px 8px; text-align: left;
            vertical-align: top; }}
  th {{ background: #f3f4f6; }}
  pre, code {{ background: #f7f7f7; padding: 2px 4px; border-radius: 3px; }}
  .meta {{ color: #888; font-size: 12px; }}
</style>
</head>
<body>
<header><h1>Pipeline comparison — {title}</h1></header>
<div class="container">
  <div class="pane">
    <h2>{left_label}</h2>
    <div id="left"></div>
  </div>
  <div class="pane">
    <h2>{right_label}</h2>
    <div id="right"></div>
  </div>
</div>
<script>
  const leftMd = {left_md_json};
  const rightMd = {right_md_json};
  document.getElementById('left').innerHTML = marked.parse(leftMd);
  document.getElementById('right').innerHTML = marked.parse(rightMd);
</script>
</body>
</html>
"""


def render_compare_html(
    title: str,
    left_md: str,
    right_md: str,
    left_label: str = "base",
    right_label: str = "docling",
) -> str:
    return _TEMPLATE.format(
        title=title,
        left_label=left_label,
        right_label=right_label,
        left_md_json=json.dumps(left_md),
        right_md_json=json.dumps(right_md),
    )


def save_compare_html(path: str | Path, **kwargs) -> None:
    Path(path).write_text(render_compare_html(**kwargs), encoding="utf-8")
