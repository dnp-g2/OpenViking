import gzip
import random
from types import SimpleNamespace

import pytest

from openviking.server.identity import RequestContext, Role
from openviking.service.rule import source_limits
from openviking.service.rule.service import RuleCompileRequest, RuleService
from openviking.service.rule.source_limits import SourceLimits, SourceText, source_limit_policy
from openviking_cli.session.user_id import UserIdentifier


def test_empty_source_limits_report():
    assert SourceLimits().to_dict() == {
        "limited": False,
        "cut": [],
        "skipped": [],
        "directories": [],
        "unreadable": [],
        "binary": [],
    }


def test_exhausted_budget_still_checks_if_source_contains_text():
    limits = SourceLimits()
    source = SourceText(0, limits)
    source.add("viking://resources/empty.md", " \n")
    assert not source.has_text

    source.add("viking://resources/policy.md", "Record decisions.")
    assert source.has_text
    assert source.text == ""
    assert not limits.limited


@pytest.mark.parametrize("extra", [0, 1])
def test_source_limit_counts_formatted_unicode_characters(extra):
    uri = "viking://resources/quote.md"
    header = f"## Source: {uri}\n"
    limits = SourceLimits()
    budget = len(header) + 4
    source = SourceText(budget, limits)
    source.add(uri, "é𐍈λ字" + "!" * extra)

    assert source.text == header + "é𐍈λ字"
    assert limits.to_dict()["limited"] is bool(extra)
    assert limits.to_dict()["cut"] == (
        [{"uri": uri, "kept_chars": budget, "total_chars": budget + 1}] if extra else []
    )


def test_source_limit_preserves_directory_chunk_budget_and_separators():
    root = "viking://resources/guidelines"
    a, b, c = (f"{root}/{name}.md" for name in "abc")
    first = f"## Source: {a}\nFirst."
    second_header = f"## Source: {b}\n"
    kept = len(second_header) + 2
    limits = SourceLimits()
    source = SourceText(len(first) + kept, limits)
    source.add(a, "First.")
    source.add(b, "Second.")
    source.add(c, "Third.")
    limits.record_directory(root, 128)

    assert source.text == first + "\n\n" + second_header + "Se"
    assert limits.to_dict() == {
        "limited": True,
        "cut": [{"uri": b, "kept_chars": kept, "total_chars": len(second_header) + 7}],
        "skipped": [c],
        "directories": [{"uri": root, "limit": 128}],
        "unreadable": [],
        "binary": [],
    }
    message = limits.failure_message()
    assert all(uri in message for uri in (root, b, c))


def test_source_limit_failure_summary_stays_short_and_keeps_the_report_pointer():
    root = "viking://resources/policy"
    limits = SourceLimits(
        cut=[{"uri": f"{root}/cut.md", "kept_chars": 1, "total_chars": 99}],
        skipped=[f"{root}/{i:03}.md" for i in range(128)],
        unreadable=[f"{root}/" + "a" * 500 + ".md"],
    )
    limits.record_directory(root, 128)

    message = limits.failure_message()
    assert "1 cut, 128 skipped, 1 capped directory, 1 unreadable" in message
    assert "result.source_limits" in message
    assert f"{root}/cut.md" in message
    assert f"{root}/000.md" in message
    assert f"{root}/127.md" not in message
    assert len("RULE_COMPILE_FAILED: " + message) <= 500
    assert limits.to_dict()["unreadable"] == limits.unreadable


def test_unreadable_child_alone_marks_the_report_limited():
    uri = "viking://resources/policy/unreadable.md"
    limits = SourceLimits(unreadable=[uri])
    assert limits.limited
    assert limits.to_dict()["unreadable"] == [uri]


@pytest.mark.parametrize(
    "configured,override,expected",
    [
        (None, None, "warn"),
        ("fail", None, "fail"),
        ("warn", "fail", "fail"),
        ("fail", "warn", "warn"),
    ],
)
def test_source_limit_policy_precedence(configured, override, expected):
    assert source_limit_policy(configured, override) == expected


def test_binary_files_do_not_mark_sources_as_limited():
    uri = "viking://resources/a.png"
    limits = SourceLimits(binary=[uri])
    assert limits.limited is False
    assert limits.to_dict()["binary"] == [uri]


def _decode_like_viking_fs(data: bytes) -> str:
    for encoding in ("utf-8", "gbk"):
        try:
            return data.decode(encoding)
        except UnicodeDecodeError:
            pass
    return data.decode("latin-1")


def test_looks_binary_text():
    looks_binary_text = source_limits.looks_binary_text
    compressed = gzip.compress(random.Random(1).randbytes(16384))
    assert looks_binary_text("\x00" * 100)
    assert looks_binary_text("PK\x03\x04" + "\x00" * 50 + "a" * 50)
    assert looks_binary_text("a" * 10_000 + "\x00")
    assert looks_binary_text(compressed.decode("latin-1"))
    assert not looks_binary_text("")
    assert not looks_binary_text("# Rules\n\nAlways record decisions. 规则 café 🚀\n")


def test_looks_binary_text_flags_utf16_and_utf32():
    looks_binary_text = source_limits.looks_binary_text
    for encoding in ("utf-16-le", "utf-16-be", "utf-32-le", "utf-32-be"):
        decoded = "\ufeffRules: a.".encode(encoding).decode("latin-1")
        assert looks_binary_text(decoded), encoding
    assert looks_binary_text("Rules: a.".encode("utf-16-le").decode("utf-8"))
    assert not looks_binary_text("ÿþAB")
    # Limit of the rule: UTF-16 text without a zero byte decodes without NUL.
    assert not looks_binary_text(_decode_like_viking_fs("\ufeff中文".encode("utf-16-le")))


def test_source_text_chunks_match_text():
    limits = SourceLimits()
    source = SourceText(10_000, limits)
    source.add("viking://resources/guide/a.md", "First file.")
    source.add("viking://resources/guide/b.md", "Second file.")

    assert source.chunks == [
        "## Source: viking://resources/guide/a.md\nFirst file.",
        "## Source: viking://resources/guide/b.md\nSecond file.",
    ]
    assert "\n\n".join(source.chunks) == source.text


@pytest.mark.asyncio
async def test_collect_sources_wraps_source_chunks():
    files = {
        "viking://resources/guide": [
            ("viking://resources/guide/a.md", "# A\nFirst file."),
            ("viking://resources/guide/b.md", "# B\nSecond file."),
        ],
        "viking://resources/single.md": [("viking://resources/single.md", "# C\nThird.")],
    }

    async def read_source(uri, ctx, source):
        for child, content in files[uri]:
            source.add(child, content)

    service = RuleService()
    service.set_dependencies(
        fs=SimpleNamespace(),
        resources=SimpleNamespace(),
        search=SimpleNamespace(),
        vlm_resolver=SimpleNamespace(),
        rules_config=None,
    )
    service._read_source = read_source
    ctx = RequestContext(user=UserIdentifier("acme", "alice"), role=Role.USER)
    request = RuleCompileRequest(
        sources=[
            {"resource_uri": "viking://resources/guide"},
            {"resource_uri": "viking://resources/single.md"},
        ]
    )

    chunks, chunk_uris = await service._collect_source_chunks(request, ctx, SourceLimits())
    limits = SourceLimits()
    text, uris = await service._collect_sources(request, ctx, limits)
    assert limits.chunks == chunks and "chunks" not in limits.to_dict()

    assert chunks == [
        "## Source: viking://resources/guide/a.md\n# A\nFirst file.",
        "## Source: viking://resources/guide/b.md\n# B\nSecond file.",
        "## Source: viking://resources/single.md\n# C\nThird.",
    ]
    assert chunk_uris == uris == ["viking://resources/guide", "viking://resources/single.md"]
    assert text == "\n\n".join(chunks)
