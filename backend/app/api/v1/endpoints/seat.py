from fastapi import APIRouter, Depends, HTTPException, status
from sqlalchemy import select
from sqlalchemy.orm import Session

from app.api.dependencies import get_current_user
from app.db.session import get_db

from app.models.seats import Seat
from app.models.screens import Screen
from app.models.theatres import Theatre
from app.models.user import User

from app.schemas.seat import (
    SeatResponse,
    SeatBulkStatusUpdate
)

router = APIRouter()

@router.get(
    "/{seat_id}",
    response_model=SeatResponse,
    status_code=status.HTTP_200_OK
)
def get_seat(
    seat_id: int,
    db: Session = Depends(get_db)
):
    seat = db.execute(
        select(Seat).where(
            Seat.id == seat_id
        )
    ).scalar_one_or_none()

    if seat is None:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Seat not found"
        )

    return seat



# 2. Get all seats of a particular screen
@router.get(
    "/screen/{screen_id}",
    response_model=list[SeatResponse],
    status_code=status.HTTP_200_OK
)
def get_all_seats(
    screen_id: int,
    db: Session = Depends(get_db)
):
    screen = db.execute(
        select(Screen).where(
            Screen.id == screen_id
        )
    ).scalar_one_or_none()

    if screen is None:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Screen not found"
        )

    seats = db.execute(
        select(Seat)
        .where(Seat.screen_id == screen_id)
        .order_by(Seat.row_label, Seat.seat_number)
    ).scalars().all()

    return seats


# 3. Change status of a single seat
@router.patch(
    "/{seat_id}/status",
    status_code=status.HTTP_204_NO_CONTENT
)
def change_seat_status(
    seat_id: int,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user)
):
    seat = db.execute(
        select(Seat)
        .join(Screen, Seat.screen_id == Screen.id)
        .join(Theatre, Screen.theatre_id == Theatre.id)
        .where(
            Seat.id == seat_id,
            Theatre.created_by_id == current_user.id
        )
    ).scalar_one_or_none()

    if seat is None:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Seat not found or you are not authorized"
        )

    seat.is_active = not seat.is_active

    db.commit()

    return




# 4. Change status of multiple seats
@router.patch(
    "/screen/{screen_id}/status",
    status_code=status.HTTP_200_OK
)
def change_multiple_seat_status(
    screen_id: int,
    seat_data: SeatBulkStatusUpdate,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user)
):
    # Check screen ownership
    screen = db.execute(
        select(Screen)
        .join(Theatre, Screen.theatre_id == Theatre.id)
        .where(
            Screen.id == screen_id,
            Theatre.created_by_id == current_user.id
        )
    ).scalar_one_or_none()

    if screen is None:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Screen not found or you are not authorized"
        )

    # Fetch the requested seats belonging to this screen
    seats = db.execute(
        select(Seat).where(
            Seat.screen_id == screen_id,
            Seat.id.in_(seat_data.seat_ids)
        )
    ).scalars().all()

    # Ensure every requested seat belongs to this screen
    if len(seats) != len(set(seat_data.seat_ids)):
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="Some seat IDs are invalid or do not belong to this screen"
        )

    # Update all requested seats
    for seat in seats:
        seat.is_active = seat_data.is_active

    db.commit()

    return {
        "message": "Seat statuses updated successfully",
        "updated_count": len(seats)
    }