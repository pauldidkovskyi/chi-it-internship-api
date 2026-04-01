from typing import List, Optional
from fastapi import APIRouter, Depends, HTTPException, status, Query
from sqlalchemy.ext.asyncio import AsyncSession

from app import crud, schemas
from app.db.dependencies import get_db
from app.db.models import User, RoleEnum
from app.security import get_current_user

router = APIRouter(prefix="/users", tags=["users"])

# хелпер для перевірки, чи юзер є адміном
def require_admin(current_user: User = Depends(get_current_user)):
    if current_user.role != RoleEnum.admin:
        raise HTTPException(status_code=403, detail="admin access required")
    return current_user

@router.get("/", response_model=List[schemas.UserResponse])
async def read_users(
    limit: int = Query(10, ge=1),
    offset: int = Query(0, ge=0),
    search: Optional[str] = None,
    db: AsyncSession = Depends(get_db)
):
    # віддаємо список юзерів (доступно всім авторизованим або ні - за тз список юзерів просто має бути)
    return await crud.get_users(db, limit=limit, offset=offset, search=search)

@router.get("/{user_id}", response_model=schemas.UserResponse)
async def read_user(user_id: int, db: AsyncSession = Depends(get_db)):
    user = await crud.get_user_by_id(db, user_id=user_id)
    if not user:
        raise HTTPException(status_code=404, detail="user not found")
    return user

@router.post("/", response_model=schemas.UserResponse, status_code=status.HTTP_201_CREATED)
async def create_user(
    user: schemas.UserCreate,
    db: AsyncSession = Depends(get_db),
    admin: User = Depends(require_admin) # тільки адмін може створювати
):
    db_user = await crud.get_user_by_email(db, email=user.email)
    if db_user:
        raise HTTPException(status_code=400, detail="email already taken")
    return await crud.create_user(db=db, user=user)

@router.put("/{user_id}", response_model=schemas.UserResponse)
async def update_user(
    user_id: int,
    user_update: schemas.UserUpdate,
    db: AsyncSession = Depends(get_db),
    admin: User = Depends(require_admin) # тільки адмін може редагувати
):
    db_user = await crud.get_user_by_id(db, user_id)
    if not db_user:
        raise HTTPException(status_code=404, detail="user not found")
    return await crud.update_user(db=db, db_user=db_user, user_update=user_update)

@router.delete("/{user_id}", status_code=status.HTTP_204_NO_CONTENT)
async def delete_user(
    user_id: int,
    db: AsyncSession = Depends(get_db),
    admin: User = Depends(require_admin) # тільки адмін може видаляти
):
    db_user = await crud.get_user_by_id(db, user_id)
    if not db_user:
        raise HTTPException(status_code=404, detail="user not found")
    await crud.delete_user(db=db, db_user=db_user)
    return None