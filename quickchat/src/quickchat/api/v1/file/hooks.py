from quickchat.api.v1.file.models import FileDownloadLink


class FileHooks:
    async def on_receive_file(self, link: FileDownloadLink, to_id: str):
        pass


_hooks = FileHooks()


def setHooks(fileHooks: FileHooks):
    global _hooks
    _hooks = fileHooks


def getHooks():
    return _hooks
