from fastapi import Query
from sqlalchemy import select, func
from app.models.genres import Genre
from fastapi import APIRouter, Depends, HTTPException, status
from app.schemas.movie import MovieCreate, MovieResponse,MovieUpdate
from app.api.dependencies import get_current_user
from app.db.session import get_db
from app.models.user import User
from app.models.movie import Movie
from sqlalchemy.orm import Session
router=APIRouter()
@router.post("/add",response_model=MovieResponse,status_code=201)
def create_movie(
movie_data:MovieCreate,
current_user: User = Depends(get_current_user),
db:Session=Depends(get_db)
):
   new_movie = Movie(
    **movie_data.model_dump(),
    created_by_id=current_user.id
)
   db.add(new_movie)
   db.commit()
   db.refresh(new_movie)
   return new_movie

@router.get("/{movie_id}",response_model=MovieResponse)
def get_movie_by_id(
    movie_id:int,
    db: Session = Depends(get_db)
): 
    statement = select(Movie).where(
        Movie.id == movie_id,
        Movie.is_active == True
    )
    movie = db.execute(statement).scalar_one_or_none()

    if movie is None:
        raise HTTPException(
            status_code=404,
            detail="Movie not found"
        )

    return movie
   

@router.delete("/{movie_id}", status_code=204)
def delete_movie(
    movie_id: int,
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db)
):
    statement = select(Movie).where(
        Movie.id == movie_id,
        Movie.is_active == True,
        Movie.created_by_id == current_user.id
    )

    movie = db.execute(statement).scalar_one_or_none()

    if movie is None:
        raise HTTPException(
            status_code=404,
            detail="Movie not found"
        )

    movie.is_active = False
    db.commit()

    return None


@router.patch("/{movie_id}",response_model=MovieResponse)
def update_movie(
    movie_id: int,
    movie_data: MovieUpdate,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user)
):
    statement = select(Movie).where(
        Movie.id == movie_id,
        Movie.created_by_id == current_user.id,
        Movie.is_active == True
    )
    movie = db.execute(statement).scalar_one_or_none()
    if movie is None:
        raise HTTPException(
            status_code=404,
            detail="Movie not found"
        )
    update_data = movie_data.model_dump(exclude_unset=True)
    
    for field, value in update_data.items():
        setattr(movie, field, value)

    db.commit()
    db.refresh(movie)

    return movie


@router.get('/',response_model=list[MovieResponse])
def get_all_movies(
    search: str | None = None,
    language: str | None = None,
    genre: str | None = None,
    page: int = Query(1, ge=1),
    page_size: int = Query(10, ge=1, le=100),
    db: Session = Depends(get_db)
):
    statement = select(Movie).where(Movie.is_active.is_(True))
    if search:
        statement = statement.where(
            Movie.title.ilike(f"%{search}%")
        )
    if language:
        statement = statement.where(
            Movie.language.ilike(language)
        )
    if genre:
        statement = statement.where(
            Movie.genres.any(Genre.name.ilike(genre))
        )
    offset = (page - 1) * page_size
    statement = statement.order_by(Movie.title).offset(offset).limit(page_size)

    result = db.execute(statement)

    return result.scalars().all()