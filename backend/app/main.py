import asyncio
import socketio

from contextlib import asynccontextmanager, suppress

from fastapi import FastAPI

from app.api.v1.router import api_router
from app.core.config import settings
from app.core.socket_manager import sio

from app.workers.booking_expiry_worker import (
    booking_expiry_worker
)


@asynccontextmanager
async def lifespan(app: FastAPI):

    # Startup

    expiry_task = asyncio.create_task(
        booking_expiry_worker()
    )

    try:

        yield

    finally:

        # Shutdown

        expiry_task.cancel()

        with suppress(asyncio.CancelledError):

            await expiry_task


app = FastAPI(
    title=settings.APP_NAME,
    version=settings.APP_VERSION,
    debug=settings.DEBUG,
    lifespan=lifespan
)


app.include_router(
    api_router,
    prefix="/api/v1"
)


socket_app = socketio.ASGIApp(
    socketio_server=sio,
    other_asgi_app=app
)