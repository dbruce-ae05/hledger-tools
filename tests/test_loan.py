from datetime import date
from decimal import Decimal
from pathlib import Path

from moneyed import Money

from hledger_tools.resources import Loan, Payment, add_month


def test_loan():
    current = date(2025, 1, 1)
    loan = Loan(
        name="Test Loan",
        begin=current,
        term_months=120,
        annual_interest=Decimal(0.05),
        principal=Money(100000, "USD"),
    )

    loan_truth = Path("tests/loan_test_data.csv").read_text().split("\n")[1:]

    beggining_principal = Money(100000, "USD")

    for item, loan_payment in zip(loan_truth, loan.payment_schedule().values()):
        truth_line = item.replace('"', "").split(",")
        ending_principal = Money(truth_line[3].replace("$", ""), "USD")
        interest = Money(truth_line[1].replace("$", ""), "USD")
        principal = Money(truth_line[2].replace("$", ""), "USD")

        truth_pmt = Payment(
            beginning_principal=beggining_principal,
            term=current,
            interest=interest,
            principal=principal,
            ending_principal=ending_principal,
        )
        beggining_principal = ending_principal
        current = add_month(current)

        # print(f"truth: {truth_pmt}\ntest:  {loan_payment}\n")
        # assert truth_pmt.beginning_principal == loan_payment.beginning_principal
        assert truth_pmt == loan_payment
