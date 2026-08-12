import pytest

from student_account.account import BankAccount


def test_create_account():
    account = BankAccount("Alice", 100)
    assert account.balance == 100
    assert account.transaction_count == 0


def test_deposit():
    account = BankAccount("Alice", 100)

    assert account.deposit(50) == 150
    assert account.balance == 150
    assert account.transaction_count == 1


def test_withdraw():
    account = BankAccount("Alice", 100)

    assert account.withdraw(40) == 60
    assert account.balance == 60


def test_withdraw_insufficient_funds():
    account = BankAccount("Alice", 100)

    with pytest.raises(ValueError, match="Insufficient funds"):
        account.withdraw(150)


def test_invalid_deposit():
    account = BankAccount("Alice", 100)

    with pytest.raises(ValueError, match="greater than zero"):
        account.deposit(0)


def test_invalid_withdraw():
    account = BankAccount("Alice", 100)

    with pytest.raises(ValueError, match="greater than zero"):
        account.withdraw(-10)


def test_transfer():
    account1 = BankAccount("Alice", 100)
    account2 = BankAccount("Bob", 50)

    account1.transfer_to(account2, 30)

    assert account1.balance == 70
    assert account2.balance == 80


def test_invalid_transfer_target():
    account = BankAccount("Alice", 100)

    with pytest.raises(TypeError, match="BankAccount"):
        account.transfer_to("not an account", 10)


def test_monthly_interest():
    account = BankAccount("Alice", 1200)

    interest = account.monthly_interest(0.12)

    assert interest == 12
    assert account.balance == 1212


def test_negative_interest_rate():
    account = BankAccount("Alice", 100)

    with pytest.raises(ValueError, match="cannot be negative"):
        account.monthly_interest(-0.1)


def test_statement():
    account = BankAccount("Alice", 100)

    statement = account.statement()

    assert "Owner: Alice" in statement
    assert "Balance: 100.00" in statement
    assert "No transactions." in statement


def test_empty_owner():
    with pytest.raises(ValueError, match="cannot be empty"):
        BankAccount("")


def test_negative_opening_balance():
    with pytest.raises(ValueError, match="cannot be negative"):
        BankAccount("Alice", -100)