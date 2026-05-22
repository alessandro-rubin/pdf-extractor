from __future__ import annotations

from pathlib import Path

import pytest


def pytest_addoption(parser):
    parser.addoption(
        "--run-slow",
        action="store_true",
        default=False,
        help="also run tests marked 'slow' (end-to-end smoke).",
    )


def pytest_collection_modifyitems(config, items):
    if config.getoption("--run-slow"):
        return
    skip_slow = pytest.mark.skip(reason="use --run-slow to enable")
    for item in items:
        if "slow" in item.keywords:
            item.add_marker(skip_slow)


def pytest_configure(config):
    config.addinivalue_line("markers", "slow: end-to-end smoke test (slow)")


@pytest.fixture(scope="session")
def sample_pdf(tmp_path_factory) -> Path:
    """Generate a small PDF with text + one table for smoke tests.

    Uses reportlab so we don't have to commit any binary fixtures.
    """
    reportlab = pytest.importorskip("reportlab")
    from reportlab.lib.pagesizes import A4
    from reportlab.platypus import Paragraph, SimpleDocTemplate, Spacer, Table, TableStyle
    from reportlab.lib import colors
    from reportlab.lib.styles import getSampleStyleSheet

    out = tmp_path_factory.mktemp("pdf") / "sample.pdf"
    styles = getSampleStyleSheet()
    doc = SimpleDocTemplate(str(out), pagesize=A4)
    story = [
        Paragraph("Sample policy", styles["Title"]),
        Spacer(1, 12),
        Paragraph(
            "This is a test PDF generated for the unit-test suite.",
            styles["BodyText"],
        ),
        Spacer(1, 12),
        Table(
            [["Cover", "Limit", "Deductible"],
             ["Fire", "100,000", "500"],
             ["Theft", "20,000", "250"]],
            style=TableStyle([
                ("GRID", (0, 0), (-1, -1), 0.5, colors.black),
                ("BACKGROUND", (0, 0), (-1, 0), colors.lightgrey),
            ]),
        ),
    ]
    doc.build(story)
    return out
