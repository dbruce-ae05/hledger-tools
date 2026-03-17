from datetime import datetime
from pathlib import Path

from moneyed import Money

from hledger_tools.resources import Entry, Mark, Posting, parse_journal, parse_posting_line


def test_entry():
    truth = """2025-01-01 Test Description ; comment comment comment\n  assets:bank:savings  $100.01\n  equity:openings  $-100.01"""

    postings: list = list()
    postings.append(
        Posting(
            account=["assets", "bank", "savings"],
            amount=Money(amount=100.01, currency="USD"),
            comment="",
        )
    )
    postings.append(
        Posting(
            account=["equity", "openings"],
            amount=Money(amount=-100.01, currency="USD"),
            comment="",
        )
    )

    entry = Entry(
        edate=datetime(2025, 1, 1),
        status=Mark.UNMARKED,
        code="",
        description="Test Description",
        postings=postings,
        comment="comment comment comment",
    )

    assert entry.to_str == truth


def test_parse_posting_line():
    test_data = [
        ("  assets:cash  $100", Posting(account=["assets", "cash"], amount=Money(100, "USD"), comment="")),
        ("  assets:cash  $-100", Posting(account=["assets", "cash"], amount=Money(-100, "USD"), comment="")),
        (
            "  assets:cash  $-100; comment",
            Posting(account=["assets", "cash"], amount=Money(-100, "USD"), comment="comment"),
        ),
        (
            "  assets:cash  -100 USD; comment",
            Posting(account=["assets", "cash"], amount=Money(-100, "USD"), comment="comment"),
        ),
        ("  assets:cash  -100 USD", Posting(account=["assets", "cash"], amount=Money(-100, "USD"), comment="")),
    ]

    for test, truth in test_data:
        assert parse_posting_line(test) == truth


def test_parse_journal():
    path_test = Path(__file__).parent.joinpath("./test_entries.journal")
    path_test_truth = Path(__file__).parent.joinpath("./test_entries_truth.journal")

    entries = parse_journal(path_test)

    results: list = list()
    for entry in entries:
        results.append(entry.to_str)

    result = "\n\n".join(results) + "\n"

    path_test_truth_check = Path(__file__).parent.joinpath("./test_entries_check.journal")

    path_test_truth_check.write_text(result)

    assert result.strip() == path_test_truth.read_text().strip()
