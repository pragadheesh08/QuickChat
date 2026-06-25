import uuid
from typing import Sequence

from sqlalchemy import ForeignKey, String, Text, delete, or_, select, update
from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy.orm import Mapped, mapped_column, relationship

from quickchat.db.base import Base


class Conversation(Base):
    __tablename__ = "conversation"
    id: Mapped[str] = mapped_column(
        String(36),
        primary_key=True,
    )

    twin_id: Mapped[str] = mapped_column(
        String(36),
        ForeignKey("conversation.id"),
        nullable=True,
        unique=True,
    )

    title: Mapped[str] = mapped_column(
        Text(),
        nullable=False,
    )

    from_user: Mapped[str] = mapped_column(
        String(36),
        ForeignKey("users.id"),
        nullable=False,
    )

    to_user: Mapped[str] = mapped_column(
        String(36),
        ForeignKey("users.id"),
        nullable=False,
    )

    twin: Mapped["Conversation | None"] = relationship(
        "Conversation",
        remote_side=[id],
        uselist=False,
        post_update=True,
    )


async def db_create_conversation(
    db: AsyncSession, name: str, from_user: str, to_user: str, bidirectional: bool = True
):
    c_id = str(uuid.uuid4())
    t_id = str(uuid.uuid4())

    conversation = Conversation(
        id=c_id,
        title=name,
        from_user=from_user,
        to_user=to_user,
    )

    db.add(conversation)
    if bidirectional and from_user != to_user:
        twin_conversation = Conversation(id=t_id, title=name, from_user=to_user, to_user=from_user)

        db.add(twin_conversation)

        conversation.twin = twin_conversation
        twin_conversation.twin = conversation

    await db.commit()

    await db.refresh(conversation)

    return conversation


async def db_get_conversation_by_id(
    db: AsyncSession,
    c_id: str,
) -> Conversation | None:

    stmt = select(Conversation).where(Conversation.id == c_id)

    result = await db.execute(stmt)
    return result.scalar_one_or_none()


async def db_get_conversation_by_from(
    db: AsyncSession,
    user_id: str,
    skip=0,
    limit=100,
) -> Sequence[Conversation] | None:

    stmt = select(Conversation).where(Conversation.from_user == user_id).offset(skip).limit(limit)

    result = await db.execute(stmt)
    return result.scalars().all()


async def db_get_conversation_by_to(
    db: AsyncSession,
    user_id: str,
    skip=0,
    limit=100,
) -> Sequence[Conversation] | None:

    stmt = select(Conversation).where(Conversation.to_user == user_id).offset(skip).limit(limit)

    result = await db.execute(stmt)
    return result.scalars().all()


async def db_edit_conversation_title(
    db: AsyncSession,
    c_id: str,
    title: str,
) -> Conversation | None:

    stmt = (
        update(Conversation)
        .where(Conversation.id == c_id)
        .values(title=title)
        .returning(Conversation)
    )

    result = await db.scalar(stmt)

    return result


async def db_delete_conversation_by_id(
    db: AsyncSession,
    c_id: str,
):
    stmt = delete(Conversation).where(or_(Conversation.id == c_id, Conversation.twin_id == c_id))

    await db.execute(stmt)
    await db.commit()
