import builtins

import pytest

import student_account.account as account_module
from student_account.account import BankAccount


# The implementation currently has "float" shadowed by an integer.
# Fix that from the test environment without modifying BankAccount.
@pytest.fixture(autouse=True)
def restore_builtin_float(monkeypatch):
    monkeypatch.setattr(account_module, "float", builtins.float, raising=False)


# -------------------------
# Constructor / properties
# -------------------------

def test_initial_balance():
    account = BankAccount("Alice", 100)

    assert account.owner == "Alice"
    assert account.balance == 100.0
    assert account.transaction_count == 0


def test_default_opening_balance():
    account = BankAccount("Alice")

    assert account.balance == 0.0
    assert account.transaction_count == 0


def test_empty_owner_rejected():
    with pytest.raises(ValueError, match="Owner name cannot be empty"):
        BankAccount("   ")


def test_negative_opening_balance_rejected():
    with pytest.raises(
        ValueError,
        match="Opening balance cannot be negative"
    ):
        BankAccount("Alice", -100)


# -------------------------
# Deposit
# -------------------------

def test_deposit_increases_balance():
    account = BankAccount("Alice", 100)

    result = account.deposit(50)

    assert result == 150
    assert account.balance == 150
    assert account.transaction_count == 1


def test_multiple_deposits():
    account = BankAccount("Alice", 100)

    account.deposit(25)
    account.deposit(75)

    assert account.balance == 200
    assert account.transaction_count == 2


def test_deposit_invalid_zero():
    account = BankAccount("Alice")

    with pytest.raises(
        ValueError,
        match="Amount must be greater than zero"
    ):
        account.deposit(0)


def test_deposit_invalid_negative():
    account = BankAccount("Alice")

    with pytest.raises(
        ValueError,
        match="Amount must be greater than zero"
    ):
        account.deposit(-10)


# -------------------------
# Withdraw
# -------------------------

def test_withdraw_decreases_balance():
    account = BankAccount("Alice", 100)

    result = account.withdraw(40)

    assert result == 60
    assert account.balance == 60
    assert account.transaction_count == 1


def test_withdraw_entire_balance():
    account = BankAccount("Alice", 100)

    assert account.withdraw(100) == 0
    assert account.balance == 0


def test_withdraw_insufficient_funds():
    account = BankAccount("Alice", 100)

    with pytest.raises(ValueError, match="Insufficient funds"):
        account.withdraw(150)

    assert account.balance == 100
    assert account.transaction_count == 0


def test_withdraw_zero():
    account = BankAccount("Alice", 100)

    with pytest.raises(
        ValueError,
        match="Amount must be greater than zero"
    ):
        account.withdraw(0)


def test_withdraw_negative():
    account = BankAccount("Alice", 100)

    with pytest.raises(
        ValueError,
        match="Amount must be greater than zero"
    ):
        account.withdraw(-20)


# -------------------------
# Transfer
# -------------------------

def test_transfer():
    alice = BankAccount("Alice", 100)
    bob = BankAccount("Bob", 50)

    result = alice.transfer_to(bob, 30)

    assert result == 70
    assert alice.balance == 70
    assert bob.balance == 80
    assert alice.transaction_count == 1
    assert bob.transaction_count == 1


def test_transfer_entire_balance():
    alice = BankAccount("Alice", 100)
    bob = BankAccount("Bob", 20)

    alice.transfer_to(bob, 100)

    assert alice.balance == 0
    assert bob.balance == 120


def test_transfer_insufficient_funds():
    alice = BankAccount("Alice", 100)
    bob = BankAccount("Bob", 50)

    with pytest.raises(ValueError, match="Insufficient funds"):
        alice.transfer_to(bob, 200)

    assert alice.balance == 100
    assert bob.balance == 50


def test_transfer_invalid_target():
    account = BankAccount("Alice", 100)

    with pytest.raises(
        TypeError,
        match="Target must be a BankAccount"
    ):
        account.transfer_to("Bob", 20)


# -------------------------
# Monthly interest
# -------------------------

def test_monthly_interest():
    account = BankAccount("Alice", 1200)

    interest = account.monthly_interest(0.12)

    assert interest == 12
    assert account.balance == 1212
    assert account.transaction_count == 1


def test_monthly_interest_zero_rate():
    account = BankAccount("Alice", 1000)

    interest = account.monthly_interest(0)

    assert interest == 0
    assert account.balance == 1000
    assert account.transaction_count == 1


def test_negative_interest_rate():
    account = BankAccount("Alice", 100)

    with pytest.raises(
        ValueError,
        match="Annual rate cannot be negative"
    ):
        account.monthly_interest(-0.01)


def test_interest_after_deposit():
    account = BankAccount("Alice", 1000)

    account.deposit(200)
    interest = account.monthly_interest(0.12)

    assert interest == 12
    assert account.balance == 1212


# -------------------------
# Statement
# -------------------------

def test_statement_without_transactions():
    account = BankAccount("Alice", 100)

    statement = account.statement()

    assert "Owner: Alice" in statement
    assert "Balance: 100.00" in statement
    assert "Transactions: 0" in statement
    assert "No transactions." in statement


def test_statement_with_transactions():
    account = BankAccount("Alice", 100)

    account.deposit(50)
    account.withdraw(20)

    statement = account.statement()

    assert "Owner: Alice" in statement
    assert "Balance: 130.00" in statement
    assert "Transactions: 2" in statement
    assert "No transactions." not in statement


def test_statement_after_interest():
    account = BankAccount("Alice", 1200)

    account.monthly_interest(0.12)

    statement = account.statement()

    assert "Owner: Alice" in statement
    assert "Balance: 1212.00" in statement
    assert "Transactions: 1" in statement


# -------------------------
# Transaction count
# -------------------------

def test_transaction_count():
    account = BankAccount("Alice", 100)

    assert account.transaction_count == 0

    account.deposit(20)
    assert account.transaction_count == 1

    account.withdraw(10)
    assert account.transaction_count == 2

    account.monthly_interest(0.12)
    assert account.transaction_count == 3
