"""
Leaderboard API routes.
"""
from fastapi import APIRouter, Depends, Query
from sqlalchemy.orm import Session
from app.database import get_db
from app.services.leaderboard import get_leaderboard
from app.schemas.user import UserResponse
from typing import List

router = APIRouter(prefix="/leaderboard", tags=["Leaderboard"])


@router.get("", response_model=List[UserResponse])
def read_leaderboard(period: str = Query("all", regex="^(all|month|week)$"), limit: int = Query(50, ge=1, le=500), db: Session = Depends(get_db)):
    """Get the leaderboard for the requested period."""
    users = get_leaderboard(db, period=period, limit=limit)
    return users
