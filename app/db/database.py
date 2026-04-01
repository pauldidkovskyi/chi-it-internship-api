# app/db/database.py
import os
from sqlalchemy.ext.asyncio import create_async_engine, async_sessionmaker

# тягнемо урл бази з енвів. якщо локально без докера - підхопить дефолтний
DATABASE_URL = os.getenv(
    "DATABASE_URL",
    "postgresql+asyncpg://postgres:password@localhost:5432/chi_intership_db"
)

# асинхронний двіжок для алхімії
engine = create_async_engine(DATABASE_URL, echo=False)

# фабрика сесій для роботи з базою
async_session_maker = async_sessionmaker(engine, expire_on_commit=False)