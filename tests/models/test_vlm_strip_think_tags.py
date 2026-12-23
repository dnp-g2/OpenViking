# Copyright (c) 2026 Beijing Volcano Engine Technology Co., Ltd.
# SPDX-License-Identifier: AGPL-3.0
"""Reasoning blocks are removed from the text returned to VLM callers."""

import json
import time

import httpx
import pytest

from openviking.models.vlm.base import VLMBase
from openviking_cli.utils.config.vlm_config import VLMConfig


@pytest.mark.parametrize(
    ("content", "expected"),
    [
        pytest.param("Use <b>bold</b> text.", "Use <b>bold</b> text.", id="ordinary-markup"),
        pytest.param(
            '<think>first line\nsecond line</think>{"summary": "hello"}<think>more</think>',
            '{"summary": "hello"}',
            id="preserve-json-between-reasoning-blocks",
        ),
        pytest.param("<think>no final answer</think>", "", id="reasoning-only"),
        pytest.param(
            '<think>the "plan"</think>{"content": "Never log <think>...</think> blocks."}',
            '{"content": "Never log <think>...</think> blocks."}',
            id="tags-inside-a-json-string",
        ),
        pytest.param(
            '```json\n{"a": "say \\"no\\" <think>x</think>"}\n```\n<think>done</think>',
            '```json\n{"a": "say \\"no\\" <think>x</think>"}\n```',
            id="tags-inside-a-string-with-quotes",
        ),
        pytest.param(
            'The "best" answer. <think>why "this"</think>Done.',
            'The "best" answer. Done.',
            id="quotes-outside-the-reasoning",
        ),
        pytest.param(
            'Pipe size 2"\r<think>check "size"</think>\rUse metric.',
            'Pipe size 2"\r\rUse metric.',
            id="open-quote-on-another-line",
        ),
    ],
)
def test_completion_returns_only_final_text(mock_openai_transport, content, expected):
    def respond(request):
        return httpx.Response(
            200,
            request=request,
            json={
                "choices": [
                    {"message": {"role": "assistant", "content": content}, "finish_reason": "stop"},
                ]
            },
        )

    mock_openai_transport(respond)
    config = VLMConfig(
        provider="openai",
        model="gpt-4o-mini",
        api_key="test-key",
        api_base="https://gateway.example.com/v1",
    )
    try:
        assert config.get_vlm_instance().get_completion("Summarize the note") == expected
    finally:
        config.close()


@pytest.mark.parametrize(
    "content",
    [
        '<think>plan</think>{"body":'
        + json.dumps(json.dumps({str(i): "x" for i in range(9_000)}))[:-3],
        "<think>" + '"' * 200_000,
        '<think>a</think>"' + '\\"' * 100_000,
        '<think>a</think>"' * 20_000,
    ],
    ids=["cut-json", "quotes", "escaped-quotes", "many-blocks"],
)
def test_cleaning_a_long_answer_is_fast(content):
    started = time.monotonic()
    VLMBase._clean_response(content)
    assert time.monotonic() - started < 2
