import pytest

from openviking.service.rule.source_limits import SourceLimits, SourceText, source_limit_policy


def test_empty_source_limits_report():
    assert SourceLimits().to_dict() == {
        "limited": False,
        "cut": [],
        "skipped": [],
        "directories": [],
        "unreadable": [],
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
