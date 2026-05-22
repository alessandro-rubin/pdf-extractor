from pdf_extractor.models import Block, Document
from pdf_extractor.render.markdown import render_markdown, render_table_markdown


class TestRenderTableMarkdown:
    def test_empty(self):
        assert render_table_markdown([]) == ""

    def test_basic(self):
        md = render_table_markdown([["A", "B"], ["1", "2"]])
        lines = md.splitlines()
        assert lines[0] == "| A | B |"
        assert lines[1] == "| --- | --- |"
        assert lines[2] == "| 1 | 2 |"

    def test_pads_ragged_rows(self):
        md = render_table_markdown([["A", "B", "C"], ["1", "2"]])
        # short rows get padded to 3 columns
        assert "| 1 | 2 |  |" in md

    def test_escapes_pipes_and_strips_newlines(self):
        md = render_table_markdown([["H"], ["a|b\nc"]])
        assert "| a\\|b c |" in md


class TestRenderMarkdown:
    def test_includes_pipeline_meta(self):
        doc = Document(source="foo.pdf", pipeline="base", blocks=[])
        md = render_markdown(doc)
        assert "# foo.pdf" in md
        assert "base" in md
        assert "0 blocks" in md

    def test_renders_heading_text_table_in_order(self):
        doc = Document(
            source="x.pdf",
            pipeline="docling",
            blocks=[
                Block(kind="heading", page=1, content="Title"),
                Block(kind="text", page=1, content="Paragraph."),
                Block(kind="table", page=2, content=[["A"], ["1"]]),
            ],
        )
        md = render_markdown(doc)
        assert "## Title" in md
        assert "Paragraph." in md
        assert "| A |" in md
        # page marker for page 2
        assert "page 2" in md

    def test_table_accuracy_metadata(self):
        doc = Document(
            source="x.pdf",
            pipeline="base",
            blocks=[
                Block(
                    kind="table",
                    page=1,
                    content=[["A"], ["1"]],
                    metadata={"accuracy": 92.5},
                )
            ],
        )
        md = render_markdown(doc)
        assert "accuracy=92.5" in md
