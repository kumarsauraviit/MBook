from decimal import Decimal
from enum import Enum

from sqlalchemy import ForeignKey, Integer, Numeric, String, UniqueConstraint
from sqlalchemy.orm import Mapped, mapped_column, relationship
from datetime import datetime
from sqlalchemy import DateTime
from app.db.base import Base


class ShowtimeSeatStatus(str, Enum):
    AVAILABLE = "AVAILABLE"
    HELD = "HELD"
    BOOKED = "BOOKED"


class ShowtimeSeat(Base):
    __tablename__ = "showtime_seats"
    __table_args__ = (
        UniqueConstraint("showtime_id", "seat_id", name="uq_showtime_seat"),
    )

    id: Mapped[int] = mapped_column(
        Integer,
        primary_key=True,
        index=True,
    )
    showtime_id: Mapped[int] = mapped_column(
        ForeignKey("showtimes.id", ondelete="CASCADE"),
        nullable=False,
        index=True,
    )
    seat_id: Mapped[int] = mapped_column(
        ForeignKey("seats.id", ondelete="CASCADE"),
        nullable=False,
        index=True,
    )
    current_booking_id: Mapped[int | None] = mapped_column(
    ForeignKey("bookings.id"),
    nullable=True,
    index=True
)
    status: Mapped[str] = mapped_column(
        String(20),
        default=ShowtimeSeatStatus.AVAILABLE.value,
        nullable=False,
    )
    price: Mapped[Decimal] = mapped_column(
        Numeric(10, 2),
        nullable=False,
    )

    hold_expires_at: Mapped[datetime | None] = mapped_column(
    DateTime(timezone=True),
    nullable=True
)

    showtime = relationship("Showtime", back_populates="showtime_seats")
    seat = relationship("Seat", back_populates="showtime_seats")
