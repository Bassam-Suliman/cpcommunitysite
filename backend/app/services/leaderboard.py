"""
Leaderboard service: compute and update user scores using Codeforces data.
"""
from datetime import datetime, timedelta
from typing import Tuple, List
from sqlalchemy.orm import Session
from app.models import User
from app.utils.codeforces import CodeForcesClient
import logging

logger = logging.getLogger(__name__)


async def process_next_user(db: Session) -> Tuple[bool, str]:
    """Fetch oldest-updated user, compute leaderboard scores, update ratings and update the DB.

    Returns tuple(success, message).
    """
    # Select user with oldest last_leaderboard_update (NULLs come first in SQLite)
    user = db.query(User).order_by(User.last_leaderboard_update.asc()).first()

    if not user:
        return False, "No users available"

    handle = user.codeforces_handle
    if not handle:
        # Skip users without a Codeforces handle
        user.last_leaderboard_update = datetime.utcnow()
        db.commit()
        return False, f"User {user.id} has no Codeforces handle"

    # Fetch user info to update ratings
    try:
        user_info_list = await CodeForcesClient.get_user_info(handle)
        if user_info_list and len(user_info_list) > 0:
            user_info = user_info_list[0]
            # Update user stats with current and max rating
            if user.user_stats:
                user.user_stats.current_rating = user_info.get("rating", user.user_stats.current_rating)
                user.user_stats.best_rating = user_info.get("maxRating", user.user_stats.best_rating)
    except Exception as e:
        logger.warning(f"Failed to fetch user info for {handle}: {e}")

    try:
        submissions = await CodeForcesClient.get_user_submissions(handle, count=1000)
    except Exception as e:
        logger.error(f"Failed to fetch submissions for {handle}: {e}")
        # update timestamp to avoid tight loops
        user.last_leaderboard_update = datetime.utcnow()
        db.commit()
        return False, f"CF API error for {handle}"

    if not submissions:
        user.score = 0.0
        user.month_score = 0.0
        user.week_score = 0.0
        user.last_leaderboard_update = datetime.utcnow()
        db.commit()
        return True, "No submissions"

    # Filter accepted submissions
    accepted = [s for s in submissions if s.get("verdict") == "OK"]

    # Deduplicate by problem id (contestId + index)
    unique = {}
    for s in accepted:
        p = s.get("problem", {})
        pid = f"{p.get('contestId')}{p.get('index', '')}"
        # keep the latest accepted submission for the problem
        existing = unique.get(pid)
        if not existing or s.get("creationTimeSeconds", 0) > existing.get("creationTimeSeconds", 0):
            unique[pid] = s

    now = datetime.utcnow()
    month_limit = now - timedelta(days=30)
    week_limit = now - timedelta(days=7)

    # Get user's max rating if available
    try:
        user_max_rating = user.user_stats.best_rating if user.user_stats and user.user_stats.best_rating else (user.user_stats.current_rating if user.user_stats else 1200.0)
    except Exception:
        user_max_rating = 1200.0

    score = 0.0
    month_score = 0.0
    week_score = 0.0

    for pid, s in unique.items():
        p = s.get("problem", {})
        problem_rating = p.get("rating") or 800
        # contribution formula
        contrib = max((problem_rating // 100) - (int(user_max_rating) // 100) + 1, 0.1)

        submission_time = datetime.utcfromtimestamp(s.get("creationTimeSeconds", 0))

        score += contrib
        if submission_time >= month_limit:
            month_score += contrib
        if submission_time >= week_limit:
            week_score += contrib

    # Update user
    user.score = float(round(score, 4))
    user.month_score = float(round(month_score, 4))
    user.week_score = float(round(week_score, 4))
    user.last_leaderboard_update = datetime.utcnow()
    db.commit()

    return True, f"Updated user {user.id} scores and ratings"


def get_leaderboard(db: Session, period: str = "all", limit: int = 100) -> List[User]:
    """Return top users for the given period: 'all'|'month'|'week'."""
    if period == "month":
        return db.query(User).order_by(User.month_score.desc()).limit(limit).all()
    if period == "week":
        return db.query(User).order_by(User.week_score.desc()).limit(limit).all()
    # default: all time
    return db.query(User).order_by(User.score.desc()).limit(limit).all()
