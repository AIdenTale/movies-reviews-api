from datetime import timedelta
from typing import Any

from fastapi import APIRouter, Depends, HTTPException, status
from sqlalchemy import select
from sqlalchemy.ext.asyncio import AsyncSession

from app.core import (
    create_access_token,
    get_password_hash,
    store_token_in_redis,
    verify_password,
)
from app.models import User, get_db
from app.schemas import Token, UserCreate, UserLogin, UserResponse

router = APIRouter()


@router.post("/register", response_model=UserResponse)
async def register(
    user_data: UserCreate,
    db: AsyncSession = Depends(get_db),
) -> Any:
    """Регистрация нового пользователя"""

    # Проверяем, существует ли пользователь с таким username
    result = await db.execute(select(User).where(User.username == user_data.username))
    if result.scalar_one_or_none():
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="Username already registered",
        )

    # Проверяем, существует ли пользователь с таким email
    result = await db.execute(select(User).where(User.email == user_data.email))
    if result.scalar_one_or_none():
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="Email already registered",
        )

    # Создаем нового пользователя
    hashed_password = get_password_hash(user_data.password)
    user = User(
        username=user_data.username,
        email=user_data.email,
        password=hashed_password,
        age=user_data.age,
        city=user_data.city,
    )

    db.add(user)
    await db.commit()
    await db.refresh(user)

    return user


@router.post("/auth", response_model=Token)
async def login(
    user_credentials: UserLogin,
    db: AsyncSession = Depends(get_db),
) -> Any:
    """Аутентификация пользователя"""

    # Ищем пользователя по username
    result = await db.execute(
        select(User).where(User.username == user_credentials.username)
    )
    user = result.scalar_one_or_none()

    if not user or not verify_password(user_credentials.password, user.password):
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="Incorrect username or password",
            headers={"WWW-Authenticate": "Bearer"},
        )

    # Создаем JWT токен
    from app.config import config

    access_token_expires = timedelta(minutes=config.jwt.access_token_expire_minutes)
    access_token = create_access_token(
        data={"sub": str(user.id)},
        expires_delta=access_token_expires,
    )

    # Сохраняем токен в Redis
    store_token_in_redis(user.id, access_token)

    return {"access_token": access_token, "token_type": "bearer"}
