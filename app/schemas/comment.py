from datetime import datetime
from typing import Optional

from pydantic import BaseModel, validator

from app.config import config


class CommentBase(BaseModel):
    text: str


class CommentCreate(CommentBase):
    pass


class CommentResponse(CommentBase):
    id: int
    movie_id: int
    user_id: int
    rating: float
    rating_count: int
    username: Optional[str] = None

    class Config:
        from_attributes = True


class CommentDetailResponse(CommentResponse):
    movie_title: Optional[str] = None


class CommentListResponse(BaseModel):
    comments: list[CommentResponse]
    total: int
    page: int
    limit: int


class CommentRateRequest(BaseModel):
    rate: float

    @validator("rate")
    def validate_rate(cls, v):
        if not (config.rating.min_rating <= v <= config.rating.max_rating):
            raise ValueError(
                f"Rating must be between {config.rating.min_rating} and {config.rating.max_rating}"
            )
        return v
