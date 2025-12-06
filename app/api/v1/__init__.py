from fastapi import APIRouter

from .auth import router as auth_router
from .comment import router as comment_router
from .movie import router as movie_router
from .review import router as review_router

# Создаем основной роутер для API v1
router = APIRouter(prefix="/api/v1")

# Подключаем роутеры для разных разделов API
router.include_router(auth_router, prefix="/user", tags=["authentication"])
router.include_router(movie_router, prefix="/movie", tags=["movies"])
router.include_router(review_router, prefix="/review", tags=["reviews"])
router.include_router(comment_router, prefix="/comment", tags=["comments"])

__all__ = ["router"]
