from fastapi import HTTPException, status

from quickchat.db.auth.user import User
from quickchat.db.base import AsyncSessionLocal
from quickchat.db.chat.conversation import db_get_conversation_by_id


def authenticate_user(conversation_from: str, conversation_to: str, current_user: User):
    if conversation_from != current_user.id and conversation_to != current_user.id:
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
        )


async def get_validated_conversation(conversation_id: str, current_user: User):
    async with AsyncSessionLocal() as db:
        conversation = await db_get_conversation_by_id(db, conversation_id)

    if not conversation:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND)

    authenticate_user(conversation.from_user, conversation.to_user, current_user)

    return conversation
