from sqlalchemy import (
    Column,
    Float,
    ForeignKey,
    Integer,
    Text,
)
from sqlalchemy.orm import relationship

from .database import Base


class Comment(Base):
    __tablename__ = "comments"

    id = Column(Integer, primary_key=True, index=True)
    movie_id = Column(Integer, ForeignKey("movies.id"), nullable=False)
    user_id = Column(Integer, ForeignKey("user.id"), nullable=False)
    text = Column(Text, nullable=False)
    rating = Column(Float, nullable=False, default=0.0)
    rating_count = Column(Integer, default=0)

    # Relationships
    movie = relationship("Movie", back_populates="comments")
    user = relationship("User", back_populates="comments")
