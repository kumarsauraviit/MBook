
from pydantic import BaseModel, ConfigDict, Field


class GenreCreate(BaseModel):
    name: str = Field(min_length=2, max_length=100)


class GenreUpdate(BaseModel):
    name: str = Field(min_length=2, max_length=100)


class GenreResponse(BaseModel):
    id: int
    name: str

    model_config = ConfigDict(from_attributes=True)
