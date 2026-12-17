from openviking.service.rule_plan_check import PlanProblem, describe_problems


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
