"""Pipeline backed by the `docling` library.

Strategy: let docling do the structured extraction, then map the items we care
about into our `Block` model so the output is uniform with the `base` pipeline.
"""

from __future__ import annotations

from pathlib import Path
from typing import Any

from docling.datamodel.base_models import InputFormat
from docling.datamodel.pipeline_options import PdfPipelineOptions
from docling.document_converter import DocumentConverter, PdfFormatOption

from pdf_extractor.models import Block, Document


def _build_converter() -> DocumentConverter:
    """Build a memory-conscious Docling converter.

    Why: default options rasterize each page at scale 2.0 and run OCR on every
    page, which causes std::bad_alloc inside RapidOCR's C++ preprocess on long
    or image-heavy PDFs.
    """
    opts = PdfPipelineOptions()
    opts.do_ocr = True
    opts.do_table_structure = True
    opts.images_scale = 1.0  # default is 2.0 — halves bitmap memory per page
    opts.generate_page_images = False
    opts.generate_picture_images = False
    # Only OCR regions without a text layer, instead of full-page rasterization.
    ocr_opts = getattr(opts, "ocr_options", None)
    if ocr_opts is not None and hasattr(ocr_opts, "force_full_page_ocr"):
        ocr_opts.force_full_page_ocr = False

    return DocumentConverter(
        format_options={InputFormat.PDF: PdfFormatOption(pipeline_options=opts)}
    )

HEADING_LABELS = {"title", "section_header", "subtitle", "section-header"}
TEXT_LABELS = {"paragraph", "text", "list_item", "caption", "footnote"}


def _item_page(item: Any) -> int:
    prov = getattr(item, "prov", None)
    if prov:
        first = prov[0]
        page = getattr(first, "page_no", None) or getattr(first, "page", None)
        if page is not None:
            return int(page)
    return 0


def _item_label(item: Any) -> str:
    label = getattr(item, "label", "")
    return str(label).lower() if label is not None else ""


def _table_rows(item: Any) -> list[list[str]]:
    try:
        df = item.export_to_dataframe()
    except Exception:
        return []
    if df is None or df.empty:
        return []
    return [list(map(str, df.columns))] + df.astype(str).values.tolist()


def _classify(item: Any) -> Block | None:
    cls = type(item).__name__
    label = _item_label(item)
    page = _item_page(item)

    if cls == "TableItem" or "Table" in cls:
        rows = _table_rows(item)
        if not rows:
            return None
        return Block(
            kind="table",
            page=page,
            content=rows,
            metadata={"docling_class": cls},
        )

    text = getattr(item, "text", None)
    if not text:
        return None
    text = text.strip()
    if not text:
        return None

    if label in HEADING_LABELS:
        return Block(kind="heading", page=page, content=text, metadata={"label": label})
    if label in TEXT_LABELS or cls in {"TextItem", "ListItem"}:
        return Block(kind="text", page=page, content=text, metadata={"label": label})
    # default: treat it as text
    return Block(
        kind="text",
        page=page,
        content=text,
        metadata={"label": label, "docling_class": cls},
    )


def extract(pdf_path: str | Path) -> Document:
    pdf_path = str(pdf_path)
    converter = _build_converter()
    result = converter.convert(pdf_path)
    doc = result.document

    blocks: list[Block] = []
    for item, _level in doc.iterate_items():
        block = _classify(item)
        if block is not None:
            blocks.append(block)

    return Document(source=pdf_path, pipeline="docling", blocks=blocks)


def export_native_markdown(pdf_path: str | Path) -> str:
    """Export docling's native markdown — useful as a quality reference."""
    converter = _build_converter()
    result = converter.convert(str(pdf_path))
    return result.document.export_to_markdown()
