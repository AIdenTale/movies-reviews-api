import asyncio
from contextlib import asynccontextmanager

from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware

from app.api import v1_router
from app.config import config
from app.models import init_db


@asynccontextmanager
async def lifespan(app: FastAPI):
    """Управление жизненным циклом приложения"""
    # Startup
    await init_db()
    yield
    # Shutdown
    pass


# Создаем FastAPI приложение
app = FastAPI(
    title=config.app.title,
    description=config.app.description,
    version=config.app.version,
    debug=config.app.debug,
    lifespan=lifespan,
)

# Настраиваем CORS
app.add_middleware(
    CORSMiddleware,
    allow_origins=config.cors.origins,
    allow_credentials=config.cors.allow_credentials,
    allow_methods=config.cors.allow_methods,
    allow_headers=config.cors.allow_headers,
)

# Подключаем роутеры
app.include_router(v1_router)


@app.get("/")
async def root():
    """Корневой эндпоинт"""
    return {
        "message": "Movies Review API",
        "version": config.app.version,
        "status": "running",
    }


@app.get("/health")
async def health_check():
    """Проверка здоровья сервиса"""
    return {"status": "healthy"}


if __name__ == "__main__":
    import uvicorn

    uvicorn.run(
        "main:app",
        host=config.app.host,
        port=config.app.port,
        reload=config.app.debug,
    )
