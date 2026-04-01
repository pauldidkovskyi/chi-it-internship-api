import asyncio
import logging
from sqlalchemy.ext.asyncio import AsyncSession
from app.db.database import async_session_maker
from app import crud, schemas
from app.db.models import RoleEnum

# налаштовуємо базовий логер, щоб бачити в терміналі, що відбувається
logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)


async def init_db() -> None:
    # відкриваємо сесію бази
    async with async_session_maker() as db:

        # створюємо адміна
        admin = await crud.get_user_by_email(db, email="admin@chi.com")
        if not admin:
            logger.info("створюємо адміна...")
            admin_in = schemas.UserCreate(
                email="admin@chi.com",
                password="admin",
                role=RoleEnum.admin
            )
            admin = await crud.create_user(db, admin_in)
        else:
            logger.info("адмін вже існує. скіпаємо.")

        # створюємо редактора
        editor = await crud.get_user_by_email(db, email="editor@chi.com")
        if not editor:
            logger.info("створюємо редактора...")
            editor_in = schemas.UserCreate(
                email="editor@chi.com",
                password="editor",
                role=RoleEnum.editor
            )
            editor = await crud.create_user(db, editor_in)

        # створюємо звичайного юзера
        user = await crud.get_user_by_email(db, email="user@chi.com")
        if not user:
            logger.info("створюємо звичайного юзера...")
            user_in = schemas.UserCreate(
                email="user@chi.com",
                password="user",
                role=RoleEnum.user
            )
            user = await crud.create_user(db, user_in)

        # створюємо тестові статті, якщо база порожня
        articles = await crud.get_articles(db, limit=1)
        if not articles:
            logger.info("заливаємо тестові статті...")

            article1 = schemas.ArticleCreate(
                title="перша стаття від адміна",
                content="тут якийсь дуже важливий текст про те, як працює система."
            )
            await crud.create_article(db, article1, user_id=admin.id)

            article2 = schemas.ArticleCreate(
                title="новина від редактора",
                content="редактори теж можуть створювати контент. привіт світ."
            )
            await crud.create_article(db, article2, user_id=editor.id)

        logger.info("база успішно проініціалізована.")


async def main() -> None:
    logger.info("старт заливки початкових даних...")
    await init_db()
    logger.info("готово.")


if __name__ == "__main__":
    # запускаємо асинхронну функцію
    asyncio.run(main())