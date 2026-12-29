from datetime import datetime
from pydantic import BaseModel, ConfigDict


class TheatreResponse(BaseModel):
    id: int
    name: str
    address: str
    city: str
    state: str
    pincode: str
    created_at: datetime
    model_config = ConfigDict(from_attributes=True)


class TheatreCreate(BaseModel):
    name: str
    address: str
    city: str
    state: str
    pincode: str


class TheatreUpdate(BaseModel):
    name: str | None = None
    address: str | None = None
    city: str | None = None
    state: str | None = None
    pincode: str | None = None


    