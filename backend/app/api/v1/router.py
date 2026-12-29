from fastapi import APIRouter
from app.api.v1.endpoints import health,auth,movie,theatre,screen,genre, movie_genre
api_router = APIRouter()

api_router.include_router(
    health.router,
    tags=["Health"]
)
api_router.include_router(
    auth.router,
    prefix="/auth",
    tags=["Authentication"]
)
api_router.include_router(
    movie.router,
    prefix="/movie",
    tags=["movie"]
)
api_router.include_router(
    theatre.router,
    prefix="/theatre",
    tags=["theatre"]
)

api_router.include_router(
    screen.router,
    prefix="/screen",
    tags=["screen"]
)
api_router.include_router(
    genre.router,
    prefix="/genre",
    tags=["screen"]
)
api_router.include_router(
    movie_genre.router,
    prefix="/movie-genre",
    tags=["Movie Genres"]
)