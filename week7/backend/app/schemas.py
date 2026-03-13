from datetime import datetime

from pydantic import BaseModel, Field, field_validator


def _strip_string(v: str) -> str:
    """Strip whitespace so that min_length catches blank strings."""
    return v.strip() if isinstance(v, str) else v


# --------------- Notes ---------------

class NoteCreate(BaseModel):
    title: str = Field(..., min_length=1, max_length=200)
    content: str = Field(..., min_length=1)

    @field_validator("title", "content", mode="before")
    @classmethod
    def strip_whitespace(cls, v: str) -> str:
        return _strip_string(v)


class NoteUpdate(BaseModel):
    """Full replacement – every field is required."""
    title: str = Field(..., min_length=1, max_length=200)
    content: str = Field(..., min_length=1)

    @field_validator("title", "content", mode="before")
    @classmethod
    def strip_whitespace(cls, v: str) -> str:
        return _strip_string(v)


class NoteRead(BaseModel):
    id: int
    title: str
    content: str
    created_at: datetime
    updated_at: datetime

    class Config:
        from_attributes = True


class NotePatch(BaseModel):
    title: str | None = Field(None, min_length=1, max_length=200)
    content: str | None = Field(None, min_length=1)

    @field_validator("title", "content", mode="before")
    @classmethod
    def strip_whitespace(cls, v: str | None) -> str | None:
        return _strip_string(v) if v is not None else v


# --------------- Action Items ---------------

class ActionItemCreate(BaseModel):
    description: str = Field(..., min_length=1, max_length=500)
    note_id: int | None = None

    @field_validator("description", mode="before")
    @classmethod
    def strip_whitespace(cls, v: str) -> str:
        return _strip_string(v)


class ActionItemUpdate(BaseModel):
    """Full replacement – every field is required."""
    description: str = Field(..., min_length=1, max_length=500)
    completed: bool
    note_id: int | None = None

    @field_validator("description", mode="before")
    @classmethod
    def strip_whitespace(cls, v: str) -> str:
        return _strip_string(v)


class ActionItemRead(BaseModel):
    id: int
    description: str
    completed: bool
    note_id: int | None = None
    created_at: datetime
    updated_at: datetime

    class Config:
        from_attributes = True


class ActionItemPatch(BaseModel):
    description: str | None = Field(None, min_length=1, max_length=500)
    completed: bool | None = None
    note_id: int | None = None

    @field_validator("description", mode="before")
    @classmethod
    def strip_whitespace(cls, v: str | None) -> str | None:
        return _strip_string(v) if v is not None else v


# --------------- Extract ---------------

class ExtractResult(BaseModel):
    created: list[ActionItemRead]


