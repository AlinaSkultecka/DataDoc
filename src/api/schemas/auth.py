"""Request and response schemas for authentication."""

from datetime import datetime
from typing import Literal

from pydantic import BaseModel, ConfigDict, Field


class LoginRequest(BaseModel):
    """Credentials submitted by a user."""

    model_config = ConfigDict(extra="forbid")

    email: str = Field(
        min_length=1,
        max_length=320,
    )

    password: str = Field(
        min_length=1,
        max_length=128,
        repr=False,
    )


class UserResponse(BaseModel):
    """Public representation of an authenticated user."""

    model_config = ConfigDict(
        from_attributes=True
    )

    id: int
    email: str
    role: Literal["user", "admin"]
    is_active: bool
    created_at: datetime
    last_login_at: datetime | None


class LoginResponse(BaseModel):
    """Response returned after successful login."""

    user: UserResponse
    expires_at: datetime


class LogoutResponse(BaseModel):
    """Response returned after successful logout."""

    message: str