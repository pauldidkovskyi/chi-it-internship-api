from typing import AsyncGenerator
from sqlalchemy.ext.asyncio import AsyncSession
from app.db.database import async_session_maker

async def get_db() -> AsyncGenerator[AsyncSession, None]:
    # відкриваємо сесію на час запиту і гарантовано закриваємо після
    async with async_session_maker() as session:
        yield session