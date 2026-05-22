# pdf-extractor

Structured extraction of insurance PDFs (DIP, information packs, information
sets) to feed into an LLM. Comparison between two pipelines:

| Pipeline  | Stack                              | When |
|-----------|------------------------------------|------|
| `base`    | pdfplumber + camelot               | Fine-grained control over layout and tables; requires Ghostscript. |
| `docling` | [`docling`](https://github.com/DS4SD/docling) | End-to-end extraction, high-quality native markdown. |

Both produce the same `Document(blocks: list[Block])` model, so outputs are
directly comparable 1:1.

## Setup

```bash
uv sync --extra dev
```

`camelot` requires [Ghostscript](https://ghostscript.com/) installed on the
system. `docling` downloads its models on first use.

## CLI

```bash
# extract with both pipelines, save md+json in data/output/<pdf>/
python -m pdf_extractor extract data/input/SET\ INFORMATIVO\ INCENDIO\ E\ FURTO.pdf

# single pipeline
python -m pdf_extractor extract --pipeline docling data/input/foo.pdf

# extract + side-by-side HTML for visual comparison
python -m pdf_extractor compare data/input/foo.pdf
```

Outputs land in `data/output/<pdf_stem>/`:

- `base.md`, `base.json`
- `docling.md`, `docling.json`
- `compare.html` (only with `compare`) — side-by-side panes, markdown rendered via marked.js

## Layout

```
src/pdf_extractor/
  models.py             # Block, Document
  pipelines/
    base.py             # pdfplumber + camelot
    docling_pipeline.py # docling
  render/
    markdown.py         # blocks -> .md
    json_io.py          # blocks -> .json
    html_compare.py     # side-by-side HTML
  cli.py
tests/
  test_base_helpers.py     # pure helpers (paragraph grouping, bbox)
  test_render_markdown.py  # markdown rendering
  test_models_and_json.py  # serialization
  test_html_compare.py
  test_pipelines_smoke.py  # end-to-end (slow)
```

## Tests

```bash
pytest                # pure unit tests (fast)
pytest --run-slow     # also runs end-to-end smoke on a runtime-generated PDF
```

The smoke tests generate a temporary PDF with `reportlab` and feed it to each
pipeline; they are skipped if Ghostscript / docling are not available.
