from sqlalchemy import (
    Column,
    ForeignKey,
    Integer,
)
from sqlalchemy.orm import relationship

from .database import Base


class UserReview(Base):
    __tablename__ = "user_review"

    user_id = Column(Integer, ForeignKey("user.id"), primary_key=True, nullable=False)
    review_id = Column(
        Integer, ForeignKey("reviews.id"), primary_key=True, nullable=False
    )

    # Relationships
    user = relationship("User", back_populates="user_reviews")
    review = relationship("Review", back_populates="user_reviews")
