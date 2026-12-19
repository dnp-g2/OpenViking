# Copyright (c) 2026 Beijing Volcano Engine Technology Co., Ltd.
# SPDX-License-Identifier: Apache-2.0

import inspect
import json
from types import SimpleNamespace
from unittest.mock import AsyncMock

import httpx
import pytest
from openviking_sdk import AsyncHTTPClient, SyncHTTPClient


@pytest.mark.asyncio
@pytest.mark.parametrize("client_type", [AsyncHTTPClient, SyncHTTPClient])
@pytest.mark.parametrize("policy", [None, "explicit-null", "warn", "fail"])
async def test_rule_compile_source_limit_option(client_type, policy):
    expected = {"to": "viking://~/memories/rules", "instruction": "Record decisions.", "from": []}
    options = None if policy is None else {"on_source_limit": policy}
    if policy == "explicit-null":
        options = {"on_source_limit": None}
    elif policy is not None:
        expected["on_source_limit"] = policy

    def handle(request):
        assert request.method == "POST"
        assert request.url.path == "/api/v1/compile"
        assert json.loads(request.content) == expected
        return httpx.Response(202, json={"status": "ok", "result": {"task_id": "rul_123"}})

    client = client_type(url="http://localhost:1933")
    async_client = client if client_type is AsyncHTTPClient else client._async_client
    async_client._http = httpx.AsyncClient(
        base_url="http://localhost:1933", transport=httpx.MockTransport(handle)
    )
    try:
        result = client.rule_compile("Record decisions.", options=options)
        if inspect.isawaitable(result):
            result = await result
        assert result == {"task_id": "rul_123"}
    finally:
        await async_client.close()


@pytest.mark.asyncio
async def test_rule_compile_ingests_local_file_before_submission(tmp_path):
    source = tmp_path / "rules.md"
    source.write_text("Always run focused tests.", encoding="utf-8")
    client = AsyncHTTPClient(url="http://localhost:1933")
    client._upload_temp_file = AsyncMock(return_value="upload_rules")
    client._request = AsyncMock(return_value=SimpleNamespace())
    client._handle_response = lambda _response: {"task_id": "rul_123"}

    result = await client.rule_compile(
        "Compile these rules",
        options={"sources": [str(source), "https://example.com/team-rules.md"]},
    )

    assert result == {"task_id": "rul_123"}
    client._upload_temp_file.assert_awaited_once_with(str(source))
    client._request.assert_awaited_once_with(
        "POST",
        "/api/v1/compile",
        json={
            "to": "viking://~/memories/rules",
            "instruction": "Compile these rules",
            "from": [
                {
                    "temp_file_id": "upload_rules",
                    "source_name": "rules.md",
                },
                {"path": "https://example.com/team-rules.md"},
            ],
        },
    )


@pytest.mark.asyncio
async def test_rule_compile_passes_complete_add_resource_source():
    client = AsyncHTTPClient(url="http://localhost:1933")
    client._request = AsyncMock(return_value=SimpleNamespace())
    client._handle_response = lambda _response: {"task_id": "rul_456"}

    await client.rule_compile(
        options={
            "sources": [
                {
                    "path": "space:home",
                    "add_type": "feishu",
                    "to": "viking://resources/team-rules",
                    "args": {"feishu_access_token": "token"},
                    "strict": True,
                    "processing_mode": "vectors_only",
                    "tags": ["rules"],
                    "tag_mode": "append",
                }
            ]
        }
    )

    payload = client._request.await_args.kwargs["json"]
    assert payload["to"] == "viking://~/memories/rules"
    assert payload["from"] == [
        {
            "path": "space:home",
            "add_type": "feishu",
            "to": "viking://resources/team-rules",
            "args": {"feishu_access_token": "token"},
            "strict": True,
            "processing_mode": "vectors_only",
            "tags": ["rules"],
            "tag_mode": "append",
        }
    ]


@pytest.mark.asyncio
async def test_rule_search_posts_threshold_options():
    client = AsyncHTTPClient(url="http://localhost:1933")
    client._request = AsyncMock(return_value=SimpleNamespace())
    client._handle_response = lambda _response: {"rules": []}

    result = await client.rule_search(
        "prepare a release",
        options={
            "rule_probability_threshold": 0.8,
        },
    )

    assert result == {"rules": []}
    client._request.assert_awaited_once_with(
        "POST",
        "/api/v1/rules/search",
        json={
            "task_context": "prepare a release",
            "rule_probability_threshold": 0.8,
        },
    )
