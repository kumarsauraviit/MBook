from pydantic import BaseModel, ConfigDict,Field


class SeatResponse(BaseModel):
    id: int
    screen_id: int
    row_label: str
    seat_number: int
    seat_type: str
    is_active: bool

    model_config = ConfigDict(from_attributes=True)



class SeatBulkStatusUpdate(BaseModel):
    seat_ids: list[int] = Field(min_length=1)
    is_active: bool