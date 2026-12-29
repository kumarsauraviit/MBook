
from pydantic import BaseModel, Field
from app.schemas.genre import GenreResponse


class MovieGenreCreate(BaseModel):
    genre_ids: list[int] = Field(min_length=1)


class MovieGenreResponse(BaseModel):
    genres: list[GenreResponse]
