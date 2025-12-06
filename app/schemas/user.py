from typing import Optional

from pydantic import BaseModel, EmailStr, validator

from app.config import config


class UserBase(BaseModel):
    username: str
    email: EmailStr
    age: Optional[int] = None
    city: Optional[str] = None


class UserCreate(UserBase):
    password: str

    @validator("password")
    def validate_password(cls, v):
        if len(v) < config.security.password_min_length:
            raise ValueError(
                f"Password must be at least {config.security.password_min_length} characters long"
            )
        return v


class UserLogin(BaseModel):
    username: str
    password: str


class UserResponse(UserBase):
    id: int

    class Config:
        from_attributes = True


class Token(BaseModel):
    access_token: str
    token_type: str = "bearer"


class TokenData(BaseModel):
    user_id: Optional[int] = None
