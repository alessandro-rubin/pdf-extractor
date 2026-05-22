"""CLI: ``python -m pdf_extractor``.

Subcommands:
  extract   run one pipeline on a PDF and save md+json
  compare   run both pipelines on a PDF, save md+json for each plus a
            side-by-side compare.html
"""

from __future__ import annotations

import argparse
import sys
from pathlib import Path

from pdf_extractor.models import Document
from pdf_extractor.pipelines import PIPELINES
from pdf_extractor.render import dump_json, render_markdown
from pdf_extractor.render.html_compare import save_compare_html

DEFAULT_OUT = Path("data/output")


def _out_dir_for(pdf_path: Path, base_out: Path) -> Path:
    out = base_out / pdf_path.stem
    out.mkdir(parents=True, exist_ok=True)
    return out


def _save_pipeline_output(doc: Document, out_dir: Path, name: str) -> tuple[Path, Path]:
    md_path = out_dir / f"{name}.md"
    json_path = out_dir / f"{name}.json"
    md_path.write_text(render_markdown(doc), encoding="utf-8")
    dump_json(doc, json_path)
    return md_path, json_path


def cmd_extract(args: argparse.Namespace) -> int:
    pdf = Path(args.pdf)
    if not pdf.exists():
        print(f"PDF not found: {pdf}", file=sys.stderr)
        return 2

    out_dir = _out_dir_for(pdf, Path(args.out))
    pipelines = ["base", "docling"] if args.pipeline == "both" else [args.pipeline]

    for name in pipelines:
        print(f"[{name}] extracting {pdf.name}…")
        doc = PIPELINES[name](pdf)
        md, js = _save_pipeline_output(doc, out_dir, name)
        print(f"  → {md}")
        print(f"  → {js}")
    return 0


def cmd_compare(args: argparse.Namespace) -> int:
    pdf = Path(args.pdf)
    if not pdf.exists():
        print(f"PDF not found: {pdf}", file=sys.stderr)
        return 2

    out_dir = _out_dir_for(pdf, Path(args.out))
    outputs: dict[str, str] = {}
    for name in ("base", "docling"):
        print(f"[{name}] extracting {pdf.name}…")
        doc = PIPELINES[name](pdf)
        md, _ = _save_pipeline_output(doc, out_dir, name)
        outputs[name] = md.read_text(encoding="utf-8")

    html_path = out_dir / "compare.html"
    save_compare_html(
        html_path,
        title=pdf.name,
        left_md=outputs["base"],
        right_md=outputs["docling"],
        left_label="base (pdfplumber + camelot)",
        right_label="docling",
    )
    print(f"  → {html_path}")
    return 0


def build_parser() -> argparse.ArgumentParser:
    p = argparse.ArgumentParser(prog="pdf_extractor", description="PDF extraction for LLMs.")
    sub = p.add_subparsers(dest="cmd", required=True)

    ex = sub.add_parser("extract", help="run one pipeline on a PDF")
    ex.add_argument("pdf")
    ex.add_argument(
        "--pipeline",
        choices=["base", "docling", "both"],
        default="both",
    )
    ex.add_argument("--out", default=str(DEFAULT_OUT))
    ex.set_defaults(func=cmd_extract)

    cp = sub.add_parser(
        "compare", help="run both pipelines and generate a side-by-side HTML"
    )
    cp.add_argument("pdf")
    cp.add_argument("--out", default=str(DEFAULT_OUT))
    cp.set_defaults(func=cmd_compare)

    return p


def main(argv: list[str] | None = None) -> int:
    args = build_parser().parse_args(argv)
    return args.func(args)


if __name__ == "__main__":
    raise SystemExit(main())
