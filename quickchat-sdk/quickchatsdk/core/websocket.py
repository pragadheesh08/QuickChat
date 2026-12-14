from websockets.asyncio.client import connect


class WebsocketManager:
    def __init__(self, session):
        self.session = session

    async def connect(self, path):

        ws_url = self.session.client.base_url.replace("https://", "wss://").replace(
            "http://", "ws://"
        )

        return await connect(
            ws_url + path,
            additional_headers={"Cookie": self.session.cookie_header()},
        )
