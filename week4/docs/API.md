## API Overview

This document describes the HTTP API exposed by the Week 4 FastAPI backend.

Base URL: `http://localhost:8000`

All responses are JSON.

---

## Notes

### Note Schemas

**NoteCreate**

```json
{
  "title": "string",
  "content": "string"
}
```

**NoteRead**

```json
{
  "id": 1,
  "title": "string",
  "content": "string"
}
```

### List notes

- **Method**: `GET`
- **Path**: `/notes/`
- **Query params**: _none_
- **Request body**: _none_
- **Response**: `200 OK`, body: `NoteRead[]`

### Create note

- **Method**: `POST`
- **Path**: `/notes/`
- **Request body**: `NoteCreate`
- **Response**: `201 Created`, body: `NoteRead`

### Search notes

- **Method**: `GET`
- **Path**: `/notes/search/`
- **Query params**:
  - `q` (optional, string) — case-insensitive search over `title` and `content`. If omitted or empty, all notes are returned.
- **Request body**: _none_
- **Response**: `200 OK`, body: `NoteRead[]`

### Get note by ID

- **Method**: `GET`
- **Path**: `/notes/{note_id}`
- **Path params**:
  - `note_id` (integer) — ID of the note
- **Request body**: _none_
- **Responses**:
  - `200 OK`, body: `NoteRead`
  - `404 Not Found` if the note does not exist

---

## Action Items

### Action Item Schemas

**ActionItemCreate**

```json
{
  "description": "string"
}
```

**ActionItemRead**

```json
{
  "id": 1,
  "description": "string",
  "completed": false
}
```

### List action items

- **Method**: `GET`
- **Path**: `/action-items/`
- **Request body**: _none_
- **Response**: `200 OK`, body: `ActionItemRead[]`

### Create action item

- **Method**: `POST`
- **Path**: `/action-items/`
- **Request body**: `ActionItemCreate`
- **Response**: `201 Created`, body: `ActionItemRead` (with `completed` initially `false`)

### Mark action item complete

- **Method**: `PUT`
- **Path**: `/action-items/{item_id}/complete`
- **Path params**:
  - `item_id` (integer) — ID of the action item
- **Request body**: _none_
- **Responses**:
  - `200 OK`, body: `ActionItemRead` (with `completed` set to `true`)
  - `404 Not Found` if the action item does not exist
