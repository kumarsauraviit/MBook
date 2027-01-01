import logging

from datetime import datetime, timedelta, timezone
from decimal import Decimal

from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy import select
from sqlalchemy.orm import Session

from app.api.dependencies import get_current_user
from app.db.session import get_db

from app.models.user import User
from app.models.bookings import Booking, BookingStatus
from app.models.booking_seats import BookingSeat
from app.models.showtimes import Showtime
from app.models.showtime_seats import ShowtimeSeat
from app.models.seats import Seat
from app.models.screens import Screen

from app.schemas.booking import BookingCreate, BookingResponse

from app.services.socket_service import emit_seat_status_changed
from sqlalchemy.orm import selectinload
from fastapi import Query

router = APIRouter()

logger = logging.getLogger(__name__)

HOLD_DURATION = 5
@router.post(
    "/",
    response_model=BookingResponse,
    status_code=201
)
def create_booking(
    payload: BookingCreate,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user)
):

    try:

        # 1. Validate showtime

        showtime = db.get(
            Showtime,
            payload.showtime_id
        )

        if showtime is None:
            raise HTTPException(
                status_code=404,
                detail="Showtime not found"
            )

        if showtime.start_time <= datetime.now(timezone.utc):
            raise HTTPException(
                status_code=409,
                detail="Showtime has already started"
            )

        screen = db.get(Screen, showtime.screen_id)

        if screen is None or not screen.is_active:
            raise HTTPException(
                status_code=409,
                detail="Screen is unavailable"
            )

        # 2. Acquire row-level locks

        seats = db.execute(
            select(ShowtimeSeat)
            .where(
                ShowtimeSeat.showtime_id == payload.showtime_id,
                ShowtimeSeat.id.in_(payload.showtime_seat_ids)
            )
            .order_by(ShowtimeSeat.id)
            .with_for_update()
            .execution_options(populate_existing=True)
        ).scalars().all()

        # 3. Validate requested seats

        if len(seats) != len(payload.showtime_seat_ids):
            raise HTTPException(
                status_code=404,
                detail="One or more seats do not exist"
            )

        # Calculate time after acquiring locks

        now = datetime.now(timezone.utc)

        if showtime.start_time <= now:
            raise HTTPException(
                status_code=409,
                detail="Showtime has already started"
            )

      # 4. Validate physical seat availability  

        active_seat_ids = set(
            db.execute(
                select(Seat.id)
                .where(
                    Seat.id.in_([seat.seat_id for seat in seats]),
                    Seat.is_active.is_(True)
                )
            ).scalars().all()
        )

        unavailable_seats = []

        for seat in seats:

            if (
                seat.status != "AVAILABLE"
                or seat.current_booking_id is not None
                or seat.seat_id not in active_seat_ids
            ):
                unavailable_seats.append(seat.id)

        if unavailable_seats:
            raise HTTPException(
                status_code=409,
                detail={
                    "message": "Some seats are unavailable",
                    "seat_ids": unavailable_seats
                }
            )

        # 5. Calculate booking amount

        total_amount = sum(
            (seat.price for seat in seats),
            Decimal("0.00")
        )

        expires_at = now + timedelta(
            minutes=HOLD_DURATION
        )

        # 6. Create booking

        booking = Booking(
            user_id=current_user.id,
            showtime_id=payload.showtime_id,
            total_amount=total_amount,
            status=BookingStatus.PENDING.value,
            expires_at=expires_at
        )

        db.add(booking)

        db.flush()

        # 7. Hold seats and create BookingSeat records

        updated_seats = []

        for seat in seats:

            seat.status = "HELD"
            seat.hold_expires_at = expires_at
            
            # New change
            seat.current_booking_id = booking.id

            booking_seat = BookingSeat(
                booking_id=booking.id,
                showtime_seat_id=seat.id,
                price=seat.price
            )

            db.add(booking_seat)

            updated_seats.append({
                "showtime_seat_id": seat.id,
                "status": "HELD",
                "hold_expires_at": expires_at.isoformat()
            })

        # 8. Flush and prepare response

        db.flush()

        db.refresh(booking)

        response = BookingResponse.model_validate(booking)

        # 9. Commit transaction

        db.commit()

    except HTTPException:

        db.rollback()
        raise

    except Exception:

        db.rollback()

        logger.exception("Booking creation failed")

        raise HTTPException(
            status_code=500,
            detail="Unable to create booking"
        )

    # 10. Broadcast only after successful commit

    try:

        emit_seat_status_changed(
            payload.showtime_id,
            updated_seats
        )

    except Exception:

        logger.exception(
            "Booking created but Socket.IO broadcast failed"
        )

    # 11. Return booking response

    return response

@router.get(
    "/my-bookings",
    response_model=list[BookingResponse],
    status_code=200
)
def get_my_bookings(
    skip: int = Query(default=0, ge=0),
    limit: int = Query(default=20, ge=1, le=100),
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user)
):
    bookings = db.execute(
        select(Booking)
        .where(
            Booking.user_id == current_user.id
        )
        .options(
            selectinload(Booking.booking_seats)
        )
        .order_by(
            Booking.created_at.desc(),
            Booking.id.desc()
        )
        .offset(skip)
        .limit(limit)
    ).scalars().all()

    return bookings


@router.get(
    "/{booking_id}",
    response_model=BookingResponse,
    status_code=200
)
def get_booking(
    booking_id: int,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user)
):

    booking = db.execute(
        select(Booking)
        .where(
            Booking.id == booking_id,
            Booking.user_id == current_user.id
        )
        .options(
            selectinload(Booking.booking_seats)
        )
    ).scalar_one_or_none()

    if booking is None:
        raise HTTPException(
            status_code=404,
            detail="Booking not found"
        )

    return booking

@router.post(
    "/{booking_id}/cancel",
    response_model=BookingResponse,
    status_code=200
)
def cancel_booking(
    booking_id: int,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user)
):

    try:

        # 1. Find booking and acquire row-level lock

        booking = db.execute(
            select(Booking)
            .where(
                Booking.id == booking_id,
                Booking.user_id == current_user.id
            )
            .with_for_update()
            .execution_options(populate_existing=True)
        ).scalar_one_or_none()

        if booking is None:
            raise HTTPException(
                status_code=404,
                detail="Booking not found"
            )

        # 2. Validate booking status

        if booking.status != BookingStatus.PENDING.value:
            raise HTTPException(
                status_code=409,
                detail="Only pending bookings can be cancelled"
            )

        # 3. Fetch associated seat IDs

        seat_ids = db.execute(
            select(BookingSeat.showtime_seat_id)
            .where(
                BookingSeat.booking_id == booking.id
            )
        ).scalars().all()

        # 4. Acquire row-level locks on seats

        seats = db.execute(
            select(ShowtimeSeat)
            .where(
                ShowtimeSeat.id.in_(seat_ids),
                ShowtimeSeat.showtime_id == booking.showtime_id
            )
            .order_by(ShowtimeSeat.id)
            .with_for_update()
            .execution_options(populate_existing=True)
        ).scalars().all()

        # 5. Validate expiration

        now = datetime.now(timezone.utc)

        if booking.expires_at <= now:
            raise HTTPException(
                status_code=409,
                detail="Booking hold has expired"
            )

        # 6. Validate seat consistency

        if not seat_ids or len(seats) != len(seat_ids):
            raise HTTPException(
                status_code=409,
                detail="Booking seat records are inconsistent"
            )

        for seat in seats:

            if (
                seat.status != "HELD"
                or seat.current_booking_id != booking.id
                or seat.hold_expires_at != booking.expires_at
            ):
                raise HTTPException(
                    status_code=409,
                    detail="Booking seat state is inconsistent"
                )

        # 7. Release all held seats

        updated_seats = []

        for seat in seats:

            seat.status = "AVAILABLE"
            seat.hold_expires_at = None
            # New change
            seat.current_booking_id = None
            updated_seats.append({
                "showtime_seat_id": seat.id,
                "status": "AVAILABLE",
                "hold_expires_at": None
            })

        # 8. Update booking status

        booking.status = BookingStatus.CANCELLED.value

        showtime_id = booking.showtime_id

        # 9. Prepare response

        db.flush()

        db.refresh(booking)

        response = BookingResponse.model_validate(booking)

        # 10. Commit transaction

        db.commit()

    except HTTPException:

        db.rollback()
        raise

    except Exception:

        db.rollback()

        logger.exception("Booking cancellation failed")

        raise HTTPException(
            status_code=500,
            detail="Unable to cancel booking"
        )

    # 11. Broadcast after successful commit

    try:

        emit_seat_status_changed(
            showtime_id,
            updated_seats
        )

    except Exception:

        logger.exception(
            "Booking cancelled but Socket.IO broadcast failed"
        )

    return response