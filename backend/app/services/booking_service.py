import logging

from datetime import datetime, timezone

from sqlalchemy import select

from app.db.session import SessionLocal

from app.models.bookings import Booking, BookingStatus
from app.models.booking_seats import BookingSeat
from app.models.showtime_seats import ShowtimeSeat


logger = logging.getLogger(__name__)

def expire_pending_bookings(batch_size: int = 50):

    events = []

    with SessionLocal() as db:

        try:

            now = datetime.now(timezone.utc)

            # 1. Find expired pending bookings

            bookings = db.execute(
                select(Booking)
                .where(
                    Booking.status == BookingStatus.PENDING.value,
                    Booking.expires_at <= now
                )
                .order_by(
                    Booking.expires_at,
                    Booking.id
                )
                .limit(batch_size)
                .with_for_update(skip_locked=True)
            ).scalars().all()

            # 2. Fetch and lock all associated seats
            # in ascending ID order

            booking_ids = [booking.id for booking in bookings]

            if not booking_ids:
                db.rollback()
                return []

            booking_seats = db.execute(
                select(BookingSeat)
                .where(
                    BookingSeat.booking_id.in_(booking_ids)
                )
            ).scalars().all()

            seat_ids = {
                item.showtime_seat_id
                for item in booking_seats
            }

            seats = db.execute(
                select(ShowtimeSeat)
                .where(ShowtimeSeat.id.in_(seat_ids))
                .order_by(ShowtimeSeat.id)
                .with_for_update()
            ).scalars().all()

            seat_map = {
                seat.id: seat
                for seat in seats
            }

            booking_seat_map = {}

            for item in booking_seats:

                booking_seat_map.setdefault(
                    item.booking_id, []
                ).append(item.showtime_seat_id)

            # 3. Process each expired booking

            for booking in bookings:

                reserved_ids = booking_seat_map.get(
                    booking.id, []
                )

                reserved_seats = [
                    seat_map.get(seat_id)
                    for seat_id in reserved_ids
                ]

                # Validate the entire booking before
                # releasing any of its seats

                if not reserved_seats or any(
                    seat is None
                    or seat.showtime_id != booking.showtime_id
                    or seat.status != "HELD"
                    or seat.current_booking_id != booking.id
                    or seat.hold_expires_at != booking.expires_at
                    for seat in reserved_seats
                ):

                    logger.error(
                        "Inconsistent seat state for booking %s",
                        booking.id
                    )

                    continue

                updated_seats = []

                # 4. Release reserved seats

                for seat in reserved_seats:

                    seat.status = "AVAILABLE"
                    seat.hold_expires_at = None
                    # New change
                    seat.current_booking_id = None
                    updated_seats.append({
                        "showtime_seat_id": seat.id,
                        "status": "AVAILABLE",
                        "hold_expires_at": None
                    })

                # 5. Mark booking as expired

                booking.status = BookingStatus.EXPIRED.value

                events.append({
                    "showtime_id": booking.showtime_id,
                    "seats": updated_seats
                })

            # 6. Commit transaction

            db.commit()

            return events

        except Exception:

            db.rollback()

            logger.exception(
                "Booking expiration failed"
            )

            raise