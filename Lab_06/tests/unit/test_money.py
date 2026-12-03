import pytest

from shop.value_objects import Money


def test_money_creation():
    money = Money(100, "UAH")
    assert money.amount == 100
    assert money.currency == "UAH"


def test_negative_money_rejected():
    with pytest.raises(ValueError, match="negative"):
        Money(-1)


@pytest.mark.parametrize("amount", [float("inf"), float("-inf"), float("nan")])
def test_non_finite_money_rejected(amount):
    with pytest.raises(ValueError, match="finite"):
        Money(amount)


@pytest.mark.parametrize("amount", [0, 0.01, 100, 9999.99])
def test_valid_money_amounts(amount):
    assert Money(amount).amount == pytest.approx(amount)


def test_money_addition_preserves_currency():
    assert Money(100) + Money(50) == Money(150)


def test_money_addition_rejects_currency_mismatch():
    with pytest.raises(ValueError, match="Currency mismatch"):
        Money(10, "UAH") + Money(2, "USD")


def test_empty_currency_rejected():
    with pytest.raises(ValueError, match="empty"):
        Money(1, "")
