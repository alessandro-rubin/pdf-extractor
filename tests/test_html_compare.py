from pdf_extractor.render.html_compare import render_compare_html


def test_html_contains_both_panes():
    html = render_compare_html(
        title="foo.pdf",
        left_md="# left",
        right_md="# right",
        left_label="A",
        right_label="B",
    )
    assert "<title>Pipeline comparison — foo.pdf</title>" in html
    assert ">A<" in html
    assert ">B<" in html
    # markdown strings are injected as valid JSON
    assert '"# left"' in html
    assert '"# right"' in html


def test_html_escapes_quotes_safely():
    html = render_compare_html(
        title="t", left_md='He said "hi"', right_md="ok"
    )
    # if escaping were broken the JS would not parse; verify the string is
    # inserted as valid JSON
    assert r'"He said \"hi\""' in html
