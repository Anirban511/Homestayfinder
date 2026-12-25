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


def test_inbox_lists_each_conversation_once_newest_first(client, auth_headers):
    bob = register_and_login(client, name="Bob", email="bob@example.com")
    cal = register_and_login(client, name="Cal", email="cal@example.com")
    ann_id, bob_id = _user_id(client, auth_headers), _user_id(client, bob)

    client.post("/api/messages", headers=bob, json={"recipient_id": ann_id, "text": "first"})
    client.post("/api/messages", headers=cal, json={"recipient_id": ann_id, "text": "from cal"})
    client.post("/api/messages", headers=auth_headers, json={"recipient_id": bob_id, "text": "reply"})

    inbox = client.get("/api/messages", headers=auth_headers).json()
    assert [(c["name"], c["last_text"]) for c in inbox] == [("Bob", "reply"), ("Cal", "from cal")]
    assert client.get("/api/messages", headers=cal).json()[0]["name"] == "Ann"


def test_contact_name_is_shown_for_hosts_and_conversation_partners_only(client, auth_headers):
    bob = register_and_login(client, name="Bob", email="bob@example.com")
    ann_id, bob_id = _user_id(client, auth_headers), _user_id(client, bob)

    # Bob has no listing and has never written to Ann, so Ann can't look him up.
    assert client.get(f"/api/messages/contacts/{bob_id}", headers=auth_headers).status_code == 404

    client.post("/api/places", headers=auth_headers,
                json={"title": "Loft", "address": "Gangtok", "price": 10})
    res = client.get(f"/api/messages/contacts/{ann_id}", headers=bob)
    assert res.json() == {"user_id": ann_id, "name": "Ann"}

    client.post("/api/messages", headers=bob, json={"recipient_id": ann_id, "text": "hi"})
    res = client.get(f"/api/messages/contacts/{bob_id}", headers=auth_headers)
    assert res.json()["name"] == "Bob"


def test_blank_message_and_message_to_self_are_rejected(client, auth_headers):
    bob = register_and_login(client, name="Bob", email="bob@example.com")
    blank = client.post("/api/messages", headers=auth_headers,
                        json={"recipient_id": _user_id(client, bob), "text": "   "})
    own = client.post("/api/messages", headers=auth_headers,
                      json={"recipient_id": _user_id(client, auth_headers), "text": "hi"})
    assert (blank.status_code, own.status_code) == (422, 422)
