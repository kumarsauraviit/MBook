from functools import partial
from anyio import from_thread

from app.core.socket_manager import sio

def emit_seat_status_changed(
    showtime_id:int,
    seats:list[dict]
):
    room=f"showtime_{showtime_id}"
    payload = {
        "showtime_id": showtime_id,
        "seats": seats
    }
    from_thread.run(
        partial(
            sio.emit,
            "seats_status_changed",
            payload,
            room=room
        )
    )