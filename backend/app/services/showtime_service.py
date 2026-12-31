from app.db.session import SessionLocal
from app.models.showtimes import Showtime


def showtime_exists(showtime_id: int) -> bool:

    with SessionLocal() as db:
        showtime = db.get(Showtime, showtime_id)

        return showtime is not None