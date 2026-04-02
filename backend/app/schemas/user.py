"""
Pydantic schemas for user requests and responses.
"""
from datetime import datetime
from pydantic import BaseModel, EmailStr, Field


class UserRegisterRequest(BaseModel):
    """Schema for user registration."""
    username: str = Field(..., min_length=3, max_length=50, description="Username")
    email: EmailStr = Field(..., description="Email address")
    password: str = Field(..., min_length=8, description="Password (min 8 characters)")
    full_name: str = Field(None, max_length=100, description="Full name")
    codeforces_handle: str = Field(..., min_length=1, max_length=100, description="Codeforces handle")
    telegram_handle: str = Field(None, max_length=100, description="Telegram handle")
    country: str = Field(None, max_length=50, description="Country")


class UserLoginRequest(BaseModel):
    """Schema for user login."""
    username: str = Field(..., description="Username or email")
    password: str = Field(..., description="Password")


class UserStatsResponse(BaseModel):
    """Schema for user statistics response."""
    total_problems_solved: int
    total_contests_participated: int
    current_rating: float
    best_rating: float
    best_rank: int | None
    last_activity: datetime

    class Config:
        from_attributes = True


class UserResponse(BaseModel):
    """Schema for user profile response."""
    id: int
    username: str
    email: str
    full_name: str | None
    bio: str | None
    country: str | None
    codeforces_handle: str
    telegram_handle: str | None
    profile_image_url: str | None
    is_active: bool
    created_at: datetime
    updated_at: datetime
    user_stats: UserStatsResponse | None = None
    # Leaderboard scores
    score: float = 0.0
    month_score: float = 0.0
    week_score: float = 0.0
    last_leaderboard_update: datetime | None = None

    class Config:
        from_attributes = True


class TokenResponse(BaseModel):
    """Schema for authentication token response."""
    access_token: str
    refresh_token: str
    token_type: str = "bearer"
    expires_in: int  # in seconds


class TokenRefreshRequest(BaseModel):
    """Schema for token refresh request."""
    refresh_token: str = Field(..., description="Refresh token")


class UserUpdateRequest(BaseModel):
    """Schema for updating user profile."""
    current_password: str = Field(..., description="Current password (required for any update)")
    email: str | None = Field(None, description="Email address")
    password: str | None = Field(None, min_length=8, description="New password (min 8 characters)")
    codeforces_handle: str | None = Field(None, max_length=100, description="Codeforces handle")
    full_name: str | None = Field(None, max_length=100)
    bio: str | None = Field(None, max_length=500)
    country: str | None = Field(None, max_length=50)
    telegram_handle: str | None = Field(None, max_length=100)
    profile_image_url: str | None = Field(None, max_length=255)

    class Config:
        from_attributes = True
