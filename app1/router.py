from typing import Optional, List
from fastapi import APIRouter, Depends, HTTPException, status, Query
from fastapi.security import OAuth2PasswordRequestForm
from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy import select
from sqlalchemy.orm import selectinload
from database import get_db
from app1 import models, schemas, auth

router = APIRouter()


@router.post("/login", response_model=schemas.Token, tags=["Auth"])
async def login(
    form_data: OAuth2PasswordRequestForm = Depends(),
    db: AsyncSession = Depends(get_db)
):
    query = select(models.User).where(models.User.username == form_data.username)
    result = await db.execute(query)
    user = result.scalar_one_or_none()

    if not user or not auth.verify_password(form_data.password, user.hashed_password):
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="Username yoki parol xato"
        )

    access_token = auth.create_access_token(data={"sub": user.username})
    return {"access_token": access_token, "token_type": "bearer"}

# --- 2. USER REGISTRATION ---
@router.post("/users/", response_model=schemas.UserOut, tags=["Users"], status_code=status.HTTP_201_CREATED)
async def create_user(user: schemas.UserCreate, db: AsyncSession = Depends(get_db)):
    # Email borligini tekshirish professional yondashuv
    hashed_pwd = auth.hash_password(user.password)
    new_user = models.User(
        username=user.username,
        email=user.email,
        hashed_password=hashed_pwd
    )
    db.add(new_user)
    await db.commit()
    await db.refresh(new_user)
    return new_user

# --- 3. POSTS (CRUD & SEARCH) ---
@router.get("/posts/", response_model=List[schemas.PostOut], tags=["Posts"])
async def get_posts(
    search: Optional[str] = Query(None, description="Sarlavha bo'yicha qidirish"),
    limit: int = Query(10, le=100),
    offset: int = 0,
    db: AsyncSession = Depends(get_db)
):
    # selectinload orqali kommentlarni ham yuklaymiz
    query = select(models.Post).options(selectinload(models.Post.comments))

    if search:
        query = query.where(models.Post.title.ilike(f"%{search}%"))

    query = query.limit(limit).offset(offset)
    result = await db.execute(query)
    return result.scalars().all()

@router.get("/posts/{post_id}", response_model=schemas.PostOut, tags=["Posts"])
async def get_post(post_id: int, db: AsyncSession = Depends(get_db)):
    query = select(models.Post).options(
        selectinload(models.Post.comments)
    ).where(models.Post.id == post_id)

    result = await db.execute(query)
    post = result.scalar_one_or_none()

    if not post:
        raise HTTPException(status_code=404, detail="Post topilmadi")
    return post


# --- POST  ---

# 1. Yangi post yaratish (Faqat login qilganlar uchun)
@router.post("/posts/", response_model=schemas.PostOut, tags=["Posts"], status_code=status.HTTP_201_CREATED)
async def create_post(
        post: schemas.PostCreate,
        db: AsyncSession = Depends(get_db),
        current_user: models.User = Depends(auth.get_current_user)
):
    new_post = models.Post(
        **post.model_dump(),
        author_id=current_user.id
    )
    db.add(new_post)
    await db.commit()
    await db.refresh(new_post)
    return new_post


# 2. Postni tahrirlash (Faqat post muallifi uchun)
@router.put("/posts/{post_id}", response_model=schemas.PostOut, tags=["Posts"])
async def update_post(
        post_id: int,
        post_data: schemas.PostUpdate,
        db: AsyncSession = Depends(get_db),
        current_user: models.User = Depends(auth.get_current_user)
):
    query = select(models.Post).where(models.Post.id == post_id)
    result = await db.execute(query)
    post = result.scalar_one_or_none()

    if not post:
        raise HTTPException(status_code=404, detail="Post topilmadi")

    if post.author_id != current_user.id:
        raise HTTPException(status_code=403, detail="Siz faqat o'zingiz yozgan postni tahrirlay olasiz")

    # Faqat yuborilgan maydonlarni yangilaymiz
    update_data = post_data.model_dump(exclude_unset=True)
    for key, value in update_data.items():
        setattr(post, key, value)

    await db.commit()
    await db.refresh(post)
    return post


# 3. Postni o'chirish (Faqat post muallifi uchun)
@router.delete("/posts/{post_id}", tags=["Posts"], status_code=status.HTTP_204_NO_CONTENT)
async def delete_post(
        post_id: int,
        db: AsyncSession = Depends(get_db),
        current_user: models.User = Depends(auth.get_current_user)
):
    query = select(models.Post).where(models.Post.id == post_id)
    result = await db.execute(query)
    post = result.scalar_one_or_none()

    if not post:
        raise HTTPException(status_code=404, detail="Post topilmadi")

    if post.author_id != current_user.id:
        raise HTTPException(status_code=403, detail="Siz faqat o'zingiz yozgan postni o'chira olasiz")

    await db.delete(post)
    await db.commit()
    return None

# --- 4. COMMENTS ---
@router.post("/comments/", tags=["Comments"], status_code=status.HTTP_201_CREATED)
async def create_comment(comment: schemas.CommentCreate, db: AsyncSession = Depends(get_db)):
    new_comment = models.Comment(**comment.model_dump() if hasattr(comment, 'model_dump') else comment.dict())
    db.add(new_comment)
    await db.commit()
    await db.refresh(new_comment)
    return new_comment

# --- PROFILE (Sening ma'lumotlaring) ---
@router.get("/users/me", response_model=schemas.UserOut, tags=["Users"])
async def get_me(current_user: models.User = Depends(auth.get_current_user)):
    return current_user

# --- LOGOUT (Klient uchun tushuntirish) ---
@router.post("/logout", tags=["Auth"])
async def logout():
    return {"message": "Muvaffaqiyatli chiqildi. Eslatma: Frontend tomonda tokenni o'chirib tashlang."}


# --- COMMENT FULL CRUD ---

# 1. Izoh qoldirish
@router.post("/comments/", response_model=schemas.CommentOut, tags=["Comments"], status_code=status.HTTP_201_CREATED)
async def create_comment(
        comment: schemas.CommentCreate,
        db: AsyncSession = Depends(get_db),
        current_user: models.User = Depends(auth.get_current_user)  # Faqat login qilganlar
):
    new_comment = models.Comment(
        **comment.model_dump(),
        author_id=current_user.id
    )
    db.add(new_comment)
    await db.commit()
    await db.refresh(new_comment)
    return new_comment


# 2. Ma'lum bir postga tegishli barcha izohlarni ko'rish
@router.get("/posts/{post_id}/comments", response_model=List[schemas.CommentOut], tags=["Comments"])
async def get_post_comments(post_id: int, db: AsyncSession = Depends(get_db)):
    query = select(models.Comment).where(models.Comment.post_id == post_id)
    result = await db.execute(query)
    return result.scalars().all()


# 3. Izohni tahrirlash (Faqat egasi uchun)
@router.put("/comments/{comment_id}", response_model=schemas.CommentOut, tags=["Comments"])
async def update_comment(
        comment_id: int,
        comment_data: schemas.CommentUpdate,
        db: AsyncSession = Depends(get_db),
        current_user: models.User = Depends(auth.get_current_user)
):
    query = select(models.Comment).where(models.Comment.id == comment_id)
    result = await db.execute(query)
    comment = result.scalar_one_or_none()

    if not comment:
        raise HTTPException(status_code=404, detail="Izoh topilmadi")

    if comment.author_id != current_user.id:
        raise HTTPException(status_code=403, detail="Siz faqat o'z izohingizni tahrirlay olasiz")

    comment.text = comment_data.text
    await db.commit()
    await db.refresh(comment)
    return comment


# 4. Izohni o'chirish (Faqat egasi uchun)
@router.delete("/comments/{comment_id}", tags=["Comments"])
async def delete_comment(
        comment_id: int,
        db: AsyncSession = Depends(get_db),
        current_user: models.User = Depends(auth.get_current_user)
):
    query = select(models.Comment).where(models.Comment.id == comment_id)
    result = await db.execute(query)
    comment = result.scalar_one_or_none()

    if not comment:
        raise HTTPException(status_code=404, detail="Izoh topilmadi")

    if comment.author_id != current_user.id:
        raise HTTPException(status_code=403, detail="Siz faqat o'z izohingizni o'chira olasiz")

    await db.delete(comment)
    await db.commit()
    return {"message": "Izoh muvaffaqiyatli o'chirildi"}