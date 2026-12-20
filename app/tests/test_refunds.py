"""Refund tests for issue #112: partial refunds, never more than was paid, a double click is one refund.

Every test starts from a NEW payment of 1059 cents (latte 485 + muffin 355 + cookie 219).
Rule of the house: every amount of money is a whole number of cents, compared with ==.
"""
import threading
import time

import pytest

from novapay_api import ApiError, NovaPay
from store import MemoryStore
from test_payments import TEST_CARD


def pay_1059(store):
    """Pays the classic 1059-cent cart with a fresh NovaPay on the given store. Returns (app, payment)."""
    app = NovaPay(store=store)
    payment, _ = app.create_payment({"items": [{"id": i, "qty": 1}
                                               for i in ("oat-latte", "blueberry-muffin", "choc-cookie")],
                                     "card_number": TEST_CARD})
    assert payment["amount_cents"] == 1059
    return app, payment


class SlowStore(MemoryStore):
    """A MemoryStore that pauses after each read, so two requests read the same old payment."""

    def get(self, table, key):
        value = super().get(table, key)
        time.sleep(0.03)
        return value

    def recent(self, table, days=7):
        value = super().recent(table, days)
        time.sleep(0.03)
        return value


def run_together(*calls):
    """Runs the calls in threads released at the same moment. Returns each result or the exception raised."""
    barrier = threading.Barrier(len(calls), timeout=5)
    results = [None] * len(calls)

    def worker(i, call):
        try:
            barrier.wait()
            results[i] = call()
        except Exception as e:
            results[i] = e

    threads = [threading.Thread(target=worker, args=(i, c), daemon=True) for i, c in enumerate(calls)]
    for t in threads:
        t.start()
    for t in threads:
        t.join(timeout=10)
    assert not any(t.is_alive() for t in threads), "a refund call never finished"
    return results


def saved_refunds(app, pid):
    return [r for r in app.store.data["refunds"].values() if r["payment_id"] == pid]


def test_partial_refund_leaves_the_rest():
    app, payment = pay_1059(MemoryStore())
    pid = payment["id"]
    refund = app.create_refund({"payment_id": pid, "amount_cents": 300, "request_id": "req_partial_300"})
    assert refund["amount_cents"] == 300
    stored = app.store.get("payments", pid)
    assert stored["refunded_cents"] == 300
    assert stored["amount_cents"] - stored["refunded_cents"] == 759


def test_refund_bigger_than_what_is_left_is_refused():
    app, payment = pay_1059(MemoryStore())
    pid = payment["id"]
    app.create_refund({"payment_id": pid, "amount_cents": 300, "request_id": "req_first_300"})
    # 759 left, 800 asked
    with pytest.raises(ApiError) as err:
        app.create_refund({"payment_id": pid, "amount_cents": 800, "request_id": "req_then_800"})
    assert 400 <= err.value.status < 500
    assert app.store.get("payments", pid)["refunded_cents"] == 300
    assert [r["amount_cents"] for r in saved_refunds(app, pid)] == [300]


def test_double_click_at_the_same_moment_is_one_refund():
    app, payment = pay_1059(SlowStore())
    pid = payment["id"]
    body = {"payment_id": pid, "amount_cents": 300, "request_id": "req_double_click_300"}
    run_together(lambda: app.create_refund(body), lambda: app.create_refund(body))
    assert [r["amount_cents"] for r in saved_refunds(app, pid)] == [300]
    assert app.store.get("payments", pid)["refunded_cents"] == 300


def test_two_different_refunds_together_never_exceed_what_was_paid():
    app, payment = pay_1059(SlowStore())
    pid = payment["id"]
    results = run_together(
        lambda: app.create_refund({"payment_id": pid, "amount_cents": 600, "request_id": "req_600_a"}),
        lambda: app.create_refund({"payment_id": pid, "amount_cents": 600, "request_id": "req_600_b"}),
    )
    errors = [r for r in results if isinstance(r, ApiError)]
    successes = [r for r in results if not isinstance(r, Exception)]
    assert len(successes) == 1 and len(errors) == 1, results
    assert app.store.get("payments", pid)["refunded_cents"] == 600
    assert sum(r["amount_cents"] for r in saved_refunds(app, pid)) == 600
