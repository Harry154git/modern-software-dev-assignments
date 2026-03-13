def test_create_and_complete_action_item(client):
    payload = {"description": "Ship it"}
    r = client.post("/action-items/", json=payload)
    assert r.status_code == 201, r.text
    item = r.json()
    assert item["ok"] is True
    assert item["data"]["completed"] is False
    assert item["data"]["description"] == "Ship it"

    r = client.put(f"/action-items/{item['data']['id']}/complete")
    assert r.status_code == 200
    done = r.json()
    assert done["ok"] is True
    assert done["data"]["completed"] is True

    r = client.get("/action-items/")
    assert r.status_code == 200
    items = r.json()
    assert items["ok"] is True
    items = r.json()
    assert len(items["data"]["items"]) == 1
