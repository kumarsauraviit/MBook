from fastapi import Depends, HTTPException
from sqlalchemy import select
from sqlalchemy.orm import Session
from app.services.socket_service import emit_seat_status_changed
from fastapi import APIRouter, Depends, HTTPException, status
from app.db.session import get_db
from app.models.showtimes import Showtime
from app.models.showtime_seats import ShowtimeSeat
from app.models.seats import Seat
from app.schemas.showtime_seat import ShowtimeSeatResponse
router=APIRouter()
@router.get(
    "/{showtime_id}/seats",
    response_model=list[ShowtimeSeatResponse]
)
def get_showtime_seats(
    showtime_id: int,
    db: Session = Depends(get_db)
):

    showtime = db.get(Showtime, showtime_id)

    if showtime is None:
        raise HTTPException(
            status_code=404,
            detail="Showtime not found"
        )

    seats = db.execute(
        select(
            ShowtimeSeat.id,
            ShowtimeSeat.showtime_id,
            ShowtimeSeat.seat_id,
            Seat.row_label,
            Seat.seat_number,
            Seat.seat_type,
            ShowtimeSeat.price,
            ShowtimeSeat.status
        )
        .join(Seat, ShowtimeSeat.seat_id == Seat.id)
        .where(
            ShowtimeSeat.showtime_id == showtime_id
        )
        .order_by(
            Seat.row_label,
            Seat.seat_number
        )
    ).mappings().all()

    return seats

@router.get(
    "/{showtime_id}/available-seats",
    response_model=list[ShowtimeSeatResponse]
)
def get_available_seats(
    showtime_id: int,
    db: Session = Depends(get_db)
):

    showtime = db.get(Showtime, showtime_id)

    if showtime is None:
        raise HTTPException(
            status_code=404,
            detail="Showtime not found"
        )

    seats = db.execute(
        select(
            ShowtimeSeat.id,
            ShowtimeSeat.showtime_id,
            ShowtimeSeat.seat_id,
            Seat.row_label,
            Seat.seat_number,
            Seat.seat_type,
            ShowtimeSeat.price,
            ShowtimeSeat.status
        )
        .join(Seat, ShowtimeSeat.seat_id == Seat.id)
        .where(
            ShowtimeSeat.showtime_id == showtime_id,
            ShowtimeSeat.status == "AVAILABLE",
            Seat.is_active.is_(True)
        )
        .order_by(
            Seat.row_label,
            Seat.seat_number
        )
    ).mappings().all()

    return seats

@router.post("/{showtime_id}/test-event")
def test_socket_event(
    showtime_id:int,
    db:Session=Depends(get_db)
):  
    if db.get(Showtime,showtime_id) is None:
        raise HTTPException(
            status_code=404,
            detail="Showtime not found"
        )
    emit_seat_status_changed(
        showtime_id,
        [
            {
                "showtime_seat_id": 12,
                "status": "HELD"
            }
        ]
    )
    return {
        "message": "Event emitted successfully"
    }
      