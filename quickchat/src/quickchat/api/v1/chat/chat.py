from fastapi import APIRouter, Depends, HTTPException, status

from quickchat.api.v1.auth import get_current_user
from quickchat.api.v1.chat.models import (
    ConversationCreateRequest,
    ConversationResponse,
    ConversationUpdateRequest,
)
from quickchat.db.auth.user import db_get_user_by_id
from quickchat.db.base import AsyncSessionLocal
from quickchat.db.chat.conversation import (
    db_create_conversation,
    db_delete_conversation_by_id,
    db_edit_conversation_title,
    db_get_conversation_by_from,
)
from quickchat.db.chat.message import (
    db_delete_message_by_id,
    db_get_messages_from_conversations,
)

from .auth import get_validated_conversation

router = APIRouter(prefix="/v1/chat")


@router.post(
    "/",
    response_model=ConversationResponse,
    responses={
        403: {"description": "Cannot create conversation invloving third party"},
    },
)
async def create_conversation(
    req: ConversationCreateRequest,
    current_user=Depends(get_current_user),
):
    if req.from_uid != current_user.id:
        raise HTTPException(
            status_code=status.HTTP_403_FORBIDDEN,
            detail=("Cannot create conversation invloving third party",),
        )

    async with AsyncSessionLocal() as db:
        if not await db_get_user_by_id(db, req.to_uid):
            raise HTTPException(
                status_code=status.HTTP_404_NOT_FOUND,
                detail=("To user not found",),
            )
        conversation = await db_create_conversation(
            db,
            req.title,
            req.from_uid,
            req.to_uid,
            req.bidirectional,
        )

    return ConversationResponse(
        id=conversation.id,
        title=conversation.title,
    )


@router.get("/", response_model=list[ConversationResponse])
async def list_conversations(
    skip: int = 0,
    limit: int = 100,
    current_user=Depends(get_current_user),
):
    async with AsyncSessionLocal() as db:
        seq = await db_get_conversation_by_from(
            db,
            current_user.id,
            skip,
            limit,
        )

        if not seq:
            return []
        else:
            return list(seq)


@router.get(
    "/{conversation_id}",
    response_model=ConversationResponse,
    responses={
        404: {"description": "Chat not found"},
    },
)
async def get_conversation(
    conversation_id: str,
    current_user=Depends(get_current_user),
):
    try:
        conversation = await get_validated_conversation(conversation_id, current_user)
    except HTTPException:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND)

    return ConversationResponse(
        id=conversation.id,
        title=conversation.title,
    )


@router.put("/{conversation_id}", response_model=ConversationResponse)
async def update_conversation(
    conversation_id: str,
    req: ConversationUpdateRequest,
    current_user=Depends(get_current_user),
):
    c = await get_validated_conversation(conversation_id, current_user)

    if c.id != current_user.id:
        raise HTTPException(status_code=status.HTTP_401_UNAUTHORIZED)

    async with AsyncSessionLocal() as db:
        return await db_edit_conversation_title(
            db,
            conversation_id,
            req.title,
        )


@router.delete("/{conversation_id}")
async def delete_conversation(
    conversation_id: str,
    current_user=Depends(get_current_user),
):
    conversation = await get_validated_conversation(conversation_id, current_user)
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
            conversation_id,
        )

        return {"message": "ok"}
