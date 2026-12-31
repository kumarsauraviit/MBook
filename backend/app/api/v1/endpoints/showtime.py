from datetime import date, datetime, time, timedelta, timezone

from fastapi import APIRouter, Depends, HTTPException, status
from sqlalchemy import select
from sqlalchemy.orm import Session

from app.db.session import get_db
from app.api.dependencies import get_current_user

from app.models.user import User
from app.models.movie import Movie
from app.models.screens import Screen
from app.models.theatres import Theatre
from app.models.showtimes import Showtime
from app.models.showtime_seats import ShowtimeSeat
from app.models.seats import Seat
from app.schemas.showtime_seat import ShowtimeSeatResponse
from app.schemas.showtime import ShowtimeCreate, ShowtimeResponse

from app.schemas.showtime import (
    ShowtimeResponse,
    ShowtimeUpdate
)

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
    showtime_data: ShowtimeCreate,
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db)
):
    # 1. Check whether movie exists and is active
    movie = db.scalar(
        select(Movie).where(
            Movie.id == showtime_data.movie_id,
            Movie.is_active.is_(True)
        )
    )

    if not movie:
        raise HTTPException(
            status_code=404,
            detail="Movie not found or inactive"
        )

    # 2. Check screen ownership and active status
    screen = db.scalar(
        select(Screen)
        .join(Theatre, Screen.theatre_id == Theatre.id)
        .where(
            Screen.id == showtime_data.screen_id,
            Screen.is_active.is_(True),
            Theatre.created_by_id == current_user.id
        )
    )

    if not screen:
        raise HTTPException(
            status_code=404,
            detail="Screen not found, inactive or you don't own this theatre"
        )

    # 3. Validate showtime timing
    if showtime_data.start_time <= datetime.now(timezone.utc):
        raise HTTPException(
            status_code=400,
            detail="Showtime must start in the future"
        )

    if showtime_data.end_time <= showtime_data.start_time:
        raise HTTPException(
            status_code=400,
            detail="End time must be after start time"
        )

    # 4. Fetch active physical seats
    seats = db.scalars(
        select(Seat).where(
            Seat.screen_id == screen.id,
            Seat.is_active.is_(True)
        )
    ).all()

    if not seats:
        raise HTTPException(
            status_code=400,
            detail="No active seats are configured for this screen"
        )

    # 5. Validate seat types before creating Showtime
    for seat in seats:
        if seat.seat_type.upper() not in SEAT_PRICES:
            raise HTTPException(
                status_code=400,
                detail=f"Unknown seat type: {seat.seat_type}"
            )

    # 6. Check overlapping showtimes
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

    # 7. Create Showtime and ShowtimeSeat records
    try:
        new_showtime = Showtime(
            **showtime_data.model_dump()
        )

        db.add(new_showtime)
        db.flush()

        showtime_seats = []

        for seat in seats:
            seat_type = seat.seat_type.upper()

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



# 1. GET SINGLE SHOWTIME
@router.get(
    "/{showtime_id}",
    response_model=ShowtimeResponse,
    status_code=status.HTTP_200_OK
)
def get_showtime(
    showtime_id: int,
    db: Session = Depends(get_db)
):
    showtime = db.scalar(
        select(Showtime).where(
            Showtime.id == showtime_id
        )
    )

    if showtime is None:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Showtime not found"
        )

    return showtime


# 2. GET ALL SHOWTIMES WITH FILTERS
@router.get(
    "/",
    response_model=list[ShowtimeResponse],
    status_code=status.HTTP_200_OK
)
def get_all_showtimes(
    movie_id: int | None = None,
    screen_id: int | None = None,
    show_date: date | None = None,
    db: Session = Depends(get_db)
):
    query = select(Showtime)

    if movie_id is not None:
        query = query.where(
            Showtime.movie_id == movie_id
        )

    if screen_id is not None:
        query = query.where(
            Showtime.screen_id == screen_id
        )

    if show_date is not None:
        day_start = datetime.combine(
            show_date,
            time.min,
            tzinfo=timezone.utc
        )

        day_end = day_start + timedelta(days=1)

        query = query.where(
            Showtime.start_time >= day_start,
            Showtime.start_time < day_end
        )

    query = query.order_by(Showtime.start_time)

    showtimes = db.scalars(query).all()

    return showtimes


# 3. UPDATE SHOWTIME
@router.patch(
    "/{showtime_id}",
    response_model=ShowtimeResponse,
    status_code=status.HTTP_200_OK
)
def update_showtime(
    showtime_id: int,
    showtime_data: ShowtimeUpdate,
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db)
):
    # 1. Fetch showtime and check ownership
    showtime = db.scalar(
        select(Showtime)
        .join(Screen, Showtime.screen_id == Screen.id)
        .join(Theatre, Screen.theatre_id == Theatre.id)
        .where(
            Showtime.id == showtime_id,
            Theatre.created_by_id == current_user.id
        )
    )

    if showtime is None:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Showtime not found or you are not authorized"
        )

    # 2. Get the fields provided by the user
    update_data = showtime_data.model_dump(
        exclude_unset=True
    )

    if not update_data:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="No fields provided for update"
        )

    # 3. Validate movie if movie_id is being updated
    if "movie_id" in update_data:
        if update_data["movie_id"] is None:
            raise HTTPException(
                status_code=400,
                detail="movie_id cannot be null"
            )

        movie = db.scalar(
            select(Movie).where(
                Movie.id == update_data["movie_id"],
                Movie.is_active.is_(True)
            )
        )

        if movie is None:
            raise HTTPException(
                status_code=404,
                detail="Movie not found or inactive"
            )

    # 4. Calculate the final start and end times
    new_start_time = update_data.get(
        "start_time",
        showtime.start_time
    )

    new_end_time = update_data.get(
        "end_time",
        showtime.end_time
    )

    if new_start_time is None or new_end_time is None:
        raise HTTPException(
            status_code=400,
            detail="Start time and end time cannot be null"
        )

    if new_start_time.tzinfo is None or new_end_time.tzinfo is None:
        raise HTTPException(
            status_code=400,
            detail="Start time and end time must be timezone-aware"
        )

    if new_end_time <= new_start_time:
        raise HTTPException(
            status_code=400,
            detail="End time must be after start time"
        )

    if new_start_time <= datetime.now(timezone.utc):
        raise HTTPException(
            status_code=400,
            detail="Showtime must start in the future"
        )

    # 5. Check overlapping showtimes
    overlapping_showtime = db.scalar(
        select(Showtime).where(
            Showtime.screen_id == showtime.screen_id,
            Showtime.id != showtime_id,
            Showtime.start_time < new_end_time,
            Showtime.end_time > new_start_time
        )
    )

    if overlapping_showtime:
        raise HTTPException(
            status_code=409,
            detail="Another showtime already exists during this period"
        )

    # 6. Update the showtime
    try:
        for field, value in update_data.items():
            setattr(showtime, field, value)

        db.commit()
        db.refresh(showtime)

    except Exception:
        db.rollback()
        raise

    return showtime


# 4. DELETE SHOWTIME
@router.delete(
    "/{showtime_id}",
    status_code=status.HTTP_204_NO_CONTENT
)
def delete_showtime(
    showtime_id: int,
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db)
):
    # 1. Fetch showtime and check ownership
    showtime = db.scalar(
        select(Showtime)
        .join(Screen, Showtime.screen_id == Screen.id)
        .join(Theatre, Screen.theatre_id == Theatre.id)
        .where(
            Showtime.id == showtime_id,
            Theatre.created_by_id == current_user.id
        )
    )

    if showtime is None:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Showtime not found or you are not authorized"
        )

    # 2. Delete showtime
    try:
        db.delete(showtime)
        db.commit()

    except Exception:
        db.rollback()
        raise

    return