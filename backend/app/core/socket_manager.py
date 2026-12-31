import socketio
from anyio import to_thread
from app.services.showtime_service import showtime_exists
sio = socketio.AsyncServer(
    async_mode="asgi"
)


@sio.event
async def connect(sid, environ, auth):
    print(f"Client connected: {sid}")


@sio.event
async def disconnect(sid, reason):
    print(f"Client disconnected: {sid}")

# 2. Implement room management

@sio.on("join_showtime")
async def join_showtime(sid,data):
    showtime_id=data.get("showtime_id") if isinstance(data,dict) else None
    if type(showtime_id) is not int or showtime_id<=0:
        return {
            "success":False,
            "message":"Invalid showtime_id"
        }
    exists=await to_thread.run_sync(showtime_exists,showtime_id)
    if not exists:
        return {
            "success": False,
            "message": "Showtime not found"
        }
        room = f"showtime_{showtime_id}"

    await sio.enter_room(sid, room)

    return {
        "success": True,
        "room": room
    }
    room=f"showtime_{showtime_id}"
    await sio.enter_room(sid,room)
    print(f"{sid} joined {room}")
    return {
        "success":True,
        "room":room
    }




@sio.on("leave_showtime")
async def leave_showtime(sid,data):

    showtime_id = data.get("showtime_id") if isinstance(data, dict) else None

    if type(showtime_id) is not int or showtime_id <= 0:
        return {
            "success": False,
            "message": "Invalid showtime_id"
        }

    room = f"showtime_{showtime_id}"

    await sio.leave_room(sid, room)

    print(f"{sid} left {room}")

    return {
        "success": True,
        "room": room
    }
