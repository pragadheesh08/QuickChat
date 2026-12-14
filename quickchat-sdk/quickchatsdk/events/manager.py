from collections import defaultdict
from enum import Enum
from typing import Callable

from websockets import ConnectionClosed

from generated.quickchat_client.models.notify_models import NotificationPayload, SubscriptionRequest
from quickchatsdk.core.client import QuickchatClient


class Event(Enum):
    CHAT_MESSAGE_IN = "CHAT_MESSAGE_IN"
    CHAT_FILE_IN = "CHAT_FILE_IN"


class EventManager:
    def __init__(self) -> None:
        self._isconnected = False
        self.subscriptions: defaultdict[str, list[Callable[[str, str], str]]] = defaultdict()

    def add_subscription(self, event: Event, handler: Callable[[str, str], str]):
        self.subscriptions[event.value].append(handler)

    async def _listen(self):
        try:
            async for message in self.ws:
                await self.handle_message(message)

        except ConnectionClosed:
            self.connected = False

    async def handle_message(self, message):
        """Decode and dispatch incoming messages."""
        try:
            payload = NotificationPayload.model_validate_json(message)

            for handler in self.subscriptions[payload.type]:
                handler(payload.type, payload.content)

        except Exception as e:
            print(e)

    async def connect(self, client: QuickchatClient):
        try:
            self.ws = await client.websocket("/api/v1/notify/events")

            await self.ws.send(
                SubscriptionRequest(subscriptions=set(self.subscriptions.keys())).model_dump_json()
            )
            self._isconnected = True

            print("Connected!")
        except Exception as e:
            print("Erorr:", e)
