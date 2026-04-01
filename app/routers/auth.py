from fastapi import APIRouter, Depends, HTTPException, status
from fastapi.security import OAuth2PasswordRequestForm
from sqlalchemy.ext.asyncio import AsyncSession

from app import crud
from app.db.dependencies import get_db
from app.security import verify_password, create_access_token

router = APIRouter(tags=["auth"])


@router.post("/login")
async def login(form_data: OAuth2PasswordRequestForm = Depends(), db: AsyncSession = Depends(get_db)):
    # шукаємо юзера в базі по імейлу (swagger кладе його в поле username)
    user = await crud.get_user_by_email(db, email=form_data.username)

    # якщо такого немає або пароль кривий - відбиваємо запит
    if not user or not verify_password(form_data.password, user.hashed_password):
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="bad email or password",
            headers={"WWW-Authenticate": "Bearer"},
        )

    # генеруємо токен і зашиваємо туди імейл та роль
    access_token = create_access_token(
        data={"sub": user.email, "role": user.role.value}
    )

    # віддаємо токен на клієнт
    return {"access_token": access_token, "token_type": "bearer"}