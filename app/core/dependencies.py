from typing import Optional

from fastapi import Depends, HTTPException, status
from fastapi.security import HTTPAuthorizationCredentials, HTTPBearer
from sqlalchemy import select
from sqlalchemy.ext.asyncio import AsyncSession

from app.core.security import is_token_valid_in_redis, verify_token
from app.models import User, get_db
from app.schemas import TokenData

# HTTP Bearer схема для токенов
security = HTTPBearer()
optional_security = HTTPBearer(auto_error=False)


async def get_current_user(
    credentials: HTTPAuthorizationCredentials = Depends(security),
    db: AsyncSession = Depends(get_db),
) -> User:
    """Получает текущего пользователя из JWT токена"""
    credentials_exception = HTTPException(
        status_code=status.HTTP_401_UNAUTHORIZED,
        detail="Could not validate credentials",
        headers={"WWW-Authenticate": "Bearer"},
    )

    # Проверяем токен
    payload = verify_token(credentials.credentials)
    if payload is None:
        raise credentials_exception

    # Извлекаем user_id из токена
    user_id_str = payload.get("sub")
    if user_id_str is None:
        raise credentials_exception

    try:
        user_id: int = int(user_id_str)
    except (ValueError, TypeError):
        raise credentials_exception

    # Проверяем токен в Redis
    if not is_token_valid_in_redis(user_id, credentials.credentials):
        raise credentials_exception

    # Получаем пользователя из базы данных
    result = await db.execute(select(User).where(User.id == user_id))
    user = result.scalar_one_or_none()

    if user is None:
        raise credentials_exception

    return user


async def get_optional_current_user(
    credentials: Optional[HTTPAuthorizationCredentials] = Depends(optional_security),
    db: AsyncSession = Depends(get_db),
) -> Optional[User]:
    """Получает текущего пользователя из JWT токена (опционально)"""
    if credentials is None:
        return None

    try:
        # Проверяем токен
        payload = verify_token(credentials.credentials)
        if payload is None:
            return None

        # Извлекаем user_id из токена
        user_id_str = payload.get("sub")
        if user_id_str is None:
            return None

        try:
            user_id: int = int(user_id_str)
        except (ValueError, TypeError):
            return None

        # Проверяем токен в Redis
        if not is_token_valid_in_redis(user_id, credentials.credentials):
            return None

        # Получаем пользователя из базы данных
        result = await db.execute(select(User).where(User.id == user_id))
        user = result.scalar_one_or_none()

        return user
    except Exception:
        return None


def require_user_watched_movie(user_movie_record) -> bool:
    """Проверяет, что пользователь посмотрел фильм"""
    if not user_movie_record or not user_movie_record.is_watched:
        raise HTTPException(
            status_code=status.HTTP_403_FORBIDDEN,
            detail="You must watch the movie before performing this action",
        )
    return True
