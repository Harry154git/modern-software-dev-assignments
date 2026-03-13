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
=======
# ---- Pagination helpers ----

def _seed_action_items(client, count=5):
    ids = []
    for i in range(count):
        r = client.post("/action-items/", json={"description": f"Task {i}"})
        assert r.status_code == 201
        ids.append(r.json()["id"])
    return ids


# ---- Pagination: skip & limit ----

def test_list_action_items_limit(client):
    _seed_action_items(client, 5)
    r = client.get("/action-items/", params={"limit": 3})
    assert r.status_code == 200
    assert len(r.json()) == 3


def test_list_action_items_skip(client):
    _seed_action_items(client, 5)
    all_items = client.get("/action-items/", params={"limit": 200}).json()

    r = client.get("/action-items/", params={"skip": 2, "limit": 200})
    assert r.status_code == 200
    assert len(r.json()) == len(all_items) - 2


def test_list_action_items_skip_and_limit(client):
    _seed_action_items(client, 5)
    r = client.get("/action-items/", params={"skip": 1, "limit": 2})
    assert r.status_code == 200
    assert len(r.json()) == 2


def test_list_action_items_skip_returns_correct_window(client):
    """Verify skip actually advances the result window, not just the count."""
    _seed_action_items(client, 5)
    full = client.get("/action-items/", params={"sort": "id", "limit": 200}).json()
    skipped = client.get("/action-items/", params={"sort": "id", "skip": 2, "limit": 200}).json()
    assert [i["id"] for i in skipped] == [i["id"] for i in full[2:]]


def test_list_action_items_skip_beyond_total(client):
    _seed_action_items(client, 3)
    r = client.get("/action-items/", params={"skip": 100, "limit": 50})
    assert r.status_code == 200
    assert len(r.json()) == 0


def test_list_action_items_limit_one(client):
    _seed_action_items(client, 3)
    r = client.get("/action-items/", params={"limit": 1})
    assert r.status_code == 200
    assert len(r.json()) == 1


def test_list_action_items_default_limit_caps_results(client):
    """Default limit is 50; seeding fewer should return all."""
    _seed_action_items(client, 5)
    r = client.get("/action-items/")
    assert r.status_code == 200
    assert len(r.json()) == 5


# ---- Sorting ----

def test_list_action_items_sort_by_description_asc(client):
    for desc in ["Charlie", "Alpha", "Bravo"]:
        client.post("/action-items/", json={"description": desc})

    r = client.get("/action-items/", params={"sort": "description", "limit": 200})
    assert r.status_code == 200
    descs = [i["description"] for i in r.json()]
    assert descs == sorted(descs)


def test_list_action_items_sort_by_description_desc(client):
    for desc in ["Charlie", "Alpha", "Bravo"]:
        client.post("/action-items/", json={"description": desc})

    r = client.get("/action-items/", params={"sort": "-description", "limit": 200})
    assert r.status_code == 200
    descs = [i["description"] for i in r.json()]
    assert descs == sorted(descs, reverse=True)


def test_list_action_items_sort_by_id_asc(client):
    _seed_action_items(client, 3)
    r = client.get("/action-items/", params={"sort": "id", "limit": 200})
    assert r.status_code == 200
    ids = [i["id"] for i in r.json()]
    assert ids == sorted(ids)


def test_list_action_items_sort_by_created_at_desc(client):
    _seed_action_items(client, 3)
    r = client.get("/action-items/", params={"sort": "-created_at", "limit": 200})
    assert r.status_code == 200
    dates = [i["created_at"] for i in r.json()]
    assert dates == sorted(dates, reverse=True)


def test_list_action_items_sort_by_updated_at_asc(client):
    ids = _seed_action_items(client, 3)
    client.patch(f"/action-items/{ids[0]}", json={"description": "Touched"})

    r = client.get("/action-items/", params={"sort": "updated_at", "limit": 200})
    assert r.status_code == 200
    dates = [i["updated_at"] for i in r.json()]
    assert dates == sorted(dates)


def test_list_action_items_sort_by_completed(client):
    _seed_action_items(client, 2)
    r = client.post("/action-items/", json={"description": "done"})
    client.put(f"/action-items/{r.json()['id']}/complete")

    r = client.get("/action-items/", params={"sort": "completed", "limit": 200})
    assert r.status_code == 200
    vals = [i["completed"] for i in r.json()]
    assert vals == sorted(vals)


def test_list_action_items_sort_and_pagination_combined(client):
    """Sort + skip + limit should paginate over the sorted sequence."""
    for desc in ["Delta", "Alpha", "Echo", "Bravo", "Charlie"]:
        client.post("/action-items/", json={"description": desc})

    full_sorted = client.get("/action-items/", params={"sort": "description", "limit": 200}).json()
    page = client.get("/action-items/", params={"sort": "description", "skip": 1, "limit": 2}).json()
    assert [i["description"] for i in page] == [i["description"] for i in full_sorted[1:3]]


# ---- Invalid sort fields ----

def test_list_action_items_invalid_sort_with_desc_prefix(client):
    r = client.get("/action-items/", params={"sort": "-nonexistent"})
    assert r.status_code == 400


def test_list_action_items_invalid_sort_note_id_field(client):
    """'note_id' is not in ALLOWED_SORT_FIELDS."""
    r = client.get("/action-items/", params={"sort": "note_id"})
    assert r.status_code == 400


def test_list_action_items_invalid_sort_empty_string(client):
    r = client.get("/action-items/", params={"sort": ""})
    assert r.status_code == 400


# ---- Edge cases: negative skip / zero-and-boundary limit ----

def test_list_action_items_negative_limit(client):
    r = client.get("/action-items/", params={"limit": -1})
    assert r.status_code == 422


def test_list_action_items_limit_exceeds_max(client):
    r = client.get("/action-items/", params={"limit": 201})
    assert r.status_code == 422
