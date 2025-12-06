from pathlib import Path
from typing import List, Optional

import yaml
from pydantic_settings import BaseSettings


class DatabaseConfig(BaseSettings):
    host: str
    port: int
    name: str
    user: str
    password: str
    echo: bool = False

    @property
    def url(self) -> str:
        return f"postgresql+asyncpg://{self.user}:{self.password}@{self.host}:{self.port}/{self.name}"


class RedisConfig(BaseSettings):
    host: str
    port: int
    db: int = 0
    password: Optional[str] = None
    decode_responses: bool = True

    @property
    def url(self) -> str:
        if self.password:
            return f"redis://:{self.password}@{self.host}:{self.port}/{self.db}"
        return f"redis://{self.host}:{self.port}/{self.db}"


class JWTConfig(BaseSettings):
    secret_key: str
    algorithm: str = "HS256"
    access_token_expire_minutes: int = 30
    refresh_token_expire_days: int = 7


class AppConfig(BaseSettings):
    title: str
    description: str
    version: str
    debug: bool = False
    host: str = "0.0.0.0"
    port: int = 8000


class RatingConfig(BaseSettings):
    min_rating: float = 1.0
    max_rating: float = 10.0


class PaginationConfig(BaseSettings):
    default_page_size: int = 10
    max_page_size: int = 100


class RecommendationsConfig(BaseSettings):
    max_recommendations: int = 10
    fallback_to_random: bool = True


class SecurityConfig(BaseSettings):
    password_min_length: int = 8
    bcrypt_rounds: int = 12


class CORSConfig(BaseSettings):
    origins: List[str]
    allow_credentials: bool = True
    allow_methods: List[str] = ["*"]
    allow_headers: List[str] = ["*"]


class Config:
    def __init__(self, config_path: str = "config.yaml"):
        self.config_path = Path(config_path)
        self._load_config()

    def _load_config(self):
        if not self.config_path.exists():
            raise FileNotFoundError(f"Config file {self.config_path} not found")

        with open(self.config_path, "r", encoding="utf-8") as f:
            config_data = yaml.safe_load(f)

        self.database = DatabaseConfig(**config_data["database"])
        self.redis = RedisConfig(**config_data["redis"])
        self.jwt = JWTConfig(**config_data["jwt"])
        self.app = AppConfig(**config_data["app"])
        self.rating = RatingConfig(**config_data.get("rating", {}))
        self.pagination = PaginationConfig(**config_data.get("pagination", {}))
        self.recommendations = RecommendationsConfig(
            **config_data.get("recommendations", {})
        )
        self.security = SecurityConfig(**config_data.get("security", {}))
        self.cors = CORSConfig(**config_data["cors"])


# Глобальный объект конфигурации
config = Config()
