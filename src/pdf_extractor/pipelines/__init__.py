from pdf_extractor.pipelines.base import extract as extract_base
from pdf_extractor.pipelines.docling_pipeline import extract as extract_docling

PIPELINES = {
    "base": extract_base,
    "docling": extract_docling,
}

__all__ = ["extract_base", "extract_docling", "PIPELINES"]
