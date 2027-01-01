import asyncio
import socketio

sio = socketio.AsyncClient()

SHOWTIME_ID = 101


@sio.event
async def connect():

    print("Connected")

    # response = await sio.call(
    #     "join_showtime",
    #     {"showtime_id": SHOWTIME_ID}
    # )

    # print(response)


@sio.event
async def disconnect():
    print("Disconnected")


@sio.on("seats_status_changed")
async def seat_status_changed(data):

    print("Seat status updated:")
    print(data)


async def main():

    await sio.connect("http://localhost:5000")

    await sio.wait()


asyncio.run(main())