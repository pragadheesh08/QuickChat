from quickchat.db.auth.user import User, db_get_user_by_id
from quickchat.db.base import AsyncSessionLocal
from quickchat.db.chat.conversation import (
    Conversation,
    db_create_conversation,
    db_delete_conversation_by_id,
    db_edit_conversation_title,
    db_get_conversation_by_from,
    db_get_conversation_by_id,
)
from quickchat.db.chat.message import (
    db_create_message,
    db_delete_message_by_id,
    db_get_messages_from_conversations,
    db_update_message,
    get_message_by_id,
)


async def create_conversation_obj(title, from_uid, to_uid, bidirectional):
    async with AsyncSessionLocal() as db:
        if not await db_get_user_by_id(db, to_uid):
            raise ValueError(
                "To user not found",
            )
        return await db_create_conversation(
            db,
            title,
            from_uid,
            to_uid,
            bidirectional,
        )


async def get_conversation_from_current(currentUser: User, skip=0, limit=100):
    async with AsyncSessionLocal() as db:
        seq = await db_get_conversation_by_from(
            db,
            currentUser.id,
            skip,
            limit,
        )

        if not seq:
            return []
        else:
            return list(seq)


async def delete_conversation_obj(conversation: Conversation):
    async with AsyncSessionLocal() as db:
        if conversation.twin_id:
            msgs = await db_get_messages_from_conversations(
                db, conversation.id, conversation.twin_id
            )
        else:
            msgs = await db_get_messages_from_conversations(db, conversation.id)

        if msgs:
            for msg in msgs:
                await db_delete_message_by_id(db, msg.id)

        await db_delete_conversation_by_id(
            db,
            conversation.id,
        )


async def edit_conversation_title(conversationId: str, title: str):
    async with AsyncSessionLocal() as db:
        await db_edit_conversation_title(db, conversationId, title)


async def send_message(conversation: Conversation, content: str, type: str = "CHAT_MESSAGE"):
    async with AsyncSessionLocal() as db:
        return await db_create_message(
            db,
            conversation.id,
            content,
            type,
        )


async def get_messages(conversation: Conversation, limit=0, skip=0):
    async with AsyncSessionLocal() as db:
        if conversation.twin_id:
            msgs = await db_get_messages_from_conversations(
                db, conversation.id, conversation.twin_id, skip=skip, limit=limit
            )

        else:
            msgs = await db_get_messages_from_conversations(
                db, conversation.id, skip=skip, limit=limit
            )

        if not msgs:
            return []

        for msg in msgs:
            await msg.awaitable_attrs.conversation

        return msgs


async def delete_message_in_conversation(conversationID: str, messageID: str):
    async with AsyncSessionLocal() as db:
        msg = await get_message_by_id(db, messageID)
        if not msg or msg.cid != conversationID:
            return False

        await db_delete_message_by_id(db, messageID)
        return True


async def get_conversation_obj(conversationID: str) -> Conversation | None:
    async with AsyncSessionLocal() as db:
        return await db_get_conversation_by_id(db, conversationID)


async def send_message_to_id(id: str, content: str, type: str = "CHAT_MESSAGE"):
    async with AsyncSessionLocal() as db:
        return await db_create_message(
            db,
            id,
            content,
            type,
        )


async def update_message_by_id(
    conversationID: str,
    messageID: str,
    content: str | None,
    is_read: bool,
):
    async with AsyncSessionLocal() as db:
        msg = await get_message_by_id(db, messageID)
        if not msg or msg.cid != conversationID:
            return False
        await db_update_message(db, messageID, content, is_read)

    return True
