import uuid
from typing import Sequence

from sqlalchemy import Boolean, DateTime, ForeignKey, String, Text, delete, func, select, update
from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy.orm import Mapped, mapped_column, relationship

from quickchat.db.base import Base

from .conversation import Conversation


class Message(Base):
    __tablename__ = "message"
    id: Mapped[str] = mapped_column(String(36), primary_key=True)

    cid: Mapped[str] = mapped_column(
        String(36),
        ForeignKey("conversation.id"),
        nullable=True,
    )

    time: Mapped[DateTime] = mapped_column(DateTime(), server_default=func.now())
    type: Mapped[str] = mapped_column(
        String(12),
        nullable=False,
        default="CHAT_MESSAGE",
    )
    content: Mapped[Text] = mapped_column(
        Text(),
        nullable=True,
        default="",
    )

    is_read: Mapped[bool] = mapped_column(
        Boolean(),
        default=False,
        nullable=False,
    )

    conversation: Mapped[Conversation] = relationship(
        "Conversation", remote_side=[Conversation.id], uselist=False
    )


async def db_create_message(db: AsyncSession, c_id: str, content: str, type: str):
    m_id = str(uuid.uuid4())

    message = Message(id=m_id, cid=c_id, content=content, type=type)

    db.add(message)
    await db.commit()
    await db.refresh(message)

    return message


async def get_message_by_id(
    db: AsyncSession,
    msg_id: str,
) -> Message | None:

    stmt = select(Message).where(Message.id == msg_id)

    result = await db.execute(stmt)
    return result.scalar_one_or_none()


async def db_get_messages_from_conversations(
    db: AsyncSession,
    *conversation_ids: str,
    skip=0,
    limit=0,
) -> Sequence[Message] | None:

    stmt = (
        select(Message)
        .where(Message.cid.in_(conversation_ids))
        .order_by(Message.time.desc())
        .offset(skip)
    )

    if limit > 0:
        stmt = stmt.limit(limit)

    result = await db.execute(stmt)
    return result.scalars().all()


async def db_delete_message_by_id(
    db: AsyncSession,
    m_id: str,
):
    stmt = delete(Message).where(Message.id == m_id)

    await db.execute(stmt)
    await db.commit()


async def db_update_message(
    db: AsyncSession,
    c_id: str,
    content: str | None,
    is_read: bool = False,
) -> Conversation | None:

    stmt = update(Conversation).where(Conversation.id == c_id)

    if content:
        stmt = stmt.values(content=content)

    stmt = stmt.values(is_read=is_read).returning(Conversation)

    result = await db.scalar(stmt)

    return result
