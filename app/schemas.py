from pydantic import BaseModel, EmailStr, ConfigDict
from typing import List, Optional
from app.db.models import RoleEnum

class ArticleBase(BaseModel):
    title: str
    content: str

class ArticleCreate(ArticleBase):
    pass

class ArticleResponse(ArticleBase):
    id: int
    author_id: int
    model_config = ConfigDict(from_attributes=True)

class UserBase(BaseModel):
    email: EmailStr

class UserCreate(UserBase):
    password: str
    role: RoleEnum = RoleEnum.user

# нова схема для апдейту юзера (всі поля опціональні)
class UserUpdate(BaseModel):
    email: Optional[EmailStr] = None
    password: Optional[str] = None
    role: Optional[RoleEnum] = None

class UserResponse(UserBase):
    id: int
    role: RoleEnum
    articles: List[ArticleResponse] = []
    model_config = ConfigDict(from_attributes=True)