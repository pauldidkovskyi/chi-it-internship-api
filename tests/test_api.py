import pytest
from httpx import AsyncClient

# кажемо pytest, що всі тести тут асинхронні
pytestmark = pytest.mark.asyncio


async def test_health_check(async_client: AsyncClient):
    # перевіряємо, чи апка взагалі жива
    response = await async_client.get("/health")
    assert response.status_code == 200
    assert response.json() == {"status": "ok", "message": "still alive"}


async def test_articles_list_empty(async_client: AsyncClient):
    # перевіряємо, що порожня база віддає порожній список
    response = await async_client.get("/articles/")
    assert response.status_code == 200
    assert response.json() == []


async def test_login_wrong_credentials(async_client: AsyncClient):
    # пробуємо залогінитись з лівими даними
    response = await async_client.post(
        "/login",
        data={"username": "fake@mail.com", "password": "123"}
    )
    assert response.status_code == 401
    assert response.json()["detail"] == "bad email or password"


#створимо юзера напряму через crud, щоб перевірити як працює логін та токени
async def test_successful_login_and_create_article(async_client: AsyncClient):
    from app import crud, schemas
    from app.db.models import RoleEnum
    from app.db.dependencies import get_db
    from tests.conftest import override_get_db

    # створюємо юзера в тестовій базі
    async for db in override_get_db():
        user_in = schemas.UserCreate(
            email="test@chi.com",
            password="testpass",
            role=RoleEnum.user
        )
        await crud.create_user(db, user_in)
        break  # нам треба тільки одна сесія

    # логінимось
    response = await async_client.post(
        "/login",
        data={"username": "test@chi.com", "password": "testpass"}
    )
    assert response.status_code == 200
    token = response.json()["access_token"]
    assert token is not None

    # створюємо статтю з цим токеном
    headers = {"Authorization": f"Bearer {token}"}
    article_data = {"title": "test title", "content": "test content"}

    resp_article = await async_client.post("/articles/", json=article_data, headers=headers)
    assert resp_article.status_code == 200
    assert resp_article.json()["title"] == "test title"
    assert resp_article.json()["author_id"] == 1