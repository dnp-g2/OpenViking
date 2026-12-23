# Copyright (c) 2026 Beijing Volcano Engine Technology Co., Ltd.
# SPDX-License-Identifier: AGPL-3.0

from dataclasses import dataclass, field
from typing import Any


def source_limit_policy(configured: str | None, override: str | None) -> str:
    return override or configured or "warn"


def looks_binary_text(content: str) -> bool:
    """Return True when decoded source text holds a NUL, as binary data does.

    Text formats do not contain NUL; git and ripgrep use the same test. The
    text has already passed the visible-read checks, so it is not repaired here.
    """
    return "\x00" in content


@dataclass
class SourceLimits:
    cut: list[dict[str, str | int]] = field(default_factory=list)
    skipped: list[str] = field(default_factory=list)
    directories: list[dict[str, str | int]] = field(default_factory=list)
    unreadable: list[str] = field(default_factory=list)
    # Binary files are reported, but they are expected in parsed folders and do
    # not make the report limited.
    binary: list[str] = field(default_factory=list)
    # The collected text, one entry per file, to find the headings of a batch. Not reported.
    chunks: list[str] = field(default_factory=list, repr=False, compare=False)

    @property
    def limited(self) -> bool:
        return bool(self.cut or self.skipped or self.directories or self.unreadable)

    def record_directory(self, uri: str, limit: int) -> None:
        self.directories.append({"uri": uri, "limit": limit})

    def to_dict(self) -> dict[str, Any]:
        return {
            "limited": self.limited,
            "cut": self.cut,
            "skipped": self.skipped,
            "directories": self.directories,
            "unreadable": self.unreadable,
            "binary": self.binary,
        }

    def failure_message(self) -> str:
        counts = (
            f"{len(self.cut)} cut, {len(self.skipped)} skipped, "
            f"{len(self.directories)} capped "
            f"{'directory' if len(self.directories) == 1 else 'directories'}, "
            f"{len(self.unreadable)} unreadable"
        )
        examples = dict.fromkeys(
            [str(entry["uri"]) for entry in self.cut[:1]]
            + self.skipped[:1]
            + [str(entry["uri"]) for entry in self.directories[:1]]
            + self.unreadable[:1]
        )
        preview = ", ".join(uri if len(uri) <= 80 else uri[:77] + "..." for uri in examples)
        return (
            f"Rules compile source limits exceeded: {counts}. See result.source_limits. {preview}"
        )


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
    def chunks(self) -> list[str]:
        """Return the per-file chunks, each with its source header, as kept."""
        return list(self._chunks)

    @property
    def text(self) -> str:
        # Join file chunks after slicing so the separators do not use this source's budget.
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
