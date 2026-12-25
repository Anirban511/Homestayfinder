"""Real-mode payment path. Stripe's network API is the only thing faked."""
from types import SimpleNamespace

import pytest
import stripe

from app.config import settings
from app.services.payment_service import PaymentService


@pytest.fixture
def service(monkeypatch):
    monkeypatch.setattr(settings, "PAYMENT_MODE", "real")
    monkeypatch.setattr(settings, "STRIPE_SECRET_KEY", "sk_test_fake")
    return PaymentService()


def test_create_intent_sends_cents_and_booking_id(service, monkeypatch):
    sent = {}

    def fake_create(**kwargs):
        sent.update(kwargs)
        return SimpleNamespace(id="pi_1", client_secret="pi_1_secret")

    monkeypatch.setattr(stripe.PaymentIntent, "create", fake_create)
    result = service.create_intent(19.99, booking_id=7)
    assert sent == {"amount": 1999, "currency": "usd", "metadata": {"booking_id": "7"}}
    assert result == {"provider_ref": "pi_1", "client_secret": "pi_1_secret", "mode": "real"}


@pytest.mark.parametrize("status,expected", [("succeeded", True), ("requires_payment_method", False)])
def test_confirm_follows_stripe_status(service, monkeypatch, status, expected):
    monkeypatch.setattr(stripe.PaymentIntent, "retrieve",
                        lambda ref: SimpleNamespace(status=status))
    assert service.confirm("pi_1") is expected
