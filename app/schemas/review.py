from datetime import datetime
from typing import Optional

from pydantic import BaseModel, validator

from app.config import config


class ReviewBase(BaseModel):
    review_text: str


class ReviewCreate(ReviewBase):
    pass


class ReviewResponse(ReviewBase):
    id: int
    movie_id: int
    user_id: int
    rating: float
    rating_counter: int
    sentiment: str
    created_at: datetime
    updated_at: datetime
    username: Optional[str] = None

    class Config:
        from_attributes = True


class ReviewDetailResponse(ReviewResponse):
    movie_title: Optional[str] = None


class ReviewListResponse(BaseModel):
    reviews: list[ReviewResponse]
    total: int
    page: int
    limit: int


class ReviewRateRequest(BaseModel):
    rate: float

    @validator("rate")
    def validate_rate(cls, v):
        if not (config.rating.min_rating <= v <= config.rating.max_rating):
            raise ValueError(
                f"Rating must be between {config.rating.min_rating} and {config.rating.max_rating}"
            )
        return v
