from sqlalchemy import (
    Boolean,
    Column,
    ForeignKey,
    Integer,
)
from sqlalchemy.orm import relationship

from .database import Base


class UserMovie(Base):
    __tablename__ = "user_movie"

    user_id = Column(Integer, ForeignKey("user.id"), primary_key=True, nullable=False)
    movie_id = Column(
        Integer, ForeignKey("movies.id"), primary_key=True, nullable=False
    )
    is_favorite = Column(Boolean, nullable=False, default=False)
    is_watched = Column(Boolean, nullable=False, default=False)

    # Relationships
    user = relationship("User", back_populates="user_movies")
    movie = relationship("Movie", back_populates="user_movies")
