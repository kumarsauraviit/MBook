
from datetime import date, datetime

from pydantic import BaseModel, ConfigDict


class MovieResponse(BaseModel):
    id: int
    title: str
    description: str | None
    duration: int
    language: str
    release_date: date
    poster_url: str | None
    is_active: bool
    created_at: datetime

    model_config = ConfigDict(from_attributes=True)


class MovieCreate(BaseModel):
    title: str
    description: str | None = None
    duration: int
    language: str
    release_date: date
    poster_url: str | None = None


class MovieUpdate(BaseModel):
    title: str | None = None
    description: str | None = None
    duration: int | None = None
    language: str | None = None
    release_date: date | None = None
    poster_url: str | None = None