import pytest
import requests
from campuspay.exceptions import (
    InsufficientFundsError,
    MissingApiKeyError,
    NotificationFailedError,
)
from campuspay.service import PaymentService


class DummyResponse:
    def __init__(self, status_code: int = 200) -> None:
        self.status_code = status_code


def test_notification_missing_api_key_raises(monkeypatch, empty_repo):
    monkeypatch.delenv("CAMPUSPAY_API_KEY", raising=False)
    service = PaymentService(empty_repo)
    with pytest.raises(MissingApiKeyError):
        service.send_payment_notification("alice.epita", 800, "Paid")


def test_notification_success_mocked(monkeypatch, empty_repo):
    monkeypatch.setenv("CAMPUSPAY_API_KEY", "test_secret_123")
    calls = []

    def fake_post(url, headers=None, json=None, timeout=None):
        calls.append((url, headers, json, timeout))
        return DummyResponse(200)

    monkeypatch.setattr(requests, "post", fake_post)
    service = PaymentService(empty_repo)
    result = service.send_payment_notification("alice.epita", 800, "Paid")
    assert result is True
    assert len(calls) == 1
    assert calls[0][1]["Authorization"] == "Bearer test_secret_123"
    assert calls[0][3] == 5.0


def test_notification_network_failure_handled(monkeypatch, empty_repo):
    monkeypatch.setenv("CAMPUSPAY_API_KEY", "test_secret_123")

    def fake_post(*args, **kwargs):
        raise requests.exceptions.ConnectionError("Network down")

    monkeypatch.setattr(requests, "post", fake_post)
    service = PaymentService(empty_repo)
    with pytest.raises(NotificationFailedError, match="Failed to reach notification gateway"):
        service.send_payment_notification("alice.epita", 800, "Paid")


def test_pay_with_discount_success(monkeypatch, funded_repo):
    monkeypatch.setenv("CAMPUSPAY_API_KEY", "test_secret_123")
    monkeypatch.setattr(requests, "post", lambda *args, **kwargs: DummyResponse(200))
    service = PaymentService(funded_repo)
    charged = service.pay_with_discount("alice.epita", 1000, "Coffee")
    assert charged == 800
    assert funded_repo.get_wallet("alice.epita").balance_cents == 4200


def test_notification_http_error_raises(monkeypatch, empty_repo):
    monkeypatch.setenv("CAMPUSPAY_API_KEY", "test_secret_123")
    monkeypatch.setattr(requests, "post", lambda *args, **kwargs: DummyResponse(503))
    service = PaymentService(empty_repo)
    with pytest.raises(NotificationFailedError, match="HTTP error: 503"):
        service.send_payment_notification("alice.epita", 800, "Paid")


def test_pay_with_discount_insufficient_funds_raises(monkeypatch, funded_repo):
    monkeypatch.setenv("CAMPUSPAY_API_KEY", "test_secret_123")
    monkeypatch.setattr(requests, "post", lambda *args, **kwargs: DummyResponse(200))
    service = PaymentService(funded_repo)
    with pytest.raises(InsufficientFundsError):
        service.pay_with_discount("bob.epita", 5000, "Laptop")
    assert funded_repo.get_wallet("bob.epita").balance_cents == 2000
