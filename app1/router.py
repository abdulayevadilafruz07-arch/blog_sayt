from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy import select
from database import get_db
from app1 import models, schemas

router = APIRouter()

# --- USER QISMI ---
@router.post("/users/", response_model=schemas.UserOut, tags=["Users"])
async def create_user(user: schemas.UserCreate, db: AsyncSession = Depends(get_db)):
    new_user = models.User(
        username=user.username,
        email=user.email,
        hashed_password=user.password # Real loyihada hash qilinadi
    )
    db.add(new_user)
    await db.commit()
    await db.refresh(new_user)
    return new_user

# --- POST QISMI ---
@router.post("/posts/", response_model=schemas.PostOut, tags=["Posts"])
async def create_post(post: schemas.PostCreate, db: AsyncSession = Depends(get_db)):
    # author_id ni schemas orqali yoki vaqtincha qo'lda beramiz
    new_post = models.Post(**post.dict())
    db.add(new_post)
    await db.commit()
    await db.refresh(new_post)
    return new_post

@router.get("/posts/", response_model=list[schemas.PostOut], tags=["Posts"])
async def get_all_posts(db: AsyncSession = Depends(get_db)):
    result = await db.execute(select(models.Post))
    return result.scalars().all()

# --- COMMENT QISMI ---
@router.post("/comments/", tags=["Comments"])
async def create_comment(comment: schemas.CommentCreate, db: AsyncSession = Depends(get_db)):
    new_comment = models.Comment(**comment.dict())
    db.add(new_comment)
    await db.commit()
    await db.refresh(new_comment)
    return new_comment


from sqlalchemy.orm import selectinload


@router.get("/posts/{post_id}", response_model=schemas.PostOut)
async def get_post(post_id: int, db: AsyncSession = Depends(get_db)):
    # Postni va unga tegishli kommentlarni bitta so'rovda yuklaymiz
    query = select(models.Post).options(
        selectinload(models.Post.comments)
    ).where(models.Post.id == post_id)

    result = await db.execute(query)
    post = result.scalar_one_or_none()

    if not post:
        raise HTTPException(status_code=404, detail="Post topilmadi")
    return post