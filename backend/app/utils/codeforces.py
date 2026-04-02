"""
Codeforces API client for fetching user submissions and verification.
"""
import httpx
import asyncio
from datetime import datetime, timedelta
from typing import Optional, List, Dict, Any
import logging

logger = logging.getLogger(__name__)

CODEFORCES_API_BASE = "https://codeforces.com/api"
MAX_RETRIES = 3
RETRY_DELAY = 1  # seconds


class CodeForcesAPIError(Exception):
    """Exception raised when Codeforces API call fails."""
    pass


class CodeForcesClient:
    """Client for interacting with Codeforces API."""

    @staticmethod
    async def get_user_submissions(handle: str, count: int = 10) -> List[Dict[str, Any]]:
        """
        Fetch user's recent submissions from Codeforces.

        Args:
            handle: Codeforces handle
            count: Number of submissions to fetch

        Returns:
            List of submission dictionaries

        Raises:
            CodeForcesAPIError: If API call fails
        """
        url = f"{CODEFORCES_API_BASE}/user.status"
        params = {
            "handle": handle,
            "from": 1,
            "count": count,
        }

        for attempt in range(MAX_RETRIES):
            try:
                async with httpx.AsyncClient(timeout=10.0) as client:
                    response = await client.get(url, params=params)
                    response.raise_for_status()

                    data = response.json()

                    if data.get("status") == "OK":
                        return data.get("result", [])
                    else:
                        # Status is not OK, retry if not last attempt
                        if attempt < MAX_RETRIES - 1:
                            logger.warning(
                                f"API returned status: {data.get('status')}, retrying... (attempt {attempt + 1}/{MAX_RETRIES})"
                            )
                            await asyncio.sleep(RETRY_DELAY)
                            continue
                        else:
                            raise CodeForcesAPIError(f"API returned status: {data.get('status')} after {MAX_RETRIES} attempts")

            except httpx.HTTPError as e:
                if attempt < MAX_RETRIES - 1:
                    logger.warning(f"HTTP error, retrying... (attempt {attempt + 1}/{MAX_RETRIES}): {e}")
                    await asyncio.sleep(RETRY_DELAY)
                    continue
                else:
                    logger.error(f"HTTP error after {MAX_RETRIES} attempts: {e}")
                    raise CodeForcesAPIError(f"Failed to fetch submissions after {MAX_RETRIES} attempts: {str(e)}")
            except Exception as e:
                if attempt < MAX_RETRIES - 1:
                    logger.warning(f"Unexpected error, retrying... (attempt {attempt + 1}/{MAX_RETRIES}): {e}")
                    await asyncio.sleep(RETRY_DELAY)
                    continue
                else:
                    logger.error(f"Unexpected error after {MAX_RETRIES} attempts: {e}")
                    raise CodeForcesAPIError(f"Unexpected error after {MAX_RETRIES} attempts: {str(e)}")

    @staticmethod
    async def verify_submission(
        handle: str,
        problem_id: str = "4A",
        required_verdict: str = "COMPILATION_ERROR",
        time_window_seconds: int = 60,
    ) -> tuple[bool, Optional[Dict[str, Any]]]:
        """
        Verify if user has submitted the required verdict on the specified problem.

        Args:
            handle: Codeforces handle
            problem_id: Problem ID to check (e.g., "4A")
            required_verdict: Required verdict (e.g., "COMPILATION_ERROR")
            time_window_seconds: Time window for checking recent submissions

        Returns:
            Tuple of (verification_passed, submission_data)
        """
        try:
            submissions = await CodeForcesClient.get_user_submissions(handle, count=10)

            if not submissions:
                return False, None

            # Check the most recent submission for the required problem
            now = datetime.utcnow()
            time_limit = now - timedelta(seconds=time_window_seconds)

            for submission in submissions:
                # Parse submission time
                submission_time = datetime.utcfromtimestamp(submission.get("creationTimeSeconds", 0))

                # Check if problem matches
                problem = submission.get("problem", {})
                current_problem_id = f"{problem.get('contestId')}{problem.get('index', '')}"

                # Verify conditions
                if (
                    current_problem_id == problem_id
                    and submission.get("verdict") == required_verdict
                    and submission_time > time_limit
                ):
                    return True, submission

            return False, None

        except CodeForcesAPIError as e:
            logger.error(f"CodeForces verification error: {e}")
            return False, None
        except Exception as e:
            logger.error(f"Unexpected error during verification: {e}")
            return False, None

    @staticmethod
    async def get_user_info(handles: str) -> Optional[List[Dict[str, Any]]]:
        """
        Fetch user information from Codeforces.

        Args:
            handles: Single handle or semicolon-separated list of handles

        Returns:
            List of user information dictionaries or None
        """
        url = f"{CODEFORCES_API_BASE}/user.info"
        params = {"handles": handles}

        for attempt in range(MAX_RETRIES):
            try:
                async with httpx.AsyncClient(timeout=10.0) as client:
                    response = await client.get(url, params=params)
                    response.raise_for_status()

                    data = response.json()

                    if data.get("status") == "OK":
                        return data.get("result", [])
                    else:
                        # Status is not OK, retry if not last attempt
                        if attempt < MAX_RETRIES - 1:
                            logger.warning(
                                f"API returned status: {data.get('status')}, retrying... (attempt {attempt + 1}/{MAX_RETRIES})"
                            )
                            await asyncio.sleep(RETRY_DELAY)
                            continue
                        else:
                            logger.error(f"API returned status: {data.get('status')} after {MAX_RETRIES} attempts")
                            return None

            except Exception as e:
                if attempt < MAX_RETRIES - 1:
                    logger.warning(f"Error fetching user info, retrying... (attempt {attempt + 1}/{MAX_RETRIES}): {e}")
                    await asyncio.sleep(RETRY_DELAY)
                    continue
                else:
                    logger.error(f"Error fetching Codeforces user info after {MAX_RETRIES} attempts: {e}")
                    return None

    @staticmethod
    async def get_user_rating_history(handle: str) -> Optional[List[Dict[str, Any]]]:
        """
        Fetch user's rating history from Codeforces.

        Args:
            handle: Codeforces handle

        Returns:
            List of rating change dictionaries (contests) or None
        """
        url = f"{CODEFORCES_API_BASE}/user.rating"
        params = {"handle": handle}

        for attempt in range(MAX_RETRIES):
            try:
                async with httpx.AsyncClient(timeout=10.0) as client:
                    response = await client.get(url, params=params)
                    response.raise_for_status()

                    data = response.json()

                    if data.get("status") == "OK":
                        return data.get("result", [])
                    else:
                        # Status is not OK, retry if not last attempt
                        if attempt < MAX_RETRIES - 1:
                            logger.warning(
                                f"API returned status: {data.get('status')}, retrying... (attempt {attempt + 1}/{MAX_RETRIES})"
                            )
                            await asyncio.sleep(RETRY_DELAY)
                            continue
                        else:
                            logger.error(f"API returned status: {data.get('status')} after {MAX_RETRIES} attempts")
                            return None

            except Exception as e:
                if attempt < MAX_RETRIES - 1:
                    logger.warning(f"Error fetching rating history, retrying... (attempt {attempt + 1}/{MAX_RETRIES}): {e}")
                    await asyncio.sleep(RETRY_DELAY)
                    continue
                else:
                    logger.error(f"Error fetching rating history after {MAX_RETRIES} attempts: {e}")
                    return None

    @staticmethod
    async def get_problemset_problems() -> Optional[List[Dict[str, Any]]]:
        """
        Fetch all problems from the Codeforces problemset.

        Returns:
            List of problem dictionaries or None
        """
        url = f"{CODEFORCES_API_BASE}/problemset.problems"

        for attempt in range(MAX_RETRIES):
            try:
                async with httpx.AsyncClient(timeout=30.0) as client:
                    response = await client.get(url)
                    response.raise_for_status()

                    data = response.json()

                    if data.get("status") == "OK":
                        return data.get("result", {}).get("problems", [])
                    else:
                        # Status is not OK, retry if not last attempt
                        if attempt < MAX_RETRIES - 1:
                            logger.warning(
                                f"API returned status: {data.get('status')}, retrying... (attempt {attempt + 1}/{MAX_RETRIES})"
                            )
                            await asyncio.sleep(RETRY_DELAY)
                            continue
                        else:
                            logger.error(f"API returned status: {data.get('status')} after {MAX_RETRIES} attempts")
                            return None

            except Exception as e:
                if attempt < MAX_RETRIES - 1:
                    logger.warning(f"Error fetching problemset, retrying... (attempt {attempt + 1}/{MAX_RETRIES}): {e}")
                    await asyncio.sleep(RETRY_DELAY)
                    continue
                else:
                    logger.error(f"Error fetching problemset after {MAX_RETRIES} attempts: {e}")
                    return None
