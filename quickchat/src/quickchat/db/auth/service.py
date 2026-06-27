from quickchat.db.auth.user import db_get_user_by_id
from quickchat.db.base import AsyncSessionLocal


async def get_user_from_id(id: str):
    async with AsyncSessionLocal() as session:
        return await db_get_user_by_id(session, id)
