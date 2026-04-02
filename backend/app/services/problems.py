"""
Problem suggester service for recommending problems based on rating and tags.
"""
from typing import List, Dict, Any, Optional, Set
from sqlalchemy.orm import Session
from app.models import User
from app.utils.codeforces import CodeForcesClient
import logging

logger = logging.getLogger(__name__)


class ProblemSuggesterService:
    """Service for suggesting problems to users."""

    @staticmethod
    async def suggest_problems(
        db: Session,
        user_id: int,
        rating: Optional[int] = None,
        tags: Optional[str] = None,
        count: int = 5,
    ) -> Optional[List[Dict[str, Any]]]:
        """
        Suggest problems for a user based on rating and tags.

        Args:
            db: Database session
            user_id: User ID
            rating: Problem rating (default: user's max_rating + 200)
            tags: Comma-separated tags filter (default: none)
            count: Number of problems to return (1-10, default: 5)

        Returns:
            List of suggested problems or None
        """
        # Validate count
        count = max(1, min(10, count))

        # Get user's max rating if not specified
        if rating is None:
            user = db.query(User).filter(User.id == user_id).first()
            if not user or not user.user_stats:
                logger.error(f"User {user_id} not found or has no stats")
                return None

            rating = user.user_stats.best_rating + 200

        # Fetch all problems
        problems = await CodeForcesClient.get_problemset_problems()
        if not problems:
            logger.error("Failed to fetch problems from Codeforces")
            return None

        # Parse tags filter
        tag_filters: Set[str] = set()
        if tags:
            tag_filters = {tag.strip().lower() for tag in tags.split(",") if tag.strip()}

        # Filter problems
        filtered = []
        for problem in problems:
            # Check rating match (allow +/- 100 rating range)
            problem_rating = problem.get("rating", 0)
            if abs(problem_rating - rating) > 100:
                continue

            # Check tags if specified
            if tag_filters:
                problem_tags = {t.lower() for t in problem.get("tags", [])}
                # At least one tag must match
                if not problem_tags.intersection(tag_filters):
                    continue

            filtered.append(problem)

        # Sort by newest (higher problem index/ID means newer)
        # Codeforces orders problems by contestId and index, so we sort by those
        filtered.sort(
            key=lambda p: (p.get("contestId", 0), p.get("index", "")),
            reverse=True,
        )

        # Return top 'count' problems
        return filtered[:count]

    @staticmethod
    async def get_problem_tags() -> Optional[List[str]]:
        """
        Get list of all available problem tags.

        Returns:
            List of tags or None
        """
        try:
            problems = await CodeForcesClient.get_problemset_problems()
            if not problems:
                return None

            # Collect all unique tags
            all_tags = set()
            for problem in problems:
                tags = problem.get("tags", [])
                all_tags.update(tags)

            return sorted(list(all_tags))

        except Exception as e:
            logger.error(f"Error fetching problem tags: {e}")
            return None
