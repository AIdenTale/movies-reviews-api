from typing import Any, List

from fastapi import APIRouter, Depends, HTTPException, Query, status
from sqlalchemy import and_, select, update
from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy.orm import selectinload

from app.config import config
from app.core import get_current_user, require_user_watched_movie
from app.models import Comment, Movie, User, UserMovie, get_db
from app.schemas import CommentCreate, CommentRateRequest, CommentResponse

router = APIRouter()


@router.get("/{comment_id}", response_model=CommentResponse)
async def get_comment(
    comment_id: int,
    db: AsyncSession = Depends(get_db),
) -> Any:
    """Получение комментария"""

    query = (
        select(Comment)
        .options(selectinload(Comment.movie), selectinload(Comment.user))
        .where(Comment.id == comment_id)
    )
    result = await db.execute(query)
    comment = result.scalar_one_or_none()

    if not comment:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND, detail="Comment not found"
        )

    return comment


@router.post("/{movie_id}", response_model=CommentResponse)
async def create_comment(
    movie_id: int,
    comment_data: CommentCreate,
    current_user: User = Depends(get_current_user),
    db: AsyncSession = Depends(get_db),
) -> Any:
    """Создание комментария"""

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

    # Создаем комментарий
    comment = Comment(
        movie_id=movie_id,
        user_id=current_user.id,
        text=comment_data.text,
        rating=0.0,  # Initial rating sum
        rating_count=0,  # Initial rating count
    )

    db.add(comment)
    await db.commit()
    await db.refresh(comment)

    return comment


@router.get("/rate/{comment_id}")
async def rate_comment(
    comment_id: int,
    rate: float = Query(..., ge=config.rating.min_rating, le=config.rating.max_rating),
    current_user: User = Depends(get_current_user),
    db: AsyncSession = Depends(get_db),
) -> Any:
    """Поставить оценку комментарию"""

    # Получаем комментарий
    comment_query = select(Comment).where(Comment.id == comment_id)
    comment_result = await db.execute(comment_query)
    comment = comment_result.scalar_one_or_none()

    if not comment:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND, detail="Comment not found"
        )

    # Проверяем, что пользователь посмотрел фильм
    user_movie_query = select(UserMovie).where(
        and_(
            UserMovie.user_id == current_user.id,
            UserMovie.movie_id == comment.movie_id,
        )
    )
    user_movie_result = await db.execute(user_movie_query)
    user_movie = user_movie_result.scalar_one_or_none()

    require_user_watched_movie(user_movie)

    # Проверяем, что пользователь не оценивает свой собственный комментарий
    if comment.user_id == current_user.id:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="You cannot rate your own comment",
        )

    # Обновляем рейтинг комментария
    # rating - сумма всех оценок, rating_count - количество оценок
    new_rating = comment.rating + rate
    new_rating_count = comment.rating_count + 1

    await db.execute(
        update(Comment)
        .where(Comment.id == comment_id)
        .values(rating=new_rating, rating_count=new_rating_count)
    )

    await db.commit()

    return {
        "message": "Comment rated successfully",
        "new_rating": new_rating,
        "rating_count": new_rating_count,
        "average_rating": new_rating / new_rating_count,
    }


@router.get("/movie/{movie_id}", response_model=List[CommentResponse])
async def get_movie_comments(
    movie_id: int,
    db: AsyncSession = Depends(get_db),
) -> Any:
    """Получение всех комментариев для фильма"""

    # Проверяем существование фильма
    movie_query = select(Movie).where(Movie.id == movie_id)
    movie_result = await db.execute(movie_query)
    movie = movie_result.scalar_one_or_none()

    if not movie:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND, detail="Movie not found"
        )

    # Получаем все комментарии для фильма
    comments_query = (
        select(Comment)
        .options(selectinload(Comment.user))
        .where(Comment.movie_id == movie_id)
        .order_by(Comment.id.desc())
    )

    result = await db.execute(comments_query)
    comments = result.scalars().all()

    return comments
