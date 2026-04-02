"""
User comparison service for comparing Codeforces profiles and generating visualizations.
"""
from datetime import datetime, timedelta
from typing import Dict, List, Tuple, Optional, Any
import numpy as np
import pandas as pd
import matplotlib.pyplot as plt
import matplotlib.dates as mdates
from io import BytesIO
import base64
import logging

from app.utils.codeforces import CodeForcesClient

logger = logging.getLogger(__name__)

# Rating brackets for distribution analysis
RATING_BRACKETS = [800, 1000, 1200, 1400, 1600, 1900, 2100, 2300, 2400, 3000, 3500]
RATING_MILESTONES = [1200, 1400, 1600, 1900, 2100, 2300, 2400]


class UserComparisonService:
    """Service for comparing two Codeforces users."""

    @staticmethod
    async def compare_users(handle1: str, handle2: str) -> Optional[Dict[str, Any]]:
        """
        Compare two users comprehensively.

        Args:
            handle1: First user's handle
            handle2: Second user's handle

        Returns:
            Comparison data or None
        """
        try:
            # Fetch user info for both
            user_info_list = await CodeForcesClient.get_user_info(f"{handle1};{handle2}")
            if not user_info_list or len(user_info_list) != 2:
                logger.error(f"Could not fetch info for both users")
                return None

            user1_info, user2_info = user_info_list[0], user_info_list[1]

            # Fetch submissions for both
            submissions1 = await CodeForcesClient.get_user_submissions(handle1, count=1000)
            submissions2 = await CodeForcesClient.get_user_submissions(handle2, count=1000)

            # Fetch rating history for both
            rating_history1 = await CodeForcesClient.get_user_rating_history(handle1)
            rating_history2 = await CodeForcesClient.get_user_rating_history(handle2)

            if not all([submissions1, submissions2, rating_history1, rating_history2]):
                logger.error("Could not fetch complete data for comparison")
                return None

            # Build comparison data
            comparison = {
                "user1": {
                    "handle": user1_info["handle"],
                    "current_rating": user1_info.get("rating", 0),
                    "max_rating": user1_info.get("maxRating", 0),
                    "rank": user1_info.get("rank", "Unrated"),
                    "max_rank": user1_info.get("maxRank", "Unrated"),
                },
                "user2": {
                    "handle": user2_info["handle"],
                    "current_rating": user2_info.get("rating", 0),
                    "max_rating": user2_info.get("maxRating", 0),
                    "rank": user2_info.get("rank", "Unrated"),
                    "max_rank": user2_info.get("maxRank", "Unrated"),
                },
            }

            # Filter and deduplicate submissions
            accepted1 = UserComparisonService._filter_unique_accepted(submissions1)
            accepted2 = UserComparisonService._filter_unique_accepted(submissions2)

            # Get contest comparison
            contest_comp = UserComparisonService._compare_contests(rating_history1, rating_history2)
            comparison["contest_comparison"] = contest_comp

            # Generate rating distribution graph
            rating_dist_img = UserComparisonService._generate_rating_distribution_graph(
                accepted1, accepted2, handle1, handle2
            )
            comparison["rating_distribution_graph"] = rating_dist_img

            # Generate rating progression graph
            rating_prog_img = UserComparisonService._generate_rating_progression_graph(
                rating_history1, rating_history2, handle1, handle2
            )
            comparison["rating_progression_graph"] = rating_prog_img

            return comparison

        except Exception as e:
            logger.error(f"Error comparing users: {e}")
            return None

    @staticmethod
    def _filter_unique_accepted(submissions: List[Dict[str, Any]]) -> List[Dict[str, Any]]:
        """Filter to only accepted submissions, deduplicated by problem."""
        accepted = [s for s in submissions if s.get("verdict") == "OK"]

        unique = {}
        for s in accepted:
            p = s.get("problem", {})
            pid = f"{p.get('contestId')}{p.get('index', '')}"
            if pid not in unique:
                unique[pid] = s

        return list(unique.values())

    @staticmethod
    def _compare_contests(
        history1: List[Dict[str, Any]], history2: List[Dict[str, Any]]
    ) -> Dict[str, Any]:
        """Compare contest participation and rankings."""
        contests1 = {c["contestId"]: c for c in history1}
        contests2 = {c["contestId"]: c for c in history2}

        common_contests = set(contests1.keys()) & set(contests2.keys())

        user1_wins = sum(1 for cid in common_contests if contests1[cid]["rank"] < contests2[cid]["rank"])
        user2_wins = sum(1 for cid in common_contests if contests2[cid]["rank"] < contests1[cid]["rank"])

        return {
            "common_contests": len(common_contests),
            "user1_wins": user1_wins,
            "user2_wins": user2_wins,
        }

    @staticmethod
    def _generate_rating_distribution_graph(
        accepted1: List[Dict[str, Any]],
        accepted2: List[Dict[str, Any]],
        handle1: str,
        handle2: str,
    ) -> str:
        """Generate matplotlib graph of solved problems by rating bracket."""
        # Count problems in each bracket
        brackets_range = [(RATING_BRACKETS[i], RATING_BRACKETS[i + 1]) for i in range(len(RATING_BRACKETS) - 1)]
        bracket_labels = [f"{low}-{high}" for low, high in brackets_range]

        counts1 = []
        counts2 = []

        for low, high in brackets_range:
            c1 = sum(
                1
                for s in accepted1
                if low <= s.get("problem", {}).get("rating", 0) < high
            )
            c2 = sum(
                1
                for s in accepted2
                if low <= s.get("problem", {}).get("rating", 0) < high
            )
            counts1.append(c1)
            counts2.append(c2)

        # Create bar chart
        fig, ax = plt.subplots(figsize=(12, 6))
        x = np.arange(len(bracket_labels))
        width = 0.35

        ax.bar(x - width / 2, counts1, width, label=handle1, alpha=0.8)
        ax.bar(x + width / 2, counts2, width, label=handle2, alpha=0.8)

        ax.set_xlabel("Problem Rating Bracket")
        ax.set_ylabel("Number of Solved Problems")
        ax.set_title("Problem Solving Distribution by Rating")
        ax.set_xticks(x)
        ax.set_xticklabels(bracket_labels, rotation=45, ha="right")
        ax.legend()
        ax.grid(axis="y", alpha=0.3)

        plt.tight_layout()

        # Convert to base64
        buffer = BytesIO()
        plt.savefig(buffer, format="png")
        buffer.seek(0)
        img_base64 = base64.b64encode(buffer.read()).decode()
        plt.close()

        return f"data:image/png;base64,{img_base64}"

    @staticmethod
    def _generate_rating_progression_graph(
        history1: List[Dict[str, Any]],
        history2: List[Dict[str, Any]],
        handle1: str,
        handle2: str,
    ) -> str:
        """Generate graph showing time to reach rating milestones."""
        def get_milestone_times(history: List[Dict[str, Any]]) -> Dict[int, Optional[datetime]]:
            """Get the datetime when each milestone was first reached."""
            milestone_times = {m: None for m in RATING_MILESTONES}

            for contest in history:
                new_rating = contest.get("newRating", 0)
                timestamp = datetime.utcfromtimestamp(contest.get("ratingUpdateTimeSeconds", 0))

                for milestone in RATING_MILESTONES:
                    if new_rating >= milestone and milestone_times[milestone] is None:
                        milestone_times[milestone] = timestamp

            return milestone_times

        times1 = get_milestone_times(history1)
        times2 = get_milestone_times(history2)

        # Filter out None values and calculate days from first contest
        if history1 and history2:
            first_contest1 = datetime.utcfromtimestamp(history1[0].get("ratingUpdateTimeSeconds", 0))
            first_contest2 = datetime.utcfromtimestamp(history2[0].get("ratingUpdateTimeSeconds", 0))

            days1 = []
            days2 = []

            for milestone in RATING_MILESTONES:
                if times1[milestone]:
                    d = (times1[milestone] - first_contest1).days
                    days1.append(d)
                else:
                    days1.append(None)

                if times2[milestone]:
                    d = (times2[milestone] - first_contest2).days
                    days2.append(d)
                else:
                    days2.append(None)

            # Create line chart
            fig, ax = plt.subplots(figsize=(12, 6))

            milestone_labels = [str(m) for m in RATING_MILESTONES]
            valid_indices = [i for i in range(len(RATING_MILESTONES)) if days1[i] is not None or days2[i] is not None]

            if valid_indices:
                x = np.arange(len(valid_indices))
                days1_valid = [days1[i] for i in valid_indices]
                days2_valid = [days2[i] for i in valid_indices]
                labels_valid = [milestone_labels[i] for i in valid_indices]

                ax.plot(x, days1_valid, marker="o", label=handle1, linewidth=2, markersize=8)
                ax.plot(x, days2_valid, marker="s", label=handle2, linewidth=2, markersize=8)

                ax.set_xlabel("Rating Milestone")
                ax.set_ylabel("Days from First Contest")
                ax.set_title("Time to Reach Rating Milestones")
                ax.set_xticks(x)
                ax.set_xticklabels(labels_valid)
                ax.legend()
                ax.grid(True, alpha=0.3)

                plt.tight_layout()

                buffer = BytesIO()
                plt.savefig(buffer, format="png")
                buffer.seek(0)
                img_base64 = base64.b64encode(buffer.read()).decode()
                plt.close()

                return f"data:image/png;base64,{img_base64}"

        return ""
