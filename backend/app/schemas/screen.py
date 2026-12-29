
from pydantic import BaseModel, ConfigDict, Field


class ScreenCreate(BaseModel):
    theatre_id: int
    name: str = Field(min_length=1, max_length=100)
    total_seats: int = Field(gt=0)


class ScreenUpdate(BaseModel):
    name: str | None = Field(default=None, min_length=1, max_length=100)
    total_seats: int | None = Field(default=None, gt=0)


class ScreenResponse(BaseModel):
    id: int
    theatre_id: int
    name: str
    total_seats: int

    model_config = ConfigDict(from_attributes=True)
