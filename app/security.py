import os
import jwt
from datetime import datetime, timedelta, timezone
from passlib.context import CryptContext
from fastapi import Depends, HTTPException, status
from fastapi.security import OAuth2PasswordBearer
from sqlalchemy.ext.asyncio import AsyncSession
from jwt.exceptions import InvalidTokenError

from app.db.dependencies import get_db

# налаштовуємо хешер для паролів. юзаємо bcrypt
pwd_context = CryptContext(schemes=["bcrypt"], deprecated="auto")

# тягнемо секрет з енвів. якщо немає - ставимо дефолтний
SECRET_KEY = os.getenv("SECRET_KEY", "default_insecure_secret_key")
ALGORITHM = "HS256"
ACCESS_TOKEN_EXPIRE_MINUTES = 30

# вказуємо свагеру, куди стукати за токеном
oauth2_scheme = OAuth2PasswordBearer(tokenUrl="login")


def get_password_hash(password: str) -> str:
    # робимо з відкритого пароля хеш
    return pwd_context.hash(password)


def verify_password(plain_password: str, hashed_password: str) -> bool:
    # звіряємо те, що ввів юзер, з тим, що лежить в базі
    return pwd_context.verify(plain_password, hashed_password)


def create_access_token(data: dict):
    # пакуємо дані в токен і ставимо час життя
    to_encode = data.copy()
    expire = datetime.now(timezone.utc) + timedelta(minutes=ACCESS_TOKEN_EXPIRE_MINUTES)
    to_encode.update({"exp": expire})
    return jwt.encode(to_encode, SECRET_KEY, algorithm=ALGORITHM)


async def get_current_user(token: str = Depends(oauth2_scheme), db: AsyncSession = Depends(get_db)):
    from app import crud  # імпорт тут, щоб не зловити циклічну залежність

    credentials_exception = HTTPException(
        status_code=status.HTTP_401_UNAUTHORIZED,
        detail="bad credentials",
        headers={"WWW-Authenticate": "Bearer"},
    )
    try:
        # пробуємо розкодувати токен
        payload = jwt.decode(token, SECRET_KEY, algorithms=[ALGORITHM])
        email: str = payload.get("sub")
        if email is None:
            raise credentials_exception
    except InvalidTokenError:
        # якщо токен протух або кривий - відбиваємо запит
        raise credentials_exception

    # шукаємо юзера по імейлу з токена
    user = await crud.get_user_by_email(db, email=email)
    if user is None:
        raise credentials_exception
    return user