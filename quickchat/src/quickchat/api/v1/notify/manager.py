from asyncio import Queue
from collections import defaultdict

from quickchat.api.v1.notify.models import NotificationEvent


class ConnectionManager:
    def __init__(self):
        self.mailbox: defaultdict[str, Queue[NotificationEvent]] = defaultdict(None)
        self.subscriptions: defaultdict[str, set[str]] = defaultdict(set)
        self.connections: defaultdict[str, set[str]] = defaultdict(set)

    def connect(
        self,
        mailbox: Queue[NotificationEvent],
        connection_id: str,
        user_id: str,
        subscriptions: set[str],
    ):
        self.mailbox[connection_id] = mailbox
        self.subscriptions[connection_id] = subscriptions
        self.connections[user_id].add(connection_id)

    def disconnect(self, user_id, connection_id):
        del self.mailbox[connection_id]
        del self.subscriptions[connection_id]
        self.connections[user_id].add(connection_id)

    async def notify(self, notification: NotificationEvent):
        for user in notification.to_users:
            for connection in self.connections[user]:
                if notification.payload.type in self.subscriptions[connection]:
                    await self.mailbox[connection].put(notification)
                    print("added to mailbox:", connection)


notificationManager = ConnectionManager()
