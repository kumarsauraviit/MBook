

from threading import Thread
from fastapi import APIRouter, Depends, HTTPException, status
from sqlalchemy import select
from sqlalchemy.orm import Session

from app.db.session import get_db
from app.api.dependencies import get_current_user

from app.models.user import User
from app.models.movie import Movie
from app.models.screens import Screen
from app.models.theatres import Theatre
from app.models.seats import Seat
from app.models.showtimes import Showtime
from app.models.showtime_seats import ShowtimeSeat

from app.schemas.showtime import ShowtimeCreate, ShowtimeResponse


router = APIRouter()
SEAT_PRICES = {
    "REGULAR": 150,
    "PREMIUM": 200,
    "RECLINER": 300
}

@router.post(
    "/add",
    response_model=ShowtimeResponse,
    status_code=status.HTTP_201_CREATED
)
def create_showtime(
    showtime_data:ShowtimeCreate,
    current_user:User=Depends(get_current_user),
    db:Session=Depends(get_db)
):
    # 1. Check whether movie exists and is active
    movie=db.scalar(
        select(Movie).where(
            Movie.id==showtime_data.movie_id,
        )
    )
    if not movie:
        raise HTTPException(
            status_code=404,
            detail="Movie not found or inactive"
        )
    # 2. Check screen ownership through Theatre
    screen=db.scalar(
        select(Screen)
        .join(Theatre,Screen.theatre_id==Theatre.id)
        .where(
            Screen.id == showtime_data.screen_id,
            Theatre.created_by_id == current_user.id
        )
    )
    if not screen:
        raise HTTPException(
            status_code=404,
            detail="Screen not found or you don't own this theatre"
        )
     # 3. Check that the screen has seats
    seats = db.scalars(
        select(Seat).where(
            Seat.screen_id == screen.id
        )
    ).all()

    if not seats:
        raise HTTPException(
            status_code=400,
            detail="No seats are configured for this screen"
        )
     # 4. Check overlapping showtimes on the same screen
    overlapping_showtime = db.scalar(
        select(Showtime).where(
            Showtime.screen_id == screen.id,
            Showtime.start_time < showtime_data.end_time,
            Showtime.end_time > showtime_data.start_time
        )
    )
    if overlapping_showtime:
        raise HTTPException(
            status_code=409,
            detail="Another showtime already exists during this period"
        )
     # 5. Create Showtime
    new_showtime = Showtime(
        **showtime_data.model_dump()
    )

    db.add(new_showtime)
    try:
        db.flush()
        showtime_seats=[]
        for seat in seats:
            seat_type=seat.seat_type.upper()
            if seat_type not in SEAT_PRICES:
                 raise HTTPException(
                    status_code=400,
                    detail=f"Unknown seat type: {seat.seat_type}"
                )
            showtime_seats.append(
            ShowtimeSeat(
                showtime_id=new_showtime.id,
                seat_id=seat.id,
                status="AVAILABLE",
                price=SEAT_PRICES[seat_type]
            )
        )
        db.add_all(showtime_seats)

        db.commit()
        db.refresh(new_showtime)
    

    except Exception:
        db.rollback()
        raise

    return new_showtime

