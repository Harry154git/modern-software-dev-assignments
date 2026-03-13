from typing import Optional

from fastapi import APIRouter, Depends, HTTPException
from fastapi import Query
from sqlalchemy import select
from sqlalchemy.orm import Session

from ..db import get_db
from ..models import Note
from ..schemas import NoteCreate, NoteRead
from ..utils.responses import success

router = APIRouter(prefix="/notes", tags=["notes"])


@router.get("/")
def list_notes(
    page: int = Query(1, ge=1),
    page_size: int = Query(10, le=100),
    db: Session = Depends(get_db),
):

    query = select(Note)

    total = db.execute(query).scalars().all()
    total_count = len(total)

    offset = (page - 1) * page_size

    rows = (
        db.execute(
            query.offset(offset).limit(page_size)
        )
        .scalars()
        .all()
    )

    items = [NoteRead.model_validate(row) for row in rows]

    return success(
        {
            "items": items,
            "total": total_count
        }
    )


@router.post("/", status_code=201)
def create_note(payload: NoteCreate, db: Session = Depends(get_db)):
    note = Note(title=payload.title, content=payload.content)

    db.add(note)
    db.flush()
    db.refresh(note)

    return success(NoteRead.model_validate(note))


@router.get("/search/")
def search_notes(q: Optional[str] = None, db: Session = Depends(get_db)):
    if not q:
        rows = db.execute(select(Note)).scalars().all()
    else:
        rows = (
            db.execute(
                select(Note).where(
                    (Note.title.contains(q)) |
                    (Note.content.contains(q))
                )
            )
            .scalars()
            .all()
        )

    notes = [NoteRead.model_validate(row) for row in rows]

    return success(
        {
            "items": notes,
            "total": len(notes)
        }
    )


@router.get("/{note_id}")
def get_note(note_id: int, db: Session = Depends(get_db)):
    note = db.get(Note, note_id)

    if not note:
        raise HTTPException(status_code=404, detail="Note not found")

    return success(NoteRead.model_validate(note))