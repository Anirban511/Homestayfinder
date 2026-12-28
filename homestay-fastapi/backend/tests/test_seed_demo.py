from seed_demo import seed
from tests.conftest import TestingSessionLocal


def test_sample_listings_are_searchable_and_added_only_once(client):
    db = TestingSessionLocal()
    first, second = seed(db), seed(db)
    db.close()
    assert (first, second) == (5, 0)

    found = client.get("/api/places/search", params={"q": "bangalore"}).json()
    assert len(found) == 2
    assert all(p["title"].startswith("Sample:") for p in found)
