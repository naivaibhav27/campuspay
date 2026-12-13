import pytest
from campuspay.exceptions import InvalidProfileError, NegativeBalanceError
from campuspay.wallet import Wallet, calculate_discount


def test_wallet_creation_valid():
    w_default = Wallet("alice.epita", 1500)
    assert w_default.student_id == "alice.epita"
    assert w_default.balance_cents == 1500
    assert w_default.profile == "standard"

    w_boursier = Wallet("bob.epita", 2500, "boursier")
    assert w_boursier.profile == "boursier"


def test_wallet_creation_negative_balance_raises():
    with pytest.raises(NegativeBalanceError):
        Wallet("alice.epita", -1)


def test_wallet_creation_invalid_profile_raises():
    with pytest.raises(InvalidProfileError):
        Wallet("alice.epita", 1000, "vip")


@pytest.mark.parametrize(
    "amount_cents,profile,expected_discount",
    [
        (1000, "boursier", 200),
        (1555, "boursier", 311),
        (1000, "standard", 0),
        (0, "boursier", 0),
        (0, "standard", 0),
    ],
)
def test_calculate_discount_valid(amount_cents, profile, expected_discount):
    assert calculate_discount(amount_cents, profile) == expected_discount


def test_calculate_discount_negative_amount_raises():
    with pytest.raises(ValueError, match="negative"):
        calculate_discount(-100, "standard")


def test_calculate_discount_invalid_profile_raises():
    with pytest.raises(InvalidProfileError):
        calculate_discount(1000, "unknown")
