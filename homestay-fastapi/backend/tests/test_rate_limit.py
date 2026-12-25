from app.config import settings


def test_requests_over_the_limit_get_429(client, monkeypatch):
    monkeypatch.setattr(settings, "RATE_LIMIT_REQUESTS", 3)
    codes = [client.get("/api/places").status_code for _ in range(4)]
    assert codes == [200, 200, 200, 429]
    # The health check must stay reachable for the platform's monitoring.
    assert client.get("/api/health").status_code == 200
