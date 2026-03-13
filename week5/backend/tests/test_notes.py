def test_create_and_list_notes(client):
    payload = {"title": "Test", "content": "Hello world"}

    r = client.post("/notes/", json=payload)
    assert r.status_code == 201
    data = r.json()
    assert data["ok"] is True
    assert data["data"]["title"] == "Test"

    r = client.get("/notes/")
    assert r.status_code == 200
    items = r.json()
    assert items["ok"] is True
    assert len(items["data"]["items"]) >= 1

    r = client.get("/notes/search/")
    assert r.status_code == 200

    r = client.get("/notes/search/", params={"q": "Hello"})
    assert r.status_code == 200
    items = r.json()
    assert items["ok"] is True
    assert len(items["data"]["items"]) >= 1