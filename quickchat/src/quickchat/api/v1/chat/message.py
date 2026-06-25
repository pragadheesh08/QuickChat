from fastapi import Depends, HTTPException, status

from quickchat.api.v1.auth import get_current_user
from quickchat.api.v1.chat.models import MessageCreateRequest, MessageResponse
from quickchat.db.base import AsyncSessionLocal
from quickchat.db.chat.message import (
    db_create_message,
    db_delete_message_by_id,
    db_get_messages_from_conversations,
    get_message_by_id,
)

from .auth import get_validated_conversation
from .chat import router


@router.post(
    "/{conversation_id}/messages",
    response_model=MessageResponse,
    responses={
        403: {"description": "Cannot send as other person"},
        404: {"description": "conversation not found"},
    },
)
async def create_message(
    conversation_id: str,
    req: MessageCreateRequest,
    current_user=Depends(get_current_user),
) -> MessageResponse:
    conversation = await get_validated_conversation(conversation_id, current_user)
    if conversation.from_user != current_user.id:
        raise HTTPException(status_code=status.HTTP_403_FORBIDDEN)
    async with AsyncSessionLocal() as db:
        msg = await db_create_message(
            db,
            conversation_id,
            req.content,
            conversation.to_user,
        )

        return MessageResponse.model_validate(
            {
                "id": msg.id,
                "content": msg.content,
                "created_at": msg.time,
                "from_uid": (await msg.awaitable_attrs.conversation).from_user,
            }
        )


@router.get(
    "/{conversation_id}/messages",
    response_model=list[MessageResponse],
)
async def list_messages(
    conversation_id: str,
    skip: int = 0,
    limit: int = 100,
    current_user=Depends(get_current_user),
):
    conversation = await get_validated_conversation(conversation_id, current_user)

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

        return [
            MessageResponse.model_validate(
                {
                    "id": msg.id,
                    "content": msg.content,
                    "created_at": msg.time,
                    "from_uid": (await msg.awaitable_attrs.conversation).from_user,
                }
            )
            for msg in msgs
        ]


# @router.get(
#     "/{conversation_id}/messages/{message_id}",
#     response_model=MessageResponse,
# )
# async def get_message(
#     conversation_id: str,
#     message_id: str,
# ):
#     pass


# @router.put(
#     "/{conversation_id}/messages/{message_id}",
#     response_model=MessageResponse,
# )
# async def update_message(
#     conversation_id: str,
#     message_id: str,
#     payload: MessageUpdateRequest,
# ):
#     pass


@router.delete("/{conversation_id}/messages/{message_id}")
async def delete_message(
    conversation_id: str,
    message_id: str,
    current_user=Depends(get_current_user),
):
    conv = await get_validated_conversation(conversation_id, current_user)

    if conv.from_user != current_user.id:
        raise HTTPException(status_code=status.HTTP_403_FORBIDDEN)

    async with AsyncSessionLocal() as db:
        msg = await get_message_by_id(db, message_id)
        if not msg:
            raise HTTPException(status_code=status.HTTP_404_NOT_FOUND)

        if (await msg.awaitable_attrs.conversation).from_user != current_user.id:
            raise HTTPException(status_code=status.HTTP_403_FORBIDDEN)

        await db_delete_message_by_id(db, message_id)

        return {"message": "done"}
