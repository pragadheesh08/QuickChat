from fastapi import APIRouter, Depends, HTTPException, status

from quickchat.api.v1.auth import get_current_user
from quickchat.api.v1.chat.models import (
    ConversationCreateRequest,
    ConversationResponse,
    ConversationUpdateRequest,
)
from quickchat.db.chat.service import (
    create_conversation_obj,
    delete_conversation_obj,
    edit_conversation_title,
    get_conversation_from_current,
)

from .auth import get_validated_conversation

router = APIRouter(prefix="/v1/chat")


@router.post(
    "/",
    response_model=ConversationResponse,
    responses={
        404: {"description": "Cannot find to user"},
    },
)
async def create_conversation(
    req: ConversationCreateRequest,
    current_user=Depends(get_current_user),
):
    try:
        conversation = await create_conversation_obj(
            req.title, current_user.id, req.to_uid, req.bidirectional
        )
    except ValueError:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND)

    return ConversationResponse(
        id=conversation.id,
        title=conversation.title,
        to_uid=conversation.to_user,
    )


@router.get("/", response_model=list[ConversationResponse])
async def list_conversations(
    skip: int = 0,
    limit: int = 100,
    current_user=Depends(get_current_user),
):
    chats = await get_conversation_from_current(current_user, skip, limit)

    return [
        ConversationResponse.model_validate(
            {
                "id": chat.id,
                "title": chat.title,
                "to_uid": chat.to_user,
            }
        )
        for chat in chats
    ]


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
        to_uid=conversation.to_user,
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

    return await edit_conversation_title(
        conversation_id,
        req.title,
    )


@router.delete("/{conversation_id}")
async def delete_conversation(
    conversation_id: str,
    current_user=Depends(get_current_user),
):
    conversation = await get_validated_conversation(conversation_id, current_user)

    await delete_conversation_obj(conversation)
    return {"message": "ok"}
