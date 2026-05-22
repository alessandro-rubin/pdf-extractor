from __future__ import annotations

from dataclasses import asdict, dataclass, field
from typing import Any, Literal

BlockKind = Literal["text", "heading", "table"]


@dataclass
class Block:
    kind: BlockKind
    page: int
    content: Any  # str for text/heading, list[list[str]] for table
    metadata: dict[str, Any] = field(default_factory=dict)

    def to_dict(self) -> dict[str, Any]:
        return asdict(self)


@dataclass
class Document:
    source: str
    pipeline: str
    blocks: list[Block]

    def to_dict(self) -> dict[str, Any]:
        return {
            "source": self.source,
            "pipeline": self.pipeline,
            "blocks": [b.to_dict() for b in self.blocks],
        }
