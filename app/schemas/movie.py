from datetime import datetime
from decimal import Decimal
from typing import List, Optional

from pydantic import BaseModel


class TagResponse(BaseModel):
    id: int
    name: str
    type: str

    class Config:
        from_attributes = True


class MovieBase(BaseModel):
    title: str
    original_title: Optional[str] = None
    release_year: Optional[int] = None
    country: Optional[str] = None
    description: Optional[str] = None
    poster_url: Optional[str] = None


class MovieResponse(MovieBase):
    id: int
    avg_rating: Decimal
    review_count: int
    created_at: datetime
    updated_at: datetime
    tags: List[TagResponse] = []

    class Config:
        from_attributes = True


class MovieDetailResponse(MovieResponse):
    is_favorite: bool = False
    is_watched: bool = False


class MovieListResponse(BaseModel):
    movies: List[MovieResponse]
    total: int
    page: int
    limit: int


class MovieActionsRequest(BaseModel):
    actions: List[str]

    def validate_actions(self):
        allowed_actions = ["make_favorite", "make_watched"]
        for action in self.actions:
            if action not in allowed_actions:
                raise ValueError(
                    f"Invalid action: {action}. Allowed actions: {allowed_actions}"
                )
