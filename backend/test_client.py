import asyncio
import socketio

sio=socketio.AsyncClient()

@sio.event
async def connect():
    print("Connected to MBook server")


@sio.event
async def disconnect():
    print("Disconnected from MBook server")

async def main():
    await sio.connect("http://localhost:5000")
    response=await sio.call(
        "join_showtime",
        {"showtime_id": 101}
    )
    print(response)

    await asyncio.sleep(5)

    response = await sio.call(
        "leave_showtime",
        {"showtime_id": 101}
    )

    print(response)

    await sio.disconnect()

asyncio.run(main())