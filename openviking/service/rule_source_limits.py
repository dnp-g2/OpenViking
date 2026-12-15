# Copyright (c) 2026 Beijing Volcano Engine Technology Co., Ltd.
# SPDX-License-Identifier: AGPL-3.0

from dataclasses import dataclass, field
from typing import Any


def source_limit_policy(configured: str | None, override: str | None) -> str:
    return override or configured or "warn"


@dataclass
class SourceLimits:
    cut: list[dict[str, str | int]] = field(default_factory=list)
    skipped: list[str] = field(default_factory=list)
    directories: list[dict[str, str | int]] = field(default_factory=list)

    @property
    def limited(self) -> bool:
        return bool(self.cut or self.skipped or self.directories)

    def record_directory(self, uri: str, limit: int) -> None:
        self.directories.append({"uri": uri, "limit": limit})

    def to_dict(self) -> dict[str, Any]:
        return {
            "limited": self.limited,
            "cut": self.cut,
            "skipped": self.skipped,
            "directories": self.directories,
        }

    def failure_message(self) -> str:
        affected = dict.fromkeys(
            [str(entry["uri"]) for entry in self.cut]
            + self.skipped
            + [str(entry["uri"]) for entry in self.directories]
        )
        return "Rules compile source limits exceeded: " + ", ".join(affected)


@dataclass
class SourceText:
    budget: int
    limits: SourceLimits
    has_text: bool = field(init=False, default=False)
    _used: int = field(init=False, default=0)
    _chunks: list[str] = field(init=False, default_factory=list)

    @property
    def remaining(self) -> int:
        return self.budget - self._used

    @property
    def text(self) -> str:
        return "\n\n".join(self._chunks)

    def add(self, uri: str, content: str) -> None:
        if not content.strip():
            return
        self.has_text = True
        if self.budget == 0:
            return
        if self.remaining == 0:
            self.limits.skipped.append(uri)
            return
        header = f"## Source: {uri}\n"
        total = len(header) + len(content)
        kept = min(total, self.remaining)
        if kept < total:
            self.limits.cut.append({"uri": uri, "kept_chars": kept, "total_chars": total})
        self._chunks.append(header[:kept] + content[: max(0, kept - len(header))])
        self._used += kept
