from decimal import Decimal

from sqlalchemy import (
    Integer,
    ForeignKey,
    Numeric,
    UniqueConstraint
)
from sqlalchemy.orm import Mapped, mapped_column, relationship

from app.db.base import Base


class BookingSeat(Base):

    __tablename__ = "booking_seats"

    __table_args__ = (
        UniqueConstraint(
            "booking_id",
            "showtime_seat_id",
            name="uq_booking_showtime_seat"
        ),
    )

    id: Mapped[int] = mapped_column(
        Integer,
        primary_key=True
    )

    booking_id: Mapped[int] = mapped_column(
        ForeignKey("bookings.id"),
        nullable=False
    )

    showtime_seat_id: Mapped[int] = mapped_column(
        ForeignKey("showtime_seats.id"),
        nullable=False,
        index=True
    )

    price: Mapped[Decimal] = mapped_column(
        Numeric(10, 2),
        nullable=False
    )

    booking = relationship(
        "Booking",
        back_populates="booking_seats"
    )

    showtime_seat = relationship(
        "ShowtimeSeat"
    )