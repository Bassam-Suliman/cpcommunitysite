"""
Pydantic schemas for problem and user problem progress.
"""
from datetime import datetime
from pydantic import BaseModel, Field


class ProblemResponse(BaseModel):
    """Schema for problem response."""
    id: int
    codeforces_id: str
    title: str | None
    difficulty: int | None
    category: str | None
    created_at: datetime
    updated_at: datetime

    class Config:
        from_attributes = True


class UserProblemProgressResponse(BaseModel):
    """Schema for user problem progress response."""
    submission_id: int
    user_id: int
    problem_id: int
    verdict: str
    language: str | None
    time_ms: int | None
    memory_kb: int | None
    points: float
    submitted_at: datetime
    created_at: datetime
    problem: ProblemResponse | None = None

    class Config:
        from_attributes = True


class UserProblemProgressCreateRequest(BaseModel):
    """Schema for creating/updating user problem progress from Codeforces submission."""
    submission_id: int
    user_id: int
    codeforces_problem_id: str  # e.g., "4A"
    verdict: str
    language: str | None = None
    time_ms: int | None = None
    memory_kb: int | None = None
    points: float = 0.0
    submitted_at: datetime


class SuggestedProblemResponse(BaseModel):
    """Schema for a suggested problem from Codeforces."""
    contestId: int
    index: str
    name: str
    type: str
    points: float | None = None
    rating: int | None = None
    tags: list[str] = []
    solved: int | None = None
    codeforces_id: str | None = None  # contestId/index
    title: str | None = None  # same as name, for frontend compatibility

    class Config:
        from_attributes = True


class ProblemSuggestionRequest(BaseModel):
    """Schema for problem suggestion request."""
    rating: int | None = Field(None, ge=400, le=3500, description="Problem rating (default: user's max_rating + 200)")
    tags: str | None = Field(None, description="Comma-separated tags filter (e.g., 'dp,greedy')")
    count: int = Field(5, ge=1, le=10, description="Number of problems to suggest (1-10)")


class ProblemSuggestionResponse(BaseModel):
    """Schema for problem suggestion response."""
    problems: list[SuggestedProblemResponse]
    rating: int
    tags: list[str] | None
    count: int

