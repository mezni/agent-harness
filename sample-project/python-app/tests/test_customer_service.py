from app.services.customer_service import (
    get_customer,
    get_customer_balance,
)


def test_get_existing_customer():
    customer = get_customer(1)

    assert customer is not None
    assert customer["name"] == "Alice Smith"


def test_get_non_existing_customer():
    customer = get_customer(999)

    assert customer is None


def test_get_customer_balance():
    balance = get_customer_balance(1)

    assert balance == 5000.00


def test_get_balance_for_non_existing_customer():
    balance = get_customer_balance(999)

    assert balance is None
