from __future__ import annotations

from pathlib import Path

from pdf_extractor.models import Block, Document


def render_table_markdown(rows: list[list[str]]) -> str:
    if not rows:
        return ""
    n_cols = max(len(r) for r in rows)
    norm = [list(r) + [""] * (n_cols - len(r)) for r in rows]
    header, *body = norm

    def cell(v: object) -> str:
        s = str(v) if v is not None else ""
        return s.replace("|", "\\|").replace("\n", " ").strip()

    out = ["| " + " | ".join(cell(c) for c in header) + " |"]
    out.append("| " + " | ".join("---" for _ in header) + " |")
    for row in body:
        out.append("| " + " | ".join(cell(c) for c in row) + " |")
    return "\n".join(out)


def render_markdown(doc: Document) -> str:
    lines: list[str] = []
    name = Path(doc.source).name
    lines.append(f"# {name}")
    lines.append("")
    lines.append(f"_pipeline: **{doc.pipeline}** — {len(doc.blocks)} blocks_")
    lines.append("")

    current_page: int | None = None
    for b in doc.blocks:
        if b.page != current_page:
            lines.append("")
            lines.append(f"<!-- page {b.page} -->")
            lines.append("")
            current_page = b.page
        lines.extend(_render_block(b))
        lines.append("")
    return "\n".join(lines).rstrip() + "\n"


def _render_block(b: Block) -> list[str]:
    if b.kind == "heading":
        return [f"## {b.content}"]
    if b.kind == "text":
        return [str(b.content)]
    if b.kind == "table":
        prefix = []
        acc = b.metadata.get("accuracy")
        if acc is not None:
            prefix.append(f"_table (accuracy={acc:.1f})_")
        return prefix + [render_table_markdown(b.content)]
    return [str(b.content)]
