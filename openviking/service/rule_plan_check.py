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


MIN_MARK_REPAIR_CHARS = 20
_MARKS = "*_`"
_LONE_MARK = re.compile(r"""(?<![^\s"“'‘(\[])[*_]+(?=[\s"”'’)\],.;:]|$)""")
_QUOTED_LITERAL = re.compile(r'"[^"\n]*"|“[^”\n]*”|(?<!\w)\'[^\'\n]*\'(?!\w)|‘[^’\n]*’')
_CODE_SPAN = re.compile(r"(?<!`)(`+)(?!`)(.+?)(?<!`)\1(?!`)", re.DOTALL)


def find_source_quote(quote: str, texts: Sequence[str]) -> str | None:
    words = quote.split()
    if not words:
        return None
    spaced = r"\s+(?!\s)".join(re.escape(word) for word in words)
    marks = rf"[{re.escape(_MARKS)}]{{0,3}}"
    marked = r"\s+(?!\s)".join(
        marks + marks.join(re.escape(part) for part in re.findall(r"\w+|[^\w\s]", word)) + marks
        for word in words
    )

    def candidates(pattern: str) -> list[str]:
        edges = rf"[\w{re.escape(_MARKS)}]"
        left = rf"(?<!{edges})" if re.match(edges, words[0]) else ""
        right = rf"(?!{edges})" if re.fullmatch(edges, words[-1][-1]) else ""
        pattern = re.compile(rf"(?={left}({pattern}){right})")
        return [match[1] for text in texts for match in pattern.finditer(text)]

    plain = candidates(spaced)
    found = candidates(marked)
    if len({" ".join(item.split()) for item in (*plain, *found)}) != 1:
        return None
    result = (plain or found)[0]
    # Marks and spaces inside quoted literals or existing code spans can be data.
    if _QUOTED_LITERAL.findall(result) != _QUOTED_LITERAL.findall(quote):
        return None
    old_code = _CODE_SPAN.findall(quote)
    new_code = _CODE_SPAN.findall(result)
    if (old_code and new_code != old_code) or any(body not in quote for _, body in new_code):
        return None
    if plain:
        return result
    if len("".join(words)) < MIN_MARK_REPAIR_CHARS:
        return None
    added_pairs = all((result.count(mark) - quote.count(mark)) % 2 == 0 for mark in _MARKS)
    same_data = len(_LONE_MARK.findall(result)) == len(_LONE_MARK.findall(quote))
    return result if added_pairs and same_data else None


@dataclass
class CompileCorrections:
    attempts: list[dict[str, Any]] = field(default_factory=list)
    repaired_quotes: list[dict[str, Any]] = field(default_factory=list)

    def add_attempt(
        self,
        *,
        batch: int,
        attempt: int,
        seconds: float,
        response_chars: int,
        problems: Sequence[PlanProblem] = (),
        repairs: Sequence[dict[str, Any]] = (),
        error_type: str | None = None,
    ) -> None:
        row = {
            "batch": batch,
            "attempt": attempt,
            "mode": "full",
            "seconds": seconds,
            "response_chars": response_chars,
            "problems": [
                {"index": problem.index, "rule": problem.rule, "kind": problem.kind}
                for problem in problems
            ],
        }
        if error_type is not None:
            row["error_type"] = error_type
        self.attempts.append(row)
        self.repaired_quotes.extend(
            {"batch": batch, "attempt": attempt, **repair} for repair in repairs
        )

    def to_dict(self) -> dict[str, Any]:
        return {
            "model_calls": len(self.attempts),
            "attempts": list(self.attempts),
            "repaired_quotes": list(self.repaired_quotes),
        }
