import secrets
import uuid
from collections import defaultdict
from datetime import datetime, timedelta, timezone
from pathlib import Path

from quickchat.api.v1.file.hooks import getHooks
from quickchat.api.v1.file.models import FileDownloadLink, FileUploadGateway
from quickchat.config import settings
from quickchat.db.chat.conversation import Conversation
from quickchat.db.chat.service import send_message_to_id


def _generate_url():
    return secrets.token_urlsafe(32)


class TransferManager:
    def __init__(self) -> None:
        self._tempdir = ""
        self._gateways: defaultdict[str, FileUploadGateway] = defaultdict()
        self._files: defaultdict[str, tuple[str, str]] = defaultdict()
        self._mailbox: defaultdict[str, set[str]] = defaultdict(set)

    async def create_upload_gateway(self, conversation: Conversation, file_name: str):

        now = datetime.now(timezone.utc)
        gateway = FileUploadGateway(
            conv_id=conversation.id,
            to_uid=conversation.to_user,
            from_uid=conversation.from_user,
            filename=file_name,
            expires=(now + timedelta(minutes=settings.URL_TIMEOUT_MINUTES)),
        )

        url = _generate_url()

        self._gateways[url] = gateway

        return url

    def get_file_req(self, url):
        return self._gateways.pop(url)

    async def upload_file(self, gateway: FileUploadGateway):
        to_url = _generate_url()
        id = str(uuid.uuid4())
        self._mailbox[gateway.to_uid].add(to_url)
        self._files[to_url] = id, gateway.filename

        await send_message_to_id(gateway.conv_id, to_url, "FILE_MESSAGE")
        await getHooks().on_receive_file(
            FileDownloadLink(
                conv_id=gateway.conv_id,
                filename=gateway.filename,
                url=to_url,
            ),
            to_id=gateway.to_uid,
        )

        return Path(self._tempdir, id)

    def get_mailbox(self, user_id) -> set[str]:
        return self._mailbox[user_id]

    async def download_url(self, user_id, url):
        if url not in self._mailbox[user_id]:
            raise ValueError("Invalid URL")

        self._mailbox[user_id].remove(url)
        id, filename = self._files[url]

        return filename, Path(self._tempdir, id)

    @property
    def tempdir(self):
        return self._tempdir

    @tempdir.setter
    def tempdir(self, temp_dir):
        self._tempdir = temp_dir
