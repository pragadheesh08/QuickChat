from fastapi import Depends, HTTPException, status

from quickchat.api.v1.auth import get_current_user
from quickchat.api.v1.chat.hooks import getHooks
from quickchat.api.v1.chat.models import MessageCreateRequest, MessageResponse
from quickchat.db.chat.service import delete_message_in_conversation, get_messages, send_message

from .auth import get_validated_conversation
from .router import router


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

    msg = await send_message(conversation, req.content)
    response = MessageResponse.model_validate(
        {
            "id": msg.id,
            "content": msg.content,
            "created_at": msg.time,
            "from_uid": conversation.from_user,
        }
    )

    print(conversation.from_user, "to", conversation.to_user)

    await getHooks().on_send_message(response, conversation.to_user)

    return response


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

    msgs = await get_messages(conversation)

    if not msgs:
        return []

    return [
        MessageResponse.model_validate(
            {
                "id": msg.id,
                "content": msg.content,
                "created_at": msg.time,
                "from_uid": msg.conversation.from_user,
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


@router.delete(
    "/{conversation_id}/messages/{message_id}",
    responses={"404": {"description": "message not found in conversation"}},
)
async def delete_message(
    conversation_id: str,
    message_id: str,
    current_user=Depends(get_current_user),
):
    conv = await get_validated_conversation(conversation_id, current_user)

    if conv.from_user != current_user.id:
        raise HTTPException(status_code=status.HTTP_403_FORBIDDEN)

    if not await delete_message_in_conversation(conversation_id, message_id):
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND)

    return {"message": "done"}
