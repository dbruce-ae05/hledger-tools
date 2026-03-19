from datetime import datetime
from decimal import Decimal
from pathlib import Path

from moneyed import Money

from hledger_tools.resources import Entry, Loan, Mark, Payment, Posting

INTEREST = Decimal(0.08)
TERM = 360

CASH = ["assets", "cash"]
EXPENSE = ["expenses", "interest"]
LIABILITY = ["liability", "loan"]


def get_loan_truth_payments(path: Path) -> list[Payment]:
    lines = path.read_text().split("\n")

    payments: list[Payment] = list()
    for line in lines:
        if not line:
            continue
        if line[0] == "P":
            continue

        data = line.split(",")

        payments.append(
            Payment(
                beginning_principal=Money(data[1], "USD"),
                term=datetime.strptime(data[0], "%Y-%m-%d").date(),
                interest=Money(data[6], "USD"),
                principal=Money(data[5], "USD"),
                ending_principal=Money(data[7], "USD"),
            )
        )

    return payments


def get_early_payments(path: Path) -> list[Entry]:
    lines = path.read_text().split("\n")

    entries: list[Entry] = list()
    for line in lines:
        if not line:
            continue

        if line[0] == "P":
            continue

        data = line.split(",")
        if not data[3]:
            continue

        entries.append(
            Entry(
                edate=datetime.strptime(data[0], "%Y-%m-%d").date(),
                status=Mark.UNMARKED,
                code="",
                description="Early Payment",
                postings=[
                    Posting(account=CASH, amount=Money(data[3], "USD"), comment=""),
                    Posting(account=LIABILITY, amount=None, comment=""),
                ],
            )
        )

    return entries


def get_loan(first: Payment, months: int) -> Loan:
    return Loan(
        name="Test Loan",
        begin=first.term,
        term_months=TERM,
        annual_interest=INTEREST,
        principal=first.beginning_principal,
    )


def test_loan():
    path = Path(__file__).parent.joinpath("loan_test_data.csv")
    truth_payments = get_loan_truth_payments(path)
    loan = get_loan(truth_payments[0], len(truth_payments))

    # entries = loan.get_entries(cash=CASH, expense=EXPENSE, liability=LIABILITY)
    # entries = [entry.to_str for entry in entries]
    # Path(__file__).parent.joinpath("loan_test_data.journal").write_text("\n\n".join(entries))

    for payment, truth in zip(loan.payment_schedule(), truth_payments):
        assert payment == truth


def test_loan_early_payments():
    path_early = Path(__file__).parent.joinpath("loan_test_data_early.csv")
    truth_payments = get_loan_truth_payments(path_early)
    early_entries = get_early_payments(path_early)
    loan = get_loan(truth_payments[0], len(truth_payments))
    loan.early_payments = early_entries

    entries = loan.get_entries(cash=CASH, expense=EXPENSE, liability=LIABILITY)
    entries = [entry.to_str for entry in entries]
    entries.extend([entry.to_str for entry in early_entries])

    Path(__file__).parent.joinpath("loan_test_data_early.journal").write_text("\n\n".join(entries))

    for payment, truth in zip(loan.payment_schedule(), truth_payments):
        assert payment == truth
