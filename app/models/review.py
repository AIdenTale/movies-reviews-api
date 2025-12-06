from sqlalchemy import (
    Column,
    DateTime,
    Float,
    ForeignKey,
    Integer,
    Numeric,
    String,
    Text,
)
from sqlalchemy.orm import relationship
from sqlalchemy.sql import func

from .database import Base


class Review(Base):
    __tablename__ = "reviews"

    id = Column(Integer, primary_key=True, index=True)
    movie_id = Column(
        Integer, ForeignKey("movies.id", ondelete="CASCADE"), nullable=False, index=True
    )
    user_ud = Column(
        Integer, ForeignKey("user.id"), nullable=False
    )  # Note: using user_ud as in the SQL schema
    rating = Column(Float, nullable=False)
    rating_counter = Column(Integer, nullable=False)
    review_text = Column(Text, nullable=False)
    sentiment = Column(String(20), nullable=False)
    created_at = Column(DateTime(timezone=False), nullable=False, default=func.now())
    updated_at = Column(
        DateTime(timezone=False),
        nullable=False,
        default=func.now(),
        onupdate=func.now(),
    )

    # Relationships
    movie = relationship("Movie", back_populates="reviews")
    user = relationship("User", back_populates="reviews", foreign_keys=[user_ud])
    keywords = relationship(
        "ReviewKeyword", back_populates="review", cascade="all, delete-orphan"
    )
    user_reviews = relationship("UserReview", back_populates="review")

    # Property for schema compatibility
    @property
    def user_id(self):
        return self.user_ud

    @user_id.setter
    def user_id(self, value):
        self.user_ud = value


class ReviewKeyword(Base):
    __tablename__ = "review_keywords"

    id = Column(Integer, primary_key=True, index=True)
    review_id = Column(Integer, ForeignKey("reviews.id", ondelete="CASCADE"))
    keyword = Column(String(100))
    weight = Column(Numeric(4, 3), default=0.0)

    # Relationships
    review = relationship("Review", back_populates="keywords")
