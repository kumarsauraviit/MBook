from fastapi import APIRouter
from app.api.v1.endpoints import health,auth,movie,theatre,screen,genre, movie_genre,showtime,screen,seat,showtime_seats,bookings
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
    tags=["genre"]
)
api_router.include_router(
    movie_genre.router,
    prefix="/movie-genre",
    tags=["Movie Genres"]
)
api_router.include_router(
    showtime.router,
    prefix="/showtime",
    tags=["Showtime"]
)
api_router.include_router(
    screen.router,
    prefix="/screen",
    tags=["Screen"]
)
api_router.include_router(
    seat.router,
    prefix="/seat",
    tags=["Seat"]
)
api_router.include_router(
    showtime_seats.router,
    prefix="/showtime_seats",
    tags=["showtime_seats"]
)
api_router.include_router(
    bookings.router,
    prefix="/bookings",
    tags=["bookings"]
)