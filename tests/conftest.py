from sqlalchemy.pool import StaticPool
import pytest
import pytest_asyncio
from httpx import AsyncClient
from sqlalchemy.ext.asyncio import create_async_engine, async_sessionmaker, AsyncSession

from app.main import app
from app.db.models import Base
from app.db.dependencies import get_db

# юзаємо sqlite в оперативці для швидких тестів
test_db_url = "sqlite+aiosqlite:///./test_db.sqlite"
engine_test = create_async_engine(
    test_db_url,
    connect_args={"check_same_thread": False},
)
test_session_maker = async_sessionmaker(engine_test, expire_on_commit=False)

# підміняємо залежність бази в нашій апці
async def override_get_db():
    async with test_session_maker() as session:
        yield session

app.dependency_overrides[get_db] = override_get_db

@pytest_asyncio.fixture(autouse=True)
async def prepare_database():
    # перед кожним тестом створюємо таблиці, після - дропаємо
    async with engine_test.begin() as conn:
        await conn.run_sync(Base.metadata.create_all)
    yield
    async with engine_test.begin() as conn:
        await conn.run_sync(Base.metadata.drop_all)

@pytest_asyncio.fixture
async def async_client():
    # клієнт для імітації http-запитів
    async with AsyncClient(app=app, base_url="http://test") as client:
        yield client