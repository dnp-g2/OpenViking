# Copyright (c) 2026 Beijing Volcano Engine Technology Co., Ltd.
# SPDX-License-Identifier: AGPL-3.0
"""Diagnostics for rule compiler answers."""

from collections.abc import Sequence
from dataclasses import dataclass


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
