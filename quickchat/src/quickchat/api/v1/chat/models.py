from datetime import datetime
from typing import Optional

from pydantic import BaseModel, ConfigDict, Field


class ConversationCreateRequest(BaseModel):
    title: str
    from_uid: str
    to_uid: str
    bidirectional: bool = True


class ConversationUpdateRequest(BaseModel):
    title: str


class MessageCreateRequest(BaseModel):
    content: str = Field(..., min_length=1)


class ConversationResponse(BaseModel):
    id: str
    title: Optional[str]


class MessageResponse(BaseModel):
    id: str
    content: str
    created_at: datetime
    from_uid: str

    model_config = ConfigDict(from_attributes=True)
