"""
Schemas - centralized imports.
"""
from app.schemas.user import (
    UserRegisterRequest,
    UserLoginRequest,
    UserResponse,
    UserStatsResponse,
    TokenResponse,
    TokenRefreshRequest,
    UserUpdateRequest,
)
from app.schemas.codeforces import (
    CodeForcesVerificationStartRequest,
    CodeForcesVerificationRequest,
    CodeForcesVerificationResponse,
    CodeForcesVerificationCheckResponse,
)
from app.schemas.problems import (
    ProblemResponse,
    UserProblemProgressResponse,
    UserProblemProgressCreateRequest,
    SuggestedProblemResponse,
    ProblemSuggestionRequest,
    ProblemSuggestionResponse,
)
from app.schemas.blog import (
    BlogCommentResponse,
    BlogCommentCreateRequest,
    BlogLikeResponse,
    BlogPostResponse,
    BlogPostCreateRequest,
    BlogPostUpdateRequest,
)
from app.schemas.comparison import (
    UserComparisonProfileResponse,
    ContestComparisonResponse,
    UserComparisonResponse,
    ComparisonRequest,
)

__all__ = [
    "UserRegisterRequest",
    "UserLoginRequest",
    "UserResponse",
    "UserStatsResponse",
    "TokenResponse",
    "TokenRefreshRequest",
    "UserUpdateRequest",
    "CodeForcesVerificationStartRequest",
    "CodeForcesVerificationRequest",
    "CodeForcesVerificationResponse",
    "CodeForcesVerificationCheckResponse",
    "ProblemResponse",
    "UserProblemProgressResponse",
    "UserProblemProgressCreateRequest",
    "SuggestedProblemResponse",
    "ProblemSuggestionRequest",
    "ProblemSuggestionResponse",
    "BlogCommentResponse",
    "BlogCommentCreateRequest",
    "BlogLikeResponse",
    "BlogPostResponse",
    "BlogPostCreateRequest",
    "BlogPostUpdateRequest",
    "UserComparisonProfileResponse",
    "ContestComparisonResponse",
    "UserComparisonResponse",
    "ComparisonRequest",
]
