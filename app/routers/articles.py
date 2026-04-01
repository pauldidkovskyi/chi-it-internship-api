from typing import List, Optional
from fastapi import APIRouter, Depends, HTTPException, status, Query
from sqlalchemy.ext.asyncio import AsyncSession

from app import crud, schemas
from app.db.dependencies import get_db
from app.db.models import User, RoleEnum
from app.security import get_current_user

router = APIRouter(prefix="/articles", tags=["articles"])

@router.get("/", response_model=List[schemas.ArticleResponse])
async def read_articles(
    limit: int = Query(10, ge=1),
    offset: int = Query(0, ge=0),
    search: Optional[str] = None,
    db: AsyncSession = Depends(get_db)
):
    # тягнемо статті з лімітами і пошуком
    return await crud.get_articles(db, limit=limit, offset=offset, search=search)

@router.get("/{article_id}", response_model=schemas.ArticleResponse)
async def read_article(article_id: int, db: AsyncSession = Depends(get_db)):
    # віддаємо одну статтю по айді
    db_article = await crud.get_article_by_id(db, article_id)
    if not db_article:
        raise HTTPException(status_code=404, detail="article not found")
    return db_article

@router.post("/", response_model=schemas.ArticleResponse)
async def create_article(
    article: schemas.ArticleCreate,
    db: AsyncSession = Depends(get_db),
    current_user: User = Depends(get_current_user)
):
    return await crud.create_article(db=db, article=article, user_id=current_user.id)

@router.put("/{article_id}", response_model=schemas.ArticleResponse)
async def update_article(
    article_id: int,
    article_data: schemas.ArticleCreate,
    db: AsyncSession = Depends(get_db),
    current_user: User = Depends(get_current_user)
):
    db_article = await crud.get_article_by_id(db, article_id)
    if not db_article:
        raise HTTPException(status_code=404, detail="article not found")

    if current_user.role not in [RoleEnum.admin, RoleEnum.editor] and db_article.author_id != current_user.id:
        raise HTTPException(status_code=403, detail="not enough permissions")

    return await crud.update_article(db, db_article, article_data)

@router.delete("/{article_id}", status_code=status.HTTP_204_NO_CONTENT)
async def delete_article(
    article_id: int,
    db: AsyncSession = Depends(get_db),
    current_user: User = Depends(get_current_user)
):
    db_article = await crud.get_article_by_id(db, article_id)
    if not db_article:
        raise HTTPException(status_code=404, detail="article not found")

    if current_user.role not in [RoleEnum.admin, RoleEnum.editor] and db_article.author_id != current_user.id:
        raise HTTPException(status_code=403, detail="not enough permissions")

    await crud.delete_article(db, db_article)
    return None