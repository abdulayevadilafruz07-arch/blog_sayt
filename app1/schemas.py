from typing import Optional

from pydantic import BaseModel, EmailStr, Field
from datetime import datetime

class UserOut(BaseModel):
    id: int
    username: str
    email: EmailStr
    class Config: from_attributes = True


class PostOut(BaseModel):
    id: int
    title: str
    content: str
    created_at: datetime
    author_id: int
    comments: list[CommentOut] = []
    class Config: from_attributes = True


class CommentOut(BaseModel):
    id: int
    text: str
    author_id: int

    class Config: from_attributes = True



class UserCreate(BaseModel):
    username: str = Field(..., min_length=3, max_length=50)
    email: EmailStr
    password: str = Field(..., min_length=6)

class Token(BaseModel):
    access_token: str
    token_type: str

class PostCreate(BaseModel):
    title: str = Field(..., min_length=5, max_length=100)
    content: str = Field(..., min_length=10)
    author_id: int

class CommentCreate(BaseModel):
    text: str = Field(..., min_length=1)
    post_id: int
    author_id: int

class CommentBase(BaseModel):
    text: str = Field(..., min_length=1, max_length=500)
    post_id: int

class CommentUpdate(BaseModel):
    text: str = Field(..., min_length=1, max_length=500)

    class Config:
        from_attributes = True

class PostBase(BaseModel):
    title: str = Field(..., min_length=5, max_length=100)
    content: str = Field(..., min_length=10)



class PostUpdate(BaseModel):
    title: Optional[str] = Field(None, min_length=5, max_length=100)
    content: Optional[str] = Field(None, min_length=10)

    class Config:
        from_attributes = True