"""
Problem suggester routes.
"""
from fastapi import APIRouter, Depends, HTTPException, status, Header
from sqlalchemy.orm import Session
from app.database import get_db
from app.services.problems import ProblemSuggesterService
from app.schemas.problems import ProblemSuggestionRequest, ProblemSuggestionResponse
from app.utils.auth import extract_user_id_from_token
from typing import Optional

router = APIRouter(prefix="/problems", tags=["Problem Suggester"])


@router.post("/suggest", response_model=ProblemSuggestionResponse)
async def suggest_problems(
    request: ProblemSuggestionRequest,
    authorization: Optional[str] = Header(None),
    db: Session = Depends(get_db),
):
    """
    Suggest problems for the authenticated user.

    Filters problems by:
    - Rating (default: user's max_rating + 200)
    - Tags (comma-separated, optional)

    Returns the newest problems matching the criteria.

    Args:
        request: Suggestion request with optional rating, tags, and count
        authorization: Authorization header with Bearer token
        db: Database session

    Returns:
        List of suggested problems
    """
    if not authorization:
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="Not authenticated",
        )

    # Extract token from Authorization header
    token = authorization
    if token.startswith("Bearer "):
        token = token[7:]

    user_id = extract_user_id_from_token(token)

    if not user_id:
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="Invalid or expired token",
        )

    problems = await ProblemSuggesterService.suggest_problems(
        db=db,
        user_id=user_id,
        rating=request.rating,
        tags=request.tags,
        count=request.count,
    )

    if problems is None:
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail="Failed to fetch problem suggestions",
        )

    # Transform problems to include codeforces_id and title fields
    transformed_problems = []
    for p in problems:
        transformed_problems.append({
            "contestId": p.get("contestId"),
            "index": p.get("index"),
            "name": p.get("name"),
            "type": p.get("type"),
            "points": p.get("points"),
            "rating": p.get("rating"),
            "tags": p.get("tags", []),
            "solved": p.get("solvedCount"),
            # Add codeforces_id for frontend (contestId + index)
            "codeforces_id": f"{p.get('contestId')}/{p.get('index')}",
            "title": p.get("name"),
        })

    # Parse tags for response
    response_tags = None
    if request.tags:
        response_tags = [tag.strip() for tag in request.tags.split(",") if tag.strip()]

    return ProblemSuggestionResponse(
        problems=transformed_problems,
        rating=request.rating or 0,
        tags=response_tags,
        count=request.count,
    )


@router.get("/tags")
async def get_available_tags():
    """
    Get all available problem tags from Codeforces.

    Returns:
        List of tags
    """
    tags = await ProblemSuggesterService.get_problem_tags()

    if tags is None:
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail="Failed to fetch problem tags",
        )

    return {"tags": tags}
