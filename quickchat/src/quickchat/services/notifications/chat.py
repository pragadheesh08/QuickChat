from quickchat.api.v1.chat.hooks import ChatHooks, setHooks
from quickchat.api.v1.chat.models import MessageResponse
from quickchat.api.v1.notify import notificationManager
from quickchat.api.v1.notify.models import NotificationEvent, NotificationPayload


class ChatNotifications(ChatHooks):
    async def on_send_message(self, message: MessageResponse, to_uid: str):

        event = NotificationEvent(
            to_users={to_uid},
            payload=NotificationPayload(type="CHAT_MESSAGE_IN", content=message.model_dump_json()),
        )
        await notificationManager.notify(event)


chatNotifications = ChatNotifications()


def setup_chat_notifications():
    setHooks(chatNotifications)
