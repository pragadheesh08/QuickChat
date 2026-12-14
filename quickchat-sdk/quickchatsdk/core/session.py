import httpx

from generated.quickchat_client.client import Client


class SessionManager:
    def __init__(self, base_url: str):
        self.http = httpx.AsyncClient(base_url=base_url)

        self.client = Client(
            base_url=base_url,
        )

        self.client.set_async_httpx_client(self.http)

    @property
    def cookies(self):
        return self.http.cookies

    def cookie_header(self):
        return "; ".join(f"{k}={v}" for k, v in self.cookies.items())
