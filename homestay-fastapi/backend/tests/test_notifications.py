from tests.conftest import register_and_login


def test_message_notifies_recipient_and_read_all_clears_unread(client, auth_headers):
    bob = register_and_login(client, name="Bob", email="bob@example.com")
    bob_id = client.get("/api/auth/me", headers=bob).json()["id"]
    client.post("/api/messages", headers=auth_headers, json={"recipient_id": bob_id, "text": "hi"})

    data = client.get("/api/notifications", headers=bob).json()
    assert data["unread"] == 1
    assert data["items"][0]["type"] == "message"

    assert client.put("/api/notifications/read-all", headers=bob).status_code == 200
    assert client.get("/api/notifications", headers=bob).json()["unread"] == 0
