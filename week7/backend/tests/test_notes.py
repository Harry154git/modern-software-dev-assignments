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


# ---- Pagination helpers ----

def _seed_notes(client, count=5):
    ids = []
    for i in range(count):
        r = client.post("/notes/", json={"title": f"Note {i}", "content": f"Body {i}"})
        assert r.status_code == 201
        ids.append(r.json()["id"])
    return ids


# ---- Pagination: skip & limit ----

def test_list_notes_limit(client):
    _seed_notes(client, 5)
    r = client.get("/notes/", params={"limit": 3})
    assert r.status_code == 200
    assert len(r.json()) == 3


def test_list_notes_skip(client):
    _seed_notes(client, 5)
    all_items = client.get("/notes/", params={"limit": 200}).json()

    r = client.get("/notes/", params={"skip": 2, "limit": 200})
    assert r.status_code == 200
    assert len(r.json()) == len(all_items) - 2


def test_list_notes_skip_and_limit(client):
    _seed_notes(client, 5)
    r = client.get("/notes/", params={"skip": 1, "limit": 2})
    assert r.status_code == 200
    assert len(r.json()) == 2


def test_list_notes_skip_returns_correct_window(client):
    """Verify skip actually advances the result window, not just the count."""
    _seed_notes(client, 5)
    full = client.get("/notes/", params={"sort": "id", "limit": 200}).json()
    skipped = client.get("/notes/", params={"sort": "id", "skip": 2, "limit": 200}).json()
    assert [n["id"] for n in skipped] == [n["id"] for n in full[2:]]


def test_list_notes_skip_beyond_total(client):
    _seed_notes(client, 3)
    r = client.get("/notes/", params={"skip": 100, "limit": 50})
    assert r.status_code == 200
    assert len(r.json()) == 0


def test_list_notes_limit_one(client):
    _seed_notes(client, 3)
    r = client.get("/notes/", params={"limit": 1})
    assert r.status_code == 200
    assert len(r.json()) == 1


def test_list_notes_default_limit_caps_results(client):
    """Default limit is 50; seeding fewer should return all."""
    _seed_notes(client, 5)
    r = client.get("/notes/")
    assert r.status_code == 200
    assert len(r.json()) == 5


# ---- Sorting ----

def test_list_notes_sort_by_title_asc(client):
    for title in ["Charlie", "Alpha", "Bravo"]:
        client.post("/notes/", json={"title": title, "content": "x"})

    r = client.get("/notes/", params={"sort": "title", "limit": 200})
    assert r.status_code == 200
    titles = [n["title"] for n in r.json()]
    assert titles == sorted(titles)


def test_list_notes_sort_by_title_desc(client):
    for title in ["Charlie", "Alpha", "Bravo"]:
        client.post("/notes/", json={"title": title, "content": "x"})

    r = client.get("/notes/", params={"sort": "-title", "limit": 200})
    assert r.status_code == 200
    titles = [n["title"] for n in r.json()]
    assert titles == sorted(titles, reverse=True)


def test_list_notes_sort_by_id_asc(client):
    _seed_notes(client, 3)
    r = client.get("/notes/", params={"sort": "id", "limit": 200})
    assert r.status_code == 200
    ids = [n["id"] for n in r.json()]
    assert ids == sorted(ids)


def test_list_notes_sort_by_created_at_desc(client):
    _seed_notes(client, 3)
    r = client.get("/notes/", params={"sort": "-created_at", "limit": 200})
    assert r.status_code == 200
    dates = [n["created_at"] for n in r.json()]
    assert dates == sorted(dates, reverse=True)


def test_list_notes_sort_by_updated_at_asc(client):
    ids = _seed_notes(client, 3)
    # Touch the first note so its updated_at becomes the latest
    client.patch(f"/notes/{ids[0]}", json={"title": "Touched"})

    r = client.get("/notes/", params={"sort": "updated_at", "limit": 200})
    assert r.status_code == 200
    dates = [n["updated_at"] for n in r.json()]
    assert dates == sorted(dates)


def test_list_notes_sort_and_pagination_combined(client):
    """Sort + skip + limit should paginate over the sorted sequence."""
    for title in ["Delta", "Alpha", "Echo", "Bravo", "Charlie"]:
        client.post("/notes/", json={"title": title, "content": "x"})

    full_sorted = client.get("/notes/", params={"sort": "title", "limit": 200}).json()
    page = client.get("/notes/", params={"sort": "title", "skip": 1, "limit": 2}).json()
    assert [n["title"] for n in page] == [n["title"] for n in full_sorted[1:3]]


# ---- Invalid sort fields ----

def test_list_notes_invalid_sort_with_desc_prefix(client):
    r = client.get("/notes/", params={"sort": "-nonexistent"})
    assert r.status_code == 400


def test_list_notes_invalid_sort_content_field(client):
    """'content' exists on the model but is not in ALLOWED_SORT_FIELDS."""
    r = client.get("/notes/", params={"sort": "content"})
    assert r.status_code == 400


def test_list_notes_invalid_sort_empty_string(client):
    r = client.get("/notes/", params={"sort": ""})
    assert r.status_code == 400


# ---- Edge cases: negative skip / zero-and-boundary limit ----

def test_list_notes_negative_limit(client):
    r = client.get("/notes/", params={"limit": -1})
    assert r.status_code == 422


def test_list_notes_limit_exceeds_max(client):
    r = client.get("/notes/", params={"limit": 201})
    assert r.status_code == 422


