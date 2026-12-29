from datetime import date, datetime
from sqlalchemy import ForeignKey
from sqlalchemy import Boolean, Date, DateTime, Integer, String, Text, func
from sqlalchemy.orm import Mapped, mapped_column, relationship

from app.db.base import Base


class Movie(Base):
    __tablename__ = "movies"
    created_by_id: Mapped[int] = mapped_column(
    ForeignKey("users.id"),
    nullable=False
)
    id: Mapped[int] = mapped_column(
        Integer,
        primary_key=True,
        index=True,
    )
    title: Mapped[str] = mapped_column(
        String(255),
        nullable=False,
    )
    description: Mapped[str | None] = mapped_column(
        Text,
        nullable=True,
    )
    duration: Mapped[int] = mapped_column(
        Integer,
        nullable=False,
    )
    language: Mapped[str] = mapped_column(
        String(50),
        nullable=False,
    )
    release_date: Mapped[date] = mapped_column(
        Date,
        nullable=False,
    )
    poster_url: Mapped[str | None] = mapped_column(
        String(500),
        nullable=True,
    )
    is_active: Mapped[bool] = mapped_column(
        Boolean,
        default=True,
        nullable=False,
    )
    created_at: Mapped[datetime] = mapped_column(
        DateTime(timezone=True),
        server_default=func.now(),
        nullable=False,
    )
    created_by = relationship("User")
    genres = relationship(
        "Genre",
        secondary="movie_genres",
        back_populates="movies",
    )
    showtimes = relationship(
        "Showtime",
        back_populates="movie",
        cascade="all, delete-orphan",
    )
