from fastapi import APIRouter, Depends, HTTPException
from fastapi import Query
from sqlalchemy import select
from sqlalchemy.orm import Session

from ..db import get_db
from ..models import ActionItem
from ..schemas import ActionItemCreate, ActionItemRead
from ..utils.responses import success

router = APIRouter(prefix="/action-items", tags=["action_items"])


@router.get("/")
def list_items(
    page: int = Query(1, ge=1),
    page_size: int = Query(10, le=100),
    db: Session = Depends(get_db),
):
    query = select(ActionItem)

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

    items = [ActionItemRead.model_validate(row) for row in rows]

    return success(
        {
            "items": items,
            "total": total_count
        }
    )


@router.post("/", status_code=201)
def create_item(payload: ActionItemCreate, db: Session = Depends(get_db)):
    item = ActionItem(description=payload.description, completed=False)

    db.add(item)
    db.flush()
    db.refresh(item)

    return success(ActionItemRead.model_validate(item))


@router.put("/{item_id}/complete")
def complete_item(item_id: int, db: Session = Depends(get_db)):
    item = db.get(ActionItem, item_id)

    if not item:
        raise HTTPException(status_code=404, detail="Action item not found")

    item.completed = True

    db.add(item)
    db.flush()
    db.refresh(item)

    return success(ActionItemRead.model_validate(item))