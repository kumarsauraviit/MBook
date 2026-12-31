from decimal import Decimal
from pydantic import BaseModel


class ShowtimeSeatResponse(BaseModel):

    id: int
    showtime_id: int
    seat_id: int
    row_label: str
    seat_number: int
    seat_type: str
    price: Decimal
    status: str