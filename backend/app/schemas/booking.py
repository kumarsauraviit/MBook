from datetime import datetime
from decimal import Decimal

from pydantic import BaseModel, Field, ConfigDict, field_validator

from app.models.bookings import BookingStatus


class BookingCreate(BaseModel):

    showtime_id: int = Field(gt=0)

    showtime_seat_ids: list[int] = Field(
        min_length=1
    )

    @field_validator("showtime_seat_ids")
    @classmethod
    def validate_seat_ids(cls, seat_ids: list[int]):

        if any(seat_id <= 0 for seat_id in seat_ids):
            raise ValueError("Invalid seat ID")

        if len(seat_ids) != len(set(seat_ids)):
            raise ValueError("Duplicate seat IDs are not allowed")

        return seat_ids

class BookingSeatResponse(BaseModel):

    id: int
    showtime_seat_id: int
    price: Decimal

    model_config = ConfigDict(
        from_attributes=True
    )

class BookingResponse(BaseModel):

    id: int
    user_id: int
    showtime_id: int
    total_amount: Decimal
    status: BookingStatus
    expires_at: datetime
    created_at: datetime

    booking_seats: list[BookingSeatResponse]

    model_config = ConfigDict(
        from_attributes=True
    )