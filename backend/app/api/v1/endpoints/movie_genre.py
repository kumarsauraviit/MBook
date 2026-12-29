
from fastapi import APIRouter, Depends, HTTPException, status
from sqlalchemy import select
from sqlalchemy.orm import Session

from app.db.session import get_db
from app.models.movie import Movie
from app.models.genres import Genre
from app.models.user import User

from app.schemas.movie_genre import MovieGenreCreate, MovieGenreResponse
from app.schemas.genre import GenreResponse

from app.api.dependencies import get_current_user


router = APIRouter()


# Add genres to a movie
@router.post(
    "/add/{movie_id}",
    response_model=MovieGenreResponse,
    status_code=status.HTTP_201_CREATED
)
def add_movie_genres(
    movie_id: int,
    genre_data: MovieGenreCreate,
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db)
):

    movie = db.scalar(
        select(Movie).where(
            Movie.id == movie_id,
            Movie.created_by_id == current_user.id
        )
    )

    if not movie:
        raise HTTPException(
            status_code=404,
            detail="Movie not found"
        )

    genres = db.scalars(
        select(Genre).where(
            Genre.id.in_(genre_data.genre_ids)
        )
    ).all()

    if len(genres) != len(set(genre_data.genre_ids)):
        raise HTTPException(
            status_code=404,
            detail="One or more genres not found"
        )

    existing_genre_ids = {genre.id for genre in movie.genres}

    for genre in genres:
        if genre.id not in existing_genre_ids:
            movie.genres.append(genre)

    db.commit()
    db.refresh(movie)

    return {"genres": movie.genres}


# Get all genres associated with a movie
@router.get(
    "/{movie_id}",
    response_model=MovieGenreResponse
)
def get_movie_genres(
    movie_id: int,
    db: Session = Depends(get_db)
):

    movie = db.scalar(
        select(Movie).where(Movie.id == movie_id)
    )

    if not movie:
        raise HTTPException(
            status_code=404,
            detail="Movie not found"
        )

    return {"genres": movie.genres}
