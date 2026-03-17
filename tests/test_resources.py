from datetime import datetime

from moneyed import Money

from hledger_tools.resources import Entry, Mark, Posting


def test_entry():
    truth = """2025-01-01 Test Description ; comment comment comment\n   assets:bank:savings  $100.00\n   equity:openings  $-100.00"""

    postings: list = list()
    postings.append(
        Posting(
            account=["assets", "bank", "savings"],
            amount=Money(amount=100, currency="USD"),
            comment="",
        )
    )
    postings.append(
        Posting(
            account=["equity", "openings"],
            amount=Money(amount=-100, currency="USD"),
            comment="",
        )
    )

    entry = Entry(
        date=datetime(2025, 1, 1),
        status=Mark.UNMARKED,
        code="",
        description="Test Description",
        postings=postings,
        comment="comment comment comment",
    )

    assert entry.to_str == truth
    # print()
    # print(entry.to_str)
    # print()
