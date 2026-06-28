from fastapi import FastAPI

from quickchat.api.v1.auth import router as v1auth
from quickchat.api.v1.chat import router as v1chat
from quickchat.api.v1.notify import router as v1notify
from quickchat.services.notifications.chat import setup_chat_notifications


def setup_routers(app: FastAPI):
    app.include_router(v1auth)
    app.include_router(v1chat)
    app.include_router(v1notify)


def setup(app: FastAPI):
    setup_routers(app)
    setup_chat_notifications()
