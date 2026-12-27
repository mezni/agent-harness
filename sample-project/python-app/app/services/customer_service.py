from typing import Any


CUSTOMERS = [
    {
        "id": 1,
        "name": "Alice Smith",
        "email": "alice@example.com",
        "account_balance": 5000.00,
    },
    {
        "id": 2,
        "name": "Bob Jones",
        "email": "bob@example.com",
        "account_balance": 2500.00,
    },
]


def get_customer(customer_id: int) -> dict[str, Any] | None:
    """Retrieve a customer by ID."""
    for customer in CUSTOMERS:
        if customer["id"] == customer_id:
            return customer

    return None


def get_customer_balance(customer_id: int) -> float | None:
    """Retrieve a customer's account balance."""
    customer = get_customer(customer_id)

    if customer is None:
        return None

    return customer["account_balance"]
