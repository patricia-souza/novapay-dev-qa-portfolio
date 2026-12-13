"""NovaPay's first tests. They run without AWS: the app uses an in-memory database (MemoryStore).

Run them from the repo folder:  python3 -m pytest app/tests
Rule of the house: every amount of money is a whole number of cents (1059 = $10.59).
"""
import pytest

import novapay_api
from novapay_api import ApiError, NovaPay
from store import MemoryStore

TEST_CARD = "4242 4242 4242 4242"


def buy(*item_ids, card=TEST_CARD):
    """Buys one of each item id with a fresh in-memory NovaPay. Returns (app, payment, receipt)."""
    app = NovaPay(store=MemoryStore())
    payment, receipt = app.create_payment({"items": [{"id": i, "qty": 1} for i in item_ids],
                                           "card_number": card})
    return app, payment, receipt


def test_health():
    status, body = novapay_api.handle("GET", "/api/health", "", {}, {})
    assert status == 200
    assert body["ok"] is True
    assert body["service"] == "novapay-api"


def test_declined_card():
    with pytest.raises(ApiError) as err:
        buy("espresso", card="4000 0000 0000 0002")
    assert err.value.status == 402
    assert err.value.code == "card_declined"


def test_receipt_created():
    app, payment, receipt = buy("espresso")
    assert receipt["payment_id"] == payment["id"]
    assert app.get_receipt(receipt["id"])["payment_id"] == payment["id"]
    assert receipt["id"] in app.store.receipts


def test_fee_is_whole_cents():
    _, payment, _ = buy("oat-latte")
    for field in ("amount_cents", "fee_cents", "net_cents"):
        assert isinstance(payment[field], int), field
    assert payment["net_cents"] == payment["amount_cents"] - payment["fee_cents"]


def test_espresso_is_300_cents():
    _, payment, _ = buy("espresso")
    assert payment["amount_cents"] == 300


@pytest.mark.parametrize("item_ids, expected_cents", [
    # Oat Milk Latte 485 + Blueberry Muffin 355 + Chocolate Chip Cookie 219: the cart totals 1059 cents
    (("oat-latte", "blueberry-muffin", "choc-cookie"), 1059),
    # Oat Milk Latte "4.85" alone: 485 cents
    (("oat-latte",), 485),
    # Chai Latte 425 + Blueberry Muffin 355: the cart totals 780 cents
    (("chai", "blueberry-muffin"), 780),
])
def test_cart_total_is_exact_in_cents(item_ids, expected_cents):
    app, payment, _ = buy(*item_ids)
    stored = app.store.get("payments", payment["id"])
    assert payment["amount_cents"] == expected_cents
    assert stored["amount_cents"] == expected_cents
