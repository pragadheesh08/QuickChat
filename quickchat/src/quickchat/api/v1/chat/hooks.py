from quickchat.api.v1.chat.models import ConversationResponse, MessageResponse


class ChatHooks:
    async def on_create_chat(self, chat: ConversationResponse):
        pass

    async def on_send_message(self, message: MessageResponse, to_uid: str):
        pass

    async def on_delete_message(self, message: MessageResponse, to_uid: str):
        pass


_hooks = ChatHooks()


def setHooks(ChatHooks: ChatHooks):
    global _hooks
    _hooks = ChatHooks


def getHooks():
    return _hooks
