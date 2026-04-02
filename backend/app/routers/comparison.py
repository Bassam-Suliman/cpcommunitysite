"""
User comparison routes.
"""
from fastapi import APIRouter, Query, HTTPException, status, Path
from app.schemas.comparison import ComparisonRequest, UserComparisonResponse
from app.services.comparison import UserComparisonService
import asyncio

router = APIRouter(prefix="/compare", tags=["User Comparison"])


@router.post("", response_model=UserComparisonResponse)
async def compare_users(request: ComparisonRequest):
    """
    Compare two Codeforces users.

    Provides:
    - Current and max ratings and ranks
    - Common contests and head-to-head win counts
    - Problem distribution by rating bracket (graph)
    - Rating progression over time (graph)

    Args:
        request: Comparison request with two handles

    Returns:
        Comprehensive comparison data with visualizations
    """
    if request.handle1.lower() == request.handle2.lower():
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="Cannot compare a user with themselves",
        )

    comparison = await UserComparisonService.compare_users(request.handle1, request.handle2)

    if not comparison:
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail="Failed to fetch or compare user data. Handles may be invalid or API unavailable.",
        )

    return comparison


@router.get("/{handle1}/{handle2}", response_model=UserComparisonResponse)
async def compare_users_path(handle1: str = Path(..., description="First Codeforces handle"), handle2: str = Path(..., description="Second Codeforces handle")):
    """
    Compare two Codeforces users via path parameters.

    Args:
        handle1: First user's handle
        handle2: Second user's handle

    Returns:
        Comprehensive comparison data
    """
    if handle1.lower() == handle2.lower():
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="Cannot compare a user with themselves",
        )

    comparison = await UserComparisonService.compare_users(handle1, handle2)

    if not comparison:
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail="Failed to fetch or compare user data. Handles may be invalid or API unavailable.",
        )

    return comparison
