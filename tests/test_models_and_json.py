import json
from pathlib import Path

from pdf_extractor.models import Block, Document
from pdf_extractor.render.json_io import dump_json


def test_block_to_dict_roundtrip():
    b = Block(kind="text", page=2, content="hello", metadata={"label": "paragraph"})
    d = b.to_dict()
    assert d == {
        "kind": "text",
        "page": 2,
        "content": "hello",
        "metadata": {"label": "paragraph"},
    }


def test_document_to_dict():
    doc = Document(
        source="x.pdf",
        pipeline="base",
        blocks=[Block(kind="text", page=1, content="hello")],
    )
    d = doc.to_dict()
    assert d["pipeline"] == "base"
    assert d["blocks"][0]["content"] == "hello"


def test_dump_json(tmp_path: Path):
    doc = Document(
        source="x.pdf",
        pipeline="docling",
        blocks=[
            Block(kind="heading", page=1, content="T"),
            Block(kind="table", page=1, content=[["a", "b"], ["1", "2"]]),
        ],
    )
    out = tmp_path / "out.json"
    dump_json(doc, out)
    data = json.loads(out.read_text(encoding="utf-8"))
    assert data["pipeline"] == "docling"
    assert len(data["blocks"]) == 2
    assert data["blocks"][1]["content"] == [["a", "b"], ["1", "2"]]
