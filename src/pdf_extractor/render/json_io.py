from __future__ import annotations

import json
from pathlib import Path

from pdf_extractor.models import Document


def dump_json(doc: Document, path: str | Path) -> None:
    Path(path).write_text(
        json.dumps(doc.to_dict(), ensure_ascii=False, indent=2),
        encoding="utf-8",
    )
