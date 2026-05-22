from pdf_extractor.pipelines.base import group_lines_into_paragraphs, is_outside_bboxes


def _obj(x0, top, x1, bottom):
    return {"x0": x0, "top": top, "x1": x1, "bottom": bottom}


class TestIsOutsideBboxes:
    def test_no_bboxes_is_always_outside(self):
        assert is_outside_bboxes(_obj(0, 0, 10, 10), [])

    def test_object_inside_bbox(self):
        assert not is_outside_bboxes(_obj(10, 10, 20, 20), [(0, 0, 100, 100)])

    def test_object_outside_bbox(self):
        assert is_outside_bboxes(_obj(200, 200, 220, 220), [(0, 0, 100, 100)])

    def test_object_with_center_on_edge(self):
        # center = (50, 50), bbox = (0,0,100,100) -> inside
        assert not is_outside_bboxes(_obj(40, 40, 60, 60), [(0, 0, 100, 100)])

    def test_multiple_bboxes_any_match_is_inside(self):
        bboxes = [(0, 0, 50, 50), (200, 200, 300, 300)]
        assert not is_outside_bboxes(_obj(210, 210, 220, 220), bboxes)
        assert is_outside_bboxes(_obj(100, 100, 110, 110), bboxes)


class TestGroupLines:
    def test_empty(self):
        assert group_lines_into_paragraphs([]) == []

    def test_single_paragraph_when_lines_close(self):
        lines = [
            {"top": 10, "bottom": 20, "text": "first line"},
            {"top": 22, "bottom": 32, "text": "second line"},
        ]
        out = group_lines_into_paragraphs(lines, gap_threshold=5)
        assert len(out) == 1
        assert out[0]["text"] == "first line second line"
        assert out[0]["top"] == 10

    def test_split_on_large_gap(self):
        lines = [
            {"top": 10, "bottom": 20, "text": "one"},
            {"top": 22, "bottom": 32, "text": "two"},
            {"top": 80, "bottom": 90, "text": "three"},
        ]
        out = group_lines_into_paragraphs(lines, gap_threshold=5)
        assert len(out) == 2
        assert out[0]["text"] == "one two"
        assert out[1]["text"] == "three"
        assert out[1]["top"] == 80

    def test_threshold_boundary(self):
        # gap exactly equal to the threshold -> does NOT split (strict >)
        lines = [
            {"top": 10, "bottom": 20, "text": "one"},
            {"top": 25, "bottom": 35, "text": "two"},
        ]
        out = group_lines_into_paragraphs(lines, gap_threshold=5)
        assert len(out) == 1
