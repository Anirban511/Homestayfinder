from tests.conftest import register_and_login


def _user_id(client, headers):
    return client.get("/api/auth/me", headers=headers).json()["id"]


def test_thread_is_visible_to_both_participants_only(client, auth_headers):
    bob = register_and_login(client, name="Bob", email="bob@example.com")
    eve = register_and_login(client, name="Eve", email="eve@example.com")
    ann_id, bob_id = _user_id(client, auth_headers), _user_id(client, bob)

    res = client.post("/api/messages", headers=auth_headers,
                      json={"recipient_id": bob_id, "text": "Is it free in July?"})
    assert res.status_code == 201
    client.post("/api/messages", headers=bob, json={"recipient_id": ann_id, "text": "Yes"})

    thread = client.get(f"/api/messages/{ann_id}", headers=bob).json()
    assert [m["text"] for m in thread] == ["Is it free in July?", "Yes"]
    assert client.get(f"/api/messages/{ann_id}", headers=eve).json() == []


def test_message_to_unknown_user_is_rejected(client, auth_headers):
    res = client.post("/api/messages", headers=auth_headers,
                      json={"recipient_id": 999, "text": "hello"})
    assert res.status_code == 404


def test_message_about_unknown_place_is_rejected(client, auth_headers):
    bob = register_and_login(client, name="Bob", email="bob@example.com")
    res = client.post("/api/messages", headers=auth_headers, json={
        "recipient_id": _user_id(client, bob), "text": "hi", "place_id": 999,
    })
    assert res.status_code == 404
