"""
Codeforces verification schemas.
"""
from pydantic import BaseModel, Field
from datetime import datetime


class CodeForcesVerificationStartRequest(BaseModel):
    """Schema for starting Codeforces handle verification."""
    codeforces_handle: str = Field(..., min_length=1, max_length=100, description="Codeforces handle")


class CodeForcesVerificationRequest(BaseModel):
    """Schema for verifying Codeforces submission."""
    verification_token: str = Field(..., description="Verification token")


class CodeForcesVerificationResponse(BaseModel):
    """Schema for Codeforces verification response."""
    verification_token: str
    problem_id: str
    required_verdict: str
    instructions: str
    expires_at: datetime
    is_verified: bool = False

    class Config:
        from_attributes = True


class CodeForcesVerificationCheckResponse(BaseModel):
    """Schema for Codeforces verification check response."""
    is_verified: bool
    message: str
    submission_data: dict | None = None
