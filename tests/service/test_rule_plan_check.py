import time

import pytest

from openviking.service.rule.plan_check import PlanProblem, describe_problems, suggest_source_quote


def test_describe_problems_names_the_rule_and_the_quote():
    text = describe_problems(
        [
            PlanProblem(
                3, "backup-daily", "quote_not_found", 'evidence not found: "Backups are daily"'
            ),
            PlanProblem(None, "", "too_many_mutations", "69 mutations, the maximum is 64"),
        ]
    )
    assert 'mutation 3 "backup-daily": evidence not found: "Backups are daily"' in text
    assert "full answer: 69 mutations, the maximum is 64" in text


def test_describe_problems_limits_the_length():
    text = describe_problems(
        [PlanProblem(i, "r" * 128, "quote_not_found", "x" * 5_000) for i in range(150)]
    )
    assert len(text) < 40_000
    assert "50 more problems" in text


@pytest.mark.parametrize(
    "quote,text,expected",
    [
        ("Files MUST be listed.", "Files MUST\nbe listed.", "Files MUST\nbe listed."),
        (
            "The part attribute is set.",
            "The _part_ attribute is set.",
            "The _part_ attribute is set.",
        ),
        ("Match pattern logs today.", "Match pattern *logs* today.", "Match pattern *logs* today."),
        (
            "if ok:\n    save()\n    notify()",
            "if ok:\n    save()\nnotify()",
            "if ok:\n    save()\nnotify()",
        ),
        (
            "if ok: save() notify()",
            "if ok:\n    save()\nnotify()\n\nif ok:\n    save()\n    notify()",
            None,
        ),
        ("Files MAY be listed.", "Files MUST\nbe listed.", None),
        ("Files MUST be listed.", "Files MUST NOT\nbe listed.", None),
        ("The part is set.", "The _part_ is set. The `part` is set.", None),
        ("Files MUST be listed.", "LogFiles MUST\nbe listed.", None),
        ("  ", "x", None),
    ],
)
def test_suggest_source_quote(quote, text, expected):
    assert suggest_source_quote(quote, ["", text]) == expected


def test_suggestion_does_not_join_instruction_and_source():
    assert (
        suggest_source_quote("List files. Keep backups.", ["List files.", "Keep backups."]) is None
    )


@pytest.mark.parametrize(
    "quote,text,expected",
    [
        ("**Files** MUST be listed.", "***Files*** MUST be listed.", "***Files*** MUST be listed."),
        ("`part` is set.", "The **`part`** is set.", "**`part`** is set."),
        # The marks of the quote must be in the text, in the same order.
        ("`part` is set.", "The *part* is set.", None),
        ("Files *MUST* be listed.", "Files MUST be listed.", None),
        ("Files MUST be listed.", "Files *****MUST***** be listed.", None),
        ("***", "Text\n\n****\n\nMore text", "****"),
    ],
)
def test_suggestion_reads_markdown_marks(quote, text, expected):
    assert suggest_source_quote(quote, [text]) == expected


@pytest.mark.parametrize(
    "quote,text",
    [
        ("*" * 16 + "\nStaff must sign.", "*" * 32 + "\nAll staff must sign."),
        ("*" * 1_000 + "\nStaff must sign.", "*" * 2_000 + "\nAll staff must sign."),
        ("_" * 40 + " Staff must sign.", "_" * 80 + " All staff must sign."),
        ("`" * 40 + " Staff must sign.", "`" * 80 + " All staff must sign."),
        ("___ " * 30 + "x", "_______ " * 30 + "y"),
        ("**a** " * 60 + "x", "****a**** " * 60 + "y"),
        ("*_`" * 300 + " x", "*_`*" * 30_000),
        ("a " * 5_000 + "b", "a " * 64_000),
    ],
    ids=["stars", "many-stars", "underscores", "backticks", "runs", "bold", "mixed", "long"],
)
def test_suggestion_with_many_marks_is_fast(quote, text):
    started = time.monotonic()
    assert suggest_source_quote(quote, [text]) is None
    assert time.monotonic() - started < 2
