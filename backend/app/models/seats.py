from sqlalchemy import ForeignKey, Integer, String, UniqueConstraint,Boolean
from sqlalchemy.orm import Mapped, mapped_column, relationship

from app.db.base import Base


class Seat(Base):
    __tablename__ = "seats"
    __table_args__ = (
        UniqueConstraint("screen_id", "row_label", "seat_number", name="uq_screen_row_seat"),
    )
   

    id: Mapped[int] = mapped_column(
        Integer,
        primary_key=True,
        index=True,
    )
    screen_id: Mapped[int] = mapped_column(
        ForeignKey("screens.id", ondelete="CASCADE"),
        nullable=False,
        index=True,
    )
    row_label: Mapped[str] = mapped_column(
        String(10),
        nullable=False,
    )
    is_active:Mapped[bool]=mapped_column(
        Boolean,
        nullable=False,
    )
    seat_number: Mapped[int] = mapped_column(
        Integer,
        nullable=False,
    )
    seat_type: Mapped[str] = mapped_column(
        String(50),
        nullable=False,
    )

    screen = relationship("Screen", back_populates="seats")
    showtime_seats = relationship(
        "ShowtimeSeat",
        back_populates="seat",
        cascade="all, delete-orphan",
    )
