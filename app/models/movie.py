from sqlalchemy import (
    Column,
    DateTime,
    ForeignKey,
    Integer,
    Numeric,
    String,
    Table,
    Text,
)
from sqlalchemy.orm import relationship
from sqlalchemy.sql import func

from .database import Base

# Association table for many-to-many relationship between Movie and Tag
movie_tags_table = Table(
    "movie_tags",
    Base.metadata,
    Column(
        "movie_id",
        Integer,
        ForeignKey("movies.id", ondelete="CASCADE"),
        primary_key=True,
    ),
    Column(
        "tag_id", Integer, ForeignKey("tags.id", ondelete="CASCADE"), primary_key=True
    ),
)


class Movie(Base):
    __tablename__ = "movies"

    id = Column(Integer, primary_key=True, index=True)
    title = Column(String(255), nullable=False)
    original_title = Column(String(255), nullable=True)
    release_year = Column(Integer, nullable=True)
    country = Column(String(100), nullable=True)
    description = Column(Text, nullable=True)
    poster_url = Column(Text, nullable=True)
    avg_rating = Column(Numeric(3, 2), default=0.00)
    review_count = Column(Integer, default=0)
    created_at = Column(DateTime(timezone=False), default=func.now())
    updated_at = Column(
        DateTime(timezone=False), default=func.now(), onupdate=func.now()
    )

    # Relationships
    reviews = relationship("Review", back_populates="movie")
    comments = relationship("Comment", back_populates="movie")
    user_movies = relationship("UserMovie", back_populates="movie")
    tags = relationship("Tag", secondary=movie_tags_table, back_populates="movies")


class Tag(Base):
    __tablename__ = "tags"

    id = Column(Integer, primary_key=True, index=True)
    name = Column(String(100), nullable=False, unique=True)
    type = Column(String(50), default="keyword")

    # Relationships
    movies = relationship("Movie", secondary=movie_tags_table, back_populates="tags")
