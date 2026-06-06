from __future__ import annotations

from dataclasses import dataclass, field


@dataclass(frozen=True)
class Indicator:
    type: str
    value: str
    normalized: str
    source: str
    line: int
    tags: tuple[str, ...] = field(default_factory=tuple)

    def to_dict(self, safe: str) -> dict[str, object]:
        return {
            "type": self.type,
            "value": self.value,
            "normalized": self.normalized,
            "safe": safe,
            "source": self.source,
            "line": self.line,
            "tags": list(self.tags),
        }
