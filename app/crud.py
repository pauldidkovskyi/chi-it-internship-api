from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy.future import select
from sqlalchemy import or_
from app.db.models import User, Article
from app.schemas import UserCreate, UserUpdate, ArticleCreate
from app.security import get_password_hash


# --- crud для юзерів ---

async def get_user_by_email(db: AsyncSession, email: str):
    result = await db.execute(select(User).where(User.email == email))
    return result.scalars().first()


async def get_user_by_id(db: AsyncSession, user_id: int):
    result = await db.execute(select(User).where(User.id == user_id))
    return result.scalars().first()


async def get_users(db: AsyncSession, limit: int = 10, offset: int = 0, search: str = None):
    query = select(User)
    # якщо є текст пошуку - шукаємо по імейлу
    if search:
        query = query.where(User.email.ilike(f"%{search}%"))
    # додаємо пагінацію
    query = query.offset(offset).limit(limit)
    result = await db.execute(query)
    return result.scalars().all()


async def create_user(db: AsyncSession, user: UserCreate):
    hashed_password = get_password_hash(user.password)
    db_user = User(email=user.email, hashed_password=hashed_password, role=user.role)
    db.add(db_user)
    await db.commit()
    await db.refresh(db_user)
    return db_user


async def update_user(db: AsyncSession, db_user: User, user_update: UserUpdate):
    # апдейтимо тільки ті поля, які прислали
    if user_update.email:
        db_user.email = user_update.email
    if user_update.role:
        db_user.role = user_update.role
    if user_update.password:
        db_user.hashed_password = get_password_hash(user_update.password)

    await db.commit()
    await db.refresh(db_user)
    return db_user


async def delete_user(db: AsyncSession, db_user: User):
    await db.delete(db_user)
    await db.commit()


# --- crud для статей ---

async def get_articles(db: AsyncSession, limit: int = 10, offset: int = 0, search: str = None):
    query = select(Article)
    # шукаємо текст і в заголовку, і в контенті
    if search:
        query = query.where(
            or_(
                Article.title.ilike(f"%{search}%"),
                Article.content.ilike(f"%{search}%")
            )
        )
    query = query.offset(offset).limit(limit)
    result = await db.execute(query)
    return result.scalars().all()


async def get_article_by_id(db: AsyncSession, article_id: int):
    result = await db.execute(select(Article).where(Article.id == article_id))
    return result.scalars().first()


async def create_article(db: AsyncSession, article: ArticleCreate, user_id: int):
    db_article = Article(**article.model_dump(), author_id=user_id)
    db.add(db_article)
    await db.commit()
    await db.refresh(db_article)
    return db_article


async def update_article(db: AsyncSession, db_article: Article, article_update: ArticleCreate):
    db_article.title = article_update.title
    db_article.content = article_update.content
    await db.commit()
    await db.refresh(db_article)
    return db_article


async def delete_article(db: AsyncSession, db_article: Article):
    await db.delete(db_article)
    await db.commit()