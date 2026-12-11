import uuid


def test_uuid_generation_is_deterministic_via_monkeypatch(monkeypatch):
    fixed = uuid.UUID("12345678-1234-5678-1234-567812345678")
    monkeypatch.setattr(uuid, "uuid4", lambda: fixed)

    assert uuid.uuid4() == fixed
