"""Behaviour on Vercel, which sets VERCEL=1 on every deployment."""
import pytest

from app.config import settings
from tests.test_config import _run

GOOD = {"VERCEL": "1", "JWT_SECRET": "x" * 32, "DATABASE_URL": "postgresql://u:p@localhost:1/db"}


@pytest.mark.parametrize("name,value", [
    ("JWT_SECRET", ""),                        # anyone could forge a login
    ("DATABASE_URL", "sqlite:///./x.db"),      # data would vanish between requests
])
def test_unsafe_settings_stop_a_serverless_start(tmp_path, name, value):
    env = {**GOOD, name: value}
    if not value:
        env.pop(name)
        env[name] = "dev-only-secret-change-me"
    res = _run("import app.config", tmp_path, **env)
    assert res.returncode != 0
    assert name in res.stderr


def test_serverless_keeps_no_connection_pool(tmp_path):
    res = _run("from app.database import engine; print(type(engine.pool).__name__)", tmp_path, **GOOD)
    assert res.stdout.strip() == "NullPool", res.stderr


def test_each_visitor_has_their_own_limit_behind_vercel(client, monkeypatch):
    monkeypatch.setattr(settings, "RATE_LIMIT_REQUESTS", 1)
    monkeypatch.setattr(settings, "SERVERLESS", True)

    def status(ip):
        return client.get("/api/places", headers={"x-forwarded-for": ip}).status_code

    assert [status("1.1.1.1"), status("2.2.2.2"), status("1.1.1.1")] == [200, 200, 429]
