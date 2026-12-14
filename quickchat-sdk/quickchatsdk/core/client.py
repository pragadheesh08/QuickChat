from typing import Optional

from quickchatsdk.settings import settings

from .auth import AuthManager
from .session import SessionManager
from .websocket import WebsocketManager


class QuickchatClient:
    def __init__(self, base_url: Optional[str] = None):
        if not base_url:
            base_url = settings.QUICKCHAT_HOST

        self.session = SessionManager(base_url)

        self.auth = AuthManager(self.session)
        self.ws = WebsocketManager(self.session)

    async def login(self, username: str, password: str):
        return await self.auth.login(username, password)

    async def logout(self):
        return await self.auth.logout()

    async def me(self):
        return await self.auth.me()

    def websocket(self, path: str):
        return self.ws.connect(path)
