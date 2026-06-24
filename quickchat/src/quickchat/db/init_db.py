from asyncio import run

from quickchat.db.base import Base, engine


async def create_tables():
    async with engine.begin() as conn:
        await conn.run_sync(Base.metadata.create_all)


run(create_tables())
print("done")
