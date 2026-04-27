from pydantic import BaseModel, EmailStr
from datetime import datetime

# User schemas
class UserCreate(BaseModel):
    username: str
    email: EmailStr
    password: str

class UserOut(BaseModel):
    id: int
    username: str
    email: EmailStr
    class Config: from_attributes = True

# Post schemas
class PostCreate(BaseModel):
    title: str
    content: str
    author_id: int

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


# Comment schemas
class CommentCreate(BaseModel):
    text: str
    post_id: int
    author_id: int
