"""End-to-end smoke tests. Marked 'slow', run with `pytest --run-slow`.

Camelot requires Ghostscript installed; docling downloads its models on the
first run. If either is missing the test is skipped with a clear message.
"""

from __future__ import annotations

import pytest

from pdf_extractor.models import Document


@pytest.mark.slow
def test_base_pipeline_smoke(sample_pdf):
    base = pytest.importorskip("pdf_extractor.pipelines.base")
    try:
        doc = base.extract(sample_pdf)
    except OSError as e:
        pytest.skip(f"missing external dependency (Ghostscript?): {e}")

    assert isinstance(doc, Document)
    assert doc.pipeline == "base"
    assert len(doc.blocks) > 0
    # at least one non-empty text block
    texts = [b.content for b in doc.blocks if b.kind == "text"]
    assert any(isinstance(t, str) and t for t in texts)


@pytest.mark.slow
def test_docling_pipeline_smoke(sample_pdf):
    pytest.importorskip("docling")
    from pdf_extractor.pipelines.docling_pipeline import extract

    doc = extract(sample_pdf)
    assert isinstance(doc, Document)
    assert doc.pipeline == "docling"
    assert len(doc.blocks) > 0
