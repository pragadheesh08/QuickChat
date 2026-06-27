import uuid
from datetime import datetime
from typing import Optional

from sqlalchemy import Boolean, DateTime, String, select, update
from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy.orm import Mapped, mapped_column

from quickchat.db.base import Base


class User(Base):
    __tablename__ = "users"

    id: Mapped[str] = mapped_column(
        String(36),
        primary_key=True,
    )

    email: Mapped[str] = mapped_column(
        String(255),
        unique=True,
        index=True,
        nullable=False,
    )

    password_hash: Mapped[str] = mapped_column(
        String(255),
        nullable=False,
    )

    full_name: Mapped[Optional[str]] = mapped_column(
        String(255),
        nullable=True,
    )

    is_active: Mapped[bool] = mapped_column(
        Boolean,
        default=True,
        nullable=False,
    )

    created_at: Mapped[datetime] = mapped_column(
        DateTime,
        default=datetime.now(),
        nullable=False,
    )

    last_active: Mapped[datetime] = mapped_column(
        DateTime,
        default=datetime.now(),
        onupdate=datetime.now(),
        nullable=False,
    )


async def db_get_user_by_email(
    db: AsyncSession,
    email: str,
) -> User | None:

    stmt = select(User).where(User.email == email)

    result = await db.execute(stmt)

    return result.scalar_one_or_none()


async def db_get_user_by_id(
    db: AsyncSession,
    user_id: str,
) -> User | None:

    stmt = select(User).where(User.id == user_id)

    result = await db.execute(stmt)

    return result.scalar_one_or_none()


async def db_create_user(
    db: AsyncSession,
    email: str,
    password_hash: str,
    full_name: str | None = None,
) -> User:

    user = User(
        id=str(uuid.uuid4()),
        email=email,
        password_hash=password_hash,
        full_name=full_name,
    )

    db.add(user)

    await db.commit()

    await db.refresh(user)

    return user


async def db_set_last_active(
    db: AsyncSession, user_id: str, last_active: Optional[datetime] = None
) -> None:
    if not last_active:
        last_active = datetime.now()

    stmt = update(User).where(User.id == user_id).values(last_active=last_active)

    await db.execute(stmt)
