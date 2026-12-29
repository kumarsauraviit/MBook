
from fastapi import APIRouter, Depends, HTTPException, status
from sqlalchemy import select
from sqlalchemy.exc import IntegrityError
from sqlalchemy.orm import Session

from app.db.session import get_db
from app.models.genres import Genre
from app.schemas.genre import GenreCreate, GenreUpdate, GenreResponse
from app.models.user import User
from app.api.dependencies import get_current_user


router = APIRouter(prefix="/genres", tags=["Genres"])


@router.post(
    "",
    response_model=GenreResponse,
    status_code=status.HTTP_201_CREATED,
)
def create_genre(
    genre_data: GenreCreate,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user),
):
    existing_genre = db.scalar(
        select(Genre).where(Genre.name.ilike(genre_data.name))
    )

    if existing_genre:
        raise HTTPException(
            status_code=status.HTTP_409_CONFLICT,
            detail="Genre already exists",
        )

    new_genre = Genre(name=genre_data.name.strip())

    db.add(new_genre)

    try:
        db.commit()
        db.refresh(new_genre)
    except IntegrityError:
        db.rollback()
        raise HTTPException(
            status_code=status.HTTP_409_CONFLICT,
            detail="Genre already exists",
        )

    return new_genre


@router.get("", response_model=list[GenreResponse])
def get_all_genres(db: Session = Depends(get_db)):
    genres = db.scalars(
        select(Genre).order_by(Genre.name)
    ).all()

    return genres


@router.get("/{genre_id}", response_model=GenreResponse)
def get_genre(
    genre_id: int,
    db: Session = Depends(get_db),
):
    genre = db.scalar(
        select(Genre).where(Genre.id == genre_id)
    )

    if not genre:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Genre not found",
        )

    return genre


@router.patch("/{genre_id}", response_model=GenreResponse)
def update_genre(
    genre_id: int,
    genre_data: GenreUpdate,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user),
):
    genre = db.scalar(
        select(Genre).where(Genre.id == genre_id)
    )

    if not genre:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Genre not found",
        )

    genre.name = genre_data.name.strip()

    try:
        db.commit()
        db.refresh(genre)
    except IntegrityError:
        db.rollback()
        raise HTTPException(
            status_code=status.HTTP_409_CONFLICT,
            detail="Genre name already exists",
        )

    return genre


@router.delete("/{genre_id}", status_code=status.HTTP_204_NO_CONTENT)
def delete_genre(
    genre_id: int,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user),
):
    genre = db.scalar(
        select(Genre).where(Genre.id == genre_id)
    )

    if not genre:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Genre not found",
        )

    if genre.movies:
        raise HTTPException(
            status_code=status.HTTP_409_CONFLICT,
            detail="Cannot delete a genre associated with movies",
        )

    db.delete(genre)
    db.commit()
