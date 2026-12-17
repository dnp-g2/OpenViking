import pytest

from openviking.service.rule_plan_check import PlanProblem, describe_problems, find_source_quote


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
            "The part attribute SHALL have a value.",
            "The _part_ attribute SHALL have a value.",
            "The _part_ attribute SHALL have a value.",
        ),
        (
            "Backups MUST be made every day.",
            "Backups **MUST** be made every day.",
            "Backups **MUST** be made every day.",
        ),
        ("Files MAY be listed.", "Files MUST\nbe listed.", None),
        ("Files MUST be listed.", "Files MUST NOT\nbe listed.", None),
        ("Backups MUST be made every day.", "Backups MUST be made every other day.", None),
        (
            'The value "" MUST NOT be used by itself.',
            'The value "*" MUST NOT be used by itself.',
            None,
        ),
        (
            'The values "" and "" MUST NOT be used.',
            'The values "*" and "*" MUST NOT be used.',
            None,
        ),
        ('The value "sr" MUST NOT be used here.', 'The value "sr*" MUST NOT be used here.', None),
        ('The value "sr" MUST NOT be used here.', 'The value "*sr*" MUST NOT be used here.', None),
        (
            "The value \u0060sr\u0060 MUST NOT be used here.",
            "The value \u0060*sr*\u0060 MUST NOT be used here.",
            None,
        ),
        ("The target sw value MUST be set today.", "The target_sw value MUST be set today.", None),
        (
            "The part attribute SHALL be set.",
            "The _part_ attribute SHALL be set. The `part` attribute SHALL be set.",
            None,
        ),
        (
            "The part attribute SHALL be set.",
            "The part attribute\nSHALL be set. The _part_ attribute SHALL be set.",
            None,
        ),
        ("Backups MUST be made every day", "Backups MUST be made every daybreak", None),
        ("Files MUST be listed.", "LogFiles MUST\nbe listed.", None),
        ("part is a", "_part_ is a", None),
        ("  ", "x", None),
    ],
)
def test_find_source_quote(quote, text, expected):
    assert find_source_quote(quote, [text]) == expected


def test_find_source_quote_does_not_join_instruction_and_source():
    assert find_source_quote("List files. Keep backups.", ["List files.", "Keep backups."]) is None
