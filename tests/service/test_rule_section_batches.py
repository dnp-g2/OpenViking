import re
from pathlib import Path

import pytest

from openviking.service.rule.service import (
    MAX_SOURCE_CHARS,
    MIN_COMPILE_BATCH_TOKENS,
    SectionBatch,
    _build_section_batches,
    _first_headings,
)
from openviking.utils.token_estimation import estimate_text_tokens
from openviking_cli.exceptions import InvalidArgumentError

FIXTURE = Path(__file__).resolve().parents[1] / "fixtures" / "ledger_entry_naming_1_0.md"


def _sources(batches: list[SectionBatch]) -> list[str]:
    return [batch.source for batch in batches]


def _joined(chunks: list[str]) -> str:
    return "\n\n".join(chunks)


def _table(rows: int, width: int = 20) -> str:
    return "\n".join(f"| row {index:03d} | {'x' * width} |" for index in range(rows))


def _paragraph(words: int, word: str = "text") -> str:
    return " ".join([word] * words)


def _in_one_batch(batches: list[SectionBatch], text: str) -> bool:
    return any(text in batch.source for batch in batches)


def test_section_batches_keep_all_text_in_order():
    chunks = [
        "## Source: viking://resources/dir/a.md\n# A\n\n" + _paragraph(300, "alpha"),
        "## Source: viking://resources/dir/b.md\n# B\n\n" + _paragraph(300, "beta"),
        "## Source: viking://resources/c.md\n# C\n\n"
        + _paragraph(900, "gamma")
        + "\n\n"
        + _paragraph(900, "delta"),
    ]

    batches = _build_section_batches("", chunks, max_tokens=600, hard_max_tokens=4_000)

    assert len(batches) > 3
    assert "".join(_sources(batches)) == _joined(chunks)
    assert all(not batch.protected_block_cut for batch in batches)


def test_section_batches_long_plain_paragraph():
    paragraph = ("word " * 8_000)[:40_000]

    batches = _build_section_batches("", [paragraph], max_tokens=8_000, hard_max_tokens=50_000)

    assert len(batches) >= 2
    assert all(batch.source for batch in batches)
    assert all(estimate_text_tokens(batch.source) <= 8_000 for batch in batches)
    assert "".join(_sources(batches)) == paragraph


def test_section_batches_separator_moves_when_batch_is_full():
    table = _table(40)
    while len(table) % 4:
        table += "x"
    hard = estimate_text_tokens(table)
    chunks = [table, "# Next\n\nMore text."]

    batches = _build_section_batches("", chunks, max_tokens=100, hard_max_tokens=hard)

    assert batches[0].source == table
    assert batches[1].source.startswith("\n\n# Next")
    assert all(estimate_text_tokens(batch.source) <= hard for batch in batches)
    assert "".join(_sources(batches)) == _joined(chunks)
    assert not any(batch.protected_block_cut for batch in batches)


def test_section_batches_longer_fence_with_shorter_inner_run():
    fence = "````\ncode line\n```\n# x\nmore code\n````\n"
    text = "# Top\n\n" + _paragraph(200) + "\n\n" + fence + "\n" + _paragraph(200)

    batches = _build_section_batches("", [text], max_tokens=120, hard_max_tokens=4_000)

    assert _in_one_batch(batches, fence)
    assert not any(batch.source.startswith("# x") for batch in batches)
    assert "".join(_sources(batches)) == text


def test_section_batches_indented_table_with_caption():
    table = "\n".join(f"  | a{index} | b{index} |" for index in range(30))
    captioned = "Table 9-9: Indented values\n\n" + table + "\n"
    text = "# Section\n\n" + _paragraph(300) + "\n\n" + captioned + "\n" + _paragraph(300)

    batches = _build_section_batches("", [text], max_tokens=250, hard_max_tokens=4_000)

    assert len(batches) > 1
    assert _in_one_batch(batches, captioned)
    assert "".join(_sources(batches)) == text


def test_section_batches_protected_block_charged_with_instruction():
    instruction = "i" * 4_000
    table = _table(120)
    hard = estimate_text_tokens(table) + 500
    assert estimate_text_tokens(table) <= hard
    assert estimate_text_tokens(table) > hard - estimate_text_tokens(instruction)

    batches = _build_section_batches(
        instruction, [table], max_tokens=MIN_COMPILE_BATCH_TOKENS + 1_000, hard_max_tokens=hard
    )

    assert len(batches) > 1
    assert any(batch.protected_block_cut for batch in batches)
    assert all(batch.instruction == instruction for batch in batches)
    assert all(
        estimate_text_tokens(batch.instruction) + estimate_text_tokens(batch.source) <= hard
        for batch in batches
    )
    assert "".join(_sources(batches)) == table


def test_section_batches_cut_only_at_headings_or_blank_lines():
    sections = [
        f"## Part {index}\n\n" + _paragraph(150, f"p{index}") + "\n\n" + _paragraph(150, "q")
        for index in range(6)
    ]
    text = "\n\n".join(sections)

    batches = _build_section_batches("", [text], max_tokens=200, hard_max_tokens=4_000)

    assert len(batches) > 2
    for previous, current in zip(batches, batches[1:], strict=False):
        assert current.source.startswith("## ") or previous.source.endswith("\n\n")
    assert "".join(_sources(batches)) == text


def test_section_batches_ignore_headings_and_blank_lines_in_code_fences():
    fence = "```\nstep one\n\n# comment\n\nstep two\n```\n"
    text = "# Code\n\n" + _paragraph(150) + "\n\n" + fence + "\n" + _paragraph(150)

    batches = _build_section_batches("", [text], max_tokens=100, hard_max_tokens=4_000)

    assert _in_one_batch(batches, fence)
    assert not any(batch.source.startswith("# comment") for batch in batches)
    assert "".join(_sources(batches)) == text


def test_section_batches_keep_tables_whole_with_caption():
    captioned = "Table 1-1: Values\n\n" + _table(30) + "\n"
    text = "# Values\n\n" + _paragraph(300) + "\n\n" + captioned + "\n" + _paragraph(300)

    batches = _build_section_batches("", [text], max_tokens=300, hard_max_tokens=4_000)

    assert len(batches) > 1
    assert _in_one_batch(batches, captioned)
    assert "".join(_sources(batches)) == text


def test_section_batches_oversized_table_gets_own_batch():
    table = "Table 2-2: Large values\n\n" + _table(60)
    text = "# T\n\n" + _paragraph(100) + "\n\n" + table + "\n\n" + _paragraph(100)
    max_tokens = 200
    assert estimate_text_tokens(table) > max_tokens

    batches = _build_section_batches("", [text], max_tokens=max_tokens, hard_max_tokens=4_000)

    owner = [batch for batch in batches if table in batch.source]
    assert len(owner) == 1
    assert owner[0].source.strip() == table
    assert not owner[0].protected_block_cut
    assert "".join(_sources(batches)) == text


def test_section_batches_fall_back_above_hard_limit():
    table = _table(200)
    hard = estimate_text_tokens(table) // 3

    batches = _build_section_batches("", [table], max_tokens=100, hard_max_tokens=hard)

    assert len(batches) >= 3
    assert all(batch.protected_block_cut for batch in batches)
    assert all(estimate_text_tokens(batch.source) <= hard for batch in batches)
    assert "".join(_sources(batches)) == table


def test_section_batches_reset_fence_per_source():
    first = "# First\n\n```\nunclosed code\n\n" + _paragraph(200)
    second = "# Second\n\n" + _paragraph(100) + "\n\n## Second B\n\n" + _paragraph(100)

    batches = _build_section_batches("", [first, second], max_tokens=150, hard_max_tokens=4_000)

    assert any(batch.source.startswith("## Second B") for batch in batches)
    assert "".join(_sources(batches)) == _joined([first, second])


def test_section_batches_header_shaped_body_line():
    plain = "# Doc\n\n" + _paragraph(100) + "\n\n# Other\n\n" + _paragraph(100)
    shaped = "# Doc\n\n" + _paragraph(100) + "\n\n## Source: viking://x\n\n" + _paragraph(100)

    plain_batches = _build_section_batches("", [plain], max_tokens=200, hard_max_tokens=4_000)
    shaped_batches = _build_section_batches("", [shaped], max_tokens=200, hard_max_tokens=4_000)

    assert [len(batch.source) for batch in plain_batches][:1] == [
        len(batch.source) for batch in shaped_batches
    ][:1]
    assert len(plain_batches) == len(shaped_batches)
    assert shaped_batches[1].source.startswith("## Source: viking://x")
    assert "".join(_sources(shaped_batches)) == shaped


def test_section_batches_repeat_instruction():
    instruction = "Only compile release rules."
    text = "\n\n".join(f"# S{index}\n\n" + _paragraph(200) for index in range(5))
    max_tokens = 400

    batches = _build_section_batches(
        instruction, [text], max_tokens=max_tokens, hard_max_tokens=4_000
    )

    assert len(batches) > 1
    assert all(batch.instruction == instruction for batch in batches)
    assert all(
        estimate_text_tokens(batch.instruction) + estimate_text_tokens(batch.source) <= max_tokens
        for batch in batches
    )
    with pytest.raises(InvalidArgumentError, match="leaves no room for source material"):
        _build_section_batches(
            "x" * 4 * 400, [text], max_tokens=max_tokens + 100, hard_max_tokens=4_000
        )


def _captioned_table(document: str, caption: str) -> str:
    match = re.search(rf"^{re.escape(caption)}[^\n]*\n\n\|", document, flags=re.MULTILINE)
    assert match, caption
    lines = document[match.start() :].split("\n")
    end = 2
    while end < len(lines) and lines[end].lstrip().startswith("|"):
        end += 1
    return "\n".join(lines[:end])


def test_section_batches_ledger_document():
    document = FIXTURE.read_text(encoding="utf-8")
    chunk = "## Source: viking://resources/ledger/ledger-entry-naming-1.0.md\n" + document
    fence_start = document.index("```\nfunction bind_to_path")
    fence_end = document.index("\n```", fence_start + 3) + 4
    fence = document[fence_start:fence_end]

    batches = _build_section_batches("", [chunk], max_tokens=8_000, hard_max_tokens=117_750)

    assert len(batches) > 1
    assert all(estimate_text_tokens(batch.source) <= 8_000 for batch in batches)
    for caption in ("Table 4-1: Duties by role", "Table 6-1:", "Table 6-2:"):
        assert _in_one_batch(batches, _captioned_table(document, caption)), caption
    assert _in_one_batch(batches, fence)
    assert "".join(_sources(batches)) == chunk


def test_section_batches_separator_does_not_cut_text_that_fits():
    batches = _build_section_batches(
        "", ["a" * 1200, "b" * 1200], max_tokens=300, hard_max_tokens=300
    )

    # The separator alone is marked empty, so the compiler does not send it.
    assert [b.source for b in batches if not b.empty] == ["a" * 1200, "b" * 1200]
    assert [b.source for b in batches if b.empty] == ["\n\n"]
    assert "".join(_sources(batches)) == "a" * 1200 + "\n\n" + "b" * 1200


def test_section_batches_inline_backticks_do_not_open_a_fence():
    text = "# A\n\n```inline``` text\n\n" + _paragraph(200) + "\n\n# B\n\n" + _paragraph(200)

    batches = _build_section_batches("", [text], max_tokens=300, hard_max_tokens=4_000)

    assert any(batch.source.startswith("# B") for batch in batches)
    assert "".join(_sources(batches)) == text


def test_section_batches_long_one_line_paragraph_stays_with_its_table():
    long_line = " ".join(f"w{index}" for index in range(6_000))
    table = "| a | b |\n|---|---|\n| 1 | 2 |"
    text = "# S\n\n" + long_line + "\n\n" + table

    batches = _build_section_batches("", [text], max_tokens=2_000, hard_max_tokens=100_000)

    assert _in_one_batch(batches, long_line + "\n\n" + table)
    assert not any(batch.protected_block_cut for batch in batches)
    assert "".join(_sources(batches)) == text


def test_section_batches_fence_that_fits_is_not_cut_with_its_heading():
    fence = "```\n" + "code line\n" * 200 + "```\n"
    chunk = "## Source: viking://resources/x.md\n# Example\n\n" + fence
    hard = estimate_text_tokens(fence) + 5
    assert estimate_text_tokens(chunk) > hard

    batches = _build_section_batches("", [chunk], max_tokens=100, hard_max_tokens=hard)

    assert _in_one_batch(batches, fence)
    assert not any(batch.protected_block_cut for batch in batches)
    assert all(estimate_text_tokens(batch.source) <= hard for batch in batches)
    assert "".join(_sources(batches)) == chunk


def test_section_batches_table_that_fits_is_not_cut_with_adjacent_prose():
    table = _table(80)
    text = "# T\n\nIntro line one\nintro line two\n" + table + "\nafter the table\n"
    hard = estimate_text_tokens(table) + 5

    batches = _build_section_batches("", [text], max_tokens=100, hard_max_tokens=hard)

    assert _in_one_batch(batches, table)
    assert not any(batch.protected_block_cut for batch in batches)
    assert all(estimate_text_tokens(batch.source) <= hard for batch in batches)
    assert "".join(_sources(batches)) == text


def test_section_batches_long_whitespace_run_stays_within_budget():
    text = "# W\n\nstart" + " " * 20_000 + "end\n\n# X\n\nmore"

    batches = _build_section_batches("", [text, "  \n\n   "], max_tokens=300, hard_max_tokens=300)

    assert all(estimate_text_tokens(batch.source) <= 300 for batch in batches)
    assert "".join(_sources(batches)) == _joined([text, "  \n\n   "])


def test_section_batches_many_blank_lines_and_headings_are_linear():
    import time

    chunk = "## Source: viking://resources/x.md\n" + "\n" * 60_000 + "# A\n" * 30_000 + "text"
    started = time.monotonic()

    batches = _build_section_batches("", [chunk], max_tokens=8_000, hard_max_tokens=100_000)

    assert time.monotonic() - started < 5
    assert "".join(_sources(batches)) == chunk


def test_section_batches_report_first_document_heading():
    shaped = "## Source: viking://resources/a.md\n## Source: viking://x\n\nBody."
    unclosed = "## Source: viking://resources/b.md\n# B\n\n```\nopen fence"
    second = "## Source: viking://resources/c.md\n# C real\n\nBody."
    cut_fence = "```\n" + "# comment\n" * 400 + "```\n"

    assert (
        _build_section_batches("", [shaped], max_tokens=500, hard_max_tokens=500)[0].first_heading
        == "## Source: viking://x"
    )
    joined = _build_section_batches("", [unclosed, second], max_tokens=500, hard_max_tokens=500)
    assert len(joined) == 1
    assert joined[0].first_heading == "# B"
    split = _build_section_batches("", [unclosed, second], max_tokens=20, hard_max_tokens=20)
    assert [batch.first_heading for batch in split if batch.first_heading] == ["# B", "# C real"]
    fenced = _build_section_batches(
        "", ["# F\n\n" + cut_fence], max_tokens=100, hard_max_tokens=300
    )
    assert any(batch.protected_block_cut for batch in fenced)
    assert [batch.first_heading for batch in fenced] == ["# F"] + [None] * (len(fenced) - 1)


def test_section_batches_no_heading_or_blank_only_batch_around_protected_block():
    table = _table(80)
    text = "# Big table\n\n" + table + "\n\n\n\n# Next\n\nText."
    hard = estimate_text_tokens(table) + 20

    batches = _build_section_batches("", [text], max_tokens=100, hard_max_tokens=hard)

    assert all(batch.source.strip().strip("#").strip() for batch in batches)
    assert batches[0].source.startswith("# Big table\n\n|")
    assert batches[0].first_heading == "# Big table"
    assert "".join(_sources(batches)) == text


@pytest.mark.parametrize("gap", ["", "\n"])
@pytest.mark.parametrize(
    "block", [_table(80) + "\n", "```\n" + "code line\n" * 200 + "```\n"], ids=["table", "fence"]
)
def test_section_batches_source_header_stays_with_a_large_first_block(block, gap):
    header = "## Source: viking://resources/a.md\n"
    chunk = header + gap + block + "\n# Next\n\nText."

    batches = _build_section_batches("", [chunk], max_tokens=100, hard_max_tokens=4_000)

    assert batches[0].source.startswith(header + gap + block)
    assert batches[0].first_heading is None
    assert "".join(_sources(batches)) == chunk


def test_section_batches_no_batch_with_only_a_later_source_header():
    first = "## Source: viking://resources/a.md\n" + "a" * 1_150
    second = "## Source: viking://resources/b.md\n" + _table(80)

    batches = _build_section_batches("", [first, second], max_tokens=300, hard_max_tokens=4_000)

    assert _sources(batches) == [first + "\n\n", second]


@pytest.mark.parametrize("prefix", ["", "# Policy\n", "# Policy\n\n", "# Policy\n## Scope\n"])
def test_section_batches_header_does_not_cut_a_section_that_fits(prefix):
    section = prefix + "word " * 190 + "Operators must not delete records."
    assert estimate_text_tokens(section) <= 256
    header = "## Source: viking://resources/folder/a.md\n"
    assert estimate_text_tokens(header + section) > 256

    batches = _build_section_batches("", [header + section], max_tokens=256, hard_max_tokens=512)

    assert _in_one_batch(batches, section)
    assert "".join(_sources(batches)) == header + section


@pytest.mark.parametrize("gap", ["", "\n", "\n\n\n", "\r\n"])
@pytest.mark.parametrize("end", ["", "\n", "\n\n"])
@pytest.mark.parametrize(
    "headings",
    [
        "# " + "word " * 196 + "Operators must not delete archive files.",
        "# Policy\n## " + "word " * 194 + "Operators must not delete archive files.",
    ],
    ids=["one-heading", "two-headings"],
)
def test_section_batches_header_does_not_cut_headings_that_fit(headings, gap, end):
    assert estimate_text_tokens(headings) <= 256
    header = "## Source: viking://resources/doc.md\n" + gap
    assert estimate_text_tokens(header + headings) > 256

    batches = _build_section_batches(
        "", [header + headings + end], max_tokens=256, hard_max_tokens=512
    )

    assert _in_one_batch(batches, headings)
    assert "".join(_sources(batches)) == header + headings + end
    first_heading = headings.split("\n")[0][:200]
    assert [batch.first_heading for batch in batches if not batch.empty] == [first_heading]


@pytest.mark.parametrize("gap", ["\n", "\n\n\n", "\r\n", " \n\t\n"])
def test_section_batches_blank_line_after_header_does_not_cut_a_section_that_fits(gap):
    section = "# Audit\n" + "word " * 195 + "Operators must retain all signed reports."
    assert estimate_text_tokens(section) == 256
    header = "## Source: viking://resources/doc.md\n" + gap

    batches = _build_section_batches("", [header + section], max_tokens=256, hard_max_tokens=512)

    assert _in_one_batch(batches, section)
    assert "".join(_sources(batches)) == header + section
    assert [(batch.empty, batch.first_heading) for batch in batches] == [
        (True, None),
        (False, "# Audit"),
    ]


@pytest.mark.parametrize("after", ["~~~\nexample code line\n~~~", _table(3), _table(80), "\n\n\n"])
@pytest.mark.parametrize("words", [195, 196])
def test_section_batches_paragraph_that_fits_is_not_cut(after, words):
    paragraph = "word " * words + "Operators must not delete records.\n"
    assert estimate_text_tokens(paragraph) <= 256
    text = "## Source: viking://resources/a.md\n" + paragraph + after

    batches = _build_section_batches("", [text], max_tokens=256, hard_max_tokens=4_000)

    assert _in_one_batch(batches, paragraph.rstrip())
    assert "".join(_sources(batches)) == text


@pytest.mark.parametrize("end", ["", "\n", "\r\n", "\n\n\n"])
def test_section_batches_line_end_does_not_cut_a_paragraph_that_fits(end):
    paragraph = "word " * 195 + "Operators must never delete any archived records."
    assert estimate_text_tokens(paragraph) == 256
    text = "## Source: viking://resources/doc.md\n" + paragraph + end

    batches = _build_section_batches("", [text], max_tokens=256, hard_max_tokens=512)

    assert _in_one_batch(batches, paragraph)
    assert "".join(_sources(batches)) == text


@pytest.mark.parametrize(
    "lead", ["## Source: viking://resources/doc.md\n", "# A long heading here\n"]
)
def test_section_batches_text_and_its_code_stay_together_when_they_fit(lead):
    block = "word " * 178 + "Operators must retain this code:\n~~~\n" + "r" * 80 + "\n~~~\n\n"
    assert estimate_text_tokens(block) <= 256 < estimate_text_tokens(lead + block)
    text = lead + block + "Next paragraph. " * 10

    batches = _build_section_batches("", [text], max_tokens=256, hard_max_tokens=512)

    assert _in_one_batch(batches, block)
    assert "".join(_sources(batches)) == text


def test_section_batches_line_end_does_not_cut_a_table_at_the_hard_limit():
    table = _table(80)
    table += "x" * (-len(table) % 4)
    hard = estimate_text_tokens(table)

    batches = _build_section_batches("", [table + "\n"], max_tokens=256, hard_max_tokens=hard)

    assert _in_one_batch(batches, table)
    assert not any(batch.protected_block_cut for batch in batches)


def test_section_batches_heading_line_does_not_cut_its_paragraph():
    paragraph = "word " * 196 + "Operators must not delete records."
    text = "# A long heading for this policy\n" + paragraph
    assert estimate_text_tokens(paragraph) <= 256 < estimate_text_tokens(text)

    batches = _build_section_batches("", [text], max_tokens=256, hard_max_tokens=512)

    assert _in_one_batch(batches, paragraph)
    assert "".join(_sources(batches)) == text


@pytest.mark.parametrize("char", ["\f", "\v", "\x1c", "\x85", "\u2028"])
def test_section_batches_only_markdown_line_ends_end_a_line(char):
    fence = "~~~\n" + "a" * 630 + char + "~~~\n# false heading\n" + "x" * 600 + "\n~~~\n"
    chunk = "## Source: viking://resources/a.md\n" + fence + "# After\nend."

    batches = _build_section_batches("", [chunk], max_tokens=256, hard_max_tokens=512)

    assert _in_one_batch(batches, fence)
    assert [batch.first_heading for batch in batches] == [None, "# After"]
    assert _first_headings([chunk], [chunk]) == ["# After"]
    assert "".join(_sources(batches)) == chunk


@pytest.mark.parametrize("end", ["\r\n", "\r"])
def test_section_batches_other_line_ends(end):
    table = _table(80).replace("\n", end) + end
    text = "# Big" + end + end + table + end + "# Next" + end + "Text."

    batches = _build_section_batches("", [text], max_tokens=100, hard_max_tokens=4_000)

    assert [batch.first_heading for batch in batches] == ["# Big", "# Next"]
    assert _in_one_batch(batches, table)
    assert "".join(_sources(batches)) == text


def test_section_batches_heading_moves_to_the_batch_of_its_table():
    table = _table(80)
    first = "## Source: viking://resources/a.md\nfoo"
    second = "## Source: viking://resources/b.md\n" + table
    assert _sources(
        _build_section_batches("", [first, second], max_tokens=256, hard_max_tokens=4_000)
    ) == [first + "\n\n", second]

    text = "# Small\n\nfoo\n\n# Big\n\n## Part\n\n" + table
    batches = _build_section_batches("", [text], max_tokens=256, hard_max_tokens=4_000)
    assert _sources(batches) == ["# Small\n\nfoo\n\n", "# Big\n\n## Part\n\n" + table]
    assert [batch.first_heading for batch in batches] == ["# Small", "# Big"]


def test_section_batches_nearest_heading_moves_when_not_all_fit():
    second = "## Source: viking://resources/b.md\n" + _table(80)
    first = "## Source: viking://resources/a.md\nfoo\n\n# A long last heading with no text"
    hard = estimate_text_tokens(second)

    batches = _build_section_batches("", [first, second], max_tokens=256, hard_max_tokens=hard)

    assert _sources(batches) == [first + "\n\n", second]


def test_section_batches_heading_stays_when_it_does_not_fit_with_the_table():
    table = _table(80)
    hard = estimate_text_tokens(table)
    text = "# Small\n\nfoo\n\n# Big\n\n" + table

    batches = _build_section_batches("", [text], max_tokens=256, hard_max_tokens=hard)

    assert _sources(batches) == ["# Small\n\nfoo\n\n# Big\n\n", table]


def test_section_batches_adjacent_fences_are_separate_blocks():
    first = "```\n" + "a" * 696 + "\n```\n"
    second = "~~~\n" + "b" * 696 + "\n~~~\n"
    text = "# F\n\n" + first + second
    hard = 300
    assert estimate_text_tokens(first) <= hard
    assert estimate_text_tokens(second) <= hard

    batches = _build_section_batches("", [text], max_tokens=100, hard_max_tokens=hard)

    assert _in_one_batch(batches, first)
    assert _in_one_batch(batches, second)
    assert not any(batch.protected_block_cut for batch in batches)
    assert "".join(_sources(batches)) == text


def test_section_batches_caption_after_closed_fence_stays_with_table():
    code = "```\n" + "code\n" * 150 + "```\n"
    captioned = "Table 3-1: After code\n\n" + _table(10) + "\n"
    text = "# C\n\n" + code + captioned

    batches = _build_section_batches("", [text], max_tokens=200, hard_max_tokens=4_000)

    assert _in_one_batch(batches, captioned)
    assert "".join(_sources(batches)) == text


def test_section_batches_heading_does_not_force_a_paragraph_cut():
    paragraph = "p" * 1_016
    text = "# Important\n\n" + paragraph

    batches = _build_section_batches("", [text], max_tokens=256, hard_max_tokens=4_000)

    assert _in_one_batch(batches, paragraph)
    assert all(estimate_text_tokens(batch.source) <= 256 for batch in batches)
    assert "".join(_sources(batches)) == text


def test_section_batches_separator_ends_previous_batch_when_it_fits():
    first = "## Source: viking://resources/a.md\n# A\n\n" + "a" * 1_000
    second = "## Source: viking://resources/b.md\n# B\n\n" + "b" * 1_150

    batches = _build_section_batches("", [first, second], max_tokens=300, hard_max_tokens=300)

    assert _sources(batches) == [first + "\n\n", second]
    assert [batch.first_heading for batch in batches] == ["# A", "# B"]


def test_section_batches_heading_opens_the_batch_of_its_paragraph():
    filler = "f" * 1_100
    paragraph = "p" * 1_016
    text = filler + "\n\n# Important\n\n" + paragraph

    batches = _build_section_batches("", [text], max_tokens=300, hard_max_tokens=4_000)

    assert _in_one_batch(batches, "# Important\n\n" + paragraph)
    assert all(batch.source.strip().strip("#").strip() for batch in batches)
    assert "".join(_sources(batches)) == text


def test_section_batches_heading_run_over_hard_limit():
    text = "# A\n" * 1_025 + "\nBody"

    batches = _build_section_batches("", [text], max_tokens=256, hard_max_tokens=512)

    assert all(estimate_text_tokens(batch.source) <= 256 for batch in batches)
    assert "".join(_sources(batches)) == text


@pytest.mark.parametrize("hard_max_tokens", [6_000, 117_750])
def test_section_batches_ledger_document_with_heading_index(hard_max_tokens):
    """The ledger document plus an index that is one long run of headings."""
    index = "".join(
        f"### F.{number} Entry name of account {number:04d} in the sample chart\n\n"
        for number in range(1, 501)
    )
    document = FIXTURE.read_text(encoding="utf-8").rstrip("\n")
    chunk = (
        "## Source: viking://resources/ledger/ledger-entry-naming-1.0.md\n"
        f"{document}\n\n## Appendix F: Index of Entry Names\n\n{index}End of the index.\n"
    )
    assert estimate_text_tokens(index) > 6_000
    assert len(chunk) <= MAX_SOURCE_CHARS

    batches = _build_section_batches("", [chunk], max_tokens=6_000, hard_max_tokens=hard_max_tokens)

    assert all(estimate_text_tokens(batch.source) <= 6_000 for batch in batches)
    for caption in ("Table 4-1: Duties by role", "Table 6-1:", "Table 6-2:"):
        assert _in_one_batch(batches, _captioned_table(document, caption)), caption
    assert not any(batch.protected_block_cut for batch in batches)
    assert "".join(_sources(batches)) == chunk


def test_first_headings_follow_files_and_fences():
    first = "## Source: viking://resources/a.md\n# A\n\n```\n# comment\nopen fence"
    second = "## Source: viking://resources/b.md\n## Source: viking://x\n\nBody."
    joined = _joined([first, second])
    cut = joined.index("# comment")
    file_cut = joined.index("## Source: viking://resources/b.md")

    assert _first_headings([first, second], [joined]) == ["# A"]
    assert _first_headings(
        [first, second], [joined[:cut], joined[cut:file_cut], joined[file_cut:]]
    ) == ["# A", None, "## Source: viking://x"]
    assert _first_headings([], [""]) == [None]


_LONG_HEADING = "# " + "word " * 196 + "Operators must not delete archive files."


@pytest.mark.parametrize("gap", ["\n", "\n\n", "\r\n"])
@pytest.mark.parametrize("text", ["Staff must sign.", "Staff must sign. " * 100, _table(80)])
def test_section_batches_header_does_not_cut_a_heading_before_text(gap, text):
    source = "## Source: viking://resources/doc.md\n" + _LONG_HEADING + gap + text
    assert estimate_text_tokens(_LONG_HEADING) == 256

    batches = _build_section_batches("", [source], max_tokens=256, hard_max_tokens=4_000)

    assert _in_one_batch(batches, _LONG_HEADING)
    assert "".join(_sources(batches)) == source


def test_section_batches_cut_many_headings_only_between_lines():
    headings = [f"## {index}. Scope of part {index}. Records\n" for index in range(90)]
    source = "## Source: viking://resources/doc.md\n" + "".join(headings) + "Staff must sign."

    batches = _build_section_batches("", [source], max_tokens=256, hard_max_tokens=4_000)

    assert all(_in_one_batch(batches, heading) for heading in headings)
    assert all(estimate_text_tokens(batch.source) <= 256 for batch in batches)
    assert "".join(_sources(batches)) == source


@pytest.mark.parametrize(
    "divider",
    [
        "-" * 20,
        "***",
        "_ _ _",
        "=====",
        "<!-- Page 3 -->",
        "<!--\nRetention\n-->",
        "<!-- Retention\n\nschedule -->",
        "Retention\n---",
        "Retention\n=",
        "Retention\n-",
        "Two lines of\nretention text\n---",
    ],
)
@pytest.mark.parametrize("gap", ["\n", "\n\n"])
def test_section_batches_divider_does_not_separate_a_caption_from_its_table(divider, gap):
    captioned = "Table 1. Minimum retention in years" + gap + _table(28)
    assert 240 <= estimate_text_tokens(captioned) <= 256
    source = "## Source: viking://resources/doc.md\n" + divider + "\n" + captioned

    batches = _build_section_batches("", [source], max_tokens=256, hard_max_tokens=4_000)

    assert _in_one_batch(batches, captioned)
    assert "".join(_sources(batches)) == source


@pytest.mark.parametrize("before", ["", "Intro text.\n", "# Policy\n"])
def test_section_batches_page_comment_stays_with_its_table(before):
    # The PDF parser writes this comment directly before each table.
    block = "<!-- Page 3 Table 1 -->\n" + _table(27)
    assert 240 <= estimate_text_tokens(block) <= 256
    source = "## Source: viking://resources/doc.md\n" + before + block

    batches = _build_section_batches("", [source], max_tokens=256, hard_max_tokens=4_000)

    assert _in_one_batch(batches, block)
    assert "".join(_sources(batches)) == source


@pytest.mark.parametrize(
    "before,after",
    [
        ("---\n", ""),
        ("<!-- Page 3 -->\n", ""),
        ("Title\n=====\n", ""),
        ("Intro text.\n***\n", ""),
        ("", "\n***\nMore text."),
        ("", "\n<!-- Page 4 -->\nMore text."),
        ("First line.\nSecond line.\n---\n", "\n<!-- Page 4 -->"),
        ("<!--\nNote\n-->\n", "\n<!--\nNote\n-->\nMore text."),
    ],
)
def test_section_batches_divider_does_not_cut_a_paragraph_that_fits(before, after):
    paragraph = "word " * 195 + "Operators must never delete any archived records."
    assert estimate_text_tokens(paragraph) == 256
    source = "## Source: viking://resources/doc.md\n" + before + paragraph + after

    batches = _build_section_batches("", [source], max_tokens=256, hard_max_tokens=512)

    assert _in_one_batch(batches, paragraph)
    assert "".join(_sources(batches)) == source


def test_section_batches_heading_and_divider_move_with_their_paragraph():
    first = "word " * 150 + "end.\n\n"
    second = "# Policy\n---\n" + "word " * 150 + "Staff must sign."

    batches = _build_section_batches("", [first + second], max_tokens=256, hard_max_tokens=512)

    assert _sources(batches) == [first, second]


@pytest.mark.parametrize("eol", ["\n", "\r\n", "\r"])
def test_section_batches_text_without_spaces_does_not_cut_its_heading(eol):
    heading = "# Passenger safety, evacuation and reports for all operators and services. Part II"
    source = "## Source: viking://resources/doc.md" + eol + heading + eol + "安全管理" * 70

    batches = _build_section_batches("", [source], max_tokens=256, hard_max_tokens=512)

    assert _in_one_batch(batches, heading)
    assert "".join(_sources(batches)) == source


@pytest.mark.parametrize("before", ["", "\n", "***\n", "## Source: viking://resources/doc.md\n"])
@pytest.mark.parametrize("words", [193, 195])
def test_section_batches_title_that_fits_is_not_cut(before, words):
    title = "Notice. " + "word " * words + "Operators must keep signed reports."
    assert estimate_text_tokens(title) <= 256
    source = before + title + "\n---\nStaff must sign."

    batches = _build_section_batches("", [source], max_tokens=256, hard_max_tokens=512)

    assert _in_one_batch(batches, title)
    if estimate_text_tokens(title + "\n---") <= 256:
        assert _in_one_batch(batches, title + "\n---")
    assert "".join(_sources(batches)) == source


@pytest.mark.parametrize("before", ["", "\n", "## Source: viking://resources/doc.md\n"])
def test_section_batches_consecutive_headings_that_fit_stay_together(before):
    headings = "# Safety\n## " + "word " * 194 + "Operators must not delete files."
    assert 250 <= estimate_text_tokens(headings) <= 256
    source = before + headings + "\n\nStaff must sign."

    batches = _build_section_batches("", [source], max_tokens=256, hard_max_tokens=512)

    assert _in_one_batch(batches, headings)
    assert "".join(_sources(batches)) == source
