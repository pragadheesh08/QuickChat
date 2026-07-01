from quickchat.api.v1.file.hooks import FileHooks, setHooks
from quickchat.api.v1.file.models import FileDownloadLink
from quickchat.api.v1.notify import notificationManager
from quickchat.api.v1.notify.models import NotificationEvent, NotificationPayload


class FileNotifications(FileHooks):
    async def on_receive_file(self, link: FileDownloadLink, to_id: str):
        event = NotificationEvent(
            to_users={to_id},
            payload=NotificationPayload(type="CHAT_FILE_IN", content=link.model_dump_json()),
        )
        await notificationManager.notify(event)


fileNotifications = FileNotifications()


def setup_file_notifications():
    setHooks(fileNotifications)
