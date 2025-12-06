from typing import Any, List, Optional

from fastapi import APIRouter, Depends, HTTPException, Query, status
from sqlalchemy import and_, func, select
from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy.orm import selectinload

from app.config import config
from app.core import get_current_user, get_optional_current_user
from app.models import Movie, Tag, User, UserMovie, get_db
from app.schemas import (
    MovieActionsRequest,
    MovieDetailResponse,
    MovieListResponse,
    MovieResponse,
)

router = APIRouter()


@router.get("/select/", response_model=List[MovieResponse])
async def get_recommended_movies_by_ids(
    ids: List[int] = Query(..., alias="ids"),
    db: AsyncSession = Depends(get_db),
) -> Any:
    """Получение рекомендованных фильмов на основе списка фильмов"""

    if not ids:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="At least one movie ID is required",
        )

    # Получаем теги для указанных фильмов
    from app.models.movie import movie_tags_table

    tag_query = select(movie_tags_table.c.tag_id).where(
        movie_tags_table.c.movie_id.in_(ids)
    )
    tag_result = await db.execute(tag_query)
    tag_ids = [row[0] for row in tag_result.fetchall()]

    if not tag_ids:
        # Если у фильмов нет тегов, возвращаем случайные фильмы
        random_query = (
            select(Movie)
            .options(selectinload(Movie.tags))
            .order_by(func.random())
            .limit(config.recommendations.max_recommendations)
        )
        random_result = await db.execute(random_query)
        return random_result.scalars().all()

    # Ищем фильмы с похожими тегами, исключая исходные фильмы
    recommended_query = (
        select(Movie)
        .options(selectinload(Movie.tags))
        .join(movie_tags_table, Movie.id == movie_tags_table.c.movie_id)
        .where(and_(movie_tags_table.c.tag_id.in_(tag_ids), ~Movie.id.in_(ids)))
        .group_by(Movie.id)
        .order_by(func.count(movie_tags_table.c.tag_id).desc())
        .limit(config.recommendations.max_recommendations)
    )

    recommended_result = await db.execute(recommended_query)
    return recommended_result.scalars().all()


@router.get("/similar/{movie_id}")
async def get_similar_movies(
    movie_id: int,
    db: AsyncSession = Depends(get_db),
) -> List[MovieResponse]:
    """Получение похожих фильмов"""

    # Проверяем существование фильма
    movie_query = select(Movie).where(Movie.id == movie_id)
    movie_result = await db.execute(movie_query)
    movie = movie_result.scalar_one_or_none()

    if not movie:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND, detail="Movie not found"
        )

    # Получаем теги фильма (используем напрямую таблицу movie_tags)
    from app.models.movie import movie_tags_table

    tag_query = select(movie_tags_table.c.tag_id).where(
        movie_tags_table.c.movie_id == movie_id
    )
    tag_result = await db.execute(tag_query)
    tag_ids = [row[0] for row in tag_result.fetchall()]

    if not tag_ids:
        # Если у фильма нет тегов, возвращаем случайные фильмы
        random_query = (
            select(Movie)
            .options(selectinload(Movie.tags))
            .where(Movie.id != movie_id)
            .order_by(func.random())
            .limit(config.recommendations.max_recommendations)
        )
        random_result = await db.execute(random_query)
        return random_result.scalars().all()

    # Ищем похожие фильмы по тегам
    similar_query = (
        select(Movie)
        .options(selectinload(Movie.tags))
        .join(movie_tags_table, Movie.id == movie_tags_table.c.movie_id)
        .where(and_(movie_tags_table.c.tag_id.in_(tag_ids), Movie.id != movie_id))
        .group_by(Movie.id)
        .order_by(func.count(movie_tags_table.c.tag_id).desc())
        .limit(config.recommendations.max_recommendations)
    )

    similar_result = await db.execute(similar_query)
    return similar_result.scalars().all()


@router.get("/favorite", response_model=List[MovieResponse])
async def get_favorite_movies(
    current_user: User = Depends(get_current_user),
    db: AsyncSession = Depends(get_db),
) -> Any:
    """Получение списка любимых фильмов пользователя"""

    favorite_query = (
        select(Movie)
        .options(selectinload(Movie.tags))
        .join(UserMovie, Movie.id == UserMovie.movie_id)
        .where(
            and_(UserMovie.user_id == current_user.id, UserMovie.is_favorite == True)
        )
    )

    favorite_result = await db.execute(favorite_query)
    return favorite_result.scalars().all()


@router.get("/watched", response_model=List[MovieResponse])
async def get_watched_movies(
    current_user: User = Depends(get_current_user),
    db: AsyncSession = Depends(get_db),
) -> Any:
    """Получение списка просмотренных фильмов пользователя"""

    watched_query = (
        select(Movie)
        .options(selectinload(Movie.tags))
        .join(UserMovie, Movie.id == UserMovie.movie_id)
        .where(and_(UserMovie.user_id == current_user.id, UserMovie.is_watched == True))
    )

    watched_result = await db.execute(watched_query)
    return watched_result.scalars().all()


@router.get("/{movie_id}", response_model=MovieDetailResponse)
async def get_movie(
    movie_id: int,
    current_user: Optional[User] = Depends(get_optional_current_user),
    db: AsyncSession = Depends(get_db),
) -> Any:
    """Получение информации о фильме"""

    # Получаем фильм с тегами
    query = select(Movie).options(selectinload(Movie.tags)).where(Movie.id == movie_id)
    result = await db.execute(query)
    movie = result.scalar_one_or_none()

    if not movie:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND, detail="Movie not found"
        )

    movie_dict = {
        "id": movie.id,
        "title": movie.title,
        "original_title": movie.original_title,
        "release_year": movie.release_year,
        "country": movie.country,
        "description": movie.description,
        "poster_url": movie.poster_url,
        "avg_rating": movie.avg_rating,
        "review_count": movie.review_count,
        "created_at": movie.created_at,
        "updated_at": movie.updated_at,
        "tags": [
            {"id": tag.id, "name": tag.name, "type": tag.type} for tag in movie.tags
        ],
        "is_favorite": False,
        "is_watched": False,
    }

    # Если пользователь авторизован, получаем его отношения с фильмом
    if current_user:
        user_movie_query = select(UserMovie).where(
            and_(UserMovie.user_id == current_user.id, UserMovie.movie_id == movie_id)
        )
        user_movie_result = await db.execute(user_movie_query)
        user_movie = user_movie_result.scalar_one_or_none()

        if user_movie:
            movie_dict["is_favorite"] = user_movie.is_favorite
            movie_dict["is_watched"] = user_movie.is_watched

    return movie_dict


@router.post("/{movie_id}")
async def movie_actions(
    movie_id: int,
    actions: List[str] = Query(..., alias="actions"),
    current_user: User = Depends(get_current_user),
    db: AsyncSession = Depends(get_db),
) -> Any:
    """Применение действий к фильму (добавление в избранное, отметка как просмотренный)"""

    # Проверяем существование фильма
    movie_query = select(Movie).where(Movie.id == movie_id)
    movie_result = await db.execute(movie_query)
    movie = movie_result.scalar_one_or_none()

    if not movie:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND, detail="Movie not found"
        )

    # Валидируем действия
    allowed_actions = ["make_favorite", "make_watched"]
    for action in actions:
        if action not in allowed_actions:
            raise HTTPException(
                status_code=status.HTTP_400_BAD_REQUEST,
                detail=f"Invalid action: {action}. Allowed actions: {allowed_actions}",
            )

    # Получаем или создаем запись user_movie
    user_movie_query = select(UserMovie).where(
        and_(UserMovie.user_id == current_user.id, UserMovie.movie_id == movie_id)
    )
    user_movie_result = await db.execute(user_movie_query)
    user_movie = user_movie_result.scalar_one_or_none()

    if not user_movie:
        user_movie = UserMovie(
            user_id=current_user.id,
            movie_id=movie_id,
            is_favorite=False,
            is_watched=False,
        )
        db.add(user_movie)

    # Применяем действия
    for action in actions:
        if action == "make_favorite":
            user_movie.is_favorite = True
        elif action == "make_watched":
            user_movie.is_watched = True

    await db.commit()

    return {"message": "Actions applied successfully"}
