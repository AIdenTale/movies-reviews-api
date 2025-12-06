from sqlalchemy import Column, Integer, String, Text
from sqlalchemy.orm import relationship

from .database import Base


class User(Base):
    __tablename__ = "user"

    id = Column(Integer, primary_key=True, index=True)
    username = Column(String(255), nullable=False)
    email = Column(String(600), nullable=False)
    password = Column(String(255), nullable=False)
    age = Column(Integer, nullable=True)
    city = Column(Text, nullable=True)

    # Relationships
    reviews = relationship("Review", back_populates="user")
    comments = relationship("Comment", back_populates="user")
    user_movies = relationship("UserMovie", back_populates="user")
    user_reviews = relationship("UserReview", back_populates="user")
