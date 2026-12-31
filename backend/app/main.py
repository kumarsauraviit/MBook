from fastapi import FastAPI
from app.api.v1.router import api_router
from app.core.config import settings
from app.core.socket_manager import sio
import socketio

app = FastAPI(
    title=settings.APP_NAME,
    version=settings.APP_VERSION,
    debug=settings.DEBUG
)

app.include_router(
    api_router,
    prefix="/api/v1"
)

socket_app = socketio.ASGIApp(
    sio,
    other_asgi_app=app
)