def test_create_complete_list_and_patch_action_item(client):
    payload = {"description": "Ship it"}
    r = client.post("/action-items/", json=payload)
    assert r.status_code == 201, r.text
    item = r.json()
    assert item["completed"] is False
    assert "created_at" in item and "updated_at" in item

    r = client.put(f"/action-items/{item['id']}/complete")
    assert r.status_code == 200
    done = r.json()
    assert done["completed"] is True

    r = client.get("/action-items/", params={"completed": True, "limit": 5, "sort": "-created_at"})
    assert r.status_code == 200
    items = r.json()
    assert len(items) >= 1

    r = client.patch(f"/action-items/{item['id']}", json={"description": "Updated"})
    assert r.status_code == 200
    patched = r.json()
    assert patched["description"] == "Updated"


def test_get_action_item(client):
    r = client.post("/action-items/", json={"description": "Read me"})
    item_id = r.json()["id"]

    r = client.get(f"/action-items/{item_id}")
    assert r.status_code == 200
    assert r.json()["description"] == "Read me"


def test_get_action_item_not_found(client):
    r = client.get("/action-items/9999")
    assert r.status_code == 404


def test_delete_action_item(client):
    r = client.post("/action-items/", json={"description": "To delete"})
    item_id = r.json()["id"]

    r = client.delete(f"/action-items/{item_id}")
    assert r.status_code == 204

    r = client.get(f"/action-items/{item_id}")
    assert r.status_code == 404


def test_delete_action_item_not_found(client):
    r = client.delete("/action-items/9999")
    assert r.status_code == 404


def test_complete_action_item_not_found(client):
    r = client.put("/action-items/9999/complete")
    assert r.status_code == 404


def test_patch_action_item_not_found(client):
    r = client.patch("/action-items/9999", json={"description": "Nope"})
    assert r.status_code == 404


def test_create_action_item_empty_description(client):
    r = client.post("/action-items/", json={"description": ""})
    assert r.status_code == 422


def test_patch_action_item_empty_description(client):
    r = client.post("/action-items/", json={"description": "Valid"})
    item_id = r.json()["id"]
    r = client.patch(f"/action-items/{item_id}", json={"description": ""})
    assert r.status_code == 422


def test_list_action_items_invalid_sort(client):
    r = client.get("/action-items/", params={"sort": "nonexistent"})
    assert r.status_code == 400


def test_list_action_items_negative_skip(client):
    r = client.get("/action-items/", params={"skip": -1})
    assert r.status_code == 422


def test_list_action_items_zero_limit(client):
    r = client.get("/action-items/", params={"limit": 0})
    assert r.status_code == 422


def test_put_action_item(client):
    r = client.post("/action-items/", json={"description": "Original"})
    item_id = r.json()["id"]

    r = client.put(
        f"/action-items/{item_id}",
        json={"description": "Replaced", "completed": True},
    )
    assert r.status_code == 200
    data = r.json()
    assert data["description"] == "Replaced"
    assert data["completed"] is True


def test_put_action_item_not_found(client):
    r = client.put("/action-items/9999", json={"description": "X", "completed": False})
    assert r.status_code == 404


def test_put_action_item_missing_field(client):
    r = client.post("/action-items/", json={"description": "A"})
    item_id = r.json()["id"]
    # PUT requires both description and completed
    r = client.put(f"/action-items/{item_id}", json={"description": "Only desc"})
    assert r.status_code == 422


def test_create_action_item_missing_description(client):
    r = client.post("/action-items/", json={})
    assert r.status_code == 422


def test_create_action_item_whitespace_description(client):
    r = client.post("/action-items/", json={"description": "   "})
    # After stripping, description is empty -> validation error
    assert r.status_code == 422


def test_create_action_item_description_too_long(client):
    r = client.post("/action-items/", json={"description": "a" * 501})
    assert r.status_code == 422


def test_create_action_item_with_note_id(client):
    r = client.post("/notes/", json={"title": "Parent", "content": "body"})
    note_id = r.json()["id"]

    r = client.post("/action-items/", json={"description": "Linked task", "note_id": note_id})
    assert r.status_code == 201
    item = r.json()
    assert item["note_id"] == note_id


def test_create_action_item_without_note_id(client):
    r = client.post("/action-items/", json={"description": "Standalone task"})
    assert r.status_code == 201
    assert r.json()["note_id"] is None


def test_put_action_item_updates_note_id(client):
    r = client.post("/notes/", json={"title": "N", "content": "C"})
    note_id = r.json()["id"]

    r = client.post("/action-items/", json={"description": "Task"})
    item_id = r.json()["id"]

    r = client.put(
        f"/action-items/{item_id}",
        json={"description": "Task", "completed": False, "note_id": note_id},
    )
    assert r.status_code == 200
    assert r.json()["note_id"] == note_id


def test_patch_action_item_updates_note_id(client):
    r = client.post("/notes/", json={"title": "N", "content": "C"})
    note_id = r.json()["id"]

    r = client.post("/action-items/", json={"description": "Task"})
    item_id = r.json()["id"]

    r = client.patch(f"/action-items/{item_id}", json={"note_id": note_id})
    assert r.status_code == 200
    assert r.json()["note_id"] == note_id


