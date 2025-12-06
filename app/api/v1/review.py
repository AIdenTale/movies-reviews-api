from typing import Any, List

from fastapi import APIRouter, Depends, HTTPException, Query, status
from sqlalchemy import and_, select, update
from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy.orm import selectinload

from app.config import config
from app.core import get_current_user, require_user_watched_movie
from app.models import Movie, Review, User, UserMovie, get_db
from app.schemas import ReviewCreate, ReviewRateRequest, ReviewResponse

router = APIRouter()


@router.get("/{review_id}", response_model=ReviewResponse)
async def get_review(
    review_id: int,
    db: AsyncSession = Depends(get_db),
) -> Any:
    """Получение рецензии"""

    query = (
        select(Review)
        .options(selectinload(Review.movie), selectinload(Review.user))
        .where(Review.id == review_id)
    )
    result = await db.execute(query)
    review = result.scalar_one_or_none()

    if not review:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND, detail="Review not found"
        )

    return review


@router.post("/{movie_id}", response_model=ReviewResponse)
async def create_review(
    movie_id: int,
    review_data: ReviewCreate,
    current_user: User = Depends(get_current_user),
    db: AsyncSession = Depends(get_db),
) -> Any:
    """Создание рецензии"""

    # Проверяем существование фильма
    movie_query = select(Movie).where(Movie.id == movie_id)
    movie_result = await db.execute(movie_query)
    movie = movie_result.scalar_one_or_none()

    if not movie:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND, detail="Movie not found"
        )

    # Проверяем, что пользователь посмотрел фильм
    user_movie_query = select(UserMovie).where(
        and_(UserMovie.user_id == current_user.id, UserMovie.movie_id == movie_id)
    )
    user_movie_result = await db.execute(user_movie_query)
    user_movie = user_movie_result.scalar_one_or_none()

    require_user_watched_movie(user_movie)

    # Проверяем, что пользователь еще не создавал рецензию на этот фильм
    existing_review_query = select(Review).where(
        and_(Review.user_ud == current_user.id, Review.movie_id == movie_id)
    )
    existing_review_result = await db.execute(existing_review_query)
    existing_review = existing_review_result.scalar_one_or_none()

    if existing_review:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="You have already created a review for this movie",
        )

    # Создаем рецензию
    review = Review(
        movie_id=movie_id,
        user_ud=current_user.id,  # Using user_ud as per schema
        rating=0.0,  # Initial rating
        rating_counter=0,  # Initial rating counter
        review_text=review_data.review_text,
        sentiment="neutral",  # Default sentiment, можно добавить анализ
    )

    db.add(review)
    await db.commit()
    await db.refresh(review)

    return review


@router.get("/rate/{review_id}")
async def rate_review(
    review_id: int,
    rate: float = Query(..., ge=config.rating.min_rating, le=config.rating.max_rating),
    current_user: User = Depends(get_current_user),
    db: AsyncSession = Depends(get_db),
) -> Any:
    """Поставить оценку рецензии"""

    # Получаем рецензию
    review_query = select(Review).where(Review.id == review_id)
    review_result = await db.execute(review_query)
    review = review_result.scalar_one_or_none()

    if not review:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND, detail="Review not found"
        )

    # Проверяем, что пользователь посмотрел фильм
    user_movie_query = select(UserMovie).where(
        and_(
            UserMovie.user_id == current_user.id,
            UserMovie.movie_id == review.movie_id,
        )
    )
    user_movie_result = await db.execute(user_movie_query)
    user_movie = user_movie_result.scalar_one_or_none()

    require_user_watched_movie(user_movie)

    # Проверяем, что пользователь не оценивает свою собственную рецензию
    if review.user_ud == current_user.id:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="You cannot rate your own review",
        )

    # Обновляем рейтинг рецензии
    # rating - сумма всех оценок, rating_counter - количество оценок
    new_rating = review.rating + rate
    new_rating_counter = review.rating_counter + 1

    await db.execute(
        update(Review)
        .where(Review.id == review_id)
        .values(rating=new_rating, rating_counter=new_rating_counter)
    )

    await db.commit()

    return {
        "message": "Review rated successfully",
        "new_rating": new_rating,
        "rating_counter": new_rating_counter,
        "average_rating": new_rating / new_rating_counter,
    }


@router.get("/movie/{movie_id}", response_model=List[ReviewResponse])
async def get_movie_reviews(
    movie_id: int,
    db: AsyncSession = Depends(get_db),
) -> Any:
    """Получение всех рецензий для фильма"""

    # Проверяем существование фильма
    movie_query = select(Movie).where(Movie.id == movie_id)
    movie_result = await db.execute(movie_query)
    movie = movie_result.scalar_one_or_none()

    if not movie:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND, detail="Movie not found"
        )

    # Получаем все рецензии для фильма
    reviews_query = (
        select(Review)
        .options(selectinload(Review.user))
        .where(Review.movie_id == movie_id)
        .order_by(Review.created_at.desc())
    )

    result = await db.execute(reviews_query)
    reviews = result.scalars().all()

    return reviews
