def test_create_list_and_patch_notes(client):
    payload = {"title": "Test", "content": "Hello world"}
    r = client.post("/notes/", json=payload)
    assert r.status_code == 201, r.text
    data = r.json()
    assert data["title"] == "Test"
    assert "created_at" in data and "updated_at" in data

    r = client.get("/notes/")
    assert r.status_code == 200
    items = r.json()
    assert len(items) >= 1

    r = client.get("/notes/", params={"q": "Hello", "limit": 10, "sort": "-created_at"})
    assert r.status_code == 200
    items = r.json()
    assert len(items) >= 1

    note_id = data["id"]
    r = client.patch(f"/notes/{note_id}", json={"title": "Updated"})
    assert r.status_code == 200
    patched = r.json()
    assert patched["title"] == "Updated"


def test_delete_note(client):
    r = client.post("/notes/", json={"title": "To delete", "content": "bye"})
    note_id = r.json()["id"]

    r = client.delete(f"/notes/{note_id}")
    assert r.status_code == 204

    r = client.get(f"/notes/{note_id}")
    assert r.status_code == 404


def test_delete_note_not_found(client):
    r = client.delete("/notes/9999")
    assert r.status_code == 404


def test_get_note_not_found(client):
    r = client.get("/notes/9999")
    assert r.status_code == 404


def test_patch_note_not_found(client):
    r = client.patch("/notes/9999", json={"title": "Nope"})
    assert r.status_code == 404


def test_create_note_empty_title(client):
    r = client.post("/notes/", json={"title": "", "content": "some content"})
    assert r.status_code == 422


def test_create_note_empty_content(client):
    r = client.post("/notes/", json={"title": "Valid", "content": ""})
    assert r.status_code == 422


def test_create_note_title_too_long(client):
    r = client.post("/notes/", json={"title": "a" * 201, "content": "ok"})
    assert r.status_code == 422


def test_patch_note_empty_title(client):
    r = client.post("/notes/", json={"title": "X", "content": "Y"})
    note_id = r.json()["id"]
    r = client.patch(f"/notes/{note_id}", json={"title": ""})
    assert r.status_code == 422


def test_list_notes_invalid_sort(client):
    r = client.get("/notes/", params={"sort": "nonexistent"})
    assert r.status_code == 400


def test_list_notes_negative_skip(client):
    r = client.get("/notes/", params={"skip": -1})
    assert r.status_code == 422


def test_list_notes_zero_limit(client):
    r = client.get("/notes/", params={"limit": 0})
    assert r.status_code == 422


def test_put_note(client):
    r = client.post("/notes/", json={"title": "Original", "content": "Body"})
    note_id = r.json()["id"]

    r = client.put(f"/notes/{note_id}", json={"title": "Replaced", "content": "New body"})
    assert r.status_code == 200
    data = r.json()
    assert data["title"] == "Replaced"
    assert data["content"] == "New body"


def test_put_note_not_found(client):
    r = client.put("/notes/9999", json={"title": "X", "content": "Y"})
    assert r.status_code == 404


def test_put_note_missing_field(client):
    r = client.post("/notes/", json={"title": "A", "content": "B"})
    note_id = r.json()["id"]
    # PUT requires both title and content
    r = client.put(f"/notes/{note_id}", json={"title": "Only title"})
    assert r.status_code == 422


def test_create_note_missing_title(client):
    r = client.post("/notes/", json={"content": "no title"})
    assert r.status_code == 422


def test_create_note_missing_content(client):
    r = client.post("/notes/", json={"title": "no content"})
    assert r.status_code == 422


def test_create_note_whitespace_title_stripped(client):
    r = client.post("/notes/", json={"title": "   ", "content": "ok"})
    # After stripping, title is empty -> validation error
    assert r.status_code == 422


def test_extract_actions_from_note(client):
    content = "TODO: write tests\nJust a comment\nACTION: review PR\nDone!"
    r = client.post("/notes/", json={"title": "Dev notes", "content": content})
    note_id = r.json()["id"]

    r = client.post(f"/notes/{note_id}/extract-actions")
    assert r.status_code == 201
    data = r.json()
    assert len(data["created"]) == 3
    descs = [item["description"] for item in data["created"]]
    assert "TODO: write tests" in descs
    assert "ACTION: review PR" in descs
    assert "Done!" in descs

    # Verify they actually persisted and are linked to the note
    r = client.get("/action-items/")
    items = r.json()
    assert len(items) >= 3
    for item in items:
        assert item["note_id"] == note_id


def test_extract_actions_from_note_not_found(client):
    r = client.post("/notes/9999/extract-actions")
    assert r.status_code == 404


def test_extract_actions_from_note_no_matches(client):
    r = client.post("/notes/", json={"title": "Boring", "content": "Nothing actionable here"})
    note_id = r.json()["id"]

    r = client.post(f"/notes/{note_id}/extract-actions")
    assert r.status_code == 201
    assert r.json()["created"] == []


