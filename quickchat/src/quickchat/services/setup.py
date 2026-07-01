from fastapi import FastAPI

from quickchat.api.v1.auth import router as v1auth
from quickchat.api.v1.chat import router as v1chat
from quickchat.api.v1.file import router as v1file
from quickchat.api.v1.file import transferManager
from quickchat.api.v1.notify import router as v1notify
from quickchat.config import settings
from quickchat.services.notifications.chat import setup_chat_notifications
from quickchat.services.notifications.file import setup_file_notifications


def setup_routers(app: FastAPI):
    app.include_router(v1auth)
    app.include_router(v1chat)
    app.include_router(v1notify)
    app.include_router(v1file)


def setup(app: FastAPI):
    setup_routers(app)

    setup_chat_notifications()

    setup_file_notifications()
    transferManager.tempdir = settings.TEMP_PATH
