import json
import re
from pathlib import Path

from openviking.service.rule.service import MAX_COMPILE_MUTATIONS, RuleService

IMPROVED_PROMPT = Path(__file__).parents[1] / "fixtures" / "rule_compile_prompt_improved_2.txt"

ARGS = {
    "instruction": "Keep logs.",
    "source_text": "## Source: viking://resources/x.md\nText.",
    "scenario_data": [{"scenario_id": "s1"}],
    "rule_data": [],
}


def _render() -> str:
    return RuleService._render_compile_prompt(**ARGS)


def _expected() -> str:
    text = IMPROVED_PROMPT.read_text(encoding="utf-8")
    for name, value in ARGS.items():
        text = text.replace(f"<<{name}>>", json.dumps(value, ensure_ascii=False))
    return text.strip()


def test_compile_prompt_matches_improved_2():
    assert _render() == _expected()


def test_compile_prompt_pins_table_test_and_limit():
    prompt = _render()

    assert (
        "For each table, decide with this test: can a person use one row alone to complete a task?"
        in prompt
    )
    limit_line = (
        "- Return at most 64 mutations in total. Every operation counts, including UNCERTAIN."
    )
    assert limit_line in prompt
    assert int(re.search(r"at most (\d+) mutations", limit_line).group(1)) == MAX_COMPILE_MUTATIONS


def test_compile_prompt_keeps_literal_backslash_n():
    prompt = _render()

    assert "Write a source line break as \\n in the JSON string." in prompt
    assert "Write a source line break as \n" not in prompt
