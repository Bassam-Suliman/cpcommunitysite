"""
Codeforces verification service for handling verification logic.
"""
import secrets
from datetime import datetime, timedelta
from sqlalchemy.orm import Session
from app.models.codeforces import CodeForcesVerification
from app.utils.codeforces import CodeForcesClient


class CodeForcesVerificationService:
    """Service for Codeforces handle verification."""

    @staticmethod
    def create_verification_token(
        db: Session,
        user_id: int,
        codeforces_handle: str,
        expires_in_minutes: int = 10,
    ) -> CodeForcesVerification:
        """
        Create a new verification token for a user.

        Args:
            db: Database session
            user_id: User ID
            codeforces_handle: Codeforces handle to verify
            expires_in_minutes: Expiration time in minutes

        Returns:
            CodeForcesVerification object
        """
        # Check if verification already exists
        existing = db.query(CodeForcesVerification).filter(
            CodeForcesVerification.user_id == user_id
        ).first()

        if existing:
            db.delete(existing)
            db.commit()

        # Generate unique token
        token = secrets.token_urlsafe(32)

        verification = CodeForcesVerification(
            user_id=user_id,
            codeforces_handle=codeforces_handle,
            verification_token=token,
            is_verified=False,
            expires_at=datetime.utcnow() + timedelta(minutes=expires_in_minutes),
        )

        db.add(verification)
        db.commit()
        db.refresh(verification)

        return verification

    @staticmethod
    def get_verification_by_token(
        db: Session, token: str
    ) -> CodeForcesVerification | None:
        """
        Get verification record by token.

        Args:
            db: Database session
            token: Verification token

        Returns:
            CodeForcesVerification object or None
        """
        return db.query(CodeForcesVerification).filter(
            CodeForcesVerification.verification_token == token
        ).first()

    @staticmethod
    def get_verification_by_user_id(
        db: Session, user_id: int
    ) -> CodeForcesVerification | None:
        """
        Get verification record by user ID.

        Args:
            db: Database session
            user_id: User ID

        Returns:
            CodeForcesVerification object or None
        """
        return db.query(CodeForcesVerification).filter(
            CodeForcesVerification.user_id == user_id
        ).first()

    @staticmethod
    async def verify_submission(
        db: Session,
        token: str,
        time_window_seconds: int = 60,
    ) -> tuple[bool, str]:
        """
        Verify if user has submitted the required verdict.

        Args:
            db: Database session
            token: Verification token
            time_window_seconds: Time window for checking submissions

        Returns:
            Tuple of (is_verified, message)
        """
        verification = CodeForcesVerificationService.get_verification_by_token(db, token)

        if not verification:
            return False, "Invalid verification token"

        if datetime.utcnow() > verification.expires_at:
            return False, "Verification token has expired"

        if verification.is_verified:
            return True, "Handle already verified"

        # Check Codeforces API
        is_valid, submission_data = await CodeForcesClient.verify_submission(
            handle=verification.codeforces_handle,
            problem_id=verification.required_problem_id,
            required_verdict=verification.required_verdict,
            time_window_seconds=time_window_seconds,
        )

        if is_valid:
            # Mark as verified
            verification.is_verified = True
            verification.verified_at = datetime.utcnow()
            db.commit()
            return True, "Codeforces handle verified successfully!"
        else:
            return False, (
                f"No recent submission found on problem {verification.required_problem_id} "
                f"with verdict {verification.required_verdict}. "
                f"Please submit a {verification.required_verdict} on this problem."
            )

    @staticmethod
    def mark_verified(db: Session, user_id: int) -> bool:
        """
        Mark a user's Codeforces handle as verified.

        Args:
            db: Database session
            user_id: User ID

        Returns:
            True if marked verified, False otherwise
        """
        verification = db.query(CodeForcesVerification).filter(
            CodeForcesVerification.user_id == user_id
        ).first()

        if verification:
            verification.is_verified = True
            verification.verified_at = datetime.utcnow()
            db.commit()
            return True

        return False
