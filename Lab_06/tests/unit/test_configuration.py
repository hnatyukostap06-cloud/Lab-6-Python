from shop.services import get_payment_mode


def test_payment_mode_from_environment(monkeypatch):
    monkeypatch.setenv("PAYMENT_MODE", "test")
    assert get_payment_mode() == "test"


def test_default_payment_mode(monkeypatch):
    monkeypatch.delenv("PAYMENT_MODE", raising=False)
    assert get_payment_mode() == "sandbox"
