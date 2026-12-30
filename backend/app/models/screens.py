from sqlalchemy import ForeignKey, Integer, String, Boolean
from sqlalchemy.orm import Mapped, mapped_column, relationship

from app.db.base import Base


class Screen(Base):
    __tablename__ = "screens"

    id: Mapped[int] = mapped_column(
        Integer,
        primary_key=True,
        index=True,
    )
    theatre_id: Mapped[int] = mapped_column(
        ForeignKey("theatres.id", ondelete="CASCADE"),
        nullable=False,
        index=True,
    )
    name: Mapped[str] = mapped_column(
        String(100),
        nullable=False,
    )
    total_seats: Mapped[int] = mapped_column(
        Integer,
        nullable=False,
    )
    is_active:Mapped[bool]=mapped_column(
        Boolean,
        nullable=False,
    )

    theatre = relationship("Theatre", back_populates="screens")
    seats = relationship(
        "Seat",
        back_populates="screen",
        cascade="all, delete-orphan",
    )
    showtimes = relationship(
        "Showtime",
        back_populates="screen",
        cascade="all, delete-orphan",
    )
