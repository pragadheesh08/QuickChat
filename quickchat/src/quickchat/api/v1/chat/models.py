from datetime import datetime

from pydantic import BaseModel, ConfigDict, Field


class ConversationCreateRequest(BaseModel):
    title: str
    to_uid: str
    bidirectional: bool = True


class ConversationUpdateRequest(BaseModel):
    title: str


class MessageCreateRequest(BaseModel):
    content: str = Field(..., min_length=1)


class ConversationResponse(BaseModel):
    id: str
    title: str
    to_uid: str


class MessageResponse(BaseModel):
    id: str
    type: str
    content: str
    created_at: datetime
    from_uid: str
    is_read: bool

    model_config = ConfigDict(from_attributes=True)


class MessageUpdateRequest(BaseModel):
    content: str | None = None
