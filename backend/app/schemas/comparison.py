"""
Pydantic schemas for user comparison.
"""
from pydantic import BaseModel, Field


class UserComparisonProfileResponse(BaseModel):
    """Schema for a user's comparison profile."""
    handle: str
    current_rating: int
    max_rating: int
    rank: str
    max_rank: str


class ContestComparisonResponse(BaseModel):
    """Schema for contest comparison."""
    common_contests: int
    user1_wins: int
    user2_wins: int


class UserComparisonResponse(BaseModel):
    """Schema for complete user comparison."""
    user1: UserComparisonProfileResponse
    user2: UserComparisonProfileResponse
    contest_comparison: ContestComparisonResponse
    rating_distribution_graph: str  # base64 encoded PNG image
    rating_progression_graph: str  # base64 encoded PNG image


class ComparisonRequest(BaseModel):
    """Schema for comparison request."""
    handle1: str = Field(..., min_length=1, max_length=100, description="First user's Codeforces handle")
    handle2: str = Field(..., min_length=1, max_length=100, description="Second user's Codeforces handle")
