"""pdfplumber + camelot pipeline.

Strategy:
1. Use pdfplumber to locate table bounding boxes (more reliable for discovery).
2. Use camelot in lattice mode to extract the tables (fall back to pdfplumber
   when accuracy is low).
3. Extract page text excluding the table regions, then group lines into
   paragraphs based on vertical gap.
"""

from __future__ import annotations

from pathlib import Path
from typing import Any, Iterable

import camelot
import pdfplumber

from pdf_extractor.models import Block, Document

BBox = tuple[float, float, float, float]  # (x0, top, x1, bottom)

ACCURACY_THRESHOLD = 80.0
PARAGRAPH_GAP_THRESHOLD = 5.0  # pdf points


def is_outside_bboxes(obj: dict, bboxes: Iterable[BBox]) -> bool:
    """Return True if the center of `obj` does not fall inside any of the bboxes."""
    cx = (obj["x0"] + obj["x1"]) / 2
    cy = (obj["top"] + obj["bottom"]) / 2
    for x0, top, x1, bottom in bboxes:
        if x0 <= cx <= x1 and top <= cy <= bottom:
            return False
    return True


def group_lines_into_paragraphs(
    lines: list[dict],
    gap_threshold: float = PARAGRAPH_GAP_THRESHOLD,
) -> list[dict]:
    """Group adjacent text lines into paragraphs.

    Each element of `lines` must have keys `top`, `bottom`, `text`.
    Returns a list of dicts `{"top", "text"}`.
    """
    paragraphs: list[dict] = []
    buffer: list[dict] = []
    last_bottom: float | None = None

    for line in lines:
        if last_bottom is not None and (line["top"] - last_bottom) > gap_threshold:
            if buffer:
                paragraphs.append(
                    {
                        "top": buffer[0]["top"],
                        "text": " ".join(r["text"] for r in buffer),
                    }
                )
                buffer = []
        buffer.append(line)
        last_bottom = line["bottom"]

    if buffer:
        paragraphs.append(
            {
                "top": buffer[0]["top"],
                "text": " ".join(r["text"] for r in buffer),
            }
        )

    return paragraphs


def _df_to_rows(df) -> list[list[str]]:
    if df is None or df.empty:
        return []
    return [list(map(str, df.columns))] + df.astype(str).values.tolist()


def _extract_tables(
    pdf_path: str,
    page_num: int,
    table_bboxes: list[BBox],
    tables_found,
    page_height: float,
) -> list[dict[str, Any]]:
    out: list[dict[str, Any]] = []
    for bbox in table_bboxes:
        x0, top, x1, bottom = bbox
        camelot_bbox = f"{x0},{page_height - top},{x1},{page_height - bottom}"
        try:
            tables = camelot.read_pdf(
                pdf_path,
                pages=str(page_num),
                flavor="lattice",
                table_areas=[camelot_bbox],
            )
            if len(tables) > 0 and tables[0].parsing_report["accuracy"] > ACCURACY_THRESHOLD:
                out.append(
                    {
                        "bbox": bbox,
                        "rows": _df_to_rows(tables[0].df),
                        "accuracy": tables[0].parsing_report["accuracy"],
                        "source": "camelot",
                    }
                )
                continue
        except Exception as e:  # pragma: no cover - depends on Ghostscript
            print(f"camelot error on page {page_num}: {e}")

        # pdfplumber fallback
        raw = next(t for t in tables_found if t.bbox == bbox).extract()
        out.append(
            {
                "bbox": bbox,
                "rows": raw or [],
                "accuracy": None,
                "source": "pdfplumber",
            }
        )
    return out


def extract_page(pdf_path: str, page_num: int) -> list[Block]:
    """Extract a single page as a list of Blocks ordered by Y coordinate.

    `page_num` is 1-indexed (PDF convention).
    """
    blocks: list[Block] = []

    with pdfplumber.open(pdf_path) as pdf:
        page = pdf.pages[page_num - 1]
        page_height = page.height

        tables_found = page.find_tables()
        table_bboxes: list[BBox] = [t.bbox for t in tables_found]

        extracted_tables = _extract_tables(
            pdf_path, page_num, table_bboxes, tables_found, page_height
        )

        page_filtered = page.filter(lambda o: is_outside_bboxes(o, table_bboxes))
        text_lines = page_filtered.extract_text_lines(layout=True, return_chars=False)
        paragraphs = group_lines_into_paragraphs(text_lines)

    items: list[tuple[float, Block]] = []
    for p in paragraphs:
        items.append(
            (p["top"], Block(kind="text", page=page_num, content=p["text"]))
        )
    for t in extracted_tables:
        items.append(
            (
                t["bbox"][1],
                Block(
                    kind="table",
                    page=page_num,
                    content=t["rows"],
                    metadata={"accuracy": t["accuracy"], "source": t["source"]},
                ),
            )
        )

    items.sort(key=lambda it: it[0])
    blocks.extend(b for _top, b in items)
    return blocks


def extract(pdf_path: str | Path) -> Document:
    """Extract the whole document."""
    pdf_path = str(pdf_path)
    blocks: list[Block] = []
    with pdfplumber.open(pdf_path) as pdf:
        n_pages = len(pdf.pages)
    for p in range(1, n_pages + 1):
        blocks.extend(extract_page(pdf_path, p))
    return Document(source=pdf_path, pipeline="base", blocks=blocks)
