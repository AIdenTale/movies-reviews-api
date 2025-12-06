from datetime import datetime, timedelta
from typing import Optional

import redis
from jose import JWTError, jwt
from passlib.context import CryptContext

from app.config import config

# Контекст для хэширования паролей
pwd_context = CryptContext(schemes=["pbkdf2_sha256"], deprecated="auto")

# Подключение к Redis
redis_client = redis.Redis.from_url(
    config.redis.url, decode_responses=config.redis.decode_responses
)


def verify_password(plain_password: str, hashed_password: str) -> bool:
    """Проверяет пароль"""
    return pwd_context.verify(plain_password, hashed_password)


def get_password_hash(password: str) -> str:
    """Хэширует пароль"""
    return pwd_context.hash(password)


def create_access_token(data: dict, expires_delta: Optional[timedelta] = None) -> str:
    """Создает JWT токен"""
    to_encode = data.copy()

    if expires_delta:
        expire = datetime.utcnow() + expires_delta
    else:
        expire = datetime.utcnow() + timedelta(
            minutes=config.jwt.access_token_expire_minutes
        )

    to_encode.update({"exp": expire})

    encoded_jwt = jwt.encode(
        to_encode, config.jwt.secret_key, algorithm=config.jwt.algorithm
    )

    return encoded_jwt


def verify_token(token: str) -> Optional[dict]:
    """Проверяет JWT токен"""
    try:
        payload = jwt.decode(
            token, config.jwt.secret_key, algorithms=[config.jwt.algorithm]
        )
        return payload
    except JWTError:
        return None


def store_token_in_redis(user_id: int, token: str) -> None:
    """Сохраняет токен в Redis"""
    redis_key = f"user_token:{user_id}"
    redis_client.setex(
        redis_key, timedelta(minutes=config.jwt.access_token_expire_minutes), token
    )


def get_token_from_redis(user_id: int) -> Optional[str]:
    """Получает токен из Redis"""
    redis_key = f"user_token:{user_id}"
    return redis_client.get(redis_key)


def delete_token_from_redis(user_id: int) -> None:
    """Удаляет токен из Redis"""
    redis_key = f"user_token:{user_id}"
    redis_client.delete(redis_key)


def is_token_valid_in_redis(user_id: int, token: str) -> bool:
    """Проверяет валидность токена в Redis"""
    stored_token = get_token_from_redis(user_id)
    return stored_token == token if stored_token else False
