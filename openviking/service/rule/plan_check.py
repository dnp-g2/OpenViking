# Copyright (c) 2026 Beijing Volcano Engine Technology Co., Ltd.
# SPDX-License-Identifier: AGPL-3.0
"""Diagnostics for rule compiler answers."""

import re
from collections.abc import Sequence
from dataclasses import dataclass, field
from typing import Any


@dataclass(frozen=True)
class PlanProblem:
    index: int | None
    rule: str
    kind: str
    detail: str
    field: str = ""
    position: int = 0


def describe_problems(problems: Sequence[PlanProblem]) -> str:
    lines = []
    for problem in problems[:100]:
        place = "full answer" if problem.index is None else f"mutation {problem.index}"
        if problem.rule:
            place += f' "{problem.rule[:72]}"'
        lines.append(f"{place}: {problem.detail[:300]}")
    if len(problems) > 100:
        lines.append(f"{len(problems) - 100} more problems")
    return "\n".join(lines)


MAX_SUGGESTION_QUOTE_CHARS = 2_000


def _word_pattern(word: str, runs: list[str]) -> str:
    """Match one quoted word, with up to 3 more Markdown marks at each place between its parts.

    A run of marks is one item with a fixed range, and its neighbors are never marks. The
    search then has one way to read each run, so it cannot take exponential time. The runs
    of the quote go to ``runs``, one per group of the pattern.
    """
    items = []
    marks = ""
    for part in [*re.findall(r"[*_`]+|[^\W_]+|[^\w\s]", word), ""]:
        if part and part[0] in "*_`":
            marks = part
            continue
        if marks:
            runs.append(marks)
            items.append(f"([*_`]{{{len(marks)},{len(marks) + 3}}})")
        else:
            items.append("[*_`]{0,3}")
        items.append(re.escape(part))
        marks = ""
    return "".join(items)


def _has_marks(run: str, found: str) -> bool:
    """Return True when the marks of the quote are in the found marks, in the same order."""
    rest = iter(found)
    return all(mark in rest for mark in run)


def suggest_source_quote(quote: str, texts: Sequence[str]) -> str | None:
    """Find probable source text for a wrong quote. Never accept it as evidence."""
    words = quote.split()
    # The search is a help for the repair request; a very long quote goes without it.
    if not words or len(quote) > MAX_SUGGESTION_QUOTE_CHARS:
        return None
    runs: list[str] = []
    pattern = r"\s+(?!\s)".join(_word_pattern(word, runs) for word in words)
    left = r"(?<![\w*_`])" if re.match(r"[\w*_`]", words[0]) else ""
    right = r"(?![\w*_`])" if re.search(r"[\w*_`]$", words[-1]) else ""
    pattern = re.compile(rf"(?={left}({pattern}){right})")
    found = [
        m[1]
        for text in texts
        for m in pattern.finditer(text)
        if all(_has_marks(run, m[group]) for group, run in enumerate(runs, 2))
    ]
    return found[0] if len(set(found)) == 1 else None


NO_MUTATION_COUNT = object()
"""Marks an attempt that is not a full-plan answer, so it has no mutation count."""


@dataclass
class CompileCorrections:
    attempts: list[dict[str, Any]] = field(default_factory=list)
    corrected_quotes: list[dict[str, Any]] = field(default_factory=list)

    def add_attempt(
        self,
        *,
        batch: int,
        attempt: int,
        mode: str,
        seconds: float,
        response_chars: int,
        problems: Sequence[PlanProblem] = (),
        changes: Sequence[dict[str, Any]] = (),
        error_type: str | None = None,
        raw_mutations: int | None | object = NO_MUTATION_COUNT,
    ) -> None:
        row = {
            "batch": batch,
            "attempt": attempt,
            "mode": mode,
            "seconds": seconds,
            "response_chars": response_chars,
            "problems": [
                {"index": problem.index, "rule": problem.rule, "kind": problem.kind}
                for problem in problems
            ],
        }
        if error_type is not None:
            row["error_type"] = error_type
        if raw_mutations is not NO_MUTATION_COUNT:
            row["raw_mutations"] = raw_mutations
        self.attempts.append(row)
        self.corrected_quotes.extend(
            {"batch": batch, "attempt": attempt, **change} for change in changes
        )

    def to_dict(self) -> dict[str, Any]:
        return {
            "model_calls": len(self.attempts),
            "attempts": list(self.attempts),
            "corrected_quotes": list(self.corrected_quotes),
        }
